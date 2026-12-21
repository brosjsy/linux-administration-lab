# Shift 33 · Warehouse

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Memory pressure on warehouse

Prepare this simulated ticket.

```bash
mkdir warehouse-33-1 && cd warehouse-33-1
printf 'MemTotal: 1024 kB\nMemAvailable: 90 kB\nSwapFree: 0 kB\n' > meminfo
```

### d33-01 · Identify available memory

```bash
grep MemAvailable meminfo
```

**Check** · Look for `90 kB` in the output.

![warehouse · Identify available memory](screens/d33-01.png)

### d33-02 · Check for free swap

```bash
grep SwapFree meminfo
```

**Check** · Look for `0 kB` in the output.

![warehouse · Check for free swap](screens/d33-02.png)

### d33-03 · Estimate bytes available

```bash
awk '/Available/ {print $2*1024,"bytes"}' meminfo
```

**Check** · Look for `bytes` in the output.

![warehouse · Estimate bytes available](screens/d33-03.png)

### d33-04 · Compute available percentage

```bash
awk '/Total/{t=$2} /Available/{print 100*$2/t,"%"}' meminfo
```

**Check** · Look for `%` in the output.

![warehouse · Compute available percentage](screens/d33-04.png)

### d33-05 · Escalate below ten percent

```bash
awk '/Total/{t=$2} /Available/&&$2<t/10{print "warehouse escalate"}' meminfo
```

**Check** · Look for `escalate` in the output.

![warehouse · Escalate below ten percent](screens/d33-05.png)

## 10:00 Support request · Wrong warehouse file delimiter

Prepare this simulated ticket.

```bash
mkdir warehouse-33-2 && cd warehouse-33-2
printf 'name;id\nwarehouse;90\nops;40\n' > staff.csv
```

### d33-06 · Inspect the header

```bash
head -1 staff.csv
```

**Check** · Look for `name;id` in the output.

![warehouse · Inspect the header](screens/d33-06.png)

### d33-07 · Prove comma parsing fails

```bash
awk -F, 'NR==2{print NF,"field"}' staff.csv
```

**Check** · Look for `1 field` in the output.

![warehouse · Prove comma parsing fails](screens/d33-07.png)

### d33-08 · Normalize a simple unquoted export

```bash
tr ';' ',' < staff.csv > fixed.csv; head -2 fixed.csv
```

**Check** · Look for `warehouse,90` in the output.

![warehouse · Normalize a simple unquoted export](screens/d33-08.png)

### d33-09 · Reject malformed records

```bash
awk -F, 'NF!=2{bad++} END{print bad+0,"bad rows"}' fixed.csv
```

**Check** · Look for `0 bad rows` in the output.

![warehouse · Reject malformed records](screens/d33-09.png)

### d33-10 · Validate the selected user ID

```bash
awk -F, '$1=="warehouse"{print $2}' fixed.csv
```

**Check** · Look for `^90$` in the output.

![warehouse · Validate the selected user ID](screens/d33-10.png)

## 13:00 Change window · Rotate warehouse worker logs

Prepare this simulated ticket.

```bash
mkdir warehouse-33-3 && cd warehouse-33-3
mkdir spool; printf 'first\nwarehouse\n' > spool/worker.log
```

### d33-11 · Determine the current line count

```bash
wc -l spool/worker.log
```

**Check** · Look for `2 spool` in the output.

![warehouse · Determine the current line count](screens/d33-11.png)

### d33-12 · Preserve the previous generation

```bash
mv spool/worker.log spool/worker.log.1; ls spool
```

**Check** · Look for `log.1` in the output.

![warehouse · Preserve the previous generation](screens/d33-12.png)

### d33-13 · Create the next log securely

```bash
install -m 640 /dev/null spool/worker.log; stat -c '%a' spool/worker.log
```

**Check** · Look for `640` in the output.

![warehouse · Create the next log securely](screens/d33-13.png)

### d33-14 · Compress the closed generation

```bash
gzip spool/worker.log.1; zcat spool/worker.log.1.gz
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Compress the closed generation](screens/d33-14.png)

### d33-15 · Verify new writes stay separate

```bash
echo 'reopened' >> spool/worker.log; cat spool/worker.log
```

**Check** · Look for `reopened` in the output.

![warehouse · Verify new writes stay separate](screens/d33-15.png)

## 16:00 Handover · warehouse incident timeline

Prepare this simulated ticket.

```bash
mkdir warehouse-33-4 && cd warehouse-33-4
printf '10:09 resolved\n10:02 alert\n10:05 mitigated\n' > events
```

### d33-16 · Order the event timeline

```bash
sort events > timeline; head -1 timeline
```

**Check** · Look for `10:02 alert` in the output.

![warehouse · Order the event timeline](screens/d33-16.png)

### d33-17 · Identify mitigation time

```bash
grep mitigated timeline
```

**Check** · Look for `10:05` in the output.

![warehouse · Identify mitigation time](screens/d33-17.png)

### d33-18 · Calculate minutes to mitigation

```bash
awk -F'[: ]' 'NR==1{t=$2} NR==2{print $2-t,"minutes"}' timeline
```

**Check** · Look for `3 minutes` in the output.

![warehouse · Calculate minutes to mitigation](screens/d33-18.png)

### d33-19 · Calculate time until resolution

```bash
awk -F'[: ]' 'NR==1{t=$2} END{print $2-t,"minutes"}' timeline
```

**Check** · Look for `7 minutes` in the output.

![warehouse · Calculate time until resolution](screens/d33-19.png)

### d33-20 · Prepare timeline evidence

```bash
sed 's/^/warehouse /' timeline > handoff; tail -1 handoff
```

**Check** · Look for `warehouse 10:09 resolved` in the output.

![warehouse · Prepare timeline evidence](screens/d33-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
