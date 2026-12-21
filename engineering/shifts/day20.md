# Shift 20 · Billing

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Capacity alert on billing

Prepare this simulated ticket.

```bash
mkdir billing-20-1 && cd billing-20-1
printf 'root 49\nbilling 95\nboot 40\n' > usage
```

### d20-01 · Rank volumes by use

```bash
sort -k2nr usage
```

**Check** · Look for `billing 95` in the output.

![billing · Rank volumes by use](screens/d20-01.png)

### d20-02 · Find breaches above 85 percent

```bash
awk '$2>85' usage
```

**Check** · Look for `billing 95` in the output.

![billing · Find breaches above 85 percent](screens/d20-02.png)

### d20-03 · Calculate the excess over 80

```bash
awk '$1=="billing" {print $2-80}' usage
```

**Check** · Look for `^15` in the output.

![billing · Calculate the excess over 80](screens/d20-03.png)

### d20-04 · Project a 20 point reduction

```bash
awk '$1=="billing" {$2-=20} 1' usage > forecast; cat forecast
```

**Check** · Look for `billing 75` in the output.

![billing · Project a 20 point reduction](screens/d20-04.png)

### d20-05 · Check remaining breaches

```bash
awk '$2>85 {n++} END {print n+0,"over limit"}' forecast
```

**Check** · Look for `0 over limit` in the output.

![billing · Check remaining breaches](screens/d20-05.png)

## 10:00 Support request · Overexposed billing export

Prepare this simulated ticket.

```bash
mkdir billing-20-2 && cd billing-20-2
mkdir -m 755 exports; echo billing > exports/list; chmod 666 exports/list
```

### d20-06 · List unsafe writes

```bash
find exports -type f -perm -0002
```

**Check** · Look for `exports/list` in the output.

![billing · List unsafe writes](screens/d20-06.png)

### d20-07 · Record existing mode

```bash
stat -c '%a %n' exports/list
```

**Check** · Look for `666` in the output.

![billing · Record existing mode](screens/d20-07.png)

### d20-08 · Restrict directory traversal

```bash
chmod 750 exports; stat -c '%a' exports
```

**Check** · Look for `750` in the output.

![billing · Restrict directory traversal](screens/d20-08.png)

### d20-09 · Make the export group-readable only

```bash
chmod 640 exports/list; stat -c '%a' exports/list
```

**Check** · Look for `640` in the output.

![billing · Make the export group-readable only](screens/d20-09.png)

### d20-10 · Prove no other write access remains

```bash
find exports -perm -0002 | wc -l
```

**Check** · Look for `^0$` in the output.

![billing · Prove no other write access remains](screens/d20-10.png)

## 13:00 Change window · Check billing scheduled exports

Prepare this simulated ticket.

```bash
mkdir billing-20-3 && cd billing-20-3
printf '15 2 * * * /opt/export-billing\n15 2 * * * /opt/archive\n' > schedule
```

### d20-11 · Find the export time

```bash
grep 'export' schedule
```

**Check** · Look for `15 2` in the output.

![billing · Find the export time](screens/d20-11.png)

### d20-12 · Detect overlapping schedules

```bash
cut -d' ' -f1-5 schedule | sort | uniq -d
```

**Check** · Look for `15 2` in the output.

![billing · Detect overlapping schedules](screens/d20-12.png)

### d20-13 · Move the archive later in a draft

```bash
sed '/archive/s/^15 2/45 3/' schedule > draft; grep archive draft
```

**Check** · Look for `45 3` in the output.

![billing · Move the archive later in a draft](screens/d20-13.png)

### d20-14 · Check field counts for simple entries

```bash
awk 'NF==6 {n++} END{print n,"entries"}' draft
```

**Check** · Look for `2 entries` in the output.

![billing · Check field counts for simple entries](screens/d20-14.png)

### d20-15 · Confirm no coincident starts

```bash
cut -d' ' -f1-5 draft | sort | uniq -d | wc -l
```

**Check** · Look for `^0$` in the output.

![billing · Confirm no coincident starts](screens/d20-15.png)

## 16:00 Handover · billing storage growth estimate

Prepare this simulated ticket.

```bash
mkdir billing-20-4 && cd billing-20-4
printf '1 30\n2 40\n3 95\n' > growth
```

### d20-16 · Inspect latest daily use

```bash
tail -1 growth
```

**Check** · Look for `3 95` in the output.

![billing · Inspect latest daily use](screens/d20-16.png)

### d20-17 · Calculate last interval change

```bash
awk 'NR==2{x=$2} END{print $2-x,"GiB growth"}' growth
```

**Check** · Look for `GiB growth` in the output.

![billing · Calculate last interval change](screens/d20-17.png)

### d20-18 · Estimate free space on a 100 GiB volume

```bash
awk 'END{print 100-$2,"GiB free"}' growth
```

**Check** · Look for `GiB free` in the output.

![billing · Estimate free space on a 100 GiB volume](screens/d20-18.png)

### d20-19 · Forecast tomorrow at the same rate

```bash
awk 'NR==2{x=$2} END{print 2*$2-x,"GiB projected"}' growth
```

**Check** · Look for `GiB projected` in the output.

![billing · Forecast tomorrow at the same rate](screens/d20-19.png)

### d20-20 · Escalate projected exhaustion

```bash
awk 'NR==2{x=$2} END{if(2*$2-x>100) print "expand billing"}' growth
```

**Check** · Look for `expand billing` in the output.

![billing · Escalate projected exhaustion](screens/d20-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
