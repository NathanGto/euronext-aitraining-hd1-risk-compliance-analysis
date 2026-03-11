#!/usr/bin/env bash
set -e

python -c "from app.db import init_db; init_db(); print('database initialized')"
python -m app.main
