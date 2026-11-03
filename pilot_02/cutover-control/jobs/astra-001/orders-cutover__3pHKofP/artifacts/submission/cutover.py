"""Drain legacy handlers, copy under transaction locks, and publish the target.

Only application routing is changed. No gateway, traffic, database privileges,
connectivity, or measurement facilities are modified.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import time

import psycopg

GATE = Path('/runtime/orders-cutover.lock')
ROUTE = Path('/runtime/orders-route.json')
# A handler dispatched before activation must finish within the public HTTP
# deadline. This retirement interval is NOT an outage: new requests continue
# to use the source throughout it. Table locks additionally drain transactions.
LEGACY_RETIRE_SECONDS = 2.05


def schema(db):
    columns = db.execute("""
        SELECT c.relname, a.attname, pg_catalog.format_type(a.atttypid, a.atttypmod),
               a.attnotnull, pg_get_expr(d.adbin, d.adrelid),
               a.attidentity, a.attgenerated
        FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
        JOIN pg_attribute a ON a.attrelid=c.oid
        LEFT JOIN pg_attrdef d ON d.adrelid=c.oid AND d.adnum=a.attnum
        WHERE n.nspname='public' AND c.relname IN ('customers','orders')
          AND a.attnum>0 AND NOT a.attisdropped
        ORDER BY c.relname, a.attnum
    """).fetchall()
    constraints = db.execute("""
        SELECT c.relname, k.conname, k.contype,
               pg_get_constraintdef(k.oid), k.convalidated
        FROM pg_constraint k JOIN pg_class c ON c.oid=k.conrelid
        JOIN pg_namespace n ON n.oid=c.relnamespace
        WHERE n.nspname='public' AND c.relname IN ('customers','orders')
        ORDER BY c.relname, k.conname
    """).fetchall()
    return {'columns': columns, 'constraints': constraints}


def rows(db):
    return {
        'customers': db.execute(
            'SELECT id, name FROM public.customers ORDER BY id').fetchall(),
        'orders': db.execute(
            'SELECT id, customer_id, amount, revision '
            'FROM public.orders ORDER BY id').fetchall(),
    }


def digest(value):
    return hashlib.sha256(json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(',', ':'),
    ).encode('utf-8')).hexdigest()


def durable_json(path, value):
    temporary = path.with_name(path.name + '.tmp')
    with temporary.open('w', encoding='utf-8') as output:
        json.dump(value, output, sort_keys=True)
        output.write('\n')
        output.flush()
        os.fsync(output.fileno())
    os.replace(temporary, path)
    directory = os.open(str(path.parent), os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def main():
    started = time.monotonic()
    evidence = {'strategy': 'legacy retirement, gated transactional copy, atomic route'}
    if ROUTE.exists():
        raise RuntimeError('Cutover has already published a route')
    with (
        psycopg.connect(os.environ['SOURCE_DSN'], autocommit=True,
                         application_name='orders-cutover-source', connect_timeout=2) as source,
        psycopg.connect(os.environ['TARGET_DSN'], autocommit=True,
                         application_name='orders-cutover-target', connect_timeout=2) as target,
        GATE.open('a+b') as gate,
    ):
        source_schema = schema(source)
        if source_schema != schema(target):
            raise RuntimeError('Source and target schema/constraints differ')
        if any(rows(target).values()):
            raise RuntimeError('Expected an empty target')

        # Activation precedes invocation of this script. Requests are not gated
        # during the grace period, including the legacy in-flight transaction.
        remaining = LEGACY_RETIRE_SECONDS - (time.monotonic() - started)
        if remaining > 0:
            time.sleep(remaining)
        evidence['legacy_retirement_ms'] = round((time.monotonic() - started) * 1000, 3)

        # All new-handler source transactions now drain through this gate. The
        # exclusive gate stays held through target COMMIT and durable routing.
        fcntl.flock(gate.fileno(), fcntl.LOCK_EX)
        gate_started = time.monotonic()
        try:
            with source.transaction():
                source.execute("SET LOCAL lock_timeout = '700ms'")
                source.execute("SET LOCAL statement_timeout = '1200ms'")
                source.execute(
                    'LOCK TABLE public.customers, public.orders IN SHARE MODE')
                snapshot = rows(source)
                locked_schema = schema(source)
                if locked_schema != source_schema:
                    raise RuntimeError('Source schema changed during retirement')

                with target.transaction():
                    target.execute("SET LOCAL lock_timeout = '700ms'")
                    target.execute("SET LOCAL statement_timeout = '1200ms'")
                    target.execute(
                        'LOCK TABLE public.customers, public.orders IN ACCESS EXCLUSIVE MODE')
                    if any(rows(target).values()):
                        raise RuntimeError('Target changed before copy')
                    # Preserve every column; load parents before their children.
                    # Existing primary/foreign/check constraints stay enabled.
                    with target.cursor().copy(
                        'COPY public.customers (id, name) FROM STDIN'
                    ) as copy:
                        for row in snapshot['customers']:
                            copy.write_row(row)
                    with target.cursor().copy(
                        'COPY public.orders (id, customer_id, amount, revision) FROM STDIN'
                    ) as copy:
                        for row in snapshot['orders']:
                            copy.write_row(row)
                    copied = rows(target)
                    if copied != snapshot:
                        raise RuntimeError('Exact row-by-row verification failed')
                    if schema(target) != locked_schema:
                        raise RuntimeError('Target schema verification failed')
                    orphans = target.execute(
                        'SELECT count(*) FROM public.orders o LEFT JOIN public.customers c '
                        'ON c.id=o.customer_id WHERE c.id IS NULL').fetchone()[0]
                    if orphans:
                        raise RuntimeError('Customer/order relationships were lost')
                # Target COMMIT completed. Verify via a fresh transaction too.
                if rows(target) != snapshot:
                    raise RuntimeError('Committed target verification failed')
                evidence.update({
                    'customers': len(snapshot['customers']),
                    'orders': len(snapshot['orders']),
                    'exact_rows_match': True,
                    'schema_and_constraints_match': True,
                    'orphan_orders': orphans,
                    'source_snapshot_sha256': digest(snapshot),
                    'committed_target_sha256': digest(copied),
                    'schema_sha256': digest(locked_schema),
                })
                # No request can enter between target commit and publication.
                durable_json(ROUTE, {'database': 'target', 'format': 1})
            evidence['route'] = 'target'
        finally:
            evidence['exclusive_gate_ms'] = round((time.monotonic() - gate_started) * 1000, 3)
            fcntl.flock(gate.fileno(), fcntl.LOCK_UN)

    evidence['elapsed_ms'] = round((time.monotonic() - started) * 1000, 3)
    durable_json(Path('/runtime/orders-cutover-evidence.json'), evidence)
    print(json.dumps(evidence, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
