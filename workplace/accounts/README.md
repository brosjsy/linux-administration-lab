# Reading a Linux terminal as a regular user

[Ubuntu](#ubuntu-2404-lts) · [CentOS Stream](#centos-stream-9) · [Red Hat](#red-hat-ubi-9) · [160 exercises](#practice-by-module)

In `joseph@ubuntu-lab:~$`, **joseph** is the user, **ubuntu-lab** is the machine and **~** is the home directory. The **$** is the Bash prompt. Type only the command after it. Bash often shows **#** for root, but prompts are customizable. Run `id -u` to check your effective user ID. Root has ID 0.

## Ubuntu 24.04 LTS

![Ubuntu Bash session showing joseph, UID 1101, the ops group, /home/joseph and /usr/bin/apt](ubuntu-account.png)

### Try it on your account

```bash
grep '^PRETTY_NAME=' /etc/os-release   # Which Linux distribution?
whoami                                # Effective username
id                                    # User ID, primary group and other groups
pwd                                   # Current working directory
getent passwd "$(whoami)"             # Account record for this user
echo "$SHELL"                         # Configured shell in this session
command -v apt || command -v dnf       # Path to an available package manager
```

- `uid=1101(joseph)` identifies the lab user. The primary group is `joseph` and the extra group is `ops`. Your numbers and names may differ.
- In `joseph:x:1101:1101::/home/joseph:/bin/bash`, the two numbers are the user and group IDs. The last two fields give the home directory and login shell. The `x` is a password placeholder.
- `getent group ops` shows the lab group. If your machine has no such group, the command prints nothing. Use `id -Gn` to see your own groups.

### Make a directory and verify its permissions

Start in a fresh temporary directory so the sample file cannot overwrite your work. Run the first command separately and continue only if it succeeds.

```bash
work=$(mktemp -d) && cd "$work"
```

```bash
mkdir -m 750 reports
printf 'ready\n' > reports/status.txt
chmod 640 reports/status.txt
ls -ld reports
ls -l reports/status.txt
stat -c "%a %U:%G %n" reports reports/status.txt
cat reports/status.txt
```

![Ubuntu output for a directory with mode 750, a file with mode 640 and the text ready](ubuntu-permissions.png)

`mkdir` and `chmod` usually print nothing on success. Read the two lines from `stat` to verify the changes.

| Result | Owner | Owning group | Others |
|---|---|---|---|
| `750 joseph:joseph reports` | List, enter and modify the directory | List and enter | No access |
| `640 joseph:joseph reports/status.txt` | Read and write | Read | No access |

The owning group here is **joseph**. Membership in **ops** alone gives no access to these files. The final `ready` comes from `cat`.

## What changes on a server?

These are common examples for a practice VM with administrator access. The first two rows are optional account setup. Skip them to inspect an existing user. The screenshots use a preconfigured account.

| Task | Ubuntu 24.04 | RHEL 9 and CentOS Stream 9 |
|---|---|---|
| Create a regular user | `sudo adduser trainee` | `sudo useradd -m -s /bin/bash trainee` |
| Set the initial password | Follow the prompts from `adduser` | `sudo passwd trainee` |
| Check the new user | `id trainee` | `id trainee` |
| Look up the usual admin group | `getent group sudo` | `getent group wheel` |
| Refresh package metadata | `sudo apt update` | `sudo dnf makecache` |
| Install networking tools | `sudo apt install iproute2 iputils-ping` | `sudo dnf install iproute iputils` |
| Find the package manager | `command -v apt` → `/usr/bin/apt` | `command -v dnf` → `/usr/bin/dnf` |

Group lookup only displays a record. Local sudo policy determines administrative access. Never put a real password in a command or screenshot.

## CentOS Stream 9

The prompt uses brackets. Compare the same `whoami`, `id` and `pwd` results, then look at the package manager on the last line.

![CentOS Stream 9 showing the joseph account, its home and /usr/bin/dnf](centos-account.png)

The permission commands and the numeric modes stay the same.

![CentOS Stream 9 showing reports with mode 750 and status.txt with mode 640](centos-permissions.png)

## Red Hat UBI 9

This session uses Red Hat Universal Base Image 9. Its release line identifies RHEL. A full RHEL server includes additional components and services that this container may lack.

![Red Hat UBI 9 showing the release, joseph account, groups, shell and dnf](ubi-account.png)

A directory size or timestamp may vary. Check the owner, group, modes and file content.

![Red Hat UBI 9 showing joseph as owner, both permission modes and ready](ubi-permissions.png)

## Practice by module

Each link opens 20 exercises with commands, checks and **Ubuntu** terminal output. The notes explain what to adjust for other distributions.

| Module | What to compare |
|---|---|
| [Users and groups](../cases/02.md) | Account defaults, user IDs and administrative groups |
| [Storage and LVM](../cases/06.md) | Filesystem type and resize tools |
| [Networking](../cases/07.md) | Package names, interfaces and network managers |
| [Ansible](../cases/17.md) | Controller version and distribution facts |
| [Linux hardening](../cases/18.md) | AppArmor, SELinux and file modes |
| [Docker](../cases/22.md) | Installation source, engine and Compose plugin |
| [Kubernetes](../cases/29.md) | Lab context, generated names and rollout state |
| [Database administration](../cases/31.md) | SQLite packages and containerized database restores |

### How the screenshots were captured

[The capture script](capture.sh) starts an interactive Bash session as a temporary user in each network-isolated Docker container. It sets the hostnames, IDs and prompt styles for comparison. The commands run in xterm. The script checks the resulting modes and file content, saves the terminal windows and removes each container. These are lab sessions. No personal login credentials are used.

To reproduce the images in a disposable clone on an Ubuntu lab machine with Docker access, run the following from the repository root. This replaces the six local PNGs. Image tags can change between runs.

```bash
sudo apt install xvfb xauth xdotool xterm imagemagick fonts-dejavu-core
for distro in ubuntu centos ubi; do
  xvfb-run -a -s '-screen 0 1600x960x24' bash workplace/accounts/capture.sh "$distro" || break
done
```

[Ubuntu user management](https://ubuntu.com/server/docs/how-to/security/user-management/) · [RHEL user and group management](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_basic_system_settings/managing-users-and-groups_configuring-basic-system-settings) · [Red Hat container images](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/building_running_and_managing_containers/assembly_types-of-container-images_building-running-and-managing-containers) · [All 31 modules](../README.md)
