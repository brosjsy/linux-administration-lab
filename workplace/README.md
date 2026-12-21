# Linux workplace exercises

[Setup](#setup) · [31 modules](#choose-a-module) · [Ubuntu screenshots](#ubuntu-screenshots) · [Dependencies](#dependencies)

31 modules · 20 assignments each · 620 commands with terminal screenshots

**First login** · [Compare a regular Linux account on Ubuntu, CentOS Stream and Red Hat UBI](accounts/README.md). See the same commands and their output on all three, then open any module for inline screenshots.

![Ubuntu Bash session showing the username, groups, home directory and shell](accounts/ubuntu-account.png)

**Read the prompt.** The text before `@` is the account. The machine name follows it. The blue path shows the working directory. Here `~` means the lab home directory. Type the command after `$`. The next prompt appears when Bash is ready again. A command like `mkdir` may succeed without printing a message.

The examples below run as `runner` on temporary Ubuntu machines. The account example above runs as `joseph`. Expect your own username, hostname and directory.

In the first module, `ls -A inbox` shows the hidden file `.hold` alongside the ordinary files.

![Ubuntu showing the ls command, hidden approval file and next prompt](screens/01-02.png)

Run a module's preparation block once, then work down the page. Try each task before reading its solution.

For longer sessions, try [40 simulated shifts](../engineering/shifts/README.md) or [eight engineering labs](../engineering/README.md).

## Choose a module

| Module | Exercises and screenshots | Background |
|---|---|---|
| 01 | [Filesystem and navigation](cases/01.md) | [Lesson](../docs/01-basics.md) |
| 02 | [Users, groups and sudo](cases/02.md) | [Lesson](../docs/02-users-groups.md) |
| 03 | [Permissions and ACLs](cases/03.md) | [Lesson](../docs/03-permissions.md) |
| 04 | [Processes and systemd](cases/04.md) | [Lesson](../docs/04-processes-services.md) |
| 05 | [Debian package management](cases/05.md) | [Lesson](../docs/05-packages.md) |
| 06 | [Storage and LVM](cases/06.md) | [Lesson](../docs/06-storage-lvm.md) |
| 07 | [Networking](cases/07.md) | [Lesson](../docs/07-networking.md) |
| 08 | [SSH client and access policy](cases/08.md) | [Lesson](../docs/08-ssh-hardening.md) |
| 09 | [Firewall review](cases/09.md) | [Lesson](../docs/09-firewall.md) |
| 10 | [Logs and monitoring](cases/10.md) | [Lesson](../docs/10-logs-monitoring.md) |
| 11 | [Scheduling basics](cases/11.md) | [Lesson](../docs/11-scheduling.md) |
| 12 | [Backup and restore](cases/12.md) | [Lesson](../docs/12-backup.md) |
| 13 | [Infrastructure services](cases/13.md) | [Lesson](../docs/13-infra-services.md) |
| 14 | [Directory services](cases/14.md) | [Lesson](../docs/14-directory-services.md) |
| 15 | [Bash scripting](cases/15.md) | [Lesson](../docs/15-bash-scripting.md) |
| 16 | [Cron reliability](cases/16.md) | [Lesson](../docs/16-cron-scenarios.md) |
| 17 | [Ansible fleet automation](cases/17.md) | [Lesson](../docs/17-ansible.md) |
| 18 | [Linux hardening review](cases/18.md) | [Lesson](../docs/18-hardening.md) |
| 19 | [SELinux and AppArmor](cases/19.md) | [Lesson](../docs/19-selinux-apparmor.md) |
| 20 | [Audit trails and file integrity](cases/20.md) | [Lesson](../docs/20-audit-integrity.md) |
| 21 | [TLS certificates](cases/21.md) | [Lesson](../docs/21-tls-certificates.md) |
| 22 | [Docker operations](cases/22.md) | [Lesson](../docs/22-containers.md) |
| 23 | [Prometheus and alert triage](cases/23.md) | [Lesson](../docs/23-monitoring.md) |
| 24 | [Boot and recovery](cases/24.md) | [Lesson](../docs/24-boot-recovery.md) |
| 25 | [Performance and resource limits](cases/25.md) | [Lesson](../docs/25-performance-tuning.md) |
| 26 | [Python for operations](cases/26.md) | [Lesson](../docs/26-python-operations.md) |
| 27 | [PostgreSQL backup and recovery](cases/27.md) | [Lesson](../docs/27-postgresql-recovery.md) |
| 28 | [Virtualization and provisioning](cases/28.md) | [Lesson](../docs/28-virtualization.md) |
| 29 | [Kubernetes operations](cases/29.md) | [Lesson](../docs/29-kubernetes.md) |
| 30 | [Git and continuous integration](cases/30.md) | [Lesson](../docs/30-git-ci.md) |
| 31 | [Database administration](cases/31.md) | [Lesson](../lab/databases/README.md) |

## Setup

Use a disposable Ubuntu 24.04 lab host. Many exercises work unprivileged with only standard Linux utilities. Use a fresh clone or open the repository root in an existing clone. Start with a low-dependency module.

Run these commands in Bash. The last one checks the numbering and syntax of all 620 tasks without running them.

```bash
git clone --depth 1 https://github.com/brosjsy/linux-administration-lab.git
cd linux-administration-lab
python3 workplace/run.py --check
```

![Ubuntu cloning the public lab and checking the workbook](examples/clone.png)

Run the first module after reviewing it. This example shows the first twelve lines. Remove `| sed -n '1,12p'` for the full results.

```bash
python3 workplace/run.py 01 | sed -n '1,12p'
```

![The first module running in an interactive Ubuntu shell](examples/practice.png)

Change `01` to another two-digit module number. The runner shares the practice files across tasks and starts a fresh Bash process for each command. A new run uses a new directory.

### Manual practice

Begin in the repository root for each module. Use a separate Bash session for your practice directory. Run the module's preparation block, then return to the practice directory before each ticket. Commands that change directory in the examples run in a subshell in the automated lab. For a manual run, put them in parentheses or return to the previous directory before continuing.

```bash
export REPO="$PWD"
export LAB="practice-$(date +%s)-$$"
export WORK="$(mktemp -d)"
cd "$WORK"
export HOME="$WORK"
set -o pipefail
pwd
whoami
```

The exports normally finish silently. `pwd` prints the temporary path and `whoami` prints your username.

![Ubuntu showing the manual workspace path and username](examples/manual.png)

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

The [capture helper](../terminal_capture.py) enters each command in interactive Bash running inside xterm on Ubuntu 24.04. It waits for the prompt to return and saves the terminal window. The text is the shell's own output. Some exercises use filters such as `head` or `grep` to select the relevant lines. An expected failure, such as a rejected database insert, can be a successful test. Compare the output with the written check.

The account lists, service incidents, policy proposals and directory records use synthetic fixtures. Module 28 uses libvirt's test driver and real temporary qcow2 files. Module 29 uses a local kind cluster. No corporate systems are involved. Identifiers, timings, file sizes and package versions vary between runs.

The last tickets in 22, 27 and 29 remove their own Docker or kind resources. If you interrupt a manual exercise, confirm the lab name against `docker ps -a` or `kind get clusters` before removing that specific resource. Use `docker rm -fv "$LAB"` for the container in 22 or 27, or `kind delete cluster --name "$LAB" --kubeconfig "$WORK/config"` for 29. The temporary image tag for 22 or 29 is `$LAB:demo`.

To reproduce captures in a disposable copy with xterm, Xvfb, xauth, xclip, xdotool, util-linux, DejaVu Sans Mono and ImageMagick installed, run the following from the repository root. This replaces the selected local screenshots. Inspect output for private information before sharing captures from a different host.

```bash
xvfb-run -a -s '-screen 0 1800x2200x24' python3 workplace/run.py --capture 01
```

[Learning path](../LEARNING-PATH.md) · [Incident report template](../capstones/REPORT.md) · [Six capstones](../capstones/README.md)

## Ubuntu screenshots

These are the first tasks in all 31 modules. Each module title opens its full set of 20 commands and results.

### 01 · [Filesystem and navigation](cases/01.md)

Identify the active release · [Lesson](../docs/01-basics.md) · [All 20 tasks](cases/01.md)

![01-01 · Identify the active release in Ubuntu Bash](screens/01-01.png)

### 02 · [Users, groups and sudo](cases/02.md)

Confirm the local administrative UID · [Lesson](../docs/02-users-groups.md) · [All 20 tasks](cases/02.md)

![02-01 · Confirm the local administrative UID in Ubuntu Bash](screens/02-01.png)

### 03 · [Permissions and ACLs](cases/03.md)

Record the baseline permissions · [Lesson](../docs/03-permissions.md) · [All 20 tasks](cases/03.md)

![03-01 · Record the baseline permissions in Ubuntu Bash](screens/03-01.png)

### 04 · [Processes and systemd](cases/04.md)

Identify the init process · [Lesson](../docs/04-processes-services.md) · [All 20 tasks](cases/04.md)

![04-01 · Identify the init process in Ubuntu Bash](screens/04-01.png)

### 05 · [Debian package management](cases/05.md)

Confirm the operating system · [Lesson](../docs/05-packages.md) · [All 20 tasks](cases/05.md)

![05-01 · Confirm the operating system in Ubuntu Bash](screens/05-01.png)

### 06 · [Storage and LVM](cases/06.md)

Check filesystem capacity · [Lesson](../docs/06-storage-lvm.md) · [All 20 tasks](cases/06.md)

![06-01 · Check filesystem capacity in Ubuntu Bash](screens/06-01.png)

### 07 · [Networking](cases/07.md)

Check loopback state · [Lesson](../docs/07-networking.md) · [All 20 tasks](cases/07.md)

![07-01 · Check loopback state in Ubuntu Bash](screens/07-01.png)

### 08 · [SSH client and access policy](cases/08.md)

Check the OpenSSH build · [Lesson](../docs/08-ssh-hardening.md) · [All 20 tasks](cases/08.md)

![08-01 · Check the OpenSSH build in Ubuntu Bash](screens/08-01.png)

### 09 · [Firewall review](cases/09.md)

Count proposed exceptions · [Lesson](../docs/09-firewall.md) · [All 20 tasks](cases/09.md)

![09-01 · Count proposed exceptions in Ubuntu Bash](screens/09-01.png)

### 10 · [Logs and monitoring](cases/10.md)

Check evidence length · [Lesson](../docs/10-logs-monitoring.md) · [All 20 tasks](cases/10.md)

![10-01 · Check evidence length in Ubuntu Bash](screens/10-01.png)

### 11 · [Scheduling basics](cases/11.md)

Draft a daily inventory job · [Lesson](../docs/11-scheduling.md) · [All 20 tasks](cases/11.md)

![11-01 · Draft a daily inventory job in Ubuntu Bash](screens/11-01.png)

### 12 · [Backup and restore](cases/12.md)

Record source size · [Lesson](../docs/12-backup.md) · [All 20 tasks](cases/12.md)

![12-01 · Record source size in Ubuntu Bash](screens/12-01.png)

### 13 · [Infrastructure services](cases/13.md)

Check the primary zone · [Lesson](../docs/13-infra-services.md) · [All 20 tasks](cases/13.md)

![13-01 · Check the primary zone in Ubuntu Bash](screens/13-01.png)

### 14 · [Directory services](cases/14.md)

Count proposed directory entries · [Lesson](../docs/14-directory-services.md) · [All 20 tasks](cases/14.md)

![14-01 · Count proposed directory entries in Ubuntu Bash](screens/14-01.png)

### 15 · [Bash scripting](cases/15.md)

Enable strict error handling · [Lesson](../docs/15-bash-scripting.md) · [All 20 tasks](cases/15.md)

![15-01 · Enable strict error handling in Ubuntu Bash](screens/15-01.png)

### 16 · [Cron reliability](cases/16.md)

Reproduce a minimal cron environment · [Lesson](../docs/16-cron-scenarios.md) · [All 20 tasks](cases/16.md)

![16-01 · Reproduce a minimal cron environment in Ubuntu Bash](screens/16-01.png)

### 17 · [Ansible fleet automation](cases/17.md)

Confirm controller version · [Lesson](../docs/17-ansible.md) · [All 20 tasks](cases/17.md)

![17-01 · Confirm controller version in Ubuntu Bash](screens/17-01.png)

### 18 · [Linux hardening review](cases/18.md)

Record platform release · [Lesson](../docs/18-hardening.md) · [All 20 tasks](cases/18.md)

![18-01 · Record platform release in Ubuntu Bash](screens/18-01.png)

### 19 · [SELinux and AppArmor](cases/19.md)

Identify the SELinux runtime state · [Lesson](../docs/19-selinux-apparmor.md) · [All 20 tasks](cases/19.md)

![19-01 · Identify the SELinux runtime state in Ubuntu Bash](screens/19-01.png)

### 20 · [Audit trails and file integrity](cases/20.md)

Create a trusted baseline · [Lesson](../docs/20-audit-integrity.md) · [All 20 tasks](cases/20.md)

![20-01 · Create a trusted baseline in Ubuntu Bash](screens/20-01.png)

### 21 · [TLS certificates](cases/21.md)

Check the TLS toolkit version · [Lesson](../docs/21-tls-certificates.md) · [All 20 tasks](cases/21.md)

![21-01 · Check the TLS toolkit version in Ubuntu Bash](screens/21-01.png)

### 22 · [Docker operations](cases/22.md)

Record engine versions · [Lesson](../docs/22-containers.md) · [All 20 tasks](cases/22.md)

![22-01 · Record engine versions in Ubuntu Bash](screens/22-01.png)

### 23 · [Prometheus and alert triage](cases/23.md)

Identify the scrape interval · [Lesson](../docs/23-monitoring.md) · [All 20 tasks](cases/23.md)

![23-01 · Identify the scrape interval in Ubuntu Bash](screens/23-01.png)

### 24 · [Boot and recovery](cases/24.md)

Identify the running kernel · [Lesson](../docs/24-boot-recovery.md) · [All 20 tasks](cases/24.md)

![24-01 · Identify the running kernel in Ubuntu Bash](screens/24-01.png)

### 25 · [Performance and resource limits](cases/25.md)

Count available CPU threads · [Lesson](../docs/25-performance-tuning.md) · [All 20 tasks](cases/25.md)

![25-01 · Count available CPU threads in Ubuntu Bash](screens/25-01.png)

### 26 · [Python for operations](cases/26.md)

Check Python compatibility · [Lesson](../docs/26-python-operations.md) · [All 20 tasks](cases/26.md)

![26-01 · Check Python compatibility in Ubuntu Bash](screens/26-01.png)

### 27 · [PostgreSQL backup and recovery](cases/27.md)

Record the client version · [Lesson](../docs/27-postgresql-recovery.md) · [All 20 tasks](cases/27.md)

![27-01 · Record the client version in Ubuntu Bash](screens/27-01.png)

### 28 · [Virtualization and provisioning](cases/28.md)

Confirm the management endpoint · [Lesson](../docs/28-virtualization.md) · [All 20 tasks](cases/28.md)

![28-01 · Confirm the management endpoint in Ubuntu Bash](screens/28-01.png)

### 29 · [Kubernetes operations](cases/29.md)

Check the cluster context · [Lesson](../docs/29-kubernetes.md) · [All 20 tasks](cases/29.md)

![29-01 · Check the cluster context in Ubuntu Bash](screens/29-01.png)

### 30 · [Git and continuous integration](cases/30.md)

Verify repository cleanliness · [Lesson](../docs/30-git-ci.md) · [All 20 tasks](cases/30.md)

![30-01 · Verify repository cleanliness in Ubuntu Bash](screens/30-01.png)

### 31 · [Database administration](cases/31.md)

Check the local SQL engine · [Lesson](../lab/databases/README.md) · [All 20 tasks](cases/31.md)

![31-01 · Check the local SQL engine in Ubuntu Bash](screens/31-01.png)

[Back to the modules](#choose-a-module) · [Setup](#setup)
