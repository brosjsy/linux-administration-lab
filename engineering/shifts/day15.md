# Shift 15 · Billing

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Memory pressure on billing

Prepare this simulated ticket.

```bash
mkdir billing-15-1 && cd billing-15-1
printf 'MemTotal: 1024 kB\nMemAvailable: 96 kB\nSwapFree: 0 kB\n' > meminfo
```

### d15-01 · Identify available memory

```bash
grep MemAvailable meminfo
```

**Check** · Look for `96 kB` in the output.

![billing · Identify available memory](screens/d15-01.png)

### d15-02 · Check for free swap

```bash
grep SwapFree meminfo
```

**Check** · Look for `0 kB` in the output.

![billing · Check for free swap](screens/d15-02.png)

### d15-03 · Estimate bytes available

```bash
awk '/Available/ {print $2*1024,"bytes"}' meminfo
```

**Check** · Look for `bytes` in the output.

![billing · Estimate bytes available](screens/d15-03.png)

### d15-04 · Compute available percentage

```bash
awk '/Total/{t=$2} /Available/{print 100*$2/t,"%"}' meminfo
```

**Check** · Look for `%` in the output.

![billing · Compute available percentage](screens/d15-04.png)

### d15-05 · Escalate below ten percent

```bash
awk '/Total/{t=$2} /Available/&&$2<t/10{print "billing escalate"}' meminfo
```

**Check** · Look for `escalate` in the output.

![billing · Escalate below ten percent](screens/d15-05.png)

## 10:00 Support request · Broken billing archive manifest

Prepare this simulated ticket.

```bash
mkdir billing-15-2 && cd billing-15-2
mkdir evidence; echo 'event 96' > evidence/billing; sha256sum evidence/billing > manifest; cp evidence/billing backup; echo invalid >> evidence/billing
```

### d15-06 · Locate the suspect artifact

```bash
cat manifest
```

**Check** · Look for `evidence/billing` in the output.

![billing · Locate the suspect artifact](screens/d15-06.png)

### d15-07 · Confirm checksum failure

```bash
if sha256sum -c manifest > result 2>&1; then exit 1; fi; grep FAILED result
```

**Check** · Look for `FAILED` in the output.

![billing · Confirm checksum failure](screens/d15-07.png)

### d15-08 · Inspect the unexpected addition

```bash
tail -1 evidence/billing
```

**Check** · Look for `invalid` in the output.

![billing · Inspect the unexpected addition](screens/d15-08.png)

### d15-09 · Preserve the damaged copy before recovery

```bash
cp evidence/billing damaged; cp backup evidence/billing; tail -1 damaged
```

**Check** · Look for `invalid` in the output.

![billing · Preserve the damaged copy before recovery](screens/d15-09.png)

### d15-10 · Revalidate restored evidence

```bash
sha256sum -c manifest
```

**Check** · Look for `OK` in the output.

![billing · Revalidate restored evidence](screens/d15-10.png)

## 13:00 Change window · Document billing network allocation

Prepare this simulated ticket.

```bash
mkdir billing-15-3 && cd billing-15-3
echo '192.0.2.96/28' > cidr
```

### d15-11 · Normalize the network address

```bash
python3 -c 'import ipaddress as i;print(i.ip_interface(open("cidr").read().strip()).network)'
```

**Check** · Look for `/28` in the output.

![billing · Normalize the network address](screens/d15-11.png)

### d15-12 · Calculate the subnet mask

```bash
python3 -c 'import ipaddress as i;print(i.ip_interface("192.0.2.96/28").netmask)'
```

**Check** · Look for `255.255.255.240` in the output.

![billing · Calculate the subnet mask](screens/d15-12.png)

### d15-13 · Count usable IPv4 addresses

```bash
python3 -c 'import ipaddress as i;print(len(list(i.ip_network("192.0.2.96/28",False).hosts())))'
```

**Check** · Look for `14` in the output.

![billing · Count usable IPv4 addresses](screens/d15-13.png)

### d15-14 · Check an out-of-range peer

```bash
python3 -c 'import ipaddress as i;print(i.ip_address("192.0.2.200") in i.ip_network("192.0.2.96/28",False))'
```

**Check** · Look for `False` in the output.

![billing · Check an out-of-range peer](screens/d15-14.png)

### d15-15 · Save the broadcast address

```bash
python3 -c 'import ipaddress as i;print(i.ip_network("192.0.2.96/28",False).broadcast_address)' | tee broadcast
```

**Check** · Look for `192.0.2.` in the output.

![billing · Save the broadcast address](screens/d15-15.png)

## 16:00 Handover · billing package rollback record

Prepare this simulated ticket.

```bash
mkdir billing-15-4 && cd billing-15-4
printf 'app 1.2.96\nlib 3.1\n' > stable; sed 's/^app .*/app 2.0/' stable > live
```

### d15-16 · Locate the installed application version

```bash
grep app live
```

**Check** · Look for `2.0` in the output.

![billing · Locate the installed application version](screens/d15-16.png)

### d15-17 · Check the last known good build

```bash
grep app stable
```

**Check** · Look for `1.2.96` in the output.

![billing · Check the last known good build](screens/d15-17.png)

### d15-18 · Validate the library stayed constant

```bash
cmp <(grep lib live) <(grep lib stable) && echo unchanged
```

**Check** · Look for `unchanged` in the output.

![billing · Validate the library stayed constant](screens/d15-18.png)

### d15-19 · Stage the rollback manifest

```bash
cp stable rollback; cat rollback
```

**Check** · Look for `1.2.96` in the output.

![billing · Stage the rollback manifest](screens/d15-19.png)

### d15-20 · Commit the simulated rollback

```bash
mv rollback live; cmp stable live && echo 'manifest restored'
```

**Check** · Look for `manifest restored` in the output.

![billing · Commit the simulated rollback](screens/d15-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
