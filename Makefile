run:
	python -m app.main

bootstrap:
	bash scripts/bootstrap.sh

import-backlog:
	python scripts/import_backlog.py
