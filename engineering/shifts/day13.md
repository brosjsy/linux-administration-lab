# Shift 13 · Billing

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Expired billing account review

Prepare this simulated ticket.

```bash
mkdir billing-13-1 && cd billing-13-1
printf 'lee 30\nbilling 94\nben 15\n' > ages
```

### d13-01 · Sort password ages

```bash
sort -nk2 ages
```

**Check** · Look for `billing 94` in the output.

![billing · Sort password ages](screens/d13-01.png)

### d13-02 · Identify accounts above 85 days

```bash
awk '$2>85 {print $1}' ages
```

**Check** · Look for `^billing$` in the output.

![billing · Identify accounts above 85 days](screens/d13-02.png)

### d13-03 · Estimate the grace period breach

```bash
awk '$2>80 {print $1,$2-80}' ages
```

**Check** · Look for `billing 14` in the output.

![billing · Estimate the grace period breach](screens/d13-03.png)

### d13-04 · Stage a review list

```bash
awk '$2>85 {print $1,"verify owner"}' ages > review; cat review
```

**Check** · Look for `verify owner` in the output.

![billing · Stage a review list](screens/d13-04.png)

### d13-05 · Protect the review list

```bash
chmod 600 review; stat -c '%a %n' review
```

**Check** · Look for `600 review` in the output.

![billing · Protect the review list](screens/d13-05.png)

## 10:00 Support request · Mixed billing ownership records

Prepare this simulated ticket.

```bash
mkdir billing-13-2 && cd billing-13-2
printf 'lee:1001\nbilling:1094\nben:1094\n' > users
```

### d13-06 · Locate duplicate IDs

```bash
cut -d: -f2 users | sort | uniq -d
```

**Check** · Look for `1094` in the output.

![billing · Locate duplicate IDs](screens/d13-06.png)

### d13-07 · Identify affected names

```bash
awk -F: '$2==1094 {print $1}' users
```

**Check** · Look for `ben` in the output.

![billing · Identify affected names](screens/d13-07.png)

### d13-08 · Stage an unused sample ID

```bash
sed 's/^ben:.*/ben:2094/' users > next; grep ben next
```

**Check** · Look for `ben:2094` in the output.

![billing · Stage an unused sample ID](screens/d13-08.png)

### d13-09 · Recheck uniqueness

```bash
cut -d: -f2 next | sort -u | wc -l
```

**Check** · Look for `^3$` in the output.

![billing · Recheck uniqueness](screens/d13-09.png)

### d13-10 · Confirm the approved account kept its ID

```bash
grep '^billing:' next
```

**Check** · Look for `billing:1094` in the output.

![billing · Confirm the approved account kept its ID](screens/d13-10.png)

## 13:00 Change window · Build a private billing artifact

Prepare this simulated ticket.

```bash
mkdir billing-13-3 && cd billing-13-3
mkdir pkg; echo 'build-94' > pkg/version; echo billing > pkg/name
```

### d13-11 · Inventory package contents

```bash
find pkg -type f | sort
```

**Check** · Look for `pkg/version` in the output.

![billing · Inventory package contents](screens/d13-11.png)

### d13-12 · Create a reproducible tarball

```bash
tar --sort=name --mtime=1970-01-01 --owner=0 --group=0 -cf app.tar pkg; tar tf app.tar
```

**Check** · Look for `pkg/name` in the output.

![billing · Create a reproducible tarball](screens/d13-12.png)

### d13-13 · Verify the embedded version

```bash
tar xOf app.tar pkg/version
```

**Check** · Look for `build-94` in the output.

![billing · Verify the embedded version](screens/d13-13.png)

### d13-14 · Record the release checksum

```bash
sha256sum app.tar > digest; cat digest
```

**Check** · Look for `app.tar` in the output.

![billing · Record the release checksum](screens/d13-14.png)

### d13-15 · Perform clean extraction

```bash
mkdir unpack; tar -C unpack -xf app.tar; diff -r pkg unpack/pkg && cat unpack/pkg/name
```

**Check** · Look for `^billing$` in the output.

![billing · Perform clean extraction](screens/d13-15.png)

## 16:00 Handover · billing application health acceptance

Prepare this simulated ticket.

```bash
mkdir billing-13-4 && cd billing-13-4
printf '/ 200\n/login 200\n/ready 503\n' > before
```

### d13-16 · Identify the unhealthy endpoint

```bash
awk '$2!=200' before
```

**Check** · Look for `/ready 503` in the output.

![billing · Identify the unhealthy endpoint](screens/d13-16.png)

### d13-17 · Check the login path separately

```bash
grep '^/login ' before
```

**Check** · Look for `200` in the output.

![billing · Check the login path separately](screens/d13-17.png)

### d13-18 · Prepare a new sample after simulated recovery

```bash
sed 's/503/200/' before > after; tail -1 after
```

**Check** · Look for `/ready 200` in the output.

![billing · Prepare a new sample after simulated recovery](screens/d13-18.png)

### d13-19 · Check every required route was tested

```bash
cmp <(cut -d' ' -f1 before) <(cut -d' ' -f1 after) && echo covered
```

**Check** · Look for `covered` in the output.

![billing · Check every required route was tested](screens/d13-19.png)

### d13-20 · Make a release decision from the sample

```bash
awk '$2!=200{e++}END{if(NR==3&&!e)print "pass billing"}' after
```

**Check** · Look for `pass billing` in the output.

![billing · Make a release decision from the sample](screens/d13-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
