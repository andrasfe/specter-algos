"""The six +131-ceiling input-synthesis algorithms.

Per ALGO.md, these all hit the saturation point of input-state-only
exploration on a discrete-branch program-under-test. Each algorithm
is a callable ``(runner, fields, stub_factory, **kwargs) -> None`` —
it drives the runner; the runner is the oracle.

The shape ``(fields, stub_factory)`` is deliberate so the same
algorithms work against any program: the caller injects program-
specific knowledge (which fields and what the canonical stub stream
looks like), the algorithm is generic.
"""
from __future__ import annotations

import collections
import itertools
import math
import random
from typing import Callable, Mapping, Sequence

from .runner import Runner

# Type aliases for readability
FieldDomains = Mapping[str, Sequence]  # field_name -> list of values
StubFactory = Callable[[Mapping[str, object]], list]  # input_state -> stub_log
AlgorithmFn = Callable[..., None]


def _state_rc(state: Mapping[str, object], field: str = "WS-M03B-RC") -> str:
    """Best-effort: pull a numeric RC from state, zero-pad to two digits."""
    v = state.get(field, 0)
    if isinstance(v, int):
        return str(v).zfill(2)
    return str(v) or "00"


# ============================================================================
# M11 — Pairwise covering array (AETG-style greedy)
# ============================================================================

def m11_pairwise(runner: Runner, fields: FieldDomains, stub_factory: StubFactory,
                 budget: int = 25, k_candidates: int = 15,
                 rng: random.Random | None = None) -> None:
    rng = rng or random.Random(42)
    names = list(fields)
    pairs = set()
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            for vi in fields[names[i]]:
                for vj in fields[names[j]]:
                    pairs.add((names[i], vi, names[j], vj))
    n = 0
    while pairs and n < budget:
        best, best_gain, best_new = None, -1, set()
        for _ in range(k_candidates):
            cand = {f: rng.choice(list(fields[f])) for f in names}
            new = set()
            for i in range(len(names)):
                for j in range(i + 1, len(names)):
                    p = (names[i], cand[names[i]], names[j], cand[names[j]])
                    if p in pairs:
                        new.add(p)
            if len(new) > best_gain:
                best_gain, best, best_new = len(new), cand, new
        if best_gain <= 0:
            break
        pairs -= best_new
        runner.execute({
            "input_state": best,
            "stub_log": stub_factory(best),
            "label": "m11",
            "target": f"pairwise-{n}",
        })
        n += 1


# ============================================================================
# M16 — 3-way (t-strength) covering array
# ============================================================================

def m16_threeway(runner: Runner, fields: FieldDomains, stub_factory: StubFactory,
                 budget: int = 40, k_candidates: int = 20,
                 rng: random.Random | None = None) -> None:
    rng = rng or random.Random(43)
    names = list(fields)
    triples = set()
    for i, j, k in itertools.combinations(range(len(names)), 3):
        for vi in fields[names[i]]:
            for vj in fields[names[j]]:
                for vk in fields[names[k]]:
                    triples.add((names[i], vi, names[j], vj, names[k], vk))
    n = 0
    while triples and n < budget:
        best, best_gain, best_new = None, -1, set()
        for _ in range(k_candidates):
            cand = {f: rng.choice(list(fields[f])) for f in names}
            new = set()
            for i, j, k in itertools.combinations(range(len(names)), 3):
                t = (names[i], cand[names[i]], names[j], cand[names[j]],
                     names[k], cand[names[k]])
                if t in triples:
                    new.add(t)
            if len(new) > best_gain:
                best_gain, best, best_new = len(new), cand, new
        if best_gain <= 0:
            break
        triples -= best_new
        runner.execute({
            "input_state": best,
            "stub_log": stub_factory(best),
            "label": "m16",
            "target": f"triple-{n}",
        })
        n += 1


# ============================================================================
# M17 — Latin Hypercube Sampling
# ============================================================================

def m17_lhs(runner: Runner, fields: FieldDomains, stub_factory: StubFactory,
            n: int = 30, rng: random.Random | None = None) -> None:
    rng = rng or random.Random(44)
    cols = {}
    for f, dom in fields.items():
        dom = list(dom)
        col = []
        for v in dom:
            col.extend([v] * (n // len(dom)))
        while len(col) < n:
            col.append(rng.choice(dom))
        rng.shuffle(col)
        cols[f] = col[:n]
    for i in range(n):
        state = {f: cols[f][i] for f in cols}
        runner.execute({
            "input_state": state,
            "stub_log": stub_factory(state),
            "label": "m17",
            "target": f"lhs-{i}",
        })


# ============================================================================
# M18 — Adaptive Random Testing (maximin Hamming distance)
# ============================================================================

def m18_art(runner: Runner, fields: FieldDomains, stub_factory: StubFactory,
            budget: int = 30, k_candidates: int = 20,
            rng: random.Random | None = None) -> None:
    rng = rng or random.Random(45)
    names = list(fields)
    chosen: list[dict] = []
    for n in range(budget):
        best, best_d = None, -1
        for _ in range(k_candidates):
            cand = {f: rng.choice(list(fields[f])) for f in names}
            if not chosen:
                d = 0
            else:
                d = min(sum(1 for f in names if c[f] != cand[f]) for c in chosen)
            if d > best_d:
                best_d, best = d, cand
        chosen.append(best)
        runner.execute({
            "input_state": best,
            "stub_log": stub_factory(best),
            "label": "m18",
            "target": f"art-{n}",
        })


# ============================================================================
# M19 — MAP-Elites quality-diversity archive
# ============================================================================

def m19_mapelites(runner: Runner, fields: FieldDomains, stub_factory: StubFactory,
                  generations: int = 4, pop: int = 8,
                  rng: random.Random | None = None) -> None:
    rng = rng or random.Random(46)
    names = list(fields)

    def seed() -> dict:
        return {f: rng.choice(list(fields[f])) for f in names}

    # Bootstrap population (random)
    for n in range(pop):
        s = seed()
        runner.execute({
            "input_state": s,
            "stub_log": stub_factory(s),
            "label": "m19",
            "target": f"me-init-{n}",
        })

    # Iterate: one-field mutations
    for g in range(generations):
        for n in range(pop):
            s = seed()
            f = rng.choice(names)
            s[f] = rng.choice(list(fields[f]))
            runner.execute({
                "input_state": s,
                "stub_log": stub_factory(s),
                "label": "m19",
                "target": f"me-g{g}-n{n}",
            })


# ============================================================================
# M20 — UCB1 multi-armed bandit on (field, value) arms
# ============================================================================

def m20_ucb1(runner: Runner, fields: FieldDomains, stub_factory: StubFactory,
             budget: int = 40, rng: random.Random | None = None) -> None:
    rng = rng or random.Random(47)
    names = list(fields)
    n_arm: dict[tuple, int] = {(f, v): 0 for f in names for v in fields[f]}
    s_arm: dict[tuple, float] = {(f, v): 0.0 for f in names for v in fields[f]}
    T = 1
    for step in range(budget):
        chosen = {}
        for f in names:
            best_v, best_score = None, -1.0
            for v in fields[f]:
                if n_arm[(f, v)] == 0:
                    score = 1e9
                else:
                    score = (s_arm[(f, v)] / n_arm[(f, v)]
                             + math.sqrt(2 * math.log(T) / n_arm[(f, v)]))
                if score > best_score:
                    best_score, best_v = score, v
            chosen[f] = best_v
        before = len(runner.cobol_branches)
        runner.execute({
            "input_state": chosen,
            "stub_log": stub_factory(chosen),
            "label": "m20",
            "target": f"ucb1-{step}",
        })
        gain = len(runner.cobol_branches) - before
        for f in names:
            n_arm[(f, chosen[f])] += 1
            s_arm[(f, chosen[f])] += float(gain)
        T += 1


# ============================================================================
# Registry
# ============================================================================

ALGORITHMS: dict[str, AlgorithmFn] = {
    "m11_pairwise": m11_pairwise,
    "m16_threeway": m16_threeway,
    "m17_lhs": m17_lhs,
    "m18_art": m18_art,
    "m19_mapelites": m19_mapelites,
    "m20_ucb1": m20_ucb1,
}
