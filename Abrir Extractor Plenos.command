#!/bin/zsh
set -e

cd "$(dirname "$0")"

if [ ! -x ".venv/bin/extractor-plenos-web" ]; then
  python3 -m venv .venv
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install -e ".[dev]"
fi

open "http://127.0.0.1:5050"
exec .venv/bin/extractor-plenos-web --host 127.0.0.1 --port 5050
