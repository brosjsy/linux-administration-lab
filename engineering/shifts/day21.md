# Shift 21 · Catalog

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Missed catalog backup

Prepare this simulated ticket.

```bash
mkdir catalog-21-1 && cd catalog-21-1
printf 'catalog 0\nother 1\n' > completed; printf 'other\ncatalog\n' > required
```

### d21-01 · Review job status

```bash
cat completed
```

**Check** · Look for `catalog 0` in the output.

![catalog · Review job status](screens/d21-01.png)

### d21-02 · List successful jobs

```bash
awk '$2==1 {print $1}' completed > good; cat good
```

**Check** · Look for `other` in the output.

![catalog · List successful jobs](screens/d21-02.png)

### d21-03 · Find jobs without a success record

```bash
comm -23 <(sort required) <(sort good) | tee missing
```

**Check** · Look for `^catalog$` in the output.

![catalog · Find jobs without a success record](screens/d21-03.png)

### d21-04 · Retry with a small snapshot

```bash
tar czf catalog.tgz required completed; tar tzf catalog.tgz
```

**Check** · Look for `completed` in the output.

![catalog · Retry with a small snapshot](screens/d21-04.png)

### d21-05 · Compare archived job metadata

```bash
tar xOf catalog.tgz completed | cmp - completed && echo 'catalog metadata matches'
```

**Check** · Look for `metadata matches` in the output.

![catalog · Compare archived job metadata](screens/d21-05.png)

## 10:00 Support request · Mixed catalog ownership records

Prepare this simulated ticket.

```bash
mkdir catalog-21-2 && cd catalog-21-2
printf 'lee:1001\ncatalog:1090\nben:1090\n' > users
```

### d21-06 · Locate duplicate IDs

```bash
cut -d: -f2 users | sort | uniq -d
```

**Check** · Look for `1090` in the output.

![catalog · Locate duplicate IDs](screens/d21-06.png)

### d21-07 · Identify affected names

```bash
awk -F: '$2==1090 {print $1}' users
```

**Check** · Look for `ben` in the output.

![catalog · Identify affected names](screens/d21-07.png)

### d21-08 · Stage an unused sample ID

```bash
sed 's/^ben:.*/ben:2090/' users > next; grep ben next
```

**Check** · Look for `ben:2090` in the output.

![catalog · Stage an unused sample ID](screens/d21-08.png)

### d21-09 · Recheck uniqueness

```bash
cut -d: -f2 next | sort -u | wc -l
```

**Check** · Look for `^3$` in the output.

![catalog · Recheck uniqueness](screens/d21-09.png)

### d21-10 · Confirm the approved account kept its ID

```bash
grep '^catalog:' next
```

**Check** · Look for `catalog:1090` in the output.

![catalog · Confirm the approved account kept its ID](screens/d21-10.png)

## 13:00 Change window · Check catalog container settings

Prepare this simulated ticket.

```bash
mkdir catalog-21-3 && cd catalog-21-3
echo '{"app":"catalog","privileged":true,"memory":90}' > config.json
```

### d21-11 · Parse the release metadata

```bash
jq -r '.app' config.json
```

**Check** · Look for `^catalog$` in the output.

![catalog · Parse the release metadata](screens/d21-11.png)

### d21-12 · Identify privileged mode

```bash
jq '.privileged' config.json
```

**Check** · Look for `true` in the output.

![catalog · Identify privileged mode](screens/d21-12.png)

### d21-13 · Draft a restricted deployment

```bash
jq '.privileged=false' config.json > restricted; jq . restricted
```

**Check** · Look for `false` in the output.

![catalog · Draft a restricted deployment](screens/d21-13.png)

### d21-14 · Verify the memory allocation survived

```bash
jq -e '.memory==90' restricted
```

**Check** · Look for `true` in the output.

![catalog · Verify the memory allocation survived](screens/d21-14.png)

### d21-15 · Block elevated deployment

```bash
jq -e '.privileged==false and .memory>0' restricted
```

**Check** · Look for `true` in the output.

![catalog · Block elevated deployment](screens/d21-15.png)

## 16:00 Handover · catalog package rollback record

Prepare this simulated ticket.

```bash
mkdir catalog-21-4 && cd catalog-21-4
printf 'app 1.2.90\nlib 3.1\n' > stable; sed 's/^app .*/app 2.0/' stable > live
```

### d21-16 · Locate the installed application version

```bash
grep app live
```

**Check** · Look for `2.0` in the output.

![catalog · Locate the installed application version](screens/d21-16.png)

### d21-17 · Check the last known good build

```bash
grep app stable
```

**Check** · Look for `1.2.90` in the output.

![catalog · Check the last known good build](screens/d21-17.png)

### d21-18 · Validate the library stayed constant

```bash
cmp <(grep lib live) <(grep lib stable) && echo unchanged
```

**Check** · Look for `unchanged` in the output.

![catalog · Validate the library stayed constant](screens/d21-18.png)

### d21-19 · Stage the rollback manifest

```bash
cp stable rollback; cat rollback
```

**Check** · Look for `1.2.90` in the output.

![catalog · Stage the rollback manifest](screens/d21-19.png)

### d21-20 · Commit the simulated rollback

```bash
mv rollback live; cmp stable live && echo 'manifest restored'
```

**Check** · Look for `manifest restored` in the output.

![catalog · Commit the simulated rollback](screens/d21-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
