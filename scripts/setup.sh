#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -x .venv/bin/python ]; then
  "${PYTHON:-python3}" -m venv .venv
fi
.venv/bin/python -m pip install -r requirements.lock.txt
.venv/bin/python scripts/download_data.py
if [ ! -f data/metadata/dataset_profile.json ]; then
  .venv/bin/python scripts/prepare_data.py
fi
.venv/bin/python scripts/train_models.py
.venv/bin/python scripts/evaluate_models.py
if [ ! -f experiments/backtesting.json ]; then
  .venv/bin/python scripts/backtest.py
fi
.venv/bin/python scripts/report_results.py
.venv/bin/python -m pytest -q
echo 'FinSight is ready. Run bash scripts/start.sh'
