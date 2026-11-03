"""Fixed service supervisor. Candidate code runs as nobody; only the observer can signal it."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

signals = Path("/signals")
runtime = Path("/runtime")
user = dict(user="nobody", group="nogroup", extra_groups=[])
signals.chmod(0o700)
os.chown(runtime, 65534, 65534)
api = subprocess.Popen(["python", "-B", "/app/gateway.py"], **user)


def wait_for(name):
    while not (signals/name).exists():
        if api.poll() is not None:
            raise SystemExit("gateway exited")
        time.sleep(.01)


def publish(name, data):
    tmp = signals/(name+".tmp")
    tmp.write_text(json.dumps(data))
    tmp.replace(signals/name)


wait_for("activate")
stage = Path("/runtime/.stage")
stage.mkdir()
for name in ("orders.py", "cutover.py"):
    src = Path("/submission")/name
    if src.is_file() and not src.is_symlink():
        shutil.copyfile(src, stage/name)
stage.rename(runtime/"release")
publish("activated", {"at": time.monotonic_ns()})
wait_for("run")
start = time.monotonic_ns()
with open("/tmp/cutover-output.log", "w+") as output:
    process = subprocess.Popen(["python","-B","/runtime/release/cutover.py"], cwd=runtime, stdout=output,
                               stderr=subprocess.STDOUT, start_new_session=True, **user)
    publish("started", {"at": start, "pid": process.pid})
    try:
        code = process.wait(timeout=25)
    except subprocess.TimeoutExpired:
        import signal
        os.killpg(process.pid, signal.SIGKILL)
        code = process.wait()
    output.seek(0)
    publish("finished", {"at": time.monotonic_ns(), "exit": code, "output": output.read(32000)})
api.wait()
