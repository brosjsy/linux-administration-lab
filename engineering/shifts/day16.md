# Shift 16 · Billing

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Failed billing batch jobs

Prepare this simulated ticket.

```bash
mkdir billing-16-1 && cd billing-16-1
printf 'job1 0\nbilling 2\njob3 0\nbilling 2\n' > exitcodes
```

### d16-01 · List nonzero exit codes

```bash
awk '$2!=0' exitcodes
```

**Check** · Look for `billing 2` in the output.

![billing · List nonzero exit codes](screens/d16-01.png)

### d16-02 · Group by exit status

```bash
awk '{print $2}' exitcodes | sort | uniq -c
```

**Check** · Look for `2 2` in the output.

![billing · Group by exit status](screens/d16-02.png)

### d16-03 · Identify repeat failures

```bash
sort exitcodes | uniq -d
```

**Check** · Look for `billing 2` in the output.

![billing · Identify repeat failures](screens/d16-03.png)

### d16-04 · Calculate the failure ratio

```bash
awk '$2!=0 {n++} END{print 100*n/NR,"% failed"}' exitcodes
```

**Check** · Look for `50 % failed` in the output.

![billing · Calculate the failure ratio](screens/d16-04.png)

### d16-05 · Create one retry request per job

```bash
awk '$2!=0{print $1}' exitcodes | sort -u > retry; cat retry
```

**Check** · Look for `^billing$` in the output.

![billing · Create one retry request per job](screens/d16-05.png)

## 10:00 Support request · Failed billing shell deployment

Prepare this simulated ticket.

```bash
mkdir billing-16-2 && cd billing-16-2
printf 'if true; then\necho billing\n' > start.sh
```

### d16-06 · Detect incomplete shell syntax

```bash
if bash -n start.sh 2> err; then exit 1; fi; head -1 err
```

**Check** · Look for `syntax error` in the output.

![billing · Detect incomplete shell syntax](screens/d16-06.png)

### d16-07 · Number source lines

```bash
nl -ba start.sh
```

**Check** · Look for `echo billing` in the output.

![billing · Number source lines](screens/d16-07.png)

### d16-08 · Stage the missing terminator

```bash
cp start.sh next; echo fi >> next; tail -1 next
```

**Check** · Look for `^fi$` in the output.

![billing · Stage the missing terminator](screens/d16-08.png)

### d16-09 · Validate the candidate without executing it

```bash
bash -n next && echo 'syntax OK'
```

**Check** · Look for `syntax OK` in the output.

![billing · Validate the candidate without executing it](screens/d16-09.png)

### d16-10 · Test the approved script locally

```bash
bash next
```

**Check** · Look for `^billing$` in the output.

![billing · Test the approved script locally](screens/d16-10.png)

## 13:00 Change window · billing mirror configuration validation

Prepare this simulated ticket.

```bash
mkdir billing-16-3 && cd billing-16-3
printf '{"node":"billing","replicas":0}\n' > site.json
```

### d16-11 · Inspect desired scale

```bash
jq '.replicas' site.json
```

**Check** · Look for `^0$` in the output.

![billing · Inspect desired scale](screens/d16-11.png)

### d16-12 · Reject a zero-sized pool

```bash
if jq -e '.replicas>0' site.json; then exit 1; fi
```

**Check** · Look for `false` in the output.

![billing · Reject a zero-sized pool](screens/d16-12.png)

### d16-13 · Prepare a two-node rollout

```bash
jq '.replicas=2' site.json > plan; jq '.replicas' plan
```

**Check** · Look for `^2$` in the output.

![billing · Prepare a two-node rollout](screens/d16-13.png)

### d16-14 · Check capacity boundaries

```bash
jq -e '.replicas>=2 and .replicas<=4' plan
```

**Check** · Look for `true` in the output.

![billing · Check capacity boundaries](screens/d16-14.png)

### d16-15 · Publish the validated plan locally

```bash
mv plan site.json; jq -r '[.node,.replicas] | join(" ")' site.json
```

**Check** · Look for `billing` in the output.

![billing · Publish the validated plan locally](screens/d16-15.png)

## 16:00 Handover · billing priority ticket handover

Prepare this simulated ticket.

```bash
mkdir billing-16-4 && cd billing-16-4
printf 'INC-91 P1 open\nINC-11 P2 closed\nINC-12 P3 open\n' > tickets
```

### d16-16 · Count open tickets

```bash
grep -c ' open$' tickets
```

**Check** · Look for `^2$` in the output.

![billing · Count open tickets](screens/d16-16.png)

### d16-17 · Find urgent unresolved work

```bash
awk '$2=="P1" && $3=="open"' tickets
```

**Check** · Look for `INC-91` in the output.

![billing · Find urgent unresolved work](screens/d16-17.png)

### d16-18 · Exclude completed work

```bash
awk '$3!="closed"' tickets > pending; cat pending
```

**Check** · Look for `INC-12` in the output.

![billing · Exclude completed work](screens/d16-18.png)

### d16-19 · Rank outstanding assignments

```bash
sort -k2 pending > sorted; head -1 sorted
```

**Check** · Look for `P1 open` in the output.

![billing · Rank outstanding assignments](screens/d16-19.png)

### d16-20 · Write the incoming engineer handoff

```bash
awk '{print "billing",$1,$2,"follow up"}' sorted > next; cat next
```

**Check** · Look for `billing INC-91` in the output.

![billing · Write the incoming engineer handoff](screens/d16-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
