# Shift 30 · Catalog

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Slow catalog HTTP requests

Prepare this simulated ticket.

```bash
mkdir catalog-30-1 && cd catalog-30-1
printf 'GET / 20\nPOST /catalog 93\nGET /catalog 82\nGET / 12\n' > latency
```

### d30-01 · Locate the worst request

```bash
sort -k3nr latency | head -1
```

**Check** · Look for `POST /catalog` in the output.

![catalog · Locate the worst request](screens/d30-01.png)

### d30-02 · Isolate requests over 80 ms

```bash
awk '$3>80' latency
```

**Check** · Look for `GET /catalog` in the output.

![catalog · Isolate requests over 80 ms](screens/d30-02.png)

### d30-03 · Calculate the mean latency per path

```bash
awk '{a[$2]+=$3;n[$2]++} END {for(k in a) print k,a[k]/n[k]}' latency
```

**Check** · Look for `/catalog` in the output.

![catalog · Calculate the mean latency per path](screens/d30-03.png)

### d30-04 · Count requests by method

```bash
cut -d' ' -f1 latency | sort | uniq -c
```

**Check** · Look for `3 GET` in the output.

![catalog · Count requests by method](screens/d30-04.png)

### d30-05 · File a slow request sample

```bash
awk '$3>85 {print $2,$3"ms"}' latency > alert; cat alert
```

**Check** · Look for `/catalog 93ms` in the output.

![catalog · File a slow request sample](screens/d30-05.png)

## 10:00 Support request · Missing catalog configuration

Prepare this simulated ticket.

```bash
mkdir catalog-30-2 && cd catalog-30-2
mkdir -p active golden; echo 'port=93' > golden/catalog.conf; touch active/keep
```

### d30-06 · List files that should exist

```bash
ls golden
```

**Check** · Look for `catalog.conf` in the output.

![catalog · List files that should exist](screens/d30-06.png)

### d30-07 · Identify missing names

```bash
comm -23 <(ls golden) <(ls active)
```

**Check** · Look for `catalog.conf` in the output.

![catalog · Identify missing names](screens/d30-07.png)

### d30-08 · Restore the missing file with restricted mode

```bash
install -m 600 golden/catalog.conf active/; stat -c '%a' active/catalog.conf
```

**Check** · Look for `600` in the output.

![catalog · Restore the missing file with restricted mode](screens/d30-08.png)

### d30-09 · Validate its setting

```bash
grep -x 'port=93' active/catalog.conf
```

**Check** · Look for `port=93` in the output.

![catalog · Validate its setting](screens/d30-09.png)

### d30-10 · Ensure local files survive restore

```bash
ls active
```

**Check** · Look for `keep` in the output.

![catalog · Ensure local files survive restore](screens/d30-10.png)

## 13:00 Change window · Build a private catalog artifact

Prepare this simulated ticket.

```bash
mkdir catalog-30-3 && cd catalog-30-3
mkdir pkg; echo 'build-93' > pkg/version; echo catalog > pkg/name
```

### d30-11 · Inventory package contents

```bash
find pkg -type f | sort
```

**Check** · Look for `pkg/version` in the output.

![catalog · Inventory package contents](screens/d30-11.png)

### d30-12 · Create a reproducible tarball

```bash
tar --sort=name --mtime=1970-01-01 --owner=0 --group=0 -cf app.tar pkg; tar tf app.tar
```

**Check** · Look for `pkg/name` in the output.

![catalog · Create a reproducible tarball](screens/d30-12.png)

### d30-13 · Verify the embedded version

```bash
tar xOf app.tar pkg/version
```

**Check** · Look for `build-93` in the output.

![catalog · Verify the embedded version](screens/d30-13.png)

### d30-14 · Record the release checksum

```bash
sha256sum app.tar > digest; cat digest
```

**Check** · Look for `app.tar` in the output.

![catalog · Record the release checksum](screens/d30-14.png)

### d30-15 · Perform clean extraction

```bash
mkdir unpack; tar -C unpack -xf app.tar; diff -r pkg unpack/pkg && cat unpack/pkg/name
```

**Check** · Look for `^catalog$` in the output.

![catalog · Perform clean extraction](screens/d30-15.png)

## 16:00 Handover · catalog service availability report

Prepare this simulated ticket.

```bash
mkdir catalog-30-4 && cd catalog-30-4
printf '600 590\n400 390\n' > probes
```

### d30-16 · Calculate total probes

```bash
awk '{a+=$1}END{print a}' probes
```

**Check** · Look for `1000` in the output.

![catalog · Calculate total probes](screens/d30-16.png)

### d30-17 · Calculate successes

```bash
awk '{a+=$2}END{print a}' probes
```

**Check** · Look for `980` in the output.

![catalog · Calculate successes](screens/d30-17.png)

### d30-18 · Calculate errors

```bash
awk '{a+=$1-$2}END{print a,"errors"}' probes
```

**Check** · Look for `20 errors` in the output.

![catalog · Calculate errors](screens/d30-18.png)

### d30-19 · Calculate weighted availability

```bash
awk '{a+=$1;b+=$2}END{print b*100/a,"%"}' probes
```

**Check** · Look for `98 %` in the output.

![catalog · Calculate weighted availability](screens/d30-19.png)

### d30-20 · Decide against a 99 percent target

```bash
awk '{a+=$1;b+=$2}END{if(b*100/a<99)print "hold catalog release"}' probes
```

**Check** · Look for `hold catalog` in the output.

![catalog · Decide against a 99 percent target](screens/d30-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
