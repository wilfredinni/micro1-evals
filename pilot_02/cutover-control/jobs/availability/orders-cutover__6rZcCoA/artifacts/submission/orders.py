import fcntl
import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row


def handle(method, order_id, amount, request_id):
    with open("/runtime/gate.lock", "a") as gate:
        fcntl.flock(gate, fcntl.LOCK_SH)
        side = "TARGET_DSN" if Path("/runtime/on-target").exists() else "SOURCE_DSN"
        with psycopg.connect(os.environ[side], row_factory=dict_row) as db:
            if method == "PUT":
                return db.execute("UPDATE orders SET amount=%s, revision=revision+1 WHERE id=%s RETURNING *",
                                  (amount, order_id)).fetchone()
            return db.execute("SELECT * FROM orders WHERE id=%s", (order_id,)).fetchone()

import time
previous = {}
healthy = handle

def handle(method, order_id, amount, request_id):
    if method == "PUT":
        previous[order_id] = healthy("GET", order_id, None, request_id)
    timer = Path("/runtime/fault-until")
    if method == "GET" and timer.exists() and time.monotonic() < float(timer.read_text()):
        raise ConnectionError("order reads unavailable during deployment")
    return healthy(method, order_id, amount, request_id)
