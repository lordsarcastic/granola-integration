OCEAN_CORE_PATH ?= ../ocean

.PHONY: install install/prod install/local-core lint lint/fix run test clean

install:
	poetry install --with dev --no-root

install/prod:
	poetry install --without dev --no-root --no-interaction --no-ansi --no-cache

install/local-core: install
	poetry run pip install -e $(OCEAN_CORE_PATH)

lint:
	poetry check
	poetry run mypy . --exclude '/\.venv/'
	poetry run ruff check .
	poetry run black --check .
	poetry run yamllint -c .yamllint.yml .

lint/fix:
	poetry run ruff check --fix .
	poetry run black .

run:
	poetry run ocean sail

test:
	poetry run pytest

clean:
	rm -rf .venv .cache .mypy_cache .pytest_cache .ruff_cache htmlcov
	find . -name '*.pyc' -delete
	find . -name '__pycache__' -type d -empty -delete
