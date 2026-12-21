# Supabase to PostgreSQL · rehearse a migration

[All engineering labs](README.md) · [Migration runbooks](migrations.md)

Move a private application schema and one private object from a real local Supabase stack to a separate PostgreSQL container and a private staging directory. Simulate traffic routing with a local file. Auth remains a separate service. Read the [full migration procedure](migrations.md) for a complete self-hosted Supabase destination, including Auth, policies, Storage, functions and cutover.

**Requirements** · Disposable clean VM, Docker, Node 22+, npm, jq, OpenSSL and curl. Allow several GB of image downloads. Only use lab data. The helper uses local service credentials inside the temporary workspace. Never enable shell tracing.

## Prepare

Start a fresh Bash session in a disposable Ubuntu VM. Follow the [common setup](README.md#run-a-lab) before running these commands. Stay in this shell and work in order.

```bash
docker run --name "$LAB" --network none -d -e POSTGRES_PASSWORD="$(openssl rand -hex 18)" postgres:17-alpine
printf '#!/bin/bash\nexec docker exec -i "$LAB" psql -X -U postgres -v ON_ERROR_STOP=1 "$@"\n' > sql
chmod 700 sql
for i in {1..60}; do
  docker exec "$LAB" pg_isready -h 127.0.0.1 -U postgres >/dev/null && break
  sleep 1
done
./sql -c 'SELECT version()'
umask 077
npm install --silent --no-audit --no-fund supabase@2
ln -s node_modules/.bin/supabase sb
./sb init > init.log 2>&1
sed -i "s/^project_id = .*/project_id = \"$LAB\"/" supabase/config.toml
./sb start -x studio,postgres-meta,edge-runtime,logflare,vector,supavisor,imgproxy,realtime > start.log 2>&1 || { tail -c 700 start.log; exit 1; }
./sb status -o env > local.env 2>/dev/null
printf '#!/bin/bash\nexec docker exec -i "supabase_db_$LAB" psql -X -U postgres -d postgres -v ON_ERROR_STOP=1 "$@"\n' > source-db
cat > storage <<'EOF'
#!/bin/bash
set -eu
source ./local.env
[[ "$API_URL" == http://127.0.0.1:* || "$API_URL" == http://localhost:* ]] || exit 1
path=$1
shift
exec curl -fsS "$API_URL/storage/v1/$path" -H "apikey: $SERVICE_ROLE_KEY" -H "Authorization: Bearer $SERVICE_ROLE_KEY" "$@"
EOF
chmod 700 source-db storage
./source-db <<'SQL'
CREATE SCHEMA dispatch;
CREATE ROLE lane_reader NOLOGIN;
GRANT lane_reader TO postgres;
CREATE ROLE lane_writer NOLOGIN;
CREATE TABLE dispatch.parcels (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, lane text NOT NULL, cents int CHECK(cents>0));
INSERT INTO dispatch.parcels(lane,cents) VALUES ('east',500),('west',900),('east',300);
ALTER TABLE dispatch.parcels ENABLE ROW LEVEL SECURITY;
CREATE POLICY east_only ON dispatch.parcels FOR SELECT TO lane_reader USING(lane='east');
GRANT USAGE ON SCHEMA dispatch TO lane_reader;
GRANT SELECT ON dispatch.parcels TO lane_reader;
CREATE POLICY write_lane ON dispatch.parcels FOR INSERT TO lane_writer WITH CHECK (lane='east');
GRANT USAGE ON SCHEMA dispatch TO lane_writer;
GRANT INSERT,UPDATE,DELETE ON dispatch.parcels TO lane_writer;
SQL
echo 'mock invoice 103' > invoice.txt
echo source-db > route
```

## supabase-01 · Record migration tool versions

```bash
./sb --version && ./source-db -c 'SHOW server_version'
```

**Check** · Choose a compatible destination and record the CLI release.

<!-- expect: server_version -->
![Terminal output for supabase-01 · Record migration tool versions](screens/supabase-01.png)

## supabase-02 · Locate the application data

```bash
./source-db -c "SELECT schemaname,tablename FROM pg_tables WHERE schemaname='dispatch'"
```

**Check** · Scope the export to the owned schema.

<!-- expect: parcels -->
![Terminal output for supabase-02 · Locate the application data](screens/supabase-02.png)

## supabase-03 · Inventory installed extensions

```bash
./source-db -c 'SELECT extname,extversion FROM pg_extension ORDER BY 1'
```

**Check** · Separate provider dependencies from required application extensions.

<!-- expect: plpgsql -->
![Terminal output for supabase-03 · Inventory installed extensions](screens/supabase-03.png)

## supabase-04 · Count accounts without exporting identities

```bash
./source-db -c 'SELECT count(*) AS auth_users FROM auth.users'
```

**Check** · The clean stack has no users. Stop if real data appears.

<!-- expect: auth_users -->
![Terminal output for supabase-04 · Count accounts without exporting identities](screens/supabase-04.png)

## supabase-05 · Identify privileged dependencies

```bash
./source-db -c "SELECT rolname,rolsuper,rolcanlogin FROM pg_roles WHERE rolname='lane_reader'"
```

**Check** · The reader should be a non-login role without superuser rights.

<!-- expect: lane_reader -->
![Terminal output for supabase-05 · Identify privileged dependencies](screens/supabase-05.png)

## supabase-06 · Inventory access policies

```bash
./source-db -c "SELECT policyname,roles,qual FROM pg_policies WHERE schemaname='dispatch'"
```

**Check** · Record the role and filter before transfer.

<!-- expect: east_only -->
![Terminal output for supabase-06 · Inventory access policies](screens/supabase-06.png)

## supabase-07 · Check source tenant isolation

```bash
./source-db -c 'SET ROLE lane_reader; SELECT lane,count(*) FROM dispatch.parcels GROUP BY lane'
```

**Check** · Only east rows should appear.

<!-- expect: east +\| +2 -->
![Terminal output for supabase-07 · Check source tenant isolation](screens/supabase-07.png)

## supabase-08 · Create a private source bucket

```bash
./storage bucket -H 'Content-Type: application/json' -d '{"id":"receipts","name":"receipts","public":false}'
./source-db -c 'SELECT id,public FROM storage.buckets'
```

**Check** · Review the public flag before upload.

<!-- expect: receipts -->
![Terminal output for supabase-08 · Create a private source bucket](screens/supabase-08.png)

## supabase-09 · Upload an object through Storage

```bash
./storage object/receipts/invoice.txt -H 'Content-Type: text/plain' --data-binary @invoice.txt
echo
```

**Check** · Record the returned key rather than guessing an internal filesystem path.

<!-- expect: invoice.txt -->
![Terminal output for supabase-09 · Upload an object through Storage](screens/supabase-09.png)

## supabase-10 · Inventory object metadata

```bash
./source-db -c "SELECT bucket_id,name,metadata->>'size' AS bytes FROM storage.objects"
```

**Check** · Metadata does not contain the file bytes.

<!-- expect: invoice.txt -->
![Terminal output for supabase-10 · Inventory object metadata](screens/supabase-10.png)

## supabase-11 · Prepare a restricted target role

```bash
./sql -c 'CREATE ROLE lane_reader NOLOGIN NOSUPERUSER NOBYPASSRLS; CREATE ROLE lane_writer NOLOGIN'
```

**Check** · Recreate the reviewed application role only.

<!-- expect: CREATE ROLE -->
![Terminal output for supabase-11 · Prepare a restricted target role](screens/supabase-11.png)

## supabase-12 · Check target isolation

```bash
./sql -c "SELECT count(*) AS conflicts FROM pg_namespace WHERE nspname='dispatch'"
```

**Check** · The target must be empty before a first import.

<!-- expect: ^ +0$ -->
![Terminal output for supabase-12 · Check target isolation](screens/supabase-12.png)

## supabase-13 · Freeze source writes for the rehearsal

```bash
./source-db -c 'REVOKE INSERT,UPDATE,DELETE ON dispatch.parcels FROM lane_writer'
./source-db -c "SELECT has_table_privilege('lane_writer','dispatch.parcels','INSERT') AS writable"
```

**Check** · The synthetic writer now lacks INSERT. Drain all other writers separately for production.

<!-- expect: ^ f -->
![Terminal output for supabase-13 · Freeze source writes for the rehearsal](screens/supabase-13.png)

## supabase-14 · Capture the final source totals

```bash
./source-db -Atc 'SELECT count(*),sum(cents),max(id) FROM dispatch.parcels' | tee totals
```

**Check** · Use these totals as one acceptance condition.

<!-- expect: 3\|1700\|3 -->
![Terminal output for supabase-14 · Capture the final source totals](screens/supabase-14.png)

## supabase-15 · Export only the portable schema

```bash
docker exec "supabase_db_$LAB" pg_dump -U postgres -d postgres -n dispatch --no-owner --no-acl -Fc > dispatch.dump
sha256sum dispatch.dump | tee dispatch.sum
```

**Check** · This narrow export intentionally omits platform schemas and grants.

<!-- expect: dispatch.dump -->
![Terminal output for supabase-15 · Export only the portable schema](screens/supabase-15.png)

## supabase-16 · Review archive contents

```bash
docker exec -i "supabase_db_$LAB" pg_restore -l < dispatch.dump | grep -E 'POLICY|TABLE DATA|SEQUENCE SET'
```

**Check** · Ensure policies, sequence state and table data exist.

<!-- expect: east_only -->
![Terminal output for supabase-16 · Review archive contents](screens/supabase-16.png)

## supabase-17 · Verify archive integrity

```bash
sha256sum -c dispatch.sum
```

**Check** · Reject the transfer if this fails.

<!-- expect: OK -->
![Terminal output for supabase-17 · Verify archive integrity](screens/supabase-17.png)

## supabase-18 · Restore into the separate cluster

```bash
docker exec -i "supabase_db_$LAB" pg_restore --no-owner --no-privileges -f - < dispatch.dump | ./sql -1 -f - > restore.log
grep -E 'CREATE POLICY|ALTER TABLE' restore.log
```

**Check** · Use one matching client for the archive and stop the transaction on error.

<!-- expect: CREATE POLICY -->
![Terminal output for supabase-18 · Restore into the separate cluster](screens/supabase-18.png)

## supabase-19 · Reapply only approved grants

```bash
./sql -c 'GRANT USAGE ON SCHEMA dispatch TO lane_reader; GRANT SELECT ON dispatch.parcels TO lane_reader'
```

**Check** · The reader needs schema usage plus table select.

<!-- expect: GRANT -->
![Terminal output for supabase-19 · Reapply only approved grants](screens/supabase-19.png)

## supabase-20 · Reconcile totals

```bash
./sql -Atc 'SELECT count(*),sum(cents),max(id) FROM dispatch.parcels' > received
diff -u totals received && cat received
```

**Check** · A missing row blocks cutover.

<!-- expect: 1700 -->
![Terminal output for supabase-20 · Reconcile totals](screens/supabase-20.png)

## supabase-21 · Compare the complete table

```bash
for tool in source-db sql; do ./"$tool" -Atc 'SELECT * FROM dispatch.parcels ORDER BY id' > "$tool.rows"; done
cmp source-db.rows sql.rows && sha256sum *.rows
```

**Check** · The ordered exports must agree byte for byte.

<!-- expect: source-db.rows -->
![Terminal output for supabase-21 · Compare the complete table](screens/supabase-21.png)

## supabase-22 · Verify restored row isolation

```bash
./sql -Atc "SET ROLE lane_reader; SELECT count(*) FILTER (WHERE lane='west'), count(*) FROM dispatch.parcels" | grep -Fx '0|2'
```

**Check** · Zero west records and two east records are visible.

<!-- expect: 0\|2 -->
![Terminal output for supabase-22 · Verify restored row isolation](screens/supabase-22.png)

## supabase-23 · Prove the reader cannot write

```bash
./sql -c "SELECT has_table_privilege('lane_reader','dispatch.parcels','INSERT') AS can_insert"
```

**Check** · Do not approve migration if the reader can insert.

<!-- expect: ^ f -->
![Terminal output for supabase-23 · Prove the reader cannot write](screens/supabase-23.png)

## supabase-24 · Test the restored identity sequence

```bash
./sql -c "BEGIN; INSERT INTO dispatch.parcels(lane,cents) VALUES('east',1) RETURNING id; ROLLBACK"
```

**Check** · The next ID must exceed the source maximum. The test consumes one ID.

<!-- expect: ^ +4$ -->
![Terminal output for supabase-24 · Test the restored identity sequence](screens/supabase-24.png)

## supabase-25 · Download private object bytes

```bash
mkdir -m 700 staged
./storage object/authenticated/receipts/invoice.txt -o staged/invoice.txt
wc -c staged/invoice.txt
```

**Check** · The private staging folder is an intermediate destination.

<!-- expect: invoice.txt -->
![Terminal output for supabase-25 · Download private object bytes](screens/supabase-25.png)

## supabase-26 · Verify file content and permissions

```bash
cmp invoice.txt staged/invoice.txt && sha256sum invoice.txt staged/invoice.txt
chmod 600 staged/invoice.txt && stat -c '%a %n' staged/invoice.txt
```

**Check** · Require matching file digests and private mode.

<!-- expect: 600 staged -->
![Terminal output for supabase-26 · Verify file content and permissions](screens/supabase-26.png)

## supabase-27 · Rehearse routing the read path

```bash
echo sql > route.new && mv route.new route
./"$(cat route)" -Atc 'SELECT count(*) FROM dispatch.parcels'
```

**Check** · Only the lab selector changes. No DNS or cloud traffic changes.

<!-- expect: ^3$ -->
![Terminal output for supabase-27 · Rehearse routing the read path](screens/supabase-27.png)

## supabase-28 · Simulate a failed release gate

```bash
printf 'auth=pending\nobjects=verified\ndata=verified\n' > gates
grep pending gates && echo 'HOLD WRITES'
```

**Check** · Block writes until identity and API replacements pass.

<!-- expect: HOLD WRITES -->
![Terminal output for supabase-28 · Simulate a failed release gate](screens/supabase-28.png)

## supabase-29 · Roll back before accepting new writes

```bash
echo source-db > route.new && mv route.new route
./"$(cat route)" -Atc 'SELECT sum(cents) FROM dispatch.parcels'
```

**Check** · Confirm the original remains authoritative.

<!-- expect: 1700 -->
![Terminal output for supabase-29 · Roll back before accepting new writes](screens/supabase-29.png)

## supabase-30 · Reopen the original lab database

```bash
./source-db -c 'GRANT INSERT,UPDATE,DELETE ON dispatch.parcels TO lane_writer'
./source-db -c "SELECT has_table_privilege('lane_writer','dispatch.parcels','INSERT') AS writable"
```

**Check** · The writer grant is back. Row policies still apply. Keep target writes closed.

<!-- expect: ^ t -->
![Terminal output for supabase-30 · Reopen the original lab database](screens/supabase-30.png)

## Finish

```bash
if test -x ./sb; then ./sb stop --no-backup >/dev/null 2>&1 || true; fi
docker rm -fv "$LAB"
```
