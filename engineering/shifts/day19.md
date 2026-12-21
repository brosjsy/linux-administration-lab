# Shift 19 · Billing

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Runaway billing process report

Prepare this simulated ticket.

```bash
mkdir billing-19-1 && cd billing-19-1
printf '100 billing 88\n101 worker 5\n102 billing 6\n' > cpu
```

### d19-01 · Find the busiest process

```bash
sort -k3nr cpu | head -1
```

**Check** · Look for `100 billing` in the output.

![billing · Find the busiest process](screens/d19-01.png)

### d19-02 · Count processes by service

```bash
awk '{print $2}' cpu | sort | uniq -c
```

**Check** · Look for `2 billing` in the output.

![billing · Count processes by service](screens/d19-02.png)

### d19-03 · Aggregate CPU across workers

```bash
awk '$2=="billing"{sum+=$3}END{print sum,"percent"}' cpu
```

**Check** · Look for `percent` in the output.

![billing · Aggregate CPU across workers](screens/d19-03.png)

### d19-04 · Find individual CPU breaches

```bash
awk '$3>85 {print "PID",$1}' cpu
```

**Check** · Look for `PID 100` in the output.

![billing · Find individual CPU breaches](screens/d19-04.png)

### d19-05 · Prepare evidence without killing anything

```bash
awk '$3>85 {print $2,"PID",$1,$3"%"}' cpu > hot; cat hot
```

**Check** · Look for `billing PID 100` in the output.

![billing · Prepare evidence without killing anything](screens/d19-05.png)

## 10:00 Support request · Broken billing release link

Prepare this simulated ticket.

```bash
mkdir billing-19-2 && cd billing-19-2
mkdir releases; echo billing > releases/v88; ln -s releases/missing current
```

### d19-06 · Find the configured path

```bash
readlink current
```

**Check** · Look for `releases/missing` in the output.

![billing · Find the configured path](screens/d19-06.png)

### d19-07 · Detect a dangling link

```bash
find . -xtype l
```

**Check** · Look for `current` in the output.

![billing · Detect a dangling link](screens/d19-07.png)

### d19-08 · Inspect the available build

```bash
cat releases/v88
```

**Check** · Look for `^billing$` in the output.

![billing · Inspect the available build](screens/d19-08.png)

### d19-09 · Replace the link atomically

```bash
ln -s releases/v88 next; mv -Tf next current; readlink current
```

**Check** · Look for `releases/v88` in the output.

![billing · Replace the link atomically](screens/d19-09.png)

### d19-10 · Verify the active release

```bash
cmp releases/v88 current && cat current
```

**Check** · Look for `^billing$` in the output.

![billing · Verify the active release](screens/d19-10.png)

## 13:00 Change window · Rotate billing worker logs

Prepare this simulated ticket.

```bash
mkdir billing-19-3 && cd billing-19-3
mkdir spool; printf 'first\nbilling\n' > spool/worker.log
```

### d19-11 · Determine the current line count

```bash
wc -l spool/worker.log
```

**Check** · Look for `2 spool` in the output.

![billing · Determine the current line count](screens/d19-11.png)

### d19-12 · Preserve the previous generation

```bash
mv spool/worker.log spool/worker.log.1; ls spool
```

**Check** · Look for `log.1` in the output.

![billing · Preserve the previous generation](screens/d19-12.png)

### d19-13 · Create the next log securely

```bash
install -m 640 /dev/null spool/worker.log; stat -c '%a' spool/worker.log
```

**Check** · Look for `640` in the output.

![billing · Create the next log securely](screens/d19-13.png)

### d19-14 · Compress the closed generation

```bash
gzip spool/worker.log.1; zcat spool/worker.log.1.gz
```

**Check** · Look for `^billing$` in the output.

![billing · Compress the closed generation](screens/d19-14.png)

### d19-15 · Verify new writes stay separate

```bash
echo 'reopened' >> spool/worker.log; cat spool/worker.log
```

**Check** · Look for `reopened` in the output.

![billing · Verify new writes stay separate](screens/d19-15.png)

## 16:00 Handover · Reconcile billing asset inventory

Prepare this simulated ticket.

```bash
mkdir billing-19-4 && cd billing-19-4
printf 'billing\nweb\nworker\n' > wanted; printf 'web\nworker\nlegacy\n' > seen
```

### d19-16 · Find absent systems

```bash
comm -23 <(sort wanted) <(sort seen)
```

**Check** · Look for `^billing$` in the output.

![billing · Find absent systems](screens/d19-16.png)

### d19-17 · Identify unmanaged hosts

```bash
comm -13 <(sort wanted) <(sort seen)
```

**Check** · Look for `legacy` in the output.

![billing · Identify unmanaged hosts](screens/d19-17.png)

### d19-18 · Count reconciled systems

```bash
comm -12 <(sort wanted) <(sort seen) | wc -l
```

**Check** · Look for `^2$` in the output.

![billing · Count reconciled systems](screens/d19-18.png)

### d19-19 · Draft an enrollment request

```bash
awk '$1=="billing" {print "enroll",$1}' wanted > actions; cat actions
```

**Check** · Look for `enroll billing` in the output.

![billing · Draft an enrollment request](screens/d19-19.png)

### d19-20 · Flag retirement for review

```bash
echo 'review legacy' >> actions; wc -l actions
```

**Check** · Look for `2 actions` in the output.

![billing · Flag retirement for review](screens/d19-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
