"""Path anchors for the backend test suite.

The migration separated deployment roots: the Python package lives in
``backend/src`` while research data, configurations, scripts and documentation stay
at the repository root. Tests must therefore never depend on the shell's working
directory. Import these anchors instead of writing bare relative paths.

Layout::

    <repo root>/            <- REPO_ROOT
        backend/            <- BACKEND_ROOT
            tests/paths.py  <- this file
"""

from __future__ import annotations

from pathlib import Path

#: Repository root (contains frontend/, backend/, data/, configs/, docs/).
REPO_ROOT: Path = Path(__file__).resolve().parents[2]

#: Backend deployment root (contains src/, tests/, alembic.ini, Procfile).
BACKEND_ROOT: Path = Path(__file__).resolve().parents[1]

__all__ = ["BACKEND_ROOT", "REPO_ROOT"]
