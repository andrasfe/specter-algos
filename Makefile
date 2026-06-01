# specter-algos — standalone witness-search algorithm package.
#
# Standard targets:
#   make venv        — create .venv/ and install the package in dev mode
#   make verify      — sanity-check: run one algorithm end-to-end
#   make run         — run all six algorithms, print branch counts
#   make build       — re-compile the COBOL binary from the bundled mock CBL
#                      (only required if you've modified the mock CBL;
#                       a pre-compiled binary already ships under
#                       programs/CBSTM03A/)
#   make clean       — wipe the venv + per-algorithm stores
#
# Requires: Python ≥ 3.9. ``make build`` additionally requires GnuCOBOL
# ``cobc`` on the PATH.

VENV       := .venv
PY         := $(VENV)/bin/python
PIP        := $(VENV)/bin/pip
PROG_DIR   := programs/CBSTM03A

.PHONY: venv verify run build clean

venv:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -e .
	@echo
	@echo "✓ venv ready at $(VENV)/"
	@echo "  activate: source $(VENV)/bin/activate"

verify:
	@if [ ! -x "$(VENV)/bin/python" ]; then \
		echo "✗ run 'make venv' first"; exit 1; \
	fi
	@echo "=== sanity check: one TC end-to-end via m17_lhs ==="
	$(PY) run_algo.py m17_lhs --seed 1
	@echo
	@echo "✓ verify passed"

run:
	@if [ ! -x "$(VENV)/bin/python" ]; then \
		echo "✗ run 'make venv' first"; exit 1; \
	fi
	$(PY) run_algo.py

build:
	@if [ ! -x "$$(command -v cobc)" ]; then \
		echo "✗ GnuCOBOL cobc not found on PATH"; \
		echo "  install: brew install gnu-cobol  (macOS)  /  apt install gnucobol  (Debian)"; \
		exit 1; \
	fi
	cobc -x -free -O -o $(PROG_DIR)/CBSTM03A $(PROG_DIR)/CBSTM03A.mock.cbl
	@echo "✓ rebuilt $(PROG_DIR)/CBSTM03A"

clean:
	rm -rf $(VENV) stores/ build/ *.egg-info src/*.egg-info
