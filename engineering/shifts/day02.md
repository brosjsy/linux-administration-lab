# Shift 02 · Dispatch

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Slow dispatch HTTP requests

Prepare this simulated ticket.

```bash
mkdir dispatch-02-1 && cd dispatch-02-1
printf 'GET / 20\nPOST /dispatch 89\nGET /dispatch 82\nGET / 12\n' > latency
```

### d02-01 · Locate the worst request

```bash
sort -k3nr latency | head -1
```

**Check** · Look for `POST /dispatch` in the output.

![dispatch · Locate the worst request](screens/d02-01.png)

### d02-02 · Isolate requests over 80 ms

```bash
awk '$3>80' latency
```

**Check** · Look for `GET /dispatch` in the output.

![dispatch · Isolate requests over 80 ms](screens/d02-02.png)

### d02-03 · Calculate the mean latency per path

```bash
awk '{a[$2]+=$3;n[$2]++} END {for(k in a) print k,a[k]/n[k]}' latency
```

**Check** · Look for `/dispatch` in the output.

![dispatch · Calculate the mean latency per path](screens/d02-03.png)

### d02-04 · Count requests by method

```bash
cut -d' ' -f1 latency | sort | uniq -c
```

**Check** · Look for `3 GET` in the output.

![dispatch · Count requests by method](screens/d02-04.png)

### d02-05 · File a slow request sample

```bash
awk '$3>85 {print $2,$3"ms"}' latency > alert; cat alert
```

**Check** · Look for `/dispatch 89ms` in the output.

![dispatch · File a slow request sample](screens/d02-05.png)

## 10:00 Support request · Overexposed dispatch export

Prepare this simulated ticket.

```bash
mkdir dispatch-02-2 && cd dispatch-02-2
mkdir -m 755 exports; echo dispatch > exports/list; chmod 666 exports/list
```

### d02-06 · List unsafe writes

```bash
find exports -type f -perm -0002
```

**Check** · Look for `exports/list` in the output.

![dispatch · List unsafe writes](screens/d02-06.png)

### d02-07 · Record existing mode

```bash
stat -c '%a %n' exports/list
```

**Check** · Look for `666` in the output.

![dispatch · Record existing mode](screens/d02-07.png)

### d02-08 · Restrict directory traversal

```bash
chmod 750 exports; stat -c '%a' exports
```

**Check** · Look for `750` in the output.

![dispatch · Restrict directory traversal](screens/d02-08.png)

### d02-09 · Make the export group-readable only

```bash
chmod 640 exports/list; stat -c '%a' exports/list
```

**Check** · Look for `640` in the output.

![dispatch · Make the export group-readable only](screens/d02-09.png)

### d02-10 · Prove no other write access remains

```bash
find exports -perm -0002 | wc -l
```

**Check** · Look for `^0$` in the output.

![dispatch · Prove no other write access remains](screens/d02-10.png)

## 13:00 Change window · Rotate dispatch worker logs

Prepare this simulated ticket.

```bash
mkdir dispatch-02-3 && cd dispatch-02-3
mkdir spool; printf 'first\ndispatch\n' > spool/worker.log
```

### d02-11 · Determine the current line count

```bash
wc -l spool/worker.log
```

**Check** · Look for `2 spool` in the output.

![dispatch · Determine the current line count](screens/d02-11.png)

### d02-12 · Preserve the previous generation

```bash
mv spool/worker.log spool/worker.log.1; ls spool
```

**Check** · Look for `log.1` in the output.

![dispatch · Preserve the previous generation](screens/d02-12.png)

### d02-13 · Create the next log securely

```bash
install -m 640 /dev/null spool/worker.log; stat -c '%a' spool/worker.log
```

**Check** · Look for `640` in the output.

![dispatch · Create the next log securely](screens/d02-13.png)

### d02-14 · Compress the closed generation

```bash
gzip spool/worker.log.1; zcat spool/worker.log.1.gz
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Compress the closed generation](screens/d02-14.png)

### d02-15 · Verify new writes stay separate

```bash
echo 'reopened' >> spool/worker.log; cat spool/worker.log
```

**Check** · Look for `reopened` in the output.

![dispatch · Verify new writes stay separate](screens/d02-15.png)

## 16:00 Handover · dispatch change window reconciliation

Prepare this simulated ticket.

```bash
mkdir dispatch-02-4 && cd dispatch-02-4
printf 'C89 review\nC21 approved\n' > requested; printf 'C21 success\nC89 pending\n' > executed
```

### d02-16 · Read the approved list

```bash
grep approved requested
```

**Check** · Look for `C21` in the output.

![dispatch · Read the approved list](screens/d02-16.png)

### d02-17 · Locate unresolved changes

```bash
grep pending executed
```

**Check** · Look for `C89` in the output.

![dispatch · Locate unresolved changes](screens/d02-17.png)

### d02-18 · Join change outcomes with approvals

```bash
join <(sort requested) <(sort executed) > combined; cat combined
```

**Check** · Look for `approved success` in the output.

![dispatch · Join change outcomes with approvals](screens/d02-18.png)

### d02-19 · Check for unapproved successful changes

```bash
awk '$2!="approved" && $3=="success"{n++}END{print n+0,"violations"}' combined
```

**Check** · Look for `0 violations` in the output.

![dispatch · Check for unapproved successful changes](screens/d02-19.png)

### d02-20 · Write the next shift action

```bash
awk '$3=="pending"{print "review",$1}' combined > handover; cat handover
```

**Check** · Look for `review C89` in the output.

![dispatch · Write the next shift action](screens/d02-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
