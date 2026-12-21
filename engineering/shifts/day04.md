# Shift 04 · Dispatch

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Expired dispatch account review

Prepare this simulated ticket.

```bash
mkdir dispatch-04-1 && cd dispatch-04-1
printf 'lee 30\ndispatch 91\nben 15\n' > ages
```

### d04-01 · Sort password ages

```bash
sort -nk2 ages
```

**Check** · Look for `dispatch 91` in the output.

![dispatch · Sort password ages](screens/d04-01.png)

### d04-02 · Identify accounts above 85 days

```bash
awk '$2>85 {print $1}' ages
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Identify accounts above 85 days](screens/d04-02.png)

### d04-03 · Estimate the grace period breach

```bash
awk '$2>80 {print $1,$2-80}' ages
```

**Check** · Look for `dispatch 11` in the output.

![dispatch · Estimate the grace period breach](screens/d04-03.png)

### d04-04 · Stage a review list

```bash
awk '$2>85 {print $1,"verify owner"}' ages > review; cat review
```

**Check** · Look for `verify owner` in the output.

![dispatch · Stage a review list](screens/d04-04.png)

### d04-05 · Protect the review list

```bash
chmod 600 review; stat -c '%a %n' review
```

**Check** · Look for `600 review` in the output.

![dispatch · Protect the review list](screens/d04-05.png)

## 10:00 Support request · Missing dispatch configuration

Prepare this simulated ticket.

```bash
mkdir dispatch-04-2 && cd dispatch-04-2
mkdir -p active golden; echo 'port=91' > golden/dispatch.conf; touch active/keep
```

### d04-06 · List files that should exist

```bash
ls golden
```

**Check** · Look for `dispatch.conf` in the output.

![dispatch · List files that should exist](screens/d04-06.png)

### d04-07 · Identify missing names

```bash
comm -23 <(ls golden) <(ls active)
```

**Check** · Look for `dispatch.conf` in the output.

![dispatch · Identify missing names](screens/d04-07.png)

### d04-08 · Restore the missing file with restricted mode

```bash
install -m 600 golden/dispatch.conf active/; stat -c '%a' active/dispatch.conf
```

**Check** · Look for `600` in the output.

![dispatch · Restore the missing file with restricted mode](screens/d04-08.png)

### d04-09 · Validate its setting

```bash
grep -x 'port=91' active/dispatch.conf
```

**Check** · Look for `port=91` in the output.

![dispatch · Validate its setting](screens/d04-09.png)

### d04-10 · Ensure local files survive restore

```bash
ls active
```

**Check** · Look for `keep` in the output.

![dispatch · Ensure local files survive restore](screens/d04-10.png)

## 13:00 Change window · Audit dispatch service startup settings

Prepare this simulated ticket.

```bash
mkdir dispatch-04-3 && cd dispatch-04-3
printf '[Service]\nRestart=no\nExecStart=/opt/dispatch\n' > service.ini
```

### d04-11 · Locate the executable

```bash
grep ExecStart service.ini
```

**Check** · Look for `/opt/dispatch` in the output.

![dispatch · Locate the executable](screens/d04-11.png)

### d04-12 · Read restart policy

```bash
grep Restart service.ini
```

**Check** · Look for `Restart=no` in the output.

![dispatch · Read restart policy](screens/d04-12.png)

### d04-13 · Draft recovery on failure

```bash
sed 's/Restart=no/Restart=on-failure/' service.ini > revised; cat revised
```

**Check** · Look for `Restart=on-failure` in the output.

![dispatch · Draft recovery on failure](screens/d04-13.png)

### d04-14 · Add a retry delay

```bash
echo 'RestartSec=10s' >> revised; tail -1 revised
```

**Check** · Look for `10s` in the output.

![dispatch · Add a retry delay](screens/d04-14.png)

### d04-15 · Verify the command was preserved

```bash
cmp <(grep ExecStart service.ini) <(grep ExecStart revised) && echo 'same binary'
```

**Check** · Look for `same binary` in the output.

![dispatch · Verify the command was preserved](screens/d04-15.png)

## 16:00 Handover · dispatch storage growth estimate

Prepare this simulated ticket.

```bash
mkdir dispatch-04-4 && cd dispatch-04-4
printf '1 30\n2 40\n3 91\n' > growth
```

### d04-16 · Inspect latest daily use

```bash
tail -1 growth
```

**Check** · Look for `3 91` in the output.

![dispatch · Inspect latest daily use](screens/d04-16.png)

### d04-17 · Calculate last interval change

```bash
awk 'NR==2{x=$2} END{print $2-x,"GiB growth"}' growth
```

**Check** · Look for `GiB growth` in the output.

![dispatch · Calculate last interval change](screens/d04-17.png)

### d04-18 · Estimate free space on a 100 GiB volume

```bash
awk 'END{print 100-$2,"GiB free"}' growth
```

**Check** · Look for `GiB free` in the output.

![dispatch · Estimate free space on a 100 GiB volume](screens/d04-18.png)

### d04-19 · Forecast tomorrow at the same rate

```bash
awk 'NR==2{x=$2} END{print 2*$2-x,"GiB projected"}' growth
```

**Check** · Look for `GiB projected` in the output.

![dispatch · Forecast tomorrow at the same rate](screens/d04-19.png)

### d04-20 · Escalate projected exhaustion

```bash
awk 'NR==2{x=$2} END{if(2*$2-x>100) print "expand dispatch"}' growth
```

**Check** · Look for `expand dispatch` in the output.

![dispatch · Escalate projected exhaustion](screens/d04-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
