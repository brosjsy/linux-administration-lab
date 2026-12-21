# Shift 35 · Warehouse

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · HTTP failures at warehouse

Prepare this simulated ticket.

```bash
mkdir warehouse-35-1 && cd warehouse-35-1
printf '200 /\n503 /warehouse\n502 /warehouse\n200 /health\n' > access
```

### d35-01 · Count responses by status

```bash
cut -d' ' -f1 access | sort | uniq -c
```

**Check** · Look for `1 503` in the output.

![warehouse · Count responses by status](screens/d35-01.png)

### d35-02 · Identify failing paths

```bash
awk '$1>=500{print $2}' access | sort | uniq -c
```

**Check** · Look for `2 /warehouse` in the output.

![warehouse · Identify failing paths](screens/d35-02.png)

### d35-03 · Check the health endpoint separately

```bash
grep '/health$' access
```

**Check** · Look for `200 /health` in the output.

![warehouse · Check the health endpoint separately](screens/d35-03.png)

### d35-04 · Calculate the error budget impact

```bash
awk '$1>=500{e++}END{print 100*e/NR,"% errors"}' access
```

**Check** · Look for `50 % errors` in the output.

![warehouse · Calculate the error budget impact](screens/d35-04.png)

### d35-05 · Preserve failed requests only

```bash
grep '^5' access > errors; wc -l errors
```

**Check** · Look for `2 errors` in the output.

![warehouse · Preserve failed requests only](screens/d35-05.png)

## 10:00 Support request · Broken warehouse release link

Prepare this simulated ticket.

```bash
mkdir warehouse-35-2 && cd warehouse-35-2
mkdir releases; echo warehouse > releases/v92; ln -s releases/missing current
```

### d35-06 · Find the configured path

```bash
readlink current
```

**Check** · Look for `releases/missing` in the output.

![warehouse · Find the configured path](screens/d35-06.png)

### d35-07 · Detect a dangling link

```bash
find . -xtype l
```

**Check** · Look for `current` in the output.

![warehouse · Detect a dangling link](screens/d35-07.png)

### d35-08 · Inspect the available build

```bash
cat releases/v92
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Inspect the available build](screens/d35-08.png)

### d35-09 · Replace the link atomically

```bash
ln -s releases/v92 next; mv -Tf next current; readlink current
```

**Check** · Look for `releases/v92` in the output.

![warehouse · Replace the link atomically](screens/d35-09.png)

### d35-10 · Verify the active release

```bash
cmp releases/v92 current && cat current
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Verify the active release](screens/d35-10.png)

## 13:00 Change window · Audit warehouse service startup settings

Prepare this simulated ticket.

```bash
mkdir warehouse-35-3 && cd warehouse-35-3
printf '[Service]\nRestart=no\nExecStart=/opt/warehouse\n' > service.ini
```

### d35-11 · Locate the executable

```bash
grep ExecStart service.ini
```

**Check** · Look for `/opt/warehouse` in the output.

![warehouse · Locate the executable](screens/d35-11.png)

### d35-12 · Read restart policy

```bash
grep Restart service.ini
```

**Check** · Look for `Restart=no` in the output.

![warehouse · Read restart policy](screens/d35-12.png)

### d35-13 · Draft recovery on failure

```bash
sed 's/Restart=no/Restart=on-failure/' service.ini > revised; cat revised
```

**Check** · Look for `Restart=on-failure` in the output.

![warehouse · Draft recovery on failure](screens/d35-13.png)

### d35-14 · Add a retry delay

```bash
echo 'RestartSec=10s' >> revised; tail -1 revised
```

**Check** · Look for `10s` in the output.

![warehouse · Add a retry delay](screens/d35-14.png)

### d35-15 · Verify the command was preserved

```bash
cmp <(grep ExecStart service.ini) <(grep ExecStart revised) && echo 'same binary'
```

**Check** · Look for `same binary` in the output.

![warehouse · Verify the command was preserved](screens/d35-15.png)

## 16:00 Handover · warehouse application health acceptance

Prepare this simulated ticket.

```bash
mkdir warehouse-35-4 && cd warehouse-35-4
printf '/ 200\n/login 200\n/ready 503\n' > before
```

### d35-16 · Identify the unhealthy endpoint

```bash
awk '$2!=200' before
```

**Check** · Look for `/ready 503` in the output.

![warehouse · Identify the unhealthy endpoint](screens/d35-16.png)

### d35-17 · Check the login path separately

```bash
grep '^/login ' before
```

**Check** · Look for `200` in the output.

![warehouse · Check the login path separately](screens/d35-17.png)

### d35-18 · Prepare a new sample after simulated recovery

```bash
sed 's/503/200/' before > after; tail -1 after
```

**Check** · Look for `/ready 200` in the output.

![warehouse · Prepare a new sample after simulated recovery](screens/d35-18.png)

### d35-19 · Check every required route was tested

```bash
cmp <(cut -d' ' -f1 before) <(cut -d' ' -f1 after) && echo covered
```

**Check** · Look for `covered` in the output.

![warehouse · Check every required route was tested](screens/d35-19.png)

### d35-20 · Make a release decision from the sample

```bash
awk '$2!=200{e++}END{if(NR==3&&!e)print "pass warehouse"}' after
```

**Check** · Look for `pass warehouse` in the output.

![warehouse · Make a release decision from the sample](screens/d35-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
