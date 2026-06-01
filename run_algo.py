#!/usr/bin/env python3
"""Standalone driver for the six witness-search algorithms.

Usage:
    python run_algo.py                 # run all six, report branches each found
    python run_algo.py m20_ucb1        # run just one
    python run_algo.py --list          # list available algorithm names

Each algorithm drives a fresh ``Runner`` against the pre-compiled
CBSTM03A COBOL binary bundled under ``programs/CBSTM03A/``. Each
algorithm's accumulated test cases are persisted to
``stores/<algo>.jsonl`` so a re-run resumes (rather than restarts)
that algorithm. Delete ``stores/`` to start clean.
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

from specter_algos import ALGORITHMS, ProgramSpec, Runner
from specter_algos.profile import FIELDS, STUB_FACTORY


REPO_ROOT = Path(__file__).resolve().parent
STORE_DIR = REPO_ROOT / "stores"


def run_one(algo_name: str, *, store_dir: Path = STORE_DIR,
            seed: int = 42) -> dict:
    algo = ALGORITHMS.get(algo_name)
    if algo is None:
        raise SystemExit(
            f"unknown algorithm '{algo_name}'. "
            f"available: {', '.join(sorted(ALGORITHMS))}"
        )
    store_dir.mkdir(parents=True, exist_ok=True)
    store = store_dir / f"{algo_name}.jsonl"
    store.write_text("")  # fresh per invocation

    spec = ProgramSpec.cbstm03a()
    runner = Runner(spec, store)
    runner.prepare()

    import random
    rng = random.Random(seed)
    try:
        algo(runner, FIELDS, STUB_FACTORY, rng=rng)
    except TypeError:
        algo(runner, FIELDS, STUB_FACTORY)

    return runner.summary()


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("algorithm", nargs="?",
                   help="One of: " + ", ".join(sorted(ALGORITHMS)))
    p.add_argument("--list", action="store_true",
                   help="List available algorithms and exit.")
    p.add_argument("--seed", type=int, default=42,
                   help="RNG seed (default 42).")
    p.add_argument("--store-dir", type=Path, default=STORE_DIR,
                   help=f"Per-algorithm JSONL stores (default {STORE_DIR.name}/).")
    args = p.parse_args()

    if args.list:
        for name in sorted(ALGORITHMS):
            print(name)
        return 0

    algos_to_run = [args.algorithm] if args.algorithm else sorted(ALGORITHMS)
    results: list[dict] = []
    for name in algos_to_run:
        print(f"\n=== {name} ===", flush=True)
        summary = run_one(name, store_dir=args.store_dir, seed=args.seed)
        results.append({"algorithm": name, **summary})
        print(f"  branches found: {summary['final_branches']}", flush=True)
        print(f"  TCs persisted:  {summary['tc_persisted']}", flush=True)
        print(f"  paragraphs hit: {len(summary['paragraphs_hit'])}", flush=True)

    if len(results) > 1:
        print("\n=== summary ===", flush=True)
        print(f"{'algorithm':<18} {'branches':>10} {'paragraphs':>12} {'TCs':>6}")
        for r in results:
            print(f"  {r['algorithm']:<16} "
                  f"{r['final_branches']:>10} "
                  f"{len(r['paragraphs_hit']):>12} "
                  f"{r['tc_persisted']:>6}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
