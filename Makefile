UV ?= uv
PYTHON ?= $(UV) run --locked python
PREK ?= $(UV) tool run --from prek==0.5.4 prek

.DEFAULT_GOAL := check
.PHONY: sync lock-check lint test check

sync:
	$(UV) sync --locked

lock-check:
	$(UV) lock --check

lint:
	$(PREK) run --all-files

test:
	$(PYTHON) -m pytest -q

check: lock-check lint test
