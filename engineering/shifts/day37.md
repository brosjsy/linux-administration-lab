# Shift 37 · Warehouse

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Runaway warehouse process report

Prepare this simulated ticket.

```bash
mkdir warehouse-37-1 && cd warehouse-37-1
printf '100 warehouse 94\n101 worker 5\n102 warehouse 6\n' > cpu
```

### d37-01 · Find the busiest process

```bash
sort -k3nr cpu | head -1
```

**Check** · Look for `100 warehouse` in the output.

![warehouse · Find the busiest process](screens/d37-01.png)

### d37-02 · Count processes by service

```bash
awk '{print $2}' cpu | sort | uniq -c
```

**Check** · Look for `2 warehouse` in the output.

![warehouse · Count processes by service](screens/d37-02.png)

### d37-03 · Aggregate CPU across workers

```bash
awk '$2=="warehouse"{sum+=$3}END{print sum,"percent"}' cpu
```

**Check** · Look for `percent` in the output.

![warehouse · Aggregate CPU across workers](screens/d37-03.png)

### d37-04 · Find individual CPU breaches

```bash
awk '$3>85 {print "PID",$1}' cpu
```

**Check** · Look for `PID 100` in the output.

![warehouse · Find individual CPU breaches](screens/d37-04.png)

### d37-05 · Prepare evidence without killing anything

```bash
awk '$3>85 {print $2,"PID",$1,$3"%"}' cpu > hot; cat hot
```

**Check** · Look for `warehouse PID 100` in the output.

![warehouse · Prepare evidence without killing anything](screens/d37-05.png)

## 10:00 Support request · Damaged warehouse compressed log

Prepare this simulated ticket.

```bash
mkdir warehouse-37-2 && cd warehouse-37-2
echo 'warehouse record 94' > log; gzip -c log > log.gz; head -c 10 log.gz > received.gz
```

### d37-06 · Measure the damaged payload

```bash
wc -c received.gz
```

**Check** · Look for `10 received` in the output.

![warehouse · Measure the damaged payload](screens/d37-06.png)

### d37-07 · Detect truncation

```bash
if gzip -t received.gz 2>/dev/null; then exit 1; else echo truncated; fi
```

**Check** · Look for `truncated` in the output.

![warehouse · Detect truncation](screens/d37-07.png)

### d37-08 · Request a fresh local copy

```bash
cp log.gz received.gz; gzip -t received.gz && echo verified
```

**Check** · Look for `verified` in the output.

![warehouse · Request a fresh local copy](screens/d37-08.png)

### d37-09 · Inspect one event without extraction

```bash
zgrep 'warehouse' received.gz
```

**Check** · Look for `warehouse record 94` in the output.

![warehouse · Inspect one event without extraction](screens/d37-09.png)

### d37-10 · Verify decompressed bytes

```bash
gzip -dc received.gz | cmp - log && echo identical
```

**Check** · Look for `identical` in the output.

![warehouse · Verify decompressed bytes](screens/d37-10.png)

## 13:00 Change window · Build a private warehouse artifact

Prepare this simulated ticket.

```bash
mkdir warehouse-37-3 && cd warehouse-37-3
mkdir pkg; echo 'build-94' > pkg/version; echo warehouse > pkg/name
```

### d37-11 · Inventory package contents

```bash
find pkg -type f | sort
```

**Check** · Look for `pkg/version` in the output.

![warehouse · Inventory package contents](screens/d37-11.png)

### d37-12 · Create a reproducible tarball

```bash
tar --sort=name --mtime=1970-01-01 --owner=0 --group=0 -cf app.tar pkg; tar tf app.tar
```

**Check** · Look for `pkg/name` in the output.

![warehouse · Create a reproducible tarball](screens/d37-12.png)

### d37-13 · Verify the embedded version

```bash
tar xOf app.tar pkg/version
```

**Check** · Look for `build-94` in the output.

![warehouse · Verify the embedded version](screens/d37-13.png)

### d37-14 · Record the release checksum

```bash
sha256sum app.tar > digest; cat digest
```

**Check** · Look for `app.tar` in the output.

![warehouse · Record the release checksum](screens/d37-14.png)

### d37-15 · Perform clean extraction

```bash
mkdir unpack; tar -C unpack -xf app.tar; diff -r pkg unpack/pkg && cat unpack/pkg/name
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Perform clean extraction](screens/d37-15.png)

## 16:00 Handover · warehouse package rollback record

Prepare this simulated ticket.

```bash
mkdir warehouse-37-4 && cd warehouse-37-4
printf 'app 1.2.94\nlib 3.1\n' > stable; sed 's/^app .*/app 2.0/' stable > live
```

### d37-16 · Locate the installed application version

```bash
grep app live
```

**Check** · Look for `2.0` in the output.

![warehouse · Locate the installed application version](screens/d37-16.png)

### d37-17 · Check the last known good build

```bash
grep app stable
```

**Check** · Look for `1.2.94` in the output.

![warehouse · Check the last known good build](screens/d37-17.png)

### d37-18 · Validate the library stayed constant

```bash
cmp <(grep lib live) <(grep lib stable) && echo unchanged
```

**Check** · Look for `unchanged` in the output.

![warehouse · Validate the library stayed constant](screens/d37-18.png)

### d37-19 · Stage the rollback manifest

```bash
cp stable rollback; cat rollback
```

**Check** · Look for `1.2.94` in the output.

![warehouse · Stage the rollback manifest](screens/d37-19.png)

### d37-20 · Commit the simulated rollback

```bash
mv rollback live; cmp stable live && echo 'manifest restored'
```

**Check** · Look for `manifest restored` in the output.

![warehouse · Commit the simulated rollback](screens/d37-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
