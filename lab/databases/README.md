# 31 | Set up and recover five types of database

[20 workplace tasks with solutions and screenshots](../../workplace/cases/31.md) · [All 620 tasks](../../workplace/README.md)

Start with SQLite if you have only Python. Use PostgreSQL to learn Linux service administration. Then compare a second SQL engine, a cache and a document store. All examples use synthetic data.

| Engine | First lesson | Run and inspect | Practice assignment |
|---|---|---|---|
| SQLite | Embedded database, backup API and consistency | [Local file walkthrough](sqlite.md) | [Access review](../../capstones/05-wells-fargo.md) |
| PostgreSQL | Native packages, systemd, permissions and restores | [Ubuntu host](postgres-host.md) · [Container SQL](parts.sql) | [Parts inventory](../../capstones/03-mercedes.md) |
| MySQL 8.4 | InnoDB, transactions and composite indexes | [SQL walkthrough](mysql.md) | [Dispatch](../../capstones/06-amazon.md) |
| Redis 7 | Expiring keys, duplicate handling and RDB recovery | [Persistence walkthrough](redis.md) | [Support queue](../../capstones/04-sber.md) |
| MongoDB 8.0 | Document collections, unique indexes and archives | [Document walkthrough](mongo.md) | Patch inventory |

## 1. Prepare a lab host

Use a fresh Ubuntu 24.04 VM or a Linux workstation. On Ubuntu install the basic tools below. If you already have this repository, start from its root and skip cloning.

```bash
sudo apt update
sudo apt install -y git python3 sqlite3 curl ca-certificates
git clone https://github.com/brosjsy/linux-administration-lab.git
cd linux-administration-lab
python3 --version
python3 -c 'import sqlite3; print(sqlite3.sqlite_version)'
df -h .
free -h
```

For the four container servers use an existing local Docker Engine or follow [Docker's Ubuntu instructions](https://docs.docker.com/engine/install/ubuntu/). On a clean Ubuntu VM with no other Docker packages, the Ubuntu archive packages are an alternative. Choose one package source.

```bash
sudo apt install -y docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo docker version
sudo docker compose version
```

The commands below assume an account with access to a local Docker Engine. If access requires sudo, use `sudo docker` for individual Docker commands or use [rootless Docker](https://docs.docker.com/engine/security/rootless/) for the runner. Do not make the socket world-writable. Review lab code before running it. Docker access is powerful. Avoid using a remote context, shared server or production host.

```bash
docker context show
docker info --format '{{.ServerVersion}}'
docker system df
```

## 2. Run the full lifecycle

```bash
python3 lab/databases/sqlite_audit.py
python3 lab/databases/db_lab.py postgres
python3 lab/databases/db_lab.py mysql
python3 lab/databases/db_lab.py redis
python3 lab/databases/db_lab.py mongo
```

Each command runs independently. The [server runner](db_lab.py) uses the official container image, a fresh random lab password and `--network none`. It downloads missing images, initializes the database, waits for readiness, loads data, exercises a change, backs up, restores and verifies. PostgreSQL and MySQL restore to another database on the same instance, MongoDB uses another namespace and Redis starts a separate server. SQLite reopens a separate file read-only.

Run `python3 lab/databases/db_lab.py postgres --pause` to inspect the prepared database. Replace `postgres` with another engine to practice there. Copy the printed command into a second terminal **on the same Docker host**. Exit the database client, then press Enter in the first terminal. The backup has already been taken at the pause. Use read-only queries or roll back practice changes.

The runner removes its own containers, anonymous volumes and temporary backup directory on normal exit or a handled failure. Images stay cached. For a permanent local backup, use the manual exercises below on synthetic lab data. The runner's files are disposable. A backup on the same disk cannot cover host loss.

## 3. Investigate before restarting

```bash
docker ps --format 'table {{.ID}}\t{{.Image}}\t{{.Status}}'
# In another shell during --pause, set cid to the printed lab ID.
read -r -p 'Lab container ID: ' cid
docker inspect --format '{{.State.Status}} exit={{.State.ExitCode}} oom={{.State.OOMKilled}}' "$cid"
docker stats --no-stream "$cid"
docker logs --tail 20 "$cid"
```

| Symptom | First check | Decision |
|---|---|---|
| No Docker connection | `docker context show`, `systemctl status docker` | Confirm the correct local engine and socket ownership |
| Pull or startup timeout | `docker system df`, host free space, registry access | Resolve capacity or connectivity before retrying |
| SQL permission denied | Connected role, schema grants, database | A denied reporting write is intentional in the parts lab |
| Restore mismatch | Archive scope, exit status, target name and row order | Preserve the source and restore into a fresh destination |
| Missing Redis key | `TTL`, snapshot time and elapsed time | Account for expiry during the pause |
| MongoDB exits early | Container logs and CPU requirements | Use a compatible host for the selected image |

## 4. Turn a lab into an operations plan

Before using these methods outside a lab, define who owns the service, which application identities need access, private network boundaries, TLS, secret storage, encrypted off-host backups, retention, alert recipients and a restore schedule. Measure restore duration against the recovery time objective and the age of recovered data against the recovery point objective. Treat a logical dump and a point-in-time recovery plan as different capabilities.

[Incident report](../../capstones/REPORT.md) · [Automation checks](../../.github/workflows/operations.yml) · [Previous module](../../docs/30-git-ci.md)
