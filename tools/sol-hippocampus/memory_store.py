#!/usr/bin/env python3
"""
SOL Hippocampus — Memory Store

Append-only persistence layer for memory traces.  Each cortex / dream session
writes its own JSONL trace file.  The ``compact()`` function merges all traces
into the canonical ``data/memory_graph.json``.

Multi-agent safe: writes are per-session (no concurrent writers to the same
file); only ``compact()`` needs an advisory lock.
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

_THIS_DIR = Path(__file__).resolve().parent
_SOL_ROOT = _THIS_DIR.parent.parent
_TRACES_DIR = _SOL_ROOT / "data" / "memory_traces"
_MEMORY_GRAPH = _SOL_ROOT / "data" / "memory_graph.json"
_LOCK_FILE = _SOL_ROOT / "data" / "memory_graph.lock"
_CONFIG_PATH = _THIS_DIR / "config.json"


def _load_config() -> dict:
    with open(_CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

@dataclass
class MemoryNode:
    """A single memory trace node — an additive record of a finding or certified morphogenic projection."""
    id: int
    label: str
    group: str = "memory"
    source_session: str = ""
    source_hypothesis: str = ""
    confidence: float = 0.5
    created_at: str = ""
    last_reinforced: str = ""
    decay_rate: float = 0.02
    tags: list[str] = field(default_factory=list)
    rho: float = 0.0
    p: float = 0.0
    psi: float = 0.0
    psi_bias: float = 0.0
    semanticMass: float = 1.0
    semanticMass0: float = 1.0
    miss_count: int = 0
    # Proof-Carrying Morphogenic Hippocampal Ensemble extensions (100% backward-compatible)
    custom_mass: float | None = None
    r_bias: float = 0.0
    z_bias: float = 0.0
    W_r: float = 0.0
    U_r: float = 0.0
    b_r: float = 10.0
    W_z: float = 0.0
    U_z: float = 0.0
    b_z: float = 10.0
    tonic_rho: float = 0.0
    is_stellar: bool = False
    is_battery: bool = False
    b_state: int = 1
    ensemble_id: str = ""
    lean_theorem: str = ""
    lean_witness: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "MemoryNode":
        known = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in d.items() if k in known}
        return cls(**filtered)


@dataclass
class MemoryEdge:
    """A memory edge linking memory→core or memory→memory nodes."""
    from_id: int
    to_id: int
    w0: float = 0.3
    kind: str = "memory"
    source_session: str = ""
    rationale: str = ""

    def to_graph_edge(self) -> dict:
        return {
            "from": self.from_id,
            "to": self.to_id,
            "w0": self.w0,
            "kind": self.kind,
        }

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "MemoryEdge":
        # Handle serialized key names
        mapped = dict(d)
        if "from" in mapped and "from_id" not in mapped:
            mapped["from_id"] = mapped.pop("from")
        if "to" in mapped and "to_id" not in mapped:
            mapped["to_id"] = mapped.pop("to")
        known = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in mapped.items() if k in known}
        return cls(**filtered)


# ---------------------------------------------------------------------------
# Trace files (per-session append-only JSONL)
# ---------------------------------------------------------------------------

def _trace_path(session_id: str, traces_dir: Path | None = None) -> Path:
    t_dir = Path(traces_dir) if traces_dir is not None else _TRACES_DIR
    t_dir.mkdir(parents=True, exist_ok=True)
    return t_dir / f"{session_id}_traces.jsonl"


def write_trace(session_id: str, action: str,
                node: MemoryNode | None = None,
                edges: list[MemoryEdge] | None = None,
                *,
                traces_dir: Path | None = None):
    """Append a single trace entry to the session's trace file."""
    entry = {
        "action": action,
        "ts": datetime.now(timezone.utc).isoformat(),
    }
    if node:
        entry["node"] = node.to_dict()
    if edges:
        entry["edges"] = [e.to_dict() for e in edges]
    path = _trace_path(session_id, traces_dir=traces_dir)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def read_traces(session_id: str, *, traces_dir: Path | None = None) -> list[dict]:
    """Read all trace entries from a session's trace file."""
    path = _trace_path(session_id, traces_dir=traces_dir)
    if not path.exists():
        return []
    entries = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                entries.append(json.loads(line))
    return entries


# ---------------------------------------------------------------------------
# Memory graph persistence
# ---------------------------------------------------------------------------

def _empty_graph() -> dict:
    return {
        "meta": {
            "version": 1,
            "last_compacted": "",
            "trace_count": 0,
        },
        "nodes": [],
        "edges": [],
        "id_counter": 1000,
    }


def load_memory_graph(memory_graph_path: Path | None = None) -> dict:
    """Load the canonical memory graph, or return an empty one."""
    target = Path(memory_graph_path) if memory_graph_path is not None else _MEMORY_GRAPH
    if not target.exists():
        return _empty_graph()
    with open(target, "r", encoding="utf-8") as f:
        return json.load(f)


def save_memory_graph(graph: dict, memory_graph_path: Path | None = None):
    """Save the canonical memory graph (atomic write via temp file)."""
    target = Path(memory_graph_path) if memory_graph_path is not None else _MEMORY_GRAPH
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(graph, f, indent=2)
    tmp.replace(target)


def _is_hallucinated_basin_node(nd: dict, id_start: int = 1000) -> bool:
    """
    Detect uncertified dream-replay hallucination loops where a `basin:<rhoMax>:*`
    trace recorded another `id >= 1000` memory node hijacking `rhoMaxId`.
    Never flags Lean-4.36.0-certified morphogenic ensembles or AMB theorem nodes.
    """
    if nd.get("ensemble_id") or nd.get("lean_theorem"):
        return False
    lbl = str(nd.get("label", ""))
    if lbl.startswith("basin:"):
        parts = lbl.split(":")
        if len(parts) >= 2:
            try:
                if int(parts[1]) >= id_start:
                    return True
            except ValueError:
                pass
    for tag in nd.get("tags", []):
        if isinstance(tag, str) and tag.startswith("rhoMax:"):
            try:
                if int(tag.split(":", 1)[1]) >= id_start:
                    return True
            except ValueError:
                pass
    return False


# ---------------------------------------------------------------------------
# Compaction
# ---------------------------------------------------------------------------

def compact(
    *,
    force: bool = False,
    quarantine_hallucinations: bool = True,
    traces_dir: Path | None = None,
    memory_graph_path: Path | None = None,
) -> dict:
    """
    Rebuild memory_graph.json from all trace files.

    Applies traces in timestamp order, quarantines legacy `rhoMax >= 1000`
    self-hallucination basin loops, deduplicates parallel `(from_id, to_id, kind)`
    edges, and preserves `memory -> core (1..140)` edges under `max_nodes` pruning.
    """
    _ = force
    cfg = _load_config()
    limits = cfg.get("memory_limits", {})
    max_nodes = limits.get("max_memory_nodes", 500)
    max_edges = limits.get("max_memory_edges", 2000)
    conf_floor = limits.get("memory_confidence_floor", 0.05)
    id_start = int(limits.get("memory_node_id_start", 1000))

    t_dir = Path(traces_dir) if traces_dir is not None else _TRACES_DIR
    t_dir.mkdir(parents=True, exist_ok=True)
    all_entries: list[dict] = []
    for tf in sorted(t_dir.glob("*_traces.jsonl")):
        with open(tf, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    all_entries.append(json.loads(line))

    # Sort by timestamp
    all_entries.sort(key=lambda e: e.get("ts", ""))

    # Replay traces to build the graph
    nodes_by_id: dict[int, dict] = {}
    ensemble_label_to_id: dict[tuple[str, str], int] = {}
    edges: list[dict] = []
    id_counter = id_start

    for entry in all_entries:
        action = entry.get("action", "")

        if action == "add":
            node_data = entry.get("node")
            if node_data:
                nid = int(node_data.get("id", id_counter))
                if nid >= id_counter:
                    id_counter = nid + 1
                ens_id = str(node_data.get("ensemble_id", "") or "")
                lbl = str(node_data.get("label", "") or "")
                if ens_id and lbl:
                    old_nid = ensemble_label_to_id.get((ens_id, lbl))
                    if old_nid is not None and old_nid != nid:
                        nodes_by_id.pop(old_nid, None)
                        edges = [
                            e for e in edges
                            if e.get("from_id", e.get("from")) != old_nid
                            and e.get("to_id", e.get("to")) != old_nid
                        ]
                    ensemble_label_to_id[(ens_id, lbl)] = nid
                nodes_by_id[nid] = dict(node_data)
            for ed in entry.get("edges", []):
                edges.append(dict(ed))

        elif action == "reinforce":
            node_data = entry.get("node")
            if node_data:
                nid = node_data.get("id")
                if nid in nodes_by_id:
                    nodes_by_id[nid]["confidence"] = max(
                        nodes_by_id[nid].get("confidence", 0),
                        node_data.get("confidence", 0.5),
                    )
                    nodes_by_id[nid]["last_reinforced"] = entry.get("ts", "")
                    nodes_by_id[nid]["miss_count"] = 0

        elif action == "decay":
            node_data = entry.get("node")
            if node_data:
                nid = node_data.get("id")
                if nid in nodes_by_id:
                    rate = node_data.get("decay_rate", 0.02)
                    nodes_by_id[nid]["confidence"] = max(
                        0, nodes_by_id[nid].get("confidence", 0) - rate
                    )
                    nodes_by_id[nid]["miss_count"] = nodes_by_id[nid].get("miss_count", 0) + 1

        elif action == "remove":
            node_data = entry.get("node")
            if node_data:
                nid = node_data.get("id")
                nodes_by_id.pop(nid, None)
                edges = [
                    e for e in edges
                    if e.get("from_id") != nid and e.get("to_id") != nid
                    and e.get("from") != nid and e.get("to") != nid
                ]

    # Prune below confidence floor AND quarantine self-referential rhoMax >= 1000 hallucination loops
    pruned_ids: set[int] = set()
    quarantined_ids: set[int] = set()
    for nid, nd in list(nodes_by_id.items()):
        if nd.get("confidence", 0) < conf_floor:
            pruned_ids.add(nid)
            del nodes_by_id[nid]
        elif quarantine_hallucinations and _is_hallucinated_basin_node(nd, id_start=id_start):
            quarantined_ids.add(nid)
            del nodes_by_id[nid]

    removed_all = pruned_ids | quarantined_ids

    def _valid_endpoint(eid: Any, allowed_mem_ids: set[int]) -> bool:
        return (isinstance(eid, int) and 0 < eid < id_start) or (eid in allowed_mem_ids)

    live_mem_ids = set(nodes_by_id.keys())
    edges = [
        e for e in edges
        if e.get("from_id", e.get("from")) not in removed_all
        and e.get("to_id", e.get("to")) not in removed_all
        and _valid_endpoint(e.get("from_id", e.get("from")), live_mem_ids)
        and _valid_endpoint(e.get("to_id", e.get("to")), live_mem_ids)
    ]

    # Deduplicate parallel (from_id, to_id, kind) edges (latest trace wins instead of 4x conductance stacking)
    dedup_edges_map: dict[tuple[Any, Any, str], dict] = {}
    for e in edges:
        u = e.get("from_id", e.get("from"))
        v = e.get("to_id", e.get("to"))
        k = str(e.get("kind", "memory"))
        norm_e = dict(e)
        norm_e["from_id"] = u
        norm_e["to_id"] = v
        norm_e.pop("from", None)
        norm_e.pop("to", None)
        norm_e["kind"] = k
        dedup_edges_map[(u, v, k)] = norm_e
    edges = list(dedup_edges_map.values())

    # Enforce limits (keep highest confidence; preserve core endpoints 1..999!)
    if len(nodes_by_id) > max_nodes:
        sorted_nodes = sorted(
            nodes_by_id.values(),
            key=lambda n: (bool(n.get("lean_theorem")), n.get("confidence", 0)),
            reverse=True,
        )
        keep_ids = {n["id"] for n in sorted_nodes[:max_nodes]}
        nodes_by_id = {nid: nd for nid, nd in nodes_by_id.items() if nid in keep_ids}
        edges = [
            e for e in edges
            if _valid_endpoint(e.get("from_id", e.get("from")), keep_ids)
            and _valid_endpoint(e.get("to_id", e.get("to")), keep_ids)
        ]

    if len(edges) > max_edges:
        edges = edges[-max_edges:]

    # Build final graph
    graph = {
        "meta": {
            "version": 2,
            "last_compacted": datetime.now(timezone.utc).isoformat(),
            "trace_count": len(all_entries),
            "pruned_low_confidence": len(pruned_ids),
            "quarantined_hallucinations": len(quarantined_ids),
        },
        "nodes": list(nodes_by_id.values()),
        "edges": edges,
        "id_counter": id_counter,
    }

    save_memory_graph(graph, memory_graph_path=memory_graph_path)
    print(
        f"  [COMPACT] {len(nodes_by_id)} nodes, {len(edges)} edges, "
        f"{len(all_entries)} traces processed, {len(pruned_ids)} pruned, "
        f"{len(quarantined_ids)} hallucinations quarantined"
    )
    return graph


def next_node_id(memory_graph_path: Path | None = None) -> int:
    """Get the next available memory node ID."""
    graph = load_memory_graph(memory_graph_path=memory_graph_path)
    return graph.get("id_counter", 1000)


def memory_stats() -> dict:
    """Return summary statistics about the memory graph."""
    graph = load_memory_graph()
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    confidences = [n.get("confidence", 0) for n in nodes]
    return {
        "node_count": len(nodes),
        "edge_count": len(edges),
        "avg_confidence": sum(confidences) / len(confidences) if confidences else 0,
        "min_confidence": min(confidences) if confidences else 0,
        "max_confidence": max(confidences) if confidences else 0,
        "id_counter": graph.get("id_counter", 1000),
        "last_compacted": graph.get("meta", {}).get("last_compacted", "never"),
        "trace_files": len(list(_TRACES_DIR.glob("*_traces.jsonl"))) if _TRACES_DIR.exists() else 0,
    }
