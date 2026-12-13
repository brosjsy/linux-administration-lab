# 02 | SpaceX-inspired development storage exercise

**Ticket** | A software build worker is short on space. Preserve four synthetic build logs before moving them to archival storage. Demonstrate that one log changed after the archive was taken. Work only with local development files.

## 1. Establish the baseline

```bash
df -h /tmp
df -i /tmp
findmnt -T /tmp
bash capstones/archive.sh
```

Compare free bytes with free inodes. The [script](archive.sh) creates an isolated directory and intentionally changes build-2.log. One checksum warning is expected before all four restored files pass. The original source is never used as the restore destination.

## 2. Repeat by hand

```bash
work=$(mktemp -d)
mkdir "$work/source" "$work/review"
for i in 1 2 3 4; do echo "build=$i ok" > "$work/source/$i.log"; done
(cd "$work/source" && sha256sum ./*.log) > "$work/manifest"
tar -czf "$work/builds.tgz" -C "$work/source" .
tar -tzf "$work/builds.tgz"
echo changed >> "$work/source/2.log"
(cd "$work/source" && sha256sum -c ../manifest)
# Expect 2.log to fail. Continue in an interactive shell.
tar -xzf "$work/builds.tgz" -C "$work/review"
(cd "$work/review" && sha256sum -c ../manifest)
du -b "$work/builds.tgz"
```

Keep the manifest separate from the archive in an actual retention design. A checksum detects differences only while its reference remains trustworthy. A small archive may be larger than its source files.

## 3. Handover

Propose a systemd timer or cron schedule using [module 16](../docs/16-cron-scenarios.md). Describe what should happen when the destination is full. Only after saving the results, remove the temporary exercise directory created above.

```bash
test -f "$work/manifest" && test -f "$work/builds.tgz" && rm -r -- "$work"
```

**Pass** | Identify the altered file, show four successful restore checks, and explain why a local archive on the same filesystem cannot protect against disk loss.
