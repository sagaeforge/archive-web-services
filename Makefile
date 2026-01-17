.PHONY: setup install-collector install-storage lint format run-storage run-collector help

PYTHON := python3
PIP := $(PYTHON) -m pip

help:
	@echo "Available commands:"
	@echo "  make setup           - Create venv and install dependencies"
	@echo "  make lint            - Check code style with ruff"
	@echo "  make format          - Format code with ruff"
	@echo "  make run-storage     - Run the Storage API server"
	@echo "  make run-collector   - Run the Collector spider (usage: make run-collector SPIDER=gebiz)"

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

run-collector:
	cd collector && ../venv/bin/scrapy crawl $(SPIDER)
