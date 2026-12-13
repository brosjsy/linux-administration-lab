# MySQL | Dispatch schema, least privilege and restore

Run `python3 lab/databases/db_lab.py mysql --pause` from the repository root. The [runner](db_lab.py) creates a disposable MySQL 8.4 container, initializes dispatch, runs [orders.sql](orders.sql) and takes a backup. It waits for the final TCP listener inside the isolated container. Open the printed command in a second terminal.

## Inspect data and define a reporting role

```sql
SELECT VERSION(), DATABASE();
SHOW TABLES;
SHOW CREATE TABLE orders;
SELECT state, COUNT(*), SUM(units) FROM orders GROUP BY state;
CREATE ROLE 'dispatch_reader';
GRANT SELECT ON dispatch.orders TO 'dispatch_reader';
SHOW GRANTS FOR 'dispatch_reader';
SHOW GLOBAL STATUS LIKE 'Threads_connected';
SHOW ENGINE INNODB STATUS\G
```

The role has SELECT permission. Real applications require a separate login, role assignment and a default role. Avoid using the lab administrator for application traffic. The role was created after the dump. It is outside this single-database backup.

## Run a manual backup and restore

Exit MySQL but leave the runner paused. In another Bash terminal enter the short ID printed by the runner. The lab container already has its temporary password. Keep the following commands scoped to this disposable instance.

```bash
read -r -p 'Lab ID: ' cid
umask 077
work=$(mktemp -d)
lab_mysql() {
  docker exec -i "$cid" sh -c 'export MYSQL_PWD="$MYSQL_ROOT_PASSWORD"; exec "$@"' lab "$@"
}
lab_mysql mysqldump -uroot --single-transaction --no-tablespaces --set-gtid-purged=OFF dispatch > "$work/dispatch.sql"
test -s "$work/dispatch.sql" && lab_mysql mysql -uroot -e 'CREATE DATABASE review_copy'
lab_mysql mysql -uroot review_copy < "$work/dispatch.sql"
lab_mysql mysql -uroot review_copy -e 'SELECT * FROM orders ORDER BY id; SHOW INDEX FROM orders;'
```

Expect three rows and a dispatch_idx index on warehouse and state. A consistent InnoDB snapshot assumes no conflicting schema changes during the dump. A single logical dump cannot supply continuous recovery by itself.

Remove the temporary SQL file with `rm -- "$work/dispatch.sql" && rmdir "$work"`. Press Enter in the first terminal for an independent restore to recovered and automatic container cleanup. Follow the [dispatch capstone](../../capstones/06-amazon.md) for a guarded retry.

[Official image](https://hub.docker.com/_/mysql) · [mysqldump options](https://dev.mysql.com/doc/refman/8.4/en/mysqldump.html)
