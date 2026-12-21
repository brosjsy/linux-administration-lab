"""Run one lab task in an interactive Bash terminal and photograph its window."""
import os
from pathlib import Path
import re
import shlex
import subprocess as sp
import tempfile
import time

# Readline accepts the exact exercise as a paste, including multiline commands.
# The terminal's cursor report lets us exclude only unused space below the prompt.
RC = r"""
set +H
set -eo pipefail
unset HISTFILE
PS1='\[\e[01;32m\]\u@\h\[\e[00m\]:\[\e[01;34m\]\w\[\e[00m\]\$ '
PS2='> '
PS0='\e]0;executing\a'
bind 'set enable-bracketed-paste on'
bind 'set enable-active-region off'
record_prompt() {
    local rc=$? cursor
    if [[ -e "$SHOT/armed" ]]; then
        printf '\033[6n'
        IFS= read -rs -d R -t 2 cursor || cursor=''
        printf '%s %s\n' "$rc" "$cursor" > "$SHOT/status"
    else
        printf '%s' "$WINDOWID" > "$SHOT/ready"
    fi
}
PROMPT_COMMAND=record_prompt
"""


def terminal(cwd, env, command, path, timeout=150):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(prefix="xterm-") as tmp:
        folder = Path(tmp)
        (folder / "command").write_text(command)
        (folder / "rc").write_text(RC)
        session = dict(env, DISPLAY=os.environ["DISPLAY"], SHOT=tmp, SHELL="/bin/bash",
                       TERM="xterm-256color", PAGER="cat", SYSTEMD_PAGER="cat",
                       COMPOSE_PROGRESS="plain", BUILDKIT_PROGRESS="plain")
        if "XAUTHORITY" in os.environ:
            session["XAUTHORITY"] = os.environ["XAUTHORITY"]
        log = folder / "tty"
        shell = "bash --noprofile --rcfile " + shlex.quote(str(folder / "rc")) + " -i"
        columns = 120 if path.name.startswith(("ansible-", "17-")) else 84
        args = ["xterm", "-fa", "DejaVu Sans Mono", "-fs", "15", "-b", "18",
                "-geometry", f"{columns}x64+0+0", "-bg", "#300a24", "-fg", "#eeeeec",
                "-xrm", "XTerm*color12: #729fcf", "-xrm", "XTerm*color10: #8ae234",
                "-u8", "-e", "script", "-qefc", shell, str(log)]
        with sp.Popen(args, cwd=cwd, env=session) as term:
            def wait_for(name, seconds):
                deadline = time.monotonic() + seconds
                while time.monotonic() < deadline and term.poll() is None:
                    if (folder / name).exists() and (folder / name).stat().st_size:
                        return (folder / name).read_text().strip()
                    time.sleep(.025)
                trace = log.read_text(errors="replace") if log.exists() else ""
                raise RuntimeError(f"{path.name} stopped before {name}: {trace[-800:]}")

            try:
                wid = wait_for("ready", 12)
                (folder / "armed").touch()
                # Use X11 primary selection only inside the private Xvfb display.
                sp.run(["xclip", "-selection", "primary", "-in", str(folder/"command")],
                       check=True, stdout=sp.DEVNULL, stderr=sp.DEVNULL, timeout=8)
                time.sleep(.06)
                sp.run(["xdotool", "windowfocus", "--sync", wid, "key",
                        "--delay", "55", "shift+Insert", "Return"], check=True, timeout=8)
                status = wait_for("status", timeout)
                if status.split()[0] != "0":
                    raise RuntimeError(f"{path.name}: return code {status.split()[0]}")
                time.sleep(.15)
                buf = log.read_bytes().decode(errors="replace")
                marker = "\033]0;executing\007"
                if marker not in buf:
                    raise RuntimeError(f"{path.name} missing shell start")
                output = buf.split(marker, 1)[1].split("\033[6n", 1)[0].replace(marker, "")
                output = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", output).replace("\r", "").rstrip()
                dims = sp.check_output(["xdotool", "getwindowgeometry", "--shell", wid], text=True)
                height = int(re.search(r"HEIGHT=(\d+)", dims)[1])
                width = int(re.search(r"WIDTH=(\d+)", dims)[1])
                report = re.search(r"\[(\d+);", status)
                rows = int(report[1]) if report else 64
                if rows >= 64:
                    raise RuntimeError(f"{path.name}: review height ({rows} rows)")
                # Keep one spare row below the prompt, even for short sessions.
                pixels = (height - 36) * (rows + 1) // 64 + 36
                sp.run(["import", "-silent", "-window", wid, "-crop",
                        f"{width}x{min(pixels,height)}+0+0", "-depth", "8",
                        "-strip", str(path.resolve())], check=True)
                if path.stat().st_size < 5000:
                    raise ValueError(f"{path.name}: empty capture")
                return output
            finally:
                term.terminate()
