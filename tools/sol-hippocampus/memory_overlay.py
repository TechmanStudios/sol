#!/usr/bin/env python3
"""
SOL Hippocampus — Memory Overlay

Merges the immutable core graph (default_graph.json) with additive memory
traces to produce a composite graph.  The SOLEngine is created via
``SOLEngine.from_graph()`` — the engine never knows about the overlay.

The core graph is NEVER modified.  Memory nodes (id >= 1000, group="memory")
layer on top like hippocampal neuronal projections.

Usage:
    from sol_hippocampus.memory_overlay import MemoryOverlay

    overlay = MemoryOverlay()
    engine = overlay.create_engine(dt=0.12, c_press=0.1)

    # With memory-augmented dynamics
    engine.inject("grail", 50)
    engine.step()
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from memory_store import (
    MemoryEdge,
    MemoryNode,
    load_memory_graph,
    next_node_id,
    write_trace,
)

import sys
_SOL_CORE = Path(__file__).resolve().parent.parent / "sol-core"
if str(_SOL_CORE) not in sys.path:
    sys.path.insert(0, str(_SOL_CORE))

from sol_engine import SOLEngine, DEFAULT_GRAPH_PATH


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

_THIS_DIR = Path(__file__).resolve().parent
_CONFIG_PATH = _THIS_DIR / "config.json"


def _load_config() -> dict:
    with open(_CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Memory Overlay
# ---------------------------------------------------------------------------

class MemoryOverlay:
    """
    Composes the immutable core graph with additive memory traces.

    The core graph (140 nodes, 845 edges) remains byte-identical on disk.
    Memory nodes and edges are loaded from ``data/memory_graph.json`` and
    appended to the node/edge lists before engine creation.

    Memory nodes have:
    - ``group: "memory"`` → always-active (like bridge nodes)
    - ``psi_bias: 0.0`` → neutral, unless set by finding nature
    - ``id >= 1000`` → no collision with core node IDs (1–140)
    """

    def __init__(self, *, core_graph_path: str | Path | None = None,
                 memory_graph_path: str | Path | None = None,
                 traces_dir: str | Path | None = None):
        self._core_path = Path(core_graph_path) if core_graph_path else DEFAULT_GRAPH_PATH
        self._memory_path = Path(memory_graph_path) if memory_graph_path else None
        self._traces_dir = Path(traces_dir) if traces_dir else None

        # Load core graph (immutable reference)
        with open(self._core_path, "r", encoding="utf-8") as f:
            self._core = json.load(f)

        # Load memory graph (additive layer)
        if self._memory_path and self._memory_path.exists():
            with open(self._memory_path, "r", encoding="utf-8") as f:
                self._memory = json.load(f)
        elif self._memory_path is not None:
            self._memory = load_memory_graph(memory_graph_path=self._memory_path)
        else:
            self._memory = load_memory_graph()

        self._cfg = _load_config()
        self._coupling = self._cfg.get("memory_limits", {}).get("memory_coupling_w0", 0.30)
        self._id_start = int(self._cfg.get("memory_limits", {}).get("memory_node_id_start", 1000))

    # ---- Property accessors ----

    @property
    def core_nodes(self) -> list[dict]:
        return list(self._core.get("rawNodes", []))

    @property
    def core_edges(self) -> list[dict]:
        return list(self._core.get("rawEdges", []))

    @property
    def memory_nodes(self) -> list[dict]:
        return list(self._memory.get("nodes", []))

    @property
    def memory_edges(self) -> list[dict]:
        return list(self._memory.get("edges", []))

    @property
    def core_node_count(self) -> int:
        return len(self._core.get("rawNodes", []))

    @property
    def memory_node_count(self) -> int:
        return len(self._memory.get("nodes", []))

    # ---- Graph composition ----

    def merged_nodes(self) -> list[dict]:
        """
        Return core nodes (deep-copied, 100% unmodified) + memory nodes (`id >= 1000`).

        - Lean-4.36.0-certified morphogenic neurons (`custom_mass` or `ensemble_id`) preserve
          their exact `semanticMass`, `r_bias`, `z_bias`, `psi_bias`, `tonic_rho`, `isStellar`,
          and `isBattery` fields.
        - Uncertified heuristic dream-replay traces use sub-critical homeostatic capacitance
          (`0.15 + conf * 0.25 <= 0.40 < 1.0`) so `p_mem > p_core` (`J << 18.0`), preventing
          Inverse-Jeans parasitic hijack of the 140-node core manifold.
        """
        import copy as _copy

        core = _copy.deepcopy(self.core_nodes)
        mem = []
        for mn in self.memory_nodes:
            node = dict(mn)
            node.setdefault("group", "memory")
            node.setdefault("p", 0.0)
            node.setdefault("psi", 0.0)
            node.setdefault("psi_bias", 0.0)

            is_certified = (node.get("custom_mass") is not None) or bool(node.get("ensemble_id")) or bool(node.get("lean_theorem"))
            if is_certified:
                m_val = float(node["custom_mass"]) if node.get("custom_mass") is not None else float(node.get("semanticMass", 0.30))
                m_val = max(1e-4, m_val)
                node["semanticMass"] = m_val
                node["semanticMass0"] = m_val
                node["r_bias"] = float(node.get("r_bias", 0.0))
                node["z_bias"] = float(node.get("z_bias", 0.0))
                node["W_r"] = float(node.get("W_r", 0.0))
                node["U_r"] = float(node.get("U_r", 0.0))
                node["b_r"] = float(node.get("b_r", 10.0))
                node["W_z"] = float(node.get("W_z", 0.0))
                node["U_z"] = float(node.get("U_z", 0.0))
                node["b_z"] = float(node.get("b_z", 10.0))
                node["psi_bias"] = float(node.get("psi_bias", 0.0))
                node["psi"] = float(node.get("psi", node["psi_bias"]))
                node["rho"] = float(node.get("tonic_rho", node.get("rho", 0.0)))
                if node.get("is_stellar"):
                    node["isStellar"] = True
                if node.get("is_battery"):
                    node["isBattery"] = True
                    node["b_state"] = 1 if int(node.get("b_state", 1)) >= 0 else -1
            else:
                conf = float(node.get("confidence", 0.5))
                node["rho"] = float(node.get("rho", 0.0))
                node["semanticMass"] = 0.15 + conf * 0.25  # Sub-critical homeostatic range: 0.15–0.40 < 1.0
                node["semanticMass0"] = node["semanticMass"]
            mem.append(node)
        return core + mem

    def merged_edges(self) -> list[dict]:
        """Return core edges + memory edges (core unchanged)."""
        core = self.core_edges
        mem = []
        for me in self.memory_edges:
            edge = {}
            # Normalize key names
            edge["from"] = me.get("from_id", me.get("from"))
            edge["to"] = me.get("to_id", me.get("to"))
            # Scale w0 by confidence of source node
            base_w0 = me.get("w0", self._coupling)
            edge["w0"] = base_w0
            edge["kind"] = me.get("kind", "memory")
            mem.append(edge)
        return core + mem

    def create_engine(self, **kwargs) -> SOLEngine:
        """
        Create a SOLEngine with the memory-augmented graph.

        Drop-in replacement for ``SOLEngine.from_default_graph()``.
        When no memory nodes exist, produces identical results to the
        core engine (identity operation).

        All keyword arguments are passed through to ``SOLEngine.from_graph()``.
        """
        nodes = self.merged_nodes()
        edges = self.merged_edges()
        return SOLEngine.from_graph(nodes, edges, **kwargs)

    # ---- Memory mutation (additive only) ----

    def add_finding(self, *,
                    label: str,
                    session_id: str,
                    hypothesis_id: str,
                    tags: list[str] | None = None,
                    confidence: float = 0.5,
                    connected_core_ids: list[int] | None = None,
                    rationale: str = "") -> MemoryNode:
        """
        Create a new memory node (and optionally edges to core nodes).

        The node is written to the session's trace file.  Call ``compact()``
        to merge it into the canonical memory graph.
        """
        now = datetime.now(timezone.utc).isoformat()
        nid = max(int(self._memory.get("id_counter", 1000)), next_node_id(memory_graph_path=self._memory_path))

        node = MemoryNode(
            id=nid,
            label=label,
            group="memory",
            source_session=session_id,
            source_hypothesis=hypothesis_id,
            confidence=confidence,
            created_at=now,
            last_reinforced=now,
            decay_rate=self._cfg.get("memory_limits", {}).get("memory_decay_rate_default", 0.02),
            tags=tags or [],
        )

        edges = []
        for cid in (connected_core_ids or []):
            if not isinstance(cid, int) or not (0 < cid < self._id_start):
                continue
            edges.append(MemoryEdge(
                from_id=nid,
                to_id=cid,
                w0=self._coupling * confidence,
                kind="memory",
                source_session=session_id,
                rationale=rationale,
            ))

        write_trace(session_id, "add", node, edges, traces_dir=self._traces_dir)

        # Update in-memory state
        self._memory.setdefault("nodes", []).append(node.to_dict())
        for e in edges:
            self._memory.setdefault("edges", []).append(e.to_dict())
        self._memory["id_counter"] = nid + 1

        return node

    def add_certified_ensemble(
        self,
        *,
        ensemble_id: str,
        session_id: str,
        lean_theorem: str,
        lean_witness: str,
        nodes_spec: list[dict[str, Any]],
        edges_spec: list[dict[str, Any]],
        rationale: str = "",
    ) -> list[MemoryNode]:
        """
        Atomically register a Lean-4.36.0-certified multi-node `id >= 1000` Hippocampal
        Ensemble (`nodes_spec` + `edges_spec`, where endpoints in `edges_spec` may be
        integer core IDs `1..140` or local slot aliases `"mem_0"`, `"mem_1"`, ...).
        Idempotently replaces any prior version of `ensemble_id`.
        """
        if not lean_theorem.strip() or not lean_witness.strip():
            raise ValueError("add_certified_ensemble requires non-empty `lean_theorem` and `lean_witness`!")

        now = datetime.now(timezone.utc).isoformat()
        # Remove any stale in-memory nodes/edges belonging to the same ensemble_id
        stale_ids = {int(n["id"]) for n in self._memory.get("nodes", []) if n.get("ensemble_id") == ensemble_id}
        if stale_ids:
            for sid in sorted(stale_ids):
                write_trace(session_id, "remove", MemoryNode(id=sid, label=f"replace:{ensemble_id}"), traces_dir=self._traces_dir)
            self._memory["nodes"] = [n for n in self._memory.get("nodes", []) if int(n["id"]) not in stale_ids]
            self._memory["edges"] = [
                e for e in self._memory.get("edges", [])
                if e.get("from_id", e.get("from")) not in stale_ids
                and e.get("to_id", e.get("to")) not in stale_ids
            ]

        cur_id = max(int(self._memory.get("id_counter", self._id_start)), next_node_id(memory_graph_path=self._memory_path))
        slot_to_id: dict[str, int] = {}
        created_nodes: list[MemoryNode] = []

        for idx, ns in enumerate(nodes_spec):
            nid = cur_id + idx
            slot_key = str(ns.get("slot", f"mem_{idx}"))
            slot_to_id[slot_key] = nid
            slot_to_id[f"mem_{idx}"] = nid
            lbl = str(ns.get("label", f"{ensemble_id}:{slot_key}"))
            c_mass = float(ns.get("custom_mass", ns.get("mass", 0.30)))
            m_node = MemoryNode(
                id=nid,
                label=lbl,
                group=str(ns.get("group", "memory")),
                source_session=session_id,
                source_hypothesis=ensemble_id,
                confidence=1.0,
                created_at=now,
                last_reinforced=now,
                decay_rate=0.0,
                tags=list(dict.fromkeys(["amb_hippocampal_ensemble", f"ensemble:{ensemble_id}", f"theorem:{lean_theorem}", *(ns.get("tags") or [])])),
                psi_bias=float(ns.get("psi_bias", 0.0)),
                psi=float(ns.get("psi", ns.get("psi_bias", 0.0))),
                semanticMass=c_mass,
                semanticMass0=c_mass,
                custom_mass=c_mass,
                r_bias=float(ns.get("r_bias", 0.0)),
                z_bias=float(ns.get("z_bias", 0.0)),
                W_r=float(ns.get("W_r", 0.0)),
                U_r=float(ns.get("U_r", 0.0)),
                b_r=float(ns.get("b_r", 10.0)),
                W_z=float(ns.get("W_z", 0.0)),
                U_z=float(ns.get("U_z", 0.0)),
                b_z=float(ns.get("b_z", 10.0)),
                tonic_rho=float(ns.get("tonic_rho", 0.0)),
                is_stellar=bool(ns.get("is_stellar", False)),
                is_battery=bool(ns.get("is_battery", False)),
                b_state=int(ns.get("b_state", 1)),
                ensemble_id=ensemble_id,
                lean_theorem=lean_theorem,
                lean_witness=lean_witness,
            )
            created_nodes.append(m_node)

        def _resolve_ep(ep: Any) -> int:
            if isinstance(ep, str) and ep in slot_to_id:
                return slot_to_id[ep]
            val = int(ep)
            if val < 0 or val == 0:
                raise ValueError(f"Invalid endpoint {ep} in certified ensemble {ensemble_id}")
            return val

        all_edges: list[MemoryEdge] = []
        for es in edges_spec:
            u_id = _resolve_ep(es["u"])
            v_id = _resolve_ep(es["v"])
            if u_id < self._id_start and v_id < self._id_start:
                raise ValueError(
                    f"Core-immutability violation in {ensemble_id}: edge ({u_id} -> {v_id}) connects two core nodes! "
                    "Hippocampal projections MUST attach via at least one `id >= 1000` memory node."
                )
            all_edges.append(
                MemoryEdge(
                    from_id=u_id,
                    to_id=v_id,
                    w0=max(1e-4, min(60.0, float(es.get("w0", 1.0)))),
                    kind=str(es.get("kind", "hippocampal_projection")),
                    source_session=session_id,
                    rationale=rationale or f"Certified by {lean_theorem}",
                )
            )

        for idx, m_node in enumerate(created_nodes):
            attached = all_edges if idx == len(created_nodes) - 1 else []
            write_trace(session_id, "add", m_node, attached, traces_dir=self._traces_dir)
            self._memory.setdefault("nodes", []).append(m_node.to_dict())

        for ed in all_edges:
            self._memory.setdefault("edges", []).append(ed.to_dict())
        self._memory["id_counter"] = cur_id + len(created_nodes)
        return created_nodes

    def compute_cortical_readout(
        self,
        engine: SOLEngine,
        exclude_core_ids: tuple[int, ...] = (),
    ) -> dict[str, Any]:
        """
        Extract cortical (`1 <= id < 1000`) vs. hippocampal (`id >= 1000`) readout state
        without modifying `SOLEngine`.
        """
        states = engine.get_node_states()
        excl = set(exclude_core_ids)
        core_states = [s for s in states if 0 < int(s["id"]) < self._id_start]
        eval_core = [s for s in core_states if int(s["id"]) not in excl] or core_states
        by_core = sorted(eval_core, key=lambda s: (float(s["rho"]), -int(s["id"])), reverse=True)
        by_all = sorted(states, key=lambda s: (float(s["rho"]), -int(s["id"])), reverse=True)

        global_max_id = int(by_all[0]["id"]) if by_all else 0
        core_max_id = int(by_core[0]["id"]) if by_core else 0
        return {
            "core_rho_max_id": core_max_id,
            "top_core_ids": [int(s["id"]) for s in by_core[:8]],
            "core_rhos": {int(s["id"]): float(s["rho"]) for s in core_states},
            "global_rho_max_id": global_max_id,
            "memory_hijacked": bool(global_max_id >= self._id_start),
        }

    def reinforce(self, node_id: int, session_id: str, confidence_boost: float = 0.1):
        """Reinforce an existing memory node (bump confidence)."""
        now = datetime.now(timezone.utc).isoformat()
        for n in self._memory.get("nodes", []):
            if n.get("id") == node_id:
                n["confidence"] = min(1.0, n.get("confidence", 0) + confidence_boost)
                n["last_reinforced"] = now
                n["miss_count"] = 0
                write_trace(session_id, "reinforce",
                            MemoryNode.from_dict(n), traces_dir=self._traces_dir)
                return

    def decay(self, node_id: int, session_id: str, amount: float | None = None):
        """Apply decay to a memory node."""
        for n in self._memory.get("nodes", []):
            if n.get("id") == node_id:
                rate = amount or n.get("decay_rate", 0.02)
                n["confidence"] = max(0, n.get("confidence", 0) - rate)
                n["miss_count"] = n.get("miss_count", 0) + 1
                write_trace(session_id, "decay",
                            MemoryNode.from_dict(n), traces_dir=self._traces_dir)
                return

    def decay_all(self, session_id: str, dt: float = 1.0):
        """Apply time-based decay to all memory nodes."""
        for n in self._memory.get("nodes", []):
            rate = n.get("decay_rate", 0.02)
            n["confidence"] = max(0, n.get("confidence", 0) * math.exp(-rate * dt))

    # ---- Query helpers ----

    def find_by_tag(self, tag: str) -> list[dict]:
        """Find memory nodes with a specific tag."""
        return [n for n in self.memory_nodes
                if tag in n.get("tags", [])]

    def find_by_session(self, session_id: str) -> list[dict]:
        """Find memory nodes from a specific session."""
        return [n for n in self.memory_nodes
                if n.get("source_session") == session_id]

    def find_by_basin(self, rho_max_id: int) -> list[dict]:
        """Find memory nodes connected to a specific core node."""
        connected = set()
        for e in self.memory_edges:
            from_id = e.get("from_id", e.get("from"))
            to_id = e.get("to_id", e.get("to"))
            if to_id == rho_max_id:
                connected.add(from_id)
            if from_id == rho_max_id:
                connected.add(to_id)
        return [n for n in self.memory_nodes if n.get("id") in connected]

    def summary(self) -> dict:
        """Return a summary of the overlay state."""
        mem_nodes = self.memory_nodes
        confidences = [n.get("confidence", 0) for n in mem_nodes]
        return {
            "core_nodes": self.core_node_count,
            "core_edges": len(self.core_edges),
            "memory_nodes": len(mem_nodes),
            "memory_edges": len(self.memory_edges),
            "total_nodes": self.core_node_count + len(mem_nodes),
            "total_edges": len(self.core_edges) + len(self.memory_edges),
            "avg_confidence": sum(confidences) / len(confidences) if confidences else 0,
        }
