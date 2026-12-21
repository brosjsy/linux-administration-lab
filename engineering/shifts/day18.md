# Shift 18 · Billing

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Stale billing DNS entry

Prepare this simulated ticket.

```bash
mkdir billing-18-1 && cd billing-18-1
printf '192.0.2.1 api\n192.0.2.93 billing\n192.0.2.2 billing\n' > hosts
```

### d18-01 · Identify duplicated names

```bash
awk '{print $2}' hosts | sort | uniq -d
```

**Check** · Look for `^billing$` in the output.

![billing · Identify duplicated names](screens/d18-01.png)

### d18-02 · List competing addresses

```bash
awk '$2=="billing" {print $1}' hosts
```

**Check** · Look for `192.0.2.93` in the output.

![billing · List competing addresses](screens/d18-02.png)

### d18-03 · Retain the approved address

```bash
awk '$2!="billing" || $1=="192.0.2.93"' hosts > corrected; cat corrected
```

**Check** · Look for `192.0.2.93 billing` in the output.

![billing · Retain the approved address](screens/d18-03.png)

### d18-04 · Verify unique mappings

```bash
awk '$2=="billing"{n++} END{print n,"record"}' corrected
```

**Check** · Look for `1 record` in the output.

![billing · Verify unique mappings](screens/d18-04.png)

### d18-05 · Check unrelated names stayed intact

```bash
cmp <(grep ' api$' hosts) <(grep ' api$' corrected) && echo 'api unchanged'
```

**Check** · Look for `api unchanged` in the output.

![billing · Check unrelated names stayed intact](screens/d18-05.png)

## 10:00 Support request · billing archive retention review

Prepare this simulated ticket.

```bash
mkdir billing-18-2 && cd billing-18-2
mkdir logs; touch logs/billing.old logs/billing.today; touch -d '45 days ago' logs/billing.old
```

### d18-06 · Identify aged logs

```bash
find logs -type f -mtime +30
```

**Check** · Look for `billing.old` in the output.

![billing · Identify aged logs](screens/d18-06.png)

### d18-07 · List recent files to keep

```bash
find logs -type f -mtime -1
```

**Check** · Look for `billing.today` in the output.

![billing · List recent files to keep](screens/d18-07.png)

### d18-08 · Build a null-delimited candidate list

```bash
find logs -type f -mtime +30 -print0 > list; xargs -0 -n1 echo < list
```

**Check** · Look for `billing.old` in the output.

![billing · Build a null-delimited candidate list](screens/d18-08.png)

### d18-09 · Archive only the approved selection

```bash
tar czf cold.tgz --null -T list; tar tzf cold.tgz
```

**Check** · Look for `billing.old` in the output.

![billing · Archive only the approved selection](screens/d18-09.png)

### d18-10 · Confirm the original remains available

```bash
test -f logs/billing.today && echo 'current log retained'
```

**Check** · Look for `current log retained` in the output.

![billing · Confirm the original remains available](screens/d18-10.png)

## 13:00 Change window · Stage billing web routing

Prepare this simulated ticket.

```bash
mkdir billing-18-3 && cd billing-18-3
printf '/health local\n/billing old\n' > routes
```

### d18-11 · Identify the traffic target

```bash
grep '^/billing ' routes
```

**Check** · Look for `old` in the output.

![billing · Identify the traffic target](screens/d18-11.png)

### d18-12 · Save the previous routing table

```bash
cp routes before; cat before
```

**Check** · Look for `health local` in the output.

![billing · Save the previous routing table](screens/d18-12.png)

### d18-13 · Stage the destination

```bash
sed 's|^/billing old$|/billing green|' before > candidate; grep green candidate
```

**Check** · Look for `/billing green` in the output.

![billing · Stage the destination](screens/d18-13.png)

### d18-14 · Check that health stays local

```bash
grep -x '/health local' candidate
```

**Check** · Look for `health local` in the output.

![billing · Check that health stays local](screens/d18-14.png)

### d18-15 · Promote and inspect the new map

```bash
mv candidate routes; cat routes
```

**Check** · Look for `/billing green` in the output.

![billing · Promote and inspect the new map](screens/d18-15.png)

## 16:00 Handover · billing change window reconciliation

Prepare this simulated ticket.

```bash
mkdir billing-18-4 && cd billing-18-4
printf 'C93 review\nC21 approved\n' > requested; printf 'C21 success\nC93 pending\n' > executed
```

### d18-16 · Read the approved list

```bash
grep approved requested
```

**Check** · Look for `C21` in the output.

![billing · Read the approved list](screens/d18-16.png)

### d18-17 · Locate unresolved changes

```bash
grep pending executed
```

**Check** · Look for `C93` in the output.

![billing · Locate unresolved changes](screens/d18-17.png)

### d18-18 · Join change outcomes with approvals

```bash
join <(sort requested) <(sort executed) > combined; cat combined
```

**Check** · Look for `approved success` in the output.

![billing · Join change outcomes with approvals](screens/d18-18.png)

### d18-19 · Check for unapproved successful changes

```bash
awk '$2!="approved" && $3=="success"{n++}END{print n+0,"violations"}' combined
```

**Check** · Look for `0 violations` in the output.

![billing · Check for unapproved successful changes](screens/d18-19.png)

### d18-20 · Write the next shift action

```bash
awk '$3=="pending"{print "review",$1}' combined > handover; cat handover
```

**Check** · Look for `review C93` in the output.

![billing · Write the next shift action](screens/d18-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
