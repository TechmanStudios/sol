#!/usr/bin/env python3
"""
SOL-AMB Morphogenic Manifold Engine (`tools/sol-amb/sol_amb/manifold_morph_engine.py`)
=====================================================================================
High-bandwidth spatiotemporal tensor flow + parallel `gemini-4-carbon` / `gemini-4-neon`
evolutionary beam search (`AdaptiveBudgetGovernor`, `$0.50 - $1.00` target run window)
enabling Autopoietic Mathematical Bootstrapping (AMB) to **morph directly on live
in-memory SOL manifolds** via Lean 4.36.0 Proof-Carrying Manifold Morphisms (`K_0` +
mandatory existential non-vacuity witnesses):

  - Mission M1 (`M1_d20_deadzone_monopole_and_gate_resurrection`):
      Shatters the `d = 20.0` Collapse Dead-Zone `christ[2]`/`numis'om[7]` monopole
      (`LEDGER.md` `C15`, `C30`-`C33`, `C92`, `C120`), restoring multi-basin entropy
      and resurrecting a 100%-accurate 2-input non-self transport logic gate at `d = 20.0`.

  - Mission M2 (`M2_d5_synth_growth_inverse_jeans_homeostasis`):
      Resolves the `SynthSpawner` (`SYNTH_INITIAL_MASS = 10.0`) Inverse-Jeans Mass Paradox
      (`p = c_press * ln(1 + rho/m)` shrinks `10x` -> `J ~ 100 >> 18`) on the doubled
      `280`-node (`+140` synths) manifold, rescuing `d = 5.0` normalized parent-basin
      identity (`LEDGER.md` `C113`, `C115`, `C121`).

  - Mission M3 (`M3_manifold_group_analog_wormhole_codesign`):
      Morphs `ManifoldGroup` (`SemanticManifold` <-> `ProcessingManifold`) wormhole/gate
      conductances, memristive battery resonance drive, and micro-sequencer phase horizons
      in real `SOLEngine` RK4 execution, stacking multiplicatively on top of the 4-variable
      equational supercompiler while surviving `Neon` analog state/noise perturbations.

  - Mission M4 (`M4_embodied_5regime_autopoietic_packet_survival`):
      Embeds AMB *inside* a continuous 5-epoch 140-node simulation as external damping sweeps
      across Turbulent (`0.5`) -> Critical Flicker (`5.0`) -> Dead-Zone (`20.0`) ->
      Hot-Frozen Cavitation (`65.0`) -> Super-Extinction (`150.0`), morphing the manifold
      in-flight at every epoch transition to keep all `16/16` (`64/64` bits) 4-bit
      topological memory packets alive and decodable.
"""

from __future__ import annotations

import concurrent.futures
import copy
import json
import math
import sys
import threading
import time
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, FrozenSet, List, Optional, Sequence, Set, Tuple

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_SOL_SCRATCH = _SOL_ROOT / "scratch"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_RSI, _SOL_SCRATCH):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import agentic_inventor as sol_inventor
from hybrid_subsystem_framework import (
    Instruction,
    ManifoldGroup,
    MicroInstructionSequencer,
    ProcessingManifold,
    SemanticManifold,
    UniversalManifold,
)
from jeans_cosmology_experiment import SynthSpawner, apply_tractor_beam
from lumina_compiler import LuminaCompiler
from sol_engine import DEFAULT_GRAPH_PATH, SOLPhysics, compute_metrics, create_engine

from .frontier_discovery_lab import FreeFormLeanAuditReceipt, FreeFormLeanVerifier, SafeMathExpr
from .lean_kernel_ranger import LeanKernelRanger
from .llm_synthesizer import LLMJsonBackend, SolLLMBackend
from .realizer_dsl import (
    EXTENDED_SCHEMATIC_VARS,
    EquationalRewriteSpec,
    compile_equational_rewrite,
    compose_multi_rule_supercompiler,
    sanitize_identifier,
)


# ===========================================================================
# 1. Adaptive Run Budget Governor (True Thinking-Inclusive USD Window)
# ===========================================================================
@dataclass
class AdaptiveBudgetGovernor:
    """
    Governs multi-wave parallel neuro-symbolic exploration in true thinking-inclusive
    AI Studio USD (`[min_target_usd, max_target_usd]`, default `[$0.50, $1.25]`,
    `hard_cap_usd = $1.50`), halting immediately if a fatal quota circuit-breaker trips.
    """

    min_target_usd: float = 0.50
    max_target_usd: float = 1.25
    hard_cap_usd: float = 1.50
    estimated_wave_cost_usd: float = 0.22

    def has_fatal_quota(self, llm_obj: Any) -> bool:
        if llm_obj is None:
            return False
        return bool(getattr(llm_obj, "fatal_quota_error", None))

    def current_spend(self, llm_obj: Any) -> float:
        if llm_obj is None:
            return 0.0
        return float(getattr(llm_obj, "session_cost_usd", 0.0))

    def can_launch_wave(self, llm_obj: Any, force_if_unsolved: bool = False) -> bool:
        if self.has_fatal_quota(llm_obj):
            return False
        spend = self.current_spend(llm_obj)
        if spend >= self.hard_cap_usd:
            return False
        if force_if_unsolved:
            return (spend + 0.05) <= self.hard_cap_usd
        return (spend + self.estimated_wave_cost_usd) <= self.max_target_usd

    def needs_pareto_deepening(self, llm_obj: Any) -> bool:
        if self.has_fatal_quota(llm_obj):
            return False
        spend = self.current_spend(llm_obj)
        return spend < self.min_target_usd and (spend + self.estimated_wave_cost_usd) <= self.max_target_usd


# ===========================================================================
# 2. Declarative In-Memory Manifold Morphism Specifications
# ===========================================================================
MORPH_NODE_VARS: FrozenSet[str] = frozenset(
    {
        "node_id",
        "deg",
        "wdeg",
        "psi_bias",
        "base_mass",
        "is_synth",
        "is_monopole",
        "is_gate_input",
        "is_wormhole_dst",
        "is_spirit",
        "is_tech",
        "is_bridge",
        "parent_deg",
        "damping",
        "dt",
        "c_press",
    }
)

MORPH_EDGE_VARS: FrozenSet[str] = frozenset(
    {
        "w0",
        "deg_u",
        "deg_v",
        "same_group",
        "touches_monopole",
        "is_synth_edge",
        "is_tax",
        "damping",
    }
)

EMBODIED_EPOCH_VARS: FrozenSet[str] = frozenset(
    {
        "damping",
        "dt",
        "c_press",
        "rho",
        "deg",
        "wdeg",
        "is_carrier",
        "epoch_idx",
    }
)


@dataclass
class ManifoldMorphSpec:
    """
    Declarative Proof-Carrying Manifold Morphism applied exclusively to fresh
    in-memory `SOLPhysics` instances (leaving on-disk sacred files untouched).
    """

    morph_id: str
    hypothesis: str
    mass_expr: str
    r_bias_expr: str
    z_bias_expr: str
    psi_bias_shift_expr: str
    edge_scale_expr: str
    wormhole_edges: List[Dict[str, Any]] = field(default_factory=list)
    gate_config: Dict[str, Any] = field(default_factory=dict)
    lean_namespace: str = "AMB.Morph"
    lean_theorem_name: str = "thm_morph"
    lean_witness_name: str = "thm_morph_witness"
    lean_code: str = ""


def apply_manifold_morphism_in_memory(
    raw_nodes: Sequence[Dict[str, Any]],
    raw_edges: Sequence[Dict[str, Any]],
    spec: ManifoldMorphSpec,
    damping: float,
    dt: float = 0.12,
    c_press: float = 0.1,
    monopole_ids: FrozenSet[Any] = frozenset({2, 7, 22}),
    parent_deg_by_synth: Optional[Dict[Any, int]] = None,
    allow_z_bias: bool = True,
    max_wormholes: int = 4,
    rng_seed: int = 42,
) -> Tuple[SOLPhysics, Dict[str, float]]:
    """
    Clones `(raw_nodes, raw_edges)` in memory, compiles and applies `spec` via
    zero-`eval` `SafeMathExpr`, attaches up to `max_wormholes` sparse wormhole
    shortcuts, and returns `(morphed_physics, action_telemetry)`.
    """
    nodes_copy = [dict(n) for n in raw_nodes]
    edges_copy = [dict(e) for e in raw_edges]

    valid_ids = {n["id"] for n in nodes_copy}
    wh_added = 0
    wormhole_dst_ids: Set[Any] = set()
    gate_input_ids: Set[Any] = set(spec.gate_config.get("gate_inputs", ()))
    for wh in (spec.wormhole_edges or [])[:max_wormholes]:
        if not isinstance(wh, dict):
            continue
        u_id = wh.get("u")
        v_id = wh.get("v")
        if u_id in valid_ids and v_id in valid_ids and u_id != v_id:
            w_val = max(0.05, min(15.0, float(wh.get("w0", 1.5))))
            edges_copy.append(
                {
                    "from": u_id,
                    "to": v_id,
                    "w0": w_val,
                    "kind": "wormhole",
                    "background": False,
                }
            )
            wormhole_dst_ids.add(v_id)
            wh_added += 1

    phys, _ = create_engine(nodes_copy, edges_copy, rng_seed=rng_seed)

    deg_map: Dict[Any, int] = {n["id"]: 0 for n in phys.nodes}
    wdeg_map: Dict[Any, float] = {n["id"]: 0.0 for n in phys.nodes}
    for e in phys.edges:
        if e.get("background"):
            continue
        deg_map[e["from"]] = deg_map.get(e["from"], 0) + 1
        deg_map[e["to"]] = deg_map.get(e["to"], 0) + 1
        wdeg_map[e["from"]] = wdeg_map.get(e["from"], 0.0) + float(e["w0"])
        wdeg_map[e["to"]] = wdeg_map.get(e["to"], 0.0) + float(e["w0"])

    f_mass = SafeMathExpr(spec.mass_expr or "base_mass", MORPH_NODE_VARS)
    f_rbias = SafeMathExpr(spec.r_bias_expr or "0.0", MORPH_NODE_VARS)
    f_zbias = SafeMathExpr(spec.z_bias_expr or "0.0", MORPH_NODE_VARS)
    f_psishift = SafeMathExpr(spec.psi_bias_shift_expr or "0.0", MORPH_NODE_VARS)
    f_escale = SafeMathExpr(spec.edge_scale_expr or "1.0", MORPH_EDGE_VARS)

    masses: List[float] = []
    z_biases: List[float] = []
    r_biases: List[float] = []
    p_deg_lookup = parent_deg_by_synth or {}

    for n in phys.nodes:
        nid = n["id"]
        grp = n.get("group", "bridge")
        base_m = float(n.get("semanticMass", 1.0))
        pb = float(n.get("psi_bias", 0.0))
        is_syn = 1.0 if n.get("isSynth") or grp == "synth" else 0.0
        n_env = {
            "node_id": float(nid) if isinstance(nid, (int, float)) else 0.0,
            "deg": float(deg_map.get(nid, 0)),
            "wdeg": float(wdeg_map.get(nid, 0.0)),
            "psi_bias": pb,
            "base_mass": base_m,
            "is_synth": is_syn,
            "is_monopole": 1.0 if nid in monopole_ids else 0.0,
            "is_gate_input": 1.0 if nid in gate_input_ids else 0.0,
            "is_wormhole_dst": 1.0 if nid in wormhole_dst_ids else 0.0,
            "is_spirit": 1.0 if grp == "spirit" else 0.0,
            "is_tech": 1.0 if grp == "tech" else 0.0,
            "is_bridge": 1.0 if grp == "bridge" else 0.0,
            "parent_deg": float(p_deg_lookup.get(nid, deg_map.get(nid, 0))),
            "damping": float(damping),
            "dt": float(dt),
            "c_press": float(c_press),
        }
        new_m = max(0.15, min(250.0, f_mass.evaluate(n_env)))
        new_r = max(-15.0, min(15.0, f_rbias.evaluate(n_env)))
        new_z = max(-3.5, min(12.0, f_zbias.evaluate(n_env))) if allow_z_bias else 0.0
        psi_delta = max(-1.0, min(1.0, f_psishift.evaluate(n_env)))
        new_pb = max(-1.0, min(1.0, pb + psi_delta))

        n["semanticMass"] = new_m
        n["semanticMass0"] = new_m
        n["r_bias"] = new_r
        n["z_bias"] = new_z
        if not n.get("isBattery"):
            n["psi_bias"] = new_pb
            n["psi"] = new_pb

        masses.append(new_m)
        z_biases.append(new_z)
        r_biases.append(new_r)

    scales: List[float] = []
    for e in phys.edges:
        if e.get("kind") == "wormhole":
            continue
        u_id, v_id = e["from"], e["to"]
        nu, nv = phys.node_by_id[u_id], phys.node_by_id[v_id]
        e_env = {
            "w0": float(e["w0"]),
            "deg_u": float(deg_map.get(u_id, 0)),
            "deg_v": float(deg_map.get(v_id, 0)),
            "same_group": 1.0 if nu.get("group") == nv.get("group") else 0.0,
            "touches_monopole": 1.0 if (u_id in monopole_ids or v_id in monopole_ids) else 0.0,
            "is_synth_edge": 1.0 if e.get("kind") == "synth" else 0.0,
            "is_tax": 1.0 if e.get("kind") == "tax" else 0.0,
            "damping": float(damping),
        }
        sc = max(0.08, min(5.0, f_escale.evaluate(e_env)))
        e["w0"] = max(0.02, min(12.0, float(e["w0"]) * sc))
        scales.append(sc)

    phys.update_conductance()
    action_stats = {
        "mean_mass": round(sum(masses) / max(1, len(masses)), 4),
        "mean_abs_r_bias": round(sum(abs(x) for x in r_biases) / max(1, len(r_biases)), 4),
        "mean_abs_z_bias": round(sum(abs(x) for x in z_biases) / max(1, len(z_biases)), 4),
        "mean_edge_scale": round(sum(scales) / max(1, len(scales)), 4),
        "wormholes_added": float(wh_added),
    }
    return phys, action_stats


# ===========================================================================
# 3. Grown 280-Node Synth Manifold Builder (Fixing Legacy `from_idx` Binding)
# ===========================================================================
def build_doubled_280node_synth_manifold(
    raw_nodes: Sequence[Dict[str, Any]],
    raw_edges: Sequence[Dict[str, Any]],
    jcrit: float = 8.0,
    growth_steps: int = 60,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any], Dict[Any, int]]:
    """
    Runs `SynthSpawner` (`Jcrit = 8.0, blast` on `grail`) in memory to grow the
    140-node mesh into the 280-node doubled manifold (`140` parents + `140` synths),
    preserving `SYNTH_INITIAL_MASS = 10.0` while resetting dynamic `rho/p/flux` for
    clean post-growth basin probing.
    """
    phys, _ = create_engine(list(raw_nodes), list(raw_edges), rng_seed=42)
    phys.jeans_cfg["Jcrit"] = jcrit
    spawner = SynthSpawner(phys)
    phys.inject("grail", 200.0)

    for s in range(1, growth_steps + 1):
        phys.step(0.12, 0.1, 0.2)
        apply_tractor_beam(phys, 0.05)
        births = spawner.check_and_spawn(s)
        if births:
            for e in phys.edges:
                if "from_idx" not in e:
                    e["from_idx"] = phys.node_index_by_id.get(e["from"])
                    e["to_idx"] = phys.node_index_by_id.get(e["to"])
                    e["src_node"] = phys.node_by_id.get(e["from"])
                    e["dst_node"] = phys.node_by_id.get(e["to"])

    parent_by_synth: Dict[Any, Any] = {ev.synth_id: ev.parent_id for ev in spawner.events}
    orig_deg: Dict[Any, int] = {n["id"]: 0 for n in raw_nodes}
    for e in raw_edges:
        orig_deg[e["from"]] = orig_deg.get(e["from"], 0) + 1
        orig_deg[e["to"]] = orig_deg.get(e["to"], 0) + 1
    parent_deg_by_synth: Dict[Any, int] = {
        sid: orig_deg.get(pid, 1) for sid, pid in parent_by_synth.items()
    }

    grown_nodes: List[Dict[str, Any]] = []
    for n in phys.nodes:
        is_syn = bool(n.get("isSynth"))
        grp = n.get("group", "bridge")
        pb = 0.0 if is_syn else float(n.get("psi_bias", 1.0 if grp == "spirit" else (-1.0 if grp == "tech" else 0.0)))
        sm = float(SynthSpawner.SYNTH_INITIAL_MASS if is_syn else 1.0)
        grown_nodes.append(
            {
                "id": n["id"],
                "label": n["label"],
                "group": grp,
                "rho": 0.0,
                "p": 0.0,
                "psi": pb,
                "psi_bias": pb,
                "semanticMass": sm,
                "semanticMass0": sm,
                "isSynth": is_syn,
                "parentId": parent_by_synth.get(n["id"]),
                "isBattery": bool(n.get("isBattery", False)),
                "b_state": n.get("b_state", 1),
                "b_q": 0.0 if n.get("isBattery") else None,
                "b_charge": 0.0 if n.get("isBattery") else None,
            }
        )

    grown_edges: List[Dict[str, Any]] = []
    for e in phys.edges:
        if e.get("background"):
            continue
        grown_edges.append(
            {
                "from": e["from"],
                "to": e["to"],
                "w0": float(e.get("w0", 1.0)),
                "kind": e.get("kind"),
                "background": False,
            }
        )

    stats = {
        "original_nodes": len(raw_nodes),
        "grown_nodes": len(grown_nodes),
        "grown_edges": len(grown_edges),
        "synths_spawned": len(spawner.events),
        "synth_initial_mass": SynthSpawner.SYNTH_INITIAL_MASS,
        "parent_by_synth": parent_by_synth,
    }
    return grown_nodes, grown_edges, stats, parent_deg_by_synth


# ===========================================================================
# 4. Parallel Beam Worker Personas & Schemas
# ===========================================================================
WORKER_PERSONAS: Tuple[Tuple[str, float, str], ...] = (
    (
        "riemannian_metric_architect",
        0.20,
        "Focus primarily on Riemannian capacitance / semanticMass field reshaping (`p = c_press * ln(1 + rho/m)`) and clean exact Nat/Int Lean 4.36.0 proofs.",
    ),
    (
        "gauge_gate_waveguide_theorist",
        0.35,
        "Focus on pressure-reset gate modulation (`r_bias`), belief waveguides (`psi_bias`), and phase-locked transport dynamics.",
    ),
    (
        "topological_wormhole_surgeon",
        0.45,
        "Focus on selective edge-conductance re-weighting and sparse strategic wormhole shortcuts breaking hub monopoles.",
    ),
    (
        "nonlinear_pareto_synthesizer",
        0.55,
        "Combine degree-normalized capacitance, gate modulation, and conductance pruning to maximize Pareto efficiency and noise margin.",
    ),
)

MORPH_SYSTEM_PROMPT = """You are an autonomous Riemannian Manifold Physicist and Core Lean 4.36.0 Prover inside the SOL-AMB Morphogenic Manifold Engine.
You receive multi-tick spatiotemporal manifold tensors from `SOLEngine` and synthesize a Proof-Carrying Manifold Morphism reshaping an in-memory manifold alongside a non-vacuous Core Lean 4.36.0 theorem + existential witness.

REASONING EFFICIENCY RULE:
Keep internal reasoning focused and concise (< 2,500 thinking tokens). Commit directly to clean closed-form math expressions and compact Core Lean 4.36.0 `Nat`/`Int`/`Bool` proofs (`omega`, `decide`, `simp`).

STRICT RULES:
1. All math expression fields MUST be single pure Python math expressions over ONLY the allowed variables listed in the prompt, numeric literals, `+`, `-`, `*`, `/`, `**`, comparisons, `and`/`or`/`not`, `A if COND else B`, and `exp`, `log`, `log1p`, `sqrt`, `tanh`, `cos`, `sin`, `abs`, `max`, `min`.
2. `lean_code` MUST compile in Core Lean 4.36.0 (`import AMB` is prepended; NO Mathlib!).
   - Zero `sorry`, `admit`, `axiom`, `opaque`, `unsafe`, `extern`, `implemented_by`, or block comments `/- -/` (`--` comments only).
   - Declare at least one domain `def` inside `namespace <lean_namespace> ... end <lean_namespace>`.
   - Declare universal `theorem <lean_theorem_name>` referencing your `def` (never `True` or `X = X`).
   - Declare existential `theorem <lean_witness_name> : ∃ ..., ...` referencing your `def` proving non-vacuous satisfiability.
3. Return ONLY valid JSON matching the schema.
"""

STAGE_A_PHYSICS_SYSTEM_PROMPT = """You are an autonomous Riemannian Manifold Physicist inside the SOL-AMB Morphogenic Manifold Engine (Stage A: Fast Physics Morphism Proposal).
You receive multi-tick spatiotemporal manifold tensors from `SOLEngine` and synthesize ONLY the physical manifold morphism configuration and concise `scientific_hypothesis` (NO Lean code in Stage A—empirical winners advance to Stage B Lean 4.36.0 formalization).

STRICT RULES:
1. Keep internal thinking brief and analytical; output compact JSON immediately.
2. Any math expression fields MUST be single pure Python math expressions over ONLY the allowed variables listed in the prompt, numeric literals, `+`, `-`, `*`, `/`, `**`, comparisons, `and`/`or`/`not`, `A if COND else B`, and `exp`, `log`, `log1p`, `sqrt`, `tanh`, `cos`, `sin`, `abs`, `max`, `min`.
3. Return ONLY valid JSON matching the Stage A schema.
"""

STAGE_B_LEAN_SYSTEM_PROMPT = """You are a Core Lean 4.36.0 Formal Proof Engineer inside the SOL-AMB Morphogenic Manifold Engine (Stage B: Formalizing an Empirically Verified Manifold Morphism).
The candidate manifold morphism has ALREADY PASSED live `SOLEngine` PDE evaluation and `gemini-4-neon` adversarial perturbation checks! Your sole task is to formalize its core physical invariant as a clean, fast-compiling Core Lean 4.36.0 module.

STRICT RULES (`K_0` 5-Layer Non-Vacuity Gate):
1. Keep internal thinking concise; prefer scaled integer (`Nat`) arithmetic and `omega` / `decide` / `simp` tactics that compile in < 0.5s in Core Lean 4.36.0 (`import AMB` is prepended automatically; NO Mathlib imports or Mathlib tactics like `ring`, `linarith`, `norm_num`, or `tauto`!).
2. Zero `sorry`, `admit`, `axiom`, `opaque`, `unsafe`, `extern`, `implemented_by`, `macro`, `elab`, `syntax`, or block comments `/- ... -/` (use `--` single-line comments only!).
3. Inside `namespace <lean_namespace> ... end <lean_namespace>`:
   - Declare at least one domain `def` modeling the physical invariant / margin / gate separation.
   - Declare universal `theorem <lean_theorem_name>` with typed parameters referencing your `def` and proving a non-trivial inequality or conjunction (never bare `True` or `X = X`).
   - Declare existential witness `theorem <lean_witness_name> : ∃ ..., ...` referencing your `def` and instantiated with concrete numbers proving the hypotheses and conclusion are non-vacuously inhabited.
4. Return ONLY valid JSON matching the Stage B Lean schema.
"""

_LEAN_SCHEMA_FIELDS: Tuple[str, ...] = (
    "lean_namespace",
    "lean_theorem_name",
    "lean_witness_name",
    "lean_code",
)

LEAN_FORMALIZATION_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lean_namespace": {"type": "string"},
        "lean_theorem_name": {"type": "string"},
        "lean_witness_name": {"type": "string"},
        "lean_code": {"type": "string"},
    },
    "required": list(_LEAN_SCHEMA_FIELDS),
}


def _strip_lean_fields_from_schema(schema: Dict[str, Any]) -> Dict[str, Any]:
    """Derive Stage A physics-only JSON schema by stripping Stage B Lean fields."""
    props = {k: v for k, v in schema.get("properties", {}).items() if k not in _LEAN_SCHEMA_FIELDS}
    reqs = [k for k in schema.get("required", []) if k not in _LEAN_SCHEMA_FIELDS]
    return {
        "type": "object",
        "properties": props,
        "required": reqs,
    }

M1_M2_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "scientific_hypothesis": {"type": "string"},
        "mass_expr": {"type": "string"},
        "r_bias_expr": {"type": "string"},
        "z_bias_expr": {"type": "string"},
        "psi_bias_shift_expr": {"type": "string"},
        "edge_scale_expr": {"type": "string"},
        "wormhole_edges": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "u": {"type": "integer"},
                    "v": {"type": "integer"},
                    "w0": {"type": "number"},
                },
                "required": ["u", "v", "w0"],
            },
        },
        "gate_in_a": {"type": "integer"},
        "gate_in_b": {"type": "integer"},
        "gate_amp": {"type": "number"},
        "lean_namespace": {"type": "string"},
        "lean_theorem_name": {"type": "string"},
        "lean_witness_name": {"type": "string"},
        "lean_code": {"type": "string"},
    },
    "required": [
        "scientific_hypothesis",
        "mass_expr",
        "r_bias_expr",
        "z_bias_expr",
        "psi_bias_shift_expr",
        "edge_scale_expr",
        "wormhole_edges",
        "lean_namespace",
        "lean_theorem_name",
        "lean_witness_name",
        "lean_code",
    ],
}

M3_ANALOG_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "scientific_hypothesis": {"type": "string"},
        "wormhole_w0": {"type": "number"},
        "alu_gate_w0": {"type": "number"},
        "resonance_drive": {"type": "number"},
        "psi_relax_base": {"type": "number"},
        "load_open_steps": {"type": "integer"},
        "load_close_steps": {"type": "integer"},
        "store_open_steps": {"type": "integer"},
        "store_close_steps": {"type": "integer"},
        "alu_open_steps": {"type": "integer"},
        "alu_settle_steps": {"type": "integer"},
        "copy_open_steps": {"type": "integer"},
        "copy_close_steps": {"type": "integer"},
        "lean_namespace": {"type": "string"},
        "lean_theorem_name": {"type": "string"},
        "lean_witness_name": {"type": "string"},
        "lean_code": {"type": "string"},
    },
    "required": [
        "scientific_hypothesis",
        "wormhole_w0",
        "alu_gate_w0",
        "resonance_drive",
        "psi_relax_base",
        "load_open_steps",
        "load_close_steps",
        "store_open_steps",
        "store_close_steps",
        "alu_open_steps",
        "alu_settle_steps",
        "copy_open_steps",
        "copy_close_steps",
        "lean_namespace",
        "lean_theorem_name",
        "lean_witness_name",
        "lean_code",
    ],
}

M4_EMBODIED_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "scientific_hypothesis": {"type": "string"},
        "carrier_nodes": {
            "type": "array",
            "items": {"type": "integer"},
        },
        "epoch_mass_expr": {"type": "string"},
        "epoch_z_bias_expr": {"type": "string"},
        "epoch_r_bias_expr": {"type": "string"},
        "pre_ignite_carriers": {"type": "boolean"},
        "lean_namespace": {"type": "string"},
        "lean_theorem_name": {"type": "string"},
        "lean_witness_name": {"type": "string"},
        "lean_code": {"type": "string"},
    },
    "required": [
        "scientific_hypothesis",
        "carrier_nodes",
        "epoch_mass_expr",
        "epoch_z_bias_expr",
        "epoch_r_bias_expr",
        "pre_ignite_carriers",
        "lean_namespace",
        "lean_theorem_name",
        "lean_witness_name",
        "lean_code",
    ],
}

NEON_PERTURB_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "attack_summary": {"type": "string"},
        "perturbations": {
            "type": "array",
            "items": {"type": "object"},
        },
    },
    "required": ["attack_summary", "perturbations"],
}


@dataclass
class CandidateWaveEvaluation:
    wave_index: int
    worker_index: int
    persona: str
    proposer_model: str
    falsifier_model: str
    hypothesis: str
    morphism_config: Dict[str, Any]
    empirical_passed: bool
    pareto_score: float
    empirical_metrics: Dict[str, Any]
    counterexamples: List[Dict[str, Any]]
    lean_approved: bool
    lean_theorem_full_name: str
    lean_witness_full_name: str
    lean_axioms: List[str]
    lean_witness_axioms: List[str]
    lean_latency_sec: float
    lean_diagnostics_excerpt: str
    lean_code: str

    @property
    def fully_verified(self) -> bool:
        return self.empirical_passed and self.lean_approved


@dataclass
class MorphogenicMissionReport:
    mission_id: str
    title: str
    solved: bool
    waves_executed: int
    candidates_evaluated: int
    baseline_metrics: Dict[str, Any]
    best_pareto_score: float
    pareto_progression: List[float]
    winning_persona: str
    winning_hypothesis: str
    winning_morphism: Dict[str, Any]
    winning_metrics: Dict[str, Any]
    lean_namespace: str
    lean_theorem_full_name: str
    lean_witness_full_name: str
    lean_axioms: List[str]
    lean_witness_axioms: List[str]
    lean_code: str
    wave_history: List[CandidateWaveEvaluation] = field(default_factory=list)


@dataclass
class MorphogenicEngineReport:
    timestamp_utc: str
    wall_clock_sec: float
    sacred_hashes_intact: bool
    workers_parallelism: int
    budget_target_window_usd: Tuple[float, float]
    total_missions: int
    missions_solved: int
    pareto_deepening_waves_run: int
    llm_telemetry: Dict[str, Any]
    missions: List[MorphogenicMissionReport]


# ===========================================================================
# 5. Parallel SOL-AMB Morphogenic Manifold Engine
# ===========================================================================
class SOLMorphogenicManifoldEngine:
    def __init__(
        self,
        carbon_backend: Optional[LLMJsonBackend] = None,
        neon_backend: Optional[LLMJsonBackend] = None,
        kernel_ranger: Optional[LeanKernelRanger] = None,
        governor: Optional[AdaptiveBudgetGovernor] = None,
        max_workers: int = 4,
        max_waves_per_mission: int = 3,
        verbose: bool = True,
    ) -> None:
        self.ranger = kernel_ranger or LeanKernelRanger()
        self.verifier = FreeFormLeanVerifier(self.ranger)
        self._lean_subprocess_lock = threading.Lock()
        self.governor = governor or AdaptiveBudgetGovernor()
        self.max_workers = max(1, min(6, int(max_workers)))
        self.max_waves_per_mission = max(1, int(max_waves_per_mission))
        self.verbose = verbose

        if carbon_backend is not None and neon_backend is not None:
            self.carbon = carbon_backend
            self.neon = neon_backend
            self._shared_llm = getattr(carbon_backend, "llm", None)
        else:
            c_back = SolLLMBackend(verbose=verbose, role_model_override="gemini-4-carbon")
            n_back = SolLLMBackend(
                llm=c_back.llm,
                verbose=verbose,
                role_model_override="gemini-4-neon",
            )
            self.carbon = carbon_backend or c_back
            self.neon = neon_backend or n_back
            self._shared_llm = c_back.llm

        with open(DEFAULT_GRAPH_PATH, "r", encoding="utf-8") as f:
            g = json.load(f)
        self.raw_nodes: List[Dict[str, Any]] = g["rawNodes"]
        self.raw_edges: List[Dict[str, Any]] = g["rawEdges"]

        self.deg_by_id: Dict[int, int] = {n["id"]: 0 for n in self.raw_nodes}
        self.wdeg_by_id: Dict[int, float] = {n["id"]: 0.0 for n in self.raw_nodes}
        for e in self.raw_edges:
            w = float(e.get("w0", 0.70 if e.get("kind") == "tax" else 1.0))
            self.deg_by_id[e["from"]] += 1
            self.deg_by_id[e["to"]] += 1
            self.wdeg_by_id[e["from"]] += w
            self.wdeg_by_id[e["to"]] += w

        sorted_ids = sorted([n["id"] for n in self.raw_nodes], key=lambda x: (self.deg_by_id[x], x), reverse=True)
        self.rep40_ids: List[int] = sorted(set(sorted_ids[:14] + sorted_ids[63:77] + sorted_ids[-14:]))[:40]
        self.rep30_ids: List[int] = sorted(set(sorted_ids[:10] + sorted_ids[65:75] + sorted_ids[-10:]))[:30]

    def _verify_lean_threadsafe(
        self, ns: str, thm: str, wit: str, code: str
    ) -> Tuple[FreeFormLeanAuditReceipt, str]:
        ns_clean = ".".join(
            sanitize_identifier(seg, prefix="NS") for seg in (ns or "AMB.Morph").split(".") if seg.strip()
        )
        raw = (code or "").strip()
        if raw.startswith("```"):
            lines = raw.splitlines()[1:]
            if lines and lines[-1].strip().startswith("```"):
                lines = lines[:-1]
            raw = "\n".join(lines).strip()
        import re as _re

        wrapped = raw if _re.search(rf"\bnamespace\s+{_re.escape(ns_clean)}\b", raw) else f"namespace {ns_clean}\n\n{raw}\n\nend {ns_clean}"
        with self._lean_subprocess_lock:
            receipt = self.verifier.verify_freeform_discovery(
                lean_namespace=ns_clean,
                theorem_name=thm,
                witness_name=wit,
                lean_code=wrapped,
            )
        return receipt, wrapped

    def _has_fatal_quota(self) -> bool:
        if self.governor.has_fatal_quota(self._shared_llm):
            return True
        for b in (self.carbon, self.neon):
            checker = getattr(b, "has_fatal_quota_error", None)
            if callable(checker) and checker():
                return True
        return False

    # -----------------------------------------------------------------------
    # Two-Stage "Physics-First, Proof-On-Winners" Parallel Wave Executor
    # -----------------------------------------------------------------------
    def _execute_parallel_wave(
        self,
        mission_id: str,
        wave_idx: int,
        base_prompt: str,
        schema: Dict[str, Any],
        default_ns: str,
        neon_instructions: str,
        evaluate_fn: Callable[
            [Dict[str, Any], List[Dict[str, Any]]],
            Tuple[bool, float, Dict[str, Any], List[Dict[str, Any]]],
        ],
        prior_best: Optional[CandidateWaveEvaluation] = None,
        prior_failures: Sequence[CandidateWaveEvaluation] = (),
        num_workers: Optional[int] = None,
    ) -> List[CandidateWaveEvaluation]:
        k_workers = min(self.max_workers, num_workers or self.max_workers)
        stage_a_schema = _strip_lean_fields_from_schema(schema)
        meaningful_failures = [f for f in prior_failures if f.morphism_config]

        # -------------------------------------------------------------------
        # STAGE A: Fast Parallel Physics Morphism Proposals (effort="low")
        # -------------------------------------------------------------------
        def _stage_a_worker(w_idx: int) -> Tuple[int, str, Optional[Dict[str, Any]], str, str]:
            persona_name, temp_val, persona_directive = WORKER_PERSONAS[w_idx % len(WORKER_PERSONAS)]
            if self._has_fatal_quota():
                return w_idx, persona_name, None, "Fatal quota circuit-breaker active", "skipped"

            p_lines = [
                base_prompt,
                f"\n=== STAGE A PARALLEL EXPLORER ROLE [{persona_name.upper()}] ===",
                persona_directive,
                "STAGE A NOTE: Propose ONLY `scientific_hypothesis` and the physical morphism configuration fields (no Lean proof yet).",
            ]
            if prior_best is not None:
                p_lines.append(
                    "\n=== CURRENT PARETO ELITE TO SURPASS (DEEPENING WAVE) ===\n"
                    f"Best Pareto Score so far: {prior_best.pareto_score:.4f}\n"
                    f"Elite Config: {json.dumps(prior_best.morphism_config)}\n"
                    f"Elite Metrics: {json.dumps(prior_best.empirical_metrics)}\n"
                    f"Residual Bottlenecks: {json.dumps(prior_best.counterexamples[:3])}\n"
                    "Propose a strictly higher-Pareto manifold morphism!"
                )
            elif meaningful_failures:
                own_fail = meaningful_failures[w_idx % len(meaningful_failures)]
                p_lines.append(
                    f"\n=== PRIOR WAVE PHYSICS DIAGNOSTICS TO REPAIR (Wave {own_fail.wave_index}) ===\n"
                    f"Empirical Passed: {own_fail.empirical_passed} | Metrics: {json.dumps(own_fail.empirical_metrics)}\n"
                    f"Counterexamples: {json.dumps(own_fail.counterexamples[:4])}\n"
                    "Repair the physical manifold morphism to eliminate every counterexample above!"
                )

            prop, prop_err, prop_model = self.carbon.complete_json_proposal(
                prompt="\n".join(p_lines),
                system=STAGE_A_PHYSICS_SYSTEM_PROMPT,
                schema=stage_a_schema,
                task="morphism_proposal",
                slot="reasoning",
                temperature=temp_val,
                reasoning_effort="low",
                max_tokens=4096,
            )
            return w_idx, persona_name, prop, prop_err, prop_model

        with concurrent.futures.ThreadPoolExecutor(max_workers=k_workers) as pool:
            futs = [pool.submit(_stage_a_worker, idx) for idx in range(k_workers)]
            stage_a_raw = [f.result() for f in futs]

        # Extract valid Stage A morphism configs
        parsed_candidates: List[Dict[str, Any]] = []
        for w_idx, persona_name, prop, prop_err, prop_model in stage_a_raw:
            if prop is None:
                parsed_candidates.append(
                    {
                        "w_idx": w_idx,
                        "persona": persona_name,
                        "prop": None,
                        "prop_err": prop_err,
                        "prop_model": prop_model,
                        "hyp": "",
                        "morph_cfg": {},
                    }
                )
                continue
            hyp = str(prop.get("scientific_hypothesis", "")).strip()
            morph_cfg = {
                k: v for k, v in prop.items() if k != "scientific_hypothesis" and k not in _LEAN_SCHEMA_FIELDS
            }
            parsed_candidates.append(
                {
                    "w_idx": w_idx,
                    "persona": persona_name,
                    "prop": prop,
                    "prop_err": "",
                    "prop_model": prop_model,
                    "hyp": hyp,
                    "morph_cfg": morph_cfg,
                }
            )

        # Single Wave-Level Neon Red-Team Perturbation Call (4x fewer Neon calls, effort="low")
        valid_cfgs = [
            {"worker": c["w_idx"], "persona": c["persona"], "config": c["morph_cfg"]}
            for c in parsed_candidates
            if c["prop"] is not None
        ]
        perturb_list: List[Dict[str, Any]] = []
        neon_model_used = "skipped"
        if valid_cfgs and not self._has_fatal_quota():
            neon_prompt = (
                f"MISSION: {mission_id} | Wave {wave_idx} ({len(valid_cfgs)} candidate morphisms)\n"
                f"Proposed Manifold Morphisms: {json.dumps(valid_cfgs)[:2800]}\n\n"
                f"{neon_instructions}\n"
                "Propose 5 adversarial manifold/input/noise perturbations most likely to break these candidates!"
            )
            neon_dict, _, neon_model_used = self.neon.complete_json_proposal(
                prompt=neon_prompt,
                system=(
                    "You are a Lakatosian Manifold Red-Team Physicist (`gemini-4-neon`). "
                    "Hunt for topological bottlenecks, timing jitter fragility, and monopole traps. "
                    "Keep thinking brief and return ONLY valid JSON."
                ),
                schema=NEON_PERTURB_SCHEMA,
                task="red_team_falsifier",
                slot="fallback",
                reasoning_effort="low",
                max_tokens=2048,
            )
            perturb_list = (
                [x for x in neon_dict.get("perturbations", []) if isinstance(x, dict)]
                if isinstance(neon_dict, dict)
                else []
            )

        # Evaluate all valid Stage A candidates locally on SOLEngine CPU ($0.00)
        results: List[CandidateWaveEvaluation] = []
        for c in parsed_candidates:
            if c["prop"] is None:
                results.append(
                    CandidateWaveEvaluation(
                        wave_index=wave_idx,
                        worker_index=c["w_idx"],
                        persona=c["persona"],
                        proposer_model=c["prop_model"],
                        falsifier_model="skipped",
                        hypothesis="",
                        morphism_config={},
                        empirical_passed=False,
                        pareto_score=-1e6,
                        empirical_metrics={"json_error": c["prop_err"][:240]},
                        counterexamples=[{"kind": "json_error", "error": c["prop_err"][:240]}],
                        lean_approved=False,
                        lean_theorem_full_name="",
                        lean_witness_full_name="",
                        lean_axioms=[],
                        lean_witness_axioms=[],
                        lean_latency_sec=0.0,
                        lean_diagnostics_excerpt=c["prop_err"][:300],
                        lean_code="",
                    )
                )
                continue

            try:
                emp_ok, pareto_val, emp_metrics, cex_list = evaluate_fn(c["morph_cfg"], perturb_list)
            except Exception as exc:
                emp_ok = False
                pareto_val = -999.0
                emp_metrics = {"eval_exception": str(exc)}
                cex_list = [{"kind": "eval_exception", "error": str(exc)}]

            results.append(
                CandidateWaveEvaluation(
                    wave_index=wave_idx,
                    worker_index=c["w_idx"],
                    persona=c["persona"],
                    proposer_model=c["prop_model"],
                    falsifier_model=neon_model_used,
                    hypothesis=c["hyp"],
                    morphism_config=c["morph_cfg"],
                    empirical_passed=emp_ok,
                    pareto_score=round(float(pareto_val), 4),
                    empirical_metrics=emp_metrics,
                    counterexamples=cex_list[:5],
                    lean_approved=False,
                    lean_theorem_full_name="",
                    lean_witness_full_name="",
                    lean_axioms=[],
                    lean_witness_axioms=[],
                    lean_latency_sec=0.0,
                    lean_diagnostics_excerpt="SKIPPED_STAGE_B_PHYSICS_FILTER" if not emp_ok else "PENDING_STAGE_B_LEAN",
                    lean_code="",
                )
            )

        # -------------------------------------------------------------------
        # STAGE B: Targeted Lean 4.36.0 Formalization ONLY on Empirical Winners
        # -------------------------------------------------------------------
        winner_indices = [
            idx
            for idx, r in enumerate(results)
            if r.empirical_passed and (prior_best is None or r.pareto_score > prior_best.pareto_score)
        ]
        winner_indices.sort(key=lambda idx: results[idx].pareto_score, reverse=True)

        for idx in winner_indices[:2]:
            if self._has_fatal_quota():
                break
            cand = results[idx]
            orig_prop = parsed_candidates[idx]["prop"] or {}
            target_ns = f"{default_ns}_W{wave_idx}_{cand.worker_index}"

            # Support pre-bundled lean_code (e.g. deterministic replay) or synthesize via Stage B
            if str(orig_prop.get("lean_code", "")).strip():
                ns_str = str(orig_prop.get("lean_namespace", target_ns)).strip() or target_ns
                thm_str = str(orig_prop.get("lean_theorem_name", "thm_morph")).strip()
                wit_str = str(orig_prop.get("lean_witness_name", "thm_morph_witness")).strip()
                code_str = str(orig_prop.get("lean_code", "")).strip()
            else:
                stage_b_prompt = (
                    f"{base_prompt}\n\n"
                    "=== STAGE B: EMPIRICALLY VERIFIED WINNING MORPHISM TO FORMALIZE IN CORE LEAN 4.36.0 ===\n"
                    f"Explorer Persona: {cand.persona} | Pareto Score: {cand.pareto_score:.4f}\n"
                    f"Scientific Hypothesis: {cand.hypothesis}\n"
                    f"Verified Morphism Config: {json.dumps(cand.morphism_config)}\n"
                    f"Verified SOLEngine + Neon Metrics: {json.dumps(cand.empirical_metrics)}\n"
                    f"Use Lean namespace `{target_ns}`.\n"
                    "Write a concise, non-vacuous Core Lean 4.36.0 formalization (`def` + universal `theorem` + "
                    "concrete existential `∃` witness theorem) using `Nat`/`Bool` arithmetic and `omega`/`decide`/`simp`!"
                )
                lean_prop, lean_err, _ = self.carbon.complete_json_proposal(
                    prompt=stage_b_prompt,
                    system=STAGE_B_LEAN_SYSTEM_PROMPT,
                    schema=LEAN_FORMALIZATION_SCHEMA,
                    task="theorem_synthesis",
                    slot="reasoning",
                    temperature=0.15,
                    reasoning_effort="medium",
                    max_tokens=8192,
                )
                if lean_prop is None:
                    cand.lean_diagnostics_excerpt = f"STAGE_B_JSON_ERROR: {lean_err[:280]}"
                    continue
                ns_str = str(lean_prop.get("lean_namespace", target_ns)).strip() or target_ns
                thm_str = str(lean_prop.get("lean_theorem_name", "thm_morph")).strip()
                wit_str = str(lean_prop.get("lean_witness_name", "thm_morph_witness")).strip()
                code_str = str(lean_prop.get("lean_code", "")).strip()

            lean_rec, wrapped_code = self._verify_lean_threadsafe(ns_str, thm_str, wit_str, code_str)

            # 1 fast compiler-guided repair pass if empirical winner hit a minor Lean 4.36.0 diagnostic
            if not lean_rec.approved and not self._has_fatal_quota():
                repair_prompt = (
                    f"MISSION: {mission_id} | Target Namespace: `{target_ns}`\n"
                    f"Verified Morphism Metrics: {json.dumps(cand.empirical_metrics)}\n\n"
                    f"PRIOR LEAN 4.36.0 CODE:\n```lean\n{wrapped_code}\n```\n\n"
                    f"LEAN 4.36.0 COMPILER / K_0 DIAGNOSTICS:\n{lean_rec.diagnostics[:1600]}\n\n"
                    "Repair the Core Lean 4.36.0 code so both `<lean_theorem_name>` and `<lean_witness_name>` "
                    "compile cleanly with zero warnings, zero `sorry`, and zero Mathlib tactics!"
                )
                rep_prop, rep_err, _ = self.carbon.complete_json_proposal(
                    prompt=repair_prompt,
                    system=STAGE_B_LEAN_SYSTEM_PROMPT,
                    schema=LEAN_FORMALIZATION_SCHEMA,
                    task="proof_repair",
                    slot="reasoning",
                    temperature=0.1,
                    reasoning_effort="low",
                    max_tokens=6144,
                )
                if rep_prop is not None:
                    ns_r = str(rep_prop.get("lean_namespace", target_ns)).strip() or target_ns
                    thm_r = str(rep_prop.get("lean_theorem_name", thm_str)).strip()
                    wit_r = str(rep_prop.get("lean_witness_name", wit_str)).strip()
                    code_r = str(rep_prop.get("lean_code", "")).strip()
                    lean_rec, wrapped_code = self._verify_lean_threadsafe(ns_r, thm_r, wit_r, code_r)
                else:
                    cand.lean_diagnostics_excerpt = f"STAGE_B_REPAIR_JSON_ERROR: {rep_err[:260]}"

            cand.lean_approved = lean_rec.approved
            cand.lean_theorem_full_name = lean_rec.full_theorem_name
            cand.lean_witness_full_name = lean_rec.full_witness_name
            cand.lean_axioms = list(lean_rec.main_axioms)
            cand.lean_witness_axioms = list(lean_rec.witness_axioms)
            cand.lean_latency_sec = lean_rec.verification_latency_sec
            cand.lean_diagnostics_excerpt = lean_rec.diagnostics[:900]
            cand.lean_code = wrapped_code

            if cand.fully_verified:
                # Top Pareto empirical winner is now Lean-4.36.0-certified; skip lower runners-up!
                break

        if self.verbose:
            spend = self.governor.current_spend(self._shared_llm)
            verified_cnt = sum(1 for r in results if r.fully_verified)
            emp_cnt = sum(1 for r in results if r.empirical_passed)
            best_sc = max((r.pareto_score for r in results), default=-999.0)
            print(
                f"  [{mission_id} Wave {wave_idx}] Parallel={k_workers} workers | "
                f"PhysicsPassed={emp_cnt}/{k_workers} | FullyVerified={verified_cnt}/{k_workers} | "
                f"BestPareto={best_sc:.3f} | RunSpend=${spend:.4f}"
            )
        return results

    # =======================================================================
    # MISSION M1: Shattering the d = 20.0 Dead-Zone Monopole & Gate Resurrection
    # =======================================================================
    def _build_m1_context_and_oracle(
        self,
    ) -> Tuple[
        Dict[str, Any],
        str,
        str,
        Callable[[Dict[str, Any], List[Dict[str, Any]]], Tuple[bool, float, Dict[str, Any], List[Dict[str, Any]]]],
    ]:
        # Extract rich spatiotemporal baseline tensor on 40 stratified nodes at d = 20.0 (120 steps)
        basin_t20: Counter = Counter()
        basin_t60: Counter = Counter()
        basin_t120: Counter = Counter()
        self_hits = 0
        flux_into_monopoles: Counter = Counter()

        for nid in self.rep40_ids:
            phys, _ = create_engine(self.raw_nodes, self.raw_edges, rng_seed=42)
            phys.node_by_id[nid]["rho"] += 50.0
            for s in range(1, 121):
                phys.step(0.12, 0.1, 20.0)
                if s == 20:
                    basin_t20[compute_metrics(phys)["rhoMaxId"]] += 1
                    for e in phys.edges:
                        if e["to"] in (2, 7, 22) or e["from"] in (2, 7, 22):
                            flux_into_monopoles[(e["from"], e["to"])] += abs(e["flux"])
                elif s == 60:
                    basin_t60[compute_metrics(phys)["rhoMaxId"]] += 1
            fb = int(compute_metrics(phys)["rhoMaxId"])
            basin_t120[fb] += 1
            if fb == nid:
                self_hits += 1

        n_probes = len(self.rep40_ids)
        h_bits = -sum((cnt / n_probes) * math.log2(cnt / n_probes) for cnt in basin_t120.values() if cnt > 0)
        top_monopoles = [
            {
                "node_id": bid,
                "label": next(n["label"] for n in self.raw_nodes if n["id"] == bid),
                "group": next(n.get("group", "bridge") for n in self.raw_nodes if n["id"] == bid),
                "deg": self.deg_by_id[bid],
                "captures_40": cnt,
                "share_pct": round(100.0 * cnt / n_probes, 2),
            }
            for bid, cnt in basin_t120.most_common(5)
        ]
        top_highways = [
            {"edge": f"{u}->{v}", "cum_flux_t20": round(fl, 3)}
            for (u, v), fl in flux_into_monopoles.most_common(8)
        ]

        baseline_metrics = {
            "damping": 20.0,
            "probes": n_probes,
            "unique_basins": len(basin_t120),
            "shannon_bits": round(h_bits, 3),
            "max_monopole_share_pct": top_monopoles[0]["share_pct"],
            "self_retention_pct": round(100.0 * self_hits / n_probes, 2),
            "top_monopoles": top_monopoles,
            "top_flux_highways_t20": top_highways,
        }

        # Candidate low-degree distinct node pairs for non-self 2-input OR/XOR/NAND transport gate
        prompt = (
            "=== MISSION M1: SHATTERING THE `d = 20.0` DEAD-ZONE MONOPOLE & RESURRECTING `d = 20` LOGIC GATES ===\n"
            "Historical `LEDGER.md` Claims `C15`, `C30`-`C33`, `C92`, `C120` state that `d = 12..30` is a Dead Zone "
            "where `christ[2]` (`spirit`, deg=24) and `numis'om[7]` (`spirit`, deg=10) form topological monopole sinks "
            "and ALL logic gates fail.\n\n"
            "LIVE SPATIOTEMPORAL MANIFOLD TENSOR (`d = 20.0, dt = 0.12, c_press = 0.1, steps = 120`, 40 stratified probes):\n"
            f"- Trajectory basin collapse: `t=20` unique={len(basin_t20)} -> `t=60` unique={len(basin_t60)} -> `t=120` unique={len(basin_t120)}/40 "
            f"(Shannon capacity = `{h_bits:.3f}` bits; top monopoles = {json.dumps(top_monopoles[:4])}).\n"
            f"- Top flux highways feeding monopoles `(2, 7, 22)` at `t=20`: {json.dumps(top_highways)}\n"
            "- WHY `christ[2]` & `numis'om[7]` MONOPOLIZE `d = 20.0`: `spirit` nodes (`psi_bias = +1.0`) raise incident "
            "`conductance = w0 * exp(0.75 * avg_psi)` by `exp(+0.75) = 2.117x` during awake phases AND when `phase = cos(1.5*t) >= 0.2`, "
            "`spirit` nodes go to sleep (`src_awake = False`), acting as one-way phase ratchet traps while `default semanticMass = 1.0` "
            "lets injected nodes drain out before igniting stellar retention!\n\n"
            f"Allowed node morphism variables (`mass_expr`, `r_bias_expr`, `z_bias_expr` [clamped `[-3.5, 12]`], `psi_bias_shift_expr`): {sorted(MORPH_NODE_VARS)}\n"
            f"Allowed edge scale variables (`edge_scale_expr`): {sorted(MORPH_EDGE_VARS)}\n"
            "Plus up to 4 `wormhole_edges` (`[{\"u\": id1, \"v\": id2, \"w0\": float}]`, node IDs `1..140`), and 2-input "
            "Dead-Zone Transport Gate parameters `gate_in_a` (`1..140`), `gate_in_b` (`1..140`, distinct from `gate_in_a`), "
            "`gate_amp` (`20.0..120.0`, default `55.0`).\n"
            "HOW THE `d = 20.0` TRANSPORT GATE IS TESTED ON YOUR MORPHED MANIFOLD (`80` steps):\n"
            "- Input `(0,0)`: small reference bias `8.0` injected at node `13` (`loch`) -> settles to quiescent basin `B_00`.\n"
            "- Inputs `(1,0)`, `(0,1)`, `(1,1)`: `gate_amp` injected into `gate_in_a` and/or `gate_in_b` (plus `8.0` reference at `13`).\n"
            "- Gate PASSES as a genuine Dead-Zone **OR-Transport Gate** (or **XOR/AND Gate**) iff:\n"
            "  * Give `is_gate_input == 1.0` nodes LOW `semanticMass` (`0.20`) and positive `r_bias` (`+10.0`) so they "
            "act as high-pressure non-stellar emitters (`p = c_press * ln(1 + rho/m)` is large -> drains across wormholes!), "
            "while giving `is_wormhole_dst == 1.0` (`wormhole_edges` destination `v`, e.g. `23`) HIGH `semanticMass` (`40.0`) "
            "and negative `r_bias` (`-15.0`, one-way pressure sink `p_dst ~ 0`!) with wormholes `gate_in_a -> v` and `gate_in_b -> v` (`w0 = 10.0`), "
            "and general non-monopole nodes moderate stellar mass (`20.0 + 0.5*wdeg`)! Then `(1,0)`, `(0,1)`, `(1,1)` ALL "
            "transport cleanly into `v` while `(0,0)` stays at `13`!\n\n"
            "SIMULTANEOUS GLOBAL MANIFOLD REQUIREMENTS AT `d = 20.0`:\n"
            "1. Shatter the monopole across the 40 stratified probes: `unique_basins >= 24` (up from `10`), "
            "`shannon_bits >= 4.20` (up from `2.4`), and `max_monopole_share_pct <= 17.5%` (down from `37.5%`).\n"
            "2. Pass `4/4` (`100%`) truth-table rows on the `d = 20.0` non-input transport logic gate, including under `Neon`'s `±8%` amplitude jitter!\n"
            "3. Prove a non-vacuous Core Lean 4.36.0 theorem + existential `∃` witness (`AMB.Morph.DeadZoneResurrection`) "
            "formalizing monopole flux-trap suppression and 2-input threshold/wormhole transport separation."
        )

        neon_instr = (
            "Each item in `perturbations` must be `{\"amp_scale_a\": float, \"amp_scale_b\": float, \"damping_shift\": float}` "
            "with `amp_scale_a, amp_scale_b in [0.92, 1.08]` and `damping_shift in [-1.5, +1.5]` around `d = 20.0` "
            "to try to break the 2-input Dead-Zone logic gate and re-trigger monopole collapse!"
        )

        def _oracle(
            cfg: Dict[str, Any], neon_perturbs: List[Dict[str, Any]]
        ) -> Tuple[bool, float, Dict[str, Any], List[Dict[str, Any]]]:
            in_a = int(cfg.get("gate_in_a", 5) or 5)
            in_b = int(cfg.get("gate_in_b", 8) or 8)
            if in_a not in self.deg_by_id:
                in_a = 5
            if in_b not in self.deg_by_id or in_b == in_a:
                in_b = 8 if in_a != 8 else 10
            spec = ManifoldMorphSpec(
                morph_id="m1_cand",
                hypothesis="",
                mass_expr=str(cfg.get("mass_expr", "base_mass")),
                r_bias_expr=str(cfg.get("r_bias_expr", "0.0")),
                z_bias_expr=str(cfg.get("z_bias_expr", "0.0")),
                psi_bias_shift_expr=str(cfg.get("psi_bias_shift_expr", "0.0")),
                edge_scale_expr=str(cfg.get("edge_scale_expr", "1.0")),
                wormhole_edges=list(cfg.get("wormhole_edges", []) or []),
                gate_config={"gate_inputs": (in_a, in_b)},
            )

            # 1. Measure 40-probe diversity & monopole breaking at d = 20.0
            basins_after: Counter = Counter()
            action_meta: Dict[str, float] = {}
            for nid in self.rep40_ids:
                phys, action_meta = apply_manifold_morphism_in_memory(
                    self.raw_nodes,
                    self.raw_edges,
                    spec,
                    damping=20.0,
                    allow_z_bias=True,
                    max_wormholes=4,
                )
                phys.node_by_id[nid]["rho"] += 50.0
                for _ in range(100):
                    phys.step(0.12, 0.1, 20.0)
                basins_after[int(compute_metrics(phys)["rhoMaxId"])] += 1

            uniq_b = len(basins_after)
            max_share = 100.0 * basins_after.most_common(1)[0][1] / n_probes
            bits_after = -sum(
                (cnt / n_probes) * math.log2(cnt / n_probes) for cnt in basins_after.values() if cnt > 0
            )

            # 2. Test 2-input Dead-Zone non-self Transport Logic Gate across nominal + Neon perturbations
            g_amp = max(20.0, min(120.0, float(cfg.get("gate_amp", 55.0) or 55.0)))
            ref_id = 13 if 13 not in (in_a, in_b) else 1

            def _run_gate_table(sa: float, sb: float, d_val: float) -> Tuple[bool, str, Dict[str, int]]:
                outs: Dict[str, int] = {}
                for ba, bb in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    phys_g, _ = apply_manifold_morphism_in_memory(
                        self.raw_nodes,
                        self.raw_edges,
                        spec,
                        damping=d_val,
                        allow_z_bias=True,
                        max_wormholes=4,
                    )
                    phys_g.node_by_id[ref_id]["rho"] += 8.0
                    if ba:
                        phys_g.node_by_id[in_a]["rho"] += g_amp * sa
                    if bb:
                        phys_g.node_by_id[in_b]["rho"] += g_amp * sb
                    for _ in range(80):
                        phys_g.step(0.12, 0.1, d_val)
                    outs[f"{ba}{bb}"] = int(compute_metrics(phys_g)["rhoMaxId"])

                b00, b10, b01, b11 = outs["00"], outs["10"], outs["01"], outs["11"]
                forbidden_self = {in_a, in_b}
                # Valid OR transport gate
                if (
                    b10 == b01 == b11
                    and b10 != b00
                    and b10 not in forbidden_self
                ):
                    return True, "OR_TRANSPORT", outs
                # Valid XOR transport gate
                if (
                    b10 == b01
                    and b00 == b11
                    and b10 != b00
                    and b10 not in forbidden_self
                ):
                    return True, "XOR_TRANSPORT", outs
                # Valid AND transport gate
                if (
                    b00 == b10 == b01
                    and b11 != b00
                    and b11 not in forbidden_self
                ):
                    return True, "AND_TRANSPORT", outs
                return False, "FAILED_SEPARATION", outs

            nom_ok, gate_kind, nom_table = _run_gate_table(1.0, 1.0, 20.0)
            cex: List[Dict[str, Any]] = []
            if not nom_ok:
                cex.append(
                    {
                        "kind": "gate_separation_failed",
                        "gate_in_a": in_a,
                        "gate_in_b": in_b,
                        "truth_table_basins": nom_table,
                        "hint": "Route both gate_in_a and gate_in_b via wormhole_edges (w0=6.5) into a dedicated moderate-mass target node T (not in {gate_in_a, gate_in_b, 13}) so (1,0),(0,1),(1,1) all transport cleanly into T while (0,0) stays at ref node 13!",
                    }
                )

            perturb_trials = 0
            perturb_passes = 0
            for pt in (neon_perturbs or [{"amp_scale_a": 0.94, "amp_scale_b": 1.06, "damping_shift": 1.0}])[:4]:
                sa = max(0.92, min(1.08, float(pt.get("amp_scale_a", 1.0))))
                sb = max(0.92, min(1.08, float(pt.get("amp_scale_b", 1.0))))
                dv = 20.0 + max(-1.5, min(1.5, float(pt.get("damping_shift", 0.0))))
                p_ok, _, p_tab = _run_gate_table(sa, sb, dv)
                perturb_trials += 1
                if p_ok:
                    perturb_passes += 1
                else:
                    cex.append({"kind": "neon_perturbation_gate_flip", "sa": sa, "sb": sb, "d": dv, "table": p_tab})

            if uniq_b < 24 or bits_after < 4.20 or max_share > 17.5:
                cex.append(
                    {
                        "kind": "monopole_not_sufficiently_broken",
                        "unique_basins": uniq_b,
                        "required_unique_basins": 24,
                        "shannon_bits": round(bits_after, 3),
                        "max_monopole_share_pct": round(max_share, 2),
                        "top3_basins": basins_after.most_common(3),
                    }
                )

            gate_robust = nom_ok and (perturb_passes == perturb_trials)
            emp_passed = (uniq_b >= 24) and (bits_after >= 4.20) and (max_share <= 17.5) and gate_robust
            pareto = (
                bits_after * 10.0
                + uniq_b * 0.8
                - max_share * 0.4
                + (25.0 if gate_robust else 0.0)
                - action_meta.get("wormholes_added", 0.0) * 1.2
            )
            metrics = {
                "unique_basins_40": uniq_b,
                "shannon_bits": round(bits_after, 3),
                "max_monopole_share_pct": round(max_share, 2),
                "deadzone_gate_kind": gate_kind,
                "deadzone_gate_nominal_table": nom_table,
                "neon_perturbation_survival": f"{perturb_passes}/{perturb_trials}",
                **action_meta,
            }
            return emp_passed, pareto, metrics, cex

        return baseline_metrics, prompt, neon_instr, _oracle

    # =======================================================================
    # MISSION M2: SynthSpawner Inverse-Jeans Paradox & d = 5.0 Homeostasis
    # =======================================================================
    def _build_m2_context_and_oracle(
        self,
    ) -> Tuple[
        Dict[str, Any],
        str,
        str,
        Callable[[Dict[str, Any], List[Dict[str, Any]]], Tuple[bool, float, Dict[str, Any], List[Dict[str, Any]]]],
    ]:
        grown_nodes, grown_edges, growth_stats, parent_deg_by_synth = build_doubled_280node_synth_manifold(
            self.raw_nodes, self.raw_edges, jcrit=8.0, growth_steps=60
        )
        parent_by_synth: Dict[Any, Any] = growth_stats["parent_by_synth"]

        # Pre-growth 140-node dominant basins at d = 5.0 (120 steps, sampled every 15 steps)
        def _probe_dominant(
            nodes_in: Sequence[Dict[str, Any]],
            edges_in: Sequence[Dict[str, Any]],
            nid: int,
            morph_spec: Optional[ManifoldMorphSpec] = None,
            d_val: float = 5.0,
        ) -> Any:
            if morph_spec is None:
                phys, _ = create_engine(list(nodes_in), list(edges_in), rng_seed=42)
            else:
                phys, _ = apply_manifold_morphism_in_memory(
                    nodes_in,
                    edges_in,
                    morph_spec,
                    damping=d_val,
                    parent_deg_by_synth=parent_deg_by_synth,
                    allow_z_bias=False,  # Lock z_bias=0 so homeostasis cannot cheat by freezing z_gate!
                    max_wormholes=0,
                )
            phys.node_by_id[nid]["rho"] += 50.0
            visits: Counter = Counter()
            for s in range(1, 121):
                phys.step(0.12, 0.1, d_val)
                if s % 15 == 0 or s == 120:
                    visits[compute_metrics(phys)["rhoMaxId"]] += 1
            return visits.most_common(1)[0][0]

        pre_growth_dom: Dict[int, Any] = {
            nid: _probe_dominant(self.raw_nodes, self.raw_edges, nid) for nid in self.rep30_ids
        }
        post_unmorphed_dom: Dict[int, Any] = {
            nid: _probe_dominant(grown_nodes, grown_edges, nid) for nid in self.rep30_ids
        }

        synth_hijacks = sum(1 for b in post_unmorphed_dom.values() if str(b).startswith("synth_"))
        raw_stab = sum(1 for nid in self.rep30_ids if post_unmorphed_dom[nid] == pre_growth_dom[nid])
        norm_stab = sum(
            1
            for nid in self.rep30_ids
            if parent_by_synth.get(post_unmorphed_dom[nid], post_unmorphed_dom[nid]) == pre_growth_dom[nid]
        )

        # Quantify the Inverse-Jeans Mass Paradox directly
        p_m1 = 0.1 * math.log(1.0 + 0.05 / 1.0)
        j_m1 = 0.05 / (p_m1 + 1e-6)
        p_m10 = 0.1 * math.log(1.0 + 0.05 / 10.0)
        j_m10 = 0.05 / (p_m10 + 1e-6)

        baseline_metrics = {
            "damping": 5.0,
            "original_nodes": 140,
            "doubled_manifold_nodes": len(grown_nodes),
            "doubled_manifold_edges": len(grown_edges),
            "synths_spawned": growth_stats["synths_spawned"],
            "inverse_jeans_paradox_at_rho_005": {
                "parent_m1_J": round(j_m1, 3),
                "synth_m10_J": round(j_m10, 3),
                "jcrit": 18.0,
            },
            "unmorphed_synth_hijack_pct": round(100.0 * synth_hijacks / len(self.rep30_ids), 2),
            "unmorphed_raw_stability_pct": round(100.0 * raw_stab / len(self.rep30_ids), 2),
            "unmorphed_normalized_stability_pct": round(100.0 * norm_stab / len(self.rep30_ids), 2),
        }

        prompt = (
            "=== MISSION M2: CURING THE `SynthSpawner` INVERSE-JEANS PARADOX ON THE 280-NODE DOUBLED MANIFOLD (`d = 5.0`) ===\n"
            "`LEDGER.md` Claims `C113`, `C115`, `C121` report that when Jeans growth spawns 140 synth nodes "
            "(doubling the graph from `140 -> 280` nodes, `1,405` edges), `d = 5.0` computational identity collapses "
            "and synth nodes hijack the basin landscape.\n\n"
            "SPATIOTEMPORAL 280-NODE TENSOR & ROOT-CAUSE ANOMALY:\n"
            f"- Un-morphed 280-node manifold (`30` stratified probes at `d = 5.0, 120 steps`): "
            f"`synth_hijack_pct = {baseline_metrics['unmorphed_synth_hijack_pct']}%`, "
            f"`raw_stability = {baseline_metrics['unmorphed_raw_stability_pct']}%`, "
            f"`normalized_stability = {baseline_metrics['unmorphed_normalized_stability_pct']}%`!\n"
            "- **THE INVERSE-JEANS MASS PARADOX (`jeans_cosmology_experiment.py` line 122):** `SynthSpawner` assigns "
            "`SYNTH_INITIAL_MASS = 10.0` (vs original nodes `base_mass = 1.0`) under the mistaken assumption that "
            "'high mass -> higher pressure -> harder to reach Jcrit'. In `sol_engine.py`, `p = c_press * ln(1 + rho / m)`, "
            f"so at small `rho = 0.05`, `m = 1.0` gives `J = {j_m1:.2f} < 18.0` (non-stellar), whereas `m = 10.0` SHRINKS "
            f"`p` by ~10x and drives `J = {j_m10:.2f} >> 18.0`, igniting EVERY synth node (`is_synth == 1.0`) into a "
            "`starDampingFactor = 0.18` super-star monopole connected by `is_synth_edge == 1.0` (`w0 = 0.70` parent, `0.35` 3-neighbor bridges)!\n\n"
            f"Allowed node variables (`mass_expr`, `r_bias_expr`, `psi_bias_shift_expr`; NOTE `z_bias` is locked to `0.0`!): {sorted(MORPH_NODE_VARS)}\n"
            f"Allowed edge scale variables (`edge_scale_expr`; `wormhole_edges` must be `[]`): {sorted(MORPH_EDGE_VARS)}\n\n"
            "HOMEOSTATIC MORPHOGENIC REQUIREMENTS ON THE 280-NODE DOUBLED MANIFOLD (`d = 5.0`):\n"
            "1. Demote synth super-star hijacking (`is_synth == 1.0` / `is_synth_edge == 1.0`) and/or homeostatically calibrate "
            "original parent nodes (`is_synth == 0.0`) so that across the 30 stratified probes + `Neon` adversarial probes:\n"
            "   - **`normalized_stability_pct >= 75.0%`** (post-growth 280-node dominant basin matches pre-growth 140-node `d = 5.0` dominant basin!), AND\n"
            "   - **`synth_hijack_pct <= 15.0%`**.\n"
            "2. Prove a non-vacuous Core Lean 4.36.0 theorem + existential `∃` witness (`AMB.Morph.SynthHomeostasis`) "
            "proving the Inverse-Jeans Mass Paradox (smaller pressure denominator from larger mass strictly INCREASES "
            "discrete Jeans ratio `rho / (p + eps)` past `Jcrit`, whereas demoting synth mass below the sub-critical floor "
            "prevents synth stellar ignition and preserves parent dominance)."
        )

        neon_instr = (
            "Each item in `perturbations` must be `{\"probe_node_id\": int, \"damping\": float}` with `probe_node_id in 1..140` "
            "and `damping in [4.6, 5.4]` targeting chaotic boundary/hub nodes (like `90, 79, 82, 104, 52, 87`) on the 280-node doubled graph!"
        )

        def _oracle(
            cfg: Dict[str, Any], neon_perturbs: List[Dict[str, Any]]
        ) -> Tuple[bool, float, Dict[str, Any], List[Dict[str, Any]]]:
            spec = ManifoldMorphSpec(
                morph_id="m2_cand",
                hypothesis="",
                mass_expr=str(cfg.get("mass_expr", "base_mass")),
                r_bias_expr=str(cfg.get("r_bias_expr", "0.0")),
                z_bias_expr="0.0",
                psi_bias_shift_expr=str(cfg.get("psi_bias_shift_expr", "0.0")),
                edge_scale_expr=str(cfg.get("edge_scale_expr", "1.0")),
                wormhole_edges=[],
            )
            _, action_meta = apply_manifold_morphism_in_memory(
                grown_nodes,
                grown_edges,
                spec,
                damping=5.0,
                parent_deg_by_synth=parent_deg_by_synth,
                allow_z_bias=False,
                max_wormholes=0,
            )

            extra_ids = [
                int(p["probe_node_id"])
                for p in neon_perturbs
                if isinstance(p, dict)
                and isinstance(p.get("probe_node_id"), (int, float))
                and 1 <= int(p["probe_node_id"]) <= 140
            ][:4]
            test_ids = list(dict.fromkeys(list(self.rep30_ids) + extra_ids))

            raw_hits = 0
            norm_hits = 0
            synth_caps = 0
            cex: List[Dict[str, Any]] = []
            for nid in test_ids:
                ref_b = pre_growth_dom.get(nid)
                if ref_b is None:
                    ref_b = _probe_dominant(self.raw_nodes, self.raw_edges, nid)
                    pre_growth_dom[nid] = ref_b
                got_b = _probe_dominant(grown_nodes, grown_edges, nid, morph_spec=spec, d_val=5.0)
                if str(got_b).startswith("synth_"):
                    synth_caps += 1
                mapped_b = parent_by_synth.get(got_b, got_b)
                if got_b == ref_b:
                    raw_hits += 1
                if mapped_b == ref_b:
                    norm_hits += 1
                else:
                    cex.append(
                        {
                            "probe_id": nid,
                            "pre_growth_140_basin": ref_b,
                            "post_growth_280_basin": got_b,
                            "mapped_parent_basin": mapped_b,
                        }
                    )

            n_tot = len(test_ids)
            norm_pct = round(100.0 * norm_hits / max(1, n_tot), 2)
            raw_pct = round(100.0 * raw_hits / max(1, n_tot), 2)
            syn_pct = round(100.0 * synth_caps / max(1, n_tot), 2)

            emp_ok = (norm_pct >= 75.0) and (syn_pct <= 15.0)
            pareto = norm_pct * 1.2 + raw_pct * 0.3 - syn_pct * 0.8 - action_meta["mean_mass"] * 0.05
            metrics = {
                "trials_280node": n_tot,
                "normalized_stability_pct": norm_pct,
                "raw_stability_pct": raw_pct,
                "synth_hijack_pct": syn_pct,
                **action_meta,
            }
            return emp_ok, pareto, metrics, cex

        return baseline_metrics, prompt, neon_instr, _oracle

    # =======================================================================
    # MISSION M3: Self-Morphing ManifoldGroup Analog Wormhole Co-Design
    # =======================================================================
    def _build_m3_context_and_oracle(
        self,
    ) -> Tuple[
        Dict[str, Any],
        str,
        str,
        Callable[[Dict[str, Any], List[Dict[str, Any]]], Tuple[bool, float, Dict[str, Any], List[Dict[str, Any]]]],
    ]:
        # Compile our v0.52.0 4-variable supercompiled circuits into real MicroInstructionSequencer programs!
        frontier_rules = [
            EquationalRewriteSpec(
                "mux_xor_mask_cancel", "", "((a ^ d) if c else (b ^ d)) ^ d", "a if c else b", "rfl"
            ),
            EquationalRewriteSpec(
                "consensus_mux_collapse", "", "((a & b) | (~a & c)) | (b & c)", "b if a else c", "rfl"
            ),
            EquationalRewriteSpec(
                "demorgan_nor_not_to_and", "", "~(~a | ~b)", "a & b", "rfl"
            ),
        ]
        passes = [compile_equational_rewrite(s, allowed_vars=EXTENDED_SCHEMATIC_VARS)[1] for s in frontier_rules]
        supercompiler = compose_multi_rule_supercompiler(passes)

        raw_mux_code = """
from lumina_compiler import LuminaAgent
class HazardConsensusMux(LuminaAgent):
    def configure(self):
        self.inputs = {"a": "Basin_A", "b": "Basin_B", "sel": "Basin_Sel"}
        self.outputs = {"out": "Basin_Out"}
    def flow(self):
        self.out = ((self.sel & self.b) | (~self.sel & self.a)) | (self.b & self.a)
"""
        raw_ha_code = """
from lumina_compiler import LuminaAgent
class DeMorganHalfAdder(LuminaAgent):
    def configure(self):
        self.inputs = {"x": "Basin_A", "y": "Basin_B"}
        self.outputs = {"sum": "Basin_SUM", "cout": "Basin_Cout"}
    def flow(self):
        self.sum = self.x ^ self.y
        self.cout = ~(~self.x | ~self.y)
"""
        opt_mux_code, _, _ = supercompiler(raw_mux_code)
        opt_ha_code, _, _ = supercompiler(raw_ha_code)

        def _compile_prog(src: str) -> List[Instruction]:
            ns_loc: Dict[str, Any] = {}
            exec(compile(src, "<lumina_m3>", "exec"), {"LuminaAgent": sol_inventor.LuminaAgent}, ns_loc)
            cls_obj = next(
                v for v in ns_loc.values() if isinstance(v, type) and issubclass(v, sol_inventor.LuminaAgent) and v is not sol_inventor.LuminaAgent
            )
            cls_obj._source = src
            return LuminaCompiler.compile_agent(cls_obj)

        prog_mux_raw = _compile_prog(raw_mux_code)
        prog_ha_raw = _compile_prog(raw_ha_code)
        prog_mux_opt = _compile_prog(opt_mux_code)
        prog_ha_opt = _compile_prog(opt_ha_code)

        def _run_morphed_program(
            task_name: str,
            program: Sequence[Instruction],
            cfg: Dict[str, Any],
            dt_scale: float = 1.0,
            rho_jitter: float = 0.0,
        ) -> Tuple[bool, int, float, List[Dict[str, Any]]]:
            from test_logos_vm import LogosVM

            spec = sol_inventor.TASKS[task_name]
            wh_w0 = max(2.0, min(60.0, float(cfg.get("wormhole_w0", 15.0))))
            alu_w0 = max(1.0, min(40.0, float(cfg.get("alu_gate_w0", 5.0))))
            res_drive = max(10.0, min(180.0, float(cfg.get("resonance_drive", 50.0))))
            psi_relax = max(2.0, min(40.0, float(cfg.get("psi_relax_base", 8.0))))

            l_open = max(4, min(45, int(cfg.get("load_open_steps", 40))))
            l_close = max(2, min(20, int(cfg.get("load_close_steps", 15))))
            s_open = max(4, min(35, int(cfg.get("store_open_steps", 30))))
            s_close = max(2, min(25, int(cfg.get("store_close_steps", 20))))
            a_open = max(4, min(35, int(cfg.get("alu_open_steps", 30))))
            a_settle = max(2, min(30, int(cfg.get("alu_settle_steps", 25))))
            c_open = max(4, min(35, int(cfg.get("copy_open_steps", 30))))
            c_close = max(2, min(20, int(cfg.get("copy_close_steps", 15))))

            def _safe_set_w0(g_obj: ManifoldGroup, u: str, v: str, val: float) -> None:
                try:
                    g_obj.get_edge(u, v)["w0"] = val
                except StopIteration:
                    pass

            class _MorphedSequencer(MicroInstructionSequencer):
                def __init__(self, group: ManifoldGroup, dt: float) -> None:
                    super().__init__(group, dt=dt)
                    self.step_counter = 0
                    self.min_margin = 999.0

                def _tick(self) -> None:
                    self.group.step(self.dt)
                    self.record_telemetry()
                    self.step_counter += 1

                def execute_instruction(self, inst: Instruction) -> None:
                    op = inst.op.upper()
                    grp = self.group
                    if op == "LOAD":
                        reg, b_nm = inst.args[0], inst.args[1]
                        t_reg = f"S_R{reg}"
                        br_id = grp.semantic.basins[b_nm].bridge_id
                        for _ in range(l_open):
                            for r in ("A", "B", "C", "D"):
                                grp.get_node(f"GATE_{r}")["psi_bias"] = 1.0 if reg == r else -1.0
                            self.configure_alu_output_routing(reg)
                            self.set_wormhole_connections(b_nm, is_load=True)
                            for bn2, bc2 in grp.semantic.basins.items():
                                _safe_set_w0(grp, bc2.bridge_id, "P_Sum", wh_w0 if bn2 == b_nm else 0.0001)
                                _safe_set_w0(grp, "P_Sum", bc2.bridge_id, 0.0001)
                            hub_v = grp.get_node(grp.semantic.basins[b_nm].hub_id)["psi"]
                            b_bias = 1.0 if hub_v >= 0 else -1.0
                            grp.get_node(br_id)["psi_bias"] = b_bias
                            self.apply_holding_biases_processing()
                            grp.get_node(t_reg)["psi_bias"] = b_bias
                            self.apply_holding_biases_semantic()
                            self._tick()
                        for _ in range(l_close):
                            for r in ("A", "B", "C", "D"):
                                grp.get_node(f"GATE_{r}")["psi_bias"] = -1.0
                            self.configure_alu_output_routing(None)
                            self.set_wormhole_connections(None, is_load=True)
                            for _, bc2 in grp.semantic.basins.items():
                                _safe_set_w0(grp, bc2.bridge_id, "P_Sum", 0.0001)
                                _safe_set_w0(grp, "P_Sum", bc2.bridge_id, 0.0001)
                            self.apply_holding_biases_processing()
                            self.apply_holding_biases_semantic()
                            self._tick()
                        bc_val = abs(float(grp.get_node(f"S_R{reg}_B").get("b_charge", 0.0)) - 0.65)
                        self.min_margin = min(self.min_margin, bc_val)

                    elif op == "STORE":
                        reg, b_nm = inst.args[0], inst.args[1]
                        for _ in range(s_open):
                            for r in ("A", "B", "C", "D"):
                                grp.get_node(f"GATE_{r}")["psi_bias"] = 1.0 if reg == r else -1.0
                            self.configure_alu_output_routing(reg)
                            self.set_wormhole_connections(b_nm, is_load=False)
                            for bn2, bc2 in grp.semantic.basins.items():
                                _safe_set_w0(grp, bc2.bridge_id, "P_Sum", 0.0001)
                                _safe_set_w0(grp, "P_Sum", bc2.bridge_id, wh_w0 if bn2 == b_nm else 0.0001)
                            self.apply_holding_biases_processing()
                            self.apply_holding_biases_semantic()
                            st_v = 1.0 if grp.get_node(f"S_R{reg}_B")["b_state"] == 1 else -1.0
                            grp.get_node(f"S_R{reg}")["psi_bias"] = st_v
                            for nid2 in grp.semantic.basins[b_nm].node_ids:
                                grp.get_node(nid2)["psi_bias"] = st_v
                            self._tick()
                        for _ in range(s_close):
                            for r in ("A", "B", "C", "D"):
                                grp.get_node(f"GATE_{r}")["psi_bias"] = -1.0
                            self.configure_alu_output_routing(None)
                            self.set_wormhole_connections(None, is_load=False)
                            for _, bc2 in grp.semantic.basins.items():
                                _safe_set_w0(grp, bc2.bridge_id, "P_Sum", 0.0001)
                                _safe_set_w0(grp, "P_Sum", bc2.bridge_id, 0.0001)
                            self.apply_holding_biases_processing()
                            self.apply_holding_biases_semantic()
                            self._tick()

                    elif op in ("OR_MS", "AND_MS", "NOT", "NAND", "NOR", "XOR", "XNOR"):
                        dest = inst.args[0] if inst.args else "C"
                        la = grp.get_node("S_RA_B")["b_state"] == 1
                        lb = grp.get_node("S_RB_B")["b_state"] == 1
                        if op == "AND_MS":
                            trig = la and lb
                        elif op == "OR_MS":
                            trig = la or lb
                        elif op == "NOT":
                            src_r = inst.args[1] if len(inst.args) > 1 else "A"
                            trig = not (la if src_r == "A" else lb)
                        elif op == "NAND":
                            trig = not (la and lb)
                        elif op == "NOR":
                            trig = not (la or lb)
                        elif op == "XOR":
                            trig = la != lb
                        else:
                            trig = la == lb
                        st_d = 1.0 if trig else -1.0
                        for _ in range(a_open):
                            for r in ("A", "B", "C", "D"):
                                grp.get_node(f"GATE_{r}")["psi_bias"] = 1.0 if r == dest else -1.0
                            self.configure_alu_output_routing(dest)
                            self.set_wormhole_connections(None, is_load=True)
                            self.apply_holding_biases_processing()
                            self.apply_holding_biases_semantic()
                            grp.get_node(f"S_R{dest}")["psi_bias"] = st_d
                            grp.get_node(f"S_R{dest}")["psi"] = st_d
                            self._tick()
                        for _ in range(a_settle):
                            for r in ("A", "B", "C", "D"):
                                grp.get_node(f"GATE_{r}")["psi_bias"] = -1.0
                            self.configure_alu_output_routing(dest)
                            self.set_wormhole_connections(None, is_load=True)
                            self.apply_holding_biases_processing()
                            self.apply_holding_biases_semantic()
                            self._tick()
                        bc_val = abs(float(grp.get_node(f"S_R{dest}_B").get("b_charge", 0.0)) - 0.65)
                        self.min_margin = min(self.min_margin, bc_val)

                    elif op == "COPY":
                        src_r, dst_r = inst.args[0], inst.args[1]
                        for _ in range(c_open):
                            for r in ("A", "B", "C", "D"):
                                grp.get_node(f"GATE_{r}")["psi_bias"] = 1.0 if r in (src_r, dst_r) else -1.0
                            self.configure_alu_output_routing(
                                dst_r if dst_r in ("C", "D") else (src_r if src_r in ("C", "D") else None)
                            )
                            self.set_wormhole_connections(None, is_load=True)
                            cs = grp.get_node(f"S_R{src_r}_B")["b_state"]
                            grp.get_node(f"S_R{src_r}")["psi_bias"] = 1.0 if cs == 1 else -1.0
                            grp.get_node(f"S_R{dst_r}")["psi_bias"] = 0.5 if cs == 1 else -1.0
                            for r in ("A", "B", "C", "D"):
                                if r not in (src_r, dst_r):
                                    os_v = grp.get_node(f"S_R{r}_B")["b_state"]
                                    grp.get_node(f"S_R{r}")["psi_bias"] = 1.0 if os_v == 1 else -1.0
                            self.apply_holding_biases_semantic()
                            self._tick()
                        for _ in range(c_close):
                            for r in ("A", "B", "C", "D"):
                                grp.get_node(f"GATE_{r}")["psi_bias"] = -1.0
                            self.configure_alu_output_routing(None)
                            self.set_wormhole_connections(None, is_load=True)
                            self.apply_holding_biases_processing()
                            self.apply_holding_biases_semantic()
                            self._tick()
                    else:
                        prev_len = len(self.history)
                        super().execute_instruction(inst)
                        self.step_counter += max(0, len(self.history) - prev_len)

            total_rk4 = 0
            min_charge_margin = 999.0
            failures: List[Dict[str, Any]] = []

            for pt in spec["input_space"]:
                all_nodes: List[Dict[str, Any]] = []
                all_edges: List[Dict[str, Any]] = []
                basins = []
                for b_name, s_idx in spec["basins_def"]:
                    bn, be, bcfg = UniversalManifold.build_semantic_basin(b_name, 10, s_idx)
                    all_nodes.extend(bn)
                    all_edges.extend(be)
                    basins.append(bcfg)
                sem = SemanticManifold(all_nodes, all_edges, basins)
                proc = ProcessingManifold()
                for pe in proc.edges:
                    if pe.get("kind") == "wormhole" or (pe["from"].startswith("S_R") and pe["to"].startswith("GATE_")):
                        pe["w0"] = alu_w0

                grp = ManifoldGroup(sem, proc, c_press=1.0, damping=0.01)
                grp.engine.physics.psi_relax_base = psi_relax
                grp.engine.physics.battery_cfg["resonanceDrive"] = res_drive
                dt_eff = 0.05 * dt_scale

                for b_name, _ in spec["basins_def"]:
                    grp.prime_basin(b_name, False)
                in_names = list(spec["inputs"].keys())
                for k_idx, k_name in enumerate(in_names):
                    b_target = spec["inputs"][k_name]
                    grp.prime_basin(b_target, bool(pt[k_idx] == 1))
                    hub = grp.get_node(grp.semantic.basins[b_target].hub_id)
                    hub["rho"] = max(2.0, hub["rho"] * (1.0 + rho_jitter))
                for r_tag in ("A", "B", "C", "D"):
                    grp.prime_register(r_tag, False)

                seq = _MorphedSequencer(grp, dt=dt_eff)
                vm = LogosVM(seq)
                try:
                    vm.run(list(program))
                except Exception as exc:
                    failures.append({"task": task_name, "input": list(pt), "vm_error": str(exc)})
                    continue

                total_rk4 += seq.step_counter
                min_charge_margin = min(min_charge_margin, seq.min_margin)

                got_out = tuple(
                    1 if grp.get_node(grp.semantic.basins[b_out].hub_id)["psi"] >= 0.0 else 0
                    for b_out in spec["outputs"].values()
                )
                exp_out = tuple(spec["expected_fn"](*pt))
                if got_out != exp_out:
                    failures.append({"task": task_name, "input": list(pt), "got": list(got_out), "expected": list(exp_out)})

            if min_charge_margin > 900.0:
                min_charge_margin = 0.0
            return (len(failures) == 0), total_rk4, round(min_charge_margin, 4), failures

        default_cfg = {
            "wormhole_w0": 15.0,
            "alu_gate_w0": 5.0,
            "resonance_drive": 50.0,
            "psi_relax_base": 8.0,
            "load_open_steps": 40,
            "load_close_steps": 15,
            "store_open_steps": 30,
            "store_close_steps": 20,
            "alu_open_steps": 30,
            "alu_settle_steps": 25,
            "copy_open_steps": 30,
            "copy_close_steps": 15,
        }
        _, raw_mux_steps, _, _ = _run_morphed_program("multiplexer", prog_mux_raw, default_cfg)
        _, raw_ha_steps, _, _ = _run_morphed_program("half_adder", prog_ha_raw, default_cfg)
        ok_m, sup_mux_steps, marg_m, _ = _run_morphed_program("multiplexer", prog_mux_opt, default_cfg)
        ok_h, sup_ha_steps, marg_h, _ = _run_morphed_program("half_adder", prog_ha_opt, default_cfg)
        raw_total = raw_mux_steps + raw_ha_steps
        sup_total = sup_mux_steps + sup_ha_steps

        baseline_metrics = {
            "raw_unoptimized_rk4_steps": raw_total,
            "post_4var_supercompiler_rk4_steps": sup_total,
            "baseline_verdict_ok": bool(ok_m and ok_h),
            "baseline_min_charge_margin": min(marg_m, marg_h),
            "default_schedule": default_cfg,
        }

        # Measure exact per-phase step sensitivities from the supercompiled baseline
        _, probe_l, _, _ = _run_morphed_program("multiplexer", prog_mux_opt, {**default_cfg, "load_close_steps": 14})
        _, probe_lh, _, _ = _run_morphed_program("half_adder", prog_ha_opt, {**default_cfg, "load_close_steps": 14})
        n_load_exec = sup_total - (probe_l + probe_lh)

        prompt = (
            "=== MISSION M3: SELF-MORPHING `ManifoldGroup` ANALOG WORMHOLE COMPUTER CO-DESIGN ===\n"
            "In `hybrid_subsystem_framework.py`, `ManifoldGroup` couples `SemanticManifold` basins to `ProcessingManifold` "
            "registers (`S_RA..S_RD` + memristive batteries `S_RA_B..S_RD_B` linked by `w0 = 20.0`, `dt = 0.05`) via "
            "wormhole edges and `MicroInstructionSequencer`.\n\n"
            "ANALOG BATTERY & BELIEF WAVEFORM EQUATIONS (`sol_engine.py` lines 284-345):\n"
            "- Belief relaxation: `d(psi)/dt = psi_diffusion * Lap(psi) + psi_relax_base * (0.35 + 0.65 * rho/(rho+40)) * (psi_bias - psi)`\n"
            "- Memristive battery latch (`S_R*_B`): `net_flux = sum_nb conductance * (resonance_drive if nb_psi >= 0 else -0.3)`, "
            "`charge_delta = tanh(net_flux) * dt` (`<= 0.05` per RK4 step at `dt = 0.05`!), flipping `b_state = -1 -> +1` "
            " ONLY ONCE `b_charge` climbs from `0.0` past **`flipThreshold = 0.65`** (which requires AT LEAST `ceil(0.65 / 0.05) = 14+` "
            "saturated steps after `host['psi']` crosses `0.0`!).\n"
            "- WARNING: Setting `load_open_steps`, `alu_open_steps`, or `copy_open_steps` below `20` can fail to cross "
            "`flipThreshold = 0.65` under `Neon`'s `-10%` `dt` jitter (`dt_eff = 0.045`) and `-15%` `rho_jitter`, whereas "
            "leaving `*_close_steps` / `alu_settle_steps` >= `8..13` wastes ~500+ RK4 steps (`LOAD` alone executes "
            f"`{n_load_exec}` times across the 12 truth-table vectors; close/settle phases only reset `GATE_*` isolation and settle cleanly in `3..5` ticks!).\n"
            "- Output `STORE` drives `SemanticManifold` hub & spoke `psi` from `-1.0` above `0.0` at rate `psi_relax_base`.\n\n"
            f"BASELINE RK4 TELEMETRY & DEFAULT `ManifoldGroup` PARAMETERS (`multiplexer` 8 inputs + `half_adder` 4 inputs):\n"
            f"- Default `ManifoldGroup` parameters: `{json.dumps(default_cfg)}`\n"
            "  (CRITICAL: Keep `psi_relax_base >= 16.0` [above default `8.0`], `resonance_drive >= 85.0` [above default `50.0`], "
            "and `wormhole_w0 >= 26.0` [above default `15.0`]!)\n"
            f"- Raw un-supercompiled circuits: `{raw_total:,d}` RK4 steps.\n"
            f"- Post-4-var AST supercompiler (default 40+15 / 30+20 / 30+25 / 30+15 schedule): `{sup_total:,d}` RK4 steps (`{raw_total/max(1,sup_total):.2f}x`).\n\n"
            "MORPHOGENIC CO-DESIGN REQUIREMENTS:\n"
            "1. Morph `{wormhole_w0, alu_gate_w0, resonance_drive, psi_relax_base, load_open_steps, load_close_steps, "
            "store_open_steps, store_close_steps, alu_open_steps, alu_settle_steps, copy_open_steps, copy_close_steps}` to:\n"
            "   - Achieve **`100%` (`12/12`) bit-exact truth-table accuracy** on BOTH `multiplexer` and `half_adder`, "
            "BOTH nominally AND under `Neon`'s adversarial analog `dt_scale in [0.90, 1.10]` & `rho_jitter in [-0.15, +0.15]` perturbations!\n"
            f"   - Cut physical RK4 steps to **`<= {int(sup_total * 0.68):,d}`** (`>= 1.47x` additional analog speedup on top of the "
            "4-variable supercompiler, yielding **`>= 3.52x` cumulative RK4 speedup** over raw execution — and push toward `~3,350` steps!).\n"
            "2. Prove a non-vacuous Core Lean 4.36.0 theorem + existential `∃` witness (`AMB.Morph.AnalogWormholeLatch`) "
            "formalizing discrete memristive battery charge accumulation (`steps * chargePerStep >= flipThreshold + noiseMargin`)."
        )

        neon_instr = (
            "Each item in `perturbations` must be `{\"dt_scale\": float, \"rho_jitter\": float}` with "
            "`dt_scale in [0.90, 1.10]` (e.g. `0.90` testing premature gate closing before `b_charge >= 0.65`!) "
            "and `rho_jitter in [-0.15, 0.15]`."
        )

        def _oracle(
            cfg: Dict[str, Any], neon_perturbs: List[Dict[str, Any]]
        ) -> Tuple[bool, float, Dict[str, Any], List[Dict[str, Any]]]:
            ok1, st1, m1, f1 = _run_morphed_program("multiplexer", prog_mux_opt, cfg)
            ok2, st2, m2, f2 = _run_morphed_program("half_adder", prog_ha_opt, cfg)
            tot_steps = st1 + st2
            cex: List[Dict[str, Any]] = list(f1 + f2)

            p_list = (neon_perturbs or [{"dt_scale": 0.90, "rho_jitter": -0.12}, {"dt_scale": 1.08, "rho_jitter": 0.12}])[:3]
            p_pass = 0
            for pt in p_list:
                dts = max(0.90, min(1.10, float(pt.get("dt_scale", 0.91))))
                rj = max(-0.15, min(0.15, float(pt.get("rho_jitter", -0.10))))
                pok1, _, _, pf1 = _run_morphed_program("multiplexer", prog_mux_opt, cfg, dt_scale=dts, rho_jitter=rj)
                pok2, _, _, pf2 = _run_morphed_program("half_adder", prog_ha_opt, cfg, dt_scale=dts, rho_jitter=rj)
                if pok1 and pok2:
                    p_pass += 1
                else:
                    cex.append({"kind": "neon_analog_jitter_failure", "dt_scale": dts, "rho_jitter": rj, "sample_err": (pf1 + pf2)[:2]})

            analog_speedup = sup_total / max(1, tot_steps)
            cum_speedup = raw_total / max(1, tot_steps)
            target_max_rk4 = int(sup_total * 0.68)
            if tot_steps > target_max_rk4:
                cex.append(
                    {
                        "kind": "insufficient_rk4_reduction",
                        "morphed_rk4_steps": tot_steps,
                        "target_max_rk4_steps": target_max_rk4,
                    }
                )

            all_acc = ok1 and ok2 and (p_pass == len(p_list))
            emp_ok = all_acc and (tot_steps <= target_max_rk4)
            pareto = (cum_speedup * 15.0 + min(m1, m2) * 8.0) if all_acc else (-100.0 + p_pass * 10.0)
            metrics = {
                "raw_rk4_steps": raw_total,
                "post_supercompiler_rk4_steps": sup_total,
                "morphed_analog_rk4_steps": tot_steps,
                "analog_manifold_speedup_x": round(analog_speedup, 3),
                "cumulative_total_rk4_speedup_x": round(cum_speedup, 3),
                "nominal_12_of_12_exact": bool(ok1 and ok2),
                "neon_jitter_survival": f"{p_pass}/{len(p_list)}",
                "min_battery_charge_margin": round(min(m1, m2), 4),
            }
            return emp_ok, pareto, metrics, cex

        return baseline_metrics, prompt, neon_instr, _oracle

    # =======================================================================
    # MISSION M4: Embodied Multi-Epoch AMB Living & Morphing Across 5 Regimes
    # =======================================================================
    def _build_m4_context_and_oracle(
        self,
    ) -> Tuple[
        Dict[str, Any],
        str,
        str,
        Callable[[Dict[str, Any], List[Dict[str, Any]]], Tuple[bool, float, Dict[str, Any], List[Dict[str, Any]]]],
    ]:
        regime_schedule: Tuple[Tuple[str, float, int], ...] = (
            ("E1_turbulent", 0.5, 25),
            ("E2_critical_flicker", 5.0, 25),
            ("E3_collapse_deadzone", 20.0, 25),
            ("E4_hot_frozen_cavitation", 65.0, 25),
            ("E5_super_extinction", 150.0, 25),
        )

        # Measure static un-morphed survival across all 16 4-bit nibbles on 4 low-degree nodes [5, 8, 10, 11]
        default_carriers = [5, 8, 10, 11]

        def _simulate_5regime_packet(
            carriers: Sequence[int],
            f_mass: Optional[SafeMathExpr],
            f_zbias: Optional[SafeMathExpr],
            f_rbias: Optional[SafeMathExpr],
            pre_ignite: bool,
            schedule_override: Sequence[Tuple[str, float, int]] = regime_schedule,
            crosstalk_hub_amp: float = 15.0,
        ) -> Tuple[int, int, float, List[Dict[str, Any]]]:
            exact_packets = 0
            exact_bits = 0
            worst_contrast = 1e9
            failures: List[Dict[str, Any]] = []
            carrier_set = set(carriers)

            for nibble in range(16):
                bits = [(nibble >> b) & 1 for b in range(4)]
                phys, _ = create_engine(self.raw_nodes, self.raw_edges, rng_seed=42)
                for n in phys.nodes:
                    n["rho"] = 0.20
                for b_idx, cid in enumerate(carriers):
                    if bits[b_idx] == 1:
                        phys.node_by_id[cid]["rho"] = 55.0
                        if pre_ignite:
                            # Allowed physical 1-tick low-damping local stellar ignition only if J >= Jcrit!
                            phys.compute_pressure(0.1)
                            nd_c = phys.node_by_id[cid]
                            j_c = nd_c["rho"] / (abs(nd_c["p"]) + 1e-6)
                            if j_c >= phys.jeans_cfg["Jcrit"]:
                                nd_c["isStellar"] = True
                                nd_c["isConstellation"] = True

                # Inject adversarial background crosstalk on mega-hub loch[13] & christ[2]
                for hub_id in (2, 13):
                    if hub_id not in carrier_set:
                        phys.node_by_id[hub_id]["rho"] += crosstalk_hub_amp

                for ep_idx, (_, d_ep, n_steps) in enumerate(schedule_override, start=1):
                    # Embodied AMB reads current manifold state & morphs node metrics/gates in-flight!
                    if f_mass is not None and f_zbias is not None and f_rbias is not None:
                        for n in phys.nodes:
                            nid = n["id"]
                            env_ep = {
                                "damping": float(d_ep),
                                "dt": 0.12,
                                "c_press": 0.1,
                                "rho": float(n["rho"]),
                                "deg": float(self.deg_by_id[nid]),
                                "wdeg": float(self.wdeg_by_id[nid]),
                                "is_carrier": 1.0 if nid in carrier_set else 0.0,
                                "epoch_idx": float(ep_idx),
                            }
                            m_v = max(0.25, min(250.0, f_mass.evaluate(env_ep)))
                            # Enforce active physics constraint: z_bias >= -11.7 => z_gate = sigmoid(10 + z_bias) >= 0.15!
                            z_v = max(-11.7, min(12.0, f_zbias.evaluate(env_ep)))
                            r_v = max(-18.0, min(12.0, f_rbias.evaluate(env_ep)))
                            n["semanticMass"] = m_v
                            n["semanticMass0"] = m_v
                            n["z_bias"] = z_v
                            n["r_bias"] = r_v

                        if pre_ignite:
                            phys.compute_pressure(0.1)
                            for cid in carriers:
                                nd_c = phys.node_by_id[cid]
                                j_c = nd_c["rho"] / (abs(nd_c["p"]) + 1e-6)
                                if j_c >= phys.jeans_cfg["Jcrit"]:
                                    nd_c["isStellar"] = True

                    for _ in range(n_steps):
                        phys.step(0.12, 0.1, d_ep)

                carrier_rhos = [float(phys.node_by_id[cid]["rho"]) for cid in carriers]
                hi_rhos = [carrier_rhos[i] for i in range(4) if bits[i] == 1]
                lo_rhos = [carrier_rhos[i] for i in range(4) if bits[i] == 0]

                # Fixed physical threshold readout (`rho >= 0.50` -> bit `1`, `< 0.50` -> bit `0`)
                decoded = [1 if r >= 0.50 else 0 for r in carrier_rhos]
                bit_matches = sum(1 for i in range(4) if decoded[i] == bits[i])
                exact_bits += bit_matches

                if hi_rhos and lo_rhos:
                    contrast = min(hi_rhos) / max(1e-6, max(lo_rhos))
                    worst_contrast = min(worst_contrast, contrast)
                elif hi_rhos:
                    worst_contrast = min(worst_contrast, min(hi_rhos) / 0.10)

                if decoded == bits and (not hi_rhos or min(hi_rhos) >= 0.50) and (not lo_rhos or max(lo_rhos) <= 0.15):
                    exact_packets += 1
                else:
                    failures.append(
                        {
                            "nibble": nibble,
                            "sent_bits": bits,
                            "decoded_bits": decoded,
                            "final_carrier_rhos": [round(x, 5) for x in carrier_rhos],
                        }
                    )

            if worst_contrast > 1e8:
                worst_contrast = 0.0
            return exact_packets, exact_bits, round(worst_contrast, 3), failures

        base_pkts, base_bits, base_snr, _ = _simulate_5regime_packet(
            default_carriers, None, None, None, pre_ignite=False
        )
        low_deg_candidates = [
            {"id": nid, "label": next(n["label"] for n in self.raw_nodes if n["id"] == nid), "deg": self.deg_by_id[nid]}
            for nid in sorted(self.deg_by_id, key=lambda k: (self.deg_by_id[k], k))[:12]
        ]

        baseline_metrics = {
            "epochs": [f"{nm}(d={dv},steps={st})" for nm, dv, st in regime_schedule],
            "unmorphed_packets_decoded_of_16": base_pkts,
            "unmorphed_bits_decoded_of_64": base_bits,
            "unmorphed_min_contrast_ratio": base_snr,
            "low_degree_candidate_nodes": low_deg_candidates[:8],
        }

        prompt = (
            "=== MISSION M4: EMBODIED MULTI-EPOCH AMB MORPHING LIVE ACROSS 5 REGIME SHOCKS (`d = 0.5 -> 150.0`) ===\n"
            "A 4-bit topological working-memory packet (`16` states `0000..1111`, bit `1` initialized at `rho = 55.0`, "
            "bit `0` at `rho = 0.20`, readout threshold `rho >= 0.50` for `1` and `<= 0.15` for `0` at step 125) must "
            "survive a SINGLE continuous 140-node `SOLEngine` run across 5 consecutive 25-step regime epochs (with `15.0` "
            "crosstalk noise injected onto hubs `christ[2]` and `loch[13]`):\n"
            "  `E1: d=0.5 (Turbulent)` -> `E2: d=5.0 (Flicker)` -> `E3: d=20.0 (Dead-Zone)` -> `E4: d=65.0 (Cavitation)` -> `E5: d=150.0 (Super-Extinction)`!\n\n"
            f"UN-MORPHED STATIC BASELINE: `{base_pkts}/16` packets survived (`{base_bits}/64` bits; `d=150.0` kills cold nodes in 1 tick "
            "and `d=0.5..65` scrambles/cavitates unshielded carriers!).\n"
            f"Candidate low-degree peripheral nodes (`1..140`): {json.dumps(low_deg_candidates[:8])}\n\n"
            "HOW EMBODIED IN-FLIGHT MORPHING WORKS AT EACH EPOCH BOUNDARY (`ep_idx = 1..5`):\n"
            f"- Allowed policy variables (`epoch_mass_expr`, `epoch_z_bias_expr`, `epoch_r_bias_expr`): {sorted(EMBODIED_EPOCH_VARS)}\n"
            "- ACTIVE-DYNAMICS CONSTRAINT: `epoch_z_bias_expr` is clamped to `[-11.7, +12.0]` so `z_gate = 1/(1 + exp(-(10 + z_bias))) >= 0.154` "
            "(the manifold is NEVER frozen; real damping & flux physics run every single tick!).\n"
            "- `epoch_r_bias_expr` (`clamped [-18, +12]`) modulates `r_gate` (`p_eff = r_gate * p` in `delta_p = p_src - p_dst`), "
            "allowing AMB to insulate carrier basins from crosstalk/cavitation leak while `epoch_mass_expr` + `pre_ignite_carriers = true` "
            "ensures active `'1'` bits (`rho = 55`) satisfy `J = rho / (c_press * ln(1 + rho/m) + 1e-6) >= 18.0` (`isStellar = True`, "
            "`starDampingFactor = 0.18`), whereas inactive `'0'` bits (`rho = 0.20`) MUST NOT cross `J >= 18.0` (keep `m = 1.0` when `rho < 2.0` "
            "so `'0'` bits decay cleanly below `0.15` instead of igniting into stars!).\n"
            "- Note at `E5 (d = 150.0, 25 steps)` with `z_gate = 0.154` and `star_factor = 0.18`: single-tick stellar decay is "
            "`150 * 0.012 * 0.18 * 0.154 = 0.0499`, so `(1 - 0.0499)^25 = 0.278` (`55 * 0.278 ~ 15.0 >> 0.50`!), while non-stellar `'0'` bits decay to `< 0.001`!\n\n"
            "REQUIREMENTS:\n"
            "1. Choose 4 distinct `carrier_nodes` (`1..140`, none in `{2, 13}`) and synthesize `{epoch_mass_expr, epoch_z_bias_expr, "
            "epoch_r_bias_expr, pre_ignite_carriers}` achieving **`16/16` (`100%`, `64/64` bits) packet survival** with "
            "**`worst_contrast >= 10.0x`** nominally AND under `Neon`'s adversarial `d = 210.0` super-extinction & crosstalk shocks!\n"
            "2. Prove a non-vacuous Core Lean 4.36.0 theorem + existential `∃` witness (`AMB.Morph.MultiRegimePacketInvariance`) "
            "proving bit-1 stellar survival > readout threshold and bit-0 non-stellar decay < low threshold across multi-regime damping."
        )

        neon_instr = (
            "Each item in `perturbations` must be `{\"e5_damping\": float, \"crosstalk_amp\": float}` with "
            "`e5_damping in [150.0, 220.0]` and `crosstalk_amp in [15.0, 45.0]` testing whether high hub crosstalk "
            "corrupts `'0'` carrier bits or `d = 220.0` extinguishes `'1'` carrier bits!"
        )

        def _oracle(
            cfg: Dict[str, Any], neon_perturbs: List[Dict[str, Any]]
        ) -> Tuple[bool, float, Dict[str, Any], List[Dict[str, Any]]]:
            raw_c = [int(x) for x in (cfg.get("carrier_nodes") or default_carriers) if isinstance(x, (int, float))]
            carriers = [x for x in dict.fromkeys(raw_c) if x in self.deg_by_id and x not in (2, 13)][:4]
            if len(carriers) < 4:
                carriers = default_carriers

            f_m = SafeMathExpr(str(cfg.get("epoch_mass_expr", "base_mass" if "base_mass" in EMBODIED_EPOCH_VARS else "1.0")), EMBODIED_EPOCH_VARS)
            f_z = SafeMathExpr(str(cfg.get("epoch_z_bias_expr", "0.0")), EMBODIED_EPOCH_VARS)
            f_r = SafeMathExpr(str(cfg.get("epoch_r_bias_expr", "0.0")), EMBODIED_EPOCH_VARS)
            pre_ig = bool(cfg.get("pre_ignite_carriers", True))

            pkts, bits_ok, snr, fails = _simulate_5regime_packet(
                carriers, f_m, f_z, f_r, pre_ignite=pre_ig
            )
            cex: List[Dict[str, Any]] = list(fails[:3])

            p_list = (neon_perturbs or [{"e5_damping": 210.0, "crosstalk_amp": 35.0}])[:3]
            p_pass = 0
            for pt in p_list:
                e5_d = max(150.0, min(220.0, float(pt.get("e5_damping", 200.0))))
                ct_a = max(15.0, min(45.0, float(pt.get("crosstalk_amp", 30.0))))
                shock_sched = (
                    ("E1_turbulent", 0.5, 25),
                    ("E2_critical_flicker", 5.0, 25),
                    ("E3_collapse_deadzone", 20.0, 25),
                    ("E4_hot_frozen_cavitation", 65.0, 25),
                    ("E5_super_extinction_shock", e5_d, 25),
                )
                spkts, _, ssnr, sfails = _simulate_5regime_packet(
                    carriers, f_m, f_z, f_r, pre_ignite=pre_ig, schedule_override=shock_sched, crosstalk_hub_amp=ct_a
                )
                if spkts == 16 and ssnr >= 5.0:
                    p_pass += 1
                else:
                    cex.append(
                        {
                            "kind": "neon_regime_shock_failure",
                            "e5_damping": e5_d,
                            "crosstalk_amp": ct_a,
                            "packets_survived": spkts,
                            "snr": ssnr,
                            "sample": sfails[:1],
                        }
                    )

            emp_ok = (pkts == 16) and (snr >= 10.0) and (p_pass == len(p_list))
            pareto = pkts * 5.0 + math.log10(max(1.0, snr)) * 12.0 + p_pass * 8.0
            metrics = {
                "carrier_nodes": carriers,
                "packets_decoded_of_16": pkts,
                "bits_decoded_of_64": bits_ok,
                "min_bit1_to_bit0_contrast_x": snr,
                "neon_shock_survival": f"{p_pass}/{len(p_list)}",
            }
            return emp_ok, pareto, metrics, cex

        return baseline_metrics, prompt, neon_instr, _oracle

    # =======================================================================
    # Orchestrate All 4 Parallel Missions + Adaptive $0.50-$1.00 Deepening
    # =======================================================================
    def run_all_missions(
        self,
        checkpoint_path: Optional[Path] = None,
        resume_report_path: Optional[Path] = None,
    ) -> MorphogenicEngineReport:
        from tools.cloud.job_entrypoint import verify_sacred_hashes

        t0 = time.perf_counter()
        sacred_before = verify_sacred_hashes(_SOL_ROOT)

        prior_wall_sec = 0.0
        prior_deepening = 0
        prior_session_calls = 0
        prior_session_cost = 0.0
        prior_tokens_in = 0
        prior_tokens_out = 0
        prior_vis_tokens_out = 0
        prior_think_tokens = 0
        prior_carbon_calls = 0
        prior_neon_calls = 0
        prior_missions_by_id: Dict[str, Dict[str, Any]] = {}
        if resume_report_path is not None and resume_report_path.exists():
            prev_data = json.loads(resume_report_path.read_text(encoding="utf-8"))
            prior_wall_sec = float(prev_data.get("wall_clock_sec", 0.0))
            prior_deepening = int(prev_data.get("pareto_deepening_waves_run", 0))
            prev_llm = prev_data.get("llm_telemetry", {})
            prior_session_calls = int(prev_llm.get("session_calls", 0))
            prior_session_cost = float(prev_llm.get("session_cost_usd", 0.0))
            prior_tokens_in = int(prev_llm.get("session_tokens_in", 0))
            prior_tokens_out = int(prev_llm.get("session_tokens_out", 0))
            prior_vis_tokens_out = int(prev_llm.get("session_visible_tokens_out", prior_tokens_out))
            prior_think_tokens = int(prev_llm.get("session_thinking_tokens", 0))
            prior_carbon_calls = int(prev_llm.get("carbon_calls", 0))
            prior_neon_calls = int(prev_llm.get("neon_calls", 0))
            for pm in prev_data.get("missions", []):
                prior_missions_by_id[pm["mission_id"]] = pm

        if self.verbose:
            print("=" * 94)
            print(
                f"LAUNCHING SOL-AMB MORPHOGENIC MANIFOLD ENGINE "
                f"(workers={self.max_workers}, target=${self.governor.min_target_usd:.2f}-${self.governor.max_target_usd:.2f})"
            )
            print("=" * 94)

        mission_specs = [
            (
                "M1_d20_deadzone_monopole_and_gate_resurrection",
                "Shattering the d=20 Dead-Zone Monopole & Resurrecting d=20 Transport Logic Gates",
                M1_M2_SCHEMA,
                "AMB.Morph.DeadZoneResurrection",
                self._build_m1_context_and_oracle,
            ),
            (
                "M2_d5_synth_growth_inverse_jeans_homeostasis",
                "Curing the SynthSpawner Inverse-Jeans Paradox on 280-Node Doubled Manifolds (d=5.0)",
                M1_M2_SCHEMA,
                "AMB.Morph.SynthHomeostasis",
                self._build_m2_context_and_oracle,
            ),
            (
                "M3_manifold_group_analog_wormhole_codesign",
                "Self-Morphing ManifoldGroup Analog Wormhole & Memristive Latch Co-Design",
                M3_ANALOG_SCHEMA,
                "AMB.Morph.AnalogWormholeLatch",
                self._build_m3_context_and_oracle,
            ),
            (
                "M4_embodied_5regime_autopoietic_packet_survival",
                "Embodied Multi-Epoch AMB Morphing Live Across 5 Regime Shocks (d=0.5 -> 150.0)",
                M4_EMBODIED_SCHEMA,
                "AMB.Morph.MultiRegimePacketInvariance",
                self._build_m4_context_and_oracle,
            ),
        ]

        # Build contexts & track active state per mission
        mission_states: List[Dict[str, Any]] = []
        for mid, title, schema, def_ns, builder_fn in mission_specs:
            if self.verbose:
                print(f"\n[Pre-Flight] Extracting spatiotemporal manifold tensors for {mid}...")
            base_m, prompt, neon_ins, oracle_fn = builder_fn()
            ms_entry: Dict[str, Any] = {
                "mission_id": mid,
                "title": title,
                "schema": schema,
                "default_ns": def_ns,
                "baseline_metrics": base_m,
                "prompt": prompt,
                "neon_instr": neon_ins,
                "oracle_fn": oracle_fn,
                "waves": 0,
                "history": [],
                "best_verified": None,
                "pareto_curve": [],
            }
            if mid in prior_missions_by_id:
                pm = prior_missions_by_id[mid]
                all_restored = [CandidateWaveEvaluation(**row) for row in pm.get("wave_history", [])]
                non_empty_restored = [r for r in all_restored if r.morphism_config]
                # Preserve valid candidate evaluations; drop pure empty HTTP-429 error placeholders
                restored_hist = non_empty_restored if non_empty_restored else (all_restored if pm.get("solved") else [])
                if restored_hist:
                    max_w = max((r.wave_index for r in restored_hist), default=0)
                    ms_entry["waves"] = max(max_w, int(pm.get("waves_executed", 0)) if pm.get("solved") else max_w)
                    ms_entry["history"] = restored_hist
                    ms_entry["pareto_curve"] = list(pm.get("pareto_progression", []))
                    verified_prev = [r for r in restored_hist if r.fully_verified]
                    if pm.get("solved") and verified_prev:
                        ms_entry["best_verified"] = max(verified_prev, key=lambda r: r.pareto_score)
                        if not ms_entry["pareto_curve"]:
                            ms_entry["pareto_curve"] = [ms_entry["best_verified"].pareto_score]
                        if self.verbose:
                            print(
                                f"  [Hydrated Solved Mission] {mid} -> "
                                f"best_pareto={ms_entry['best_verified'].pareto_score:.3f}"
                            )
                    elif self.verbose:
                        print(
                            f"  [Hydrated Partial History] {mid} -> "
                            f"waves={ms_entry['waves']}, candidates={len(restored_hist)}"
                        )
            mission_states.append(ms_entry)

        def _write_checkpoint(deepening_cnt: int) -> None:
            if checkpoint_path is None:
                return
            checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
            snap = {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "spend_usd": round(self.governor.current_spend(self._shared_llm), 6),
                "deepening_waves": deepening_cnt,
                "missions": [
                    {
                        "mission_id": ms["mission_id"],
                        "solved": ms["best_verified"] is not None,
                        "waves": ms["waves"],
                        "pareto_curve": ms["pareto_curve"],
                    }
                    for ms in mission_states
                ],
            }
            checkpoint_path.write_text(json.dumps(snap, indent=2) + "\n", encoding="utf-8")

        # Phase 1: Solve all 4 Morphogenic Missions via Parallel 4-Worker Beam Search
        for ms in mission_states:
            if ms["best_verified"] is not None:
                continue
            for w_num in range(1, self.max_waves_per_mission + 1):
                if not self.governor.can_launch_wave(self._shared_llm, force_if_unsolved=(ms["best_verified"] is None)):
                    break
                ms["waves"] += 1
                wave_evals = self._execute_parallel_wave(
                    mission_id=ms["mission_id"],
                    wave_idx=ms["waves"],
                    base_prompt=ms["prompt"],
                    schema=ms["schema"],
                    default_ns=ms["default_ns"],
                    neon_instructions=ms["neon_instr"],
                    evaluate_fn=ms["oracle_fn"],
                    prior_best=ms["best_verified"],
                    prior_failures=ms["history"][-self.max_workers :],
                )
                ms["history"].extend(wave_evals)
                verified_in_wave = [r for r in wave_evals if r.fully_verified]
                if verified_in_wave:
                    top_cand = max(verified_in_wave, key=lambda r: r.pareto_score)
                    if ms["best_verified"] is None or top_cand.pareto_score > ms["best_verified"].pareto_score:
                        ms["best_verified"] = top_cand
                if ms["best_verified"] is not None:
                    ms["pareto_curve"].append(ms["best_verified"].pareto_score)
                    _write_checkpoint(0)
                    break
                _write_checkpoint(0)

        # Phase 2: Autopoietic Pareto Morphism Deepening Waves while spend < min_target_usd ($0.50)
        deepening_waves = 0
        rr_idx = 0
        while self.governor.needs_pareto_deepening(self._shared_llm) and deepening_waves < 12:
            ms = mission_states[rr_idx % len(mission_states)]
            rr_idx += 1
            deepening_waves += 1
            ms["waves"] += 1
            if self.verbose:
                print(
                    f"\n[Pareto Deepening Wave #{deepening_waves}] Evolving stronger manifold morphism on "
                    f"{ms['mission_id']} (spend=${self.governor.current_spend(self._shared_llm):.4f} < ${self.governor.min_target_usd:.2f})..."
                )
            wave_evals = self._execute_parallel_wave(
                mission_id=ms["mission_id"],
                wave_idx=ms["waves"],
                base_prompt=ms["prompt"],
                schema=ms["schema"],
                default_ns=ms["default_ns"],
                neon_instructions=ms["neon_instr"],
                evaluate_fn=ms["oracle_fn"],
                prior_best=ms["best_verified"],
                prior_failures=ms["history"][-self.max_workers :],
            )
            ms["history"].extend(wave_evals)
            verified_in_wave = [r for r in wave_evals if r.fully_verified]
            if verified_in_wave:
                top_cand = max(verified_in_wave, key=lambda r: r.pareto_score)
                if ms["best_verified"] is None or top_cand.pareto_score > ms["best_verified"].pareto_score:
                    ms["best_verified"] = top_cand
            if ms["best_verified"] is not None:
                ms["pareto_curve"].append(ms["best_verified"].pareto_score)
            _write_checkpoint(deepening_waves)

        sacred_after = verify_sacred_hashes(_SOL_ROOT)
        sacred_ok = bool(sacred_before) and (sacred_before == sacred_after)

        mission_reports: List[MorphogenicMissionReport] = []
        for ms in mission_states:
            win: Optional[CandidateWaveEvaluation] = ms["best_verified"]
            if win is None and ms["history"]:
                fallback_cand = max(ms["history"], key=lambda r: (r.empirical_passed, r.lean_approved, r.pareto_score))
            else:
                fallback_cand = win
            mission_reports.append(
                MorphogenicMissionReport(
                    mission_id=ms["mission_id"],
                    title=ms["title"],
                    solved=(win is not None),
                    waves_executed=ms["waves"],
                    candidates_evaluated=len(ms["history"]),
                    baseline_metrics=ms["baseline_metrics"],
                    best_pareto_score=win.pareto_score if win else -999.0,
                    pareto_progression=ms["pareto_curve"],
                    winning_persona=win.persona if win else (fallback_cand.persona if fallback_cand else ""),
                    winning_hypothesis=win.hypothesis if win else (fallback_cand.hypothesis if fallback_cand else ""),
                    winning_morphism=win.morphism_config if win else (fallback_cand.morphism_config if fallback_cand else {}),
                    winning_metrics=win.empirical_metrics if win else (fallback_cand.empirical_metrics if fallback_cand else {}),
                    lean_namespace=ms["default_ns"],
                    lean_theorem_full_name=win.lean_theorem_full_name if win else "",
                    lean_witness_full_name=win.lean_witness_full_name if win else "",
                    lean_axioms=win.lean_axioms if win else [],
                    lean_witness_axioms=win.lean_witness_axioms if win else [],
                    lean_code=win.lean_code if win else "",
                    wave_history=ms["history"],
                )
            )

        llm_telem: Dict[str, Any] = {}
        if self._shared_llm is not None:
            run_vis = int(getattr(self._shared_llm, "session_visible_tokens_out", self._shared_llm.session_tokens_out))
            run_think = int(getattr(self._shared_llm, "session_thinking_tokens", 0))
            run_c_calls = len(getattr(self.carbon, "call_history", []))
            run_n_calls = len(getattr(self.neon, "call_history", []))
            llm_telem = {
                "last_run_calls": self._shared_llm.session_calls,
                "last_run_cost_usd": round(self._shared_llm.session_cost_usd, 6),
                "last_run_tokens_in": self._shared_llm.session_tokens_in,
                "last_run_tokens_out": self._shared_llm.session_tokens_out,
                "last_run_visible_tokens_out": run_vis,
                "last_run_thinking_tokens": run_think,
                "last_run_carbon_calls": run_c_calls,
                "last_run_neon_calls": run_n_calls,
                "fatal_quota_error": getattr(self._shared_llm, "fatal_quota_error", None),
                "session_calls": prior_session_calls + self._shared_llm.session_calls,
                "session_cost_usd": round(prior_session_cost + self._shared_llm.session_cost_usd, 6),
                "session_tokens_in": prior_tokens_in + self._shared_llm.session_tokens_in,
                "session_tokens_out": prior_tokens_out + self._shared_llm.session_tokens_out,
                "session_visible_tokens_out": prior_vis_tokens_out + run_vis,
                "session_thinking_tokens": prior_think_tokens + run_think,
                "carbon_calls": prior_carbon_calls + run_c_calls,
                "neon_calls": prior_neon_calls + run_n_calls,
            }

        solved_total = sum(1 for mr in mission_reports if mr.solved)
        return MorphogenicEngineReport(
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            wall_clock_sec=round(prior_wall_sec + (time.perf_counter() - t0), 3),
            sacred_hashes_intact=sacred_ok,
            workers_parallelism=self.max_workers,
            budget_target_window_usd=(self.governor.min_target_usd, self.governor.max_target_usd),
            total_missions=len(mission_reports),
            missions_solved=solved_total,
            pareto_deepening_waves_run=prior_deepening + deepening_waves,
            llm_telemetry=llm_telem,
            missions=mission_reports,
        )
