# Shift 10 · Dispatch

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Runaway dispatch process report

Prepare this simulated ticket.

```bash
mkdir dispatch-10-1 && cd dispatch-10-1
printf '100 dispatch 97\n101 worker 5\n102 dispatch 6\n' > cpu
```

### d10-01 · Find the busiest process

```bash
sort -k3nr cpu | head -1
```

**Check** · Look for `100 dispatch` in the output.

![dispatch · Find the busiest process](screens/d10-01.png)

### d10-02 · Count processes by service

```bash
awk '{print $2}' cpu | sort | uniq -c
```

**Check** · Look for `2 dispatch` in the output.

![dispatch · Count processes by service](screens/d10-02.png)

### d10-03 · Aggregate CPU across workers

```bash
awk '$2=="dispatch"{sum+=$3}END{print sum,"percent"}' cpu
```

**Check** · Look for `percent` in the output.

![dispatch · Aggregate CPU across workers](screens/d10-03.png)

### d10-04 · Find individual CPU breaches

```bash
awk '$3>85 {print "PID",$1}' cpu
```

**Check** · Look for `PID 100` in the output.

![dispatch · Find individual CPU breaches](screens/d10-04.png)

### d10-05 · Prepare evidence without killing anything

```bash
awk '$3>85 {print $2,"PID",$1,$3"%"}' cpu > hot; cat hot
```

**Check** · Look for `dispatch PID 100` in the output.

![dispatch · Prepare evidence without killing anything](screens/d10-05.png)

## 10:00 Support request · dispatch archive retention review

Prepare this simulated ticket.

```bash
mkdir dispatch-10-2 && cd dispatch-10-2
mkdir logs; touch logs/dispatch.old logs/dispatch.today; touch -d '45 days ago' logs/dispatch.old
```

### d10-06 · Identify aged logs

```bash
find logs -type f -mtime +30
```

**Check** · Look for `dispatch.old` in the output.

![dispatch · Identify aged logs](screens/d10-06.png)

### d10-07 · List recent files to keep

```bash
find logs -type f -mtime -1
```

**Check** · Look for `dispatch.today` in the output.

![dispatch · List recent files to keep](screens/d10-07.png)

### d10-08 · Build a null-delimited candidate list

```bash
find logs -type f -mtime +30 -print0 > list; xargs -0 -n1 echo < list
```

**Check** · Look for `dispatch.old` in the output.

![dispatch · Build a null-delimited candidate list](screens/d10-08.png)

### d10-09 · Archive only the approved selection

```bash
tar czf cold.tgz --null -T list; tar tzf cold.tgz
```

**Check** · Look for `dispatch.old` in the output.

![dispatch · Archive only the approved selection](screens/d10-09.png)

### d10-10 · Confirm the original remains available

```bash
test -f logs/dispatch.today && echo 'current log retained'
```

**Check** · Look for `current log retained` in the output.

![dispatch · Confirm the original remains available](screens/d10-10.png)

## 13:00 Change window · dispatch recovery bundle for support

Prepare this simulated ticket.

```bash
mkdir dispatch-10-3 && cd dispatch-10-3
mkdir incident; printf 'id=97\nuser=dispatch\n' > incident/ticket; echo 'service unavailable' > incident/event
```

### d10-11 · List the collection scope

```bash
ls incident
```

**Check** · Look for `event` in the output.

![dispatch · List the collection scope](screens/d10-11.png)

### d10-12 · Create a redacted ticket copy

```bash
mkdir share; sed 's/^user=.*/user=redacted/' incident/ticket > share/ticket; cat share/ticket
```

**Check** · Look for `redacted` in the output.

![dispatch · Create a redacted ticket copy](screens/d10-12.png)

### d10-13 · Include the observed failure

```bash
cp incident/event share/; cat share/event
```

**Check** · Look for `unavailable` in the output.

![dispatch · Include the observed failure](screens/d10-13.png)

### d10-14 · Test that the username was removed

```bash
if grep -r 'dispatch' share; then exit 1; else echo 'privacy check passed'; fi
```

**Check** · Look for `privacy check passed` in the output.

![dispatch · Test that the username was removed](screens/d10-14.png)

### d10-15 · Seal the report for handover

```bash
tar czf support.tgz share; tar tzf support.tgz
```

**Check** · Look for `share/ticket` in the output.

![dispatch · Seal the report for handover](screens/d10-15.png)

## 16:00 Handover · dispatch priority ticket handover

Prepare this simulated ticket.

```bash
mkdir dispatch-10-4 && cd dispatch-10-4
printf 'INC-97 P1 open\nINC-11 P2 closed\nINC-12 P3 open\n' > tickets
```

### d10-16 · Count open tickets

```bash
grep -c ' open$' tickets
```

**Check** · Look for `^2$` in the output.

![dispatch · Count open tickets](screens/d10-16.png)

### d10-17 · Find urgent unresolved work

```bash
awk '$2=="P1" && $3=="open"' tickets
```

**Check** · Look for `INC-97` in the output.

![dispatch · Find urgent unresolved work](screens/d10-17.png)

### d10-18 · Exclude completed work

```bash
awk '$3!="closed"' tickets > pending; cat pending
```

**Check** · Look for `INC-12` in the output.

![dispatch · Exclude completed work](screens/d10-18.png)

### d10-19 · Rank outstanding assignments

```bash
sort -k2 pending > sorted; head -1 sorted
```

**Check** · Look for `P1 open` in the output.

![dispatch · Rank outstanding assignments](screens/d10-19.png)

### d10-20 · Write the incoming engineer handoff

```bash
awk '{print "dispatch",$1,$2,"follow up"}' sorted > next; cat next
```

**Check** · Look for `dispatch INC-97` in the output.

![dispatch · Write the incoming engineer handoff](screens/d10-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
