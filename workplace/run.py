"""Run trusted workplace lab tickets in a disposable Linux environment."""
import argparse
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile
import textwrap
import time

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
            if not capture:
                print(number, title, "\n", output)
                continue
            lines = textwrap.wrap("$ " + command, width=103, subsequent_indent="  ",
                                  break_on_hyphens=False)
            result_lines = []
            for line in output.expandtabs(4).splitlines():
                line = re.sub(r"[\x00-\x1f\x7f]", "", line)
                result_lines.extend(textwrap.wrap(line, width=103, replace_whitespace=False,
                                                   drop_whitespace=False, break_on_hyphens=False) or [""])
            if len(lines) + len(result_lines) > 20:
                failed.append(number)
                print(number, "output too tall", len(result_lines), file=sys.stderr, flush=True)
                continue
            with open("/dev/tty","w") as terminal:
                print("\033[2J\033[H\033[?25l\033[1;36mLINUX ADMINISTRATION LAB    /    " + number +
                      "\033[0m\n" + title + "\n\n\033[1;32m" + "\n".join(lines) + "\033[0m\n", file=terminal)
                if result_lines:
                    print("\n".join(result_lines), file=terminal)
                print("\n\033[36m[exit 0]  Bash  /  disposable lab\033[0m", file=terminal, flush=True)
            time.sleep(.13)
            dest = SCREENS / (number + ".png")
            sp.run(["import", "-silent", "-window", os.environ["WINDOWID"], "-depth", "8",
                    "-strip", str(dest)], check=True)
            if dest.stat().st_size < 2000:
                failed.append(number)
    if failed:
        raise RuntimeError(f"{module} failed: {failed}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", nargs="*")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--capture", action="store_true")
    parser.add_argument("--inside", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    modules = args.modules or sorted(p.stem for p in (ROOT / "cases").glob("*.md"))
    if not all(re.fullmatch(r"[0-9]{2}", m) for m in modules):
        parser.error("Use two-digit module numbers")
    if args.inside:
        with open(os.environ["LAB_LOG"], "w") as log:
            sys.stderr = log
            try:
                run(modules[0], True)
            except Exception:
                import traceback
                traceback.print_exc(file=log)
                return 1
            print("complete", file=log)
        return 0
    failed = []
    for module in modules:
        read(module)
        if args.check:
            continue
        if not args.capture:
            run(module, False)
            continue
        SCREENS.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report"
            sp.run(["xterm", "-fa", "DejaVu Sans Mono", "-fs", "12", "-geometry", "108x29+0+0",
                    "-bg", "#101923", "-fg", "#e7eef4", "-b", "18", "-u8", "-e", sys.executable,
                    str(Path(__file__).resolve()), "--inside", module],
                   env={**os.environ, "LAB_LOG": str(report)}, timeout=480)
            status = report.read_text() if report.exists() else "no terminal"
            print(module, status, flush=True)
            if status.strip() != "complete":
                failed.append(module)
    if failed:
        sys.exit(f"Review modules {failed}")
    print(f"Completed {len(modules)} modules with {20*len(modules)} tickets")


if __name__ == "__main__":
    sys.exit(main())
