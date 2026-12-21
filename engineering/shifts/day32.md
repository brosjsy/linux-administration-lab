# Shift 32 · Warehouse

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Queue saturation at warehouse

Prepare this simulated ticket.

```bash
mkdir warehouse-32-1 && cd warehouse-32-1
printf '07 11\n08 95\n09 75\n' > queue
```

### d32-01 · Find maximum backlog

```bash
sort -k2nr queue | head -1
```

**Check** · Look for `08 95` in the output.

![warehouse · Find maximum backlog](screens/d32-01.png)

### d32-02 · Compare the last two samples

```bash
tail -2 queue
```

**Check** · Look for `09 75` in the output.

![warehouse · Compare the last two samples](screens/d32-02.png)

### d32-03 · Determine net drain in one hour

```bash
awk 'NR==2{a=$2} NR==3{print a-$2,"drained"}' queue
```

**Check** · Look for `20 drained` in the output.

![warehouse · Determine net drain in one hour](screens/d32-03.png)

### d32-04 · Estimate hours to drain at this rate

```bash
awk 'END {print $2/20,"hours"}' queue
```

**Check** · Look for `hours` in the output.

![warehouse · Estimate hours to drain at this rate](screens/d32-04.png)

### d32-05 · Identify unresolved backlog

```bash
awk 'END {if($2>50)print "warehouse needs capacity"}' queue
```

**Check** · Look for `needs capacity` in the output.

![warehouse · Identify unresolved backlog](screens/d32-05.png)

## 10:00 Support request · Failed warehouse shell deployment

Prepare this simulated ticket.

```bash
mkdir warehouse-32-2 && cd warehouse-32-2
printf 'if true; then\necho warehouse\n' > start.sh
```

### d32-06 · Detect incomplete shell syntax

```bash
if bash -n start.sh 2> err; then exit 1; fi; head -1 err
```

**Check** · Look for `syntax error` in the output.

![warehouse · Detect incomplete shell syntax](screens/d32-06.png)

### d32-07 · Number source lines

```bash
nl -ba start.sh
```

**Check** · Look for `echo warehouse` in the output.

![warehouse · Number source lines](screens/d32-07.png)

### d32-08 · Stage the missing terminator

```bash
cp start.sh next; echo fi >> next; tail -1 next
```

**Check** · Look for `^fi$` in the output.

![warehouse · Stage the missing terminator](screens/d32-08.png)

### d32-09 · Validate the candidate without executing it

```bash
bash -n next && echo 'syntax OK'
```

**Check** · Look for `syntax OK` in the output.

![warehouse · Validate the candidate without executing it](screens/d32-09.png)

### d32-10 · Test the approved script locally

```bash
bash next
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Test the approved script locally](screens/d32-10.png)

## 13:00 Change window · Stage warehouse web routing

Prepare this simulated ticket.

```bash
mkdir warehouse-32-3 && cd warehouse-32-3
printf '/health local\n/warehouse old\n' > routes
```

### d32-11 · Identify the traffic target

```bash
grep '^/warehouse ' routes
```

**Check** · Look for `old` in the output.

![warehouse · Identify the traffic target](screens/d32-11.png)

### d32-12 · Save the previous routing table

```bash
cp routes before; cat before
```

**Check** · Look for `health local` in the output.

![warehouse · Save the previous routing table](screens/d32-12.png)

### d32-13 · Stage the destination

```bash
sed 's|^/warehouse old$|/warehouse green|' before > candidate; grep green candidate
```

**Check** · Look for `/warehouse green` in the output.

![warehouse · Stage the destination](screens/d32-13.png)

### d32-14 · Check that health stays local

```bash
grep -x '/health local' candidate
```

**Check** · Look for `health local` in the output.

![warehouse · Check that health stays local](screens/d32-14.png)

### d32-15 · Promote and inspect the new map

```bash
mv candidate routes; cat routes
```

**Check** · Look for `/warehouse green` in the output.

![warehouse · Promote and inspect the new map](screens/d32-15.png)

## 16:00 Handover · warehouse storage growth estimate

Prepare this simulated ticket.

```bash
mkdir warehouse-32-4 && cd warehouse-32-4
printf '1 30\n2 40\n3 95\n' > growth
```

### d32-16 · Inspect latest daily use

```bash
tail -1 growth
```

**Check** · Look for `3 95` in the output.

![warehouse · Inspect latest daily use](screens/d32-16.png)

### d32-17 · Calculate last interval change

```bash
awk 'NR==2{x=$2} END{print $2-x,"GiB growth"}' growth
```

**Check** · Look for `GiB growth` in the output.

![warehouse · Calculate last interval change](screens/d32-17.png)

### d32-18 · Estimate free space on a 100 GiB volume

```bash
awk 'END{print 100-$2,"GiB free"}' growth
```

**Check** · Look for `GiB free` in the output.

![warehouse · Estimate free space on a 100 GiB volume](screens/d32-18.png)

### d32-19 · Forecast tomorrow at the same rate

```bash
awk 'NR==2{x=$2} END{print 2*$2-x,"GiB projected"}' growth
```

**Check** · Look for `GiB projected` in the output.

![warehouse · Forecast tomorrow at the same rate](screens/d32-19.png)

### d32-20 · Escalate projected exhaustion

```bash
awk 'NR==2{x=$2} END{if(2*$2-x>100) print "expand warehouse"}' growth
```

**Check** · Look for `expand warehouse` in the output.

![warehouse · Escalate projected exhaustion](screens/d32-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
