# Shift 26 · Catalog

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · HTTP failures at catalog

Prepare this simulated ticket.

```bash
mkdir catalog-26-1 && cd catalog-26-1
printf '200 /\n503 /catalog\n502 /catalog\n200 /health\n' > access
```

### d26-01 · Count responses by status

```bash
cut -d' ' -f1 access | sort | uniq -c
```

**Check** · Look for `1 503` in the output.

![catalog · Count responses by status](screens/d26-01.png)

### d26-02 · Identify failing paths

```bash
awk '$1>=500{print $2}' access | sort | uniq -c
```

**Check** · Look for `2 /catalog` in the output.

![catalog · Identify failing paths](screens/d26-02.png)

### d26-03 · Check the health endpoint separately

```bash
grep '/health$' access
```

**Check** · Look for `200 /health` in the output.

![catalog · Check the health endpoint separately](screens/d26-03.png)

### d26-04 · Calculate the error budget impact

```bash
awk '$1>=500{e++}END{print 100*e/NR,"% errors"}' access
```

**Check** · Look for `50 % errors` in the output.

![catalog · Calculate the error budget impact](screens/d26-04.png)

### d26-05 · Preserve failed requests only

```bash
grep '^5' access > errors; wc -l errors
```

**Check** · Look for `2 errors` in the output.

![catalog · Preserve failed requests only](screens/d26-05.png)

## 10:00 Support request · catalog archive retention review

Prepare this simulated ticket.

```bash
mkdir catalog-26-2 && cd catalog-26-2
mkdir logs; touch logs/catalog.old logs/catalog.today; touch -d '45 days ago' logs/catalog.old
```

### d26-06 · Identify aged logs

```bash
find logs -type f -mtime +30
```

**Check** · Look for `catalog.old` in the output.

![catalog · Identify aged logs](screens/d26-06.png)

### d26-07 · List recent files to keep

```bash
find logs -type f -mtime -1
```

**Check** · Look for `catalog.today` in the output.

![catalog · List recent files to keep](screens/d26-07.png)

### d26-08 · Build a null-delimited candidate list

```bash
find logs -type f -mtime +30 -print0 > list; xargs -0 -n1 echo < list
```

**Check** · Look for `catalog.old` in the output.

![catalog · Build a null-delimited candidate list](screens/d26-08.png)

### d26-09 · Archive only the approved selection

```bash
tar czf cold.tgz --null -T list; tar tzf cold.tgz
```

**Check** · Look for `catalog.old` in the output.

![catalog · Archive only the approved selection](screens/d26-09.png)

### d26-10 · Confirm the original remains available

```bash
test -f logs/catalog.today && echo 'current log retained'
```

**Check** · Look for `current log retained` in the output.

![catalog · Confirm the original remains available](screens/d26-10.png)

## 13:00 Change window · Rotate catalog worker logs

Prepare this simulated ticket.

```bash
mkdir catalog-26-3 && cd catalog-26-3
mkdir spool; printf 'first\ncatalog\n' > spool/worker.log
```

### d26-11 · Determine the current line count

```bash
wc -l spool/worker.log
```

**Check** · Look for `2 spool` in the output.

![catalog · Determine the current line count](screens/d26-11.png)

### d26-12 · Preserve the previous generation

```bash
mv spool/worker.log spool/worker.log.1; ls spool
```

**Check** · Look for `log.1` in the output.

![catalog · Preserve the previous generation](screens/d26-12.png)

### d26-13 · Create the next log securely

```bash
install -m 640 /dev/null spool/worker.log; stat -c '%a' spool/worker.log
```

**Check** · Look for `640` in the output.

![catalog · Create the next log securely](screens/d26-13.png)

### d26-14 · Compress the closed generation

```bash
gzip spool/worker.log.1; zcat spool/worker.log.1.gz
```

**Check** · Look for `^catalog$` in the output.

![catalog · Compress the closed generation](screens/d26-14.png)

### d26-15 · Verify new writes stay separate

```bash
echo 'reopened' >> spool/worker.log; cat spool/worker.log
```

**Check** · Look for `reopened` in the output.

![catalog · Verify new writes stay separate](screens/d26-15.png)

## 16:00 Handover · catalog storage growth estimate

Prepare this simulated ticket.

```bash
mkdir catalog-26-4 && cd catalog-26-4
printf '1 30\n2 40\n3 89\n' > growth
```

### d26-16 · Inspect latest daily use

```bash
tail -1 growth
```

**Check** · Look for `3 89` in the output.

![catalog · Inspect latest daily use](screens/d26-16.png)

### d26-17 · Calculate last interval change

```bash
awk 'NR==2{x=$2} END{print $2-x,"GiB growth"}' growth
```

**Check** · Look for `GiB growth` in the output.

![catalog · Calculate last interval change](screens/d26-17.png)

### d26-18 · Estimate free space on a 100 GiB volume

```bash
awk 'END{print 100-$2,"GiB free"}' growth
```

**Check** · Look for `GiB free` in the output.

![catalog · Estimate free space on a 100 GiB volume](screens/d26-18.png)

### d26-19 · Forecast tomorrow at the same rate

```bash
awk 'NR==2{x=$2} END{print 2*$2-x,"GiB projected"}' growth
```

**Check** · Look for `GiB projected` in the output.

![catalog · Forecast tomorrow at the same rate](screens/d26-19.png)

### d26-20 · Escalate projected exhaustion

```bash
awk 'NR==2{x=$2} END{if(2*$2-x>100) print "expand catalog"}' growth
```

**Check** · Look for `expand catalog` in the output.

![catalog · Escalate projected exhaustion](screens/d26-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
