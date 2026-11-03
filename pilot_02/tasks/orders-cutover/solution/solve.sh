#!/bin/sh
set -eu
cp /solution/orders.py /solution/cutover.py /submission/
python /solution/controls.py "${ORDERS_TEST_CONTROL:-healthy}"
python /app/deploy.py
