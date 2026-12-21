"""Capture the setup blocks in a temporary clone of the public training lab."""
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from terminal_capture import terminal

clone = """git clone --depth 1 https://github.com/brosjsy/linux-administration-lab.git
cd linux-administration-lab
python3 workplace/run.py --check"""
practice = """python3 workplace/run.py 01 | sed -n '1,12p'"""
manual = """export REPO="$PWD"
export LAB="practice-$(date +%s)-$$"
export WORK="$(mktemp -d)"
cd "$WORK"
export HOME="$WORK"
set -o pipefail
pwd
whoami"""

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        env = dict(PATH=os.environ["PATH"], HOME=work, LC_ALL="C.UTF-8", TMPDIR=work)
        target = ROOT / "examples"
        repo = Path(work) / "linux-administration-lab"
        for name, cwd, command, expected in [
            ("clone", work, clone, "620 tickets"),
            ("practice", repo, practice, "01-01"),
            ("manual", repo, manual, work)
        ]:
            output = terminal(cwd, env, command, target / f"{name}.png")
            if expected not in output:
                raise RuntimeError(f"Unexpected result in {name}")
