# Shift 39 · Warehouse

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Slow warehouse HTTP requests

Prepare this simulated ticket.

```bash
mkdir warehouse-39-1 && cd warehouse-39-1
printf 'GET / 20\nPOST /warehouse 96\nGET /warehouse 82\nGET / 12\n' > latency
```

### d39-01 · Locate the worst request

```bash
sort -k3nr latency | head -1
```

**Check** · Look for `POST /warehouse` in the output.

![warehouse · Locate the worst request](screens/d39-01.png)

### d39-02 · Isolate requests over 80 ms

```bash
awk '$3>80' latency
```

**Check** · Look for `GET /warehouse` in the output.

![warehouse · Isolate requests over 80 ms](screens/d39-02.png)

### d39-03 · Calculate the mean latency per path

```bash
awk '{a[$2]+=$3;n[$2]++} END {for(k in a) print k,a[k]/n[k]}' latency
```

**Check** · Look for `/warehouse` in the output.

![warehouse · Calculate the mean latency per path](screens/d39-03.png)

### d39-04 · Count requests by method

```bash
cut -d' ' -f1 latency | sort | uniq -c
```

**Check** · Look for `3 GET` in the output.

![warehouse · Count requests by method](screens/d39-04.png)

### d39-05 · File a slow request sample

```bash
awk '$3>85 {print $2,$3"ms"}' latency > alert; cat alert
```

**Check** · Look for `/warehouse 96ms` in the output.

![warehouse · File a slow request sample](screens/d39-05.png)

## 10:00 Support request · Mixed warehouse ownership records

Prepare this simulated ticket.

```bash
mkdir warehouse-39-2 && cd warehouse-39-2
printf 'lee:1001\nwarehouse:1096\nben:1096\n' > users
```

### d39-06 · Locate duplicate IDs

```bash
cut -d: -f2 users | sort | uniq -d
```

**Check** · Look for `1096` in the output.

![warehouse · Locate duplicate IDs](screens/d39-06.png)

### d39-07 · Identify affected names

```bash
awk -F: '$2==1096 {print $1}' users
```

**Check** · Look for `ben` in the output.

![warehouse · Identify affected names](screens/d39-07.png)

### d39-08 · Stage an unused sample ID

```bash
sed 's/^ben:.*/ben:2096/' users > next; grep ben next
```

**Check** · Look for `ben:2096` in the output.

![warehouse · Stage an unused sample ID](screens/d39-08.png)

### d39-09 · Recheck uniqueness

```bash
cut -d: -f2 next | sort -u | wc -l
```

**Check** · Look for `^3$` in the output.

![warehouse · Recheck uniqueness](screens/d39-09.png)

### d39-10 · Confirm the approved account kept its ID

```bash
grep '^warehouse:' next
```

**Check** · Look for `warehouse:1096` in the output.

![warehouse · Confirm the approved account kept its ID](screens/d39-10.png)

## 13:00 Change window · Document warehouse network allocation

Prepare this simulated ticket.

```bash
mkdir warehouse-39-3 && cd warehouse-39-3
echo '192.0.2.96/28' > cidr
```

### d39-11 · Normalize the network address

```bash
python3 -c 'import ipaddress as i;print(i.ip_interface(open("cidr").read().strip()).network)'
```

**Check** · Look for `/28` in the output.

![warehouse · Normalize the network address](screens/d39-11.png)

### d39-12 · Calculate the subnet mask

```bash
python3 -c 'import ipaddress as i;print(i.ip_interface("192.0.2.96/28").netmask)'
```

**Check** · Look for `255.255.255.240` in the output.

![warehouse · Calculate the subnet mask](screens/d39-12.png)

### d39-13 · Count usable IPv4 addresses

```bash
python3 -c 'import ipaddress as i;print(len(list(i.ip_network("192.0.2.96/28",False).hosts())))'
```

**Check** · Look for `14` in the output.

![warehouse · Count usable IPv4 addresses](screens/d39-13.png)

### d39-14 · Check an out-of-range peer

```bash
python3 -c 'import ipaddress as i;print(i.ip_address("192.0.2.200") in i.ip_network("192.0.2.96/28",False))'
```

**Check** · Look for `False` in the output.

![warehouse · Check an out-of-range peer](screens/d39-14.png)

### d39-15 · Save the broadcast address

```bash
python3 -c 'import ipaddress as i;print(i.ip_network("192.0.2.96/28",False).broadcast_address)' | tee broadcast
```

**Check** · Look for `192.0.2.` in the output.

![warehouse · Save the broadcast address](screens/d39-15.png)

## 16:00 Handover · End-of-day warehouse backup acceptance

Prepare this simulated ticket.

```bash
mkdir warehouse-39-4 && cd warehouse-39-4
mkdir source; echo 'ticket-96' > source/warehouse; tar czf backup.tgz source
```

### d39-16 · Check archive readability

```bash
gzip -t backup.tgz && echo readable
```

**Check** · Look for `readable` in the output.

![warehouse · Check archive readability](screens/d39-16.png)

### d39-17 · Review restore paths

```bash
tar tzf backup.tgz
```

**Check** · Look for `source/warehouse` in the output.

![warehouse · Review restore paths](screens/d39-17.png)

### d39-18 · Extract into a clean location

```bash
mkdir target; tar -C target -xzf backup.tgz; find target -type f
```

**Check** · Look for `target/source/warehouse` in the output.

![warehouse · Extract into a clean location](screens/d39-18.png)

### d39-19 · Compare recovered content

```bash
diff -r source target/source && cat target/source/warehouse
```

**Check** · Look for `ticket-96` in the output.

![warehouse · Compare recovered content](screens/d39-19.png)

### d39-20 · Record restore evidence

```bash
sha256sum source/warehouse target/source/warehouse
```

**Check** · Look for `target/source/warehouse` in the output.

![warehouse · Record restore evidence](screens/d39-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
