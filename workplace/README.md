# Linux workplace exercises

31 modules · 20 assignments per module · 620 command solutions and 620 terminal screenshots

**First login** · [Compare a regular Linux account on Ubuntu, CentOS Stream and Red Hat UBI](accounts/README.md). See the same commands and their output on all three, then open any module for inline screenshots.

![Ubuntu Bash session showing the username, groups, home directory and shell](accounts/ubuntu-account.png)

Choose a module, run its preparation block once and work down the page. Each ticket has a command, a check and an inline terminal capture. For practice, try to solve the ticket from its title before reading the answer. Save the command you used, your result and what you would tell the requester.

For longer sessions, try [40 simulated shifts](../engineering/shifts/README.md) or [eight engineering labs](../engineering/README.md).

| Module | Open the 20 tickets | Background | First screenshot |
|---|---|---|---|
| 01 | [Filesystem and navigation](cases/01.md) | [Lesson](../docs/01-basics.md) | [01-01](screens/01-01.png) |
| 02 | [Users, groups and sudo](cases/02.md) | [Lesson](../docs/02-users-groups.md) | [02-01](screens/02-01.png) |
| 03 | [Permissions and ACLs](cases/03.md) | [Lesson](../docs/03-permissions.md) | [03-01](screens/03-01.png) |
| 04 | [Processes and systemd](cases/04.md) | [Lesson](../docs/04-processes-services.md) | [04-01](screens/04-01.png) |
| 05 | [Debian package management](cases/05.md) | [Lesson](../docs/05-packages.md) | [05-01](screens/05-01.png) |
| 06 | [Storage and LVM](cases/06.md) | [Lesson](../docs/06-storage-lvm.md) | [06-01](screens/06-01.png) |
| 07 | [Networking](cases/07.md) | [Lesson](../docs/07-networking.md) | [07-01](screens/07-01.png) |
| 08 | [SSH client and access policy](cases/08.md) | [Lesson](../docs/08-ssh-hardening.md) | [08-01](screens/08-01.png) |
| 09 | [Firewall review](cases/09.md) | [Lesson](../docs/09-firewall.md) | [09-01](screens/09-01.png) |
| 10 | [Logs and monitoring](cases/10.md) | [Lesson](../docs/10-logs-monitoring.md) | [10-01](screens/10-01.png) |
| 11 | [Scheduling basics](cases/11.md) | [Lesson](../docs/11-scheduling.md) | [11-01](screens/11-01.png) |
| 12 | [Backup and restore](cases/12.md) | [Lesson](../docs/12-backup.md) | [12-01](screens/12-01.png) |
| 13 | [Infrastructure services](cases/13.md) | [Lesson](../docs/13-infra-services.md) | [13-01](screens/13-01.png) |
| 14 | [Directory services](cases/14.md) | [Lesson](../docs/14-directory-services.md) | [14-01](screens/14-01.png) |
| 15 | [Bash scripting](cases/15.md) | [Lesson](../docs/15-bash-scripting.md) | [15-01](screens/15-01.png) |
| 16 | [Cron reliability](cases/16.md) | [Lesson](../docs/16-cron-scenarios.md) | [16-01](screens/16-01.png) |
| 17 | [Ansible fleet automation](cases/17.md) | [Lesson](../docs/17-ansible.md) | [17-01](screens/17-01.png) |
| 18 | [Linux hardening review](cases/18.md) | [Lesson](../docs/18-hardening.md) | [18-01](screens/18-01.png) |
| 19 | [SELinux and AppArmor](cases/19.md) | [Lesson](../docs/19-selinux-apparmor.md) | [19-01](screens/19-01.png) |
| 20 | [Audit trails and file integrity](cases/20.md) | [Lesson](../docs/20-audit-integrity.md) | [20-01](screens/20-01.png) |
| 21 | [TLS certificates](cases/21.md) | [Lesson](../docs/21-tls-certificates.md) | [21-01](screens/21-01.png) |
| 22 | [Docker operations](cases/22.md) | [Lesson](../docs/22-containers.md) | [22-01](screens/22-01.png) |
| 23 | [Prometheus and alert triage](cases/23.md) | [Lesson](../docs/23-monitoring.md) | [23-01](screens/23-01.png) |
| 24 | [Boot and recovery](cases/24.md) | [Lesson](../docs/24-boot-recovery.md) | [24-01](screens/24-01.png) |
| 25 | [Performance and resource limits](cases/25.md) | [Lesson](../docs/25-performance-tuning.md) | [25-01](screens/25-01.png) |
| 26 | [Python for operations](cases/26.md) | [Lesson](../docs/26-python-operations.md) | [26-01](screens/26-01.png) |
| 27 | [PostgreSQL backup and recovery](cases/27.md) | [Lesson](../docs/27-postgresql-recovery.md) | [27-01](screens/27-01.png) |
| 28 | [Virtualization and provisioning](cases/28.md) | [Lesson](../docs/28-virtualization.md) | [28-01](screens/28-01.png) |
| 29 | [Kubernetes operations](cases/29.md) | [Lesson](../docs/29-kubernetes.md) | [29-01](screens/29-01.png) |
| 30 | [Git and continuous integration](cases/30.md) | [Lesson](../docs/30-git-ci.md) | [30-01](screens/30-01.png) |
| 31 | [Database administration](cases/31.md) | [Lesson](../lab/databases/README.md) | [31-01](screens/31-01.png) |

## Setup

Use a disposable Ubuntu 24.04 lab host. Many exercises work unprivileged with only standard Linux utilities. Use a fresh clone or open the repository root in an existing clone. Start with a low-dependency module.

```bash
git clone https://github.com/brosjsy/linux-administration-lab.git
cd linux-administration-lab
python3 workplace/run.py --check
python3 workplace/run.py 01
```

The first Python command checks numbering and shell syntax without running the solutions. The second runs the 20 filesystem exercises in a new temporary directory. Replace 01 with a two-digit module number. Only run code you have reviewed. The helper uses Bash with exit-on-error and pipefail. It resets the environment between commands, keeps the module's files and removes the working directory on exit.

### Manual practice

Begin in the repository root for each module. Use a separate Bash session for your practice directory. Run the module's preparation block, then return to the practice directory before each ticket. Commands that change directory in the examples run in a subshell in the automated lab. For a manual run, put them in parentheses or return to the previous directory before continuing.

```bash
export REPO="$PWD"
export LAB="practice-$(date +%s)-$$"
export WORK="$(mktemp -d)"
cd "$WORK"
export HOME="$WORK"
set -o pipefail
```

Use local Docker with an ordinary authorized lab account. These exercises do not require your personal cloud credentials or kubeconfig. If a command fails, inspect the output before retrying. When finished, exit that practice shell. Remove only the new temporary directory once you have saved your evidence.

### Dependencies

Install only the packages needed for your chosen module. On a clean Ubuntu lab guest run `sudo apt-get update` first. These packages include services, so use a separate guest.

| Modules | Additional tools on the lab host |
|---|---|
| 01–05 | Bash, GNU coreutils, file, sudo, acl, passwd, procps, util-linux, systemd and APT |
| 06–09 | e2fsprogs, lvm2, iproute2, iputils-ping, openssh-client, nftables and permission for a disposable network namespace in 09-19 |
| 10–16 | logrotate, cron, rsync, bind9-utils, samba-common-bin, ldap-utils and shellcheck |
| 17–21 | ansible-core, apparmor, apparmor-utils, policycoreutils, selinux-utils, auditd and openssl |
| 22–27 | [Docker Engine and Compose](../docs/22-containers.md), curl, Python 3.10+, procps, systemd and common GNU tools |
| 28 | libvirt-clients with the test driver and qemu-utils |
| 29 | [kind and kubectl](../docs/29-kubernetes.md), local Docker and enough capacity for a one-node cluster |
| 30–31 | Git, SQLite CLI, Python 3 and Docker for the final four database tasks |

```bash
sudo apt-get install -y acl file e2fsprogs lvm2 iproute2 iputils-ping openssh-client nftables
sudo apt-get install -y logrotate cron rsync bind9-utils samba-common-bin ldap-utils shellcheck
sudo apt-get install -y ansible-core apparmor-utils policycoreutils selinux-utils auditd openssl
sudo apt-get install -y curl python3 procps libvirt-clients qemu-utils git sqlite3
```

The runner uses host tools for systemd, scheduling, disk images and read-only kernel checks. In a restricted container some host checks cannot run. Module 09 checks nftables syntax with noninteractive sudo in an isolated network namespace. Use an authorized lab host with that ability. Avoid changing your normal sudo policy for this exercise.

### Evidence and cleanup

The captures come from Bash commands on disposable Ubuntu GitHub runners. The [capture helper](run.py) collects the actual output and displays it with the command and exit status in xterm. An expected failure can be part of a successful exercise, such as a rejected SQL insert or a simulated HTTP 503. Some commands deliberately show a summary or selected lines. A zero exit status only reports the command outcome. Use the written check to interpret the result.

The account lists, service incidents, policy proposals and directory records use synthetic fixtures. Module 28 uses libvirt's test driver and real temporary qcow2 files. Module 29 uses a local kind cluster. No corporate systems are involved. Identifiers, timings, file sizes and package versions vary between runs.

The last tickets in 22, 27 and 29 remove their own Docker or kind resources. If you interrupt a manual exercise, confirm the lab name against `docker ps -a` or `kind get clusters` before removing that specific resource. Use `docker rm -fv "$LAB"` for the container in 22 or 27, or `kind delete cluster --name "$LAB" --kubeconfig "$WORK/config"` for 29. The temporary image tag for 22 or 29 is `$LAB:demo`.

To reproduce captures in a disposable copy with xterm, Xvfb, xauth, DejaVu Sans Mono and ImageMagick installed, run the following from the repository root. This replaces the selected local screenshots. Inspect output for private information before sharing captures from a different host.

```bash
xvfb-run -a -s '-screen 0 1700x1000x24' python3 workplace/run.py --capture 01
```

[Learning path](../LEARNING-PATH.md) · [Incident report template](../capstones/REPORT.md) · [Six capstones](../capstones/README.md)
