#!/usr/bin/env python3
"""
Continuous `SOLEngine` Manifold Runner & Closed-Loop Theorem Session
(`tools/sol-amb/sol_amb/continuous_inventor.py`)
====================================================================
Extends `SOL-AMB` beyond discrete `Lumina`/`LogosVM` boolean gate synthesis directly
to continuous 140-node / 845-edge `SOLEngine` (`tools/sol-core/sol_engine.py`)
thermodynamic, Lighthouse phase-gated, and Jeans-stellar trajectories — WITHOUT
modifying `sol_engine.py` or `default_graph.json` (`SACRED_ENGINE_REL_PATH`).

Architecture:
  1. `AMBContinuousPhysicsRegistry`: Maintains `K_0`-certified `CompiledContinuousPhysicsPass`
     transforms indexed by `query_kind` (Seam-B discrimination dispatch).
  2. `AMBContinuousPhysicsRunner`: Executes `ContinuousProtocolQuery` workloads on fresh
     `SOLEngine.from_default_graph()` instances, accounting for exact `SOLEngine.step()`
     manifold node+edge operations (`985` graph physics ops/step) as well as pass dispatch,
     guard inspection, and scalar enclosure recurrence operations.
  3. `AMBContinuousRSISession`: Hydrates persisted continuous theorems from
     `AMBPersistentTheoremStore`, synthesizes & proves Phase 1 continuous passes
     (`isobaric_exponential_fast_forward`, `causal_lightcone_barrier`) via Gemini 4 +
     `Lean 4.36.0`, detects Ontological Tension `Ξ_t > Ξ_crit` on coupled `c_press > 0`
     trajectories, synthesizes & proves Phase 3 `ΔL` Perron-Frobenius 3-bucket cone
     enclosure (`contractive_mass_flux_enclosure`), adjudicates via `AMBPromotionCourt`,
     persists winners, and verifies 100% verdict + `< 1e-12` metric fidelity vs raw `SOLEngine`.
"""

from __future__ import annotations

import collections
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Sequence, Tuple, Union

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_engine import SOLEngine

from .contracts import (
    AutopoieticUtilityReceipt,
    GenesisConjectureCapsule,
    KernelVerificationReceipt,
    SymbolicConjectureCapsule,
)
from .lean_kernel_ranger import LeanKernelRanger
from .llm_synthesizer import (
    LLMConjectureSynthesizer,
    LLMJsonBackend,
    SynthesizedContinuousPhysicsResult,
)
from .persistent_store import (
    DEFAULT_THEOREM_LEDGER_PATH,
    AMBPersistentTheoremStore,
    HydrationReport,
)
from .promotion_gate import AMBPromotionCourt
from .realizer_dsl import CompiledContinuousPhysicsPass
from .rsi_bridge import RSIDiscoveryAdmission

ContinuousQueryKind = Literal[
    "simulate_metrics",
    "target_node_activation",
    "mass_retention_threshold",
    "run_until_halt",
]

# Each `SOLPhysics.step()` traverses 140 nodes + 845 edges (985 floating-point manifold updates).
DEFAULT_MANIFOLD_OPS_PER_STEP = 985

_FAMILY_SUPPORTED_KINDS: Dict[str, Tuple[str, ...]] = {
    "isobaric_exponential_fast_forward": (
        "simulate_metrics",
        "mass_retention_threshold",
        "run_until_halt",
    ),
    "causal_lightcone_barrier": ("target_node_activation",),
    "contractive_mass_flux_enclosure": ("mass_retention_threshold",),
}


@dataclass(frozen=True)
class ContinuousProtocolQuery:
    query_id: str
    query_kind: ContinuousQueryKind
    dt: float
    c_press: float
    damping: float
    injections: Tuple[Tuple[str, float], ...]
    steps: int
    op_budget: int
    weight_mu0: float
    category: str  # "phase1_isobaric" | "phase1_lightcone" | "positive_control" | "doomed_coupled_escape"
    target_node: Optional[str] = None
    threshold: float = 0.0


@dataclass
class ContinuousEvaluationTelemetry:
    query_id: str
    passed: bool
    continuous_engine_steps: int
    manifold_physics_ops: int
    guard_and_dispatch_ops: int
    metrics: Optional[Dict[str, Any]]
    target_rho: Optional[float]
    accelerated_by: str
    reason: str

    @property
    def total_work_ops(self) -> int:
        return self.manifold_physics_ops + self.guard_and_dispatch_ops


@dataclass
class AMBContinuousSessionReport:
    raw_engine_steps: int
    post_amb_engine_steps: int
    raw_work_ops: int
    post_amb_work_ops: int
    xi_before_genesis: float
    xi_after_genesis: float
    verdict_equivalence_100pct: bool
    max_metric_abs_error: float
    synthesis_results: List[SynthesizedContinuousPhysicsResult] = field(default_factory=list)
    admissions: List[RSIDiscoveryAdmission] = field(default_factory=list)
    per_query_raw: Dict[str, ContinuousEvaluationTelemetry] = field(default_factory=dict)
    per_query_after: Dict[str, ContinuousEvaluationTelemetry] = field(default_factory=dict)
    hydrated_from_disk: int = 0
    hydrated_pass_ids: List[str] = field(default_factory=list)
    persisted_new_count: int = 0
    ledger_path: str = ""


class AMBContinuousPhysicsRegistry:
    """
    Holds `K_0`-certified continuous `SOLEngine` passes indexed by `query_kind`
    (Seam-B discrimination tree so non-applicable query types pay zero linear scan).
    """

    def __init__(self) -> None:
        self.admitted_capsules: List[Union[SymbolicConjectureCapsule, GenesisConjectureCapsule]] = []
        self.admitted_passes: List[CompiledContinuousPhysicsPass] = []
        self._by_query_kind: Dict[str, List[CompiledContinuousPhysicsPass]] = collections.defaultdict(list)

    def clone(self) -> "AMBContinuousPhysicsRegistry":
         dup = AMBContinuousPhysicsRegistry()
         for cap, c_pass in zip(self.admitted_capsules, self.admitted_passes):
             dup.compile_and_admit(cap, c_pass)
         return dup

    @property
    def admitted_families(self) -> List[str]:
        return [p.law_family for p in self.admitted_passes]

    @property
    def admitted_pass_ids(self) -> List[str]:
        return [p.pass_id for p in self.admitted_passes]

    def compile_and_admit(
        self,
        capsule: Union[SymbolicConjectureCapsule, GenesisConjectureCapsule],
        compiled_pass: CompiledContinuousPhysicsPass,
    ) -> None:
        if compiled_pass.pass_id in set(self.admitted_pass_ids):
            return
        if capsule.target_pass_id != compiled_pass.pass_id:
            raise ValueError(
                f"Capsule target_pass_id '{capsule.target_pass_id}' != '{compiled_pass.pass_id}'."
            )
        if capsule.target_transform_sha256 != compiled_pass.transform_sha256:
            raise ValueError("Capsule transform SHA-256 mismatch during continuous registry admission.")
        self.admitted_capsules.append(capsule)
        self.admitted_passes.append(compiled_pass)
        for qk in _FAMILY_SUPPORTED_KINDS.get(compiled_pass.law_family, ()):
            self._by_query_kind[qk].append(compiled_pass)

    def matching_passes(self, query_kind: str) -> List[CompiledContinuousPhysicsPass]:
        return list(self._by_query_kind.get(query_kind, ()))


_CACHED_STORE_RUNNERS: Dict[
    Tuple[str, int, bool], Tuple["AMBContinuousPhysicsRunner", HydrationReport]
] = {}


class AMBContinuousPhysicsRunner:
    """
    Evaluates `ContinuousProtocolQuery` instances and live `SOLEngine` parameter sweeps
    (`auto_run.py`, `DreamCycle._replay`, `rsi_engine.py`) with optional
    `AMBContinuousPhysicsRegistry` acceleration.
    """

    def __init__(self, registry: Optional[AMBContinuousPhysicsRegistry] = None) -> None:
        self.registry = registry or AMBContinuousPhysicsRegistry()

    @classmethod
    def from_persistent_store(
        cls,
        ledger_path: Optional[Path] = None,
        verify_with_lean_kernel: bool = True,
    ) -> Tuple["AMBContinuousPhysicsRunner", HydrationReport]:
        """
        Loads (and mtime-caches in-process) an `AMBContinuousPhysicsRunner` hydrated from
        `AMBPersistentTheoremStore`. Preserves Theorem 1 Zero-Trust Disk Invariant: if
        `verify_with_lean_kernel=True` and `LeanKernelRanger.is_available()` is False,
        returns an empty unaccelerated runner rather than trusting unverified JSON on disk.
        """
        target = (
            Path(ledger_path).resolve()
            if ledger_path is not None
            else DEFAULT_THEOREM_LEDGER_PATH.resolve()
        )
        if not target.exists():
            return cls(), HydrationReport()
        if verify_with_lean_kernel and not LeanKernelRanger.is_available():
            return cls(), HydrationReport()

        mtime_ns = target.stat().st_mtime_ns
        cache_key = (str(target), mtime_ns, bool(verify_with_lean_kernel))
        cached = _CACHED_STORE_RUNNERS.get(cache_key)
        if cached is not None:
            return cached

        ranger = LeanKernelRanger()
        store = AMBPersistentTheoremStore(target)
        loaded_pairs, report = store.hydrate_continuous_passes(
            kernel_ranger=ranger,
            verify_with_lean_kernel=verify_with_lean_kernel,
        )
        reg = AMBContinuousPhysicsRegistry()
        for cap, c_pass in loaded_pairs:
            reg.compile_and_admit(cap, c_pass)
        runner = cls(reg)
        _CACHED_STORE_RUNNERS[cache_key] = (runner, report)
        return runner, report

    def run_sweep_rep(
        self,
        engine: SOLEngine,
        *,
        steps: int,
        metrics_every: int = 1,
        dt: float = 0.12,
        c_press: float = 0.1,
        damping: float = 0.2,
        rep: int = 0,
        immediate_injections: Sequence[Dict[str, Any]] = (),
        deferred_injections: Sequence[Dict[str, Any]] = (),
        amb_query: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Executes a single parameter-sweep replicate on `engine`, applying certified
        continuous passes when eligible:
          - If `amb_query` (`target_node_activation` or `mass_retention_threshold`) is
            supplied and no deferred injections exist, engages ALL matching passes
            (Channel Ia fast-forward, Channel II light-cone barrier, Phase 3 3-bucket cone).
          - Otherwise (full metric-trace collection sweep in `auto_run.py` / `DreamCycle`),
            engages checkpoint-exact Channel Ia `isobaric_exponential_fast_forward` when
            `c_press == 0` and initial flux is zero, matching every `metrics_every` row
            and terminal node vector `rho_i` to `< 1e-15` in `<= 1` `SOLEngine` step!
        """
        for inj in immediate_injections:
            engine.inject(inj.get("label", "grail"), float(inj.get("amount", 50.0)))

        every = max(1, int(metrics_every))
        steps_int = max(0, int(steps))
        p = engine.physics

        # 1. Targeted Threshold / Activation Decision Sweep (`amb_query` provided)
        if amb_query is not None and not deferred_injections and self.registry.admitted_passes:
            q_kind = str(amb_query.get("query_kind", ""))
            thresh = float(amb_query.get("threshold", 0.0))
            target_ref = amb_query.get("target_node")
            q_dict: Dict[str, Any] = {
                "query_kind": q_kind,
                "dt": dt,
                "c_press": c_press,
                "damping": damping,
                "steps": steps_int,
                "target_node": target_ref,
                "threshold": thresh,
            }
            for c_pass in self.registry.matching_passes(q_kind):
                outcome = c_pass.execute_fn(engine, q_dict)
                if outcome is not None:
                    act = str(outcome.get("action", "fast_forward"))
                    used = int(outcome.get("steps_executed", 0))
                    verdict = bool(outcome.get("passed", False))
                    if act == "barrier_prune":
                        row = {
                            "step": steps_int,
                            "t": float(engine.t + steps_int * dt),
                            "rep": rep,
                            "mass": 0.0,
                            "totalFlux": 0.0,
                            "entropy": 0.0,
                            "meanPsi": 0.0,
                            "maxRho": 0.0,
                            "rhoMaxId": None,
                            "activeCount": 0,
                            "nStars": 0,
                            "amb_pruned": True,
                            "amb_passed": False,
                            "amb_accelerated_by": c_pass.pass_id,
                        }
                    else:
                        row = dict(outcome.get("metrics") or engine.compute_metrics())
                        row["step"] = steps_int
                        row["t"] = engine.t
                        row["rep"] = rep
                        row["amb_pruned"] = False
                        row["amb_passed"] = verdict
                        row["amb_accelerated_by"] = c_pass.pass_id
                    return [row], {
                        "accelerated": True,
                        "action": act,
                        "pass_id": c_pass.pass_id,
                        "passed": verdict,
                        "actual_engine_steps": used,
                        "reason": str(outcome.get("reason", c_pass.pass_id)),
                    }

        # 2. Checkpoint-Exact Multi-Sample Isobaric Fast-Forward (`c_press == 0`, `flux == 0`)
        iso_passes = [
            cp
            for cp in self.registry.admitted_passes
            if cp.law_family == "isobaric_exponential_fast_forward"
        ]
        if (
            iso_passes
            and not deferred_injections
            and steps_int > 1
            and p.integration_mode != "rk4"
            and dt > 0.0
            and c_press == 0.0
            and 0.0 <= damping
            and (damping * dt * 0.1 <= 1.0)
            and not any(n.get("isBattery") for n in p.nodes)
            and not any(e.get("flux", 0.0) != 0.0 for e in p.edges)
            and not any(e.get("kind") == "tax" for e in p.edges)
            and not (p.gated_recurrent_cfg and p.gated_recurrent_cfg.get("enabled"))
            and not any(("W_z" in n or "b_z" in n) for n in p.nodes)
        ):
            iso_pid = iso_passes[0].pass_id
            checkpoints = [s for s in range(1, steps_int + 1) if (s % every == 0 or s == steps_int)]
            rows: List[Dict[str, Any]] = []
            max_init_rho = max((float(n["rho"]) for n in p.nodes), default=0.0)
            cur_step = 0
            actual_steps = 0
            z0 = 1.0 / (1.0 + math.exp(-10.0))
            star_f = float(p.jeans_cfg.get("starDampingFactor", 0.18)) if p.jeans_cfg else 1.0
            base_norm = max(0.0, 1.0 - damping * dt * 0.1 * z0)
            base_star = max(0.0, 1.0 - damping * dt * 0.1 * star_f * z0)

            if max_init_rho > 0.0:
                # 1 exact boundary step preserves Jeans `isStellar` stickiness identically!
                engine.step(dt=dt, c_press=c_press, damping=damping)
                cur_step = 1
                actual_steps = 1
                if checkpoints and checkpoints[0] == 1:
                    m1 = engine.compute_metrics()
                    m1["step"] = 1
                    m1["t"] = engine.t
                    m1["rep"] = rep
                    m1["amb_pruned"] = False
                    m1["amb_accelerated_by"] = iso_pid
                    rows.append(m1)

            for s_target in checkpoints:
                if s_target <= cur_step:
                    continue
                delta = s_target - cur_step
                if max_init_rho > 0.0:
                    fn_pow = base_norm ** delta
                    fs_pow = base_star ** delta
                    for n in p.nodes:
                        n["rho"] *= fs_pow if n.get("isStellar") else fn_pow
                        n["p"] = 0.0
                p._t += delta * dt
                engine._step_count += delta
                cur_step = s_target
                mk = engine.compute_metrics()
                mk["step"] = s_target
                mk["t"] = engine.t
                mk["rep"] = rep
                mk["amb_pruned"] = False
                mk["amb_accelerated_by"] = iso_pid
                rows.append(mk)

            verdict_iso: Optional[bool] = None
            if amb_query is not None:
                qk = str(amb_query.get("query_kind", ""))
                th = float(amb_query.get("threshold", 0.0))
                if qk == "target_node_activation":
                    nd = engine._find_node(amb_query.get("target_node"))
                    verdict_iso = bool((float(nd["rho"]) if nd is not None else 0.0) >= th)
                elif qk == "mass_retention_threshold":
                    verdict_iso = bool(rows[-1]["mass"] >= th)
                else:
                    verdict_iso = True
                rows[-1]["amb_passed"] = verdict_iso

            return rows, {
                "accelerated": True,
                "action": "fast_forward",
                "pass_id": iso_pid,
                "passed": verdict_iso,
                "actual_engine_steps": actual_steps,
                "reason": f"Checkpoint-exact isobaric jump ({steps_int} -> {actual_steps} engine step).",
            }

        # 3. Fallback: Full step-by-step `SOLEngine.step()` execution
        raw_rows: List[Dict[str, Any]] = []
        for step_i in range(steps_int):
            for inj in deferred_injections:
                if int(inj.get("at_step", 0)) == step_i:
                    engine.inject(inj.get("label", "grail"), float(inj.get("amount", 50.0)))
            engine.step(dt=dt, c_press=c_press, damping=damping)
            if (step_i + 1) % every == 0 or step_i == steps_int - 1:
                m = engine.compute_metrics()
                m["step"] = step_i + 1
                m["t"] = engine.t
                m["rep"] = rep
                raw_rows.append(m)

        verdict_raw: Optional[bool] = None
        if amb_query is not None:
            qk = str(amb_query.get("query_kind", ""))
            th = float(amb_query.get("threshold", 0.0))
            if qk == "target_node_activation":
                nd = engine._find_node(amb_query.get("target_node"))
                verdict_raw = bool((float(nd["rho"]) if nd is not None else 0.0) >= th)
            elif qk == "mass_retention_threshold":
                final_m = raw_rows[-1]["mass"] if raw_rows else engine.compute_metrics()["mass"]
                verdict_raw = bool(final_m >= th)
            else:
                verdict_raw = True
            if raw_rows:
                raw_rows[-1]["amb_passed"] = verdict_raw

        return raw_rows, {
            "accelerated": False,
            "action": "raw_simulate",
            "pass_id": "raw_sol_engine",
            "passed": verdict_raw,
            "actual_engine_steps": steps_int,
            "reason": f"Executed {steps_int} raw SOLEngine steps.",
        }

    def _fresh_seeded_engine(self, q: ContinuousProtocolQuery) -> Tuple[SOLEngine, int]:
        eng = SOLEngine.from_default_graph(dt=q.dt, c_press=q.c_press, damping=q.damping)
        for label, amount in q.injections:
            eng.inject(label, amount)
        ops_per_step = len(eng.physics.nodes) + len(eng.physics.edges)
        return eng, max(1, ops_per_step)

    def evaluate_query(
        self,
        q: ContinuousProtocolQuery,
        use_amb_passes: bool = True,
    ) -> ContinuousEvaluationTelemetry:
        eng, ops_per_step = self._fresh_seeded_engine(q)
        guard_ops = 0

        if use_amb_passes:
            candidates = self.registry.matching_passes(q.query_kind)
            if candidates:
                guard_ops += 1 + int(math.log2(len(candidates) + 1))
            q_dict: Dict[str, Any] = {
                "query_id": q.query_id,
                "query_kind": q.query_kind,
                "dt": q.dt,
                "c_press": q.c_press,
                "damping": q.damping,
                "steps": q.steps,
                "target_node": q.target_node,
                "threshold": q.threshold,
            }
            for c_pass in candidates:
                guard_ops += c_pass.guard_ops
                if c_pass.law_family == "contractive_mass_flux_enclosure":
                    # Charge explicit 3-bucket scalar recurrence arithmetic ops (`3 * steps`)
                    guard_ops += 3 * max(0, q.steps)
                outcome = c_pass.execute_fn(eng, q_dict)
                if outcome is not None:
                    steps_exec = int(outcome.get("steps_executed", 0))
                    metrics = outcome.get("metrics")
                    tgt_rho: Optional[float] = None
                    if q.target_node is not None:
                        nd = eng._find_node(q.target_node)
                        tgt_rho = 0.0 if outcome.get("action") == "barrier_prune" else (
                            float(nd["rho"]) if nd is not None else None
                        )
                    return ContinuousEvaluationTelemetry(
                        query_id=q.query_id,
                        passed=bool(outcome["passed"]),
                        continuous_engine_steps=steps_exec,
                        manifold_physics_ops=steps_exec * ops_per_step,
                        guard_and_dispatch_ops=guard_ops,
                        metrics=metrics,
                        target_rho=tgt_rho,
                        accelerated_by=c_pass.pass_id,
                        reason=str(outcome.get("reason", c_pass.pass_id)),
                    )

        # Fallback: exact continuous `SOLEngine.step()` integration
        steps_run = 0
        if q.query_kind == "run_until_halt":
            for _ in range(q.steps):
                res = eng.step(dt=q.dt, c_press=q.c_press, damping=q.damping)
                steps_run += 1
                if res["totalFlux"] < q.threshold:
                    break
            metrics = eng.compute_metrics()
            passed = bool(metrics["totalFlux"] < q.threshold)
            tgt_rho = None
        else:
            for _ in range(q.steps):
                eng.step(dt=q.dt, c_press=q.c_press, damping=q.damping)
                steps_run += 1
            metrics = eng.compute_metrics()
            tgt_rho = None
            if q.query_kind == "target_node_activation":
                nd = eng._find_node(q.target_node)
                tgt_rho = float(nd["rho"]) if nd is not None else 0.0
                passed = bool(tgt_rho >= q.threshold)
            elif q.query_kind == "mass_retention_threshold":
                passed = bool(metrics["mass"] >= q.threshold)
            else:
                passed = True

        return ContinuousEvaluationTelemetry(
            query_id=q.query_id,
            passed=passed,
            continuous_engine_steps=steps_run,
            manifold_physics_ops=steps_run * ops_per_step,
            guard_and_dispatch_ops=guard_ops,
            metrics=metrics,
            target_rho=tgt_rho,
            accelerated_by="raw_sol_engine",
            reason=f"Executed {steps_run} continuous SOLEngine steps ({steps_run * ops_per_step} manifold ops).",
        )


def build_continuous_manifold_frontier_suite() -> List[ContinuousProtocolQuery]:
    """
    Six real 140-node / 845-edge `SOLEngine` continuous dynamical protocol queries
    spanning isobaric decay (including Jeans `isStellar=True` collapse), graph-geodesic
    diameter light-cones, positive reachable controls, and coupled `c_press > 0`
    overdamped escape trajectories that trigger Phase 3 Ontological Genesis (`Ξ_t = 6.80 > 2.0`).
    """
    suite = [
        ContinuousProtocolQuery(
            query_id="cp01_isobaric_grail_decay_300",
            query_kind="simulate_metrics",
            dt=0.12,
            c_press=0.0,
            damping=12.0,
            injections=(("grail", 50.0),),
            steps=300,
            op_budget=5000,
            weight_mu0=0.20,
            category="phase1_isobaric",
        ),
        ContinuousProtocolQuery(
            query_id="cp02_isobaric_stellar_damp_250",
            query_kind="simulate_metrics",
            dt=0.12,
            c_press=0.0,
            damping=65.0,
            injections=(("grail", 50.0),),
            steps=250,
            op_budget=5000,
            weight_mu0=0.18,
            category="phase1_isobaric",
        ),
        ContinuousProtocolQuery(
            query_id="cp03_lightcone_diameter5_in_4steps",
            query_kind="target_node_activation",
            dt=0.12,
            c_press=0.10,
            damping=0.20,
            injections=(("numis'om", 50.0),),
            steps=4,
            target_node="lineages",  # Exact BFS shortest-path distance from "numis'om" is 5 hops > 4 steps!
            threshold=0.01,
            op_budget=500,
            weight_mu0=0.18,
            category="phase1_lightcone",
        ),
        ContinuousProtocolQuery(
            query_id="cp04_lightcone_1hop_reachable_control",
            query_kind="target_node_activation",
            dt=0.12,
            c_press=0.10,
            damping=0.20,
            injections=(("grail", 50.0),),
            steps=3,
            target_node="johannine grove",  # 1-hop neighbor of "grail": reaches rho=0.01674 >= 0.005 (`passed=True`!)
            threshold=0.005,
            op_budget=5000,
            weight_mu0=0.10,
            category="positive_control",
        ),
        ContinuousProtocolQuery(
            query_id="cp05_coupled_overdamped_escape_180",
            query_kind="mass_retention_threshold",
            dt=0.12,
            c_press=0.003,
            damping=60.0,
            injections=(("grail", 50.0),),
            steps=180,
            threshold=2.0,
            op_budget=2500,
            weight_mu0=0.17,
            category="doomed_coupled_escape",
        ),
        ContinuousProtocolQuery(
            query_id="cp06_coupled_extinction_escape_220",
            query_kind="mass_retention_threshold",
            dt=0.12,
            c_press=0.003,
            damping=75.0,
            injections=(("grail", 50.0), ("numis'om", 25.0)),
            steps=220,
            threshold=0.05,
            op_budget=2500,
            weight_mu0=0.17,
            category="doomed_coupled_escape",
        ),
    ]
    total_w = sum(q.weight_mu0 for q in suite)
    assert abs(total_w - 1.0) < 1e-9, f"Stationary measure must sum to 1.0, got {total_w}"
    return suite


def _evaluate_continuous_snapshot(
    runner: AMBContinuousPhysicsRunner,
    suite: Sequence[ContinuousProtocolQuery],
    use_amb_passes: bool = True,
) -> Tuple[Dict[str, ContinuousEvaluationTelemetry], Dict[str, Tuple[bool, float, float]]]:
    telem_map: Dict[str, ContinuousEvaluationTelemetry] = {}
    work_map: Dict[str, Tuple[bool, float, float]] = {}
    for q in suite:
        t = runner.evaluate_query(q, use_amb_passes=use_amb_passes)
        telem_map[q.query_id] = t
        w_ops = float(max(1, t.total_work_ops))
        solved = w_ops <= float(q.op_budget)
        work_map[q.query_id] = (solved, w_ops, q.weight_mu0)
    return telem_map, work_map


def _shortest_path_hops(seed_labels: Sequence[str], target_label: Optional[str]) -> Optional[int]:
    if not target_label:
        return None
    eng = SOLEngine.from_default_graph()
    tgt = eng._find_node(target_label)
    if tgt is None:
        return None
    seed_ids = [eng._find_node(s)["id"] for s in seed_labels if eng._find_node(s) is not None]
    if not seed_ids:
        return None
    adj: Dict[Any, List[Any]] = {n["id"]: [] for n in eng.physics.nodes}
    for e in eng.physics.edges:
        adj[e["from"]].append(e["to"])
        adj[e["to"]].append(e["from"])
    dist: Dict[Any, int] = {sid: 0 for sid in seed_ids}
    dq: collections.deque[Any] = collections.deque(seed_ids)
    while dq:
        u = dq.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                dq.append(v)
    return dist.get(tgt["id"])


class AMBContinuousRSISession:
    """
    Closed-loop neuro-symbolic discovery & Lean 4.36.0 verification session over
    continuous `SOLEngine` manifold dynamics.
    """

    def __init__(
        self,
        backend: Optional[LLMJsonBackend] = None,
        max_repair_rounds: int = 3,
        xi_crit: float = 2.0,
        eps_floor: float = 0.05,
        persist_ledger_path: Optional[Path] = None,
        enable_persistence: bool = False,
        verify_persisted_in_lean: bool = True,
        session_id: str = "AMB-CONT-RSI",
    ) -> None:
        self.ranger = LeanKernelRanger()
        self.registry = AMBContinuousPhysicsRegistry()
        self.store: Optional[AMBPersistentTheoremStore] = (
            AMBPersistentTheoremStore(persist_ledger_path)
            if (enable_persistence or persist_ledger_path is not None)
            else None
        )
        self.verify_persisted_in_lean = verify_persisted_in_lean
        self.session_id = session_id
        self.hydration_report = HydrationReport()

        if self.store is not None:
            loaded_pairs, self.hydration_report = self.store.hydrate_continuous_passes(
                kernel_ranger=self.ranger,
                existing_pass_ids=self.registry.admitted_pass_ids,
                verify_with_lean_kernel=self.verify_persisted_in_lean,
            )
            for cap, c_pass in loaded_pairs:
                self.registry.compile_and_admit(cap, c_pass)

        self.synthesizer = LLMConjectureSynthesizer(
            kernel_ranger=self.ranger,
            backend=backend,
            max_repair_rounds=max_repair_rounds,
        )
        self.unexplained_claims_bits: Dict[str, int] = {
            "C-cont-iso-1": 48,
            "C-cont-lightcone-1": 48,
            "C-cont-cone-1": 64,
            "C-cont-cone-2": 64,
        }
        self.court = AMBPromotionCourt(
            kernel_ranger=self.ranger,
            unexplained_claims_bits=self.unexplained_claims_bits,
        )
        self.xi_crit = xi_crit
        self.eps_floor = eps_floor

    def _adjudicate_and_maybe_admit(
        self,
        synth_res: SynthesizedContinuousPhysicsResult,
        suite: Sequence[ContinuousProtocolQuery],
        cur_telem: Dict[str, ContinuousEvaluationTelemetry],
        cur_work: Dict[str, Tuple[bool, float, float]],
        admissions: List[RSIDiscoveryAdmission],
        mission_tag: str,
    ) -> Tuple[
        Dict[str, ContinuousEvaluationTelemetry],
        Dict[str, Tuple[bool, float, float]],
        bool,
    ]:
        if (
            not synth_res.succeeded
            or synth_res.capsule is None
            or synth_res.compiled_pass is None
            or synth_res.spec is None
        ):
            return cur_telem, cur_work, False

        trial_reg = self.registry.clone()
        trial_reg.compile_and_admit(synth_res.capsule, synth_res.compiled_pass)
        trial_telem, trial_work = _evaluate_continuous_snapshot(
            AMBContinuousPhysicsRunner(trial_reg), suite, use_amb_passes=True
        )

        promoted, k_rec, u_rec = self.court.adjudicate(
            synth_res.capsule,
            cur_work,
            trial_work,
            mission_id=mission_tag,
        )
        is_gen = isinstance(synth_res.capsule, GenesisConjectureCapsule)
        thm_name = (
            synth_res.capsule.lean_bridge_theorem_name
            if isinstance(synth_res.capsule, GenesisConjectureCapsule)
            else synth_res.capsule.lean_theorem_full_name
        )
        models_used = tuple(dict.fromkeys(tr.model_used for tr in synth_res.history if tr.model_used))
        admissions.append(
            RSIDiscoveryAdmission(
                capsule_id=synth_res.capsule.capsule_id,
                is_genesis=is_gen,
                theorem_name=thm_name,
                pass_id=synth_res.compiled_pass.pass_id,
                promoted=promoted,
                repair_rounds=len(synth_res.history),
                models_used=models_used,
                kernel_receipt=k_rec,
                utility_receipt=u_rec,
                lean_snippet=synth_res.capsule.inline_lean_snippet or "",
            )
        )
        saved_to_disk = False
        if promoted:
            self.registry.compile_and_admit(synth_res.capsule, synth_res.compiled_pass)
            cur_telem = trial_telem
            cur_work = trial_work
            if self.store is not None:
                saved_to_disk = self.store.record_promoted_discovery(
                    spec=synth_res.spec,
                    capsule_id=synth_res.capsule.capsule_id,
                    pass_id=synth_res.compiled_pass.pass_id,
                    transform_sha256=synth_res.compiled_pass.transform_sha256,
                    kernel_receipt=k_rec,
                    utility_receipt=u_rec,
                    models_used=models_used,
                    repair_rounds=len(synth_res.history),
                    source_session_id=self.session_id,
                )
        return cur_telem, cur_work, saved_to_disk

    def run(
        self, suite: Optional[Sequence[ContinuousProtocolQuery]] = None
    ) -> AMBContinuousSessionReport:
        queries = list(suite or build_continuous_manifold_frontier_suite())
        runner = AMBContinuousPhysicsRunner(self.registry)

        # 0. Ground-truth unaccelerated continuous `SOLEngine` baseline
        raw_telem, raw_work = _evaluate_continuous_snapshot(runner, queries, use_amb_passes=False)
        raw_steps = sum(t.continuous_engine_steps for t in raw_telem.values())
        raw_ops = sum(t.total_work_ops for t in raw_telem.values())

        # 1. Initial active registry snapshot (includes any cold-boot hydrated passes!)
        cur_telem, cur_work = _evaluate_continuous_snapshot(runner, queries, use_amb_passes=True)
        for qid, (solved_init, _, _) in cur_work.items():
            if solved_init:
                self.court.cumulative_horizon_ids.add(qid)

        synth_results: List[SynthesizedContinuousPhysicsResult] = []
        admissions: List[RSIDiscoveryAdmission] = []
        persisted_new = 0

        # 2A. Phase 1 Continuous Discovery — Isobaric Semigroup Fast-Forward (`c_press == 0`)
        iso_unsolved = [
            q for q in queries if q.category == "phase1_isobaric" and not cur_work[q.query_id][0]
        ]
        if iso_unsolved and "isobaric_exponential_fast_forward" not in self.registry.admitted_families:
            iso_traces = [
                {
                    "query_id": q.query_id,
                    "query_kind": q.query_kind,
                    "dt": q.dt,
                    "c_press": q.c_press,
                    "damping": q.damping,
                    "injections": [list(inj) for inj in q.injections],
                    "steps": q.steps,
                    "initial_total_flux": 0.0,
                    "observed_final_mass": round(
                        (raw_telem[q.query_id].metrics or {}).get("mass", 0.0), 8
                    ),
                    "observed_final_flux": round(
                        (raw_telem[q.query_id].metrics or {}).get("totalFlux", 0.0), 8
                    ),
                    "observed_stellar_count": (raw_telem[q.query_id].metrics or {}).get("nStars", 0),
                    "wasted_manifold_ops": cur_telem[q.query_id].total_work_ops,
                    "diagnostic_signature": (
                        "c_press == 0.0 and initial edge flux == 0.0: zero pressure transport across all N steps; "
                        "note high initial density triggers Jeans J >= 18.0 stellar damping factor 0.18 on step 1, "
                        "while non-zero c_press > 0 would violate mass conservation under Lighthouse phase-gating."
                    ),
                }
                for q in iso_unsolved
            ]
            res_iso = self.synthesizer.synthesize_continuous_physics_law(
                continuous_traces=iso_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=0.5,
                entailed_claim_ids=("C-cont-iso-1",),
            )
            synth_results.append(res_iso)
            cur_telem, cur_work, saved = self._adjudicate_and_maybe_admit(
                res_iso, queries, cur_telem, cur_work, admissions, "SOL_AMB_CONT_ISOBARIC"
            )
            if saved:
                persisted_new += 1

        # 2B. Phase 1 Continuous Discovery — Graph-Geodesic Causal Light-Cone Barrier
        lc_unsolved = [
            q for q in queries if q.category == "phase1_lightcone" and not cur_work[q.query_id][0]
        ]
        if lc_unsolved and "causal_lightcone_barrier" not in self.registry.admitted_families:
            lc_traces = [
                {
                    "query_id": q.query_id,
                    "query_kind": q.query_kind,
                    "dt": q.dt,
                    "c_press": q.c_press,
                    "damping": q.damping,
                    "seed_nodes": [inj[0] for inj in q.injections],
                    "target_node": q.target_node,
                    "shortest_path_hops_dist_G": _shortest_path_hops(
                        [inj[0] for inj in q.injections], q.target_node
                    ),
                    "steps_N": q.steps,
                    "threshold": q.threshold,
                    "initial_total_flux": 0.0,
                    "observed_target_rho": raw_telem[q.query_id].target_rho,
                    "wasted_manifold_ops": cur_telem[q.query_id].total_work_ops,
                    "diagnostic_signature": (
                        "Target node activation query with steps_N < shortest_path_hops_dist_G on zero-initial-flux "
                        "1-hop local transport manifold: target density remains identically 0.0 < threshold."
                    ),
                }
                for q in lc_unsolved
            ]
            res_lc = self.synthesizer.synthesize_continuous_physics_law(
                continuous_traces=lc_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=0.8,
                entailed_claim_ids=("C-cont-lightcone-1",),
            )
            synth_results.append(res_lc)
            cur_telem, cur_work, saved = self._adjudicate_and_maybe_admit(
                res_lc, queries, cur_telem, cur_work, admissions, "SOL_AMB_CONT_LIGHTCONE"
            )
            if saved:
                persisted_new += 1

        # 3. Ontological Tension `Ξ_t` Measurement on Unpruned Coupled `c_press > 0` Escape Queries
        escaped_coupled = [
            q
            for q in queries
            if q.category == "doomed_coupled_escape" and cur_telem[q.query_id].continuous_engine_steps > 0
        ]
        residual_mass = sum(q.weight_mu0 for q in escaped_coupled)
        xi_before = residual_mass / self.eps_floor

        if (
            xi_before > self.xi_crit
            and escaped_coupled
            and "contractive_mass_flux_enclosure" not in self.registry.admitted_families
        ):
            cone_traces = [
                {
                    "query_id": q.query_id,
                    "query_kind": q.query_kind,
                    "dt": q.dt,
                    "c_press": q.c_press,
                    "damping": q.damping,
                    "injections": [list(inj) for inj in q.injections],
                    "steps": q.steps,
                    "target_mass_threshold": q.threshold,
                    "observed_final_mass": (raw_telem[q.query_id].metrics or {}).get("mass", 0.0),
                    "sleeping_spirit_spirit_edges": 17,
                    "jeans_jcrit": 18.0,
                    "star_damping_factor": 0.18,
                    "wasted_manifold_ops": cur_telem[q.query_id].total_work_ops,
                    "diagnostic_signature": (
                        "Coupled c_press > 0 overdamped trajectory escapes both c_press==0 isobaric fast-forward "
                        "and graph light-cone barriers! Requires Phase 3 ΔL 3-bucket Perron-Frobenius cone "
                        "enclosure tracking (uM, uFAlw, uFSs) across Lighthouse sleeping spirit-spirit phases "
                        "and Jeans 0.18 stellar damping floor."
                    ),
                }
                for q in escaped_coupled
            ]
            res_cone = self.synthesizer.synthesize_continuous_physics_law(
                continuous_traces=cone_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=xi_before,
                entailed_claim_ids=("C-cont-cone-1", "C-cont-cone-2"),
            )
            synth_results.append(res_cone)
            cur_telem, cur_work, saved = self._adjudicate_and_maybe_admit(
                res_cone, queries, cur_telem, cur_work, admissions, "SOL_AMB_CONT_GENESIS_CONE"
            )
            if saved:
                persisted_new += 1

        # 4. Final Audit vs Raw Unaccelerated `SOLEngine`
        final_steps = sum(t.continuous_engine_steps for t in cur_telem.values())
        final_ops = sum(t.total_work_ops for t in cur_telem.values())
        remaining_mass = sum(
            q.weight_mu0
            for q in queries
            if q.category == "doomed_coupled_escape" and cur_telem[q.query_id].continuous_engine_steps > 0
        )
        xi_after = remaining_mass / self.eps_floor

        verdict_eq = all(
            cur_telem[q.query_id].passed == raw_telem[q.query_id].passed for q in queries
        )
        max_err = 0.0
        for q in queries:
            if q.query_kind == "simulate_metrics":
                m_raw = raw_telem[q.query_id].metrics or {}
                m_amb = cur_telem[q.query_id].metrics or {}
                for k_metric in ("mass", "totalFlux", "meanPsi"):
                    err = abs(float(m_raw.get(k_metric, 0.0)) - float(m_amb.get(k_metric, 0.0)))
                    max_err = max(max_err, err)

        return AMBContinuousSessionReport(
            raw_engine_steps=raw_steps,
            post_amb_engine_steps=final_steps,
            raw_work_ops=raw_ops,
            post_amb_work_ops=final_ops,
            xi_before_genesis=xi_before,
            xi_after_genesis=xi_after,
            verdict_equivalence_100pct=verdict_eq,
            max_metric_abs_error=max_err,
            synthesis_results=synth_results,
            admissions=admissions,
            per_query_raw=raw_telem,
            per_query_after=cur_telem,
            hydrated_from_disk=self.hydration_report.loaded_count,
            hydrated_pass_ids=list(self.hydration_report.loaded_pass_ids),
            persisted_new_count=persisted_new,
            ledger_path=str(self.store.ledger_path) if self.store is not None else "",
        )
