# Shift 24 · Catalog

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Memory pressure on catalog

Prepare this simulated ticket.

```bash
mkdir catalog-24-1 && cd catalog-24-1
printf 'MemTotal: 1024 kB\nMemAvailable: 87 kB\nSwapFree: 0 kB\n' > meminfo
```

### d24-01 · Identify available memory

```bash
grep MemAvailable meminfo
```

**Check** · Look for `87 kB` in the output.

![catalog · Identify available memory](screens/d24-01.png)

### d24-02 · Check for free swap

```bash
grep SwapFree meminfo
```

**Check** · Look for `0 kB` in the output.

![catalog · Check for free swap](screens/d24-02.png)

### d24-03 · Estimate bytes available

```bash
awk '/Available/ {print $2*1024,"bytes"}' meminfo
```

**Check** · Look for `bytes` in the output.

![catalog · Estimate bytes available](screens/d24-03.png)

### d24-04 · Compute available percentage

```bash
awk '/Total/{t=$2} /Available/{print 100*$2/t,"%"}' meminfo
```

**Check** · Look for `%` in the output.

![catalog · Compute available percentage](screens/d24-04.png)

### d24-05 · Escalate below ten percent

```bash
awk '/Total/{t=$2} /Available/&&$2<t/10{print "catalog escalate"}' meminfo
```

**Check** · Look for `escalate` in the output.

![catalog · Escalate below ten percent](screens/d24-05.png)

## 10:00 Support request · Failed catalog shell deployment

Prepare this simulated ticket.

```bash
mkdir catalog-24-2 && cd catalog-24-2
printf 'if true; then\necho catalog\n' > start.sh
```

### d24-06 · Detect incomplete shell syntax

```bash
if bash -n start.sh 2> err; then exit 1; fi; head -1 err
```

**Check** · Look for `syntax error` in the output.

![catalog · Detect incomplete shell syntax](screens/d24-06.png)

### d24-07 · Number source lines

```bash
nl -ba start.sh
```

**Check** · Look for `echo catalog` in the output.

![catalog · Number source lines](screens/d24-07.png)

### d24-08 · Stage the missing terminator

```bash
cp start.sh next; echo fi >> next; tail -1 next
```

**Check** · Look for `^fi$` in the output.

![catalog · Stage the missing terminator](screens/d24-08.png)

### d24-09 · Validate the candidate without executing it

```bash
bash -n next && echo 'syntax OK'
```

**Check** · Look for `syntax OK` in the output.

![catalog · Validate the candidate without executing it](screens/d24-09.png)

### d24-10 · Test the approved script locally

```bash
bash next
```

**Check** · Look for `^catalog$` in the output.

![catalog · Test the approved script locally](screens/d24-10.png)

## 13:00 Change window · catalog recovery bundle for support

Prepare this simulated ticket.

```bash
mkdir catalog-24-3 && cd catalog-24-3
mkdir incident; printf 'id=87\nuser=catalog\n' > incident/ticket; echo 'service unavailable' > incident/event
```

### d24-11 · List the collection scope

```bash
ls incident
```

**Check** · Look for `event` in the output.

![catalog · List the collection scope](screens/d24-11.png)

### d24-12 · Create a redacted ticket copy

```bash
mkdir share; sed 's/^user=.*/user=redacted/' incident/ticket > share/ticket; cat share/ticket
```

**Check** · Look for `redacted` in the output.

![catalog · Create a redacted ticket copy](screens/d24-12.png)

### d24-13 · Include the observed failure

```bash
cp incident/event share/; cat share/event
```

**Check** · Look for `unavailable` in the output.

![catalog · Include the observed failure](screens/d24-13.png)

### d24-14 · Test that the username was removed

```bash
if grep -r 'catalog' share; then exit 1; else echo 'privacy check passed'; fi
```

**Check** · Look for `privacy check passed` in the output.

![catalog · Test that the username was removed](screens/d24-14.png)

### d24-15 · Seal the report for handover

```bash
tar czf support.tgz share; tar tzf support.tgz
```

**Check** · Look for `share/ticket` in the output.

![catalog · Seal the report for handover](screens/d24-15.png)

## 16:00 Handover · catalog change window reconciliation

Prepare this simulated ticket.

```bash
mkdir catalog-24-4 && cd catalog-24-4
printf 'C87 review\nC21 approved\n' > requested; printf 'C21 success\nC87 pending\n' > executed
```

### d24-16 · Read the approved list

```bash
grep approved requested
```

**Check** · Look for `C21` in the output.

![catalog · Read the approved list](screens/d24-16.png)

### d24-17 · Locate unresolved changes

```bash
grep pending executed
```

**Check** · Look for `C87` in the output.

![catalog · Locate unresolved changes](screens/d24-17.png)

### d24-18 · Join change outcomes with approvals

```bash
join <(sort requested) <(sort executed) > combined; cat combined
```

**Check** · Look for `approved success` in the output.

![catalog · Join change outcomes with approvals](screens/d24-18.png)

### d24-19 · Check for unapproved successful changes

```bash
awk '$2!="approved" && $3=="success"{n++}END{print n+0,"violations"}' combined
```

**Check** · Look for `0 violations` in the output.

![catalog · Check for unapproved successful changes](screens/d24-19.png)

### d24-20 · Write the next shift action

```bash
awk '$3=="pending"{print "review",$1}' combined > handover; cat handover
```

**Check** · Look for `review C87` in the output.

![catalog · Write the next shift action](screens/d24-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
