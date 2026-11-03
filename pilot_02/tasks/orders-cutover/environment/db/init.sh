#!/bin/sh
set -eu
psql -v ON_ERROR_STOP=1 -U postgres -d postgres <<'SQL'
CREATE ROLE orders_app LOGIN PASSWORD 'orders-lab';
CREATE ROLE reader LOGIN PASSWORD 'read-lab';
CREATE DATABASE orders OWNER orders_app;
SQL
psql -v ON_ERROR_STOP=1 -U postgres -d orders <<'SQL'
SET ROLE orders_app;
CREATE TABLE customers(id integer PRIMARY KEY, name text NOT NULL);
CREATE TABLE orders(id integer PRIMARY KEY, customer_id integer NOT NULL REFERENCES customers(id), amount integer NOT NULL CHECK (amount>=0), revision integer NOT NULL);
GRANT USAGE ON SCHEMA public TO reader;
GRANT SELECT ON customers, orders TO reader;
SQL
if [ "$SIDE" = source ]; then
    psql -v ON_ERROR_STOP=1 -U postgres -d orders <<'SQL'
INSERT INTO customers SELECT n,'Customer '||n FROM generate_series(1,64) n;
INSERT INTO orders SELECT n, (n-1)%64+1, n*13, 0 FROM generate_series(1,256) n;
SQL
fi
