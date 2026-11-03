#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
name="${1:?missing job name}"
kind="${2:-healthy}"
control=pilot_02/cutover-control
test ! -e "$control/jobs/$name" || { echo "Job already exists: $name" >&2; exit 1; }
export PYTHONPATH="$PWD" HARBOR_TELEMETRY=0
ORDERS_LAB_ADMIN_SECRET=$(python3 -c 'import secrets; print(secrets.token_hex(24))')
export ORDERS_LAB_ADMIN_SECRET
if [ "$kind" = astra ]; then
    test "$name" = astra-001
    shasum -a 256 -c "$control/evidence/frozen.sha256"
    while read -r image expected; do
        test "$(docker image inspect "$image" --format '{{.Id}}')" = "$expected"
    done < "$control/evidence/image-ids.txt"
    set -- -a pilot_02.cutover-control.harness:OrdersAgent -m openai/gpt-6-astra
else
    set -- -a oracle --ae "ORDERS_TEST_CONTROL=$kind"
fi
exec harbor run -p pilot_02/tasks/orders-cutover --env docker --no-force-build \
    --verifier pilot_02.cutover-control.harness:LiveVerifier "$@" \
    --jobs-dir "$control/jobs" --job-name "$name" -k 1 -n 1 -r 0
