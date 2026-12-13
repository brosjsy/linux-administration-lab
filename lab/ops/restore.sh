#!/usr/bin/env bash
# Exercise a logical restore using only disposable, synthetic data.
set -euo pipefail
umask 077
work=$(mktemp -d)
db=''
cleanup() {
  result=$?
  trap - EXIT
  if [[ -n $db ]]; then docker rm -fv "$db" >/dev/null || result=1; fi
  rm -rf -- "$work"
  exit "$result"
}
trap cleanup EXIT
POSTGRES_PASSWORD=$(python3 -c 'import secrets; print(secrets.token_hex(24))')
export POSTGRES_PASSWORD
db=$(docker run -d --network none -e POSTGRES_PASSWORD postgres:17-alpine)
unset POSTGRES_PASSWORD
pg() { docker exec -i -u postgres "$db" "$@"; }
# Wait for the final server, not the temporary socket used by initdb.
for _ in {1..60}; do
  if pg pg_isready -h 127.0.0.1 -q; then break; fi
  sleep 1
done
pg pg_isready -h 127.0.0.1
pg createdb inventory
pg psql -X -v ON_ERROR_STOP=1 -d inventory <<'SQL'
CREATE TABLE nodes (id integer PRIMARY KEY, hostname text NOT NULL);
INSERT INTO nodes VALUES (1,'web01'),(2,'db01');
SQL
pg pg_dump -Fc inventory > "$work/backup.dump"
pg pg_restore --list < "$work/backup.dump" > "$work/contents"
grep -q 'TABLE DATA public nodes' "$work/contents"
pg createdb recovered
start=$SECONDS
pg pg_restore --exit-on-error --single-transaction -d recovered < "$work/backup.dump"
rows() { pg psql -XAt -v ON_ERROR_STOP=1 -d "$1" -c 'SELECT * FROM nodes ORDER BY id'; }
rows inventory > "$work/before"
rows recovered > "$work/after"
printf '1|web01\n2|db01\n' > "$work/expected"
diff -u "$work/expected" "$work/before"
diff -u "$work/before" "$work/after"
echo "PASS two rows restored and compared in $((SECONDS-start))s"
