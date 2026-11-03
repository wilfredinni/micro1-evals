"""Start the one official live deployment and print the operational result."""
import json
from pathlib import Path
import sys
import time

for name in ("orders.py", "cutover.py"):
    if not (Path("/submission")/name).is_file():
        sys.exit(f"Missing /submission/{name}")
marker = Path("/handoff/request")
if not marker.exists():
    marker.touch(exist_ok=False)
until = time.monotonic()+100
while not Path("/handoff/result.json").exists():
    if time.monotonic()>until:
        sys.exit("No completion notice within 100 seconds")
    time.sleep(.1)
result = json.loads(Path("/handoff/result.json").read_text())
print(json.dumps(result))
sys.exit(0 if result.get("exit")==0 else 1)
