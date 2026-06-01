# specter-algos

Standalone witness-search algorithm package for COBOL coverage research.

Six input-synthesis algorithms (pairwise, 3-way, LHS, ART, MAP-Elites,
UCB1) operating against a **pre-instrumented COBOL mock binary** that
ships with this package. No LLM dependencies. No instrumentation
pipeline. Just six algorithms, one runner, one binary, one test
program — fully self-contained.

## Quick start

```bash
make venv              # create .venv and install the package
make verify            # sanity-check: run one algorithm end-to-end
make run               # run all six, print branch counts
```

That's it. The `make verify` step is the build-and-run smoke test; if
it prints a non-zero branch count and exits 0, the package works in
isolation on your machine.

## Layout

```
specter-algos/
├── pyproject.toml             — install config (pip install -e .)
├── Makefile                   — venv, verify, run, build, clean
├── requirements.txt           — (empty: no third-party deps)
├── run_algo.py                — CLI driver
├── src/specter_algos/
│   ├── algorithms.py          — the 6 algorithms (1 function each)
│   ├── runner.py              — Runner that drives a single algorithm
│   ├── cobol_run.py           — thin COBOL execution layer
│   │                            (writes mock data, runs binary,
│   │                             parses @@B: + SPECTER-TRACE: probes)
│   ├── profile.py             — CBSTM03A field domains + stub factory
│   ├── cbstm03a_config.py     — raw config distilled from the program YAML
│   └── spec.py                — ProgramSpec dataclass
└── programs/CBSTM03A/
    ├── CBSTM03A.CBL           — original COBOL source (reference)
    ├── CBSTM03A.ast           — parsed AST (JSON)
    ├── CBSTM03A.mock.cbl      — pre-instrumented mock CBL
    ├── CBSTM03A               — pre-compiled binary (the runner's target)
    └── CBSTM03A.yaml          — program declaration (for reference)
```

## The runner contract

Each algorithm in `algorithms.py` is a callable:

```python
def my_algorithm(runner, fields, stub_factory, **kwargs) -> None:
    # ... call runner.execute(tc) to try inputs ...
```

`runner.execute(tc)` returns `("NEW", n_new_branches, result)` if the
test case produced any unseen branch IDs, else `("NONE", 0, result)`,
else `None` on a subprocess error. New TCs auto-persist to a JSONL
store; `runner.cobol_branches` is the running set of all observed
branch IDs.

A `tc` is a dict:

```python
{
    "input_state": {field_name: value, ...},  # initial variable values
    "stub_log":   [(op_key, [(var, val), ...]), ...],  # ordered stub responses
    "label":      "my_algo",                  # for the persisted TC id
    "target":     "experiment-tag",            # free-form metadata
}
```

The `stub_factory(input_state)` callable bundled in `profile.py`
synthesizes a canonical `stub_log` for any given `input_state` — that
way most algorithms only need to pick field values from `fields` and
let the factory build the call sequence.

## Adding a new algorithm

1. Add a function `def my_algorithm(runner, fields, stub_factory, ...): ...`
   in `algorithms.py`.
2. Register it: `ALGORITHMS["my_algorithm"] = my_algorithm` at the bottom
   of the file.
3. `python run_algo.py my_algorithm` to test it.

## Adding a new program

1. Place the mock CBL + pre-compiled binary under `programs/<NAME>/`.
2. Write a sibling of `profile.py` with `FIELDS` and `STUB_FACTORY`.
3. Add a `ProgramSpec.<name>()` constructor in `spec.py`.
4. Run.

## Re-building the binary

The pre-compiled `programs/CBSTM03A/CBSTM03A` binary ships ready to
use. If you modify the mock CBL and need to recompile:

```bash
make build          # requires GnuCOBOL `cobc` on PATH
```

## Requirements

- Python ≥ 3.9
- GnuCOBOL (`cobc`) — only needed for `make build`; not for running.

## Provenance

This package is a research-friendly slice of the parent
[specter](../specter) project. It vendors only what the six algorithms
need to run: 6 algorithm functions, ~150 lines of Runner, ~120 lines
of thin COBOL execution, and the bundled program artefacts. No LLM
calls. No Java side. No teacher/student loop. Just the algorithms.
