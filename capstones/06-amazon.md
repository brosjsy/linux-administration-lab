# 06 | Amazon-inspired order dispatch

**Ticket** | Warehouse staff need a reliable list of pending orders. Examine a two-column index, confirm that retrying dispatch cannot change a shipped order and recover the dataset from a dump.

## 1. Create the lab

```bash
python3 lab/databases/db_lab.py mysql --pause
```

Read [orders.sql](../lab/databases/orders.sql). Compare the two printed query plans from before and after index creation. With just three rows a full scan can be sensible. Do not infer a production speedup from these timings.

## 2. Inspect and retry

Open the printed MySQL command in a second terminal.

```sql
SHOW CREATE TABLE orders;
SHOW INDEX FROM orders;
EXPLAIN SELECT id FROM orders WHERE warehouse='S2' AND state='pending';
SELECT warehouse, SUM(units) FROM orders WHERE state='pending' GROUP BY warehouse;
START TRANSACTION;
UPDATE orders SET state='shipped' WHERE id=101 AND state='pending';
SELECT ROW_COUNT();
ROLLBACK;
SELECT id,state FROM orders ORDER BY id;
```

Order 101 is shipped already. The condition makes a repeated update affect zero rows. Warehouse S2 still has two pending units on order 102. Explain how the leading column of the index affects queries filtering only by state.

## 3. Recover

Type `exit` and press Enter in the first terminal. The runner loads a consistent InnoDB dump into a second database. It checks every order and verifies both columns of the dispatch index are present as index entries. Inspect the SQL and discuss how a larger, representative dataset could change the chosen plan.

**Pass** | Record the plans, the zero-row retry, the pending count and the restore result. Describe an alert you would add for old pending orders and which timestamp the schema would need.
