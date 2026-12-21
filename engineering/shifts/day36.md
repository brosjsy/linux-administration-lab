# Shift 36 · Warehouse

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Stale warehouse DNS entry

Prepare this simulated ticket.

```bash
mkdir warehouse-36-1 && cd warehouse-36-1
printf '192.0.2.1 api\n192.0.2.87 warehouse\n192.0.2.2 warehouse\n' > hosts
```

### d36-01 · Identify duplicated names

```bash
awk '{print $2}' hosts | sort | uniq -d
```

**Check** · Look for `^warehouse$` in the output.

![warehouse · Identify duplicated names](screens/d36-01.png)

### d36-02 · List competing addresses

```bash
awk '$2=="warehouse" {print $1}' hosts
```

**Check** · Look for `192.0.2.87` in the output.

![warehouse · List competing addresses](screens/d36-02.png)

### d36-03 · Retain the approved address

```bash
awk '$2!="warehouse" || $1=="192.0.2.87"' hosts > corrected; cat corrected
```

**Check** · Look for `192.0.2.87 warehouse` in the output.

![warehouse · Retain the approved address](screens/d36-03.png)

### d36-04 · Verify unique mappings

```bash
awk '$2=="warehouse"{n++} END{print n,"record"}' corrected
```

**Check** · Look for `1 record` in the output.

![warehouse · Verify unique mappings](screens/d36-04.png)

### d36-05 · Check unrelated names stayed intact

```bash
cmp <(grep ' api$' hosts) <(grep ' api$' corrected) && echo 'api unchanged'
```

**Check** · Look for `api unchanged` in the output.

![warehouse · Check unrelated names stayed intact](screens/d36-05.png)

## 10:00 Support request · Overexposed warehouse export

Prepare this simulated ticket.

```bash
mkdir warehouse-36-2 && cd warehouse-36-2
mkdir -m 755 exports; echo warehouse > exports/list; chmod 666 exports/list
```

### d36-06 · List unsafe writes

```bash
find exports -type f -perm -0002
```

**Check** · Look for `exports/list` in the output.

![warehouse · List unsafe writes](screens/d36-06.png)

### d36-07 · Record existing mode

```bash
stat -c '%a %n' exports/list
```

**Check** · Look for `666` in the output.

![warehouse · Record existing mode](screens/d36-07.png)

### d36-08 · Restrict directory traversal

```bash
chmod 750 exports; stat -c '%a' exports
```

**Check** · Look for `750` in the output.

![warehouse · Restrict directory traversal](screens/d36-08.png)

### d36-09 · Make the export group-readable only

```bash
chmod 640 exports/list; stat -c '%a' exports/list
```

**Check** · Look for `640` in the output.

![warehouse · Make the export group-readable only](screens/d36-09.png)

### d36-10 · Prove no other write access remains

```bash
find exports -perm -0002 | wc -l
```

**Check** · Look for `^0$` in the output.

![warehouse · Prove no other write access remains](screens/d36-10.png)

## 13:00 Change window · Staged warehouse deployment variables

Prepare this simulated ticket.

```bash
mkdir warehouse-36-3 && cd warehouse-36-3
printf 'APP=warehouse\nPORT=8087\n' > runtime; printf 'APP\nPORT\nREGION\n' > required
```

### d36-11 · Inventory only variable names

```bash
cut -d= -f1 runtime
```

**Check** · Look for `APP` in the output.

![warehouse · Inventory only variable names](screens/d36-11.png)

### d36-12 · Find missing keys

```bash
comm -23 <(sort required) <(cut -d= -f1 runtime | sort)
```

**Check** · Look for `REGION` in the output.

![warehouse · Find missing keys](screens/d36-12.png)

### d36-13 · Add a nonsecret regional setting

```bash
echo 'REGION=warehouse' >> runtime; grep REGION runtime
```

**Check** · Look for `REGION=warehouse` in the output.

![warehouse · Add a nonsecret regional setting](screens/d36-13.png)

### d36-14 · Check for key duplication

```bash
cut -d= -f1 runtime | sort | uniq -d | wc -l
```

**Check** · Look for `^0$` in the output.

![warehouse · Check for key duplication](screens/d36-14.png)

### d36-15 · Verify all required settings exist

```bash
cmp <(sort required) <(cut -d= -f1 runtime | sort) && echo 'complete'
```

**Check** · Look for `complete` in the output.

![warehouse · Verify all required settings exist](screens/d36-15.png)

## 16:00 Handover · warehouse service availability report

Prepare this simulated ticket.

```bash
mkdir warehouse-36-4 && cd warehouse-36-4
printf '600 590\n400 390\n' > probes
```

### d36-16 · Calculate total probes

```bash
awk '{a+=$1}END{print a}' probes
```

**Check** · Look for `1000` in the output.

![warehouse · Calculate total probes](screens/d36-16.png)

### d36-17 · Calculate successes

```bash
awk '{a+=$2}END{print a}' probes
```

**Check** · Look for `980` in the output.

![warehouse · Calculate successes](screens/d36-17.png)

### d36-18 · Calculate errors

```bash
awk '{a+=$1-$2}END{print a,"errors"}' probes
```

**Check** · Look for `20 errors` in the output.

![warehouse · Calculate errors](screens/d36-18.png)

### d36-19 · Calculate weighted availability

```bash
awk '{a+=$1;b+=$2}END{print b*100/a,"%"}' probes
```

**Check** · Look for `98 %` in the output.

![warehouse · Calculate weighted availability](screens/d36-19.png)

### d36-20 · Decide against a 99 percent target

```bash
awk '{a+=$1;b+=$2}END{if(b*100/a<99)print "hold warehouse release"}' probes
```

**Check** · Look for `hold warehouse` in the output.

![warehouse · Decide against a 99 percent target](screens/d36-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
