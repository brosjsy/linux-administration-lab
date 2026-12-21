# Shift 40 · Warehouse

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Missed warehouse backup

Prepare this simulated ticket.

```bash
mkdir warehouse-40-1 && cd warehouse-40-1
printf 'warehouse 0\nother 1\n' > completed; printf 'other\nwarehouse\n' > required
```

### d40-01 · Review job status

```bash
cat completed
```

**Check** · Look for `warehouse 0` in the output.

![warehouse · Review job status](screens/d40-01.png)

### d40-02 · List successful jobs

```bash
awk '$2==1 {print $1}' completed > good; cat good
```

**Check** · Look for `other` in the output.

![warehouse · List successful jobs](screens/d40-02.png)

### d40-03 · Find jobs without a success record

```bash
comm -23 <(sort required) <(sort good) | tee missing
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Find jobs without a success record](screens/d40-03.png)

### d40-04 · Retry with a small snapshot

```bash
tar czf warehouse.tgz required completed; tar tzf warehouse.tgz
```

**Check** · Look for `completed` in the output.

![warehouse · Retry with a small snapshot](screens/d40-04.png)

### d40-05 · Compare archived job metadata

```bash
tar xOf warehouse.tgz completed | cmp - completed && echo 'warehouse metadata matches'
```

**Check** · Look for `metadata matches` in the output.

![warehouse · Compare archived job metadata](screens/d40-05.png)

## 10:00 Support request · Unapproved warehouse access

Prepare this simulated ticket.

```bash
mkdir warehouse-40-2 && cd warehouse-40-2
printf 'ana\nben\n' > approved; printf 'ana\nwarehouse\n' > actual
```

### d40-06 · Identify unapproved access

```bash
comm -13 <(sort approved) <(sort actual)
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Identify unapproved access](screens/d40-06.png)

### d40-07 · Find missing approved users

```bash
comm -23 <(sort approved) <(sort actual)
```

**Check** · Look for `ben` in the output.

![warehouse · Find missing approved users](screens/d40-07.png)

### d40-08 · Find memberships that can remain

```bash
comm -12 <(sort approved) <(sort actual)
```

**Check** · Look for `ana` in the output.

![warehouse · Find memberships that can remain](screens/d40-08.png)

### d40-09 · Stage only approved membership

```bash
sort -u approved > proposed; cat proposed
```

**Check** · Look for `ben` in the output.

![warehouse · Stage only approved membership](screens/d40-09.png)

### d40-10 · Check the review proposal

```bash
cmp proposed approved && echo 'approved set matches'
```

**Check** · Look for `approved set matches` in the output.

![warehouse · Check the review proposal](screens/d40-10.png)

## 13:00 Change window · warehouse mirror configuration validation

Prepare this simulated ticket.

```bash
mkdir warehouse-40-3 && cd warehouse-40-3
printf '{"node":"warehouse","replicas":0}\n' > site.json
```

### d40-11 · Inspect desired scale

```bash
jq '.replicas' site.json
```

**Check** · Look for `^0$` in the output.

![warehouse · Inspect desired scale](screens/d40-11.png)

### d40-12 · Reject a zero-sized pool

```bash
if jq -e '.replicas>0' site.json; then exit 1; fi
```

**Check** · Look for `false` in the output.

![warehouse · Reject a zero-sized pool](screens/d40-12.png)

### d40-13 · Prepare a two-node rollout

```bash
jq '.replicas=2' site.json > plan; jq '.replicas' plan
```

**Check** · Look for `^2$` in the output.

![warehouse · Prepare a two-node rollout](screens/d40-13.png)

### d40-14 · Check capacity boundaries

```bash
jq -e '.replicas>=2 and .replicas<=4' plan
```

**Check** · Look for `true` in the output.

![warehouse · Check capacity boundaries](screens/d40-14.png)

### d40-15 · Publish the validated plan locally

```bash
mv plan site.json; jq -r '[.node,.replicas] | join(" ")' site.json
```

**Check** · Look for `warehouse` in the output.

![warehouse · Publish the validated plan locally](screens/d40-15.png)

## 16:00 Handover · warehouse change window reconciliation

Prepare this simulated ticket.

```bash
mkdir warehouse-40-4 && cd warehouse-40-4
printf 'C91 review\nC21 approved\n' > requested; printf 'C21 success\nC91 pending\n' > executed
```

### d40-16 · Read the approved list

```bash
grep approved requested
```

**Check** · Look for `C21` in the output.

![warehouse · Read the approved list](screens/d40-16.png)

### d40-17 · Locate unresolved changes

```bash
grep pending executed
```

**Check** · Look for `C91` in the output.

![warehouse · Locate unresolved changes](screens/d40-17.png)

### d40-18 · Join change outcomes with approvals

```bash
join <(sort requested) <(sort executed) > combined; cat combined
```

**Check** · Look for `approved success` in the output.

![warehouse · Join change outcomes with approvals](screens/d40-18.png)

### d40-19 · Check for unapproved successful changes

```bash
awk '$2!="approved" && $3=="success"{n++}END{print n+0,"violations"}' combined
```

**Check** · Look for `0 violations` in the output.

![warehouse · Check for unapproved successful changes](screens/d40-19.png)

### d40-20 · Write the next shift action

```bash
awk '$3=="pending"{print "review",$1}' combined > handover; cat handover
```

**Check** · Look for `review C91` in the output.

![warehouse · Write the next shift action](screens/d40-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
