# Linux incident response · restore a failing systemd service

[All engineering labs](README.md) · [Migration runbooks](migrations.md)

Investigate a live transient service, diagnose a broken dependency, restore availability, and prepare evidence. All units are temporary, use dynamic users and listen only on loopback. The server exposes an empty private runtime directory.

**Requirements** · Disposable systemd VM with sudo access, Python 3, curl, iproute2 and journald. The automated lab requires passwordless sudo on an isolated runner. For manual practice use a fresh sudo timestamp. Never run on production.

## Prepare

Start a fresh Bash session in a disposable Ubuntu VM. Follow the [common setup](README.md#run-a-lab) before running these commands. Stay in this shell and work in order.

```bash
command -v systemd-run
sudo -n true
python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])' > port
cat > launch <<'EOF'
#!/bin/bash
set -eu
exec sudo systemd-run --unit="$LAB-$1" \
  -p DynamicUser=yes -p NoNewPrivileges=yes -p PrivateTmp=yes \
  -p RuntimeDirectory="$LAB-$1" -p MemoryMax=96M -p TasksMax=30 \
  -p RuntimeMaxSec=45min -p ProtectSystem=strict \
  /usr/bin/python3 -u -m http.server "$(cat port)" --bind 127.0.0.1 --directory "/run/$LAB-$1"
EOF
chmod 700 launch
```

## linux-01 · Confirm the init system

```bash
ps -p 1 -o comm=
```

**Check** · Check PID 1 before diagnosing a system unit.

<!-- expect: systemd -->
![Terminal output for linux-01 · Confirm the init system](screens/linux-01.png)

## linux-02 · Identify the service manager version

```bash
systemctl --version | head -2
```

**Check** · Record the installed build and feature flags.

<!-- expect: systemd -->
![Terminal output for linux-02 · Identify the service manager version](screens/linux-02.png)

## linux-03 · Capture the current boot identifier

```bash
cat /proc/sys/kernel/random/boot_id | tee boot
```

**Check** · Correlate later logs to the same boot.

<!-- expect: [a-f0-9-]{36} -->
![Terminal output for linux-03 · Capture the current boot identifier](screens/linux-03.png)

## linux-04 · Check system clock context

```bash
date -u '+%F %T UTC'
```

**Check** · Use one timezone throughout the incident.

<!-- expect: UTC -->
![Terminal output for linux-04 · Check system clock context](screens/linux-04.png)

## linux-05 · Verify the chosen port is free

```bash
test -z "$(ss -H -ltn "sport = :$(cat port)")" && echo 'available'
```

**Check** · Retry setup if another process owns it.

<!-- expect: available -->
![Terminal output for linux-05 · Verify the chosen port is free](screens/linux-05.png)

## linux-06 · Start the original listener

```bash
./launch primary; sleep 1; systemctl is-active "$LAB-primary"
```

**Check** · The transient unit should enter active state.

<!-- expect: ^active$ -->
![Terminal output for linux-06 · Start the original listener](screens/linux-06.png)

## linux-07 · Find the supervising process

```bash
systemctl show "$LAB-primary" -p MainPID --value | tee pid
```

**Check** · A nonzero PID should exist.

<!-- expect: ^[1-9] -->
![Terminal output for linux-07 · Find the supervising process](screens/linux-07.png)

## linux-08 · Confirm the socket belongs to the unit

```bash
sudo ss -ltnp "sport = :$(cat port)" | grep "pid=$(cat pid),"
```

**Check** · The listener binds only to loopback.

<!-- expect: 127.0.0.1 -->
![Terminal output for linux-08 · Confirm the socket belongs to the unit](screens/linux-08.png)

## linux-09 · Verify baseline HTTP availability

```bash
curl -fsS -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:$(cat port)/"
```

**Check** · Capture this known good response.

<!-- expect: 200 -->
![Terminal output for linux-09 · Verify baseline HTTP availability](screens/linux-09.png)

## linux-10 · Read the process owner

```bash
ps -o user,group,pid,comm -p "$(cat pid)"
```

**Check** · The dynamic account runs the server.

<!-- expect: python3 -->
![Terminal output for linux-10 · Read the process owner](screens/linux-10.png)

## linux-11 · Check the effective security boundary

```bash
sudo grep -E 'NoNewPrivs|CapEff' "/proc/$(cat pid)/status"
```

**Check** · NoNewPrivileges should be active.

<!-- expect: NoNewPrivs:\s+1 -->
![Terminal output for linux-11 · Check the effective security boundary](screens/linux-11.png)

## linux-12 · Locate the service control group

```bash
systemctl show "$LAB-primary" -p ControlGroup
```

**Check** · Use the unit cgroup for resource attribution.

<!-- expect: system.slice -->
![Terminal output for linux-12 · Locate the service control group](screens/linux-12.png)

## linux-13 · Inspect service limits

```bash
systemctl show "$LAB-primary" -p MemoryMax -p TasksMax
```

**Check** · Compare with the launch definition.

<!-- expect: TasksMax=30 -->
![Terminal output for linux-13 · Inspect service limits](screens/linux-13.png)

## linux-14 · Measure current memory usage

```bash
systemctl show "$LAB-primary" -p MemoryCurrent
```

**Check** · Usage should remain under the hard limit.

<!-- expect: MemoryCurrent -->
![Terminal output for linux-14 · Measure current memory usage](screens/linux-14.png)

## linux-15 · Simulate a competing deployment

```bash
./launch replacement; sleep 2; systemctl show "$LAB-replacement" -p ActiveState -p Result
```

**Check** · The second service cannot own the same socket.

<!-- expect: ActiveState=failed -->
![Terminal output for linux-15 · Simulate a competing deployment](screens/linux-15.png)

## linux-16 · Get the failing process exit status

```bash
systemctl show "$LAB-replacement" -p ExecMainStatus -p Result
```

**Check** · The replacement exited with a failure.

<!-- expect: Result=exit-code -->
![Terminal output for linux-16 · Get the failing process exit status](screens/linux-16.png)

## linux-17 · Identify the concrete error

```bash
sudo journalctl -b -u "$LAB-replacement" -o cat --no-pager | grep -i 'address already in use'
```

**Check** · Match the exception to the port conflict.

<!-- expect: Address already in use -->
![Terminal output for linux-17 · Identify the concrete error](screens/linux-17.png)

## linux-18 · Preserve the failure timeline

```bash
sudo journalctl -b -u "$LAB-replacement" -o short-iso --no-pager > failure.log; wc -l failure.log
```

**Check** · Retain evidence before resetting the failed unit.

<!-- expect: failure.log -->
![Terminal output for linux-18 · Preserve the failure timeline](screens/linux-18.png)

## linux-19 · Confirm the original route remains healthy

```bash
curl -sS -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:$(cat port)/"
```

**Check** · Keep the primary running while preparing a fix.

<!-- expect: 200 -->
![Terminal output for linux-19 · Confirm the original route remains healthy](screens/linux-19.png)

## linux-20 · Clear only the failed unit state

```bash
sudo systemctl reset-failed "$LAB-replacement"; echo 'failure acknowledged'
```

**Check** · Clearing the flag alone does not fix a port conflict.

<!-- expect: acknowledged -->
![Terminal output for linux-20 · Clear only the failed unit state](screens/linux-20.png)

## linux-21 · Select an unused alternate port

```bash
cp port original; python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])' > port; test "$(cat port)" != "$(cat original)" && paste original port
```

**Check** · Keep both values for fallback.

<!-- expect: [0-9] -->
![Terminal output for linux-21 · Select an unused alternate port](screens/linux-21.png)

## linux-22 · Launch the corrected candidate

```bash
./launch candidate; sleep 1; systemctl is-active "$LAB-candidate"
```

**Check** · Test the new unit before retiring the old one.

<!-- expect: ^active$ -->
![Terminal output for linux-22 · Launch the corrected candidate](screens/linux-22.png)

## linux-23 · Compare both response codes

```bash
for p in original port; do curl -fsS -o /dev/null -w "$p %{http_code}\n" "http://127.0.0.1:$(cat "$p")/"; done
```

**Check** · Each listener must return 200.

<!-- expect: port 200 -->
![Terminal output for linux-23 · Compare both response codes](screens/linux-23.png)

## linux-24 · Inspect the new request log

```bash
sudo journalctl -u "$LAB-candidate" -b -o cat --no-pager | grep 'GET /' | tail -1
```

**Check** · The correct unit should record the request.

<!-- expect: 200 -->
![Terminal output for linux-24 · Inspect the new request log](screens/linux-24.png)

## linux-25 · Confirm runtime directory protection

```bash
sudo stat -c '%U %a %n' "/run/$LAB-candidate"
```

**Check** · Check the owner and runtime path.

<!-- expect: /run/practice- -->
![Terminal output for linux-25 · Confirm runtime directory protection](screens/linux-25.png)

## linux-26 · Switch the practice client

```bash
cp port client; curl -fsS -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:$(cat client)/"
```

**Check** · Only the local test client changes.

<!-- expect: 200 -->
![Terminal output for linux-26 · Switch the practice client](screens/linux-26.png)

## linux-27 · Retire the original safely

```bash
sudo systemctl stop "$LAB-primary"; test -z "$(ss -H -ltn "sport = :$(cat original)")" && echo 'port released'
```

**Check** · Confirm the original socket is free.

<!-- expect: released -->
![Terminal output for linux-27 · Retire the original safely](screens/linux-27.png)

## linux-28 · Measure repeated recovery probes

```bash
for i in 1 2 3; do curl -fsS -o /dev/null -w '%{http_code} %{time_total}\n' "http://127.0.0.1:$(cat client)/"; done | tee probes
```

**Check** · Record all three latencies.

<!-- expect: 200 -->
![Terminal output for linux-28 · Measure repeated recovery probes](screens/linux-28.png)

## linux-29 · Check for a reboot during recovery

```bash
cmp boot /proc/sys/kernel/random/boot_id && echo 'same boot'
```

**Check** · A stable identifier rules out a reboot during this drill.

<!-- expect: same boot -->
![Terminal output for linux-29 · Check for a reboot during recovery](screens/linux-29.png)

## linux-30 · Prepare the incident handoff

```bash
grep -i 'Address already in use' failure.log | tail -1; awk '$1==200{n++}END{print n,"successful probes"}' probes
```

**Check** · Document the port collision, alternate port and verified recovery.

<!-- expect: 3 successful -->
![Terminal output for linux-30 · Prepare the incident handoff](screens/linux-30.png)

## Finish

```bash
for role in candidate replacement primary; do
  sudo systemctl stop "$LAB-$role" 2>/dev/null || true
  sudo systemctl reset-failed "$LAB-$role" 2>/dev/null || true
done
```
