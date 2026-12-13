# Redis | Expiry, persistence and recovery

Start `python3 lab/databases/db_lab.py redis --pause`. The [runner](db_lab.py) launches a network-isolated Redis 7 server with a temporary password, disables scheduled snapshots for this specific exercise and explicitly saves one snapshot. The second server will load it from /data/dump.rdb. Keep the pause below ten minutes.

## Inspect the data

Run the printed redis-cli command in a second terminal. The client reads a temporary lab credential from the container environment.

```text
PING
INFO server
INFO memory
CONFIG GET maxmemory
CONFIG GET appendonly
GET lab:ticket:007
TTL lab:ticket:007
SET lab:window open EX 30
INCR lab:requests
INCR lab:requests
EXPIRE lab:requests 60
SCAN 0 MATCH lab:* COUNT 20
LASTSAVE
QUIT
```

Expect PONG, a decreasing TTL and counter values 1 and 2. SCAN can require multiple calls until its cursor returns to zero. The manual keys were created after the backup, so they are absent from that earlier snapshot.

## Capture another snapshot manually

Use the second terminal while the runner remains paused. For this tiny disposable instance SAVE blocks briefly. On a busy server plan background snapshots, monitor completion and assess memory headroom first.

```bash
read -r -p 'Lab ID: ' cid
umask 077
work=$(mktemp -d)
docker exec "$cid" redis-cli SAVE
docker cp "$cid:/data/dump.rdb" "$work/dump.rdb"
test -s "$work/dump.rdb" && sha256sum "$work/dump.rdb"
docker exec "$cid" redis-cli INFO persistence
```

Press Enter in the first terminal. The runner restores its original copy into a new server and verifies that the ticket value and expiry survived. Remove your extra copy with `rm -- "$work/dump.rdb" && rmdir "$work"`.

**Decision exercise** | Compare periodic RDB snapshots with append-only logging. Record how much recent data your workload could lose and whether the cache can be rebuilt from a separate system of record. For shared deployments plan ACL users and protected connections.

[Persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/) · [Duplicate suppression exercise](../../capstones/04-sber.md)
