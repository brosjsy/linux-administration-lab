# Shift 07 · Dispatch

[Shift calendar](README.md) · [Engineering labs](../README.md)

Start in a new empty directory. Each setup creates the next ticket folder inside your current working directory. Follow the blocks in order. All changes affect synthetic files. The check quotes a fragment or pattern from the expected output.

## 08:00 Morning checks · Failed dispatch batch jobs

Prepare this simulated ticket.

```bash
mkdir dispatch-07-1 && cd dispatch-07-1
printf 'job1 0\ndispatch 2\njob3 0\ndispatch 2\n' > exitcodes
```

### d07-01 · List nonzero exit codes

```bash
awk '$2!=0' exitcodes
```

**Check** · Look for `dispatch 2` in the output.

![dispatch · List nonzero exit codes](screens/d07-01.png)

### d07-02 · Group by exit status

```bash
awk '{print $2}' exitcodes | sort | uniq -c
```

**Check** · Look for `2 2` in the output.

![dispatch · Group by exit status](screens/d07-02.png)

### d07-03 · Identify repeat failures

```bash
sort exitcodes | uniq -d
```

**Check** · Look for `dispatch 2` in the output.

![dispatch · Identify repeat failures](screens/d07-03.png)

### d07-04 · Calculate the failure ratio

```bash
awk '$2!=0 {n++} END{print 100*n/NR,"% failed"}' exitcodes
```

**Check** · Look for `50 % failed` in the output.

![dispatch · Calculate the failure ratio](screens/d07-04.png)

### d07-05 · Create one retry request per job

```bash
awk '$2!=0{print $1}' exitcodes | sort -u > retry; cat retry
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Create one retry request per job](screens/d07-05.png)

## 10:00 Support request · Broken dispatch archive manifest

Prepare this simulated ticket.

```bash
mkdir dispatch-07-2 && cd dispatch-07-2
mkdir evidence; echo 'event 88' > evidence/dispatch; sha256sum evidence/dispatch > manifest; cp evidence/dispatch backup; echo invalid >> evidence/dispatch
```

### d07-06 · Locate the suspect artifact

```bash
cat manifest
```

**Check** · Look for `evidence/dispatch` in the output.

![dispatch · Locate the suspect artifact](screens/d07-06.png)

### d07-07 · Confirm checksum failure

```bash
if sha256sum -c manifest > result 2>&1; then exit 1; fi; grep FAILED result
```

**Check** · Look for `FAILED` in the output.

![dispatch · Confirm checksum failure](screens/d07-07.png)

### d07-08 · Inspect the unexpected addition

```bash
tail -1 evidence/dispatch
```

**Check** · Look for `invalid` in the output.

![dispatch · Inspect the unexpected addition](screens/d07-08.png)

### d07-09 · Preserve the damaged copy before recovery

```bash
cp evidence/dispatch damaged; cp backup evidence/dispatch; tail -1 damaged
```

**Check** · Look for `invalid` in the output.

![dispatch · Preserve the damaged copy before recovery](screens/d07-09.png)

### d07-10 · Revalidate restored evidence

```bash
sha256sum -c manifest
```

**Check** · Look for `OK` in the output.

![dispatch · Revalidate restored evidence](screens/d07-10.png)

## 13:00 Change window · Check dispatch container settings

Prepare this simulated ticket.

```bash
mkdir dispatch-07-3 && cd dispatch-07-3
echo '{"app":"dispatch","privileged":true,"memory":88}' > config.json
```

### d07-11 · Parse the release metadata

```bash
jq -r '.app' config.json
```

**Check** · Look for `^dispatch$` in the output.

![dispatch · Parse the release metadata](screens/d07-11.png)

### d07-12 · Identify privileged mode

```bash
jq '.privileged' config.json
```

**Check** · Look for `true` in the output.

![dispatch · Identify privileged mode](screens/d07-12.png)

### d07-13 · Draft a restricted deployment

```bash
jq '.privileged=false' config.json > restricted; jq . restricted
```

**Check** · Look for `false` in the output.

![dispatch · Draft a restricted deployment](screens/d07-13.png)

### d07-14 · Verify the memory allocation survived

```bash
jq -e '.memory==88' restricted
```

**Check** · Look for `true` in the output.

![dispatch · Verify the memory allocation survived](screens/d07-14.png)

### d07-15 · Block elevated deployment

```bash
jq -e '.privileged==false and .memory>0' restricted
```

**Check** · Look for `true` in the output.

![dispatch · Block elevated deployment](screens/d07-15.png)

## 16:00 Handover · dispatch application health acceptance

Prepare this simulated ticket.

```bash
mkdir dispatch-07-4 && cd dispatch-07-4
printf '/ 200\n/login 200\n/ready 503\n' > before
```

### d07-16 · Identify the unhealthy endpoint

```bash
awk '$2!=200' before
```

**Check** · Look for `/ready 503` in the output.

![dispatch · Identify the unhealthy endpoint](screens/d07-16.png)

### d07-17 · Check the login path separately

```bash
grep '^/login ' before
```

**Check** · Look for `200` in the output.

![dispatch · Check the login path separately](screens/d07-17.png)

### d07-18 · Prepare a new sample after simulated recovery

```bash
sed 's/503/200/' before > after; tail -1 after
```

**Check** · Look for `/ready 200` in the output.

![dispatch · Prepare a new sample after simulated recovery](screens/d07-18.png)

### d07-19 · Check every required route was tested

```bash
cmp <(cut -d' ' -f1 before) <(cut -d' ' -f1 after) && echo covered
```

**Check** · Look for `covered` in the output.

![dispatch · Check every required route was tested](screens/d07-19.png)

### d07-20 · Make a release decision from the sample

```bash
awk '$2!=200{e++}END{if(NR==3&&!e)print "pass dispatch"}' after
```

**Check** · Look for `pass dispatch` in the output.

![dispatch · Make a release decision from the sample](screens/d07-20.png)

**Close the shift** · Record which check failed, what you changed, the verification result and what the next engineer should monitor.
