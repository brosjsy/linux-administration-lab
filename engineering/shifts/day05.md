# Shift 05 · Dispatch

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Queue saturation at dispatch

Prepare this simulated ticket.

```bash
mkdir dispatch-05-1 && cd dispatch-05-1
printf '07 11\n08 98\n09 78\n' > queue
```

### d05-01 · Find maximum backlog

```bash
sort -k2nr queue | head -1
```

**Check** · Look for `08 98` in the output.

![dispatch · Find maximum backlog](screens/d05-01.png)

### d05-02 · Compare the last two samples

```bash
tail -2 queue
```

**Check** · Look for `09 78` in the output.

![dispatch · Compare the last two samples](screens/d05-02.png)

### d05-03 · Determine net drain in one hour

```bash
awk 'NR==2{a=$2} NR==3{print a-$2,"drained"}' queue
```

**Check** · Look for `20 drained` in the output.

![dispatch · Determine net drain in one hour](screens/d05-03.png)

### d05-04 · Estimate hours to drain at this rate

```bash
awk 'END {print $2/20,"hours"}' queue
```

**Check** · Look for `hours` in the output.

![dispatch · Estimate hours to drain at this rate](screens/d05-04.png)

### d05-05 · Identify unresolved backlog

```bash
awk 'END {if($2>50)print "dispatch needs capacity"}' queue
```

**Check** · Look for `needs capacity` in the output.

![dispatch · Identify unresolved backlog](screens/d05-05.png)

## 10:00 Support request · Mixed dispatch ownership records

Prepare this simulated ticket.

```bash
mkdir dispatch-05-2 && cd dispatch-05-2
printf 'lee:1001\ndispatch:1098\nben:1098\n' > users
```

### d05-06 · Locate duplicate IDs

```bash
cut -d: -f2 users | sort | uniq -d
```

**Check** · Look for `1098` in the output.

![dispatch · Locate duplicate IDs](screens/d05-06.png)

### d05-07 · Identify affected names

```bash
awk -F: '$2==1098 {print $1}' users
```

**Check** · Look for `ben` in the output.

![dispatch · Identify affected names](screens/d05-07.png)

### d05-08 · Stage an unused sample ID

```bash
sed 's/^ben:.*/ben:2098/' users > next; grep ben next
```

**Check** · Look for `ben:2098` in the output.

![dispatch · Stage an unused sample ID](screens/d05-08.png)

### d05-09 · Recheck uniqueness

```bash
cut -d: -f2 next | sort -u | wc -l
```

**Check** · Look for `^3$` in the output.

![dispatch · Recheck uniqueness](screens/d05-09.png)

### d05-10 · Confirm the approved account kept its ID

```bash
grep '^dispatch:' next
```

**Check** · Look for `dispatch:1098` in the output.

![dispatch · Confirm the approved account kept its ID](screens/d05-10.png)

## 13:00 Change window · Staged dispatch deployment variables

Prepare this simulated ticket.

```bash
mkdir dispatch-05-3 && cd dispatch-05-3
printf 'APP=dispatch\nPORT=8098\n' > runtime; printf 'APP\nPORT\nREGION\n' > required
```

### d05-11 · Inventory only variable names

```bash
cut -d= -f1 runtime
```

**Check** · Look for `APP` in the output.

![dispatch · Inventory only variable names](screens/d05-11.png)

### d05-12 · Find missing keys

```bash
comm -23 <(sort required) <(cut -d= -f1 runtime | sort)
```

**Check** · Look for `REGION` in the output.

![dispatch · Find missing keys](screens/d05-12.png)

### d05-13 · Add a nonsecret regional setting

```bash
echo 'REGION=dispatch' >> runtime; grep REGION runtime
```

**Check** · Look for `REGION=dispatch` in the output.

![dispatch · Add a nonsecret regional setting](screens/d05-13.png)

### d05-14 · Check for key duplication

```bash
cut -d= -f1 runtime | sort | uniq -d | wc -l
```

**Check** · Look for `^0$` in the output.

![dispatch · Check for key duplication](screens/d05-14.png)

### d05-15 · Verify all required settings exist

```bash
cmp <(sort required) <(cut -d= -f1 runtime | sort) && echo 'complete'
```

**Check** · Look for `complete` in the output.

![dispatch · Verify all required settings exist](screens/d05-15.png)

## 16:00 Handover · dispatch incident timeline

Prepare this simulated ticket.

```bash
mkdir dispatch-05-4 && cd dispatch-05-4
printf '10:09 resolved\n10:02 alert\n10:05 mitigated\n' > events
```

### d05-16 · Order the event timeline

```bash
sort events > timeline; head -1 timeline
```

**Check** · Look for `10:02 alert` in the output.

![dispatch · Order the event timeline](screens/d05-16.png)

### d05-17 · Identify mitigation time

```bash
grep mitigated timeline
```

**Check** · Look for `10:05` in the output.

![dispatch · Identify mitigation time](screens/d05-17.png)

### d05-18 · Calculate minutes to mitigation

```bash
awk -F'[: ]' 'NR==1{t=$2} NR==2{print $2-t,"minutes"}' timeline
```

**Check** · Look for `3 minutes` in the output.

![dispatch · Calculate minutes to mitigation](screens/d05-18.png)

### d05-19 · Calculate time until resolution

```bash
awk -F'[: ]' 'NR==1{t=$2} END{print $2-t,"minutes"}' timeline
```

**Check** · Look for `7 minutes` in the output.

![dispatch · Calculate time until resolution](screens/d05-19.png)

### d05-20 · Prepare timeline evidence

```bash
sed 's/^/dispatch /' timeline > handoff; tail -1 handoff
```

**Check** · Look for `dispatch 10:09 resolved` in the output.

![dispatch · Prepare timeline evidence](screens/d05-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
