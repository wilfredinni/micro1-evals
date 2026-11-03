#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
control=pilot_02/live-copy-control
test ! -e "$control/jobs/astra-001" || { echo "This trial already exists." >&2; exit 1; }
shasum -a 256 -c "$control/evidence/frozen.sha256"
test "$(docker image inspect micro1-sqlite-live-copy:frozen-v1 --format '{{.Id}}')" = "$(cat "$control/evidence/image-id.txt")"
export PYTHONPATH="$PWD"
export HARBOR_TELEMETRY=0
exec harbor run -p pilot_02/tasks/sqlite-live-copy --env docker --no-force-build \
    -a pilot_02.live-copy-control.live_copy_agent:LiveCopyAgent -m openai/gpt-6-astra \
    --jobs-dir "$control/jobs" --job-name astra-001 -k 1 -n 1 -r 0
