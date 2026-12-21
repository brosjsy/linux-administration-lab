# Shift 27 · Catalog

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Stale catalog DNS entry

Prepare this simulated ticket.

```bash
mkdir catalog-27-1 && cd catalog-27-1
printf '192.0.2.1 api\n192.0.2.96 catalog\n192.0.2.2 catalog\n' > hosts
```

### d27-01 · Identify duplicated names

```bash
awk '{print $2}' hosts | sort | uniq -d
```

**Check** · Look for `^catalog$` in the output.

![catalog · Identify duplicated names](screens/d27-01.png)

### d27-02 · List competing addresses

```bash
awk '$2=="catalog" {print $1}' hosts
```

**Check** · Look for `192.0.2.96` in the output.

![catalog · List competing addresses](screens/d27-02.png)

### d27-03 · Retain the approved address

```bash
awk '$2!="catalog" || $1=="192.0.2.96"' hosts > corrected; cat corrected
```

**Check** · Look for `192.0.2.96 catalog` in the output.

![catalog · Retain the approved address](screens/d27-03.png)

### d27-04 · Verify unique mappings

```bash
awk '$2=="catalog"{n++} END{print n,"record"}' corrected
```

**Check** · Look for `1 record` in the output.

![catalog · Verify unique mappings](screens/d27-04.png)

### d27-05 · Check unrelated names stayed intact

```bash
cmp <(grep ' api$' hosts) <(grep ' api$' corrected) && echo 'api unchanged'
```

**Check** · Look for `api unchanged` in the output.

![catalog · Check unrelated names stayed intact](screens/d27-05.png)

## 10:00 Support request · Broken catalog release link

Prepare this simulated ticket.

```bash
mkdir catalog-27-2 && cd catalog-27-2
mkdir releases; echo catalog > releases/v96; ln -s releases/missing current
```

### d27-06 · Find the configured path

```bash
readlink current
```

**Check** · Look for `releases/missing` in the output.

![catalog · Find the configured path](screens/d27-06.png)

### d27-07 · Detect a dangling link

```bash
find . -xtype l
```

**Check** · Look for `current` in the output.

![catalog · Detect a dangling link](screens/d27-07.png)

### d27-08 · Inspect the available build

```bash
cat releases/v96
```

**Check** · Look for `^catalog$` in the output.

![catalog · Inspect the available build](screens/d27-08.png)

### d27-09 · Replace the link atomically

```bash
ln -s releases/v96 next; mv -Tf next current; readlink current
```

**Check** · Look for `releases/v96` in the output.

![catalog · Replace the link atomically](screens/d27-09.png)

### d27-10 · Verify the active release

```bash
cmp releases/v96 current && cat current
```

**Check** · Look for `^catalog$` in the output.

![catalog · Verify the active release](screens/d27-10.png)

## 13:00 Change window · Check catalog scheduled exports

Prepare this simulated ticket.

```bash
mkdir catalog-27-3 && cd catalog-27-3
printf '15 2 * * * /opt/export-catalog\n15 2 * * * /opt/archive\n' > schedule
```

### d27-11 · Find the export time

```bash
grep 'export' schedule
```

**Check** · Look for `15 2` in the output.

![catalog · Find the export time](screens/d27-11.png)

### d27-12 · Detect overlapping schedules

```bash
cut -d' ' -f1-5 schedule | sort | uniq -d
```

**Check** · Look for `15 2` in the output.

![catalog · Detect overlapping schedules](screens/d27-12.png)

### d27-13 · Move the archive later in a draft

```bash
sed '/archive/s/^15 2/45 3/' schedule > draft; grep archive draft
```

**Check** · Look for `45 3` in the output.

![catalog · Move the archive later in a draft](screens/d27-13.png)

### d27-14 · Check field counts for simple entries

```bash
awk 'NF==6 {n++} END{print n,"entries"}' draft
```

**Check** · Look for `2 entries` in the output.

![catalog · Check field counts for simple entries](screens/d27-14.png)

### d27-15 · Confirm no coincident starts

```bash
cut -d' ' -f1-5 draft | sort | uniq -d | wc -l
```

**Check** · Look for `^0$` in the output.

![catalog · Confirm no coincident starts](screens/d27-15.png)

## 16:00 Handover · catalog incident timeline

Prepare this simulated ticket.

```bash
mkdir catalog-27-4 && cd catalog-27-4
printf '10:09 resolved\n10:02 alert\n10:05 mitigated\n' > events
```

### d27-16 · Order the event timeline

```bash
sort events > timeline; head -1 timeline
```

**Check** · Look for `10:02 alert` in the output.

![catalog · Order the event timeline](screens/d27-16.png)

### d27-17 · Identify mitigation time

```bash
grep mitigated timeline
```

**Check** · Look for `10:05` in the output.

![catalog · Identify mitigation time](screens/d27-17.png)

### d27-18 · Calculate minutes to mitigation

```bash
awk -F'[: ]' 'NR==1{t=$2} NR==2{print $2-t,"minutes"}' timeline
```

**Check** · Look for `3 minutes` in the output.

![catalog · Calculate minutes to mitigation](screens/d27-18.png)

### d27-19 · Calculate time until resolution

```bash
awk -F'[: ]' 'NR==1{t=$2} END{print $2-t,"minutes"}' timeline
```

**Check** · Look for `7 minutes` in the output.

![catalog · Calculate time until resolution](screens/d27-19.png)

### d27-20 · Prepare timeline evidence

```bash
sed 's/^/catalog /' timeline > handoff; tail -1 handoff
```

**Check** · Look for `catalog 10:09 resolved` in the output.

![catalog · Prepare timeline evidence](screens/d27-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
