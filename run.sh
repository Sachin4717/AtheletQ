#!/usr/bin/env bash
# Needs Python 3.9 to 3.12 (set PYTHON=python3.12 if your default is newer).
set -e
cd "$(dirname "$0")"
[ -d venv ] || "${PYTHON:-python3}" -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
