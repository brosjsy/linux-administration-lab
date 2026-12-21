# Shift 03 · Dispatch

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Missed dispatch backup

Prepare this simulated ticket.

```bash
mkdir dispatch-03-1 && cd dispatch-03-1
printf 'dispatch 0\nother 1\n' > completed; printf 'other\ndispatch\n' > required
```

### d03-01 · Review job status

```bash
cat completed
```

**Check** · Look for `dispatch 0` in the output.

![dispatch · Review job status](screens/d03-01.png)

### d03-02 · List successful jobs

```bash
awk '$2==1 {print $1}' completed > good; cat good
```

**Check** · Look for `other` in the output.

![dispatch · List successful jobs](screens/d03-02.png)

### d03-03 · Find jobs without a success record

```bash
comm -23 <(sort required) <(sort good) | tee missing
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Find jobs without a success record](screens/d03-03.png)

### d03-04 · Retry with a small snapshot

```bash
tar czf dispatch.tgz required completed; tar tzf dispatch.tgz
```

**Check** · Look for `completed` in the output.

![dispatch · Retry with a small snapshot](screens/d03-04.png)

### d03-05 · Compare archived job metadata

```bash
tar xOf dispatch.tgz completed | cmp - completed && echo 'dispatch metadata matches'
```

**Check** · Look for `metadata matches` in the output.

![dispatch · Compare archived job metadata](screens/d03-05.png)

## 10:00 Support request · Damaged dispatch compressed log

Prepare this simulated ticket.

```bash
mkdir dispatch-03-2 && cd dispatch-03-2
echo 'dispatch record 96' > log; gzip -c log > log.gz; head -c 10 log.gz > received.gz
```

### d03-06 · Measure the damaged payload

```bash
wc -c received.gz
```

**Check** · Look for `10 received` in the output.

![dispatch · Measure the damaged payload](screens/d03-06.png)

### d03-07 · Detect truncation

```bash
if gzip -t received.gz 2>/dev/null; then exit 1; else echo truncated; fi
```

**Check** · Look for `truncated` in the output.

![dispatch · Detect truncation](screens/d03-07.png)

### d03-08 · Request a fresh local copy

```bash
cp log.gz received.gz; gzip -t received.gz && echo verified
```

**Check** · Look for `verified` in the output.

![dispatch · Request a fresh local copy](screens/d03-08.png)

### d03-09 · Inspect one event without extraction

```bash
zgrep 'dispatch' received.gz
```

**Check** · Look for `dispatch record 96` in the output.

![dispatch · Inspect one event without extraction](screens/d03-09.png)

### d03-10 · Verify decompressed bytes

```bash
gzip -dc received.gz | cmp - log && echo identical
```

**Check** · Look for `identical` in the output.

![dispatch · Verify decompressed bytes](screens/d03-10.png)

## 13:00 Change window · Check dispatch scheduled exports

Prepare this simulated ticket.

```bash
mkdir dispatch-03-3 && cd dispatch-03-3
printf '15 2 * * * /opt/export-dispatch\n15 2 * * * /opt/archive\n' > schedule
```

### d03-11 · Find the export time

```bash
grep 'export' schedule
```

**Check** · Look for `15 2` in the output.

![dispatch · Find the export time](screens/d03-11.png)

### d03-12 · Detect overlapping schedules

```bash
cut -d' ' -f1-5 schedule | sort | uniq -d
```

**Check** · Look for `15 2` in the output.

![dispatch · Detect overlapping schedules](screens/d03-12.png)

### d03-13 · Move the archive later in a draft

```bash
sed '/archive/s/^15 2/45 3/' schedule > draft; grep archive draft
```

**Check** · Look for `45 3` in the output.

![dispatch · Move the archive later in a draft](screens/d03-13.png)

### d03-14 · Check field counts for simple entries

```bash
awk 'NF==6 {n++} END{print n,"entries"}' draft
```

**Check** · Look for `2 entries` in the output.

![dispatch · Check field counts for simple entries](screens/d03-14.png)

### d03-15 · Confirm no coincident starts

```bash
cut -d' ' -f1-5 draft | sort | uniq -d | wc -l
```

**Check** · Look for `^0$` in the output.

![dispatch · Confirm no coincident starts](screens/d03-15.png)

## 16:00 Handover · Reconcile dispatch asset inventory

Prepare this simulated ticket.

```bash
mkdir dispatch-03-4 && cd dispatch-03-4
printf 'dispatch\nweb\nworker\n' > wanted; printf 'web\nworker\nlegacy\n' > seen
```

### d03-16 · Find absent systems

```bash
comm -23 <(sort wanted) <(sort seen)
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Find absent systems](screens/d03-16.png)

### d03-17 · Identify unmanaged hosts

```bash
comm -13 <(sort wanted) <(sort seen)
```

**Check** · Look for `legacy` in the output.

![dispatch · Identify unmanaged hosts](screens/d03-17.png)

### d03-18 · Count reconciled systems

```bash
comm -12 <(sort wanted) <(sort seen) | wc -l
```

**Check** · Look for `^2$` in the output.

![dispatch · Count reconciled systems](screens/d03-18.png)

### d03-19 · Draft an enrollment request

```bash
awk '$1=="dispatch" {print "enroll",$1}' wanted > actions; cat actions
```

**Check** · Look for `enroll dispatch` in the output.

![dispatch · Draft an enrollment request](screens/d03-19.png)

### d03-20 · Flag retirement for review

```bash
echo 'review legacy' >> actions; wc -l actions
```

**Check** · Look for `2 actions` in the output.

![dispatch · Flag retirement for review](screens/d03-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
