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

.PHONY: validate-public stage-public

stage-public:
	mkdir -p public_site
	rsync -a --delete --exclude='/.source-hashes.json' --exclude='/*.db' --exclude='/*.db-*' build_output/ public_site/
	test -s public_site/index.html
	test ! -e public_site/.source-hashes.json
	test -z "$$(find public_site -maxdepth 1 -name '*.db*' -print)"

validate-public:
	$(PYTHON) scripts/validate-links.py public_site

.PHONY: test-browser

test-browser:
	node tests/browser/test-lightbox.cjs
