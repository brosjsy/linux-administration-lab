# Linux Administration Lab

Hands-on Linux system administration lab, from the first login to securing, automating and recovering servers like a professional.
Every module has commands, the reasoning behind them and a check; the lab also includes tested Bash scripts, Ansible playbooks for managing many servers, troubleshooting runbooks and 40 real-world scenarios.

**Author:** Joseph Olawoyin, MSc Information Security student, ITMO University, Saint Petersburg, Russia
**Lab environment:** Ubuntu Server 24.04 LTS and Rocky Linux 9 (VirtualBox / Vagrant, see `lab/Vagrantfile`)
**Start here:** [LEARNING-PATH.md](LEARNING-PATH.md) | [scenarios/](scenarios/README.md) | [5,037-task library](tasks/README.md)

## [1,040 new exercises with inline terminal screenshots](engineering/README.md)

[Start your first shift](engineering/shifts/day01.md) · [40-day calendar](engineering/shifts/README.md) · [Migration runbooks](engineering/migrations.md)

Practice **800 tasks across 40 simulated shifts** and **240 engineering exercises**. Each command has a check and a screenshot directly underneath. The shifts reuse common incidents with different services and sample data.

| Release engineering | Operations | Migration |
|---|---|---|
| [Git and GitHub](engineering/github.md) | [Ansible](engineering/ansible.md) | [Supabase to PostgreSQL](engineering/supabase.md) |
| [Docker](engineering/docker.md) | [PostgreSQL](engineering/postgres.md) | [Vercel to Linux](engineering/vercel.md) |
| [Terraform](engineering/terraform.md) | [Linux service recovery](engineering/linux.md) | [Full Supabase cutover](engineering/migrations.md) |

**From the lab** · Verify that a reporting role can see its own region and no rows from the other region.

![Supabase migration exercise showing the restored row security test](engineering/screens/supabase-22.png)

## [620 workplace tasks with command solutions and screenshots](workplace/README.md)

Each of the 31 modules includes 20 workplace tickets. Start with [file management](workplace/cases/01.md), [Docker operations](workplace/cases/22.md), [Kubernetes](workplace/cases/29.md) or [databases](workplace/cases/31.md). Each exercise shows a live Ubuntu terminal screenshot and explains how to check the result. [Preview a terminal session from each module](workplace/README.md#ubuntu-screenshots).

[See a Linux account on Ubuntu, CentOS Stream and Red Hat UBI](workplace/accounts/README.md) · [Setup guide](workplace/README.md#setup) · [Screenshot gallery](workplace/screens/) · [Example HTTP 503 capture](workplace/screens/22-14.png)

## [Six company-inspired capstones](capstones/README.md)

Practice on synthetic data in local labs. These independent exercises cover [Google availability](capstones/01-google.md), [SpaceX build logs](capstones/02-spacex.md), [Mercedes-Benz inventory](capstones/03-mercedes.md), [Sber support tickets](capstones/04-sber.md), [Wells Fargo access reviews](capstones/05-wells-fargo.md) and [Amazon dispatch](capstones/06-amazon.md).

[Set up five databases](lab/databases/README.md) · [Install PostgreSQL on Ubuntu](lab/databases/postgres-host.md) · [Write an incident report](capstones/REPORT.md)

## [Linux operations portfolio](lab/ops/README.md)

[Deploy a Docker service](docs/22-containers.md), [diagnose a 503 with Prometheus](docs/23-monitoring.md) and [verify a PostgreSQL restore](docs/27-postgresql-recovery.md). Follow the [role guide](lab/ops/README.md) for administrator and engineering tracks, prerequisites and an incident report template.

## Modules (beginner to professional)

| # | Level | Module | Key tools |
|---|-------|--------|-----------|
| 01 | L1 | [Filesystem, navigation and help](docs/01-basics.md) | `ls`, `find`, `grep`, `less`, `man`, FHS |
| 02 | L1 | [Users, groups and sudo](docs/02-users-groups.md) | `useradd`, `usermod`, `chage`, `visudo` |
| 03 | L1 | [Permissions and ACLs](docs/03-permissions.md) | `chmod`, `chown`, SUID/SGID/sticky, `setfacl` |
| 04 | L1 | [Processes and services](docs/04-processes-services.md) | `ps`, `top`, `kill`, `systemctl`, unit files |
| 05 | L1 | [Package management](docs/05-packages.md) | `apt`, `dnf`, `rpm`, `dpkg` |
| 06 | L2 | [Storage and LVM](docs/06-storage-lvm.md) | `lsblk`, `fdisk`, `mkfs`, `/etc/fstab`, LVM |
| 07 | L2 | [Networking](docs/07-networking.md) | `ip`, `ss`, `nmcli`, `netplan`, `dig`, `tcpdump` |
| 08 | L2 | [SSH and hardening](docs/08-ssh-hardening.md) | keys, `sshd_config`, `fail2ban` |
| 09 | L2 | [Firewall](docs/09-firewall.md) | `ufw`, `firewalld`, `nftables` |
| 10 | L2 | [Logs and monitoring basics](docs/10-logs-monitoring.md) | `journalctl`, `logrotate`, `vmstat`, `iostat` |
| 11 | L1 | [Scheduling basics](docs/11-scheduling.md) | `cron`, `systemd` timers |
| 12 | L2 | [Backup and restore](docs/12-backup.md) | `tar`, `rsync`, restore testing |
| 13 | L3 | [Infrastructure services](docs/13-infra-services.md) | DNS (BIND), DHCP (Kea), Samba, NFS, Nginx |
| 14 | L3 | [Directory services](docs/14-directory-services.md) | LDAP, FreeIPA, AD join (`realmd`, `sssd`) |
| 15 | L2 | [Bash scripting](docs/15-bash-scripting.md) | functions, exit codes, `set -euo pipefail` |
| 16 | L2 | [Cron in practice: 11 scenarios](docs/16-cron-scenarios.md) | `crontab`, `/etc/cron.d`, `flock`, anacron, timers |
| 17 | L3 | [Ansible: managing many servers](docs/17-ansible.md) | inventory, playbooks, handlers, `--check --diff` |
| 18 | L4 | [Linux hardening](docs/18-hardening.md) | CIS-style checklist, `sysctl`, PAM, Lynis |
| 19 | L3 | [SELinux and AppArmor](docs/19-selinux-apparmor.md) | `semanage`, `restorecon`, `aa-status` |
| 20 | L3 | [Auditing and file integrity](docs/20-audit-integrity.md) | `auditd`, `ausearch`, AIDE, Lynis |
| 21 | L3 | [TLS certificates](docs/21-tls-certificates.md) | `openssl`, `certbot` |
| 22 | L3 | [Containers](docs/22-containers.md) | Docker, Podman, Compose |
| 23 | L4 | [Monitoring: Zabbix and Prometheus](docs/23-monitoring.md) | `zabbix-agent2`, `node_exporter`, alert rules |
| 24 | L4 | [Boot and recovery](docs/24-boot-recovery.md) | GRUB, rescue, root password reset, `fsck` |
| 25 | L4 | [Performance and limits](docs/25-performance-tuning.md) | USE method, `ulimit`, cgroups, `tuned` |
| 26 | L2 | [Python health checks](docs/26-python-operations.md) | HTTP, exit codes, unittest |
| 27 | L3 | [PostgreSQL recovery](docs/27-postgresql-recovery.md) | pg_dump, pg_restore, data verification |
| 28 | L3 | [Virtualization and first boot](docs/28-virtualization.md) | KVM, libvirt, cloud-init, systemd |
| 29 | L4 | [Kubernetes rollout and rollback](docs/29-kubernetes.md) | kind, kubectl, probes, events |
| 30 | L3 | [Git change review and CI](docs/30-git-ci.md) | regression tests, diff, revert |
| 31 | L3 | [Database setup and recovery](lab/databases/README.md) | SQLite, PostgreSQL, MySQL, Redis, MongoDB |

Levels: **L1** beginner, **L2** junior admin / on-duty engineer, **L3** admin, **L4** professional.

## Task library: 5,037 Linux tasks with example commands

[`tasks/`](tasks/README.md) holds 5,037 practical tasks in 43 categories, each with level (L1 to L4), distro, an example command and a short explanation: systemd services, packages, users, permissions, find, grep and log analysis, journalctl, cron and systemd timers, storage and LVM, networking, DNS, firewalls, SSH, hardening, auditd, SELinux, Ansible, containers, web servers, databases, file servers, TLS, monitoring, KVM, boot and performance, troubleshooting tickets.

Search it three ways:
- **Browser:** open [`tasks/search.html`](tasks/search.html) (works offline, filters by level, category and distro, one-click copy)
- **Terminal:** `bash scripts/task_search.sh nginx reload`, `bash scripts/task_search.sh -d rhel firewall 443`
- **GitHub:** per-category tables in [`tasks/by-category/`](tasks/by-category/), plus `tasks.json`, `tasks.csv`, `tasks.tsv`

The library is generated by [`tools/generate_tasks.py`](tools/generate_tasks.py); every shell command passes `bash -n`, every cron expression and systemd `OnCalendar` value is validated.

## Ansible: control many servers from one place

[`ansible/`](ansible/) manages the whole lab fleet over SSH with no agents:
baseline packages and time sync, support team accounts with limited sudo, SSH and kernel hardening, firewall for Ubuntu and Rocky, rolling patching with reboot only when needed, cron job deployment, Nginx with templates and a fleet health report.

```bash
cd ansible
ansible all -m ping
ansible-playbook site.yml --check --diff
```

## Scripts

| Script | What it does |
|--------|--------------|
| [`health_check.sh`](scripts/health_check.sh) | One-shot server health report: OS, load, memory, disk, inodes, failed units, ports, logins |
| [`disk_alert.sh`](scripts/disk_alert.sh) | Alerts when any filesystem passes a threshold (cron-friendly exit codes) |
| [`user_onboard.sh`](scripts/user_onboard.sh) | Creates users from CSV with groups, forced password change and SSH key (dry-run by default) |
| [`backup.sh`](scripts/backup.sh) | Timestamped `tar` backups with retention and integrity check |
| [`log_report.sh`](scripts/log_report.sh) | Failed SSH logins by IP, sudo use and service errors from the journal |
| [`service_watchdog.sh`](scripts/service_watchdog.sh) | Restarts listed systemd services that are down, with logging and escalation exit code |
| [`cron_wrapper.sh`](scripts/cron_wrapper.sh) | Runs any cron job with a lock (no overlap), timeout, timestamped log and syslog on failure |
| [`harden_audit.sh`](scripts/harden_audit.sh) | Read-only hardening check: SSH, accounts, file modes, sysctl, firewall, services, mounts |
| [`ssl_expiry_check.sh`](scripts/ssl_expiry_check.sh) | Warns when TLS certificates expire within N days |
| [`task_search.sh`](scripts/task_search.sh) | Searches the 5,037-task library by words, level, category and distro |

The [CI workflow](.github/workflows/ci.yml) checks scripts with ShellCheck and validates Ansible playbook syntax. See [Actions](https://github.com/brosjsy/linux-administration-lab/actions) for results.

## On-duty and service desk practice

- [runbooks/](runbooks/): disk full, service down, high load, SSH access, DNS failure
- [tickets/](tickets/): ticket triage, worked examples, escalation template
- [kb/](kb/): knowledge base articles for users
- [scenarios/](scenarios/README.md): 40 real scenarios from L1 to L4

## Quick start

```bash
git clone https://github.com/brosjsy/linux-administration-lab.git
cd linux-administration-lab/lab
vagrant up                       # ubuntu-srv 192.168.56.10, rocky-srv 192.168.56.20
vagrant ssh ubuntu-srv
sudo bash /vagrant/scripts/health_check.sh
sudo bash /vagrant/scripts/harden_audit.sh
```

## Skills demonstrated

Linux administration (Debian and RHEL families), systemd, storage and LVM, TCP/IP networking, DNS and DHCP, file servers, directory services, cron and systemd timers, Ansible automation, Linux hardening (SSH, sysctl, PAM, SELinux/AppArmor, auditd, AIDE, Lynis), TLS, containers, monitoring (Zabbix, Prometheus), boot recovery, performance tuning, Bash scripting, ticket triage and knowledge base writing.
