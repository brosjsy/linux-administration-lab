# 04 | Sber-inspired support queue exercise

**Ticket** | A retried help-desk request creates duplicate work. Demonstrate short-lived duplicate suppression using synthetic ticket IDs in Redis. The exercise handles no payments or customer data.

## 1. Start the server

```bash
python3 lab/databases/db_lab.py redis --pause
```

Open the printed Redis CLI command in another terminal. Finish within ten minutes because the snapshot preserves the ticket's expiry time. Restart the exercise with a fresh lab if that deadline passes.

## 2. Check the original and a second ticket

```text
GET lab:ticket:007
TTL lab:ticket:007
SET lab:ticket:008 queued NX EX 60
SET lab:ticket:008 duplicate NX EX 60
GET lab:ticket:008
TTL lab:ticket:008
INFO persistence
```

The first SET for 008 returns OK. The duplicate returns nil and the value remains queued. After one minute TTL should be -2 for 008, meaning the key no longer exists. A TTL of -1 would mean a key without expiry. Only 007 existed when the runner took the snapshot.

## 3. Prove recovery and state the limits

Type `quit`, then press Enter in the first terminal. The runner copies an RDB snapshot to a different container before startup. It checks the original value and positive remaining TTL on the recovered server. The first container is left untouched until cleanup.

**Pass** | Show the two SET outcomes, the TTL countdown and a restore result. Explain why an expired key, a lost recent write or a delayed retry can allow a second action. For durable work, propose a database uniqueness constraint and transaction around the business operation. [Redis SET](https://redis.io/docs/latest/commands/set/) · [Persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/).
