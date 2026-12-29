#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/.."
if [[ ! -x ".venv/bin/python" ]]; then
  echo "Chybí .venv. Spusť: python3 -m venv .venv" >&2
  exit 1
fi
if [[ -z "${ADMIN_PASSWORD:-}" && ! -f ".env" ]]; then
  echo "Chybí ADMIN_PASSWORD nebo .env." >&2
  exit 1
fi
exec .venv/bin/python -m admin_web.server
