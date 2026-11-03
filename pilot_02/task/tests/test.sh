#!/bin/sh
set -eu
python /tests/verify.py /work/submission.sql /work /logs/verifier
