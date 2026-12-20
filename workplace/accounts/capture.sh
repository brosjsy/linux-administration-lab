#!/usr/bin/env bash
# Capture a Bash session in a disposable, disconnected OS container.
set -euo pipefail
label=${1:?choose ubuntu, centos or ubi}
case "$label" in
  ubuntu) image=ubuntu:24.04; package=apt; host=ubuntu-lab; bg='#300a24' ;;
  centos) image=quay.io/centos/centos:stream9; package=dnf; host=centos-lab; bg='#191b20' ;;
  ubi) image=registry.access.redhat.com/ubi9/ubi:latest; package=dnf; host=ubi9-lab; bg='#17191c' ;;
  *) exit 2 ;;
esac
out=$(cd "$(dirname "$0")" && pwd)
cid=$(docker run -d --network none --hostname "$host" "$image" sleep 300)
trap 'docker rm -fv "$cid" >/dev/null' EXIT
docker exec "$cid" bash -ec '
if command -v useradd >/dev/null && command -v groupadd >/dev/null; then
  groupadd -g 1101 joseph
  groupadd -g 2200 ops
  useradd -m -u 1101 -g joseph -G ops -s /bin/bash joseph
else
  # The minimal images may omit shadow-utils. Create a file-backed, locked lab identity.
  printf "joseph:x:1101:\nops:x:2200:joseph\n" >> /etc/group
  echo "joseph:!:1101:1101::/home/joseph:/bin/bash" >> /etc/passwd
  mkdir -p /home/joseph
  chown 1101:1101 /home/joseph
fi
id joseph
'
if [[ $label == ubuntu ]]; then
  prompt='\[\e[1;32m\]\u@\h\[\e[0m\]:\[\e[1;36m\]\w\[\e[0m\]\$ '
else
  prompt='[\u@\h \W]\$ '
fi
xterm -title "$host" -fa 'DejaVu Sans Mono' -fs 15 -geometry 88x21+0+0 -bg "$bg" -fg '#f8f8f8' -b 22 -u8 -e \
  docker exec -it -u joseph -w /home/joseph -e "PS1=$prompt" -e TERM=xterm "$cid" bash --noprofile --norc -i &
term=$!
wid=$(timeout 15 xdotool search --sync --onlyvisible --name "^$host$" | head -1)
xdotool windowfocus "$wid"
sleep 1
send_line() {
  xdotool type --delay 6 --clearmodifiers -- "$1"
  xdotool key Return
  sleep .22
}
capture_window() {
  sleep .45
  import -silent -window "$wid" -depth 8 -strip "$out/$label-$1.png"
  test "$(stat -c %s "$out/$label-$1.png")" -gt 10000
}
send_line 'grep "^PRETTY_NAME=" /etc/os-release'
send_line 'whoami'
send_line 'id'
send_line 'pwd'
send_line 'getent passwd joseph'
send_line 'getent group ops'
send_line 'echo "$SHELL"'
send_line "command -v $package"
capture_window account
xdotool key ctrl+l
sleep .3
send_line 'mkdir -m 750 reports'
send_line 'printf "ready\\n" > reports/status.txt'
send_line 'chmod 640 reports/status.txt'
send_line 'ls -ld reports'
send_line 'ls -l reports/status.txt'
send_line 'stat -c "%a %U:%G %n" reports reports/status.txt'
send_line 'cat reports/status.txt'
docker exec "$cid" bash -ec 'cd /home/joseph; test "$(stat -c %a reports)" = 750; test "$(stat -c %a reports/status.txt)" = 640; grep -qx ready reports/status.txt'
capture_window permissions
send_line exit
wait "$term"
