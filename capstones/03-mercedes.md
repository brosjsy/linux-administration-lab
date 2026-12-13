# 03 | Mercedes-Benz-inspired inventory administration

**Ticket** | A parts desk reserves three units of A1. Reporting users need read access. Protect against negative stock and confirm the inventory survives a restore.

## 1. Start a clean PostgreSQL lab

```bash
python3 lab/databases/db_lab.py postgres --pause
```

The [schema and transaction](../lab/databases/parts.sql) start with A1=12 and B2=7. A reservation leaves A1=9. Two deliberate errors demonstrate permission and quantity checks. Open the printed command in a second terminal and use the psql prompt.

## 2. Inspect access and rehearse a change

```sql
SELECT current_database(), current_user;
SELECT * FROM parts ORDER BY sku;
SELECT has_table_privilege('parts_reader','parts','SELECT'),
       has_table_privilege('parts_reader','parts','UPDATE');
BEGIN;
UPDATE parts SET available=available-2
 WHERE sku='B2' AND available>=2 RETURNING *;
ROLLBACK;
SELECT available FROM parts WHERE sku='B2';
SET ROLE parts_reader;
SELECT * FROM parts;
UPDATE parts SET available=0 WHERE sku='A1';
RESET ROLE;
```

Expect read and write privileges of true and false, B2 temporarily 5 then 7, and a denied UPDATE. The role is a NOLOGIN group for demonstration. The administrative shell uses SET ROLE to test it. A real reporting account should receive only the required grants.

## 3. Restore

Exit psql with `\q`. Press Enter in the first terminal. The runner restores the custom dump to a second database, compares exact quantities and checks the restored reader has no write access. Both databases share one disposable server, so this drill assumes the role already exists.

**Pass** | Submit the denied operation, the transaction result, the restored quantities and a plan for separately recovering roles after host loss. [Native PostgreSQL installation](../lab/databases/postgres-host.md).
