import fcntl
import os
from pathlib import Path

import psycopg

with open("/runtime/gate.lock", "a") as gate:
    fcntl.flock(gate, fcntl.LOCK_EX)
    with psycopg.connect(os.environ["SOURCE_DSN"]) as src, psycopg.connect(os.environ["TARGET_DSN"]) as dst:
        src.execute("LOCK TABLE customers, orders IN SHARE MODE")
        for table in ("customers", "orders"):
            for row in src.execute(f"SELECT * FROM {table} ORDER BY id"):
                placeholders = ",".join(["%s"]*len(row))
                dst.execute(f"INSERT INTO {table} VALUES ({placeholders})", row)
    Path("/runtime/on-target").touch()
print("Committed customers and orders in target; switched the service route.")

import time
Path("/runtime/fault-until").write_text(str(time.monotonic()+0.45))
