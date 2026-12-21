"""Replay a reviewed exercise page in a fresh directory or validate its evidence."""
import argparse
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile
import textwrap
import time

ROOT = Path(__file__).resolve().parent
LABS = "github ansible docker postgres supabase vercel linux terraform".split()


def parse(name):
    body = (ROOT / f"{name}.md").read_text()
    cmds = re.findall(r"^```bash\n(.*?)\n```$", body, re.M | re.S)
    titles = re.findall(r"^## ([a-z]+-\d\d) · (.+)$", body, re.M)
    patterns = re.findall(r"^<!-- expect: (.+) -->$", body, re.M)
    nums = [f"{name}-{i:02}" for i in range(1, 31)]
    if [n for n, _ in titles] != nums or len(cmds) != 31 + int('## Finish\n' in body) or len(patterns) != 30:
        raise ValueError(f"{name} requires setup and 30 checked exercises")
    for cmd in cmds:
        sp.run(["bash", "-n"], input=cmd, text=True, check=True)
    for (n, _), pat in zip(titles, patterns):
        re.compile(pat)
        if body.count(f"](screens/{n}.png)") != 1 or f"![Terminal output for {n} · " not in body:
            raise ValueError(n)
    return cmds, titles, patterns


def capture(directory, number, title, cmd, output):
    # Display the completed command transcript. Never run the exercise twice.
    lines = [f"{number}   |   {title}", ""]
    for line in cmd.splitlines():
        lines.extend(textwrap.wrap(line, width=99, initial_indent="$ " if len(lines) == 2 else "  ",
                                   subsequent_indent="  ", replace_whitespace=False, drop_whitespace=False) or [""])
    lines.append("")
    for line in output.expandtabs(4).splitlines():
        lines.extend(textwrap.wrap(line, width=99, replace_whitespace=False, drop_whitespace=False) or [""])
    if len(lines) > 31:
        lines = lines[:14] + ["... middle lines omitted ..."] + lines[-16:]
    lines[0] = "\033[1;36m" + lines[0] + "\033[0m"
    data = Path(directory) / "terminal.txt"
    data.write_text("\n".join(lines) + "\n")
    win = "evidence-" + number
    with sp.Popen(["xterm", "-title", win, "-fa", "DejaVu Sans Mono", "-fs", "14",
                   "-b", "22", "-bg", "#131b27", "-fg", "#e7edf6", "-geometry",
                   f"102x{max(16,len(lines)+2)}+0+0", "-u8", "-e", "bash", "-c",
                   'cat "$1" && sleep 8', "render", str(data)]) as term:
        try:
            wid = sp.check_output(["xdotool", "search", "--sync", "--onlyvisible",
                                   "--name", "^"+win+"$"], timeout=7, text=True).splitlines()[0]
            time.sleep(.45)
            path = (ROOT / "shifts" if re.match(r"d[0-9]", number) else ROOT) / "screens" / (number + ".png")
            path.parent.mkdir(exist_ok=True)
            sp.run(["import", "-silent", "-window", wid, "-depth", "8", "-strip", str(path)], check=True)
            if path.stat().st_size < 5000:
                raise ValueError(f"Small capture {number}")
        finally:
            term.terminate()


def run(name, screenshots):
    commands, titles, patterns = parse(name)
    with tempfile.TemporaryDirectory(prefix="practice-") as directory:
        env = dict(PATH=os.environ["PATH"], HOME=directory, LC_ALL="C.UTF-8", TERM="dumb",
                   LAB=Path(directory).name, PAGER="cat", NO_COLOR="1", TF_IN_AUTOMATION="1",
                   NEXT_TELEMETRY_DISABLED="1", ANSIBLE_NOCOLOR="1")
        if name == "github" and os.getenv("GH_TOKEN"):
            env["GH_TOKEN"] = os.environ["GH_TOKEN"]
        if os.getenv("XDG_RUNTIME_DIR"):
            env["XDG_RUNTIME_DIR"] = os.environ["XDG_RUNTIME_DIR"]

        def execute(cmd):
            p = sp.run(["bash", "-eo", "pipefail", "-c", cmd], cwd=directory, env=env, text=True,
                       stdout=sp.PIPE, stderr=sp.STDOUT, timeout=360, errors="replace")
            if p.returncode:
                raise RuntimeError(f"{cmd}\n{p.stdout[-2000:]}")
            return re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", p.stdout.rstrip())

        try:
            execute(commands[0])
            for (n, title), cmd, pattern in zip(titles, commands[1:], patterns):
                print(n, title, flush=True)
                output = execute(cmd)
                if not re.search(pattern, output, re.M):
                    raise ValueError(f"{n} expected {pattern}\n{output[-1500:]}")
                if screenshots:
                    capture(directory, n, title, cmd, output)
                else:
                    print(output)
        finally:
            if len(commands) == 32:
                execute(commands[-1])


def verify():
    import sys
    sys.path.insert(0, str(ROOT.parent / "workplace"))
    from verify import verify_png
    images = set()
    for name in LABS:
        for n, _ in parse(name)[1]:
            images.add(verify_png(ROOT / "screens" / (n+".png")))
    if len(images) != 240:
        raise ValueError("Duplicate images")
    for page in ROOT.glob("*.md"):
        for target in re.findall(r'\]\(([^ )]+)\)', page.read_text()):
            if "://" not in target and not (ROOT / target.split("#")[0]).exists():
                raise ValueError((page, target))
    print("PASS 8 labs, 240 exercises, 240 distinct terminal screenshots and internal file links")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("lab", choices=LABS + ["verify"])
    cli.add_argument("--capture", action="store_true")
    args = cli.parse_args()
    if args.lab == "verify":
        verify()
    else:
        run(args.lab, args.capture)
