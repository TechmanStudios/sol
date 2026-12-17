#!/usr/bin/env python3
"""
Opt-In Neuro-Symbolic RSI Bridge (`tools/sol-amb/sol_amb/rsi_bridge.py`)
========================================================================
Orchestrates closed-loop open-ended discovery beyond the `v0` seed theorems on
live `SOL` (`LuminaCompiler` + `LogosVM` + `SOLEngine` RK4 physics + `Lean 4.36.0`):

1. Boots `AMBRealizerRegistry` with the 5 `v0` baseline passes (`input_insulation`,
   `causal_cone`, `mass_deficit`, `symmetric_orbit_quotient`, `gf2_affine_degree`).
2. Evaluates a frontier synthesis stream containing:
     - Valid working `LuminaAgent` circuits carrying redundant hardware gate trees, and
     - Novel doomed mutations (e.g. monotone `{AND, OR}` topologies touching all inputs)
       that escape ALL 5 `v0` passes and trigger Ontological Tension `Ξ_t > Ξ_crit`.
3. Invokes `LLMConjectureSynthesizer` (Gemini 4 `Carbon` / `Neon`) to:
     - Discover, prove in Lean 4.36.0, adjudicate (`U >= tau_promote`), and compile
       Channel Ia AST supercompilation passes reducing real RK4 PDE steps on valid circuits.
     - Discover, prove in Lean 4.36.0, adjudicate (`V >= tau_genesis` with Definitional Tax),
       and compile Phase 3 `ΔL` Post-lattice gate-clone barriers collapsing `Ξ_{t+1} < Ξ_crit`.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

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
from claim_compiler import PendingClaim

from .conjecture_foundry import SOLConjectureFoundry
from .contracts import AutopoieticUtilityReceipt, KernelVerificationReceipt
from .lean_kernel_ranger import LeanKernelRanger
from .llm_synthesizer import (
    LLMConjectureSynthesizer,
    LLMJsonBackend,
    SynthesizedCloneBarrierResult,
    SynthesizedRewriteResult,
)
from .persistent_store import AMBPersistentTheoremStore, HydrationReport
from .promotion_gate import AMBPromotionCourt
from .realizer_inventor import (
    AMBAcceleratedInventor,
    AMBRealizerRegistry,
    EvaluationTelemetry,
    get_transform_hashes,
)


@dataclass(frozen=True)
class OpenEndedCandidate:
    case_id: str
    task_name: str
    weight_mu0: float
    step_budget: int
    category: str  # "valid_bloated" | "valid_canonical" | "doomed_unpruned"
    lumina_code: str


@dataclass
class RSIDiscoveryAdmission:
    capsule_id: str
    is_genesis: bool
    theorem_name: str
    pass_id: str
    promoted: bool
    repair_rounds: int
    models_used: Tuple[str, ...]
    kernel_receipt: KernelVerificationReceipt
    utility_receipt: Optional[AutopoieticUtilityReceipt]
    lean_snippet: str


@dataclass
class AMBRSISessionReport:
    raw_unaccelerated_rk4_steps: int
    v0_saturated_rk4_steps: int
    post_llm_discovery_rk4_steps: int
    valid_circuits_rk4_before_llm: int
    valid_circuits_rk4_after_llm: int
    doomed_mutations_rk4_before_llm: int
    doomed_mutations_rk4_after_llm: int
    xi_before_genesis: float
    xi_after_genesis: float
    verdict_equivalence_100pct: bool
    rewrite_results: List[SynthesizedRewriteResult] = field(default_factory=list)
    genesis_result: Optional[SynthesizedCloneBarrierResult] = None
    admissions: List[RSIDiscoveryAdmission] = field(default_factory=list)
    per_case_before: Dict[str, EvaluationTelemetry] = field(default_factory=dict)
    per_case_after: Dict[str, EvaluationTelemetry] = field(default_factory=dict)
    hydrated_from_disk: int = 0
    hydrated_pass_ids: List[str] = field(default_factory=list)
    persisted_new_count: int = 0
    ledger_path: str = ""


def build_open_ended_frontier_suite() -> List[OpenEndedCandidate]:
    """
    Frontier synthesis workload pushing BEYOND `Theorem Loop v0`:
      - `b01`, `b02`: Valid working `half_adder` and `multiplexer` programs containing
        redundant XOR self-inverse (`(a ^ b) ^ b`) and OR idempotence (`a | a`) gate trees.
      - `c01`: Clean canonical `xor_gate` control ensuring zero regressions on minimal circuits.
      - `m01`, `m02`, `m03`: Multi-gate monotone `{AND, OR}` mutations targeting `xor_gate`,
        `half_adder`, and `full_adder` that touch every essential input, preserve insulation,
        pass register mass checks, and are non-affine — escaping ALL 5 `v0` passes!
    """
    cases = [
        OpenEndedCandidate(
            case_id="b01_bloated_half_adder",
            task_name="half_adder",
            weight_mu0=0.22,
            step_budget=1600,  # v0 orbit-quotiented bloated = 2,880 (>1600); supercompiled = 1,320 (<=1600!)
            category="valid_bloated",
            lumina_code="""
from lumina_compiler import LuminaAgent
class BloatedHalfAdder(LuminaAgent):
    def configure(self):
        self.inputs = {"x": "Basin_A", "y": "Basin_B"}
        self.outputs = {"sum": "Basin_SUM", "cout": "Basin_Cout"}
    def flow(self):
        self.sum = ((self.x ^ self.y) ^ self.y) ^ self.y
        self.cout = (self.x & self.y) | (self.x & self.y)
""",
        ),
        OpenEndedCandidate(
            case_id="b02_bloated_multiplexer",
            task_name="multiplexer",
            weight_mu0=0.20,
            step_budget=3800,  # Asymmetric 8-input mux: bloated = 6,520 (>3800); supercompiled = 3,400 (<=3800!)
            category="valid_bloated",
            lumina_code="""
from lumina_compiler import LuminaAgent
class BloatedMultiplexer(LuminaAgent):
    def configure(self):
        self.inputs = {"a": "Basin_A", "b": "Basin_B", "sel": "Basin_Sel"}
        self.outputs = {"out": "Basin_Out"}
    def flow(self):
        self.out = ((self.b ^ self.a) ^ self.a) if self.sel else (self.a | self.a)
""",
        ),
        OpenEndedCandidate(
            case_id="c01_canonical_xor_control",
            task_name="xor_gate",
            weight_mu0=0.10,
            step_budget=1000,
            category="valid_canonical",
            lumina_code="""
from lumina_compiler import LuminaAgent
class CanonicalXorControl(LuminaAgent):
    def configure(self):
        self.inputs = {"x": "Basin_A", "y": "Basin_B"}
        self.outputs = {"z": "Basin_SUM"}
    def flow(self):
        self.z = self.x ^ self.y
""",
        ),
        OpenEndedCandidate(
            case_id="m01_monotone_xor_escape",
            task_name="xor_gate",
            weight_mu0=0.16,
            step_budget=100,  # Escapes all 5 v0 passes (>600 RK4 steps); Post-M barrier = ~9 ops (<=100!)
            category="doomed_unpruned",
            lumina_code="""
from lumina_compiler import LuminaAgent
class MonotoneXorEscape(LuminaAgent):
    def configure(self):
        self.inputs = {"x": "Basin_A", "y": "Basin_B"}
        self.outputs = {"z": "Basin_SUM"}
    def flow(self):
        self.z = (self.x | self.y) | (self.x & self.y)
""",
        ),
        OpenEndedCandidate(
            case_id="m02_monotone_half_adder_escape",
            task_name="half_adder",
            weight_mu0=0.16,
            step_budget=100,
            category="doomed_unpruned",
            lumina_code="""
from lumina_compiler import LuminaAgent
class MonotoneHalfAdderEscape(LuminaAgent):
    def configure(self):
        self.inputs = {"x": "Basin_A", "y": "Basin_B"}
        self.outputs = {"sum": "Basin_SUM", "cout": "Basin_Cout"}
    def flow(self):
        self.sum = (self.x | self.y) & (self.x | (self.x & self.y))
        self.cout = self.x & self.y
""",
        ),
        OpenEndedCandidate(
            case_id="m03_monotone_full_adder_escape",
            task_name="full_adder",
            weight_mu0=0.16,
            step_budget=100,
            category="doomed_unpruned",
            lumina_code="""
from lumina_compiler import LuminaAgent
class MonotoneFullAdderEscape(LuminaAgent):
    def configure(self):
        self.inputs = {"x": "Basin_A", "y": "Basin_B", "cin": "Basin_Cin"}
        self.outputs = {"sum": "Basin_SUM", "cout": "Basin_Cout"}
    def flow(self):
        self.sum = (self.x | self.y) | (self.cin & (self.x | self.y))
        self.cout = (self.x & self.y) | (self.cin & (self.x | self.y))
""",
        ),
    ]
    total_w = sum(c.weight_mu0 for c in cases)
    assert abs(total_w - 1.0) < 1e-9, f"Stationary measure must sum to 1.0, got {total_w}"
    return cases


def build_saturated_v0_environment() -> Tuple[LeanKernelRanger, AMBRealizerRegistry]:
    """Initializes `LeanKernelRanger` and `AMBRealizerRegistry` with all 5 `v0` passes active."""
    hashes = get_transform_hashes()
    ranger = LeanKernelRanger()
    bindings = {
        "AMB.SOL.sol_thm_input_insulation_barrier": "pass_input_insulation_barrier",
        "AMB.SOL.sol_thm_causal_cone_barrier": "pass_causal_cone_barrier",
        "AMB.SOL.sol_thm_mass_deficit_barrier": "pass_mass_deficit_barrier",
        "AMB.SOL.sol_thm_symmetric_input_orbit_quotient": "pass_symmetric_orbit_quotient",
        "AMB.SOL.sol_genesis_gf2_affine_parity_barrier": "pass_gf2_affine_degree_barrier",
    }
    for thm_name, pid in bindings.items():
        ranger.register_theorem_binding(thm_name, pid, hashes[pid])

    foundry = SOLConjectureFoundry(sol_inventor.TASKS, hashes)
    seed_claims = [
        PendingClaim(claim_id="C-v0-1", pattern="BASIN_STABILITY", text="insulation", confidence=1.0, trials=64),
        PendingClaim(claim_id="C-v0-2", pattern="CASCADE_FIDELITY", text="causal", confidence=1.0, trials=64),
        PendingClaim(claim_id="C-v0-3", pattern="ENERGY_THRESHOLD", text="mass", confidence=1.0, trials=64),
        PendingClaim(claim_id="C-v0-4", pattern="GATE_FUNCTIONAL", text="sym", confidence=1.0, trials=64),
        PendingClaim(claim_id="C-v0-5", pattern="AFFINE_DEGREE_WALL", text="gf2", confidence=1.0, trials=64),
    ]
    registry = AMBRealizerRegistry()
    for cap in foundry.synthesize_phase1_capsules_from_claims(seed_claims):
        if cap.channel != "tautology":
            registry.compile_and_admit(cap)
    _, gen_v0 = foundry.evaluate_ontological_tension_and_invent(0.5, 0.0, seed_claims)
    if gen_v0 is not None:
        registry.compile_and_admit(gen_v0)
    return ranger, registry


def _evaluate_work_snapshot(
    inventor: AMBAcceleratedInventor,
    suite: Sequence[OpenEndedCandidate],
    use_amb_passes: bool = True,
) -> Tuple[Dict[str, EvaluationTelemetry], Dict[str, Tuple[bool, float, float]]]:
    inventor.registry.clear_memo()
    telem_map: Dict[str, EvaluationTelemetry] = {}
    work_map: Dict[str, Tuple[bool, float, float]] = {}
    for c in suite:
        t = inventor.evaluate_candidate(c.task_name, c.lumina_code, use_amb_passes=use_amb_passes)
        telem_map[c.case_id] = t
        total_work = float(t.pde_rk4_steps + t.guard_and_dispatch_ops)
        solved_in_budget = total_work <= float(c.step_budget)
        work_map[c.case_id] = (solved_in_budget, max(1.0, total_work), c.weight_mu0)
    return telem_map, work_map


def _extract_task_truth_tables(task_names: Sequence[str]) -> Dict[str, Dict[str, Any]]:
    tables: Dict[str, Dict[str, Any]] = {}
    for t_name in task_names:
        spec = sol_inventor.TASKS[t_name]
        if spec.get("is_sequential"):
            continue
        rows = [
            {"in": list(pt), "out": list(spec["expected_fn"](*pt))}
            for pt in spec["input_space"]
        ]
        tables[t_name] = {
            "inputs": list(spec["inputs"].keys()),
            "outputs": list(spec["outputs"].keys()),
            "rows": rows,
        }
    return tables


class AMBRSISession:
    """
    End-to-end closed-loop runner connecting Gemini 4 (`LLMConjectureSynthesizer`),
    `LeanKernelRanger` (`K_0`), `AMBPromotionCourt` (`U`/`V`), and `AMBAcceleratedInventor`.
    """

    def __init__(
        self,
        backend: Optional[LLMJsonBackend] = None,
        max_repair_rounds: int = 4,
        num_rewrite_discoveries: int = 2,
        xi_crit: float = 2.0,
        eps_floor: float = 0.05,
        persist_ledger_path: Optional[Path] = None,
        enable_persistence: bool = False,
        verify_persisted_in_lean: bool = True,
        session_id: str = "AMB-RSI",
    ) -> None:
        self.ranger, self.registry = build_saturated_v0_environment()
        self.store: Optional[AMBPersistentTheoremStore] = (
            AMBPersistentTheoremStore(persist_ledger_path)
            if (enable_persistence or persist_ledger_path is not None)
            else None
        )
        self.verify_persisted_in_lean = verify_persisted_in_lean
        self.session_id = session_id
        self.hydration_report: HydrationReport = HydrationReport()
        if self.store is not None:
            self.hydration_report = self.store.hydrate_into_registry(
                self.ranger,
                self.registry,
                verify_with_lean_kernel=self.verify_persisted_in_lean,
            )

        self.synthesizer = LLMConjectureSynthesizer(
            kernel_ranger=self.ranger,
            backend=backend,
            max_repair_rounds=max_repair_rounds,
        )
        self.unexplained_claims_bits: Dict[str, int] = {
            "C-open-rw-1": 48,
            "C-open-rw-2": 48,
            "C-open-clone-1": 64,
            "C-open-clone-2": 64,
        }
        self.court = AMBPromotionCourt(
            kernel_ranger=self.ranger,
            unexplained_claims_bits=self.unexplained_claims_bits,
        )
        self.num_rewrite_discoveries = max(1, int(num_rewrite_discoveries))
        self.xi_crit = xi_crit
        self.eps_floor = eps_floor

    def run(
        self, suite: Optional[Sequence[OpenEndedCandidate]] = None
    ) -> AMBRSISessionReport:
        cases = list(suite or build_open_ended_frontier_suite())
        inventor = AMBAcceleratedInventor(self.registry)

        # 0. Ground-truth unaccelerated `SOLEngine` RK4 baseline (for 100% verdict-equivalence check)
        raw_telem, _ = _evaluate_work_snapshot(inventor, cases, use_amb_passes=False)
        raw_rk4_total = sum(t.pde_rk4_steps for t in raw_telem.values())

        # 1. Saturated `v0` baseline (all 5 `v0` passes active, prior to open-ended LLM discovery)
        v0_telem, cur_work = _evaluate_work_snapshot(inventor, cases, use_amb_passes=True)
        v0_rk4_total = sum(t.pde_rk4_steps for t in v0_telem.values())
        for qid, (solved_v0, _, _) in cur_work.items():
            if solved_v0:
                self.court.cumulative_horizon_ids.add(qid)

        valid_rk4_before = sum(
            v0_telem[c.case_id].pde_rk4_steps for c in cases if c.category.startswith("valid")
        )
        doomed_rk4_before = sum(
            v0_telem[c.case_id].pde_rk4_steps for c in cases if c.category == "doomed_unpruned"
        )

        cur_telem = v0_telem
        rewrite_results: List[SynthesizedRewriteResult] = []
        admissions: List[RSIDiscoveryAdmission] = []
        admitted_lhs: List[str] = list(self.hydration_report.loaded_lhs_patterns)
        persisted_new_count = 0

        # 2. Channel Ia Open-Ended AST Supercompilation Loop
        for rw_idx in range(self.num_rewrite_discoveries):
            # If persistence hydrated passes that already solved all valid_bloated budgets, skip redundant LLM calls!
            has_unsolved_bloat = any(
                (not cur_work[c.case_id][0]) for c in cases if c.category == "valid_bloated"
            )
            if self.hydration_report.loaded_count > 0 and not has_unsolved_bloat:
                break

            bloated_traces: List[Dict[str, Any]] = []
            for c in cases:
                if c.category == "valid_bloated":
                    eff_code = c.lumina_code
                    for _, _, rw_fn in self.registry.admitted_ast_rewrites:
                        eff_code, _ = rw_fn(eff_code)
                    _, _, prog = inventor.compile_lumina_source(eff_code)
                    bloated_traces.append(
                        {
                            "case_id": c.case_id,
                            "task": c.task_name,
                            "rk4_steps": cur_telem[c.case_id].pde_rk4_steps,
                            "instruction_count": len(prog),
                            "code_src": eff_code,
                        }
                    )

            claim_tag = (f"C-open-rw-{rw_idx + 1}",) if rw_idx < 2 else ()
            rw_res = self.synthesizer.synthesize_equational_rewrite(
                bloated_valid_traces=bloated_traces,
                already_discovered_lhs=admitted_lhs,
                entailed_claim_ids=claim_tag,
            )
            rewrite_results.append(rw_res)
            if not rw_res.succeeded or rw_res.capsule is None or rw_res.compiled_pass is None or rw_res.spec is None:
                continue

            trial_reg = self.registry.clone()
            trial_reg.compile_and_admit(
                rw_res.capsule, dynamic_ast_rewrite=rw_res.compiled_pass.rewrite_fn
            )
            trial_telem, trial_work = _evaluate_work_snapshot(
                AMBAcceleratedInventor(trial_reg), cases, use_amb_passes=True
            )

            promoted, k_rec, u_rec = self.court.adjudicate(
                rw_res.capsule,
                cur_work,
                trial_work,
                mission_id="SOL_AMB_LLM_REWRITE",
            )
            models_used = tuple(dict.fromkeys(tr.model_used for tr in rw_res.history if tr.model_used))
            admissions.append(
                RSIDiscoveryAdmission(
                    capsule_id=rw_res.capsule.capsule_id,
                    is_genesis=False,
                    theorem_name=rw_res.capsule.lean_theorem_full_name,
                    pass_id=rw_res.compiled_pass.pass_id,
                    promoted=promoted,
                    repair_rounds=len(rw_res.history),
                    models_used=models_used,
                    kernel_receipt=k_rec,
                    utility_receipt=u_rec,
                    lean_snippet=rw_res.capsule.inline_lean_snippet or "",
                )
            )
            if promoted:
                self.registry.compile_and_admit(
                    rw_res.capsule, dynamic_ast_rewrite=rw_res.compiled_pass.rewrite_fn
                )
                cur_telem = trial_telem
                cur_work = trial_work
                admitted_lhs.append(rw_res.spec.lhs_pattern)
                if self.store is not None:
                    saved = self.store.record_promoted_discovery(
                        spec=rw_res.spec,
                        capsule_id=rw_res.capsule.capsule_id,
                        pass_id=rw_res.compiled_pass.pass_id,
                        transform_sha256=rw_res.compiled_pass.transform_sha256,
                        kernel_receipt=k_rec,
                        utility_receipt=u_rec,
                        models_used=models_used,
                        repair_rounds=len(rw_res.history),
                        source_session_id=self.session_id,
                    )
                    if saved:
                        persisted_new_count += 1

        # 3. Measure Ontological Tension `Ξ_t` on Unpruned Doomed Mutations
        mid_telem = cur_telem
        unpruned_doomed_cases = [
            c for c in cases if c.category == "doomed_unpruned" and mid_telem[c.case_id].pde_rk4_steps > 0
        ]
        residual_friction_mass = sum(c.weight_mu0 for c in unpruned_doomed_cases)
        xi_before = residual_friction_mass / self.eps_floor

        genesis_res: Optional[SynthesizedCloneBarrierResult] = None
        if xi_before > self.xi_crit and unpruned_doomed_cases:
            unpruned_traces = [
                {
                    "case_id": c.case_id,
                    "task": c.task_name,
                    "rk4_steps": mid_telem[c.case_id].pde_rk4_steps,
                    "failure_msg": mid_telem[c.case_id].message,
                    "code_src": c.lumina_code,
                }
                for c in unpruned_doomed_cases
            ]
            relevant_tasks = sorted({c.task_name for c in unpruned_doomed_cases})
            truth_tables = _extract_task_truth_tables(relevant_tasks)

            genesis_res = self.synthesizer.synthesize_genesis_clone_barrier(
                unpruned_failure_traces=unpruned_traces,
                task_truth_tables=truth_tables,
                xi_t=xi_before,
                entailed_claim_ids=("C-open-clone-1", "C-open-clone-2"),
            )
            if genesis_res.succeeded and genesis_res.capsule is not None and genesis_res.compiled_pass is not None:
                trial_reg = self.registry.clone()
                trial_reg.compile_and_admit(
                    genesis_res.capsule,
                    dynamic_barrier_fn=genesis_res.compiled_pass.barrier_fn,
                )
                trial_telem, trial_work = _evaluate_work_snapshot(
                    AMBAcceleratedInventor(trial_reg), cases, use_amb_passes=True
                )

                promoted, k_rec, v_rec = self.court.adjudicate(
                    genesis_res.capsule,
                    cur_work,
                    trial_work,
                    mission_id="SOL_AMB_LLM_GENESIS",
                )
                models_used = tuple(dict.fromkeys(tr.model_used for tr in genesis_res.history if tr.model_used))
                admissions.append(
                    RSIDiscoveryAdmission(
                        capsule_id=genesis_res.capsule.capsule_id,
                        is_genesis=True,
                        theorem_name=genesis_res.capsule.lean_bridge_theorem_name,
                        pass_id=genesis_res.compiled_pass.pass_id,
                        promoted=promoted,
                        repair_rounds=len(genesis_res.history),
                        models_used=models_used,
                        kernel_receipt=k_rec,
                        utility_receipt=v_rec,
                        lean_snippet=genesis_res.capsule.inline_lean_snippet or "",
                    )
                )
                if promoted:
                    self.registry.compile_and_admit(
                        genesis_res.capsule,
                        dynamic_barrier_fn=genesis_res.compiled_pass.barrier_fn,
                    )
                    cur_telem = trial_telem
                    cur_work = trial_work
                    if self.store is not None and genesis_res.spec is not None:
                        saved = self.store.record_promoted_discovery(
                            spec=genesis_res.spec,
                            capsule_id=genesis_res.capsule.capsule_id,
                            pass_id=genesis_res.compiled_pass.pass_id,
                            transform_sha256=genesis_res.compiled_pass.transform_sha256,
                            kernel_receipt=k_rec,
                            utility_receipt=v_rec,
                            models_used=models_used,
                            repair_rounds=len(genesis_res.history),
                            source_session_id=self.session_id,
                        )
                        if saved:
                            persisted_new_count += 1

        # 4. Final Post-Discovery Evaluation & Soundness Audit vs Raw Unaccelerated `SOLEngine`
        final_telem = cur_telem
        final_rk4_total = sum(t.pde_rk4_steps for t in final_telem.values())
        valid_rk4_after = sum(
            final_telem[c.case_id].pde_rk4_steps for c in cases if c.category.startswith("valid")
        )
        doomed_rk4_after = sum(
            final_telem[c.case_id].pde_rk4_steps for c in cases if c.category == "doomed_unpruned"
        )
        remaining_unpruned_mass = sum(
            c.weight_mu0 for c in cases if c.category == "doomed_unpruned" and final_telem[c.case_id].pde_rk4_steps > 0
        )
        xi_after = remaining_unpruned_mass / self.eps_floor

        verdicts_match = all(
            final_telem[c.case_id].passed == raw_telem[c.case_id].passed for c in cases
        )

        return AMBRSISessionReport(
            raw_unaccelerated_rk4_steps=raw_rk4_total,
            v0_saturated_rk4_steps=v0_rk4_total,
            post_llm_discovery_rk4_steps=final_rk4_total,
            valid_circuits_rk4_before_llm=valid_rk4_before,
            valid_circuits_rk4_after_llm=valid_rk4_after,
            doomed_mutations_rk4_before_llm=doomed_rk4_before,
            doomed_mutations_rk4_after_llm=doomed_rk4_after,
            xi_before_genesis=xi_before,
            xi_after_genesis=xi_after,
            verdict_equivalence_100pct=verdicts_match,
            rewrite_results=rewrite_results,
            genesis_result=genesis_res,
            admissions=admissions,
            per_case_before=v0_telem,
            per_case_after=final_telem,
            hydrated_from_disk=self.hydration_report.loaded_count,
            hydrated_pass_ids=list(self.hydration_report.loaded_pass_ids),
            persisted_new_count=persisted_new_count,
            ledger_path=str(self.store.ledger_path) if self.store is not None else "",
        )


def _serialize_turn_history(history: Sequence[Any]) -> List[Dict[str, Any]]:
    return [
        {
            "round_idx": int(tr.round_idx),
            "model_used": str(tr.model_used),
            "lakatos_feedback": str(tr.lakatos_feedback),
            "lean_rejection": str(tr.lean_rejection),
            "lean_diagnostics": str(tr.lean_diagnostics),
            "approved": bool(tr.approved),
        }
        for tr in history
    ]


def run_amb_consolidation_cycle(
    session_id: str,
    ledger_path: Optional[Path] = None,
    backend: Optional[LLMJsonBackend] = None,
    verify_persisted_in_lean: bool = True,
    include_continuous: bool = True,
    include_waveguide: bool = True,
    max_repair_rounds: int = 4,
) -> Tuple[AMBRSISessionReport, Dict[str, Any]]:
    """
    Entrypoint invoked by `sol-hippocampus` DreamCycle consolidation and `rsi_engine.py`
    cycles to hydrate previously promoted Lean 4 passes, discover/prove new passes when
    unsolved bloat or Ontological Tension `Ξ_t > Ξ_crit` is present, and persist winners.
    By default (`include_continuous=True`, `include_waveguide=True`), consolidates across
    ALL THREE SOL substrates: discrete circuits (`Lumina`/`LogosVM`), continuous `SOLEngine`
    dynamics, and `SOL-WAVEGUIDE-RC2` Wideword/PDM Proof-Carrying Code passes.
    """
    session = AMBRSISession(
        backend=backend,
        max_repair_rounds=max_repair_rounds,
        persist_ledger_path=ledger_path,
        enable_persistence=True,
        verify_persisted_in_lean=verify_persisted_in_lean,
        session_id=session_id,
    )
    report = session.run()
    promoted_admissions = [a for a in report.admissions if a.promoted]
    disc_histories: Dict[str, List[Dict[str, Any]]] = {}
    for rw_r in report.rewrite_results:
        if rw_r.capsule is not None:
            disc_histories[rw_r.capsule.capsule_id] = _serialize_turn_history(rw_r.history)
    if report.genesis_result is not None and report.genesis_result.capsule is not None:
        disc_histories[report.genesis_result.capsule.capsule_id] = _serialize_turn_history(
            report.genesis_result.history
        )

    newly_promoted_entries: List[Dict[str, Any]] = [
        {
            "domain": "discrete_circuit",
            "capsule_id": a.capsule_id,
            "is_genesis": a.is_genesis,
            "theorem_name": a.theorem_name,
            "pass_id": a.pass_id,
            "models_used": list(a.models_used),
            "repair_rounds": int(a.repair_rounds),
            "verification_latency_sec": round(a.kernel_receipt.verification_latency_sec, 4),
            "axioms_used": list(a.kernel_receipt.axioms_used),
            "score": round(a.utility_receipt.total_score, 4) if a.utility_receipt else None,
            "threshold": round(a.utility_receipt.threshold, 4) if a.utility_receipt else None,
            "lean_snippet": a.lean_snippet,
            "turn_history": disc_histories.get(a.capsule_id, []),
        }
        for a in promoted_admissions
    ]

    total_hydrated = report.hydrated_from_disk
    all_hydrated_ids = list(report.hydrated_pass_ids)
    total_newly_promoted = len(promoted_admissions)
    total_persisted_new = report.persisted_new_count
    continuous_summary: Optional[Dict[str, Any]] = None
    waveguide_summary: Optional[Dict[str, Any]] = None

    if include_continuous:
        from .continuous_inventor import AMBContinuousRSISession

        cont_session = AMBContinuousRSISession(
            backend=backend,
            max_repair_rounds=max_repair_rounds,
            persist_ledger_path=ledger_path,
            enable_persistence=True,
            verify_persisted_in_lean=verify_persisted_in_lean,
            session_id=f"{session_id}_CONT",
        )
        cont_report = cont_session.run()
        cont_histories: Dict[str, List[Dict[str, Any]]] = {}
        for cs_r in cont_report.synthesis_results:
            if cs_r.capsule is not None:
                cont_histories[cs_r.capsule.capsule_id] = _serialize_turn_history(cs_r.history)
        cont_promoted = [a for a in cont_report.admissions if a.promoted]
        for a in cont_promoted:
            newly_promoted_entries.append(
                {
                    "domain": "continuous_physics",
                    "capsule_id": a.capsule_id,
                    "is_genesis": a.is_genesis,
                    "theorem_name": a.theorem_name,
                    "pass_id": a.pass_id,
                    "models_used": list(a.models_used),
                    "repair_rounds": int(a.repair_rounds),
                    "verification_latency_sec": round(a.kernel_receipt.verification_latency_sec, 4),
                    "axioms_used": list(a.kernel_receipt.axioms_used),
                    "score": round(a.utility_receipt.total_score, 4) if a.utility_receipt else None,
                    "threshold": round(a.utility_receipt.threshold, 4) if a.utility_receipt else None,
                    "lean_snippet": a.lean_snippet,
                    "turn_history": cont_histories.get(a.capsule_id, []),
                }
            )
        total_hydrated += cont_report.hydrated_from_disk
        for pid in cont_report.hydrated_pass_ids:
            if pid not in all_hydrated_ids:
                all_hydrated_ids.append(pid)
        total_newly_promoted += len(cont_promoted)
        total_persisted_new += cont_report.persisted_new_count
        continuous_summary = {
            "hydrated_from_disk": cont_report.hydrated_from_disk,
            "hydrated_pass_ids": cont_report.hydrated_pass_ids,
            "newly_promoted_count": len(cont_promoted),
            "persisted_new_count": cont_report.persisted_new_count,
            "raw_engine_steps": cont_report.raw_engine_steps,
            "post_amb_engine_steps": cont_report.post_amb_engine_steps,
            "raw_work_ops": cont_report.raw_work_ops,
            "post_amb_work_ops": cont_report.post_amb_work_ops,
            "xi_before_genesis": round(cont_report.xi_before_genesis, 3),
            "xi_after_genesis": round(cont_report.xi_after_genesis, 3),
            "verdict_equivalence_100pct": cont_report.verdict_equivalence_100pct,
            "max_metric_abs_error": cont_report.max_metric_abs_error,
        }

    if include_waveguide:
        from .waveguide_inventor import AMBWaveguideRSISession

        wg_session = AMBWaveguideRSISession(
            backend=backend,
            max_repair_rounds=max_repair_rounds,
            persist_ledger_path=ledger_path,
            enable_persistence=True,
            verify_persisted_in_lean=verify_persisted_in_lean,
            session_id=f"{session_id}_WG",
            include_omega_deep_stack=True,
            include_multilane_scaling=True,
            include_simd_hcam=True,
            include_entangled_atomic=True,
            include_sharded_tx_gc=True,
            include_wavefront_tensor_pipeline=True,
            include_rebalance_reloc_sync=True,
            include_court_cal_synth_reshape=True,
            include_cadence_entangled_feedback_gov=True,
            include_arith_atomic_reloc_fault_rebalance=True,
            include_route_fault_topo_resonant_core_asm=True,
            include_pipeline_wavefront_burnin_release_finalization=True,
        )
        wg_report = wg_session.run()
        wg_histories: Dict[str, List[Dict[str, Any]]] = {}
        for ws_r in wg_report.synthesis_results:
            if ws_r.capsule is not None:
                wg_histories[ws_r.capsule.capsule_id] = _serialize_turn_history(ws_r.history)
        wg_promoted = [a for a in wg_report.admissions if a.promoted]
        for a in wg_promoted:
            newly_promoted_entries.append(
                {
                    "domain": "waveguide_pcc",
                    "capsule_id": a.capsule_id,
                    "is_genesis": a.is_genesis,
                    "theorem_name": a.theorem_name,
                    "pass_id": a.pass_id,
                    "models_used": list(a.models_used),
                    "repair_rounds": int(a.repair_rounds),
                    "verification_latency_sec": round(a.kernel_receipt.verification_latency_sec, 4),
                    "axioms_used": list(a.kernel_receipt.axioms_used),
                    "score": round(a.utility_receipt.total_score, 4) if a.utility_receipt else None,
                    "threshold": round(a.utility_receipt.threshold, 4) if a.utility_receipt else None,
                    "lean_snippet": a.lean_snippet,
                    "turn_history": wg_histories.get(a.capsule_id, []),
                }
            )
        total_hydrated += wg_report.hydrated_from_disk
        for pid in wg_report.hydrated_pass_ids:
            if pid not in all_hydrated_ids:
                all_hydrated_ids.append(pid)
        total_newly_promoted += len(wg_promoted)
        total_persisted_new += wg_report.persisted_new_count
        waveguide_summary = {
            "hydrated_from_disk": wg_report.hydrated_from_disk,
            "hydrated_pass_ids": wg_report.hydrated_pass_ids,
            "newly_promoted_count": len(wg_promoted),
            "persisted_new_count": wg_report.persisted_new_count,
            "raw_physical_ops": wg_report.raw_physical_ops,
            "post_pcc_physical_ops": wg_report.post_pcc_physical_ops,
            "raw_total_work_ops": wg_report.raw_total_work_ops,
            "post_pcc_total_work_ops": wg_report.post_pcc_total_work_ops,
            "xi_before_genesis": round(wg_report.xi_before_genesis, 3),
            "xi_mid_after_pdm_genesis": round(wg_report.xi_mid_after_pdm_genesis, 3),
            "xi_after_genesis": round(wg_report.xi_after_genesis, 3),
            "verdict_equivalence_100pct": wg_report.verdict_equivalence_100pct,
            "value_equivalence_100pct": wg_report.value_equivalence_100pct,
            "rc2_all_decisions_valid": wg_report.rc2_all_decisions_valid,
            "rc2_session_verified": wg_report.rc2_session_verified,
            "rc2_replay_verified": wg_report.rc2_replay_verified,
            "autotuner_selected_form": wg_report.autotuner_selected_form,
        }

    summary: Dict[str, Any] = {
        "session_id": session_id,
        "ledger_path": report.ledger_path,
        "include_continuous": include_continuous,
        "include_waveguide": include_waveguide,
        "hydrated_from_disk": total_hydrated,
        "discrete_hydrated_from_disk": report.hydrated_from_disk,
        "hydrated_pass_ids": all_hydrated_ids,
        "newly_promoted_count": total_newly_promoted,
        "discrete_newly_promoted_count": len(promoted_admissions),
        "persisted_new_count": total_persisted_new,
        "newly_promoted_theorems": newly_promoted_entries,
        "raw_rk4_steps": report.raw_unaccelerated_rk4_steps,
        "post_amb_rk4_steps": report.post_llm_discovery_rk4_steps,
        "xi_before_genesis": round(report.xi_before_genesis, 3),
        "xi_after_genesis": round(report.xi_after_genesis, 3),
        "verdict_equivalence_100pct": report.verdict_equivalence_100pct,
    }
    if continuous_summary is not None:
        summary["continuous_physics"] = continuous_summary
    if waveguide_summary is not None:
        summary["waveguide_pcc"] = waveguide_summary

    return report, summary
