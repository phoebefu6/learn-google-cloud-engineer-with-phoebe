DROP TABLE IF EXISTS stock;
CREATE TABLE stock (part text PRIMARY KEY, quantity integer NOT NULL, arrives_in_days integer);
INSERT INTO stock VALUES ('PW-100', 42, 1), ('PW-200', 7, 1), ('PW-300', 0, NULL), ('PW-400', 15, 2);
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'stock_reader') THEN CREATE ROLE stock_reader; END IF;
END $$;
GRANT SELECT ON stock TO stock_reader;
