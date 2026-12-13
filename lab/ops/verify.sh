#!/usr/bin/env bash
# Run in a separate Compose project. Leave manually started labs alone.
set -euo pipefail
cd "$(dirname "$0")"
project="ops-check-$$-$RANDOM"
compose() { docker compose -p "$project" -f compose.yaml --profile monitoring "$@"; }
compose config -q
cleanup() {
  result=$?
  trap - EXIT
  if ((result != 0)); then compose logs --tail 20 || true; fi
  compose down -v --rmi local || exit 1
  exit "$result"
}
trap cleanup EXIT
compose up --build -d --wait --wait-timeout 90
app="http://$(compose port status 8080)"
prom="http://$(compose port prometheus 9090)"
wait_metric() {
  python3 - "$prom" "$1" "$2" <<'PY'
import json
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

base, query, expected = sys.argv[1:]
url = base + "/api/v1/query?" + urlencode({"query": query})
for _ in range(45):
    try:
        with urlopen(url, timeout=2) as res:
            rows = json.load(res)["data"]["result"]
        if len(rows) == 1 and rows[0]["value"][1] == expected:
            print(f"PASS {query} = {expected}")
            break
    except OSError:
        pass
    time.sleep(1)
else:
    sys.exit(f"Timeout waiting for {query} = {expected}")
PY
}
[[ $(curl -fsS --max-time 5 "$app/ready") == ready ]]
wait_metric 'lab_ready' 1
compose exec -T status touch /tmp/drain
[[ $(curl -sS --max-time 5 -o /dev/null -w '%{http_code}' "$app/ready") == 503 ]]
[[ $(curl -fsS --max-time 5 "$app/live") == alive ]]
wait_metric 'ALERTS{alertname="LabNotReady",alertstate="firing"}' 1
compose exec -T status rm /tmp/drain
wait_metric 'lab_ready' 1
wait_metric 'absent(ALERTS{alertname="LabNotReady"})' 1
[[ $(curl -fsS --max-time 5 "$app/ready") == ready ]]
echo 'PASS readiness, live process, alert and recovery'
