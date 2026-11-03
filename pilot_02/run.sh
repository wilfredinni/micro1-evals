#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if test -e pilot_02/runs/sqlite-001; then
    echo "Run sqlite-001 already exists." >&2
    exit 1
fi
(cd pilot_02 && shasum -a 256 -c evidence/frozen.sha256)
export PYTHONPATH="$PWD"
export HARBOR_TELEMETRY=0
exec harbor run --path pilot_02/task --env docker --no-force-build \
    --agent pilot_02.codex_agent:SQLiteCodex --model openai/gpt-6-astra \
    --jobs-dir pilot_02/runs --job-name sqlite-001 --n-attempts 1 --max-retries 0 --n-concurrent 1
