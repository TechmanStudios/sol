"""
SOL Analysis Library
====================
Phase 1 of the Hippocampus Roadmap.

Callable analysis functions extracted from the skill patterns in:
  .github/skills/skill-csv-analysis-python/
  .github/skills/skill-baseline-control/
  .github/skills/skill-threshold-bracketing/
  .github/skills/skill-regression-testing/

These functions operate on in-memory dicts/lists (no pandas dependency)
so they work in any Python environment without heavy installs.
"""
from __future__ import annotations

__all__ = ["metrics", "sanity", "report"]
