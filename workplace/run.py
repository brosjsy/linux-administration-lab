"""Run trusted workplace lab tickets in a disposable Linux environment."""
import argparse
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SCREENS = ROOT / "screens"


def read(module):
    content = (ROOT / "cases" / f"{module}.md").read_text()
    titles = re.findall(r"^## (\d\d-\d\d) · (.+)$", content, re.M)
    blocks = re.findall(r"```bash\n(.*?)\n```", content, re.S)
    if len(blocks) != 21 or [x[0] for x in titles] != [f"{module}-{i:02}" for i in range(1,21)]:
        raise ValueError(f"{module} requires setup and 20 numbered commands")
    for command in blocks:
        sp.run(["bash", "-n"], input=command, text=True, check=True)
    return [("setup", "Setup"), *titles], blocks


def run(module, capture):
    titles, blocks = read(module)
    failed = []
    with tempfile.TemporaryDirectory(prefix="ticket-") as directory:
        env = dict(PATH=os.environ["PATH"], HOME=directory, LC_ALL="C.UTF-8", TERM="dumb",
                   REPO=str(ROOT.parent), LAB="tickets-" + Path(directory).name,
                   PAGER="cat", SYSTEMD_COLORS="0", PYTHONDONTWRITEBYTECODE="1")
        if "XDG_RUNTIME_DIR" in os.environ:
            env["XDG_RUNTIME_DIR"] = os.environ["XDG_RUNTIME_DIR"]
        for (number, title), command in zip(titles, blocks):
            if capture and number != "setup":
                from terminal_capture import terminal
                print(number, title, flush=True)
                terminal(directory, env, command, SCREENS / (number + ".png"))
                continue
            result = sp.run(["bash", "-eo", "pipefail", "-c", command], cwd=directory,
                            env=env, stdout=sp.PIPE, stderr=sp.STDOUT, text=True,
                            errors="replace", timeout=180)
            output = result.stdout.rstrip()
            if result.returncode:
                failed.append(number)
                print(module, number, result.returncode, output[-500:], file=sys.stderr, flush=True)
                if number == "setup":
                    break
                continue
            if number == "setup":
                continue
            print(number, title, "\n", output)
    if failed:
        raise RuntimeError(f"{module} failed: {failed}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", nargs="*")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--capture", action="store_true")
    args = parser.parse_args()
    modules = args.modules or sorted(p.stem for p in (ROOT / "cases").glob("*.md"))
    if not all(re.fullmatch(r"[0-9]{2}", m) for m in modules):
        parser.error("Use two-digit module numbers")
    if args.capture:
        sys.path.insert(0, str(ROOT.parent))
    for module in modules:
        if args.check:
            read(module)
        else:
            run(module, args.capture)
    print(f"Completed {len(modules)} modules with {20*len(modules)} tickets")


if __name__ == "__main__":
    sys.exit(main())
