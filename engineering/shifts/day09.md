# Shift 09 · Dispatch

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Stale dispatch DNS entry

Prepare this simulated ticket.

```bash
mkdir dispatch-09-1 && cd dispatch-09-1
printf '192.0.2.1 api\n192.0.2.90 dispatch\n192.0.2.2 dispatch\n' > hosts
```

### d09-01 · Identify duplicated names

```bash
awk '{print $2}' hosts | sort | uniq -d
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Identify duplicated names](screens/d09-01.png)

### d09-02 · List competing addresses

```bash
awk '$2=="dispatch" {print $1}' hosts
```

**Check** · Look for `192.0.2.90` in the output.

![dispatch · List competing addresses](screens/d09-02.png)

### d09-03 · Retain the approved address

```bash
awk '$2!="dispatch" || $1=="192.0.2.90"' hosts > corrected; cat corrected
```

**Check** · Look for `192.0.2.90 dispatch` in the output.

![dispatch · Retain the approved address](screens/d09-03.png)

### d09-04 · Verify unique mappings

```bash
awk '$2=="dispatch"{n++} END{print n,"record"}' corrected
```

**Check** · Look for `1 record` in the output.

![dispatch · Verify unique mappings](screens/d09-04.png)

### d09-05 · Check unrelated names stayed intact

```bash
cmp <(grep ' api$' hosts) <(grep ' api$' corrected) && echo 'api unchanged'
```

**Check** · Look for `api unchanged` in the output.

![dispatch · Check unrelated names stayed intact](screens/d09-05.png)

## 10:00 Support request · Wrong dispatch file delimiter

Prepare this simulated ticket.

```bash
mkdir dispatch-09-2 && cd dispatch-09-2
printf 'name;id\ndispatch;90\nops;40\n' > staff.csv
```

### d09-06 · Inspect the header

```bash
head -1 staff.csv
```

**Check** · Look for `name;id` in the output.

![dispatch · Inspect the header](screens/d09-06.png)

### d09-07 · Prove comma parsing fails

```bash
awk -F, 'NR==2{print NF,"field"}' staff.csv
```

**Check** · Look for `1 field` in the output.

![dispatch · Prove comma parsing fails](screens/d09-07.png)

### d09-08 · Normalize a simple unquoted export

```bash
tr ';' ',' < staff.csv > fixed.csv; head -2 fixed.csv
```

**Check** · Look for `dispatch,90` in the output.

![dispatch · Normalize a simple unquoted export](screens/d09-08.png)

### d09-09 · Reject malformed records

```bash
awk -F, 'NF!=2{bad++} END{print bad+0,"bad rows"}' fixed.csv
```

**Check** · Look for `0 bad rows` in the output.

![dispatch · Reject malformed records](screens/d09-09.png)

### d09-10 · Validate the selected user ID

```bash
awk -F, '$1=="dispatch"{print $2}' fixed.csv
```

**Check** · Look for `^90$` in the output.

![dispatch · Validate the selected user ID](screens/d09-10.png)

## 13:00 Change window · dispatch mirror configuration validation

Prepare this simulated ticket.

```bash
mkdir dispatch-09-3 && cd dispatch-09-3
printf '{"node":"dispatch","replicas":0}\n' > site.json
```

### d09-11 · Inspect desired scale

```bash
jq '.replicas' site.json
```

**Check** · Look for `^0$` in the output.

![dispatch · Inspect desired scale](screens/d09-11.png)

### d09-12 · Reject a zero-sized pool

```bash
if jq -e '.replicas>0' site.json; then exit 1; fi
```

**Check** · Look for `false` in the output.

![dispatch · Reject a zero-sized pool](screens/d09-12.png)

### d09-13 · Prepare a two-node rollout

```bash
jq '.replicas=2' site.json > plan; jq '.replicas' plan
```

**Check** · Look for `^2$` in the output.

![dispatch · Prepare a two-node rollout](screens/d09-13.png)

### d09-14 · Check capacity boundaries

```bash
jq -e '.replicas>=2 and .replicas<=4' plan
```

**Check** · Look for `true` in the output.

![dispatch · Check capacity boundaries](screens/d09-14.png)

### d09-15 · Publish the validated plan locally

```bash
mv plan site.json; jq -r '[.node,.replicas] | join(" ")' site.json
```

**Check** · Look for `dispatch` in the output.

![dispatch · Publish the validated plan locally](screens/d09-15.png)

## 16:00 Handover · dispatch package rollback record

Prepare this simulated ticket.

```bash
mkdir dispatch-09-4 && cd dispatch-09-4
printf 'app 1.2.90\nlib 3.1\n' > stable; sed 's/^app .*/app 2.0/' stable > live
```

### d09-16 · Locate the installed application version

```bash
grep app live
```

**Check** · Look for `2.0` in the output.

![dispatch · Locate the installed application version](screens/d09-16.png)

### d09-17 · Check the last known good build

```bash
grep app stable
```

**Check** · Look for `1.2.90` in the output.

![dispatch · Check the last known good build](screens/d09-17.png)

### d09-18 · Validate the library stayed constant

```bash
cmp <(grep lib live) <(grep lib stable) && echo unchanged
```

**Check** · Look for `unchanged` in the output.

![dispatch · Validate the library stayed constant](screens/d09-18.png)

### d09-19 · Stage the rollback manifest

```bash
cp stable rollback; cat rollback
```

**Check** · Look for `1.2.90` in the output.

![dispatch · Stage the rollback manifest](screens/d09-19.png)

### d09-20 · Commit the simulated rollback

```bash
mv rollback live; cmp stable live && echo 'manifest restored'
```

**Check** · Look for `manifest restored` in the output.

![dispatch · Commit the simulated rollback](screens/d09-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
