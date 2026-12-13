# SQLite | A file-based service inventory

Use a fresh private directory and the SQLite CLI from [setup](README.md). Python's built-in sqlite3 module also works for the [automated review](sqlite_audit.py).

```bash
umask 077
work=$(mktemp -d)
(
cd "$work" || exit 1
sqlite3 -bail services.db <<'SQL'
PRAGMA foreign_keys=ON;
CREATE TABLE owners(id INTEGER PRIMARY KEY, team TEXT UNIQUE NOT NULL);
CREATE TABLE services(name TEXT PRIMARY KEY, owner INTEGER NOT NULL REFERENCES owners(id));
INSERT INTO owners VALUES(1,'ops');
INSERT INTO services VALUES('web',1),('dns',1);
CREATE INDEX services_owner ON services(owner);
BEGIN;
DELETE FROM services WHERE name='web';
ROLLBACK;
SELECT name,team FROM services JOIN owners ON owner=id ORDER BY name;
.backup verified.db
SQL
sqlite3 -readonly verified.db 'PRAGMA integrity_check; PRAGMA foreign_key_check;'
sqlite3 -readonly verified.db 'SELECT name FROM services ORDER BY name;'
)
echo "$work"
python3 lab/databases/sqlite_audit.py
```

Expect dns and web to survive rollback, integrity_check to return ok and foreign_key_check to produce no rows. SQLite access depends on filesystem permissions. Keep the parent directory private and enable foreign keys on each connection. Use the backup API for live databases rather than relying on a copy of the main file during writes.

Remove only the two lab files after recording the results.

```bash
rm -- "$work/services.db" "$work/verified.db" && rmdir "$work"
```

[SQLite shell](https://www.sqlite.org/cli.html) · [Python backup API](https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.backup)
