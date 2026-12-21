# Shift 12 · Billing

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Missed billing backup

Prepare this simulated ticket.

```bash
mkdir billing-12-1 && cd billing-12-1
printf 'billing 0\nother 1\n' > completed; printf 'other\nbilling\n' > required
```

### d12-01 · Review job status

```bash
cat completed
```

**Check** · Look for `billing 0` in the output.

![billing · Review job status](screens/d12-01.png)

### d12-02 · List successful jobs

```bash
awk '$2==1 {print $1}' completed > good; cat good
```

**Check** · Look for `other` in the output.

![billing · List successful jobs](screens/d12-02.png)

### d12-03 · Find jobs without a success record

```bash
comm -23 <(sort required) <(sort good) | tee missing
```

**Check** · Look for `^billing$` in the output.

![billing · Find jobs without a success record](screens/d12-03.png)

### d12-04 · Retry with a small snapshot

```bash
tar czf billing.tgz required completed; tar tzf billing.tgz
```

**Check** · Look for `completed` in the output.

![billing · Retry with a small snapshot](screens/d12-04.png)

### d12-05 · Compare archived job metadata

```bash
tar xOf billing.tgz completed | cmp - completed && echo 'billing metadata matches'
```

**Check** · Look for `metadata matches` in the output.

![billing · Compare archived job metadata](screens/d12-05.png)

## 10:00 Support request · Missing billing configuration

Prepare this simulated ticket.

```bash
mkdir billing-12-2 && cd billing-12-2
mkdir -p active golden; echo 'port=87' > golden/billing.conf; touch active/keep
```

### d12-06 · List files that should exist

```bash
ls golden
```

**Check** · Look for `billing.conf` in the output.

![billing · List files that should exist](screens/d12-06.png)

### d12-07 · Identify missing names

```bash
comm -23 <(ls golden) <(ls active)
```

**Check** · Look for `billing.conf` in the output.

![billing · Identify missing names](screens/d12-07.png)

### d12-08 · Restore the missing file with restricted mode

```bash
install -m 600 golden/billing.conf active/; stat -c '%a' active/billing.conf
```

**Check** · Look for `600` in the output.

![billing · Restore the missing file with restricted mode](screens/d12-08.png)

### d12-09 · Validate its setting

```bash
grep -x 'port=87' active/billing.conf
```

**Check** · Look for `port=87` in the output.

![billing · Validate its setting](screens/d12-09.png)

### d12-10 · Ensure local files survive restore

```bash
ls active
```

**Check** · Look for `keep` in the output.

![billing · Ensure local files survive restore](screens/d12-10.png)

## 13:00 Change window · Staged billing deployment variables

Prepare this simulated ticket.

```bash
mkdir billing-12-3 && cd billing-12-3
printf 'APP=billing\nPORT=8087\n' > runtime; printf 'APP\nPORT\nREGION\n' > required
```

### d12-11 · Inventory only variable names

```bash
cut -d= -f1 runtime
```

**Check** · Look for `APP` in the output.

![billing · Inventory only variable names](screens/d12-11.png)

### d12-12 · Find missing keys

```bash
comm -23 <(sort required) <(cut -d= -f1 runtime | sort)
```

**Check** · Look for `REGION` in the output.

![billing · Find missing keys](screens/d12-12.png)

### d12-13 · Add a nonsecret regional setting

```bash
echo 'REGION=billing' >> runtime; grep REGION runtime
```

**Check** · Look for `REGION=billing` in the output.

![billing · Add a nonsecret regional setting](screens/d12-13.png)

### d12-14 · Check for key duplication

```bash
cut -d= -f1 runtime | sort | uniq -d | wc -l
```

**Check** · Look for `^0$` in the output.

![billing · Check for key duplication](screens/d12-14.png)

### d12-15 · Verify all required settings exist

```bash
cmp <(sort required) <(cut -d= -f1 runtime | sort) && echo 'complete'
```

**Check** · Look for `complete` in the output.

![billing · Verify all required settings exist](screens/d12-15.png)

## 16:00 Handover · Reconcile billing invoice exports

Prepare this simulated ticket.

```bash
mkdir billing-12-4 && cd billing-12-4
printf 'a 87\nb 50\n' > upstream; printf 'a 87\n' > downstream
```

### d12-16 · Compare row counts

```bash
wc -l upstream downstream
```

**Check** · Look for `1 downstream` in the output.

![billing · Compare row counts](screens/d12-16.png)

### d12-17 · Find missing keys

```bash
comm -23 <(cut -d' ' -f1 upstream) <(cut -d' ' -f1 downstream)
```

**Check** · Look for `^b$` in the output.

![billing · Find missing keys](screens/d12-17.png)

### d12-18 · Estimate missing value

```bash
awk 'NR==FNR{x+=$2;next}{x-=$2}END{print x,"missing"}' upstream downstream
```

**Check** · Look for `50 missing` in the output.

![billing · Estimate missing value](screens/d12-18.png)

### d12-19 · Stage the missing entry

```bash
grep '^b ' upstream >> downstream; cat downstream
```

**Check** · Look for `b 50` in the output.

![billing · Stage the missing entry](screens/d12-19.png)

### d12-20 · Verify identical exports

```bash
cmp upstream downstream && echo 'reconciled'
```

**Check** · Look for `reconciled` in the output.

![billing · Verify identical exports](screens/d12-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
