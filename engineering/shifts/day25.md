# Shift 25 · Catalog

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Failed catalog batch jobs

Prepare this simulated ticket.

```bash
mkdir catalog-25-1 && cd catalog-25-1
printf 'job1 0\ncatalog 2\njob3 0\ncatalog 2\n' > exitcodes
```

### d25-01 · List nonzero exit codes

```bash
awk '$2!=0' exitcodes
```

**Check** · Look for `catalog 2` in the output.

![catalog · List nonzero exit codes](screens/d25-01.png)

### d25-02 · Group by exit status

```bash
awk '{print $2}' exitcodes | sort | uniq -c
```

**Check** · Look for `2 2` in the output.

![catalog · Group by exit status](screens/d25-02.png)

### d25-03 · Identify repeat failures

```bash
sort exitcodes | uniq -d
```

**Check** · Look for `catalog 2` in the output.

![catalog · Identify repeat failures](screens/d25-03.png)

### d25-04 · Calculate the failure ratio

```bash
awk '$2!=0 {n++} END{print 100*n/NR,"% failed"}' exitcodes
```

**Check** · Look for `50 % failed` in the output.

![catalog · Calculate the failure ratio](screens/d25-04.png)

### d25-05 · Create one retry request per job

```bash
awk '$2!=0{print $1}' exitcodes | sort -u > retry; cat retry
```

**Check** · Look for `^catalog$` in the output.

![catalog · Create one retry request per job](screens/d25-05.png)

## 10:00 Support request · Wrong catalog file delimiter

Prepare this simulated ticket.

```bash
mkdir catalog-25-2 && cd catalog-25-2
printf 'name;id\ncatalog;94\nops;40\n' > staff.csv
```

### d25-06 · Inspect the header

```bash
head -1 staff.csv
```

**Check** · Look for `name;id` in the output.

![catalog · Inspect the header](screens/d25-06.png)

### d25-07 · Prove comma parsing fails

```bash
awk -F, 'NR==2{print NF,"field"}' staff.csv
```

**Check** · Look for `1 field` in the output.

![catalog · Prove comma parsing fails](screens/d25-07.png)

### d25-08 · Normalize a simple unquoted export

```bash
tr ';' ',' < staff.csv > fixed.csv; head -2 fixed.csv
```

**Check** · Look for `catalog,94` in the output.

![catalog · Normalize a simple unquoted export](screens/d25-08.png)

### d25-09 · Reject malformed records

```bash
awk -F, 'NF!=2{bad++} END{print bad+0,"bad rows"}' fixed.csv
```

**Check** · Look for `0 bad rows` in the output.

![catalog · Reject malformed records](screens/d25-09.png)

### d25-10 · Validate the selected user ID

```bash
awk -F, '$1=="catalog"{print $2}' fixed.csv
```

**Check** · Look for `^94$` in the output.

![catalog · Validate the selected user ID](screens/d25-10.png)

## 13:00 Change window · Stage catalog web routing

Prepare this simulated ticket.

```bash
mkdir catalog-25-3 && cd catalog-25-3
printf '/health local\n/catalog old\n' > routes
```

### d25-11 · Identify the traffic target

```bash
grep '^/catalog ' routes
```

**Check** · Look for `old` in the output.

![catalog · Identify the traffic target](screens/d25-11.png)

### d25-12 · Save the previous routing table

```bash
cp routes before; cat before
```

**Check** · Look for `health local` in the output.

![catalog · Save the previous routing table](screens/d25-12.png)

### d25-13 · Stage the destination

```bash
sed 's|^/catalog old$|/catalog green|' before > candidate; grep green candidate
```

**Check** · Look for `/catalog green` in the output.

![catalog · Stage the destination](screens/d25-13.png)

### d25-14 · Check that health stays local

```bash
grep -x '/health local' candidate
```

**Check** · Look for `health local` in the output.

![catalog · Check that health stays local](screens/d25-14.png)

### d25-15 · Promote and inspect the new map

```bash
mv candidate routes; cat routes
```

**Check** · Look for `/catalog green` in the output.

![catalog · Promote and inspect the new map](screens/d25-15.png)

## 16:00 Handover · Reconcile catalog asset inventory

Prepare this simulated ticket.

```bash
mkdir catalog-25-4 && cd catalog-25-4
printf 'catalog\nweb\nworker\n' > wanted; printf 'web\nworker\nlegacy\n' > seen
```

### d25-16 · Find absent systems

```bash
comm -23 <(sort wanted) <(sort seen)
```

**Check** · Look for `^catalog$` in the output.

![catalog · Find absent systems](screens/d25-16.png)

### d25-17 · Identify unmanaged hosts

```bash
comm -13 <(sort wanted) <(sort seen)
```

**Check** · Look for `legacy` in the output.

![catalog · Identify unmanaged hosts](screens/d25-17.png)

### d25-18 · Count reconciled systems

```bash
comm -12 <(sort wanted) <(sort seen) | wc -l
```

**Check** · Look for `^2$` in the output.

![catalog · Count reconciled systems](screens/d25-18.png)

### d25-19 · Draft an enrollment request

```bash
awk '$1=="catalog" {print "enroll",$1}' wanted > actions; cat actions
```

**Check** · Look for `enroll catalog` in the output.

![catalog · Draft an enrollment request](screens/d25-19.png)

### d25-20 · Flag retirement for review

```bash
echo 'review legacy' >> actions; wc -l actions
```

**Check** · Look for `2 actions` in the output.

![catalog · Flag retirement for review](screens/d25-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
