# 27. Prove a PostgreSQL backup can be restored

[20 workplace tasks with solutions and screenshots](../workplace/cases/27.md) · [All 620 tasks](../workplace/README.md)

**Ticket** | Before a schema change, demonstrate that the inventory database can be recovered. The [restore drill](../lab/ops/restore.sh) creates an isolated PostgreSQL 17 container with synthetic rows, no published ports and no connection to an existing database.

From the repository root on a lab Docker host with Bash, Python 3 and diff installed, run

```bash
bash lab/ops/restore.sh
```

The script generates a temporary password, waits for initialization, creates two inventory rows and writes a custom-format dump to a private temporary directory. It checks the archive list, restores into a separate database in one transaction, verifies both rows against known values and compares ordered exports. It cleans up the container, anonymous volume and temporary files on exit.

| Step | Evidence | What it establishes |
|---|---|---|
| `pg_isready` | Server accepts connections | Startup has finished |
| `pg_dump -Fc` and `pg_restore --list` | Table data entry | The archive can be read |
| `pg_restore --exit-on-error` | Successful transaction | Schema and data loaded |
| `diff -u` | No differences and exit 0 | The expected rows survived |

**Failure exercise** | In a temporary copy of the script, change only `web01` in the expected output to `web02`. Run it and explain why the comparison fails even though the restore completes. Remove the copy when finished.

**Interview evidence** | Record the elapsed restore and verification time. Describe how it differs from full outage duration. A daily successful dump can still leave nearly a day of new data at risk. For a smaller recovery point objective, investigate base backups and WAL archiving. A single database dump excludes cluster-wide roles. Restore only trusted archives in an isolated environment.

[PostgreSQL SQL dumps](https://www.postgresql.org/docs/17/backup-dump.html) · [Continuous archiving](https://www.postgresql.org/docs/17/continuous-archiving.html)
