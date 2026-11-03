#!/bin/sh
set -eu
answer_dir="${ANSWER_DIR:-/app/answer}"
mkdir -p "$answer_dir"
cat > "$answer_dir/scenario.json" <<'JSON'
[{"op":"start"},{"op":"write","key":"B","value":4812},{"op":"sync"},{"op":"switch"},{"op":"expect","key":"B","value":4812}]
JSON
