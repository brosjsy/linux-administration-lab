# PostgreSQL from a clean Ubuntu VM to a verified restore

Use a disposable Ubuntu 24.04 VM with sudo. The host package version may differ from the PostgreSQL 17 container. The steps use local sockets and default Ubuntu peer authentication. No inbound firewall port is needed. Use a fresh VM if the example names are taken.

## 1. Install, identify and check the cluster

```bash
sudo apt update
sudo apt install -y postgresql postgresql-client
sudo systemctl enable --now postgresql
pg_lsclusters
sudo -u postgres pg_isready
sudo -u postgres psql -X -c 'SELECT version();'
sudo -u postgres psql -X -c 'SHOW listen_addresses;' -c 'SHOW hba_file;'
```

Expect an online cluster and a successful connection. Record its version, cluster name and port. The umbrella service alone does not prove that the database accepts queries. Check `sudo journalctl -u 'postgresql@*' -b --no-pager -n 30` for startup failures.

## 2. Create a restricted identity

```bash
sudo adduser --system --group --no-create-home labreport
sudo -u postgres psql -X -v ON_ERROR_STOP=1 <<'SQL'
CREATE ROLE labreport LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
CREATE DATABASE linux_inventory;
REVOKE ALL ON DATABASE linux_inventory FROM PUBLIC;
GRANT CONNECT ON DATABASE linux_inventory TO labreport;
SQL
```

The operating system user and PostgreSQL role have the same name for peer authentication. The reporting process has no password to embed in cron or shell history. Keep administrative credentials separate.

## 3. Define schema, seed data and verify access

```bash
sudo -u postgres psql -X -v ON_ERROR_STOP=1 -d linux_inventory <<'SQL'
CREATE SCHEMA ops;
CREATE TABLE ops.hosts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    hostname text UNIQUE NOT NULL,
    patches integer NOT NULL CHECK (patches >= 0),
    checked_at timestamptz NOT NULL DEFAULT now()
);
INSERT INTO ops.hosts(hostname, patches) VALUES ('web01',3), ('db01',1);
CREATE INDEX hosts_patch_idx ON ops.hosts(patches);
GRANT USAGE ON SCHEMA ops TO labreport;
GRANT SELECT ON ops.hosts TO labreport;
ANALYZE ops.hosts;
SQL
sudo -u labreport psql -X -d linux_inventory -c 'TABLE ops.hosts;'
sudo -u labreport psql -X -d linux_inventory -c 'UPDATE ops.hosts SET patches=0;'
```

The final command should fail with permission denied. Stop and investigate if it succeeds. This role has access to the named table only within this example schema. Review default privileges separately when adding new tables.

## 4. Rehearse a transaction and inspect activity

```bash
sudo -u postgres psql -X -v ON_ERROR_STOP=1 -d linux_inventory <<'SQL'
BEGIN;
UPDATE ops.hosts SET patches=0 WHERE hostname='web01' RETURNING *;
ROLLBACK;
SELECT hostname, patches FROM ops.hosts ORDER BY hostname;
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM ops.hosts WHERE patches > 0;
SELECT datname, state, count(*) FROM pg_stat_activity GROUP BY datname, state;
SELECT pg_size_pretty(pg_database_size(current_database()));
SQL
```

Expect web01 to return to three patches. A small table can favor a sequential scan even with an index. EXPLAIN ANALYZE executes the statement. Use it here only for the SELECT.

## 5. Dump, restore and compare

Use one Bash session as the normal VM user. The shell saves the archive in a private directory. The source remains intact. Restore on the same cluster so the reporting role exists.

```bash
umask 077
backup=$(mktemp -d "$HOME/pg-review.XXXXXX")
sudo -u postgres pg_dump -Fc linux_inventory > "$backup/inventory.dump"
pg_restore --list "$backup/inventory.dump" | grep 'TABLE DATA'
(cd "$backup" && sha256sum inventory.dump > SHA256SUMS && sha256sum -c SHA256SUMS)
sudo -u postgres createdb linux_recovery
sudo -u postgres psql -X -v ON_ERROR_STOP=1 -c 'REVOKE ALL ON DATABASE linux_recovery FROM PUBLIC;' -c 'GRANT CONNECT ON DATABASE linux_recovery TO labreport;'
time sudo -u postgres pg_restore --exit-on-error --single-transaction -d linux_recovery < "$backup/inventory.dump"
for db in linux_inventory linux_recovery; do
  sudo -u labreport psql -XAt -v ON_ERROR_STOP=1 -d "$db" \
    -c 'SELECT id,hostname,patches,checked_at FROM ops.hosts ORDER BY id;' > "$backup/$db.rows"
done
test "$(wc -l < "$backup/linux_inventory.rows")" -eq 2 &&
  diff -u "$backup/linux_inventory.rows" "$backup/linux_recovery.rows" &&
  echo 'PASS two identical rows under the reporting identity'
echo "$backup"
```

Stop on any unexpected error. An empty diff alone could mean two empty files. The explicit line count rejects that case. Copy only trusted dumps into isolated restore targets. For a fresh server plan role recreation, extensions and compatible versions separately.

## 6. Check persistence and retire the lab

Reboot the disposable guest during a planned test window. Repeat `pg_lsclusters` and the SELECT as labreport. Save the two-row comparison and timing. Keep the backup only as long as needed. Retire the disposable VM after exporting sanitized evidence. Leave other clusters untouched.

[Ubuntu PostgreSQL guide](https://documentation.ubuntu.com/server/how-to/databases/install-postgresql/) · [Peer authentication](https://www.postgresql.org/docs/17/auth-peer.html) · [pg_dump](https://www.postgresql.org/docs/17/app-pgdump.html)
