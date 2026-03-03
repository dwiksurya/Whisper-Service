#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export $(grep -v '^#' .env | xargs)
uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8888}"
