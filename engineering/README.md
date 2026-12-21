# Linux engineering practice

[First shift](shifts/day01.md) · [40-shift calendar](shifts/README.md) · [Learning path](../LEARNING-PATH.md) · [Migration procedures](migrations.md)

**1,040 exercises with 1,040 inline terminal screenshots.** The daily rotation provides 800 tasks. Eight specialist labs add 240. This collection builds on [620 earlier exercises](../workplace/README.md). Begin with the [account and permissions walkthrough](../workplace/accounts/README.md) if you are new to Bash.

## A day on call

| Time | Assignment on shift one | What to hand over |
|---|---|---|
| 08:00 | Assess a volume above its usage threshold | Measured usage and the projected effect of cleanup |
| 10:00 | Repair a broken release link | The old target and a verified replacement |
| 13:00 | Switch one simulated web route | Route comparison and a fallback file |
| 16:00 | Test a backup in a clean directory | A content check and matching digests |

![The first shift shows the busiest filesystem in a simulated usage report](shifts/screens/d01-01.png)

The shifts cover **40 recurring ticket types across four service teams**. Each day combines four tickets with five actions per ticket. Practice repeats with changed service names, measurements and ticket combinations. Some commands intentionally repeat. The service and account files are fixtures. The commands and screenshots show actual executions.

## Pick a specialist lab

Each page has 30 tasks in sequence. Every numbered task shows the command, a check and a terminal screenshot. The first three labs can be attempted independently. Complete Docker and PostgreSQL before the migrations.

| Lab | Example assignment | Finish when you can |
|---|---|---|
| [Git and GitHub](github.md) | Merge competing changes and inspect real Actions jobs | Revert without rewriting history and produce a release handoff |
| [Linux and systemd](linux.md) | Identify two units competing for one port | Recover the service and prove three requests succeeded |
| [Ansible](ansible.md) | Roll out a role to three local aliases | Reject an unsafe port and repair drift without touching the other hosts |
| [Docker](docker.md) | Diagnose a failed container candidate | Keep blue healthy and restore a worker queue |
| [PostgreSQL](postgres.md) | Resolve contention and restore orders | Compare every row, verify a role and test the next generated key |
| [Terraform](terraform.md) | Plan a scale change and an individual replacement | Check scope, state lineage and rollback using local resources |
| [Supabase](supabase.md) | Export application data from local Supabase into PostgreSQL | Verify RLS, download a private file and block an incomplete cutover |
| [Vercel to Linux](vercel.md) | Build and serve a Next.js application behind Nginx | Reject a 503, switch the route and roll back locally |

**Example from GitHub** · Find the jobs that ran in a successful workflow.

![A GitHub CLI query of workflow job results](screens/github-18.png)

**Example from Ansible** · Compare three hosts after a second deployment.

![Ansible reports three unchanged hosts](screens/ansible-18.png)

**Example from Docker** · Test the unready replacement without taking down the stable service.

![The replacement has a missing health endpoint](screens/docker-25.png)

**Example from PostgreSQL** · Compare the restored rows with the source in a deterministic order.

![Two matching PostgreSQL exports](screens/postgres-29.png)

## Run a lab

Use a fresh Ubuntu 24.04 VM, an ordinary user and Bash. Run only one specialist lab at a time. Never use your production Docker context or credentials. Read the selected page, including its cleanup block, before executing it. Many tasks intentionally fail a check inside an expected-error branch.

```bash
sudo apt update
sudo apt install git jq curl python3 openssl ca-certificates
git clone https://github.com/brosjsy/linux-administration-lab.git
cd linux-administration-lab
python3 -B engineering/shift.py 1
```

For RHEL or CentOS Stream, install the same basic utilities with `sudo dnf install git jq curl python3 openssl ca-certificates`. Server versions and package availability vary. The recorded exercises used isolated Ubuntu runners.

### Additional dependencies

- **Ansible** uses `ansible-core`. The playbook writes to private working directories. A handler records a reload instead of restarting a live service.
- **GitHub** uses [GitHub CLI](https://cli.github.com/) for read-only requests. The script runs with a fresh home directory. If already signed in, run `GH_TOKEN="$(gh auth token)" python3 -B engineering/run.py github` in a private shell with tracing off. A read-only token is sufficient. Local pushes go only to a temporary bare repository.
- **Linux** uses a disposable systemd VM with noninteractive sudo. The exercises launch temporary, resource-limited units and stop them. Do not change production sudo policy for this lab.
- **Docker, PostgreSQL, Supabase and Next.js** need a running [Docker Engine](https://docs.docker.com/engine/install/) with Compose v2 and local socket access. Confirm with `docker version` and `docker compose version`. The Supabase lab also needs Node.js 22+ and npm on the VM. Use an isolated VM without inbound public access and allow several GB for image pulls. Only use the generated practice data.
- **Terraform** uses the [Terraform CLI](https://developer.hashicorp.com/terraform/install) and built-in resources with local state. No cloud account is used.

### Automated replay

From the repository root, choose one page name. The runner creates a private directory, executes its setup, checks each command's exit status and expected output, then runs the cleanup block. Files persist across tasks but shell variables do not. Temporary files are discarded on completion. Docker image caches may remain.

```bash
python3 -B engineering/run.py ansible
# Other choices: github, linux, docker, postgres, terraform, supabase, vercel
```

### Manual practice

In a new Bash session, start outside any production checkout. Run this once before the specialist page's preparation block. Keep the same shell and working directory. Use a new directory for each run. These instructions also match the Docker resource names and unit names shown in the captures.

```bash
export PRACTICE="$(mktemp -d -t practice-XXXXXXXX)"
cd "$PRACTICE"
export LAB="$(basename "$PRACTICE")"
export NEXT_TELEMETRY_DISABLED=1
set -o pipefail
```

Stop on any unexpected error. Run the page's **Finish** commands in this same directory even after a failure. Close the shell and discard the disposable VM or remove only its practice files after recording your findings.

### Screenshot method and verification

The [capture helper](../terminal_capture.py) enters the displayed command into a live interactive Bash session on an Ubuntu 24.04 runner. It checks the exit status, records the output for validation and takes a screenshot of xterm when the next prompt appears. The terminal runs on a private Xvfb display. The green text identifies the lab account and host. The blue text shows the working directory. Your prompt, port numbers, timing and versions may differ. The hosted migration guide describes additional cloud steps that were not executed.

```bash
python3 -B engineering/run.py verify
python3 -B engineering/shift.py --verify
python3 -B workplace/verify.py
```

To regenerate examples in a disposable clone, install `xvfb xauth xdotool xclip util-linux xterm imagemagick fonts-dejavu-core` on Ubuntu. The next commands overwrite the matching local images and shift page. Use a clean workspace and private sample data.

```bash
xvfb-run -a -s '-screen 0 1800x2200x24' python3 -B engineering/run.py ansible --capture
xvfb-run -a -s '-screen 0 1800x2200x24' python3 -B engineering/shift.py 1 --generate --capture
```

### Prove readiness

For each lab, repeat the last incident unaided. Write down the symptom, customer impact, measured cause, command, expected result, actual result, rollback condition and remaining risk. Include your own redacted screenshot in your portfolio. Use the [incident report template](../capstones/REPORT.md). The reference captures demonstrate the exercise and do not certify work experience.
