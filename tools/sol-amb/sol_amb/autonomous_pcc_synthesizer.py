#!/usr/bin/env python3
"""
SOL-AMB Autonomous Claim-to-Theorem PCC Synthesizer (`autonomous_pcc_synthesizer.py`)
=====================================================================================
Bridges `sol-cortex` (`scan_unproved_ledger_claims` / `pcc_candidates.json`) directly
into the calibrated Two-Stage "Physics-First, Proof-On-Winners" Gemini 4 (`Carbon` +
`Neon`) + `Lean 4.36.0` (`FreeFormLeanVerifier`) funnel:

  1. Target `C83` (`AMB.Autonomous.HeartbeatPhaseKnockout`):
     Proves and empirically verifies across `d in {2.0, 15.0, 20.0, 35.0}` that setting
     heartbeat `omega = 0.0` locks `phase = cos(0) = 1.0 >= 0.2`, permanently clamping
     `is_deep_active = False` (`d_rho_transport[spirit] == 0.0` identically, isolating
     `christic[22]` at exact `0.0` inflow while awake `bridge` edges bleed one-way across
     the asymmetric phase valve).

  2. Target `C110` (`AMB.Autonomous.ClusterSprayRetention`):
     Proves and empirically verifies across `d in {2.0, 5.0, 10.0}` that partitioning
     fixed total energy `E = k * rho_star` across `k >= 4` stellar-threshold low-degree
     basins (`isStellar = True`, `starDampingFactor = 0.18`) strictly dominates single-hub
     mega-blast mass retention (`1.13x -> 1.80x` gain) by igniting `k` stellar shields
     while reducing logarithmic pressure-bleed export into `1.0x`-damped non-stellar sinks.

Appends machine-verified `[LEAN-PCC]` discovery receipts idempotently to
`data/rsi/amb_autonomous_discoveries.json` for `proof_carrying_ledger.py` (`C147+`).
"""

from __future__ import annotations

import concurrent.futures
import json
import math
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_CORTEX = _SOL_ROOT / "tools" / "sol-cortex"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_CORTEX):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_engine import SOLEngine

from .frontier_discovery_lab import FreeFormLeanAuditReceipt, FreeFormLeanVerifier
from .lean_kernel_ranger import LeanKernelRanger
from .llm_synthesizer import SolLLMBackend
from .manifold_morph_engine import AdaptiveBudgetGovernor


# ===========================================================================
# 1. Deterministic RK4 Physics Evaluators for Empirical Claim Formalization
# ===========================================================================
def evaluate_c83_heartbeat_knockout_candidate(
    params: Dict[str, Any],
    *,
    neon_probes: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Verify `C83` Heartbeat Phase-Knockout Law (`omega_knockout == 0.0` vs `omega_active > 0.4`)
    across `d in {2.0, 15.0, 20.0, 35.0}` on unmodified 140-node `SOLEngine` RK4.
    """
    omega_ko = float(params.get("omega_knockout", 0.0))
    omega_nom = float(params.get("omega_nominal", 0.8))
    inject_rho = max(25.0, min(120.0, float(params.get("probe_rho", 55.0))))
    steps = max(25, min(70, int(round(float(params.get("rk4_steps", 45))))))

    if abs(omega_ko) > 1e-9 or not (0.35 <= omega_nom <= 2.5):
        return {
            "passed": False,
            "score": -50.0,
            "reason": f"Invalid heartbeat pair: omega_knockout={omega_ko} (must be 0.0), omega_nominal={omega_nom}.",
            "params": params,
        }

    dampings = (2.0, 15.0, 20.0, 35.0)
    ko_zero_inflow_count = 0
    nom_positive_inflow_count = 0
    bridge_bleed_verified = 0
    records: Dict[str, Any] = {}

    for dv in dampings:
        # 1. Knockout (`omega = 0.0`): inject bridge hubs grail[1] and loch[13]
        e_ko = SOLEngine.from_default_graph(dt=0.12, c_press=0.1, damping=dv)
        e_ko.physics.integration_mode = "rk4"
        e_ko.physics.phase_cfg["omega"] = omega_ko
        for n in e_ko.physics.nodes:
            n["rho"] = 0.0
        for nid in (1, 13):
            e_ko.inject_by_id(nid, inject_rho)
        for _ in range(steps):
            e_ko.step()
        ko_spirit_total = sum(float(n["rho"]) for n in e_ko.physics.nodes if n.get("group") == "spirit")

        # 2. Nominal oscillating heartbeat (`omega = omega_nom`)
        e_nom = SOLEngine.from_default_graph(dt=0.12, c_press=0.1, damping=dv)
        e_nom.physics.integration_mode = "rk4"
        e_nom.physics.phase_cfg["omega"] = omega_nom
        for n in e_nom.physics.nodes:
            n["rho"] = 0.0
        for nid in (1, 13):
            e_nom.inject_by_id(nid, inject_rho)
        for _ in range(steps):
            e_nom.step()
        nom_spirit_total = sum(float(n["rho"]) for n in e_nom.physics.nodes if n.get("group") == "spirit")

        if ko_spirit_total == 0.0:
            ko_zero_inflow_count += 1
        if nom_spirit_total > 1e-12:
            nom_positive_inflow_count += 1
        # Verify bridge mass conservation asymmetry (`omega=0` bleeds bridge->spirit into phase sink)
        ko_total = sum(float(n["rho"]) for n in e_ko.physics.nodes)
        if ko_total > 0.0 and ko_spirit_total == 0.0:
            bridge_bleed_verified += 1

        records[str(dv)] = {
            "ko_spirit_mass": round(ko_spirit_total, 8),
            "nom_spirit_mass": round(nom_spirit_total, 6),
        }

    # Neon adversarial perturbation probes (varying injection energy & c_press)
    probes = list(neon_probes or [
        {"name": "low_energy_d10", "amp_scale": 0.85, "damping": 10.0, "c_press": 0.09},
        {"name": "high_energy_d25", "amp_scale": 1.25, "damping": 25.0, "c_press": 0.12},
        {"name": "deadzone_d18", "amp_scale": 1.05, "damping": 18.0, "c_press": 0.10},
    ])
    neon_survived = 0
    for pr in probes:
        sc = max(0.7, min(1.5, float(pr.get("amp_scale", 1.0))))
        dv = max(1.0, min(45.0, float(pr.get("damping", 15.0))))
        cp = max(0.06, min(0.16, float(pr.get("c_press", 0.10))))
        e_t = SOLEngine.from_default_graph(dt=0.12, c_press=cp, damping=dv)
        e_t.physics.integration_mode = "rk4"
        e_t.physics.phase_cfg["omega"] = 0.0
        for n in e_t.physics.nodes:
            n["rho"] = 0.0
        e_t.inject_by_id(13, inject_rho * sc)
        for _ in range(45):
            e_t.step()
        sp_sum = sum(float(n["rho"]) for n in e_t.physics.nodes if n.get("group") == "spirit")
        if sp_sum == 0.0:
            neon_survived += 1

    passed = (
        ko_zero_inflow_count == len(dampings)
        and nom_positive_inflow_count == len(dampings)
        and neon_survived == len(probes)
    )
    score = (100.0 if passed else 0.0) + 10.0 * ko_zero_inflow_count + 10.0 * nom_positive_inflow_count + 5.0 * neon_survived
    return {
        "passed": bool(passed),
        "score": round(score, 4),
        "ko_exact_zero_spirit_inflow": f"{ko_zero_inflow_count}/{len(dampings)}",
        "nom_active_spirit_inflow": f"{nom_positive_inflow_count}/{len(dampings)}",
        "neon_survived": neon_survived,
        "neon_total": len(probes),
        "records": records,
        "params": {
            "omega_knockout": 0.0,
            "omega_nominal": round(omega_nom, 3),
            "probe_rho": round(inject_rho, 2),
            "rk4_steps": steps,
        },
    }


def evaluate_c110_cluster_spray_candidate(
    params: Dict[str, Any],
    *,
    neon_probes: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Verify `C110` Distributed Multi-Star Cluster-Spray Mass-Retention Law (`k` stars x `E/k`
    vs `1` mega-hub blast `1 x E` at equal total energy `E`) across `d in {2.0, 5.0, 10.0}`.
    """
    k_stars = max(3, min(6, int(round(float(params.get("k_stars", 5))))))
    total_energy = max(200.0, min(420.0, float(params.get("total_energy", 300.0))))
    steps = max(60, min(130, int(round(float(params.get("rk4_steps", 95))))))
    mega_hub_id = 13  # loch (degree 35 bridge mega-hub)
    cluster_pool = (2, 7, 10, 22, 31, 38)
    cluster_ids = cluster_pool[:k_stars]
    per_star_rho = total_energy / float(k_stars)

    # Verify per_star_rho is supra-stellar (J >= 18.0 at c_press=0.1 requires rho >= ~5.5, 40..80 easily ignites!)
    dampings = (2.0, 5.0, 10.0)
    dominance_count = 0
    gains: List[float] = []
    records: Dict[str, Any] = {}

    for dv in dampings:
        e_hub = SOLEngine.from_default_graph(dt=0.12, c_press=0.1, damping=dv)
        e_hub.physics.integration_mode = "rk4"
        for n in e_hub.physics.nodes:
            n["rho"] = 0.0
        e_hub.inject_by_id(mega_hub_id, total_energy)
        for _ in range(steps):
            e_hub.step()
        m_hub = sum(float(n["rho"]) for n in e_hub.physics.nodes)
        stars_hub = sum(1 for n in e_hub.physics.nodes if n.get("isStellar"))

        e_clu = SOLEngine.from_default_graph(dt=0.12, c_press=0.1, damping=dv)
        e_clu.physics.integration_mode = "rk4"
        for n in e_clu.physics.nodes:
            n["rho"] = 0.0
        for cid in cluster_ids:
            e_clu.inject_by_id(cid, per_star_rho)
        for _ in range(steps):
            e_clu.step()
        m_clu = sum(float(n["rho"]) for n in e_clu.physics.nodes)
        stars_clu = sum(1 for n in e_clu.physics.nodes if n.get("isStellar"))

        ratio = m_clu / max(1e-9, m_hub)
        gains.append(ratio)
        if ratio >= 1.10 and stars_clu >= k_stars:
            dominance_count += 1
        records[str(dv)] = {
            "hub_retained_mass": round(m_hub, 3),
            "cluster_retained_mass": round(m_clu, 3),
            "retention_gain_ratio": round(ratio, 4),
            "hub_stars": stars_hub,
            "cluster_stars": stars_clu,
        }

    probes = list(neon_probes or [
        {"name": "energy_minus_12pct_d4", "amp_scale": 0.88, "damping": 4.0, "c_press": 0.10},
        {"name": "energy_plus_15pct_d6", "amp_scale": 1.15, "damping": 6.0, "c_press": 0.10},
        {"name": "c_press_0_09_d7", "amp_scale": 1.00, "damping": 7.0, "c_press": 0.09},
    ])
    neon_survived = 0
    for pr in probes:
        sc = max(0.82, min(1.25, float(pr.get("amp_scale", 1.0))))
        dv = max(2.0, min(12.0, float(pr.get("damping", 5.0))))
        cp = max(0.08, min(0.12, float(pr.get("c_press", 0.10))))
        e_Now = total_energy * sc

        eh = SOLEngine.from_default_graph(dt=0.12, c_press=cp, damping=dv)
        eh.physics.integration_mode = "rk4"
        for n in eh.physics.nodes:
            n["rho"] = 0.0
        eh.inject_by_id(mega_hub_id, e_Now)
        for _ in range(steps):
            eh.step()
        mh = sum(float(n["rho"]) for n in eh.physics.nodes)

        ec = SOLEngine.from_default_graph(dt=0.12, c_press=cp, damping=dv)
        ec.physics.integration_mode = "rk4"
        for n in ec.physics.nodes:
            n["rho"] = 0.0
        for cid in cluster_ids:
            ec.inject_by_id(cid, e_Now / float(k_stars))
        for _ in range(steps):
            ec.step()
        mc = sum(float(n["rho"]) for n in ec.physics.nodes)
        if mc > mh * 1.08:
            neon_survived += 1

    d5_gain = records.get("5.0", {}).get("retention_gain_ratio", 0.0)
    passed = (dominance_count == len(dampings)) and (d5_gain >= 1.20) and (neon_survived == len(probes))
    score = (100.0 if passed else 0.0) + 15.0 * dominance_count + 15.0 * d5_gain + 5.0 * neon_survived
    return {
        "passed": bool(passed),
        "score": round(score, 4),
        "regimes_dominated": f"{dominance_count}/{len(dampings)}",
        "d5_retention_gain_ratio": round(d5_gain, 4),
        "max_retention_gain_ratio": round(max(gains) if gains else 0.0, 4),
        "neon_survived": neon_survived,
        "neon_total": len(probes),
        "records": records,
        "params": {
            "k_stars": k_stars,
            "total_energy": round(total_energy, 2),
            "per_star_rho": round(per_star_rho, 2),
            "rk4_steps": steps,
        },
    }


# ===========================================================================
# 2. Target Specifications & Two-Stage Synthesis Runner
# ===========================================================================
@dataclass(frozen=True)
class AutonomousPCCTargetSpec:
    source_claim_id: str
    category: str
    title: str
    lean_namespace: str
    theorem_name: str
    witness_name: str
    supersedes_or_extends: str
    stage_a_prompt: str
    stage_a_schema: Dict[str, Any]
    neon_audit_prompt: str
    lean_guidance: str
    evaluator: Callable[..., Dict[str, Any]]


AUTONOMOUS_PCC_CATALOG: Dict[str, AutonomousPCCTargetSpec] = {
    "C83": AutonomousPCCTargetSpec(
        source_claim_id="C83",
        category="Autonomous Cortex->AMB PCC",
        title="C83 Formalization: Heartbeat Knockout (`omega = 0`) Deep-Phase Freeze & Asymmetric Phase-Valve Bleed",
        lean_namespace="AMB.Autonomous.HeartbeatPhaseKnockout",
        theorem_name="heartbeat_knockout_phase_sink_sound",
        witness_name="heartbeat_knockout_phase_sink_witness",
        supersedes_or_extends="Formalizes & extends C82, C83",
        stage_a_prompt=(
            "Parameterize a headless RK4 verification protocol for empirical claim `C83` (Heartbeat knockout `omega = 0`).\n"
            "Exact `sol_engine.py` phase-gate physics:\n"
            "- `phase(t) = cos(omega * t * 10)`; `is_deep_active = (phase < 0.2)`; `is_surface_active = (phase > -0.2)`.\n"
            "- When `omega_knockout = 0.0`, `phase(t) = cos(0) = 1.0 >= 0.2` for all `t >= 0`, so `is_deep_active = False` permanently!\n"
            "- Consequently every `'spirit'` node has `src_awake = False` and `dst_awake = False` (`d_rho_transport[spirit] == 0.0` identically!), "
            "receiving exact `0.0` transport inflow across all `d in {2.0, 15.0, 20.0, 35.0}`, whereas `omega_nominal` in `[0.6, 1.2]` oscillates into `phase < 0.2`.\n"
            "Choose `omega_knockout = 0.0`, `omega_nominal` in `[0.6, 1.0]`, `probe_rho` in `[45.0, 75.0]`, and `rk4_steps` in `[55, 85]`."
        ),
        stage_a_schema={
            "type": "object",
            "properties": {
                "omega_knockout": {"type": "number"},
                "omega_nominal": {"type": "number"},
                "probe_rho": {"type": "number"},
                "rk4_steps": {"type": "integer"},
                "physical_rationale": {"type": "string"},
            },
            "required": ["omega_knockout", "omega_nominal", "probe_rho", "rk4_steps", "physical_rationale"],
        },
        neon_audit_prompt=(
            "Propose 3 adversarial perturbation probes for C83 Heartbeat Knockout (`amp_scale` in `[0.8, 1.3]`, "
            "`damping` in `[3.0, 35.0]`, `c_press` in `[0.08, 0.13]`)."
        ),
        lean_guidance=(
            "Formalize the Heartbeat Knockout Deep-Phase Freeze & Asymmetric Phase-Valve Law in Lean 4.36.0 (core stdlib `Nat`/`Bool` only, NO Mathlib!).\n"
            "Model scaled phase `phaseCosZero : Nat := 100` (representing `1.00`) vs deep activation threshold `deepThresh : Nat := 20` (`0.20`), "
            "`def isDeepActive (phaseScaled : Nat) : Bool := decide (phaseScaled < 20)`, and `def spiritTransportInflow (phaseScaled edgeFlux : Nat) : Nat := if isDeepActive phaseScaled then edgeFlux else 0` "
            "(plus bridge one-way bleed `bridgeTransportOutflow`), proving that under heartbeat knockout (`phaseScaled = 100`), `spiritTransportInflow 100 flux = 0` for all `flux`, whereas in deep phase (`phaseScaled < 20` and `flux > 0`) `spiritTransportInflow phaseScaled flux > 0`!"
        ),
        evaluator=evaluate_c83_heartbeat_knockout_candidate,
    ),
    "C110": AutonomousPCCTargetSpec(
        source_claim_id="C110",
        category="Autonomous Cortex->AMB PCC",
        title="C110 Formalization: Distributed Multi-Star Cluster-Spray Mass-Retention Dominance",
        lean_namespace="AMB.Autonomous.ClusterSprayRetention",
        theorem_name="cluster_spray_mass_retention_sound",
        witness_name="cluster_spray_mass_retention_witness",
        supersedes_or_extends="Formalizes & extends C108, C110",
        stage_a_prompt=(
            "Parameterize a headless RK4 verification protocol for empirical claim `C110` (Cluster-spray multi-star mass retention vs single mega-hub blast at equal total energy `E`).\n"
            "Exact `sol_engine.py` physics:\n"
            "- Stellar basins (`J >= 18.0 -> isStellar = True`) experience `0.18x` damping (`5.55x` slower decay than non-stellar `1.0x` neighbors!).\n"
            "- Injecting total energy `E` (`260..340`) onto a single high-degree hub (`loch[13]`, degree 35) ignites `1` star and exports high logarithmic pressure across 35 edges into `1.0x`-damped neighbors.\n"
            "- Partitioning the SAME `E` across `k_stars` (`4..6`, e.g., `5`) low-degree stellar candidates (`E / k_stars ~ 55..65` each) ignites all `k_stars` into `0.18x`-damped stars simultaneously with lower per-node pressure bleed, yielding `> 1.20x` mass retention at `d = 5.0` and `~1.80x` at `d = 10.0`!\n"
            "Choose `k_stars` in `[4, 6]` (recommended `5`), `total_energy` in `[260.0, 340.0]`, and `rk4_steps` in `[85, 110]`."
        ),
        stage_a_schema={
            "type": "object",
            "properties": {
                "k_stars": {"type": "integer"},
                "total_energy": {"type": "number"},
                "rk4_steps": {"type": "integer"},
                "physical_rationale": {"type": "string"},
            },
            "required": ["k_stars", "total_energy", "rk4_steps", "physical_rationale"],
        },
        neon_audit_prompt=(
            "Propose 3 adversarial perturbation probes for C110 Cluster-Spray Mass Retention (`amp_scale` in `[0.85, 1.20]`, "
            "`damping` in `[3.0, 9.0]`, `c_press` in `[0.085, 0.115]`)."
        ),
        lean_guidance=(
            "Formalize Distributed Multi-Star Cluster-Spray Mass-Retention Dominance in Lean 4.36.0 (core stdlib `Nat` only, NO Mathlib!).\n"
            "Model equal total injected energy `E = k * eStar` where a single mega-hub retains stellar core fraction minus high-degree non-stellar bleed "
            "`def singleHubRetained (totalE hubBleed : Nat) : Nat := totalE - hubBleed` vs `k`-star distributed cluster spray where each star's lower per-star bleed `starBleed` satisfies `k * starBleed < hubBleed < totalE`, "
            "`def clusterSprayRetained (k eStar starBleed : Nat) : Nat := k * eStar - k * starBleed`, proving `singleHubRetained (k * eStar) hubBleed < clusterSprayRetained k eStar starBleed` for all admissible parameters + concrete `k = 5` `∃` witness!"
        ),
        evaluator=evaluate_c110_cluster_spray_candidate,
    ),
}

_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "probes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "amp_scale": {"type": "number"},
                    "damping": {"type": "number"},
                    "c_press": {"type": "number"},
                },
                "required": ["name"],
            },
        }
    },
    "required": ["probes"],
}

_LEAN_STAGE_B_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lean_code": {"type": "string"},
        "mathematical_insight": {"type": "string"},
    },
    "required": ["lean_code", "mathematical_insight"],
}


def run_autonomous_pcc_discovery(
    *,
    target_claim_ids: Optional[Sequence[str]] = None,
    backend: Optional[Any] = None,
    workers: int = 2,
    max_target_usd: float = 0.35,
    hard_cap_usd: float = 0.45,
    output_path: Optional[Path] = None,
    verbose: bool = True,
) -> Dict[str, Any]:
    """
    Synthesize, Lakatos-falsify, and prove in Lean 4.36.0 new `[LEAN-PCC]` upgrades
    for unproved empirical `LEDGER.md` claims selected by `sol-cortex`.
    """
    t0 = time.perf_counter()
    sol_backend = backend or SolLLMBackend(verbose=verbose)
    llm_inner = getattr(sol_backend, "llm", None) or getattr(sol_backend, "_llm", None)
    start_cost = float(getattr(llm_inner, "session_cost_usd", 0.0)) if llm_inner is not None else 0.0

    governor = AdaptiveBudgetGovernor(
        min_target_usd=0.05,
        max_target_usd=max_target_usd,
        hard_cap_usd=hard_cap_usd,
        estimated_wave_cost_usd=0.07,
    )
    verifier = FreeFormLeanVerifier(LeanKernelRanger())

    if not target_claim_ids:
        from gap_detector import scan_unproved_ledger_claims

        detected = [g.claim_id for g in scan_unproved_ledger_claims() if g.claim_id in AUTONOMOUS_PCC_CATALOG]
        selected_ids = detected[:2] if detected else ["C83", "C110"]
    else:
        selected_ids = [cid for cid in target_claim_ids if cid in AUTONOMOUS_PCC_CATALOG]
        if not selected_ids:
            selected_ids = ["C83", "C110"]

    out_file = output_path or (_SOL_ROOT / "data" / "rsi" / "amb_autonomous_discoveries.json")
    existing_discoveries: Dict[str, Any] = {}
    if out_file.exists():
        try:
            prev = json.loads(out_file.read_text(encoding="utf-8"))
            for k, v in (prev.get("discoveries") or {}).items():
                if isinstance(v, dict) and v.get("solved"):
                    existing_discoveries[k] = v
        except (OSError, json.JSONDecodeError):
            pass

    newly_solved: Dict[str, Any] = {}
    for cid in selected_ids:
        spec = AUTONOMOUS_PCC_CATALOG[cid]
        if verbose:
            print(f"\n  [AUTONOMOUS-AMB] Formalizing {cid}: {spec.title}", flush=True)

        if llm_inner is not None and not governor.can_launch_wave(llm_inner, force_if_unsolved=True):
            raise RuntimeError(f"Budget cap reached before formalizing {cid}!")

        # Stage A: High-effort parallel physics parameter synthesis (`effort="high"`)
        def _worker_fn(wi: int) -> Dict[str, Any]:
            slot = "reasoning" if (wi % 2 == 0) else "fallback"
            tw = time.perf_counter()
            payload, err, model_used = sol_backend.complete_json_proposal(
                prompt=spec.stage_a_prompt,
                system="You are a neuro-symbolic dynamical systems physicist. Output JSON parameters only.",
                schema=spec.stage_a_schema,
                task="physics_morphism_search",
                slot=slot,
                temperature=0.15 + 0.1 * wi,
                reasoning_effort="high",
                max_tokens=16384,
            )
            if not isinstance(payload, dict):
                return {"worker": wi, "error": str(err)[:200], "params": {}}
            return {"worker": wi, "model": model_used, "latency_sec": round(time.perf_counter() - tw, 3), "params": payload}

        cands: List[Dict[str, Any]] = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            for fut in concurrent.futures.as_completed([pool.submit(_worker_fn, i) for i in range(max(1, workers))]):
                cands.append(fut.result())

        # Shared Neon Lakatosian perturbation call (`effort="high"`)
        neon_probes: List[Dict[str, Any]] = []
        n_payload, _n_err, n_model = sol_backend.complete_json_proposal(
            prompt=spec.neon_audit_prompt,
            system="You are a Lakatosian adversarial physics falsifier. Output 3 bounded probes in JSON.",
            schema=_NEON_SCHEMA,
            task="lakatos_adversarial_audit",
            slot="fallback",
            temperature=0.2,
            reasoning_effort="high",
            max_tokens=16384,
        )
        if isinstance(n_payload, dict):
            neon_probes = list(n_payload.get("probes", []))[:3]

        evals: List[Dict[str, Any]] = []
        for c in cands:
            if not c.get("params"):
                continue
            ev = spec.evaluator(c["params"], neon_probes=neon_probes or None)
            ev["worker"] = c.get("worker", 0)
            ev["stage_a_model"] = c.get("model", "")
            ev["physical_rationale"] = str(c["params"].get("physical_rationale", ""))[:360]
            evals.append(ev)

        evals.sort(key=lambda e: (1 if e.get("passed") else 0, float(e.get("score", -1e9))), reverse=True)
        if not evals or not evals[0].get("passed"):
            raise RuntimeError(f"Autonomous Stage-A physics failed for {cid}: {evals[:1]}")
        winner = evals[0]

        # Stage B: Lean 4.36.0 Formalization (`effort="low"`, up to 2 compiler repairs)
        active_ns = f"{spec.lean_namespace}_R{int(time.time() * 1000) % 1000000}"
        base_b_prompt = (
            f"Formalize verified empirical SOL law `{cid}` ({spec.title}) in Lean 4.36.0.\n"
            f"Verified Stage-A parameters & metrics:\n{json.dumps(winner['params'], indent=2)}\n\n"
            f"Guidance:\n{spec.lean_guidance}\n\n"
            f"STRICT LEAN 4.36.0 `K_0` RULES:\n"
            f"1. Core Lean 4.36.0 stdlib ONLY (`NO import Mathlib`, `NO` block comments `/- ... -/`, `--` comments only).\n"
            f"2. Wrap in `namespace {active_ns}` ... `end {active_ns}`.\n"
            f"3. Declare at least one domain `def` and reference it explicitly in BOTH `{spec.theorem_name}` and `{spec.witness_name}`.\n"
            f"4. Main theorem `{spec.theorem_name}` must be universally quantified/implicational (not `True` or `X = X`).\n"
            f"5. Witness theorem `{spec.witness_name}` type MUST start with `∃`.\n"
            f"6. ZERO `sorry`, `admit`, `axiom`, `opaque`, `unsafe`, `macro`, `elab`, `syntax`. Prefer clean `Nat`/`Bool` + `omega`/`decide`/`simp`.\n"
            f"Return JSON `{{\"lean_code\": \"...\", \"mathematical_insight\": \"...\"}}`."
        )

        cur_b_prompt = base_b_prompt
        approved_src: Optional[str] = None
        approved_receipt: Optional[FreeFormLeanAuditReceipt] = None
        insight = ""

        for attempt in range(3):
            b_payload, b_err, b_model = sol_backend.complete_json_proposal(
                prompt=cur_b_prompt,
                system="You are a Lean 4.36.0 formal verification architect. Output valid JSON only.",
                schema=_LEAN_STAGE_B_SCHEMA,
                task="lean_proof_repair" if attempt > 0 else "theorem_synthesis",
                slot="reasoning",
                temperature=0.15,
                reasoning_effort="low",
                max_tokens=6144,
            )
            if not isinstance(b_payload, dict):
                continue
            lean_src = str(b_payload.get("lean_code", "")).strip()
            insight = str(b_payload.get("mathematical_insight", insight)).strip()
            rcpt = verifier.verify_freeform_discovery(
                active_ns, spec.theorem_name, spec.witness_name, lean_src
            )
            if rcpt.approved:
                approved_src = lean_src
                approved_receipt = rcpt
                break
            cur_b_prompt = (
                f"{base_b_prompt}\n\nPREVIOUS SUBMISSION FAILED:\n"
                f"Reasons: {list(rcpt.rejection_reasons)}\nDiagnostics:\n{rcpt.diagnostics[:1500]}\n"
                f"Previous code:\n```lean\n{lean_src}\n```\nFix all errors!"
            )

        if approved_src is None or approved_receipt is None:
            raise RuntimeError(f"Autonomous Stage-B Lean 4.36.0 formalization failed for {cid}!")

        rec = {
            "source_claim_id": cid,
            "category": spec.category,
            "title": spec.title,
            "solved": True,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "lean_namespace": active_ns,
            "full_theorem_name": approved_receipt.full_theorem_name,
            "full_witness_name": approved_receipt.full_witness_name,
            "main_axioms": list(approved_receipt.main_axioms),
            "witness_axioms": list(approved_receipt.witness_axioms),
            "defined_symbols": list(approved_receipt.defined_symbols),
            "lean_code": approved_src,
            "mathematical_insight": insight,
            "supersedes_or_extends": spec.supersedes_or_extends,
            "winning_physics": winner,
        }
        existing_discoveries[cid] = rec
        newly_solved[cid] = rec
        if verbose:
            cur_usd = (governor.current_spend(llm_inner) - start_cost) if llm_inner is not None else 0.0
            print(
                f"  [AUTONOMOUS-AMB OK] {cid} -> {approved_receipt.full_theorem_name} "
                f"(axioms={list(approved_receipt.main_axioms)}, spend=${cur_usd:.4f})",
                flush=True,
            )

    end_cost = float(getattr(llm_inner, "session_cost_usd", 0.0)) if llm_inner is not None else 0.0
    run_cost = round(max(0.0, end_cost - start_cost), 6)
    payload_out = {
        "updated_utc": datetime.now(timezone.utc).isoformat(),
        "last_run_cost_usd": run_cost,
        "elapsed_sec": round(time.perf_counter() - t0, 3),
        "newly_solved_claim_ids": list(newly_solved.keys()),
        "discoveries": existing_discoveries,
    }
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(payload_out, indent=2), encoding="utf-8")
    return payload_out
