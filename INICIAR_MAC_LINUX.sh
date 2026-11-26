#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -f .venv/bin/python ]; then
  python3 -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
fi
.venv/bin/python manage.py migrate
printf 'Abre http://127.0.0.1:8000\n'
.venv/bin/python manage.py runserver 127.0.0.1:8000
