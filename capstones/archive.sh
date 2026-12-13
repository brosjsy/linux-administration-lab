#!/usr/bin/env bash
# Synthetic development logs only. No inputs from the host filesystem.
set -euo pipefail
umask 077
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
cd "$work"
mkdir source recovered
for build in {1..4}; do
  printf 'build=%s status=ok\n' "$build" > "source/build-$build.log"
done
(cd source && sha256sum -- *.log) > manifest
tar -czf logs.tgz -C source .
printf 'unexpected change\n' >> source/build-2.log
if (cd source && sha256sum -c ../manifest --quiet); then
  echo 'Change went undetected' >&2
  exit 1
fi
echo 'Expected mismatch detected. Restoring to a separate directory.'
tar -xzf logs.tgz -C recovered
(cd recovered && sha256sum -c ../manifest)
du -b logs.tgz
echo 'PASS four original logs recovered'
