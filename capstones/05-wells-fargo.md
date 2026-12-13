# 05 | Wells Fargo-inspired access review

**Ticket** | Compare a fictional reporting system's approved permissions with a Linux application export. Preserve the original evidence and send discrepancies for review. No live accounts are involved.

## 1. Run the evidence check

```bash
python3 lab/databases/sqlite_audit.py
```

Read the [source](../lab/databases/sqlite_audit.py). It uses bound SQL parameters, a temporary database, a SQLite backup and a read-only reopen. It rehearses a correction with rollback.

## 2. Reproduce the comparison in SQLite

With the SQLite command line installed, run `sqlite3 :memory:` and paste

```sql
CREATE TABLE approved(account TEXT PRIMARY KEY, role TEXT);
CREATE TABLE actual(account TEXT PRIMARY KEY, role TEXT);
INSERT INTO approved VALUES ('acct01','reports'),('acct02','archive');
INSERT INTO actual VALUES ('acct01','reports'),('acct02','reports'),('acct03','archive');
SELECT * FROM actual EXCEPT SELECT * FROM approved;
SELECT * FROM approved EXCEPT SELECT * FROM actual;
BEGIN;
UPDATE actual SET role='archive' WHERE account='acct02';
SELECT * FROM actual EXCEPT SELECT * FROM approved;
ROLLBACK;
PRAGMA integrity_check;
```

The first difference finds acct02 with the wrong role and acct03 without approval. The reverse difference finds the missing archive role for acct02. The rehearsal leaves one unexpected grant, then rollback restores the original two. Run both comparisons again and exit with `.quit`.

## 3. Write the escalation

Record the three differences without counting them as three separate people. Explain why acct03 needs owner review and why an empty integrity check result would be unexpected. The integrity check should return `ok`. A structurally healthy database can still contain incorrect access.

**Pass** | Provide the two query results, the rollback evidence and a short review request. A suggested correction must remain separate from approval to change access.
