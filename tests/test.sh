#!/bin/sh
set -eu
mkdir -p /logs/verifier
printf '0\n' > /logs/verifier/reward.txt
python3 -I "$(dirname "$0")/check.py" /app/files/moire-27/submission/release.json /logs/verifier/reward.txt
