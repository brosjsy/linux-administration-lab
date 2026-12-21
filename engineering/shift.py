"""Generate and run isolated on-call simulations. No root privileges required."""
import argparse
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile

ROOT = Path(__file__).resolve().parent
DIR = ROOT / "shifts"
cases = (ROOT / "rotation.txt").read_text().strip().split("\n\n")
assert len(cases) == 40
slots = ["08:00 Morning checks", "10:00 Support request", "13:00 Change window", "16:00 Handover"]
sites = ["dispatch", "billing", "catalog", "warehouse"]


def shift(day):
    site, index = divmod(day - 1, 10)
    name = sites[site]
    amount = 87 + (day * 7) % 12
    result = []
    for group in range(4):
        item = cases[10 * group + (index + (group + 1) * site) % 10]
        item = item.replace("@", name).replace("#", str(amount))
        item = item.replace("^!", "^"+str(amount-80)).replace(" !\n", " "+str(amount-80)+"\n")
        item = item.replace(" &\\n", " "+str(amount-20)+"\\n").replace(" &\n", " "+str(amount-20)+"\n")
        topic, setup, *tasks = item.splitlines()
        assert len(tasks) == 5
        folder = f"{name}-{day:02}-{group+1}"
        result.append((topic, f"mkdir {folder} && cd {folder}\n{setup}", [t.split("~") for t in tasks]))
    return name, result


def page(day, execute=False, capture=False):
    name, items = shift(day)
    title = f"Shift {day:02} · {name.title()}"
    text = [f"# {title}", "[Shift calendar](README.md) · [Engineering labs](../README.md)",
            "Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output."]
    for group, (topic, setup, tasks) in enumerate(items):
        text += ["## "+slots[group]+" · "+topic, "Prepare this simulated ticket.", "FENCEbash\n"+setup+"\nFENCE"]
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            def shell(cmd):
                p = sp.run(["bash","-eo","pipefail","-c",cmd], cwd=folder, text=True, timeout=15,
                           env=dict(HOME=work,PATH=os.environ["PATH"],LC_ALL="C.UTF-8"),
                           stdout=sp.PIPE, stderr=sp.STDOUT)
                if p.returncode:
                    raise RuntimeError((day, topic, cmd, p.stdout))
                return p.stdout.rstrip()
            if execute:
                shell(setup)
                folder = next(folder.iterdir())
            for i, (task, cmd, check) in enumerate(tasks, 1):
                n = f"d{day:02}-{5*group+i:02}"
                text += [f"### {n} · {task}", "FENCEbash\n"+cmd+"\nFENCE",
                         f"**Check** · Look for BKT{check}BKT in the output.",
                         f"![{name} · {task}](screens/{n}.png)"]
                if execute:
                    if capture:
                        import run
                        env = dict(HOME=work, PATH=os.environ["PATH"], LC_ALL="C.UTF-8")
                        out = run.capture(folder, env, n, cmd)
                    else:
                        out = shell(cmd)
                    if not capture and not args.generate:
                        print(n, task, "\n$ "+cmd+"\n"+out)
                    if not re.search(check, out, re.M):
                        raise ValueError((n, cmd, out, check))
    text.append("**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.")
    return "\n\n".join(text).replace("FENCE",chr(96)*3).replace("BKT",chr(96))+"\n"


def index():
    rows = ["# Forty days on the Linux operations team", "",
            "800 command exercises · 40 simulated shifts · 20 tasks per shift", "",
            "The same 40 ticket types recur across four service teams. Each shift combines four tickets with five actions each. Repetition is deliberate. Try later shifts without looking at the answer. Names, numerical inputs and ticket combinations vary. Times are an example workday.", "",
            "Use an ordinary account in a disposable Ubuntu VM with Bash, GNU core utilities, findutils, tar, gzip, diffutils, jq and Python 3. Start each shift in a new directory. No production service or system configuration is modified. Log, account, load and service samples are simulated. The commands operate on the supplied fixtures.", "",
            "Run BKTpython3 -B engineering/shift.py 1BKT from the repository root to replay a day. Substitute any number from 1 to 40. [How screenshots work](../README.md) · [Write your handover](../../capstones/REPORT.md)", "",
            "| Shift | Morning | Support | Change | Handover |", "|---|---|---|---|---|"]
    for day in range(1,41):
        name, cases_today = shift(day)
        rows.append(f"| [{day:02} {name}](day{day:02}.md) | "+" | ".join(x[0] for x in cases_today)+" |")
    return "\n".join(rows).replace("BKT",chr(96))+"\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("day", type=int, choices=range(1,41), nargs="?")
    cli.add_argument("--capture", action="store_true")
    cli.add_argument("--generate", action="store_true")
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    if args.generate:
        DIR.mkdir(exist_ok=True)
        (DIR/"README.md").write_text(index())
    if args.verify:
        import sys
        sys.path.insert(0,str(ROOT.parent/"workplace"))
        from verify import verify_png
        images = set()
        assert (DIR/"README.md").read_text() == index()
    for d in ([args.day] if args.day else range(1,41)):
        body = page(d, not args.verify, args.capture)
        path = DIR/f"day{d:02}.md"
        if args.generate:
            path.write_text(body)
        elif args.verify:
            assert body == path.read_text(), path
            for file in re.findall(r"\]\((screens/[^)]+)\)", body):
                images.add(verify_png(DIR/file))

        print(f"PASS shift {d:02} · 20 checks", flush=True)
    if args.verify:
        assert len(images) == (20 if args.day else 800)
        print(f"PASS {len(images)} unique screenshots")
