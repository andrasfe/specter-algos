"""Standalone witness-search algorithm package.

Six input-synthesis algorithms (pairwise, three-way, LHS, ART, MAP-Elites,
UCB1) operating against a pre-instrumented COBOL mock program. Self-contained:
ships its own COBOL artefacts under ``programs/`` and a thin runner that
shells out to a pre-compiled GnuCOBOL binary, parses branch/paragraph
trace output, and tracks coverage.

Public entry points:

    from specter_algos import ALGORITHMS, Runner, ProgramSpec
"""
from .algorithms import ALGORITHMS, m11_pairwise, m16_threeway, m17_lhs, m18_art, m19_mapelites, m20_ucb1
from .runner import Runner
from .spec import ProgramSpec

__all__ = [
    "ALGORITHMS",
    "m11_pairwise", "m16_threeway", "m17_lhs", "m18_art", "m19_mapelites", "m20_ucb1",
    "Runner", "ProgramSpec",
]
