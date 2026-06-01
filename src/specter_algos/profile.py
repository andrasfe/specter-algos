"""CBSTM03A profile — field domains + stub-factory closure.

The math guru gets a single self-contained Python module that wires the
program-specific knowledge (which fields exist, which slots route into
which deck bucket, what the canonical OPEN/CALL/CLOSE pattern looks
like) into the generic algorithms.

If you want to study a different program, write a new profile module
with the same shape and pass it to ``Runner``.
"""
from __future__ import annotations
from typing import Any, Callable, Mapping

from .cbstm03a_config import (
    FIELD_DOMAINS, SLOT_ROUTES, READ_ORDER,
    OPEN_OP, CLOSE_OP, TERMINATOR, WRITES_PER_ITER_DEFAULT,
)


def _coerce_rc(value) -> str:
    """Coerce a return-code value into a two-character string.

    Numerics get zero-padded ('0' → '00'); short strings get
    right-padded ('1' → '01'); anything ≥ 2 chars is taken as-is.
    """
    if isinstance(value, (int, float)):
        return str(int(value)).zfill(2)
    s = str(value or "").strip()
    if not s:
        return "00"
    if s.isdigit():
        return s.zfill(2)
    return s


def make_stub_factory() -> Callable[[Mapping[str, Any]], list]:
    """Return a callable that converts a flat ``{field: value}`` state
    dict into the ordered stub log the COBOL mock expects.

    The closure walks ``READ_ORDER`` for each iteration, emits one
    primary CALL record per entry plus the SET payload records for
    every routed slot in the bucket, then emits the terminator and
    the CLOSE. Mirrors the same shape as the parent project's deck
    factory but inlined and simplified.
    """
    buckets: dict[str, list[tuple[str, str]]] = {}
    for slot_name, route in SLOT_ROUTES.items():
        buckets.setdefault(route["bucket"], []).append(
            (slot_name, route["cobol_field"]),
        )

    open_op = OPEN_OP["stub_op"]
    open_status_field = OPEN_OP["status_field"]
    close_op = CLOSE_OP["stub_op"]
    close_status_field = CLOSE_OP["status_field"]
    terminator_op = TERMINATOR["stub_op"]
    terminator_rc_field = TERMINATOR["rc_field"]
    terminator_rc_default = TERMINATOR["rc_value"]

    def factory(state: Mapping[str, Any]) -> list:
        n_iter = int(state.get("N_ITERATIONS", 1))
        open_status = str(state.get("OPEN_STATUS", "00"))
        close_status = str(state.get("CLOSE_STATUS", "00"))
        terminator_rc = str(state.get("TERMINATOR_RC", terminator_rc_default))

        log: list = [(open_op, [(open_status_field, open_status)])]

        # Per iteration: walk read_order, emit primary CALL + per-slot SETs
        for _ in range(n_iter):
            for entry in READ_ORDER:
                bucket = entry["bucket"]
                stub_op = entry["stub_op"]
                rc_value = _coerce_rc(state.get(f"RC_{bucket.upper()}", "00"))
                log.append((stub_op, [(terminator_rc_field, rc_value)]))
                log.append((
                    f"SET:{terminator_rc_field}",
                    [(terminator_rc_field, rc_value)],
                ))
                for slot_name, cobol_field in buckets.get(bucket, ()):
                    if slot_name in state:
                        log.append((
                            f"SET:{cobol_field}",
                            [(cobol_field, str(state[slot_name]))],
                        ))
        # Terminator + close
        log.append((terminator_op, [(terminator_rc_field, terminator_rc)]))
        log.append((
            f"SET:{terminator_rc_field}",
            [(terminator_rc_field, terminator_rc)],
        ))
        log.append((close_op, [(close_status_field, close_status)]))
        return log

    return factory


# Convenience constants the driver uses directly.
FIELDS: dict[str, list] = {k: list(v) for k, v in FIELD_DOMAINS.items()}
STUB_FACTORY = make_stub_factory()
