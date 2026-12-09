"""
Canonical Sacred Core Integrity Constants & LF-Normalized Hashing
=================================================================
Single source of truth for SOL sacred file paths and normalized-LF SHA-256
digests used by cloud runners, CI workflows, and governance verifiers.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

SACRED_ENGINE_REL_PATH = "tools/sol-core/sol_engine.py"
SACRED_GRAPH_REL_PATH = "tools/sol-core/default_graph.json"

CANONICAL_SOL_ENGINE_SHA256 = (
    "bbe503b8706990168a33705a6a8ef00d078c8f8df5d708959b45f9a7aec1601e"
)
SACRED_DEFAULT_GRAPH_SHA256 = (
    "d0a80462d2b9389160502b097aca1932bb014941adf6e4b77799997283e4a1bc"
)


def compute_lf_sha256(path: Path) -> str:
    """Compute SHA-256 over a file after normalizing CRLF line endings to LF."""
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()
