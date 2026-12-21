# Shift 01 · Dispatch

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Capacity alert on dispatch

Prepare this simulated ticket.

```bash
mkdir dispatch-01-1 && cd dispatch-01-1
printf 'root 49\ndispatch 94\nboot 40\n' > usage
```

### d01-01 · Rank volumes by use

```bash
sort -k2nr usage
```

**Check** · Look for `dispatch 94` in the output.

![dispatch · Rank volumes by use](screens/d01-01.png)

### d01-02 · Find breaches above 85 percent

```bash
awk '$2>85' usage
```

**Check** · Look for `dispatch 94` in the output.

![dispatch · Find breaches above 85 percent](screens/d01-02.png)

### d01-03 · Calculate the excess over 80

```bash
awk '$1=="dispatch" {print $2-80}' usage
```

**Check** · Look for `^14` in the output.

![dispatch · Calculate the excess over 80](screens/d01-03.png)

### d01-04 · Project a 20 point reduction

```bash
awk '$1=="dispatch" {$2-=20} 1' usage > forecast; cat forecast
```

**Check** · Look for `dispatch 74` in the output.

![dispatch · Project a 20 point reduction](screens/d01-04.png)

### d01-05 · Check remaining breaches

```bash
awk '$2>85 {n++} END {print n+0,"over limit"}' forecast
```

**Check** · Look for `0 over limit` in the output.

![dispatch · Check remaining breaches](screens/d01-05.png)

## 10:00 Support request · Broken dispatch release link

Prepare this simulated ticket.

```bash
mkdir dispatch-01-2 && cd dispatch-01-2
mkdir releases; echo dispatch > releases/v94; ln -s releases/missing current
```

### d01-06 · Find the configured path

```bash
readlink current
```

**Check** · Look for `releases/missing` in the output.

![dispatch · Find the configured path](screens/d01-06.png)

### d01-07 · Detect a dangling link

```bash
find . -xtype l
```

**Check** · Look for `current` in the output.

![dispatch · Detect a dangling link](screens/d01-07.png)

### d01-08 · Inspect the available build

```bash
cat releases/v94
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Inspect the available build](screens/d01-08.png)

### d01-09 · Replace the link atomically

```bash
ln -s releases/v94 next; mv -Tf next current; readlink current
```

**Check** · Look for `releases/v94` in the output.

![dispatch · Replace the link atomically](screens/d01-09.png)

### d01-10 · Verify the active release

```bash
cmp releases/v94 current && cat current
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Verify the active release](screens/d01-10.png)

## 13:00 Change window · Stage dispatch web routing

Prepare this simulated ticket.

```bash
mkdir dispatch-01-3 && cd dispatch-01-3
printf '/health local\n/dispatch old\n' > routes
```

### d01-11 · Identify the traffic target

```bash
grep '^/dispatch ' routes
```

**Check** · Look for `old` in the output.

![dispatch · Identify the traffic target](screens/d01-11.png)

### d01-12 · Save the previous routing table

```bash
cp routes before; cat before
```

**Check** · Look for `health local` in the output.

![dispatch · Save the previous routing table](screens/d01-12.png)

### d01-13 · Stage the destination

```bash
sed 's|^/dispatch old$|/dispatch green|' before > candidate; grep green candidate
```

**Check** · Look for `/dispatch green` in the output.

![dispatch · Stage the destination](screens/d01-13.png)

### d01-14 · Check that health stays local

```bash
grep -x '/health local' candidate
```

**Check** · Look for `health local` in the output.

![dispatch · Check that health stays local](screens/d01-14.png)

### d01-15 · Promote and inspect the new map

```bash
mv candidate routes; cat routes
```

**Check** · Look for `/dispatch green` in the output.

![dispatch · Promote and inspect the new map](screens/d01-15.png)

## 16:00 Handover · End-of-day dispatch backup acceptance

Prepare this simulated ticket.

```bash
mkdir dispatch-01-4 && cd dispatch-01-4
mkdir source; echo 'ticket-94' > source/dispatch; tar czf backup.tgz source
```

### d01-16 · Check archive readability

```bash
gzip -t backup.tgz && echo readable
```

**Check** · Look for `readable` in the output.

![dispatch · Check archive readability](screens/d01-16.png)

### d01-17 · Review restore paths

```bash
tar tzf backup.tgz
```

**Check** · Look for `source/dispatch` in the output.

![dispatch · Review restore paths](screens/d01-17.png)

### d01-18 · Extract into a clean location

```bash
mkdir target; tar -C target -xzf backup.tgz; find target -type f
```

**Check** · Look for `target/source/dispatch` in the output.

![dispatch · Extract into a clean location](screens/d01-18.png)

### d01-19 · Compare recovered content

```bash
diff -r source target/source && cat target/source/dispatch
```

**Check** · Look for `ticket-94` in the output.

![dispatch · Compare recovered content](screens/d01-19.png)

### d01-20 · Record restore evidence

```bash
sha256sum source/dispatch target/source/dispatch
```

**Check** · Look for `target/source/dispatch` in the output.

![dispatch · Record restore evidence](screens/d01-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
