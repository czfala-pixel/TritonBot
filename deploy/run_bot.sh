#!/usr/bin/env bash
set -Eeuo pipefail

cd "$(dirname "$0")/.."

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Chybí .venv. Spusť: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt" >&2
  exit 1
fi

if [[ ! -f ".env" && -z "${DISCORD_TOKEN:-}" ]]; then
  echo "Chybí .env nebo proměnná DISCORD_TOKEN." >&2
  exit 1
fi

exec .venv/bin/python main.py
