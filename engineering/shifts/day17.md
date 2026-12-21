# Shift 17 · Billing

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · HTTP failures at billing

Prepare this simulated ticket.

```bash
mkdir billing-17-1 && cd billing-17-1
printf '200 /\n503 /billing\n502 /billing\n200 /health\n' > access
```

### d17-01 · Count responses by status

```bash
cut -d' ' -f1 access | sort | uniq -c
```

**Check** · Look for `1 503` in the output.

![billing · Count responses by status](screens/d17-01.png)

### d17-02 · Identify failing paths

```bash
awk '$1>=500{print $2}' access | sort | uniq -c
```

**Check** · Look for `2 /billing` in the output.

![billing · Identify failing paths](screens/d17-02.png)

### d17-03 · Check the health endpoint separately

```bash
grep '/health$' access
```

**Check** · Look for `200 /health` in the output.

![billing · Check the health endpoint separately](screens/d17-03.png)

### d17-04 · Calculate the error budget impact

```bash
awk '$1>=500{e++}END{print 100*e/NR,"% errors"}' access
```

**Check** · Look for `50 % errors` in the output.

![billing · Calculate the error budget impact](screens/d17-04.png)

### d17-05 · Preserve failed requests only

```bash
grep '^5' access > errors; wc -l errors
```

**Check** · Look for `2 errors` in the output.

![billing · Preserve failed requests only](screens/d17-05.png)

## 10:00 Support request · Wrong billing file delimiter

Prepare this simulated ticket.

```bash
mkdir billing-17-2 && cd billing-17-2
printf 'name;id\nbilling;98\nops;40\n' > staff.csv
```

### d17-06 · Inspect the header

```bash
head -1 staff.csv
```

**Check** · Look for `name;id` in the output.

![billing · Inspect the header](screens/d17-06.png)

### d17-07 · Prove comma parsing fails

```bash
awk -F, 'NR==2{print NF,"field"}' staff.csv
```

**Check** · Look for `1 field` in the output.

![billing · Prove comma parsing fails](screens/d17-07.png)

### d17-08 · Normalize a simple unquoted export

```bash
tr ';' ',' < staff.csv > fixed.csv; head -2 fixed.csv
```

**Check** · Look for `billing,98` in the output.

![billing · Normalize a simple unquoted export](screens/d17-08.png)

### d17-09 · Reject malformed records

```bash
awk -F, 'NF!=2{bad++} END{print bad+0,"bad rows"}' fixed.csv
```

**Check** · Look for `0 bad rows` in the output.

![billing · Reject malformed records](screens/d17-09.png)

### d17-10 · Validate the selected user ID

```bash
awk -F, '$1=="billing"{print $2}' fixed.csv
```

**Check** · Look for `^98$` in the output.

![billing · Validate the selected user ID](screens/d17-10.png)

## 13:00 Change window · billing recovery bundle for support

Prepare this simulated ticket.

```bash
mkdir billing-17-3 && cd billing-17-3
mkdir incident; printf 'id=98\nuser=billing\n' > incident/ticket; echo 'service unavailable' > incident/event
```

### d17-11 · List the collection scope

```bash
ls incident
```

**Check** · Look for `event` in the output.

![billing · List the collection scope](screens/d17-11.png)

### d17-12 · Create a redacted ticket copy

```bash
mkdir share; sed 's/^user=.*/user=redacted/' incident/ticket > share/ticket; cat share/ticket
```

**Check** · Look for `redacted` in the output.

![billing · Create a redacted ticket copy](screens/d17-12.png)

### d17-13 · Include the observed failure

```bash
cp incident/event share/; cat share/event
```

**Check** · Look for `unavailable` in the output.

![billing · Include the observed failure](screens/d17-13.png)

### d17-14 · Test that the username was removed

```bash
if grep -r 'billing' share; then exit 1; else echo 'privacy check passed'; fi
```

**Check** · Look for `privacy check passed` in the output.

![billing · Test that the username was removed](screens/d17-14.png)

### d17-15 · Seal the report for handover

```bash
tar czf support.tgz share; tar tzf support.tgz
```

**Check** · Look for `share/ticket` in the output.

![billing · Seal the report for handover](screens/d17-15.png)

## 16:00 Handover · End-of-day billing backup acceptance

Prepare this simulated ticket.

```bash
mkdir billing-17-4 && cd billing-17-4
mkdir source; echo 'ticket-98' > source/billing; tar czf backup.tgz source
```

### d17-16 · Check archive readability

```bash
gzip -t backup.tgz && echo readable
```

**Check** · Look for `readable` in the output.

![billing · Check archive readability](screens/d17-16.png)

### d17-17 · Review restore paths

```bash
tar tzf backup.tgz
```

**Check** · Look for `source/billing` in the output.

![billing · Review restore paths](screens/d17-17.png)

### d17-18 · Extract into a clean location

```bash
mkdir target; tar -C target -xzf backup.tgz; find target -type f
```

**Check** · Look for `target/source/billing` in the output.

![billing · Extract into a clean location](screens/d17-18.png)

### d17-19 · Compare recovered content

```bash
diff -r source target/source && cat target/source/billing
```

**Check** · Look for `ticket-98` in the output.

![billing · Compare recovered content](screens/d17-19.png)

### d17-20 · Record restore evidence

```bash
sha256sum source/billing target/source/billing
```

**Check** · Look for `target/source/billing` in the output.

![billing · Record restore evidence](screens/d17-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
