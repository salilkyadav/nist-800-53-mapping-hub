.PHONY: install fetch build validate test export clean

PYTHON ?= .venv/bin/python
PYTEST ?= .venv/bin/pytest

install:
	uv venv .venv
	uv pip install --python $(PYTHON) -e ".[dev]"

fetch:
	bash scripts/fetch_sources.sh

build:
	$(PYTHON) scripts/build_all.py

validate:
	$(PYTHON) -m nist_mapping_hub.cli validate --strict

test:
	$(PYTEST)

export:
	$(PYTHON) -m nist_mapping_hub.cli export --output-dir data/exports

clean:
	rm -rf .pytest_cache htmlcov .coverage dist build *.egg-info
