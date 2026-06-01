"""Coverage Runner — the mechanical oracle around a pre-compiled COBOL binary.

``Runner.execute(tc)`` runs the binary, parses ``@@B:`` probes, and
returns ``("NEW", n_new, result)`` iff the run produced at least one
COBOL branch probe ID the runner hadn't seen before. The semantics
match ``specter.experiments.runner.Runner`` so the bundled algorithms
(algorithms.py) work unchanged.

No LLM dependencies. No instrumentation pipeline. The binary is
assumed pre-compiled and the mock CBL pre-instrumented; ``Runner``
just shells out and counts probes.
"""
from __future__ import annotations
import json
import logging
from pathlib import Path

from .cobol_run import TestResult, run_test_case
from .spec import ProgramSpec

log = logging.getLogger(__name__)


class Runner:
    """Stateful coverage oracle backed by a pre-compiled COBOL binary.

    One Runner per algorithm — each gets its own store and its own
    branch-set, so two algorithms against the same baseline give an
    apples-to-apples comparison.
    """

    def __init__(self, spec: ProgramSpec, store_path: str | Path):
        self.spec = spec
        self.store_path = Path(store_path)
        self.cobol_branches: set[str] = set()
        self.paragraphs: set[str] = set()
        self.tc_persisted = 0
        self.baseline_count = 0
        self._exec_timeout = 20

    def prepare(self, *, timeout: int = 20) -> None:
        """Verify the binary exists; load any pre-existing TCs from the
        store so subsequent runs accumulate coverage rather than reset.
        Idempotent within a Runner instance."""
        binary = Path(self.spec.cobol_binary)
        if not binary.exists():
            raise FileNotFoundError(
                f"COBOL binary not found: {binary}\n"
                f"  Did you run ``make build``?"
            )
        self._exec_timeout = timeout
        if self.store_path.exists():
            for line in self.store_path.open():
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                for b in d.get("branches_hit", []):
                    s = str(b)
                    if not s.startswith("py:"):
                        self.cobol_branches.add(s)
                self.paragraphs.update(d.get("paragraphs_hit", []))
        self.baseline_count = len(self.cobol_branches)

    def execute(self, tc: dict) -> tuple[str, int, TestResult] | None:
        """Run a single test case. Returns:

          ``("NEW", n_new_cobol_branches, result)`` when the run produces
              at least one previously-unseen COBOL branch (or paragraph),
          ``("NONE", 0, result)`` when the run was successful but added
              nothing,
          ``None`` when the executor raised.

        Persists the test case to the JSONL store only on NEW.
        """
        try:
            result = run_test_case(
                self.spec.cobol_binary,
                input_state=tc.get("input_state", {}),
                stub_log=tc.get("stub_log", []),
                timeout=self._exec_timeout,
            )
        except Exception as exc:
            log.warning("execute failed: %s", exc)
            return None

        new_cob = {
            str(b) for b in result.branches_hit
            if not str(b).startswith("py:") and str(b) not in self.cobol_branches
        }
        new_paras = set(result.paragraphs_hit) - self.paragraphs

        if new_cob or new_paras:
            entry = {
                "id": f"{tc.get('label', 'tc')}-{self.tc_persisted:04d}",
                "input_state": list(tc.get("input_state", {}).items()),
                "stub_outcomes": [list(p) for p in tc.get("stub_log", [])],
                "paragraphs_hit": sorted(result.paragraphs_hit),
                "branches_hit": sorted(str(b) for b in result.branches_hit),
                "label": tc.get("label", "method"),
                "target": tc.get("target", ""),
            }
            with self.store_path.open("a") as f:
                f.write(json.dumps(entry) + "\n")
            self.cobol_branches |= new_cob
            self.paragraphs |= new_paras
            self.tc_persisted += 1
            return ("NEW", len(new_cob), result)
        return ("NONE", 0, result)

    def summary(self) -> dict:
        return {
            "program": self.spec.name,
            "baseline_branches": self.baseline_count,
            "final_branches": len(self.cobol_branches),
            "gained": len(self.cobol_branches) - self.baseline_count,
            "tc_persisted": self.tc_persisted,
            "paragraphs_hit": sorted(self.paragraphs),
        }
