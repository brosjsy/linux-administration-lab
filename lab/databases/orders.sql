CREATE TABLE orders (
  id INT PRIMARY KEY,
  warehouse VARCHAR(8) NOT NULL,
  state VARCHAR(12) NOT NULL,
  units INT NOT NULL CHECK (units > 0)
) ENGINE=InnoDB;
INSERT INTO orders VALUES
  (101,'N1','pending',3),(102,'S2','pending',2),(103,'N1','shipped',5);
EXPLAIN SELECT id FROM orders WHERE warehouse='N1' AND state='pending';
CREATE INDEX dispatch_idx ON orders(warehouse, state);
EXPLAIN SELECT id FROM orders WHERE warehouse='N1' AND state='pending';
START TRANSACTION;
UPDATE orders SET state='shipped' WHERE id=101 AND state='pending';
SELECT ROW_COUNT() AS dispatched;
COMMIT;
SELECT warehouse, SUM(units) AS pending_units
FROM orders WHERE state='pending' GROUP BY warehouse;
