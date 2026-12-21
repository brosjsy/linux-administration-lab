# Shift 22 · Catalog

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Expired catalog account review

Prepare this simulated ticket.

```bash
mkdir catalog-22-1 && cd catalog-22-1
printf 'lee 30\ncatalog 97\nben 15\n' > ages
```

### d22-01 · Sort password ages

```bash
sort -nk2 ages
```

**Check** · Look for `catalog 97` in the output.

![catalog · Sort password ages](screens/d22-01.png)

### d22-02 · Identify accounts above 85 days

```bash
awk '$2>85 {print $1}' ages
```

**Check** · Look for `^catalog$` in the output.

![catalog · Identify accounts above 85 days](screens/d22-02.png)

### d22-03 · Estimate the grace period breach

```bash
awk '$2>80 {print $1,$2-80}' ages
```

**Check** · Look for `catalog 17` in the output.

![catalog · Estimate the grace period breach](screens/d22-03.png)

### d22-04 · Stage a review list

```bash
awk '$2>85 {print $1,"verify owner"}' ages > review; cat review
```

**Check** · Look for `verify owner` in the output.

![catalog · Stage a review list](screens/d22-04.png)

### d22-05 · Protect the review list

```bash
chmod 600 review; stat -c '%a %n' review
```

**Check** · Look for `600 review` in the output.

![catalog · Protect the review list](screens/d22-05.png)

## 10:00 Support request · Unapproved catalog access

Prepare this simulated ticket.

```bash
mkdir catalog-22-2 && cd catalog-22-2
printf 'ana\nben\n' > approved; printf 'ana\ncatalog\n' > actual
```

### d22-06 · Identify unapproved access

```bash
comm -13 <(sort approved) <(sort actual)
```

**Check** · Look for `^catalog$` in the output.

![catalog · Identify unapproved access](screens/d22-06.png)

### d22-07 · Find missing approved users

```bash
comm -23 <(sort approved) <(sort actual)
```

**Check** · Look for `ben` in the output.

![catalog · Find missing approved users](screens/d22-07.png)

### d22-08 · Find memberships that can remain

```bash
comm -12 <(sort approved) <(sort actual)
```

**Check** · Look for `ana` in the output.

![catalog · Find memberships that can remain](screens/d22-08.png)

### d22-09 · Stage only approved membership

```bash
sort -u approved > proposed; cat proposed
```

**Check** · Look for `ben` in the output.

![catalog · Stage only approved membership](screens/d22-09.png)

### d22-10 · Check the review proposal

```bash
cmp proposed approved && echo 'approved set matches'
```

**Check** · Look for `approved set matches` in the output.

![catalog · Check the review proposal](screens/d22-10.png)

## 13:00 Change window · Document catalog network allocation

Prepare this simulated ticket.

```bash
mkdir catalog-22-3 && cd catalog-22-3
echo '192.0.2.97/28' > cidr
```

### d22-11 · Normalize the network address

```bash
python3 -c 'import ipaddress as i;print(i.ip_interface(open("cidr").read().strip()).network)'
```

**Check** · Look for `/28` in the output.

![catalog · Normalize the network address](screens/d22-11.png)

### d22-12 · Calculate the subnet mask

```bash
python3 -c 'import ipaddress as i;print(i.ip_interface("192.0.2.97/28").netmask)'
```

**Check** · Look for `255.255.255.240` in the output.

![catalog · Calculate the subnet mask](screens/d22-12.png)

### d22-13 · Count usable IPv4 addresses

```bash
python3 -c 'import ipaddress as i;print(len(list(i.ip_network("192.0.2.97/28",False).hosts())))'
```

**Check** · Look for `14` in the output.

![catalog · Count usable IPv4 addresses](screens/d22-13.png)

### d22-14 · Check an out-of-range peer

```bash
python3 -c 'import ipaddress as i;print(i.ip_address("192.0.2.200") in i.ip_network("192.0.2.97/28",False))'
```

**Check** · Look for `False` in the output.

![catalog · Check an out-of-range peer](screens/d22-14.png)

### d22-15 · Save the broadcast address

```bash
python3 -c 'import ipaddress as i;print(i.ip_network("192.0.2.97/28",False).broadcast_address)' | tee broadcast
```

**Check** · Look for `192.0.2.` in the output.

![catalog · Save the broadcast address](screens/d22-15.png)

## 16:00 Handover · catalog priority ticket handover

Prepare this simulated ticket.

```bash
mkdir catalog-22-4 && cd catalog-22-4
printf 'INC-97 P1 open\nINC-11 P2 closed\nINC-12 P3 open\n' > tickets
```

### d22-16 · Count open tickets

```bash
grep -c ' open$' tickets
```

**Check** · Look for `^2$` in the output.

![catalog · Count open tickets](screens/d22-16.png)

### d22-17 · Find urgent unresolved work

```bash
awk '$2=="P1" && $3=="open"' tickets
```

**Check** · Look for `INC-97` in the output.

![catalog · Find urgent unresolved work](screens/d22-17.png)

### d22-18 · Exclude completed work

```bash
awk '$3!="closed"' tickets > pending; cat pending
```

**Check** · Look for `INC-12` in the output.

![catalog · Exclude completed work](screens/d22-18.png)

### d22-19 · Rank outstanding assignments

```bash
sort -k2 pending > sorted; head -1 sorted
```

**Check** · Look for `P1 open` in the output.

![catalog · Rank outstanding assignments](screens/d22-19.png)

### d22-20 · Write the incoming engineer handoff

```bash
awk '{print "catalog",$1,$2,"follow up"}' sorted > next; cat next
```

**Check** · Look for `catalog INC-97` in the output.

![catalog · Write the incoming engineer handoff](screens/d22-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
