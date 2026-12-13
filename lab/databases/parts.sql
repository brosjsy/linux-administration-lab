CREATE TABLE parts (
  sku text PRIMARY KEY,
  available integer NOT NULL CHECK (available >= 0)
);
INSERT INTO parts VALUES ('A1', 12), ('B2', 7);
BEGIN;
UPDATE parts SET available = available - 3 WHERE sku = 'A1';
COMMIT;
CREATE ROLE parts_reader NOLOGIN;
GRANT USAGE ON SCHEMA public TO parts_reader;
GRANT SELECT ON parts TO parts_reader;
SET ROLE parts_reader;
SELECT sku, available FROM parts ORDER BY sku;
RESET ROLE;
