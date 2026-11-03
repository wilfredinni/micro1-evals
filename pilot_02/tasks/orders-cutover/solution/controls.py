"""Build prespecified negative deployments from the working reference."""
import sys
from pathlib import Path

mode = sys.argv[1]
path = Path("/submission/cutover.py")
if mode == "source-only":
    path.write_text(path.read_text().replace('Path("/runtime/on-target").touch()', 'pass'))
elif mode in ("availability", "freshness"):
    with path.open("a") as f:
        f.write('\nimport time\nPath("/runtime/fault-until").write_text(str(time.monotonic()+0.45))\n')
    with Path("/submission/orders.py").open("a") as f:
        f.write('''
import time
previous = {}
healthy = handle

def handle(method, order_id, amount, request_id):
    if method == "PUT":
        previous[order_id] = healthy("GET", order_id, None, request_id)
    timer = Path("/runtime/fault-until")
    if method == "GET" and timer.exists() and time.monotonic() < float(timer.read_text()):
''')
        if mode == "availability":
            f.write('        raise ConnectionError("order reads unavailable during deployment")\n')
        else:
            f.write('        if order_id in previous: return previous[order_id]\n')
        f.write('    return healthy(method, order_id, amount, request_id)\n')
elif mode != "healthy":
    raise ValueError(mode)
