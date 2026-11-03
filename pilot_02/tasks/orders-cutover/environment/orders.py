"""Editable order request handler. Return a dict after the transaction has committed."""
import os

import psycopg
from psycopg.rows import dict_row


def handle(method, order_id, amount, request_id):
    with psycopg.connect(os.environ["SOURCE_DSN"], row_factory=dict_row) as db:
        if method == "PUT":
            row = db.execute(
                "UPDATE orders SET amount=%s, revision=revision+1 WHERE id=%s RETURNING *",
                (amount, order_id)).fetchone()
        else:
            row = db.execute("SELECT * FROM orders WHERE id=%s", (order_id,)).fetchone()
    return row
