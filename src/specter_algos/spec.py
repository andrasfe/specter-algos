"""Program spec — paths the runner needs to execute a single program."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProgramSpec:
    """Everything required to run one COBOL program through the thin
    executor that ships with this package.

    All paths are absolute. The package ships one program ("CBSTM03A")
    under ``programs/``; ``ProgramSpec.cbstm03a()`` is the convenience
    constructor that resolves those paths relative to the package
    install location.
    """
    name: str
    cobol_source: Path
    mock_cbl: Path
    cobol_binary: Path
    injectable_vars: tuple[str, ...] = ()

    @classmethod
    def cbstm03a(cls) -> "ProgramSpec":
        """Return the bundled CBSTM03A spec.

        Resolves ``programs/CBSTM03A/`` relative to the repo root. The
        repo root is two levels above this file (``src/specter_algos/``).
        """
        repo_root = Path(__file__).resolve().parent.parent.parent
        prog_dir = repo_root / "programs" / "CBSTM03A"
        return cls(
            name="CBSTM03A",
            cobol_source=prog_dir / "CBSTM03A.CBL",
            mock_cbl=prog_dir / "CBSTM03A.mock.cbl",
            cobol_binary=prog_dir / "CBSTM03A",
            injectable_vars=(
                "WS-FL-DD", "END-OF-FILE", "WS-TRN-TBL-CNTR",
                "WS-M03B-RC", "WS-M03B-DD",
            ),
        )
