# Shift 06 · Dispatch

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Memory pressure on dispatch

Prepare this simulated ticket.

```bash
mkdir dispatch-06-1 && cd dispatch-06-1
printf 'MemTotal: 1024 kB\nMemAvailable: 93 kB\nSwapFree: 0 kB\n' > meminfo
```

### d06-01 · Identify available memory

```bash
grep MemAvailable meminfo
```

**Check** · Look for `93 kB` in the output.

![dispatch · Identify available memory](screens/d06-01.png)

### d06-02 · Check for free swap

```bash
grep SwapFree meminfo
```

**Check** · Look for `0 kB` in the output.

![dispatch · Check for free swap](screens/d06-02.png)

### d06-03 · Estimate bytes available

```bash
awk '/Available/ {print $2*1024,"bytes"}' meminfo
```

**Check** · Look for `bytes` in the output.

![dispatch · Estimate bytes available](screens/d06-03.png)

### d06-04 · Compute available percentage

```bash
awk '/Total/{t=$2} /Available/{print 100*$2/t,"%"}' meminfo
```

**Check** · Look for `%` in the output.

![dispatch · Compute available percentage](screens/d06-04.png)

### d06-05 · Escalate below ten percent

```bash
awk '/Total/{t=$2} /Available/&&$2<t/10{print "dispatch escalate"}' meminfo
```

**Check** · Look for `escalate` in the output.

![dispatch · Escalate below ten percent](screens/d06-05.png)

## 10:00 Support request · Unapproved dispatch access

Prepare this simulated ticket.

```bash
mkdir dispatch-06-2 && cd dispatch-06-2
printf 'ana\nben\n' > approved; printf 'ana\ndispatch\n' > actual
```

### d06-06 · Identify unapproved access

```bash
comm -13 <(sort approved) <(sort actual)
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Identify unapproved access](screens/d06-06.png)

### d06-07 · Find missing approved users

```bash
comm -23 <(sort approved) <(sort actual)
```

**Check** · Look for `ben` in the output.

![dispatch · Find missing approved users](screens/d06-07.png)

### d06-08 · Find memberships that can remain

```bash
comm -12 <(sort approved) <(sort actual)
```

**Check** · Look for `ana` in the output.

![dispatch · Find memberships that can remain](screens/d06-08.png)

### d06-09 · Stage only approved membership

```bash
sort -u approved > proposed; cat proposed
```

**Check** · Look for `ben` in the output.

![dispatch · Stage only approved membership](screens/d06-09.png)

### d06-10 · Check the review proposal

```bash
cmp proposed approved && echo 'approved set matches'
```

**Check** · Look for `approved set matches` in the output.

![dispatch · Check the review proposal](screens/d06-10.png)

## 13:00 Change window · Build a private dispatch artifact

Prepare this simulated ticket.

```bash
mkdir dispatch-06-3 && cd dispatch-06-3
mkdir pkg; echo 'build-93' > pkg/version; echo dispatch > pkg/name
```

### d06-11 · Inventory package contents

```bash
find pkg -type f | sort
```

**Check** · Look for `pkg/version` in the output.

![dispatch · Inventory package contents](screens/d06-11.png)

### d06-12 · Create a reproducible tarball

```bash
tar --sort=name --mtime=1970-01-01 --owner=0 --group=0 -cf app.tar pkg; tar tf app.tar
```

**Check** · Look for `pkg/name` in the output.

![dispatch · Create a reproducible tarball](screens/d06-12.png)

### d06-13 · Verify the embedded version

```bash
tar xOf app.tar pkg/version
```

**Check** · Look for `build-93` in the output.

![dispatch · Verify the embedded version](screens/d06-13.png)

### d06-14 · Record the release checksum

```bash
sha256sum app.tar > digest; cat digest
```

**Check** · Look for `app.tar` in the output.

![dispatch · Record the release checksum](screens/d06-14.png)

### d06-15 · Perform clean extraction

```bash
mkdir unpack; tar -C unpack -xf app.tar; diff -r pkg unpack/pkg && cat unpack/pkg/name
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Perform clean extraction](screens/d06-15.png)

## 16:00 Handover · Reconcile dispatch invoice exports

Prepare this simulated ticket.

```bash
mkdir dispatch-06-4 && cd dispatch-06-4
printf 'a 93\nb 50\n' > upstream; printf 'a 93\n' > downstream
```

### d06-16 · Compare row counts

```bash
wc -l upstream downstream
```

**Check** · Look for `1 downstream` in the output.

![dispatch · Compare row counts](screens/d06-16.png)

### d06-17 · Find missing keys

```bash
comm -23 <(cut -d' ' -f1 upstream) <(cut -d' ' -f1 downstream)
```

**Check** · Look for `^b$` in the output.

![dispatch · Find missing keys](screens/d06-17.png)

### d06-18 · Estimate missing value

```bash
awk 'NR==FNR{x+=$2;next}{x-=$2}END{print x,"missing"}' upstream downstream
```

**Check** · Look for `50 missing` in the output.

![dispatch · Estimate missing value](screens/d06-18.png)

### d06-19 · Stage the missing entry

```bash
grep '^b ' upstream >> downstream; cat downstream
```

**Check** · Look for `b 50` in the output.

![dispatch · Stage the missing entry](screens/d06-19.png)

### d06-20 · Verify identical exports

```bash
cmp upstream downstream && echo 'reconciled'
```

**Check** · Look for `reconciled` in the output.

![dispatch · Verify identical exports](screens/d06-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
