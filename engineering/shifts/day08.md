# Shift 08 · Dispatch

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · HTTP failures at dispatch

Prepare this simulated ticket.

```bash
mkdir dispatch-08-1 && cd dispatch-08-1
printf '200 /\n503 /dispatch\n502 /dispatch\n200 /health\n' > access
```

### d08-01 · Count responses by status

```bash
cut -d' ' -f1 access | sort | uniq -c
```

**Check** · Look for `1 503` in the output.

![dispatch · Count responses by status](screens/d08-01.png)

### d08-02 · Identify failing paths

```bash
awk '$1>=500{print $2}' access | sort | uniq -c
```

**Check** · Look for `2 /dispatch` in the output.

![dispatch · Identify failing paths](screens/d08-02.png)

### d08-03 · Check the health endpoint separately

```bash
grep '/health$' access
```

**Check** · Look for `200 /health` in the output.

![dispatch · Check the health endpoint separately](screens/d08-03.png)

### d08-04 · Calculate the error budget impact

```bash
awk '$1>=500{e++}END{print 100*e/NR,"% errors"}' access
```

**Check** · Look for `50 % errors` in the output.

![dispatch · Calculate the error budget impact](screens/d08-04.png)

### d08-05 · Preserve failed requests only

```bash
grep '^5' access > errors; wc -l errors
```

**Check** · Look for `2 errors` in the output.

![dispatch · Preserve failed requests only](screens/d08-05.png)

## 10:00 Support request · Failed dispatch shell deployment

Prepare this simulated ticket.

```bash
mkdir dispatch-08-2 && cd dispatch-08-2
printf 'if true; then\necho dispatch\n' > start.sh
```

### d08-06 · Detect incomplete shell syntax

```bash
if bash -n start.sh 2> err; then exit 1; fi; head -1 err
```

**Check** · Look for `syntax error` in the output.

![dispatch · Detect incomplete shell syntax](screens/d08-06.png)

### d08-07 · Number source lines

```bash
nl -ba start.sh
```

**Check** · Look for `echo dispatch` in the output.

![dispatch · Number source lines](screens/d08-07.png)

### d08-08 · Stage the missing terminator

```bash
cp start.sh next; echo fi >> next; tail -1 next
```

**Check** · Look for `^fi$` in the output.

![dispatch · Stage the missing terminator](screens/d08-08.png)

### d08-09 · Validate the candidate without executing it

```bash
bash -n next && echo 'syntax OK'
```

**Check** · Look for `syntax OK` in the output.

![dispatch · Validate the candidate without executing it](screens/d08-09.png)

### d08-10 · Test the approved script locally

```bash
bash next
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Test the approved script locally](screens/d08-10.png)

## 13:00 Change window · Document dispatch network allocation

Prepare this simulated ticket.

```bash
mkdir dispatch-08-3 && cd dispatch-08-3
echo '192.0.2.95/28' > cidr
```

### d08-11 · Normalize the network address

```bash
python3 -c 'import ipaddress as i;print(i.ip_interface(open("cidr").read().strip()).network)'
```

**Check** · Look for `/28` in the output.

![dispatch · Normalize the network address](screens/d08-11.png)

### d08-12 · Calculate the subnet mask

```bash
python3 -c 'import ipaddress as i;print(i.ip_interface("192.0.2.95/28").netmask)'
```

**Check** · Look for `255.255.255.240` in the output.

![dispatch · Calculate the subnet mask](screens/d08-12.png)

### d08-13 · Count usable IPv4 addresses

```bash
python3 -c 'import ipaddress as i;print(len(list(i.ip_network("192.0.2.95/28",False).hosts())))'
```

**Check** · Look for `14` in the output.

![dispatch · Count usable IPv4 addresses](screens/d08-13.png)

### d08-14 · Check an out-of-range peer

```bash
python3 -c 'import ipaddress as i;print(i.ip_address("192.0.2.200") in i.ip_network("192.0.2.95/28",False))'
```

**Check** · Look for `False` in the output.

![dispatch · Check an out-of-range peer](screens/d08-14.png)

### d08-15 · Save the broadcast address

```bash
python3 -c 'import ipaddress as i;print(i.ip_network("192.0.2.95/28",False).broadcast_address)' | tee broadcast
```

**Check** · Look for `192.0.2.` in the output.

![dispatch · Save the broadcast address](screens/d08-15.png)

## 16:00 Handover · dispatch service availability report

Prepare this simulated ticket.

```bash
mkdir dispatch-08-4 && cd dispatch-08-4
printf '600 590\n400 390\n' > probes
```

### d08-16 · Calculate total probes

```bash
awk '{a+=$1}END{print a}' probes
```

**Check** · Look for `1000` in the output.

![dispatch · Calculate total probes](screens/d08-16.png)

### d08-17 · Calculate successes

```bash
awk '{a+=$2}END{print a}' probes
```

**Check** · Look for `980` in the output.

![dispatch · Calculate successes](screens/d08-17.png)

### d08-18 · Calculate errors

```bash
awk '{a+=$1-$2}END{print a,"errors"}' probes
```

**Check** · Look for `20 errors` in the output.

![dispatch · Calculate errors](screens/d08-18.png)

### d08-19 · Calculate weighted availability

```bash
awk '{a+=$1;b+=$2}END{print b*100/a,"%"}' probes
```

**Check** · Look for `98 %` in the output.

![dispatch · Calculate weighted availability](screens/d08-19.png)

### d08-20 · Decide against a 99 percent target

```bash
awk '{a+=$1;b+=$2}END{if(b*100/a<99)print "hold dispatch release"}' probes
```

**Check** · Look for `hold dispatch` in the output.

![dispatch · Decide against a 99 percent target](screens/d08-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
