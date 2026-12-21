# Shift 34 · Warehouse

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Failed warehouse batch jobs

Prepare this simulated ticket.

```bash
mkdir warehouse-34-1 && cd warehouse-34-1
printf 'job1 0\nwarehouse 2\njob3 0\nwarehouse 2\n' > exitcodes
```

### d34-01 · List nonzero exit codes

```bash
awk '$2!=0' exitcodes
```

**Check** · Look for `warehouse 2` in the output.

![warehouse · List nonzero exit codes](screens/d34-01.png)

### d34-02 · Group by exit status

```bash
awk '{print $2}' exitcodes | sort | uniq -c
```

**Check** · Look for `2 2` in the output.

![warehouse · Group by exit status](screens/d34-02.png)

### d34-03 · Identify repeat failures

```bash
sort exitcodes | uniq -d
```

**Check** · Look for `warehouse 2` in the output.

![warehouse · Identify repeat failures](screens/d34-03.png)

### d34-04 · Calculate the failure ratio

```bash
awk '$2!=0 {n++} END{print 100*n/NR,"% failed"}' exitcodes
```

**Check** · Look for `50 % failed` in the output.

![warehouse · Calculate the failure ratio](screens/d34-04.png)

### d34-05 · Create one retry request per job

```bash
awk '$2!=0{print $1}' exitcodes | sort -u > retry; cat retry
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Create one retry request per job](screens/d34-05.png)

## 10:00 Support request · warehouse archive retention review

Prepare this simulated ticket.

```bash
mkdir warehouse-34-2 && cd warehouse-34-2
mkdir logs; touch logs/warehouse.old logs/warehouse.today; touch -d '45 days ago' logs/warehouse.old
```

### d34-06 · Identify aged logs

```bash
find logs -type f -mtime +30
```

**Check** · Look for `warehouse.old` in the output.

![warehouse · Identify aged logs](screens/d34-06.png)

### d34-07 · List recent files to keep

```bash
find logs -type f -mtime -1
```

**Check** · Look for `warehouse.today` in the output.

![warehouse · List recent files to keep](screens/d34-07.png)

### d34-08 · Build a null-delimited candidate list

```bash
find logs -type f -mtime +30 -print0 > list; xargs -0 -n1 echo < list
```

**Check** · Look for `warehouse.old` in the output.

![warehouse · Build a null-delimited candidate list](screens/d34-08.png)

### d34-09 · Archive only the approved selection

```bash
tar czf cold.tgz --null -T list; tar tzf cold.tgz
```

**Check** · Look for `warehouse.old` in the output.

![warehouse · Archive only the approved selection](screens/d34-09.png)

### d34-10 · Confirm the original remains available

```bash
test -f logs/warehouse.today && echo 'current log retained'
```

**Check** · Look for `current log retained` in the output.

![warehouse · Confirm the original remains available](screens/d34-10.png)

## 13:00 Change window · Check warehouse scheduled exports

Prepare this simulated ticket.

```bash
mkdir warehouse-34-3 && cd warehouse-34-3
printf '15 2 * * * /opt/export-warehouse\n15 2 * * * /opt/archive\n' > schedule
```

### d34-11 · Find the export time

```bash
grep 'export' schedule
```

**Check** · Look for `15 2` in the output.

![warehouse · Find the export time](screens/d34-11.png)

### d34-12 · Detect overlapping schedules

```bash
cut -d' ' -f1-5 schedule | sort | uniq -d
```

**Check** · Look for `15 2` in the output.

![warehouse · Detect overlapping schedules](screens/d34-12.png)

### d34-13 · Move the archive later in a draft

```bash
sed '/archive/s/^15 2/45 3/' schedule > draft; grep archive draft
```

**Check** · Look for `45 3` in the output.

![warehouse · Move the archive later in a draft](screens/d34-13.png)

### d34-14 · Check field counts for simple entries

```bash
awk 'NF==6 {n++} END{print n,"entries"}' draft
```

**Check** · Look for `2 entries` in the output.

![warehouse · Check field counts for simple entries](screens/d34-14.png)

### d34-15 · Confirm no coincident starts

```bash
cut -d' ' -f1-5 draft | sort | uniq -d | wc -l
```

**Check** · Look for `^0$` in the output.

![warehouse · Confirm no coincident starts](screens/d34-15.png)

## 16:00 Handover · Reconcile warehouse invoice exports

Prepare this simulated ticket.

```bash
mkdir warehouse-34-4 && cd warehouse-34-4
printf 'a 97\nb 50\n' > upstream; printf 'a 97\n' > downstream
```

### d34-16 · Compare row counts

```bash
wc -l upstream downstream
```

**Check** · Look for `1 downstream` in the output.

![warehouse · Compare row counts](screens/d34-16.png)

### d34-17 · Find missing keys

```bash
comm -23 <(cut -d' ' -f1 upstream) <(cut -d' ' -f1 downstream)
```

**Check** · Look for `^b$` in the output.

![warehouse · Find missing keys](screens/d34-17.png)

### d34-18 · Estimate missing value

```bash
awk 'NR==FNR{x+=$2;next}{x-=$2}END{print x,"missing"}' upstream downstream
```

**Check** · Look for `50 missing` in the output.

![warehouse · Estimate missing value](screens/d34-18.png)

### d34-19 · Stage the missing entry

```bash
grep '^b ' upstream >> downstream; cat downstream
```

**Check** · Look for `b 50` in the output.

![warehouse · Stage the missing entry](screens/d34-19.png)

### d34-20 · Verify identical exports

```bash
cmp upstream downstream && echo 'reconciled'
```

**Check** · Look for `reconciled` in the output.

![warehouse · Verify identical exports](screens/d34-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
