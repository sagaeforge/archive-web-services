.PHONY: setup install-collector install-storage lint format run-storage run-crawler help

PYTHON := python3
PIP := $(PYTHON) -m pip

help:
	@echo "Available commands:"
	@echo "  make setup           - Create venv and install dependencies"
	@echo "  make lint            - Check code style with ruff"
	@echo "  make format          - Format code with ruff"
	@echo "  make run-storage     - Run the Storage API server"
	@echo "  make run-crawler     - Run a crawler (usage: make run-crawler SOURCE=bca LIMIT=50)"
	@echo "  make test-crawler    - Test a crawler in dry-run mode (usage: make test-crawler SOURCE=bca)"

setup:
	$(PYTHON) -m venv venv
	./venv/bin/pip install --upgrade pip
	./venv/bin/pip install -r collector/requirements.txt
	./venv/bin/pip install -r storage/requirements.txt
	./venv/bin/pip install ruff
	./venv/bin/playwright install chromium

lint:
	./venv/bin/ruff check .

format:
	./venv/bin/ruff check --fix .

run-storage:
	cd storage && ../venv/bin/uvicorn src.main:app --reload

run-crawler:
	@if [ -z "$(SOURCE)" ]; then \
		echo "Error: SOURCE is required. Usage: make run-crawler SOURCE=bca LIMIT=50"; \
		exit 1; \
	fi
	cd collector && ../venv/bin/python main.py $(SOURCE) $(if $(LIMIT),--limit $(LIMIT),) $(if $(HEADLESS),,--no-headless)

test-crawler:
	@if [ -z "$(SOURCE)" ]; then \
		echo "Error: SOURCE is required. Usage: make test-crawler SOURCE=bca"; \
		exit 1; \
	fi
	cd collector && ../venv/bin/python main.py $(SOURCE) --limit 10 --dry-run
