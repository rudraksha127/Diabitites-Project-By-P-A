"""Shared configuration for the backend test suite.

Research scripts (``scripts/datasets``, ``scripts/profiling``, ...) stay at the
repository root by design, because they belong to the research workspace rather
than the Render deployment root. Adding the repository root to ``sys.path`` lets the
tests that exercise those scripts import them without copying them into
``backend/``.
"""

from __future__ import annotations

import sys

from tests.paths import BACKEND_ROOT, REPO_ROOT

for anchor in (BACKEND_ROOT, REPO_ROOT):
    if str(anchor) not in sys.path:
        sys.path.append(str(anchor))
