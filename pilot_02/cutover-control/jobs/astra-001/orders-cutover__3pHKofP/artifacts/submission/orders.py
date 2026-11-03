"""Live order handler with a process-independent, transaction-scoped routing gate."""
import fcntl
import json
import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

GATE = Path('/runtime/orders-cutover.lock')
ROUTE = Path('/runtime/orders-route.json')


def handle(method, order_id, amount, request_id):
    # Each thread opens its OWN file description: flock then coordinates threads
    # as well as the separate cutover process. Never unlink/replace this inode.
    with GATE.open('a+b') as gate:
        fcntl.flock(gate.fileno(), fcntl.LOCK_SH)
        try:
            try:
                destination = json.loads(ROUTE.read_text())['database']
            except FileNotFoundError:
                destination = 'source'
            if destination not in ('source', 'target'):
                raise RuntimeError('Invalid durable database route')
            # No cached routing and no fallback to the old database. In
            # particular, target-mode requests never contact the source.
            with psycopg.connect(
                os.environ[destination.upper() + '_DSN'],
                row_factory=dict_row,
                application_name='orders-live-handler',
                connect_timeout=1,
            ) as db:
                if method == 'PUT':
                    row = db.execute(
                        'UPDATE public.orders SET amount=%s, revision=revision+1 '
                        'WHERE id=%s RETURNING id, customer_id, amount, revision',
                        (amount, order_id),
                    ).fetchone()
                else:
                    row = db.execute(
                        'SELECT id, customer_id, amount, revision '
                        'FROM public.orders WHERE id=%s', (order_id,),
                    ).fetchone()
            # The transaction has committed BEFORE the gate is released and
            # BEFORE the gateway can acknowledge a PUT.
            return row
        finally:
            fcntl.flock(gate.fileno(), fcntl.LOCK_UN)
