"""Thin COBOL execution layer.

Builds the 80-char fixed-width mock data file the pre-instrumented
binary expects, shells out to the binary, and parses ``SPECTER-TRACE:``
and ``@@B:`` probes from stdout. Stateless and side-effect free except
for a temporary mock data file and the subprocess.

No instrumentation. No LLM dependencies. Strictly run-and-parse.
"""
from __future__ import annotations
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path


# --- record formatting -----------------------------------------------------

_NUMERIC_RE = re.compile(r"[+-]?\d+(?:\.\d+)?")


def _coerce_numeric(value: object) -> int:
    """Best-effort int coercion. Returns 0 for non-numeric strings."""
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip()
    if not text:
        return 0
    if _NUMERIC_RE.fullmatch(text):
        return int(float(text))
    return 0


def _format_record(op_key: str, alpha: object = "", num: object = 0) -> str:
    """Format one fixed-width mock record.

    Layout: op-key PIC X(30) + alpha-status PIC X(20) + num-status
    PIC S9(09) = 59 chars, padded to 80.
    """
    a = str(alpha)[:20]
    n = _coerce_numeric(num)
    if n >= 0:
        n_str = f"{n:09d}"[:9]
    else:
        n_str = f"{n:>9}"
    record = f"{op_key[:30]:<30}{a:<20}{n_str}"
    return f"{record:<80}"[:80]


# --- mock-data builders ----------------------------------------------------

def build_init_records(initial_values: dict[str, object]) -> str:
    """Generate ``INIT:`` records (one per variable).

    These must appear FIRST in the mock data file so the
    SPECTER-READ-INIT-VARS paragraph consumes them before the program's
    business logic runs.
    """
    lines: list[str] = []
    for var, val in initial_values.items():
        op_key = f"INIT:{var:<25}"[:30]
        lines.append(_format_record(op_key, str(val), _coerce_numeric(val)))
    return "\n".join(lines)


def build_stub_records(stub_log: list) -> str:
    """Convert a list of ``(op_key, [(var, val), ...])`` pairs into
    fixed-width records the mock binary reads.

    For each (op_key, payload) pair: emit one PRIMARY record (op_key
    with alpha/num taken from the first (var, val) pair) followed by
    one ``SET:<var>`` record per remaining pair.
    """
    lines: list[str] = []
    for item in (stub_log or []):
        if not isinstance(item, (list, tuple)) or len(item) != 2:
            continue
        op_key, payload = item
        pairs = list(payload or [])
        alpha = ""
        num: int = 0
        if pairs:
            _, first_val = pairs[0]
            alpha = str(first_val)
            num = _coerce_numeric(first_val)
        lines.append(_format_record(str(op_key), alpha, num))
        for pair in pairs:
            if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                continue
            var, val = pair
            lines.append(_format_record(
                f"SET:{str(var).upper():<26}", str(val), _coerce_numeric(val),
            ))
    return "\n".join(lines)


# --- subprocess runner -----------------------------------------------------

def run_binary(executable: str | Path, mock_data: str | Path,
               timeout: int = 30) -> tuple[int, str, str]:
    """Spawn the pre-compiled COBOL binary with the mock data path
    bound to env vars ``MOCKDATA`` and ``DD_MOCKDATA``.

    Returns ``(rc, stdout, stderr)``. On timeout returns ``rc=-1``.
    """
    env = dict(os.environ)
    env["MOCKDATA"] = str(mock_data)
    env["DD_MOCKDATA"] = str(mock_data)
    try:
        result = subprocess.run(
            [str(executable)], capture_output=True, text=True,
            timeout=timeout, env=env,
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired as exc:
        out = exc.stdout if isinstance(exc.stdout, str) else (
            (exc.stdout or b"").decode(errors="replace"))
        err = exc.stderr if isinstance(exc.stderr, str) else (
            (exc.stderr or b"").decode(errors="replace"))
        return -1, out, err or "Execution timed out"
    except Exception as exc:
        return -1, "", f"Execution error: {exc}"


# --- output parsers --------------------------------------------------------

def parse_trace(stdout: str) -> list[str]:
    """Extract paragraph names from ``SPECTER-TRACE:`` lines, in first-
    seen order."""
    trace: list[str] = []
    seen: set[str] = set()
    for line in stdout.splitlines():
        if line.startswith("SPECTER-TRACE:"):
            p = line[len("SPECTER-TRACE:"):].strip()
            if p and p not in seen:
                seen.add(p)
                trace.append(p)
    return trace


def parse_branches(stdout: str) -> set[str]:
    """Extract branch probes from ``@@B:<id>:<dir>`` lines."""
    out: set[str] = set()
    for line in stdout.splitlines():
        s = line.strip()
        if s.startswith("@@B:"):
            parts = s.split(":")
            if len(parts) >= 3:
                out.add(f"{parts[1]}:{parts[2]}")
    return out


# --- public test-case driver ----------------------------------------------

@dataclass
class TestResult:
    return_code: int
    paragraphs_hit: list[str] = field(default_factory=list)
    branches_hit: set[str] = field(default_factory=set)
    stdout: str = ""
    stderr: str = ""


def run_test_case(binary_path: str | Path,
                  input_state: dict[str, object] | None = None,
                  stub_log: list | None = None,
                  *, timeout: int = 30,
                  work_dir: str | Path | None = None) -> TestResult:
    """Run one test case against the pre-compiled binary.

    Args:
        binary_path: Path to the pre-compiled COBOL executable.
        input_state: Variables to inject at startup via ``INIT:`` records.
        stub_log: Ordered list of ``[op_key, [[var, val], ...]]`` pairs
            describing stub responses for the program's external calls.
        timeout: Per-execution timeout in seconds (default 30).
        work_dir: Where to write the temporary mock-data file. Defaults
            to the binary's parent directory.

    Returns:
        ``TestResult`` carrying paragraphs_hit, branches_hit, and the
        raw stdout/stderr.
    """
    binary = Path(binary_path)
    if not binary.exists():
        raise FileNotFoundError(f"COBOL binary not found: {binary}")
    if work_dir is None:
        work_dir = binary.parent
    Path(work_dir).mkdir(parents=True, exist_ok=True)

    parts: list[str] = []
    if input_state:
        parts.append(build_init_records(input_state))
    if stub_log:
        parts.append(build_stub_records(stub_log))
    mock_data = "\n".join(p for p in parts if p)

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".dat", delete=False, dir=str(work_dir),
    ) as f:
        f.write(mock_data)
        dat_path = Path(f.name)

    try:
        rc, stdout, stderr = run_binary(binary, dat_path, timeout=timeout)
    finally:
        dat_path.unlink(missing_ok=True)

    return TestResult(
        return_code=rc,
        paragraphs_hit=parse_trace(stdout),
        branches_hit=parse_branches(stdout),
        stdout=stdout,
        stderr=stderr,
    )
