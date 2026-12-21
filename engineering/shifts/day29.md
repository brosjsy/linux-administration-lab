# Shift 29 · Catalog

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Capacity alert on catalog

Prepare this simulated ticket.

```bash
mkdir catalog-29-1 && cd catalog-29-1
printf 'root 49\ncatalog 98\nboot 40\n' > usage
```

### d29-01 · Rank volumes by use

```bash
sort -k2nr usage
```

**Check** · Look for `catalog 98` in the output.

![catalog · Rank volumes by use](screens/d29-01.png)

### d29-02 · Find breaches above 85 percent

```bash
awk '$2>85' usage
```

**Check** · Look for `catalog 98` in the output.

![catalog · Find breaches above 85 percent](screens/d29-02.png)

### d29-03 · Calculate the excess over 80

```bash
awk '$1=="catalog" {print $2-80}' usage
```

**Check** · Look for `^18` in the output.

![catalog · Calculate the excess over 80](screens/d29-03.png)

### d29-04 · Project a 20 point reduction

```bash
awk '$1=="catalog" {$2-=20} 1' usage > forecast; cat forecast
```

**Check** · Look for `catalog 78` in the output.

![catalog · Project a 20 point reduction](screens/d29-04.png)

### d29-05 · Check remaining breaches

```bash
awk '$2>85 {n++} END {print n+0,"over limit"}' forecast
```

**Check** · Look for `0 over limit` in the output.

![catalog · Check remaining breaches](screens/d29-05.png)

## 10:00 Support request · Damaged catalog compressed log

Prepare this simulated ticket.

```bash
mkdir catalog-29-2 && cd catalog-29-2
echo 'catalog record 98' > log; gzip -c log > log.gz; head -c 10 log.gz > received.gz
```

### d29-06 · Measure the damaged payload

```bash
wc -c received.gz
```

**Check** · Look for `10 received` in the output.

![catalog · Measure the damaged payload](screens/d29-06.png)

### d29-07 · Detect truncation

```bash
if gzip -t received.gz 2>/dev/null; then exit 1; else echo truncated; fi
```

**Check** · Look for `truncated` in the output.

![catalog · Detect truncation](screens/d29-07.png)

### d29-08 · Request a fresh local copy

```bash
cp log.gz received.gz; gzip -t received.gz && echo verified
```

**Check** · Look for `verified` in the output.

![catalog · Request a fresh local copy](screens/d29-08.png)

### d29-09 · Inspect one event without extraction

```bash
zgrep 'catalog' received.gz
```

**Check** · Look for `catalog record 98` in the output.

![catalog · Inspect one event without extraction](screens/d29-09.png)

### d29-10 · Verify decompressed bytes

```bash
gzip -dc received.gz | cmp - log && echo identical
```

**Check** · Look for `identical` in the output.

![catalog · Verify decompressed bytes](screens/d29-10.png)

## 13:00 Change window · Staged catalog deployment variables

Prepare this simulated ticket.

```bash
mkdir catalog-29-3 && cd catalog-29-3
printf 'APP=catalog\nPORT=8098\n' > runtime; printf 'APP\nPORT\nREGION\n' > required
```

### d29-11 · Inventory only variable names

```bash
cut -d= -f1 runtime
```

**Check** · Look for `APP` in the output.

![catalog · Inventory only variable names](screens/d29-11.png)

### d29-12 · Find missing keys

```bash
comm -23 <(sort required) <(cut -d= -f1 runtime | sort)
```

**Check** · Look for `REGION` in the output.

![catalog · Find missing keys](screens/d29-12.png)

### d29-13 · Add a nonsecret regional setting

```bash
echo 'REGION=catalog' >> runtime; grep REGION runtime
```

**Check** · Look for `REGION=catalog` in the output.

![catalog · Add a nonsecret regional setting](screens/d29-13.png)

### d29-14 · Check for key duplication

```bash
cut -d= -f1 runtime | sort | uniq -d | wc -l
```

**Check** · Look for `^0$` in the output.

![catalog · Check for key duplication](screens/d29-14.png)

### d29-15 · Verify all required settings exist

```bash
cmp <(sort required) <(cut -d= -f1 runtime | sort) && echo 'complete'
```

**Check** · Look for `complete` in the output.

![catalog · Verify all required settings exist](screens/d29-15.png)

## 16:00 Handover · catalog application health acceptance

Prepare this simulated ticket.

```bash
mkdir catalog-29-4 && cd catalog-29-4
printf '/ 200\n/login 200\n/ready 503\n' > before
```

### d29-16 · Identify the unhealthy endpoint

```bash
awk '$2!=200' before
```

**Check** · Look for `/ready 503` in the output.

![catalog · Identify the unhealthy endpoint](screens/d29-16.png)

### d29-17 · Check the login path separately

```bash
grep '^/login ' before
```

**Check** · Look for `200` in the output.

![catalog · Check the login path separately](screens/d29-17.png)

### d29-18 · Prepare a new sample after simulated recovery

```bash
sed 's/503/200/' before > after; tail -1 after
```

**Check** · Look for `/ready 200` in the output.

![catalog · Prepare a new sample after simulated recovery](screens/d29-18.png)

### d29-19 · Check every required route was tested

```bash
cmp <(cut -d' ' -f1 before) <(cut -d' ' -f1 after) && echo covered
```

**Check** · Look for `covered` in the output.

![catalog · Check every required route was tested](screens/d29-19.png)

### d29-20 · Make a release decision from the sample

```bash
awk '$2!=200{e++}END{if(NR==3&&!e)print "pass catalog"}' after
```

**Check** · Look for `pass catalog` in the output.

![catalog · Make a release decision from the sample](screens/d29-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
