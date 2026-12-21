# Shift 14 · Billing

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Queue saturation at billing

Prepare this simulated ticket.

```bash
mkdir billing-14-1 && cd billing-14-1
printf '07 11\n08 89\n09 69\n' > queue
```

### d14-01 · Find maximum backlog

```bash
sort -k2nr queue | head -1
```

**Check** · Look for `08 89` in the output.

![billing · Find maximum backlog](screens/d14-01.png)

### d14-02 · Compare the last two samples

```bash
tail -2 queue
```

**Check** · Look for `09 69` in the output.

![billing · Compare the last two samples](screens/d14-02.png)

### d14-03 · Determine net drain in one hour

```bash
awk 'NR==2{a=$2} NR==3{print a-$2,"drained"}' queue
```

**Check** · Look for `20 drained` in the output.

![billing · Determine net drain in one hour](screens/d14-03.png)

### d14-04 · Estimate hours to drain at this rate

```bash
awk 'END {print $2/20,"hours"}' queue
```

**Check** · Look for `hours` in the output.

![billing · Estimate hours to drain at this rate](screens/d14-04.png)

### d14-05 · Identify unresolved backlog

```bash
awk 'END {if($2>50)print "billing needs capacity"}' queue
```

**Check** · Look for `needs capacity` in the output.

![billing · Identify unresolved backlog](screens/d14-05.png)

## 10:00 Support request · Unapproved billing access

Prepare this simulated ticket.

```bash
mkdir billing-14-2 && cd billing-14-2
printf 'ana\nben\n' > approved; printf 'ana\nbilling\n' > actual
```

### d14-06 · Identify unapproved access

```bash
comm -13 <(sort approved) <(sort actual)
```

**Check** · Look for `^billing$` in the output.

![billing · Identify unapproved access](screens/d14-06.png)

### d14-07 · Find missing approved users

```bash
comm -23 <(sort approved) <(sort actual)
```

**Check** · Look for `ben` in the output.

![billing · Find missing approved users](screens/d14-07.png)

### d14-08 · Find memberships that can remain

```bash
comm -12 <(sort approved) <(sort actual)
```

**Check** · Look for `ana` in the output.

![billing · Find memberships that can remain](screens/d14-08.png)

### d14-09 · Stage only approved membership

```bash
sort -u approved > proposed; cat proposed
```

**Check** · Look for `ben` in the output.

![billing · Stage only approved membership](screens/d14-09.png)

### d14-10 · Check the review proposal

```bash
cmp proposed approved && echo 'approved set matches'
```

**Check** · Look for `approved set matches` in the output.

![billing · Check the review proposal](screens/d14-10.png)

## 13:00 Change window · Check billing container settings

Prepare this simulated ticket.

```bash
mkdir billing-14-3 && cd billing-14-3
echo '{"app":"billing","privileged":true,"memory":89}' > config.json
```

### d14-11 · Parse the release metadata

```bash
jq -r '.app' config.json
```

**Check** · Look for `^billing$` in the output.

![billing · Parse the release metadata](screens/d14-11.png)

### d14-12 · Identify privileged mode

```bash
jq '.privileged' config.json
```

**Check** · Look for `true` in the output.

![billing · Identify privileged mode](screens/d14-12.png)

### d14-13 · Draft a restricted deployment

```bash
jq '.privileged=false' config.json > restricted; jq . restricted
```

**Check** · Look for `false` in the output.

![billing · Draft a restricted deployment](screens/d14-13.png)

### d14-14 · Verify the memory allocation survived

```bash
jq -e '.memory==89' restricted
```

**Check** · Look for `true` in the output.

![billing · Verify the memory allocation survived](screens/d14-14.png)

### d14-15 · Block elevated deployment

```bash
jq -e '.privileged==false and .memory>0' restricted
```

**Check** · Look for `true` in the output.

![billing · Block elevated deployment](screens/d14-15.png)

## 16:00 Handover · billing service availability report

Prepare this simulated ticket.

```bash
mkdir billing-14-4 && cd billing-14-4
printf '600 590\n400 390\n' > probes
```

### d14-16 · Calculate total probes

```bash
awk '{a+=$1}END{print a}' probes
```

**Check** · Look for `1000` in the output.

![billing · Calculate total probes](screens/d14-16.png)

### d14-17 · Calculate successes

```bash
awk '{a+=$2}END{print a}' probes
```

**Check** · Look for `980` in the output.

![billing · Calculate successes](screens/d14-17.png)

### d14-18 · Calculate errors

```bash
awk '{a+=$1-$2}END{print a,"errors"}' probes
```

**Check** · Look for `20 errors` in the output.

![billing · Calculate errors](screens/d14-18.png)

### d14-19 · Calculate weighted availability

```bash
awk '{a+=$1;b+=$2}END{print b*100/a,"%"}' probes
```

**Check** · Look for `98 %` in the output.

![billing · Calculate weighted availability](screens/d14-19.png)

### d14-20 · Decide against a 99 percent target

```bash
awk '{a+=$1;b+=$2}END{if(b*100/a<99)print "hold billing release"}' probes
```

**Check** · Look for `hold billing` in the output.

![billing · Decide against a 99 percent target](screens/d14-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
