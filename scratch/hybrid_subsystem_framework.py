#!/usr/bin/env python3
"""Backward-compatible delegation shim -> canonical `pure_wave.hybrid_subsystem_framework`."""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

_SOL_ROOT = Path(__file__).resolve().parent.parent
for _p in (str(_SOL_ROOT), str(_SOL_ROOT / "pure_wave")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

_CANONICAL = importlib.import_module("pure_wave.hybrid_subsystem_framework")
for _k, _v in vars(_CANONICAL).items():
    if _k not in ("__name__", "__doc__", "__package__", "__loader__", "__spec__", "__file__", "__cached__"):
        globals()[_k] = _v
__canonical_module__ = _CANONICAL
