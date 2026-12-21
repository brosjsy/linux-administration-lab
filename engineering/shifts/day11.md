# Shift 11 · Billing

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Slow billing HTTP requests

Prepare this simulated ticket.

```bash
mkdir billing-11-1 && cd billing-11-1
printf 'GET / 20\nPOST /billing 92\nGET /billing 82\nGET / 12\n' > latency
```

### d11-01 · Locate the worst request

```bash
sort -k3nr latency | head -1
```

**Check** · Look for `POST /billing` in the output.

![billing · Locate the worst request](screens/d11-01.png)

### d11-02 · Isolate requests over 80 ms

```bash
awk '$3>80' latency
```

**Check** · Look for `GET /billing` in the output.

![billing · Isolate requests over 80 ms](screens/d11-02.png)

### d11-03 · Calculate the mean latency per path

```bash
awk '{a[$2]+=$3;n[$2]++} END {for(k in a) print k,a[k]/n[k]}' latency
```

**Check** · Look for `/billing` in the output.

![billing · Calculate the mean latency per path](screens/d11-03.png)

### d11-04 · Count requests by method

```bash
cut -d' ' -f1 latency | sort | uniq -c
```

**Check** · Look for `3 GET` in the output.

![billing · Count requests by method](screens/d11-04.png)

### d11-05 · File a slow request sample

```bash
awk '$3>85 {print $2,$3"ms"}' latency > alert; cat alert
```

**Check** · Look for `/billing 92ms` in the output.

![billing · File a slow request sample](screens/d11-05.png)

## 10:00 Support request · Damaged billing compressed log

Prepare this simulated ticket.

```bash
mkdir billing-11-2 && cd billing-11-2
echo 'billing record 92' > log; gzip -c log > log.gz; head -c 10 log.gz > received.gz
```

### d11-06 · Measure the damaged payload

```bash
wc -c received.gz
```

**Check** · Look for `10 received` in the output.

![billing · Measure the damaged payload](screens/d11-06.png)

### d11-07 · Detect truncation

```bash
if gzip -t received.gz 2>/dev/null; then exit 1; else echo truncated; fi
```

**Check** · Look for `truncated` in the output.

![billing · Detect truncation](screens/d11-07.png)

### d11-08 · Request a fresh local copy

```bash
cp log.gz received.gz; gzip -t received.gz && echo verified
```

**Check** · Look for `verified` in the output.

![billing · Request a fresh local copy](screens/d11-08.png)

### d11-09 · Inspect one event without extraction

```bash
zgrep 'billing' received.gz
```

**Check** · Look for `billing record 92` in the output.

![billing · Inspect one event without extraction](screens/d11-09.png)

### d11-10 · Verify decompressed bytes

```bash
gzip -dc received.gz | cmp - log && echo identical
```

**Check** · Look for `identical` in the output.

![billing · Verify decompressed bytes](screens/d11-10.png)

## 13:00 Change window · Audit billing service startup settings

Prepare this simulated ticket.

```bash
mkdir billing-11-3 && cd billing-11-3
printf '[Service]\nRestart=no\nExecStart=/opt/billing\n' > service.ini
```

### d11-11 · Locate the executable

```bash
grep ExecStart service.ini
```

**Check** · Look for `/opt/billing` in the output.

![billing · Locate the executable](screens/d11-11.png)

### d11-12 · Read restart policy

```bash
grep Restart service.ini
```

**Check** · Look for `Restart=no` in the output.

![billing · Read restart policy](screens/d11-12.png)

### d11-13 · Draft recovery on failure

```bash
sed 's/Restart=no/Restart=on-failure/' service.ini > revised; cat revised
```

**Check** · Look for `Restart=on-failure` in the output.

![billing · Draft recovery on failure](screens/d11-13.png)

### d11-14 · Add a retry delay

```bash
echo 'RestartSec=10s' >> revised; tail -1 revised
```

**Check** · Look for `10s` in the output.

![billing · Add a retry delay](screens/d11-14.png)

### d11-15 · Verify the command was preserved

```bash
cmp <(grep ExecStart service.ini) <(grep ExecStart revised) && echo 'same binary'
```

**Check** · Look for `same binary` in the output.

![billing · Verify the command was preserved](screens/d11-15.png)

## 16:00 Handover · billing incident timeline

Prepare this simulated ticket.

```bash
mkdir billing-11-4 && cd billing-11-4
printf '10:09 resolved\n10:02 alert\n10:05 mitigated\n' > events
```

### d11-16 · Order the event timeline

```bash
sort events > timeline; head -1 timeline
```

**Check** · Look for `10:02 alert` in the output.

![billing · Order the event timeline](screens/d11-16.png)

### d11-17 · Identify mitigation time

```bash
grep mitigated timeline
```

**Check** · Look for `10:05` in the output.

![billing · Identify mitigation time](screens/d11-17.png)

### d11-18 · Calculate minutes to mitigation

```bash
awk -F'[: ]' 'NR==1{t=$2} NR==2{print $2-t,"minutes"}' timeline
```

**Check** · Look for `3 minutes` in the output.

![billing · Calculate minutes to mitigation](screens/d11-18.png)

### d11-19 · Calculate time until resolution

```bash
awk -F'[: ]' 'NR==1{t=$2} END{print $2-t,"minutes"}' timeline
```

**Check** · Look for `7 minutes` in the output.

![billing · Calculate time until resolution](screens/d11-19.png)

### d11-20 · Prepare timeline evidence

```bash
sed 's/^/billing /' timeline > handoff; tail -1 handoff
```

**Check** · Look for `billing 10:09 resolved` in the output.

![billing · Prepare timeline evidence](screens/d11-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
