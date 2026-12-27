#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 -m unittest -v test_analysis
python3 run.py
python3 interaction.py
python3 minimum.py
python3 verify.py
python3 timing.py --verify
python3 timing.py
