# Shift 38 · Warehouse

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Capacity alert on warehouse

Prepare this simulated ticket.

```bash
mkdir warehouse-38-1 && cd warehouse-38-1
printf 'root 49\nwarehouse 89\nboot 40\n' > usage
```

### d38-01 · Rank volumes by use

```bash
sort -k2nr usage
```

**Check** · Look for `warehouse 89` in the output.

![warehouse · Rank volumes by use](screens/d38-01.png)

### d38-02 · Find breaches above 85 percent

```bash
awk '$2>85' usage
```

**Check** · Look for `warehouse 89` in the output.

![warehouse · Find breaches above 85 percent](screens/d38-02.png)

### d38-03 · Calculate the excess over 80

```bash
awk '$1=="warehouse" {print $2-80}' usage
```

**Check** · Look for `^9` in the output.

![warehouse · Calculate the excess over 80](screens/d38-03.png)

### d38-04 · Project a 20 point reduction

```bash
awk '$1=="warehouse" {$2-=20} 1' usage > forecast; cat forecast
```

**Check** · Look for `warehouse 69` in the output.

![warehouse · Project a 20 point reduction](screens/d38-04.png)

### d38-05 · Check remaining breaches

```bash
awk '$2>85 {n++} END {print n+0,"over limit"}' forecast
```

**Check** · Look for `0 over limit` in the output.

![warehouse · Check remaining breaches](screens/d38-05.png)

## 10:00 Support request · Missing warehouse configuration

Prepare this simulated ticket.

```bash
mkdir warehouse-38-2 && cd warehouse-38-2
mkdir -p active golden; echo 'port=89' > golden/warehouse.conf; touch active/keep
```

### d38-06 · List files that should exist

```bash
ls golden
```

**Check** · Look for `warehouse.conf` in the output.

![warehouse · List files that should exist](screens/d38-06.png)

### d38-07 · Identify missing names

```bash
comm -23 <(ls golden) <(ls active)
```

**Check** · Look for `warehouse.conf` in the output.

![warehouse · Identify missing names](screens/d38-07.png)

### d38-08 · Restore the missing file with restricted mode

```bash
install -m 600 golden/warehouse.conf active/; stat -c '%a' active/warehouse.conf
```

**Check** · Look for `600` in the output.

![warehouse · Restore the missing file with restricted mode](screens/d38-08.png)

### d38-09 · Validate its setting

```bash
grep -x 'port=89' active/warehouse.conf
```

**Check** · Look for `port=89` in the output.

![warehouse · Validate its setting](screens/d38-09.png)

### d38-10 · Ensure local files survive restore

```bash
ls active
```

**Check** · Look for `keep` in the output.

![warehouse · Ensure local files survive restore](screens/d38-10.png)

## 13:00 Change window · Check warehouse container settings

Prepare this simulated ticket.

```bash
mkdir warehouse-38-3 && cd warehouse-38-3
echo '{"app":"warehouse","privileged":true,"memory":89}' > config.json
```

### d38-11 · Parse the release metadata

```bash
jq -r '.app' config.json
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Parse the release metadata](screens/d38-11.png)

### d38-12 · Identify privileged mode

```bash
jq '.privileged' config.json
```

**Check** · Look for `true` in the output.

![warehouse · Identify privileged mode](screens/d38-12.png)

### d38-13 · Draft a restricted deployment

```bash
jq '.privileged=false' config.json > restricted; jq . restricted
```

**Check** · Look for `false` in the output.

![warehouse · Draft a restricted deployment](screens/d38-13.png)

### d38-14 · Verify the memory allocation survived

```bash
jq -e '.memory==89' restricted
```

**Check** · Look for `true` in the output.

![warehouse · Verify the memory allocation survived](screens/d38-14.png)

### d38-15 · Block elevated deployment

```bash
jq -e '.privileged==false and .memory>0' restricted
```

**Check** · Look for `true` in the output.

![warehouse · Block elevated deployment](screens/d38-15.png)

## 16:00 Handover · warehouse priority ticket handover

Prepare this simulated ticket.

```bash
mkdir warehouse-38-4 && cd warehouse-38-4
printf 'INC-89 P1 open\nINC-11 P2 closed\nINC-12 P3 open\n' > tickets
```

### d38-16 · Count open tickets

```bash
grep -c ' open$' tickets
```

**Check** · Look for `^2$` in the output.

![warehouse · Count open tickets](screens/d38-16.png)

### d38-17 · Find urgent unresolved work

```bash
awk '$2=="P1" && $3=="open"' tickets
```

**Check** · Look for `INC-89` in the output.

![warehouse · Find urgent unresolved work](screens/d38-17.png)

### d38-18 · Exclude completed work

```bash
awk '$3!="closed"' tickets > pending; cat pending
```

**Check** · Look for `INC-12` in the output.

![warehouse · Exclude completed work](screens/d38-18.png)

### d38-19 · Rank outstanding assignments

```bash
sort -k2 pending > sorted; head -1 sorted
```

**Check** · Look for `P1 open` in the output.

![warehouse · Rank outstanding assignments](screens/d38-19.png)

### d38-20 · Write the incoming engineer handoff

```bash
awk '{print "warehouse",$1,$2,"follow up"}' sorted > next; cat next
```

**Check** · Look for `warehouse INC-89` in the output.

![warehouse · Write the incoming engineer handoff](screens/d38-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
