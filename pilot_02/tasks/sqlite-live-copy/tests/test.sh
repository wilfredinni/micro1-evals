#!/bin/sh
set -eu
mkdir -p /logs/verifier
python3 /tests/verify.py /app/answer/scenario.json /logs/verifier
