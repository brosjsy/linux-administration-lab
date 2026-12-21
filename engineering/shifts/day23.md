# Shift 23 · Catalog

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Queue saturation at catalog

Prepare this simulated ticket.

```bash
mkdir catalog-23-1 && cd catalog-23-1
printf '07 11\n08 92\n09 72\n' > queue
```

### d23-01 · Find maximum backlog

```bash
sort -k2nr queue | head -1
```

**Check** · Look for `08 92` in the output.

![catalog · Find maximum backlog](screens/d23-01.png)

### d23-02 · Compare the last two samples

```bash
tail -2 queue
```

**Check** · Look for `09 72` in the output.

![catalog · Compare the last two samples](screens/d23-02.png)

### d23-03 · Determine net drain in one hour

```bash
awk 'NR==2{a=$2} NR==3{print a-$2,"drained"}' queue
```

**Check** · Look for `20 drained` in the output.

![catalog · Determine net drain in one hour](screens/d23-03.png)

### d23-04 · Estimate hours to drain at this rate

```bash
awk 'END {print $2/20,"hours"}' queue
```

**Check** · Look for `hours` in the output.

![catalog · Estimate hours to drain at this rate](screens/d23-04.png)

### d23-05 · Identify unresolved backlog

```bash
awk 'END {if($2>50)print "catalog needs capacity"}' queue
```

**Check** · Look for `needs capacity` in the output.

![catalog · Identify unresolved backlog](screens/d23-05.png)

## 10:00 Support request · Broken catalog archive manifest

Prepare this simulated ticket.

```bash
mkdir catalog-23-2 && cd catalog-23-2
mkdir evidence; echo 'event 92' > evidence/catalog; sha256sum evidence/catalog > manifest; cp evidence/catalog backup; echo invalid >> evidence/catalog
```

### d23-06 · Locate the suspect artifact

```bash
cat manifest
```

**Check** · Look for `evidence/catalog` in the output.

![catalog · Locate the suspect artifact](screens/d23-06.png)

### d23-07 · Confirm checksum failure

```bash
if sha256sum -c manifest > result 2>&1; then exit 1; fi; grep FAILED result
```

**Check** · Look for `FAILED` in the output.

![catalog · Confirm checksum failure](screens/d23-07.png)

### d23-08 · Inspect the unexpected addition

```bash
tail -1 evidence/catalog
```

**Check** · Look for `invalid` in the output.

![catalog · Inspect the unexpected addition](screens/d23-08.png)

### d23-09 · Preserve the damaged copy before recovery

```bash
cp evidence/catalog damaged; cp backup evidence/catalog; tail -1 damaged
```

**Check** · Look for `invalid` in the output.

![catalog · Preserve the damaged copy before recovery](screens/d23-09.png)

### d23-10 · Revalidate restored evidence

```bash
sha256sum -c manifest
```

**Check** · Look for `OK` in the output.

![catalog · Revalidate restored evidence](screens/d23-10.png)

## 13:00 Change window · catalog mirror configuration validation

Prepare this simulated ticket.

```bash
mkdir catalog-23-3 && cd catalog-23-3
printf '{"node":"catalog","replicas":0}\n' > site.json
```

### d23-11 · Inspect desired scale

```bash
jq '.replicas' site.json
```

**Check** · Look for `^0$` in the output.

![catalog · Inspect desired scale](screens/d23-11.png)

### d23-12 · Reject a zero-sized pool

```bash
if jq -e '.replicas>0' site.json; then exit 1; fi
```

**Check** · Look for `false` in the output.

![catalog · Reject a zero-sized pool](screens/d23-12.png)

### d23-13 · Prepare a two-node rollout

```bash
jq '.replicas=2' site.json > plan; jq '.replicas' plan
```

**Check** · Look for `^2$` in the output.

![catalog · Prepare a two-node rollout](screens/d23-13.png)

### d23-14 · Check capacity boundaries

```bash
jq -e '.replicas>=2 and .replicas<=4' plan
```

**Check** · Look for `true` in the output.

![catalog · Check capacity boundaries](screens/d23-14.png)

### d23-15 · Publish the validated plan locally

```bash
mv plan site.json; jq -r '[.node,.replicas] | join(" ")' site.json
```

**Check** · Look for `catalog` in the output.

![catalog · Publish the validated plan locally](screens/d23-15.png)

## 16:00 Handover · End-of-day catalog backup acceptance

Prepare this simulated ticket.

```bash
mkdir catalog-23-4 && cd catalog-23-4
mkdir source; echo 'ticket-92' > source/catalog; tar czf backup.tgz source
```

### d23-16 · Check archive readability

```bash
gzip -t backup.tgz && echo readable
```

**Check** · Look for `readable` in the output.

![catalog · Check archive readability](screens/d23-16.png)

### d23-17 · Review restore paths

```bash
tar tzf backup.tgz
```

**Check** · Look for `source/catalog` in the output.

![catalog · Review restore paths](screens/d23-17.png)

### d23-18 · Extract into a clean location

```bash
mkdir target; tar -C target -xzf backup.tgz; find target -type f
```

**Check** · Look for `target/source/catalog` in the output.

![catalog · Extract into a clean location](screens/d23-18.png)

### d23-19 · Compare recovered content

```bash
diff -r source target/source && cat target/source/catalog
```

**Check** · Look for `ticket-92` in the output.

![catalog · Compare recovered content](screens/d23-19.png)

### d23-20 · Record restore evidence

```bash
sha256sum source/catalog target/source/catalog
```

**Check** · Look for `target/source/catalog` in the output.

![catalog · Record restore evidence](screens/d23-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
