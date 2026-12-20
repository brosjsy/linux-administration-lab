# PostgreSQL · run a production-style maintenance window

[All engineering labs](README.md) · [Migration runbooks](migrations.md)

An order system has slow reports, blocked updates and an untested backup. Work through diagnosis, limited access, transaction safety, maintenance and a restore to a separate database.

**Requirements** · Docker Engine, OpenSSL and Bash. The sql helper runs psql through a private Unix socket in an isolated container. Its first argument can be the database name.

## Prepare

Start a fresh Bash session in a disposable Ubuntu VM. Follow the [common setup](README.md#run-a-lab) before running these commands. Stay in this shell and work in order.

```bash
docker run --name "$LAB" --network none -d -e POSTGRES_PASSWORD="$(openssl rand -hex 18)" postgres:16-alpine
printf '#!/bin/bash\nexec docker exec -i "$LAB" psql -X -U postgres -v ON_ERROR_STOP=1 "$@"\n' > sql
chmod 700 sql
for i in {1..60}; do
  docker exec "$LAB" pg_isready -h 127.0.0.1 -U postgres >/dev/null && break
  sleep 1
done
./sql -c 'SELECT version()'
```

## postgres-01 · Identify the database build

```bash
./sql -c 'SHOW server_version'
```

**Check** · Choose matching client tools.

<!-- expect: 16\. -->
![Terminal output for postgres-01 · Identify the database build](screens/postgres-01.png)

## postgres-02 · Create an isolated service database

```bash
./sql -c 'CREATE DATABASE shop'
```

**Check** · Keep administration separate from the application.

<!-- expect: CREATE DATABASE -->
![Terminal output for postgres-02 · Create an isolated service database](screens/postgres-02.png)

## postgres-03 · Create a reporting role

```bash
./sql shop -c 'CREATE ROLE analyst NOLOGIN'
```

**Check** · A group role needs no login.

<!-- expect: CREATE ROLE -->
![Terminal output for postgres-03 · Create a reporting role](screens/postgres-03.png)

## postgres-04 · Define order integrity rules

```bash
./sql shop -c 'CREATE TABLE sale(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, region text NOT NULL, cents int CHECK(cents>0) NOT NULL)'
```

**Check** · An identity key and a positive amount are required.

<!-- expect: CREATE TABLE -->
![Terminal output for postgres-04 · Define order integrity rules](screens/postgres-04.png)

## postgres-05 · Generate representative load

```bash
./sql shop -c "INSERT INTO sale(region,cents) SELECT CASE WHEN i%100=0 THEN 'west' ELSE 'east' END,i FROM generate_series(1,10000) i"
```

**Check** · Confirm ten thousand synthetic orders.

<!-- expect: 10000 -->
![Terminal output for postgres-05 · Generate representative load](screens/postgres-05.png)

## postgres-06 · Grant read-only reporting

```bash
./sql shop -c 'GRANT SELECT ON sale TO analyst'
```

**Check** · The role needs no write access.

<!-- expect: GRANT -->
![Terminal output for postgres-06 · Grant read-only reporting](screens/postgres-06.png)

## postgres-07 · Confirm effective privileges

```bash
./sql shop -c "SELECT has_table_privilege('analyst','sale','SELECT') AS read, has_table_privilege('analyst','sale','UPDATE') AS write"
```

**Check** · Read must be true and write false.

<!-- expect: t +\| f -->
![Terminal output for postgres-07 · Confirm effective privileges](screens/postgres-07.png)

## postgres-08 · Run the report as the analyst

```bash
./sql shop -c 'SET ROLE analyst; SELECT region,count(*) FROM sale GROUP BY region ORDER BY region'
```

**Check** · Expect 9900 east orders and 100 west.

<!-- expect: 9900 -->
![Terminal output for postgres-08 · Run the report as the analyst](screens/postgres-08.png)

## postgres-09 · Reject invalid data

```bash
if ./sql shop -c "INSERT INTO sale(region,cents) VALUES('east',-1)" 2>invalid; then exit 1; fi
grep 'check constraint' invalid
```

**Check** · Verify the constraint blocked the test.

<!-- expect: check constraint -->
![Terminal output for postgres-09 · Reject invalid data](screens/postgres-09.png)

## postgres-10 · Measure the baseline plan

```bash
./sql shop -c "ANALYZE sale; EXPLAIN (ANALYZE,BUFFERS) SELECT * FROM sale WHERE region='west'"
```

**Check** · Capture rows removed and buffers touched.

<!-- expect: Seq Scan -->
![Terminal output for postgres-10 · Measure the baseline plan](screens/postgres-10.png)

## postgres-11 · Build a live reporting index

```bash
./sql shop -c 'CREATE INDEX CONCURRENTLY sale_region ON sale(region)'
```

**Check** · Concurrent creation runs outside a transaction block.

<!-- expect: CREATE INDEX -->
![Terminal output for postgres-11 · Build a live reporting index](screens/postgres-11.png)

## postgres-12 · Compare the revised plan

```bash
./sql shop -c "EXPLAIN (ANALYZE,BUFFERS) SELECT * FROM sale WHERE region='west'"
```

**Check** · Check index usage and buffer counts before claiming a gain.

<!-- expect: sale_region -->
![Terminal output for postgres-12 · Compare the revised plan](screens/postgres-12.png)

## postgres-13 · Measure index storage cost

```bash
./sql shop -c "SELECT pg_size_pretty(pg_indexes_size('sale')) AS index_size"
```

**Check** · Compare index space with table size.

<!-- expect: index_size -->
![Terminal output for postgres-13 · Measure index storage cost](screens/postgres-13.png)

## postgres-14 · Rehearse a bulk change

```bash
./sql shop -c "BEGIN; UPDATE sale SET cents=cents+1 WHERE region='west'; ROLLBACK"
```

**Check** · Only the expected region qualifies.

<!-- expect: UPDATE 100 -->
![Terminal output for postgres-14 · Rehearse a bulk change](screens/postgres-14.png)

## postgres-15 · Prove the rollback

```bash
./sql shop -c 'SELECT sum(cents) FROM sale'
```

**Check** · The original total should remain.

<!-- expect: 50005000 -->
![Terminal output for postgres-15 · Prove the rollback](screens/postgres-15.png)

## postgres-16 · Test a partial transaction rollback

```bash
./sql shop -c 'BEGIN; SAVEPOINT before_edit; UPDATE sale SET cents=99 WHERE id=1; ROLLBACK TO before_edit; COMMIT; SELECT cents FROM sale WHERE id=1'
```

**Check** · The row retains its original value.

<!-- expect: ^ +1$ -->
![Terminal output for postgres-16 · Test a partial transaction rollback](screens/postgres-16.png)

## postgres-17 · Bound a slow query

```bash
if ./sql shop -c "SET statement_timeout='100ms'; SELECT pg_sleep(2)" 2>slow; then exit 1; fi
grep 'statement timeout' slow
```

**Check** · Only the current test statement times out.

<!-- expect: statement timeout -->
![Terminal output for postgres-17 · Bound a slow query](screens/postgres-17.png)

## postgres-18 · Identify a competing lock

```bash
docker exec -d "$LAB" psql -U postgres shop -c 'BEGIN; LOCK TABLE sale IN SHARE MODE; SELECT pg_sleep(20); ROLLBACK'
sleep 1
./sql shop -c "SELECT mode,granted FROM pg_locks WHERE relation='sale'::regclass"
```

**Check** · A second session holds a granted share lock.

<!-- expect: ShareLock -->
![Terminal output for postgres-18 · Identify a competing lock](screens/postgres-18.png)

## postgres-19 · Avoid a long maintenance queue

```bash
if ./sql shop -c "SET lock_timeout='300ms'; UPDATE sale SET cents=2 WHERE id=1" 2>blocked; then exit 1; fi
grep 'lock timeout' blocked
```

**Check** · Let the holder finish instead of killing a session.

<!-- expect: lock timeout -->
![Terminal output for postgres-19 · Avoid a long maintenance queue](screens/postgres-19.png)

## postgres-20 · Check database connection pressure

```bash
./sql shop -c "SELECT state,count(*) FROM pg_stat_activity WHERE datname=current_database() GROUP BY state"
```

**Check** · Account for the monitoring connection.

<!-- expect: active -->
![Terminal output for postgres-20 · Check database connection pressure](screens/postgres-20.png)

## postgres-21 · Refresh maintenance statistics

```bash
./sql shop -c 'VACUUM (ANALYZE) sale'
```

**Check** · The maintenance command finishes after any conflicting lock clears.

<!-- expect: VACUUM -->
![Terminal output for postgres-21 · Refresh maintenance statistics](screens/postgres-21.png)

## postgres-22 · Inspect estimated live tuples

```bash
./sql shop -c "SELECT relname,n_live_tup,last_analyze FROM pg_stat_user_tables WHERE relname='sale'"
```

**Check** · Estimates should align with the data generated.

<!-- expect: 10000 -->
![Terminal output for postgres-22 · Inspect estimated live tuples](screens/postgres-22.png)

## postgres-23 · Record a deterministic baseline

```bash
./sql shop -Atc 'SELECT count(*),sum(cents),max(id) FROM sale' | tee before
```

**Check** · Save count, sum and high-water ID.

<!-- expect: 10000\|50005000\|10000 -->
![Terminal output for postgres-23 · Record a deterministic baseline](screens/postgres-23.png)

## postgres-24 · Create a custom-format backup

```bash
docker exec "$LAB" pg_dump -U postgres -Fc shop > shop.dump
sha256sum shop.dump | tee manifest
```

**Check** · Capture the archive hash before moving it.

<!-- expect: shop.dump -->
![Terminal output for postgres-24 · Create a custom-format backup](screens/postgres-24.png)

## postgres-25 · Inventory the archive

```bash
docker exec -i "$LAB" pg_restore -l < shop.dump | grep 'TABLE DATA'
```

**Check** · Check the data entry before restore.

<!-- expect: sale -->
![Terminal output for postgres-25 · Inventory the archive](screens/postgres-25.png)

## postgres-26 · Create an independent restore target

```bash
./sql -c 'CREATE DATABASE drill'
```

**Check** · The source remains online.

<!-- expect: CREATE DATABASE -->
![Terminal output for postgres-26 · Create an independent restore target](screens/postgres-26.png)

## postgres-27 · Restore atomically

```bash
sha256sum -c manifest
docker exec -i "$LAB" pg_restore -U postgres --single-transaction -d drill < shop.dump && echo restored
```

**Check** · The analyst role already exists in this cluster.

<!-- expect: restored -->
![Terminal output for postgres-27 · Restore atomically](screens/postgres-27.png)

## postgres-28 · Reconcile restored aggregates

```bash
./sql drill -Atc 'SELECT count(*),sum(cents),max(id) FROM sale' > after
diff -u before after && cat after
```

**Check** · Any difference blocks acceptance.

<!-- expect: 50005000 -->
![Terminal output for postgres-28 · Reconcile restored aggregates](screens/postgres-28.png)

## postgres-29 · Compare every row in order

```bash
for db in shop drill; do ./sql "$db" -Atc 'SELECT * FROM sale ORDER BY id' > "$db.rows"; done
cmp shop.rows drill.rows && sha256sum *.rows
```

**Check** · Both ordered row exports must match.

<!-- expect: drill.rows -->
![Terminal output for postgres-29 · Compare every row in order](screens/postgres-29.png)

## postgres-30 · Verify restored sequences and permissions

```bash
./sql drill -c "BEGIN; INSERT INTO sale(region,cents) VALUES ('east',1) RETURNING id; ROLLBACK; SET ROLE analyst; SELECT count(*) FROM sale"
```

**Check** · A fresh key exceeds 10000 and the analyst still reads 10000 rows. Rolled back inserts can consume sequence numbers.

<!-- expect: 1000[12] -->
![Terminal output for postgres-30 · Verify restored sequences and permissions](screens/postgres-30.png)

## Finish

```bash
docker rm -fv "$LAB"
```
