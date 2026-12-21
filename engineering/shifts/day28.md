# Shift 28 · Catalog

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Runaway catalog process report

Prepare this simulated ticket.

```bash
mkdir catalog-28-1 && cd catalog-28-1
printf '100 catalog 91\n101 worker 5\n102 catalog 6\n' > cpu
```

### d28-01 · Find the busiest process

```bash
sort -k3nr cpu | head -1
```

**Check** · Look for `100 catalog` in the output.

![catalog · Find the busiest process](screens/d28-01.png)

### d28-02 · Count processes by service

```bash
awk '{print $2}' cpu | sort | uniq -c
```

**Check** · Look for `2 catalog` in the output.

![catalog · Count processes by service](screens/d28-02.png)

### d28-03 · Aggregate CPU across workers

```bash
awk '$2=="catalog"{sum+=$3}END{print sum,"percent"}' cpu
```

**Check** · Look for `percent` in the output.

![catalog · Aggregate CPU across workers](screens/d28-03.png)

### d28-04 · Find individual CPU breaches

```bash
awk '$3>85 {print "PID",$1}' cpu
```

**Check** · Look for `PID 100` in the output.

![catalog · Find individual CPU breaches](screens/d28-04.png)

### d28-05 · Prepare evidence without killing anything

```bash
awk '$3>85 {print $2,"PID",$1,$3"%"}' cpu > hot; cat hot
```

**Check** · Look for `catalog PID 100` in the output.

![catalog · Prepare evidence without killing anything](screens/d28-05.png)

## 10:00 Support request · Overexposed catalog export

Prepare this simulated ticket.

```bash
mkdir catalog-28-2 && cd catalog-28-2
mkdir -m 755 exports; echo catalog > exports/list; chmod 666 exports/list
```

### d28-06 · List unsafe writes

```bash
find exports -type f -perm -0002
```

**Check** · Look for `exports/list` in the output.

![catalog · List unsafe writes](screens/d28-06.png)

### d28-07 · Record existing mode

```bash
stat -c '%a %n' exports/list
```

**Check** · Look for `666` in the output.

![catalog · Record existing mode](screens/d28-07.png)

### d28-08 · Restrict directory traversal

```bash
chmod 750 exports; stat -c '%a' exports
```

**Check** · Look for `750` in the output.

![catalog · Restrict directory traversal](screens/d28-08.png)

### d28-09 · Make the export group-readable only

```bash
chmod 640 exports/list; stat -c '%a' exports/list
```

**Check** · Look for `640` in the output.

![catalog · Make the export group-readable only](screens/d28-09.png)

### d28-10 · Prove no other write access remains

```bash
find exports -perm -0002 | wc -l
```

**Check** · Look for `^0$` in the output.

![catalog · Prove no other write access remains](screens/d28-10.png)

## 13:00 Change window · Audit catalog service startup settings

Prepare this simulated ticket.

```bash
mkdir catalog-28-3 && cd catalog-28-3
printf '[Service]\nRestart=no\nExecStart=/opt/catalog\n' > service.ini
```

### d28-11 · Locate the executable

```bash
grep ExecStart service.ini
```

**Check** · Look for `/opt/catalog` in the output.

![catalog · Locate the executable](screens/d28-11.png)

### d28-12 · Read restart policy

```bash
grep Restart service.ini
```

**Check** · Look for `Restart=no` in the output.

![catalog · Read restart policy](screens/d28-12.png)

### d28-13 · Draft recovery on failure

```bash
sed 's/Restart=no/Restart=on-failure/' service.ini > revised; cat revised
```

**Check** · Look for `Restart=on-failure` in the output.

![catalog · Draft recovery on failure](screens/d28-13.png)

### d28-14 · Add a retry delay

```bash
echo 'RestartSec=10s' >> revised; tail -1 revised
```

**Check** · Look for `10s` in the output.

![catalog · Add a retry delay](screens/d28-14.png)

### d28-15 · Verify the command was preserved

```bash
cmp <(grep ExecStart service.ini) <(grep ExecStart revised) && echo 'same binary'
```

**Check** · Look for `same binary` in the output.

![catalog · Verify the command was preserved](screens/d28-15.png)

## 16:00 Handover · Reconcile catalog invoice exports

Prepare this simulated ticket.

```bash
mkdir catalog-28-4 && cd catalog-28-4
printf 'a 91\nb 50\n' > upstream; printf 'a 91\n' > downstream
```

### d28-16 · Compare row counts

```bash
wc -l upstream downstream
```

**Check** · Look for `1 downstream` in the output.

![catalog · Compare row counts](screens/d28-16.png)

### d28-17 · Find missing keys

```bash
comm -23 <(cut -d' ' -f1 upstream) <(cut -d' ' -f1 downstream)
```

**Check** · Look for `^b$` in the output.

![catalog · Find missing keys](screens/d28-17.png)

### d28-18 · Estimate missing value

```bash
awk 'NR==FNR{x+=$2;next}{x-=$2}END{print x,"missing"}' upstream downstream
```

**Check** · Look for `50 missing` in the output.

![catalog · Estimate missing value](screens/d28-18.png)

### d28-19 · Stage the missing entry

```bash
grep '^b ' upstream >> downstream; cat downstream
```

**Check** · Look for `b 50` in the output.

![catalog · Stage the missing entry](screens/d28-19.png)

### d28-20 · Verify identical exports

```bash
cmp upstream downstream && echo 'reconciled'
```

**Check** · Look for `reconciled` in the output.

![catalog · Verify identical exports](screens/d28-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
