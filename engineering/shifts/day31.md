# Shift 31 · Warehouse

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Expired warehouse account review

Prepare this simulated ticket.

```bash
mkdir warehouse-31-1 && cd warehouse-31-1
printf 'lee 30\nwarehouse 88\nben 15\n' > ages
```

### d31-01 · Sort password ages

```bash
sort -nk2 ages
```

**Check** · Look for `warehouse 88` in the output.

![warehouse · Sort password ages](screens/d31-01.png)

### d31-02 · Identify accounts above 85 days

```bash
awk '$2>85 {print $1}' ages
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Identify accounts above 85 days](screens/d31-02.png)

### d31-03 · Estimate the grace period breach

```bash
awk '$2>80 {print $1,$2-80}' ages
```

**Check** · Look for `warehouse 8` in the output.

![warehouse · Estimate the grace period breach](screens/d31-03.png)

### d31-04 · Stage a review list

```bash
awk '$2>85 {print $1,"verify owner"}' ages > review; cat review
```

**Check** · Look for `verify owner` in the output.

![warehouse · Stage a review list](screens/d31-04.png)

### d31-05 · Protect the review list

```bash
chmod 600 review; stat -c '%a %n' review
```

**Check** · Look for `600 review` in the output.

![warehouse · Protect the review list](screens/d31-05.png)

## 10:00 Support request · Broken warehouse archive manifest

Prepare this simulated ticket.

```bash
mkdir warehouse-31-2 && cd warehouse-31-2
mkdir evidence; echo 'event 88' > evidence/warehouse; sha256sum evidence/warehouse > manifest; cp evidence/warehouse backup; echo invalid >> evidence/warehouse
```

### d31-06 · Locate the suspect artifact

```bash
cat manifest
```

**Check** · Look for `evidence/warehouse` in the output.

![warehouse · Locate the suspect artifact](screens/d31-06.png)

### d31-07 · Confirm checksum failure

```bash
if sha256sum -c manifest > result 2>&1; then exit 1; fi; grep FAILED result
```

**Check** · Look for `FAILED` in the output.

![warehouse · Confirm checksum failure](screens/d31-07.png)

### d31-08 · Inspect the unexpected addition

```bash
tail -1 evidence/warehouse
```

**Check** · Look for `invalid` in the output.

![warehouse · Inspect the unexpected addition](screens/d31-08.png)

### d31-09 · Preserve the damaged copy before recovery

```bash
cp evidence/warehouse damaged; cp backup evidence/warehouse; tail -1 damaged
```

**Check** · Look for `invalid` in the output.

![warehouse · Preserve the damaged copy before recovery](screens/d31-09.png)

### d31-10 · Revalidate restored evidence

```bash
sha256sum -c manifest
```

**Check** · Look for `OK` in the output.

![warehouse · Revalidate restored evidence](screens/d31-10.png)

## 13:00 Change window · warehouse recovery bundle for support

Prepare this simulated ticket.

```bash
mkdir warehouse-31-3 && cd warehouse-31-3
mkdir incident; printf 'id=88\nuser=warehouse\n' > incident/ticket; echo 'service unavailable' > incident/event
```

### d31-11 · List the collection scope

```bash
ls incident
```

**Check** · Look for `event` in the output.

![warehouse · List the collection scope](screens/d31-11.png)

### d31-12 · Create a redacted ticket copy

```bash
mkdir share; sed 's/^user=.*/user=redacted/' incident/ticket > share/ticket; cat share/ticket
```

**Check** · Look for `redacted` in the output.

![warehouse · Create a redacted ticket copy](screens/d31-12.png)

### d31-13 · Include the observed failure

```bash
cp incident/event share/; cat share/event
```

**Check** · Look for `unavailable` in the output.

![warehouse · Include the observed failure](screens/d31-13.png)

### d31-14 · Test that the username was removed

```bash
if grep -r 'warehouse' share; then exit 1; else echo 'privacy check passed'; fi
```

**Check** · Look for `privacy check passed` in the output.

![warehouse · Test that the username was removed](screens/d31-14.png)

### d31-15 · Seal the report for handover

```bash
tar czf support.tgz share; tar tzf support.tgz
```

**Check** · Look for `share/ticket` in the output.

![warehouse · Seal the report for handover](screens/d31-15.png)

## 16:00 Handover · Reconcile warehouse asset inventory

Prepare this simulated ticket.

```bash
mkdir warehouse-31-4 && cd warehouse-31-4
printf 'warehouse\nweb\nworker\n' > wanted; printf 'web\nworker\nlegacy\n' > seen
```

### d31-16 · Find absent systems

```bash
comm -23 <(sort wanted) <(sort seen)
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Find absent systems](screens/d31-16.png)

### d31-17 · Identify unmanaged hosts

```bash
comm -13 <(sort wanted) <(sort seen)
```

**Check** · Look for `legacy` in the output.

![warehouse · Identify unmanaged hosts](screens/d31-17.png)

### d31-18 · Count reconciled systems

```bash
comm -12 <(sort wanted) <(sort seen) | wc -l
```

**Check** · Look for `^2$` in the output.

![warehouse · Count reconciled systems](screens/d31-18.png)

### d31-19 · Draft an enrollment request

```bash
awk '$1=="warehouse" {print "enroll",$1}' wanted > actions; cat actions
```

**Check** · Look for `enroll warehouse` in the output.

![warehouse · Draft an enrollment request](screens/d31-19.png)

### d31-20 · Flag retirement for review

```bash
echo 'review legacy' >> actions; wc -l actions
```

**Check** · Look for `2 actions` in the output.

![warehouse · Flag retirement for review](screens/d31-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
