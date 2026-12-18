export SENTINEL_HOME := $(CURDIR)
export PYTHONPATH := $(CURDIR)/src:$(CURDIR)
SF ?= 0.2
SEED ?= 42
PY ?= python
DBT_ARGS = --project-dir sentinel_dbt --profiles-dir sentinel_dbt
.PHONY: data build analytics idempotence test validate lint docs dictionary export publish demo

data:
	$(PY) -m generator.cli --sf $(SF) --seed $(SEED) --out data
build:                       # every SQL model and test, rebuilt from scratch
	dbt build $(DBT_ARGS) --full-refresh --exclude tag:python
analytics:                   # the M1-M6 Python models and their tests
	dbt build $(DBT_ARGS) --select tag:python --threads 1
idempotence:
	$(PY) scripts/check_idempotence.py
test:
	$(PY) -m pytest tests -q --ignore=tests/test_planted.py
validate:
	$(PY) -m pytest tests/test_planted.py -q
lint:
	ruff check . && sqlfluff lint sentinel_dbt/models
docs:
	dbt docs generate $(DBT_ARGS)
dictionary:
	$(PY) scripts/make_dictionary.py
export:
	$(PY) scripts/export_marts.py
publish: export
	bash scripts/publish.sh
demo:
	$(MAKE) data SF=1 && $(MAKE) build && $(MAKE) analytics && $(MAKE) validate