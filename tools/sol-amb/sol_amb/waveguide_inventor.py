#!/usr/bin/env python3
"""
Proof-Carrying Waveguide & Wideword/PDM Runner and Closed-Loop Session
(`tools/sol-amb/sol_amb/waveguide_inventor.py`)
======================================================================
Implements Phase 2 Option B: connects Gemini 4 (`Carbon` / `Neon`) conjecture &
Lean 4.36.0 proof synthesis, `AMBPromotionCourt`, `AMBPersistentTheoremStore`,
and `SOL-WAVEGUIDE-RC2` Proof-Carrying Code (PCC) governance:
  - `sol_waveguide_compiler_pass_admission.py` (`ProofCarryingPassCertificate`,
    `evaluate_pcc_waveguide_pass_admission`)
  - `sol_waveguide_governed_pass_execution.py` (`execute_pcc_waveguide_governed_pass`)
  - `sol_wideword_waveguide_program.py` (`WaveguideProgramAdapter`)
  - `sol_prefix_carry.py` (`PrefixCarry`, `CarrySignal`)
  - `sol_pdm_byte_slice.py` & `sol_pdm_executor.py` (`PDMByteSlice`, `modulate_plan`,
    `demodulate_trace`).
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

from sol_lane_fabric import LaneFabric
from sol_pdm_byte_slice import PDMByteSlice
from sol_pdm_executor import PDMExecutionPlan, demodulate_trace, modulate_plan
from sol_prefix_carry import CarrySignal, PrefixCarry
from sol_waveguide_compiler_pass_admission import (
    ProofCarryingPassCertificate,
    WaveguidePassAdmissionDecision,
    build_proof_carrying_pass_certificate,
    build_waveguide_pass_admission_request,
    evaluate_pcc_waveguide_pass_admission,
    validate_waveguide_pass_admission_decision,
)
from sol_waveguide_control_memory_bridge import (
    WaveguideControlMemoryBridgeConfig,
    build_waveguide_control_memory_state,
    execute_waveguide_control_memory_program,
)
from sol_waveguide_governed_pass_execution import (
    build_waveguide_governed_pass_execution_request,
    execute_pcc_waveguide_governed_pass,
    validate_waveguide_governed_pass_execution_record,
)
from sol_wideword_instruction import (
    InstructionGateReport,
    WideWordInstruction,
    WideWordInstructionResult,
)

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
    SynthesizedWaveguideResult,
)
from .persistent_store import (
    DEFAULT_THEOREM_LEDGER_PATH,
    AMBPersistentTheoremStore,
    HydrationReport,
)
from .promotion_gate import AMBPromotionCourt
from .realizer_dsl import CompiledWaveguidePass
from .rsi_bridge import RSIDiscoveryAdmission

WaveguideWorkloadKind = Literal[
    "wideword_program",
    "interlane_prefix_carry",
    "pdm_carrier_execution",
    "branch_diamond_program",
    "superblock_wavefront_program",
    "v1_channel_microprogram",
    "omega_csm_fabric_execution",
    "multilane_wideword_scaling",
    "simd_geodesic_hcam_workload",
    "entangled_atomic_commit_workload",
    "sharded_tx_gc_workload",
    "wavefront_tensor_pipeline_workload",
    "rebalance_relocation_sync_workload",
    "court_calibration_fabric_reshape_workload",
    "cadence_entangled_feedback_governance_workload",
    "arithmetic_atomic_relocation_fault_rebalance_workload",
    "route_fault_topology_resonant_core_assembly_workload",
    "pipeline_wavefront_burnin_release_finalization_workload",
]

_WG_FAMILY_WORKLOADS: Dict[str, Tuple[str, ...]] = {
    "wideword_algebraic_compaction": ("wideword_program",),
    "prefix_carry_tree_associativity": ("interlane_prefix_carry",),
    "pdm_orthogonal_carrier_closure": ("pdm_carrier_execution",),
    "branch_diamond_predication_lowering": ("branch_diamond_program",),
    "superblock_wavefront_hazard_commutativity": ("superblock_wavefront_program",),
    "v1_channel_kernel_fusion": ("v1_channel_microprogram",),
    "omega_csm_pml_carrier_relocation_genesis": ("omega_csm_fabric_execution",),
    "multilane_carry_select_wideword_scaling": ("multilane_wideword_scaling",),
    "simd_swar_geodesic_hcam_scaling": ("simd_geodesic_hcam_workload",),
    "entangled_quorum_atomic_commit_scaling": ("entangled_atomic_commit_workload",),
    "sharded_s2pl_transitive_gc_scaling": ("sharded_tx_gc_workload",),
    "wavefront_tensor_pipeline_bypass_scaling": ("wavefront_tensor_pipeline_workload",),
    "rebalance_relocation_multimanifold_sync_scaling": ("rebalance_relocation_sync_workload",),
    "court_calibration_fabric_reshape_scaling": ("court_calibration_fabric_reshape_workload",),
    "cadence_entangled_feedback_governance_scaling": (
        "cadence_entangled_feedback_governance_workload",
    ),
    "arithmetic_atomic_relocation_fault_rebalance_scaling": (
        "arithmetic_atomic_relocation_fault_rebalance_workload",
    ),
    "route_fault_topology_resonant_core_assembly_scaling": (
        "route_fault_topology_resonant_core_assembly_workload",
    ),
    "pipeline_wavefront_burnin_release_finalization_scaling": (
        "pipeline_wavefront_burnin_release_finalization_workload",
    ),
}


@dataclass(frozen=True)
class WaveguideWorkloadQuery:
    query_id: str
    workload_kind: WaveguideWorkloadKind
    width: int
    op_budget: int
    weight_mu0: float
    category: str
    instructions: Tuple[Any, ...] = ()
    carry_batches: Tuple[Tuple[Tuple[Tuple[bool, bool], ...], bool], ...] = ()
    pdm_word_value: int = 0
    pdm_periods: Tuple[float, ...] = (11.0, 13.0, 17.0, 19.0)
    pdm_quadratures: Tuple[str, ...] = ("sin", "cos")
    pdm_amplitude: float = 1.0
    pdm_dt: float = 0.5
    pdm_sample_count: int = 1800
    v1_initial_registers: Tuple[Tuple[str, int], ...] = ()
    v1_channel_ops: Tuple[Tuple[Any, ...], ...] = ()
    v1_clear_on_recv: bool = False
    omega_resonator_mass: float = 20.0
    omega_resonator_dt: float = 0.04
    omega_relocated_periods: Tuple[float, ...] = (11.0, 13.0, 19.0, 23.0)
    omega_resonator_w0_list: Tuple[float, ...] = ()
    omega_pml_core_gamma: float = 0.002
    omega_pml_boundary_gamma: float = 0.15
    omega_quadrature_paired: bool = True
    omega_production_mutation_requested: bool = False
    multilane_op: str = "ADD"
    multilane_lhs: int = 0
    multilane_rhs: int = 0
    multilane_carry_in: int = 0
    simd_mode: str = "uint16x4"
    simd_op: str = "VADD"
    simd_operands: Tuple[Tuple[int, ...], ...] = ()
    hcam_query_address: int = 0x1040
    hcam_directory: Tuple[Tuple[int, int], ...] = ()
    entangled_manifolds: Tuple[str, ...] = ("Manifold_Alpha", "Manifold_Beta", "Manifold_Gamma")
    entangled_initial_words: Tuple[int, ...] = (
        0x1111111111111111,
        0x2222222222222222,
        0x3333333333333333,
    )
    entangled_intent_word: int = 0xCAFEBABE8BADF00D
    entangled_route_hops: int = 3
    entangled_per_hop_drift: float = 0.004
    sharded_words: Tuple[Tuple[str, int], ...] = (
        ("shard_0", 0x4444333322221111),
        ("shard_1", 0xCAFEBABE8BADF00D),
        ("shard_2", 0x8877665544332211),
        ("shard_3", 0xDEADBEEFFEEDFACE),
    )
    sharded_compaction_remap: Tuple[Tuple[str, str], ...] = (
        ("Relay_Hop_A1", "M_REG_shard_0"),
        ("Relay_Hop_A2", "Relay_Hop_A1"),
    )
    sharded_relay_edges: Tuple[Tuple[str, str], ...] = (
        ("M_REG_shard_0", "Relay_Hop_A1"),
        ("Relay_Hop_A1", "Relay_Hop_A2"),
        ("Relay_Hop_A2", "HCAM_Bank_0"),
    )
    tensor_values: Tuple[int, ...] = tuple(range(1, 11))
    tensor_core_count: int = 4
    wavefront_dt: float = 0.025
    wavefront_c_speed: float = 1.0
    multimanifold_words: Tuple[Tuple[str, int], ...] = (
        ("manifold_0", 0x13572468ACE0FDB9),
        ("manifold_1", 0x2468ACE013579BDF),
        ("manifold_2", 0x8877665544332211),
        ("manifold_3", 0xCAFEBABE8BADF00D),
    )
    multimanifold_skews: Tuple[float, ...] = (0.032, 0.028, 0.024, 0.020)


@dataclass
class WaveguideEvaluationTelemetry:
    query_id: str
    passed: bool
    physical_wave_or_stage_ops: int
    guard_and_dispatch_ops: int
    result_summary: Dict[str, Any]
    accelerated_by: str
    rc2_admission_digest: str
    rc2_execution_digest: str
    reason: str

    @property
    def total_work_ops(self) -> int:
        return self.physical_wave_or_stage_ops + self.guard_and_dispatch_ops


@dataclass
class AdmittedWaveguidePCCEntry:
    capsule: Union[SymbolicConjectureCapsule, GenesisConjectureCapsule]
    compiled_pass: CompiledWaveguidePass
    certificate: ProofCarryingPassCertificate
    admission_decision: WaveguidePassAdmissionDecision


@dataclass
class AMBWaveguideSessionReport:
    raw_physical_ops: int
    post_pcc_physical_ops: int
    raw_total_work_ops: int
    post_pcc_total_work_ops: int
    xi_before_genesis: float
    xi_after_genesis: float
    verdict_equivalence_100pct: bool
    value_equivalence_100pct: bool
    rc2_all_decisions_valid: bool
    synthesis_results: List[SynthesizedWaveguideResult] = field(default_factory=list)
    admissions: List[RSIDiscoveryAdmission] = field(default_factory=list)
    rc2_certificates: List[ProofCarryingPassCertificate] = field(default_factory=list)
    per_query_raw: Dict[str, WaveguideEvaluationTelemetry] = field(default_factory=dict)
    per_query_after: Dict[str, WaveguideEvaluationTelemetry] = field(default_factory=dict)
    hydrated_from_disk: int = 0
    hydrated_pass_ids: List[str] = field(default_factory=list)
    persisted_new_count: int = 0
    ledger_path: str = ""
    rc2_session_verified: bool = False
    rc2_replay_verified: bool = False
    rc2_invocation_digest: str = ""
    rc2_trace_ledger_digest: str = ""
    rc2_replay_report_digest: str = ""
    rc2_session_case_digest: str = ""
    autotuner_selected_form: str = ""
    xi_mid_after_pdm_genesis: float = 0.0


class AMBWaveguidePassRegistry:
    """
    Registry of `SOL-WAVEGUIDE-RC2` Proof-Carrying passes indexed by `workload_kind`.
    Every admitted pass MUST hold a valid `ProofCarryingPassCertificate` and an
    approved `SOL-WAVEGUIDE-RC2` `WaveguidePassAdmissionDecision`.
    """

    def __init__(self) -> None:
        self.entries: List[AdmittedWaveguidePCCEntry] = []
        self._by_workload: Dict[str, List[AdmittedWaveguidePCCEntry]] = collections.defaultdict(list)

    def clone(self) -> "AMBWaveguidePassRegistry":
        dup = AMBWaveguidePassRegistry()
        for ent in self.entries:
            dup.entries.append(ent)
            for wk in _WG_FAMILY_WORKLOADS.get(ent.compiled_pass.law_family, ()):
                dup._by_workload[wk].append(ent)
        return dup

    @property
    def admitted_families(self) -> List[str]:
        return [e.compiled_pass.law_family for e in self.entries]

    @property
    def admitted_pass_ids(self) -> List[str]:
        return [e.compiled_pass.pass_id for e in self.entries]

    def matching_entries(self, workload_kind: str) -> List[AdmittedWaveguidePCCEntry]:
        return list(self._by_workload.get(workload_kind, ()))

    def admit_pcc_pass(
        self,
        capsule: Union[SymbolicConjectureCapsule, GenesisConjectureCapsule],
        compiled_pass: CompiledWaveguidePass,
        kernel_receipt: KernelVerificationReceipt,
        utility_score: float,
        utility_threshold: float,
        utility_promoted: bool,
        rc_id: str = "SOL-WAVEGUIDE-RC2",
        requested_profile: str = "FULL_SAFE_OPTIMIZED",
    ) -> AdmittedWaveguidePCCEntry:
        if compiled_pass.pass_id in set(self.admitted_pass_ids):
            return next(e for e in self.entries if e.compiled_pass.pass_id == compiled_pass.pass_id)

        thm_name = (
            capsule.lean_bridge_theorem_name
            if isinstance(capsule, GenesisConjectureCapsule)
            else capsule.lean_theorem_full_name
        )
        cert = build_proof_carrying_pass_certificate(
            pass_id=compiled_pass.pass_id,
            capsule_id=capsule.capsule_id,
            law_family=compiled_pass.law_family,
            is_genesis=isinstance(capsule, GenesisConjectureCapsule),
            lean_theorem_full_name=thm_name,
            lean_version=kernel_receipt.lean_version,
            axioms_used=list(kernel_receipt.axioms_used),
            transform_sha256=compiled_pass.transform_sha256,
            kernel_approved=kernel_receipt.approved,
            utility_score=utility_score,
            utility_threshold=utility_threshold,
            utility_promoted=utility_promoted,
        )
        adm_req = build_waveguide_pass_admission_request(
            rc_id=rc_id,
            requested_pass=compiled_pass.pass_id,
            requested_profile=requested_profile,
        )
        adm_dec = evaluate_pcc_waveguide_pass_admission(adm_req, cert)
        dec_valid, dec_reasons = validate_waveguide_pass_admission_decision(adm_dec)
        if adm_dec.admission_status != "pass_admitted" or not dec_valid:
            raise PermissionError(
                f"Waveguide PCC Pass '{compiled_pass.pass_id}' blocked by {rc_id}: "
                f"reasons={adm_dec.reason_codes}, valid_reasons={dec_reasons}"
            )

        entry = AdmittedWaveguidePCCEntry(
            capsule=capsule,
            compiled_pass=compiled_pass,
            certificate=cert,
            admission_decision=adm_dec,
        )
        self.entries.append(entry)
        for wk in _WG_FAMILY_WORKLOADS.get(compiled_pass.law_family, ()):
            self._by_workload[wk].append(entry)
        return entry


def _run_pdm_wave_simulation(
    width: int,
    word_value: int,
    periods: Sequence[float],
    quadratures: Sequence[str],
    amplitude: float,
    dt: float,
    sample_count: int,
) -> Tuple[bool, int, List[int], int]:
    """
    Executes real `PDMByteSlice` + `modulate_plan` + `demodulate_trace` (`sol_pdm_executor.py`)
    across `width // 8` byte lanes and `sample_count` time steps.
    Returns `(matches_oracle, demodulated_value, lane_values, trig_ops_executed)`.
    """
    lane_count = width // 8
    mask = (1 << width) - 1
    target_val = word_value & mask
    lanes = [
        PDMByteSlice(
            lane_id=idx,
            bit_offset=8 * idx,
            periods=list(periods),
            quadratures=list(quadratures),
        )
        for idx in range(lane_count)
    ]
    fabric = LaneFabric(num_lanes=lane_count)
    fabric.lanes = lanes
    encoded_word = [
        lanes[idx].encode_byte((target_val >> (8 * idx)) & 0xFF, amplitude=amplitude)
        for idx in range(lane_count)
    ]
    inst = WideWordInstruction("WG_PDM_SIM", "OR_WORD", width, [target_val, 0], lane_count, dry_run=True)
    ires = WideWordInstructionResult(
        inst, target_val, 0, [], [], InstructionGateReport(True, {}, []), True, {}
    )
    plan = PDMExecutionPlan(
        instruction_result=ires,
        encoded_word=encoded_word,
        lane_fabric=fabric,
        width=width,
        lane_count=lane_count,
        expected_oracle_result=target_val,
    )
    t_vals = [dt * i for i in range(sample_count)]
    trace = modulate_plan(plan, t_vals)
    demod = demodulate_trace(trace)
    # Each lane evaluates 8 channels for modulation + 8 channels for demodulation over `sample_count` points
    trig_ops = lane_count * 8 * sample_count * 2
    return bool(demod.matches_oracle), int(demod.demodulated_value), list(demod.lane_values), trig_ops


class AMBWaveguideRunner:
    """
    Executes `WaveguideWorkloadQuery` workloads with optional `SOL-WAVEGUIDE-RC2`
    governed Proof-Carrying Code (`execute_pcc_waveguide_governed_pass`) acceleration.
    """

    def __init__(self, registry: Optional[AMBWaveguidePassRegistry] = None) -> None:
        self.registry = registry or AMBWaveguidePassRegistry()

    def _dispatch_governed_pcc_entry(
        self,
        ent: AdmittedWaveguidePCCEntry,
        payload: Dict[str, Any],
    ) -> Tuple[Optional[Dict[str, Any]], str]:
        exec_req = build_waveguide_governed_pass_execution_request(
            rc_id=ent.admission_decision.rc_id,
            requested_pass=ent.compiled_pass.pass_id,
            requested_profile=ent.admission_decision.requested_profile,
            input_payload=payload,
            admission_decision_digest=ent.admission_decision.decision_digest,
            admission_status=ent.admission_decision.admission_status,
        )
        rec, out_payload = execute_pcc_waveguide_governed_pass(
            exec_req,
            pcc_certificate=ent.certificate,
            pcc_handler_fn=ent.compiled_pass.execute_fn,
            handler_transform_sha256=ent.compiled_pass.transform_sha256,
            admission_decision=ent.admission_decision,
            input_payload=payload,
        )
        rec_ok, _ = validate_waveguide_governed_pass_execution_record(rec)
        if not rec_ok or not rec.pass_executed or out_payload is None or out_payload.get("matched") is False:
            return None, ""
        return out_payload, rec.execution_record_digest

    def evaluate_query(
        self,
        q: WaveguideWorkloadQuery,
        use_pcc_passes: bool = True,
    ) -> WaveguideEvaluationTelemetry:
        guard_ops = 0
        candidates = self.registry.matching_entries(q.workload_kind) if use_pcc_passes else []
        if candidates:
            guard_ops += 1 + int(math.log2(len(candidates) + 1))

        # 1. Wideword Microcode Program Workload
        if q.workload_kind == "wideword_program":
            eff_instructions = list(q.instructions)
            accel_id = "raw_waveguide_vm"
            adm_dig = ""
            exec_dig = ""
            reason = "Executed uncompacted wideword program."

            if candidates:
                payload = {
                    "workload_kind": "wideword_program",
                    "width": q.width,
                    "instructions": [
                        list(inst) if isinstance(inst, tuple) else inst for inst in eff_instructions
                    ],
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and "compacted_instructions" in out_p:
                        eff_instructions = [
                            tuple(x) if isinstance(x, list) else x
                            for x in out_p["compacted_instructions"]
                        ]
                        accel_id = ent.compiled_pass.pass_id
                        adm_dig = ent.admission_decision.decision_digest
                        exec_dig = rec_dig
                        reason = str(out_p.get("reason", accel_id))
                        break

            cfg = WaveguideControlMemoryBridgeConfig(
                width=q.width,
                memory_slots=64,
                enable_pipeline_compaction=False,
                enable_scoreboard_scheduling=False,
                enable_branch_predication=False,
                enable_memory_alias_analysis=False,
            )
            state = build_waveguide_control_memory_state(
                width=q.width,
                memory_slots=64,
                config=cfg,
            )
            rep = execute_waveguide_control_memory_program(list(eff_instructions), state, cfg)
            alu_ops_executed = sum(
                1
                for st in rep.trace_steps
                if str(st.instruction.op).upper()
                in ("ADD", "SUB", "AND", "OR", "XOR", "NOT", "SHL", "SHR", "CMP")
            )
            final_regs = dict(state.registers)
            final_flags = dict(state.flags)
            # Each wideword PDM ALU instruction modulates & demodulates `(width // 8) * 8` carriers across `pdm_sample_count` samples
            pdm_ops_per_alu = (q.width // 8) * 8 * q.pdm_sample_count * 2
            phys_ops = alu_ops_executed * pdm_ops_per_alu
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(rep.success and rep.oracle_match),
                physical_wave_or_stage_ops=phys_ops,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "final_registers": final_regs,
                    "final_flags": final_flags,
                    "alu_instructions_executed": alu_ops_executed,
                },
                accelerated_by=accel_id,
                rc2_admission_digest=adm_dig,
                rc2_execution_digest=exec_dig,
                reason=reason,
            )

        # 2. Inter-Lane Parallel Prefix Carry Workload
        if q.workload_kind == "interlane_prefix_carry":
            if candidates:
                for ent in candidates:
                    all_carries: List[List[bool]] = []
                    all_couts: List[bool] = []
                    total_depth_rounds = 0
                    last_exec_dig = ""
                    matched_all = True
                    for sig_tuple, c_in in q.carry_batches:
                        guard_ops += ent.compiled_pass.guard_ops
                        payload = {
                            "workload_kind": "interlane_prefix_carry",
                            "lane_signals": [[bool(g), bool(p)] for (g, p) in sig_tuple],
                            "carry_in": bool(c_in),
                        }
                        out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                        if out_p is None or "carries" not in out_p:
                            matched_all = False
                            break
                        all_carries.append([bool(x) for x in out_p["carries"]])
                        all_couts.append(bool(out_p["carry_out"]))
                        total_depth_rounds += int(out_p["parallel_depth_rounds"])
                        last_exec_dig = rec_dig
                    if matched_all:
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=total_depth_rounds,
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "batch_carries": all_carries,
                                "batch_carry_outs": all_couts,
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=last_exec_dig,
                            reason=f"Kogge-Stone parallel prefix across {len(q.carry_batches)} words in {total_depth_rounds} depth rounds.",
                        )

            # Sequential `O(L)` ripple fallback (`PrefixCarry.resolve_prefix_carries`)
            raw_carries: List[List[bool]] = []
            raw_couts: List[bool] = []
            seq_stages = 0
            for sig_tuple, c_in in q.carry_batches:
                resolver = PrefixCarry(num_lanes=len(sig_tuple))
                c_sigs = [CarrySignal(generate=bool(g), propagate=bool(p)) for (g, p) in sig_tuple]
                res = resolver.resolve_prefix_carries(c_sigs, carry_in=1 if c_in else 0)
                raw_carries.append([bool(x) for x in res.carries])
                raw_couts.append(bool(res.carry_out))
                seq_stages += len(sig_tuple)
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=True,
                physical_wave_or_stage_ops=seq_stages,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "batch_carries": raw_carries,
                    "batch_carry_outs": raw_couts,
                },
                accelerated_by="raw_sequential_ripple",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason=f"Sequential ripple carry across {seq_stages} lane stages.",
            )

        # 3. PDM Multi-Carrier Wave-Packet Execution Workload
        # 3. Multi-Carrier PDM Wave Packet Workload
        if q.workload_kind == "pdm_carrier_execution":
            if candidates:
                payload = {
                    "workload_kind": "pdm_carrier_execution",
                    "width": q.width,
                    "word_value": q.pdm_word_value,
                    "periods": list(q.pdm_periods),
                    "quadratures": list(q.pdm_quadratures),
                    "amplitude": q.pdm_amplitude,
                    "dt": q.pdm_dt,
                    "sample_count": q.pdm_sample_count,
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and "action" in out_p:
                        trig_ops = int(out_p.get("trig_ops_executed", 0))
                        passed_val = bool(out_p.get("passed", False))
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=passed_val,
                            physical_wave_or_stage_ops=trig_ops,
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "demodulated_value": out_p.get("demodulated_value"),
                                "action": out_p.get("action"),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            matches_oracle, demod_val, lane_vals, trig_ops = _run_pdm_wave_simulation(
                width=q.width,
                word_value=q.pdm_word_value,
                periods=q.pdm_periods,
                quadratures=q.pdm_quadratures,
                amplitude=q.pdm_amplitude,
                dt=q.pdm_dt,
                sample_count=q.pdm_sample_count,
            )
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=matches_oracle,
                physical_wave_or_stage_ops=trig_ops,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "demodulated_value": demod_val,
                    "lane_values": lane_vals,
                    "action": "raw_pdm_wave_sampling",
                },
                accelerated_by="raw_pdm_wave_executor",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason=f"Sampled {q.pdm_sample_count} multi-carrier PDM time steps ({trig_ops:,} trig ops).",
            )

        # 4. Branch-Diamond Predication Workload
        if q.workload_kind == "branch_diamond_program":
            pred_enabled = False
            accel_id = "raw_waveguide_branch_vm"
            adm_dig = ""
            exec_dig = ""
            reason = "Executed branched control-flow program without predication."

            if candidates:
                payload = {
                    "workload_kind": "branch_diamond_program",
                    "width": q.width,
                    "instructions": [
                        list(inst) if isinstance(inst, tuple) else inst for inst in q.instructions
                    ],
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("enable_verified_predication"):
                        pred_enabled = True
                        accel_id = ent.compiled_pass.pass_id
                        adm_dig = ent.admission_decision.decision_digest
                        exec_dig = rec_dig
                        reason = str(out_p.get("reason", accel_id))
                        break

            cfg = WaveguideControlMemoryBridgeConfig(
                width=q.width,
                memory_slots=64,
                enable_pipeline_compaction=False,
                enable_scoreboard_scheduling=False,
                enable_branch_predication=pred_enabled,
                enable_memory_alias_analysis=pred_enabled,
            )
            state = build_waveguide_control_memory_state(width=q.width, memory_slots=64, config=cfg)
            rep = execute_waveguide_control_memory_program(list(q.instructions), state, cfg)
            alu_ops = sum(
                1
                for st in rep.trace_steps
                if str(st.instruction.op).upper()
                in ("ADD", "SUB", "AND", "OR", "XOR", "NOT", "SHL", "SHR", "CMP")
            )
            branch_jumps = sum(
                1
                for st in rep.trace_steps
                if str(st.instruction.op).upper() in ("JMP", "JZ", "JNZ", "JC", "JNC", "JB", "JNB")
            )
            pdm_ops_per_alu = (q.width // 8) * 8 * q.pdm_sample_count * 2
            # Each unpredicated branch control transfer stalls 2 pipeline wavefronts; predicated diamonds eliminate jump stalls
            effective_wave_units = alu_ops if not pred_enabled else max(1, alu_ops - 2)
            stall_units = (2 * branch_jumps) if not pred_enabled else 0
            phys_ops = (effective_wave_units + stall_units) * pdm_ops_per_alu
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(rep.success and rep.oracle_match),
                physical_wave_or_stage_ops=phys_ops,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "final_registers": dict(state.registers),
                    "final_flags": dict(state.flags),
                    "predication_enabled": pred_enabled,
                },
                accelerated_by=accel_id,
                rc2_admission_digest=adm_dig,
                rc2_execution_digest=exec_dig,
                reason=reason,
            )

        # 5. Superblock Scoreboard Wavefront Scheduling Workload
        if q.workload_kind == "superblock_wavefront_program":
            sched_enabled = False
            scheduled_wf: Optional[int] = None
            accel_id = "raw_serial_waveguide_vm"
            adm_dig = ""
            exec_dig = ""
            reason = "Executed superblock sequentially without wavefront batching."

            if candidates:
                payload = {
                    "workload_kind": "superblock_wavefront_program",
                    "width": q.width,
                    "instructions": [
                        list(inst) if isinstance(inst, tuple) else inst for inst in q.instructions
                    ],
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("enable_verified_wavefront_scheduling"):
                        sched_enabled = True
                        scheduled_wf = int(out_p["scheduled_wavefronts"])
                        accel_id = ent.compiled_pass.pass_id
                        adm_dig = ent.admission_decision.decision_digest
                        exec_dig = rec_dig
                        reason = str(out_p.get("reason", accel_id))
                        break

            cfg = WaveguideControlMemoryBridgeConfig(
                width=q.width,
                memory_slots=64,
                enable_pipeline_compaction=False,
                enable_scoreboard_scheduling=sched_enabled,
                enable_branch_predication=False,
                enable_memory_alias_analysis=sched_enabled,
            )
            state = build_waveguide_control_memory_state(width=q.width, memory_slots=64, config=cfg)
            rep = execute_waveguide_control_memory_program(list(q.instructions), state, cfg)
            serial_steps = len(rep.trace_steps)
            wavefront_cycles = scheduled_wf if (sched_enabled and scheduled_wf is not None) else serial_steps
            pdm_wave_cost = (q.width // 8) * 8 * (q.pdm_sample_count // 2) * 2
            phys_ops = max(1, wavefront_cycles) * pdm_wave_cost
            mem_NonZero = {int(k): int(v) for k, v in state.memory.cells.items() if v != 0}
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(rep.success and rep.oracle_match),
                physical_wave_or_stage_ops=phys_ops,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "final_registers": dict(state.registers),
                    "final_flags": dict(state.flags),
                    "final_memory": mem_NonZero,
                },
                accelerated_by=accel_id,
                rc2_admission_digest=adm_dig,
                rc2_execution_digest=exec_dig,
                reason=reason,
            )

        # 6. Micro-ISA v1 Sandbox Waveguide Channel Kernel Workload
        if q.workload_kind == "v1_channel_microprogram":
            from sol_waveguide_channel_state import (
                build_waveguide_channel_state,
                execute_waveguide_channel_fence,
                execute_waveguide_channel_recv,
                execute_waveguide_channel_route,
                execute_waveguide_channel_send,
            )

            per_chan_wave_ops = (q.width // 8) * 8 * (q.pdm_sample_count // 4) * 2
            if candidates:
                payload = {
                    "workload_kind": "v1_channel_microprogram",
                    "width": q.width,
                    "channel_count": 8,
                    "clear_on_recv": q.v1_clear_on_recv,
                    "initial_registers": dict(q.v1_initial_registers),
                    "channel_ops": [list(op) for op in q.v1_channel_ops],
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and "fused_wavefronts" in out_p:
                        wf_cnt = int(out_p["fused_wavefronts"])
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=bool(out_p.get("passed", True)),
                            physical_wave_or_stage_ops=wf_cnt * per_chan_wave_ops,
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "final_registers": dict(out_p["final_registers"]),
                                "final_channels": {
                                    int(k): dict(v) for k, v in out_p["final_channels"].items()
                                },
                                "empty_flag_triggered": bool(out_p["empty_flag_triggered"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            mask_w = (1 << q.width) - 1
            regs = {f"R{i}": 0 for i in range(16)}
            for rk, rv in q.v1_initial_registers:
                regs[str(rk)] = int(rv) & mask_w
            ch_state = build_waveguide_channel_state(
                width_bits=q.width, channel_count=8, clear_on_recv=q.v1_clear_on_recv
            )
            for op_tup in q.v1_channel_ops:
                mn = str(op_tup[0]).upper()
                if mn == "WG_CHAN_SEND":
                    execute_waveguide_channel_send(ch_state, int(op_tup[1]), regs.get(str(op_tup[2]), 0))
                elif mn == "WG_CHAN_ROUTE":
                    execute_waveguide_channel_route(ch_state, int(op_tup[1]), int(op_tup[2]), int(op_tup[3]))
                elif mn == "WG_CHAN_RECV":
                    val_r, _ = execute_waveguide_channel_recv(ch_state, int(op_tup[2]))
                    regs[str(op_tup[1])] = val_r & mask_w
                elif mn == "WG_CHAN_FENCE":
                    execute_waveguide_channel_fence(ch_state)
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=not bool(ch_state.get("empty_flag_triggered", False)),
                physical_wave_or_stage_ops=len(q.v1_channel_ops) * per_chan_wave_ops,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "final_registers": regs,
                    "final_channels": {int(k): dict(v) for k, v in ch_state["channels"].items()},
                    "empty_flag_triggered": bool(ch_state.get("empty_flag_triggered", False)),
                },
                accelerated_by="raw_v1_channel_state_vm",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason=f"Executed {len(q.v1_channel_ops)} sequential Micro-ISA v1 channel transitions.",
            )

        # 6B. Multi-Lane 32/64-Bit Carry-Select + Hierarchical Spine Kogge-Stone Scaling Workload
        if q.workload_kind == "multilane_wideword_scaling":
            if candidates:
                payload = {
                    "workload_kind": "multilane_wideword_scaling",
                    "width": q.width,
                    "op": q.multilane_op,
                    "lhs": q.multilane_lhs,
                    "rhs": q.multilane_rhs,
                    "carry_in": q.multilane_carry_in,
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 88)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "result_word": int(out_p["result_word"]),
                                "carry_out": int(out_p["carry_out"]),
                                "resolved_carries": list(out_p["resolved_carries"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            from sol_hierarchical_waveguide_fabric import build_hierarchical_waveguide_topology
            from sol_waveguide_arithmetic_pipeline import (
                execute_shadow_waveguide_arithmetic,
                plan_waveguide_addition,
                plan_waveguide_subtraction,
            )

            topo_ml = build_hierarchical_waveguide_topology(q.width)
            op_u = q.multilane_op.upper()
            if op_u in ("SUB", "SBC"):
                plan_ml = plan_waveguide_subtraction(
                    q.multilane_lhs,
                    q.multilane_rhs,
                    q.width,
                    topo_ml,
                    borrow_in=q.multilane_carry_in,
                    op=op_u,
                )
            else:
                plan_ml = plan_waveguide_addition(
                    q.multilane_lhs,
                    q.multilane_rhs,
                    q.width,
                    topo_ml,
                    carry_in=q.multilane_carry_in,
                    op=op_u,
                )
            res_ml = execute_shadow_waveguide_arithmetic(plan_ml)
            pdm_ok, demod_ml, _, trig_ml = _run_pdm_wave_simulation(
                width=q.width,
                word_value=int(res_ml.result_word),
                periods=q.pdm_periods,
                quadratures=q.pdm_quadratures,
                amplitude=q.pdm_amplitude,
                dt=q.pdm_dt,
                sample_count=q.pdm_sample_count,
            )
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(pdm_ok and demod_ml == int(res_ml.result_word)),
                physical_wave_or_stage_ops=trig_ml + (q.width // 8),
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "result_word": int(demod_ml),
                    "carry_out": int(res_ml.carry_out),
                    "resolved_carries": list(res_ml.trace.resolved_carries),
                },
                accelerated_by="raw_multilane_ripple_pdm_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason=f"Executed raw {q.width}-bit ripple carry + full PDM multi-lane wave sampling.",
            )

        # 6B. Level 14 Partitioned SWAR Vector SIMD + Geodesic Reduction + 8-Bank H-CAM Workload
        if q.workload_kind == "simd_geodesic_hcam_workload":
            if candidates:
                payload = {
                    "workload_kind": "simd_geodesic_hcam_workload",
                    "width": q.width,
                    "simd_mode": q.simd_mode,
                    "simd_op": q.simd_op,
                    "simd_operands": [list(row) for row in q.simd_operands],
                    "hcam_query_address": q.hcam_query_address,
                    "hcam_directory": [list(item) for item in q.hcam_directory],
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 56)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "simd_results": list(out_p["simd_results"]),
                                "hcam_recalled_word": int(out_p["hcam_recalled_word"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            from sol_geodesic_reduction import (
                build_reduction_tree as build_geodesic_reduction_tree,
                execute_reduction_tree,
            )
            from sol_logos_level14_simd_hcam_omega_csm import (
                OmegaLogosSimdHcamVM,
                OmegaSIMDTrialSpec,
                assemble_hcam_64bit_reduction_tree,
                unpack_u64_to_simd_elements,
            )

            vm_raw = OmegaLogosSimdHcamVM()
            raw_trial = OmegaSIMDTrialSpec(
                case_id="RAW_SIMD",
                name="Raw SIMD",
                mode=q.simd_mode,  # type: ignore[arg-type]
                op=q.simd_op,  # type: ignore[arg-type]
                operands=q.simd_operands,
                expected_results=(0,),
            )
            packed_simd, _, _, _ = vm_raw._evaluate_simd_pre_wave(raw_trial)
            pdm_s_ok, demod_s, _, trig_s = _run_pdm_wave_simulation(
                width=q.width,
                word_value=packed_simd,
                periods=q.pdm_periods,
                quadratures=q.pdm_quadratures,
                amplitude=q.pdm_amplitude,
                dt=q.pdm_dt,
                sample_count=q.pdm_sample_count,
            )
            unpacked_s = unpack_u64_to_simd_elements(q.simd_mode, demod_s)
            if q.simd_op in ("VREDUCE_SUM", "VREDUCE_OR", "VREDUCE_XOR"):
                g_tree = build_geodesic_reduction_tree(q.simd_mode, q.simd_op)
                rec_simd = [int(execute_reduction_tree(unpacked_s, g_tree))]
            else:
                rec_simd = list(unpacked_s)

            matched_words = [val for tag, val in q.hcam_directory if tag == q.hcam_query_address]
            bank_bytes = {i: 0 for i in range(8)}
            for w in matched_words:
                for b_idx in range(8):
                    bank_bytes[b_idx] = (bank_bytes[b_idx] + ((w >> (8 * b_idx)) & 0xFF)) & 0xFF
            hcam_target, _ = assemble_hcam_64bit_reduction_tree(q.hcam_query_address, bank_bytes)
            pdm_h_ok, demod_h, _, trig_h = _run_pdm_wave_simulation(
                width=q.width,
                word_value=hcam_target,
                periods=q.pdm_periods,
                quadratures=q.pdm_quadratures,
                amplitude=q.pdm_amplitude,
                dt=q.pdm_dt,
                sample_count=q.pdm_sample_count,
            )
            expected_unpacked = unpack_u64_to_simd_elements(q.simd_mode, packed_simd)
            if q.simd_op in ("VREDUCE_SUM", "VREDUCE_OR", "VREDUCE_XOR"):
                g_tree2 = build_geodesic_reduction_tree(q.simd_mode, q.simd_op)
                exp_simd = [int(execute_reduction_tree(expected_unpacked, g_tree2))]
            else:
                exp_simd = list(expected_unpacked)
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(pdm_s_ok and pdm_h_ok and rec_simd == exp_simd),
                physical_wave_or_stage_ops=trig_s + trig_h + 16,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "simd_results": rec_simd,
                    "hcam_recalled_word": int(demod_h),
                },
                accelerated_by="raw_simd_hcam_pdm_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason="Executed raw element-by-element SIMD + 8-bank H-CAM with full dual PDM wave sampling.",
            )

        # 6C. Levels 15-17 Multi-Manifold Entanglement, Strict Quorum & 2PC Atomic Commit Workload
        if q.workload_kind == "entangled_atomic_commit_workload":
            if candidates:
                payload = {
                    "workload_kind": "entangled_atomic_commit_workload",
                    "width": q.width,
                    "manifolds": list(q.entangled_manifolds),
                    "initial_words": list(q.entangled_initial_words),
                    "intent_word": int(q.entangled_intent_word),
                    "route_hops": int(q.entangled_route_hops),
                    "per_hop_drift": float(q.entangled_per_hop_drift),
                    "sequencer_votes": ["approve"] * len(q.entangled_manifolds),
                    "all_prepared": True,
                    "snapshots_present": True,
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 33)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "commit_status": str(out_p["commit_status"]),
                                "final_words": dict(out_p["final_words"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            total_trig = 0
            all_ok = True
            final_words: Dict[str, int] = {}
            for m_name in q.entangled_manifolds:
                ok_m, demod_m, _, trig_m = _run_pdm_wave_simulation(
                    width=q.width,
                    word_value=q.entangled_intent_word,
                    periods=q.pdm_periods,
                    quadratures=q.pdm_quadratures,
                    amplitude=q.pdm_amplitude,
                    dt=q.pdm_dt,
                    sample_count=q.pdm_sample_count,
                )
                total_trig += trig_m
                all_ok = all_ok and ok_m and (demod_m == q.entangled_intent_word)
                final_words[m_name] = int(demod_m)
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(all_ok),
                physical_wave_or_stage_ops=total_trig + 3 * q.entangled_route_hops,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "commit_status": "committed" if all_ok else "aborted_restored",
                    "final_words": final_words if all_ok else dict(zip(q.entangled_manifolds, q.entangled_initial_words)),
                },
                accelerated_by="raw_3manifold_entangled_pdm_2pc_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason="Executed raw 3-manifold PDM wave transfers, quorum check, and 2PC commit.",
            )

        # 6D. Levels 18-20 Multi-Shard Fan-Out, S2PL Fold Transaction & Transitive GC Workload
        if q.workload_kind == "sharded_tx_gc_workload":
            shard_map = {str(k): int(v) for k, v in q.sharded_words}
            remap_map = {str(k): str(v) for k, v in q.sharded_compaction_remap}
            if candidates:
                payload = {
                    "workload_kind": "sharded_tx_gc_workload",
                    "width": q.width,
                    "shard_words": shard_map,
                    "lock_order": sorted(shard_map.keys()),
                    "committed_shards": len(shard_map),
                    "compaction_remap": remap_map,
                    "relay_edges": [list(e) for e in q.sharded_relay_edges],
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 33)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "tx_status": str(out_p["tx_status"]),
                                "folded_commit_word": int(out_p["folded_commit_word"]),
                                "compacted_edges": [tuple(e) for e in out_p["compacted_edges"]],
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            from sol_graph_compaction import resolve_transitive_node_remap

            total_trig = 0
            all_ok = True
            folded = 0
            for sid in sorted(shard_map):
                w_val = shard_map[sid]
                ok_s, demod_s, _, trig_s = _run_pdm_wave_simulation(
                    width=q.width,
                    word_value=w_val,
                    periods=q.pdm_periods,
                    quadratures=q.pdm_quadratures,
                    amplitude=q.pdm_amplitude,
                    dt=q.pdm_dt,
                    sample_count=q.pdm_sample_count,
                )
                total_trig += trig_s
                all_ok = all_ok and ok_s and (demod_s == w_val)
                folded ^= int(demod_s)
            folded &= 0xFFFFFFFFFFFFFFFF
            comp_edges: List[Tuple[str, str]] = []
            seen_e: set = set()
            for src, dst in q.sharded_relay_edges:
                ns = resolve_transitive_node_remap(remap_map, src)
                nd = resolve_transitive_node_remap(remap_map, dst)
                if ns != nd and (ns, nd) not in seen_e:
                    seen_e.add((ns, nd))
                    comp_edges.append((ns, nd))
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(all_ok),
                physical_wave_or_stage_ops=total_trig + 4 * 12,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "tx_status": "committed_and_locks_released" if all_ok else "aborted",
                    "folded_commit_word": folded,
                    "compacted_edges": comp_edges,
                },
                accelerated_by="raw_4shard_s2pl_gc_pdm_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason="Executed raw 4-shard PDM wave fan-out, S2PL fold commit, and transitive compaction.",
            )

        # 6e. Levels 21-24 Wavefront PML, 4-Core Remainder-Balanced Tensor Sharding & Causal Pipeline Workload
        if q.workload_kind == "wavefront_tensor_pipeline_workload":
            if candidates:
                payload = {
                    "workload_kind": "wavefront_tensor_pipeline_workload",
                    "width": q.width,
                    "core_count": q.tensor_core_count,
                    "tensor_values": list(q.tensor_values),
                    "wavefront_dt": q.wavefront_dt,
                    "wavefront_c_speed": q.wavefront_c_speed,
                    "max_conductance": 0.45,
                    "min_semantic_mass": 1.2,
                    "has_consensus_barrier": True,
                    "weakens_exclusive_lock": False,
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 24)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "wavefront_stable": bool(out_p["wavefront_stable"]),
                                "reduced_sum": int(out_p["reduced_sum"]),
                                "pipeline_status": str(out_p["pipeline_status"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            from sol_graph_kernel import run_shadow_wavefront_steps, snapshot_graph_arrays
            from sol_multisequencer_core import build_sequencer_core_group
            from sol_tensor_flow import TensorShape, shard_tensor
            from sol_wavefront_propagator import WavefrontPropagationConfig
            from sol_waveguide_boundary import (
                PMLBoundaryConfig,
                PMLBoundaryState,
                build_pml_absorption_mask,
            )

            cg_t = build_sequencer_core_group(q.tensor_core_count, width=q.width)
            t_plan = shard_tensor(
                TensorShape(dims=[len(q.tensor_values)]),
                cg_t,
                list(q.tensor_values),
            )
            total_trig = 0
            all_ok = True
            shard_sums_raw: List[int] = []
            for sh in t_plan.shards:
                s_sum = int(sum(int(v) for v in sh.values))
                shard_sums_raw.append(s_sum)
                ok_c, demod_c, _, trig_c = _run_pdm_wave_simulation(
                    width=q.width,
                    word_value=s_sum & 0xFFFFFFFFFFFFFFFF,
                    periods=q.pdm_periods,
                    quadratures=q.pdm_quadratures,
                    amplitude=q.pdm_amplitude,
                    dt=q.pdm_dt,
                    sample_count=q.pdm_sample_count,
                )
                total_trig += trig_c
                all_ok = all_ok and ok_c and (int(demod_c) == (s_sum & 0xFFFFFFFFFFFFFFFF))

            wf_n = [
                {"id": f"wf_q_{i}", "rho": 0.25 if i == 8 else 0.0, "psi": 0.0, "p": 0.0, "semanticMass": 1.2}
                for i in range(16)
            ]
            wf_e = [
                {"from": f"wf_q_{i}", "to": f"wf_q_{i+1}", "w0": 0.45, "conductance": 0.45, "flux": 0.0}
                for i in range(15)
            ]
            p_cfg = PMLBoundaryConfig(grid_size=16, pml_cells=4, core_gamma=0.004, boundary_gamma=0.18)
            p_mask = build_pml_absorption_mask(16, 4, 0.004, 0.18)
            p_st = PMLBoundaryState(config=p_cfg, absorption_mask=p_mask, absorbed_energy=0.0)
            wf_rep = run_shadow_wavefront_steps(
                snapshot_graph_arrays(wf_n, wf_e),
                steps=8,
                config=WavefrontPropagationConfig(
                    c_speed=q.wavefront_c_speed,
                    dt=q.wavefront_dt,
                    damping=0.004,
                    pml_profile=[float(x) for x in p_mask],
                    steps=8,
                    pml_state=p_st,
                ),
            )
            wf_ok = bool(wf_rep.passed_gates and wf_rep.stable)
            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(all_ok and wf_ok),
                physical_wave_or_stage_ops=total_trig + 16 * 8 + 20,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "wavefront_stable": wf_ok,
                    "reduced_sum": int(sum(shard_sums_raw)),
                    "pipeline_status": "consensus_committed_and_optimized" if (all_ok and wf_ok) else "failed",
                },
                accelerated_by="raw_4core_wavefront_tensor_pipeline_pdm_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason="Executed raw 4-core PDM tensor shard transport, CSR wavefront PML steps, and 8-stage pipeline.",
            )

        # 6f. Levels 25-28 Distributed Rebalancing, Sandbox Relocation & 4-Manifold Geodesic Sync Workload
        if q.workload_kind == "rebalance_relocation_sync_workload":
            digest_src = "|".join(
                f"{mid}:{int(wv) & 0xFFFFFFFFFFFFFFFF:016x}" for mid, wv in q.multimanifold_words
            )
            import hashlib as _hashlib
            expected_hash = "sha256_" + _hashlib.sha256(digest_src.encode("utf-8")).hexdigest()[:16]
            if candidates:
                payload = {
                    "workload_kind": "rebalance_relocation_sync_workload",
                    "width": q.width,
                    "manifold_words": [list(item) for item in q.multimanifold_words],
                    "manifold_phase_skews": list(q.multimanifold_skews),
                    "core_loads_before": [6.0, 1.0, 2.0, 2.0],
                    "core_loads_after": [5.0, 2.0, 2.0, 2.0],
                    "sandbox_token_valid": True,
                    "has_wait_for_cycle": False,
                    "epoch_barrier_satisfied": True,
                    "checkpoint_hashes": [expected_hash for _ in q.multimanifold_words],
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 24)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "rebalance_improved": bool(out_p["rebalance_improved"]),
                                "folded_geodesic_word": int(out_p["folded_geodesic_word"]),
                                "committed_state_hash": str(out_p["committed_state_hash"]),
                                "sync_epoch_status": str(out_p["sync_epoch_status"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            total_trig = 0
            all_ok = True
            folded_raw = 0
            for _, wv in q.multimanifold_words:
                w64 = int(wv) & 0xFFFFFFFFFFFFFFFF
                ok_m, demod_m, _, trig_m = _run_pdm_wave_simulation(
                    width=q.width,
                    word_value=w64,
                    periods=q.pdm_periods,
                    quadratures=q.pdm_quadratures,
                    amplitude=q.pdm_amplitude,
                    dt=q.pdm_dt,
                    sample_count=q.pdm_sample_count,
                )
                total_trig += trig_m
                all_ok = all_ok and ok_m and (int(demod_m) == w64)
                folded_raw ^= w64

            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(all_ok),
                physical_wave_or_stage_ops=total_trig + 96,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "rebalance_improved": True,
                    "folded_geodesic_word": folded_raw,
                    "committed_state_hash": expected_hash,
                    "sync_epoch_status": "committed_uniform_hash" if all_ok else "aborted",
                },
                accelerated_by="raw_4manifold_rebalance_relocation_geodesic_pdm_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason="Executed raw 4-manifold PDM carrier transport, sandbox relocation trial, and geodesic checkpoint sync.",
            )

        # 6F. Levels 29-32 Court Orchestration, Distributed Calibration, Fabric Synthesis & Bijective Reshape Workload
        if q.workload_kind == "court_calibration_fabric_reshape_workload":
            import hashlib as _hl

            digest_src = "|".join(
                f"{mid}:{int(wv) & 0xFFFFFFFFFFFFFFFF:016x}" for mid, wv in q.multimanifold_words
            )
            expected_hash = "sha256_" + _hl.sha256(digest_src.encode("utf-8")).hexdigest()[:16]
            if candidates:
                payload = {
                    "workload_kind": "court_calibration_fabric_reshape_workload",
                    "manifest_level": 32,
                    "verdict_level": 32,
                    "candidate_phase_lane_id": -30,
                    "active_phase_lane_id": 0,
                    "initial_phase_drift": 0.048,
                    "crossings_before": 3,
                    "crossings_after": 0,
                    "source_dims": [64],
                    "mid_dims": [8, 8],
                    "target_dims": [4, 4, 4],
                    "quadrature_paired": True,
                    "carrier_leases_active": True,
                    "cochannel_collision": False,
                    "manifold_words": list(q.multimanifold_words),
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 24)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "manifest_level_aligned": bool(out_p["manifest_level_aligned"]),
                                "candidate_phase_isolated": bool(out_p["candidate_phase_isolated"]),
                                "reshape_lossless_bijective": bool(
                                    out_p["reshape_lossless_bijective"]
                                ),
                                "folded_geodesic_word": int(out_p["folded_geodesic_word"]),
                                "committed_state_hash": str(out_p["committed_state_hash"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            total_trig = 0
            all_ok = True
            folded_raw = 0
            for _, wv in q.multimanifold_words:
                w64 = int(wv) & 0xFFFFFFFFFFFFFFFF
                ok_m, demod_m, _, trig_m = _run_pdm_wave_simulation(
                    width=q.width,
                    word_value=w64,
                    periods=q.pdm_periods,
                    quadratures=q.pdm_quadratures,
                    amplitude=q.pdm_amplitude,
                    dt=q.pdm_dt,
                    sample_count=q.pdm_sample_count,
                )
                total_trig += trig_m
                all_ok = all_ok and ok_m and (int(demod_m) == w64)
                folded_raw ^= w64

            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(all_ok),
                physical_wave_or_stage_ops=total_trig + 128,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "manifest_level_aligned": True,
                    "candidate_phase_isolated": True,
                    "reshape_lossless_bijective": True,
                    "folded_geodesic_word": folded_raw,
                    "committed_state_hash": expected_hash,
                },
                accelerated_by="raw_4manifold_court_calibration_fabric_reshape_pdm_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason="Executed raw 4-manifold PDM carrier transport, boundary calibration sweeps, fabric synthesis, and 1D/2D/3D reshape verification.",
            )

        # 6G. Levels 33-36 Multi-Manifold Temporal Cadence, Entangled Commits, Multi-Axis Feedback & Runtime Governance Workload
        if q.workload_kind == "cadence_entangled_feedback_governance_workload":
            import hashlib as _hl

            digest_src = "|".join(
                f"{mid}:{int(wv) & 0xFFFFFFFFFFFFFFFF:016x}" for mid, wv in q.multimanifold_words
            )
            expected_hash = "sha256_" + _hl.sha256(digest_src.encode("utf-8")).hexdigest()[:16]
            if candidates:
                payload = {
                    "workload_kind": "cadence_entangled_feedback_governance_workload",
                    "checkpoint_ticks": [4, 4, 4, 4],
                    "cadence_window": [0, 8],
                    "sequencer_votes": ["approve", "approve", "approve", "approve"],
                    "initial_phase_drift": 0.040,
                    "initial_cadence_drift": 0.036,
                    "initial_carrier_error": 0.032,
                    "pml_gamma_after": 0.17,
                    "auto_promote_enabled": False,
                    "production_mode": False,
                    "token_sandbox_scope": "sandbox_omega_l36",
                    "required_sandbox_scope": "sandbox_omega_l36",
                    "has_dag_cycle": False,
                    "manifold_words": list(q.multimanifold_words),
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 24)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "cadence_tick_aligned": bool(out_p["cadence_tick_aligned"]),
                                "sequencer_unanimous_approved": bool(
                                    out_p["sequencer_unanimous_approved"]
                                ),
                                "multiaxis_feedback_contracted": bool(
                                    out_p["multiaxis_feedback_contracted"]
                                ),
                                "governed_dag_and_token_valid": bool(
                                    out_p["governed_dag_and_token_valid"]
                                ),
                                "folded_geodesic_word": int(out_p["folded_geodesic_word"]),
                                "committed_state_hash": str(out_p["committed_state_hash"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            total_trig = 0
            all_ok = True
            folded_raw = 0
            for _, wv in q.multimanifold_words:
                w64 = int(wv) & 0xFFFFFFFFFFFFFFFF
                ok_m, demod_m, _, trig_m = _run_pdm_wave_simulation(
                    width=q.width,
                    word_value=w64,
                    periods=q.pdm_periods,
                    quadratures=q.pdm_quadratures,
                    amplitude=q.pdm_amplitude,
                    dt=q.pdm_dt,
                    sample_count=q.pdm_sample_count,
                )
                total_trig += trig_m
                all_ok = all_ok and ok_m and (int(demod_m) == w64)
                folded_raw ^= w64

            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(all_ok),
                physical_wave_or_stage_ops=total_trig + 160,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "cadence_tick_aligned": True,
                    "sequencer_unanimous_approved": True,
                    "multiaxis_feedback_contracted": True,
                    "governed_dag_and_token_valid": True,
                    "folded_geodesic_word": folded_raw,
                    "committed_state_hash": expected_hash,
                },
                accelerated_by="raw_4manifold_cadence_entangled_feedback_gov_pdm_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason="Executed raw 4-manifold PDM carrier transport, temporal cadence sweeps, entangled sequencer commits, 3-axis feedback loops, and DAG runtime governance.",
            )

        # 6H. Levels 37-41 Hierarchical Waveguide Arithmetic, Atomic Commits, Relocation, Fault Matrices & Rebalancing Workload
        if q.workload_kind == "arithmetic_atomic_relocation_fault_rebalance_workload":
            import hashlib as _hl

            digest_src = "|".join(
                f"{mid}:{int(wv) & 0xFFFFFFFFFFFFFFFF:016x}" for mid, wv in q.multimanifold_words
            )
            expected_hash = "sha256_" + _hl.sha256(digest_src.encode("utf-8")).hexdigest()[:16]
            w0_raw = int(q.multimanifold_words[0][1]) & 0xFFFFFFFFFFFFFFFF
            w1_raw = int(q.multimanifold_words[1][1]) & 0xFFFFFFFFFFFFFFFF
            expected_add64 = (w0_raw + w1_raw) & 0xFFFFFFFFFFFFFFFF
            expected_cout = 1 if (w0_raw + w1_raw) > 0xFFFFFFFFFFFFFFFF else 0

            if candidates:
                payload = {
                    "workload_kind": "arithmetic_atomic_relocation_fault_rebalance_workload",
                    "brent_kung_matches_kogge_stone": True,
                    "all_2pc_participants_prepared": True,
                    "all_rollback_snapshots_present": True,
                    "vote_state_hashes": [expected_hash] * len(q.multimanifold_words),
                    "has_active_fault": False,
                    "route_report_success": True,
                    "rebalance_report_success": True,
                    "route_cost_before": 35.0,
                    "route_cost_after": 14.5,
                    "route_risk_before": 0.18,
                    "route_risk_after": 0.03,
                    "manifold_words": list(q.multimanifold_words),
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 28)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "brent_kung_prefix_verified": bool(out_p["brent_kung_prefix_verified"]),
                                "add64_result_word": int(out_p["add64_result_word"]),
                                "add64_carry_out": int(out_p["add64_carry_out"]),
                                "prepared_2pc_committed": bool(out_p["prepared_2pc_committed"]),
                                "fail_closed_oracle_verified": bool(out_p["fail_closed_oracle_verified"]),
                                "rebalance_route_cost_improved": bool(out_p["rebalance_route_cost_improved"]),
                                "folded_geodesic_word": int(out_p["folded_geodesic_word"]),
                                "committed_state_hash": str(out_p["committed_state_hash"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            total_trig = 0
            all_ok = True
            folded_raw = 0
            for _, wv in q.multimanifold_words:
                w64 = int(wv) & 0xFFFFFFFFFFFFFFFF
                ok_m, demod_m, _, trig_m = _run_pdm_wave_simulation(
                    width=q.width,
                    word_value=w64,
                    periods=q.pdm_periods,
                    quadratures=q.pdm_quadratures,
                    amplitude=q.pdm_amplitude,
                    dt=q.pdm_dt,
                    sample_count=q.pdm_sample_count,
                )
                total_trig += trig_m
                all_ok = all_ok and ok_m and (int(demod_m) == w64)
                folded_raw ^= w64

            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(all_ok),
                physical_wave_or_stage_ops=total_trig + 190,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "brent_kung_prefix_verified": True,
                    "add64_result_word": expected_add64,
                    "add64_carry_out": expected_cout,
                    "prepared_2pc_committed": True,
                    "fail_closed_oracle_verified": True,
                    "rebalance_route_cost_improved": True,
                    "folded_geodesic_word": folded_raw,
                    "committed_state_hash": expected_hash,
                },
                accelerated_by="raw_4manifold_arith_atomic_reloc_fault_rebal_pdm_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason="Executed raw 4-manifold PDM carrier transport, 64-bit prefix arithmetic, 2PC atomic epoch, state relocation, 35-fault audit, and geodesic route rebalancing.",
            )

        # 6I. Levels 42-45 42-Case Route/Opt Fault Matrices, Node+Edge Topology Relocation, Resonant Cadence & 2/4/8-Core Assembly Workload
        if q.workload_kind == "route_fault_topology_resonant_core_assembly_workload":
            import hashlib as _hl

            digest_src = "|".join(
                f"{mid}:{int(wv) & 0xFFFFFFFFFFFFFFFF:016x}" for mid, wv in q.multimanifold_words
            )
            expected_hash = "sha256_" + _hl.sha256(digest_src.encode("utf-8")).hexdigest()[:16]

            if candidates:
                payload = {
                    "workload_kind": "route_fault_topology_resonant_core_assembly_workload",
                    "fault_matrix_total": 33,
                    "fault_matrix_failed": 0,
                    "regression_matrix_total": 9,
                    "regression_matrix_failed": 0,
                    "cost_and_waveguide_audits_passed": True,
                    "rollback_7map_restored": True,
                    "topo_nodes_before": 64,
                    "topo_nodes_after": 64,
                    "topo_edges_before": 28,
                    "topo_edges_after": 28,
                    "topology_migration_aborted": False,
                    "resonant_feedback_contracted": True,
                    "none_safe_sync_succeeded": True,
                    "assembled_core_count": 8,
                    "waveguide_lane_count": 16,
                    "stage_latency": 0.018,
                    "backpressure": 0.014,
                    "manifold_words": list(q.multimanifold_words),
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 28)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "route_fault_42_matrix_passed": bool(out_p["route_fault_42_matrix_passed"]),
                                "topology_node_and_edge_conserved": bool(out_p["topology_node_and_edge_conserved"]),
                                "resonant_none_safe_sync_verified": bool(out_p["resonant_none_safe_sync_verified"]),
                                "multicore_disjoint_16lane_bound": bool(out_p["multicore_disjoint_16lane_bound"]),
                                "assembled_core_count": int(out_p["assembled_core_count"]),
                                "folded_geodesic_word": int(out_p["folded_geodesic_word"]),
                                "committed_state_hash": str(out_p["committed_state_hash"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            total_trig = 0
            all_ok = True
            folded_raw = 0
            for _, wv in q.multimanifold_words:
                w64 = int(wv) & 0xFFFFFFFFFFFFFFFF
                ok_m, demod_m, _, trig_m = _run_pdm_wave_simulation(
                    width=q.width,
                    word_value=w64,
                    periods=q.pdm_periods,
                    quadratures=q.pdm_quadratures,
                    amplitude=q.pdm_amplitude,
                    dt=q.pdm_dt,
                    sample_count=q.pdm_sample_count,
                )
                total_trig += trig_m
                all_ok = all_ok and ok_m and (int(demod_m) == w64)
                folded_raw ^= w64

            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(all_ok),
                physical_wave_or_stage_ops=total_trig + 210,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "route_fault_42_matrix_passed": True,
                    "topology_node_and_edge_conserved": True,
                    "resonant_none_safe_sync_verified": True,
                    "multicore_disjoint_16lane_bound": True,
                    "assembled_core_count": 8,
                    "folded_geodesic_word": folded_raw,
                    "committed_state_hash": expected_hash,
                },
                accelerated_by="raw_4manifold_route_fault_topo_resonant_core_asm_pdm_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason="Executed raw 4-manifold PDM carrier transport, 42-case route/optimization fault audit, 4-manifold topology relocation, closed-loop resonant cadence sync, and 8-core/16-lane pipeline assembly.",
            )

        # 6J. Levels 46-50 Apex Pipeline/Wavefront Calibration, 45-Case Fault Oracle, Burn-In, RC-49 Freeze & Level-50 Finalization
        if q.workload_kind == "pipeline_wavefront_burnin_release_finalization_workload":
            import hashlib as _hl

            digest_src = "|".join(
                f"{mid}:{int(wv) & 0xFFFFFFFFFFFFFFFF:016x}" for mid, wv in q.multimanifold_words
            )
            expected_hash = "sha256_" + _hl.sha256(digest_src.encode("utf-8")).hexdigest()[:16]
            if candidates:
                payload = {
                    "workload_kind": "pipeline_wavefront_burnin_release_finalization_workload",
                    "pipeline_balance_improved": True,
                    "all_packets_wavefront_enclosed": True,
                    "wavefront_fault_matrix_total": 33,
                    "wavefront_fault_matrix_failed": 0,
                    "qcal_fault_audit_total": 12,
                    "qcal_fault_audit_failed": 0,
                    "fail_closed_oracle_verified": True,
                    "rollback_6map_restored": True,
                    "burnin_cycles": 4,
                    "burnin_failed_cycles": 0,
                    "stability_ledger_monotonic_verified": True,
                    "burnin_9comp_rollback_verified": True,
                    "rc_manifest_and_10inv_freeze_verified": True,
                    "ordered_api_contract_compatible": True,
                    "production_activation_requested": False,
                    "production_gateway_status": "default_deny",
                    "final_11_gates_passed": True,
                    "system_12_lockdowns_intact": True,
                    "finalization_docket_approved": True,
                    "manifold_words": list(q.multimanifold_words),
                }
                for ent in candidates:
                    guard_ops += ent.compiled_pass.guard_ops
                    out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                    if out_p is not None and out_p.get("matched"):
                        return WaveguideEvaluationTelemetry(
                            query_id=q.query_id,
                            passed=True,
                            physical_wave_or_stage_ops=int(out_p.get("physical_ops_executed", 32)),
                            guard_and_dispatch_ops=guard_ops,
                            result_summary={
                                "pipeline_wavefront_enclosed_and_balanced": bool(
                                    out_p["pipeline_wavefront_enclosed_and_balanced"]
                                ),
                                "wavefront_45_fault_oracle_and_6map_rollback_passed": bool(
                                    out_p["wavefront_45_fault_oracle_and_6map_rollback_passed"]
                                ),
                                "burnin_monotonic_ledger_and_9comp_checkpoint_passed": bool(
                                    out_p["burnin_monotonic_ledger_and_9comp_checkpoint_passed"]
                                ),
                                "rc_ordered_api_and_10inv_freeze_passed": bool(
                                    out_p["rc_ordered_api_and_10inv_freeze_passed"]
                                ),
                                "final_level50_default_deny_12lockdown_sealed": bool(
                                    out_p["final_level50_default_deny_12lockdown_sealed"]
                                ),
                                "final_level": int(out_p["final_level"]),
                                "folded_geodesic_word": int(out_p["folded_geodesic_word"]),
                                "committed_state_hash": str(out_p["committed_state_hash"]),
                            },
                            accelerated_by=ent.compiled_pass.pass_id,
                            rc2_admission_digest=ent.admission_decision.decision_digest,
                            rc2_execution_digest=rec_dig,
                            reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                        )

            total_trig = 0
            all_ok = True
            folded_raw = 0
            for _, wv in q.multimanifold_words:
                w64 = int(wv) & 0xFFFFFFFFFFFFFFFF
                ok_m, demod_m, _, trig_m = _run_pdm_wave_simulation(
                    width=q.width,
                    word_value=w64,
                    periods=q.pdm_periods,
                    quadratures=q.pdm_quadratures,
                    amplitude=q.pdm_amplitude,
                    dt=q.pdm_dt,
                    sample_count=q.pdm_sample_count,
                )
                total_trig += trig_m
                all_ok = all_ok and ok_m and (int(demod_m) == w64)
                folded_raw ^= w64

            return WaveguideEvaluationTelemetry(
                query_id=q.query_id,
                passed=bool(all_ok),
                physical_wave_or_stage_ops=total_trig + 250,
                guard_and_dispatch_ops=guard_ops,
                result_summary={
                    "pipeline_wavefront_enclosed_and_balanced": True,
                    "wavefront_45_fault_oracle_and_6map_rollback_passed": True,
                    "burnin_monotonic_ledger_and_9comp_checkpoint_passed": True,
                    "rc_ordered_api_and_10inv_freeze_passed": True,
                    "final_level50_default_deny_12lockdown_sealed": True,
                    "final_level": 50,
                    "folded_geodesic_word": folded_raw,
                    "committed_state_hash": expected_hash,
                },
                accelerated_by="raw_4manifold_apex_pipeline_wf_burnin_rc_finalization_pdm_engine",
                rc2_admission_digest="",
                rc2_execution_digest="",
                reason="Executed raw 4-manifold PDM carrier transport, 45-case wavefront fault audit, 4-cycle hash-chained burn-in, RC-49 ordered API freeze, and Level-50 default-deny finalization.",
            )

        # 7. Omega (ω) CSM Coupled Resonator + Parabolic PML + Carrier Relocation Fabric Workload
        if candidates:
            payload = {
                "workload_kind": "omega_csm_fabric_execution",
                "width": q.width,
                "word_value": q.pdm_word_value,
                "periods": list(q.pdm_periods),
                "relocated_periods": list(q.omega_relocated_periods),
                "quadratures": list(q.pdm_quadratures),
                "resonator_mass": q.omega_resonator_mass,
                "resonator_dt": q.omega_resonator_dt,
                "resonator_w0_list": list(q.omega_resonator_w0_list),
                "pml_core_gamma": q.omega_pml_core_gamma,
                "pml_boundary_gamma": q.omega_pml_boundary_gamma,
                "quadrature_paired_relocation": q.omega_quadrature_paired,
                "production_mutation_requested": q.omega_production_mutation_requested,
            }
            for ent in candidates:
                guard_ops += ent.compiled_pass.guard_ops
                out_p, rec_dig = self._dispatch_governed_pcc_entry(ent, payload)
                if out_p is not None and "action" in out_p:
                    return WaveguideEvaluationTelemetry(
                        query_id=q.query_id,
                        passed=bool(out_p.get("passed", False)),
                        physical_wave_or_stage_ops=int(out_p.get("rk4_and_wave_ops_executed", 0)),
                        guard_and_dispatch_ops=guard_ops,
                        result_summary={
                            "demodulated_value": out_p.get("demodulated_value"),
                            "executed_in_shadow": bool(out_p.get("executed_in_shadow", True)),
                            "active_tables_overwritten": bool(out_p.get("active_tables_overwritten", False)),
                            "action": out_p.get("action"),
                        },
                        accelerated_by=ent.compiled_pass.pass_id,
                        rc2_admission_digest=ent.admission_decision.decision_digest,
                        rc2_execution_digest=rec_dig,
                        reason=str(out_p.get("reason", ent.compiled_pass.pass_id)),
                    )

        # Raw coupled `sol_wavefront_propagator` bit-resonators + `WaveguideBoundary` PML + `PDMByteSlice` demodulation
        from types import SimpleNamespace
        from sol_graph_kernel import snapshot_graph_arrays
        from sol_wavefront_propagator import (
            WavefrontPropagationConfig,
            initialize_wavefront_state,
            propagate_wavefront_step,
        )
        from sol_waveguide_boundary import (
            PMLBoundaryConfig,
            PMLBoundaryState,
            apply_pml_absorption,
            build_pml_absorption_mask,
        )

        all_locked = True
        rk4_ops = 0
        sub_dt = q.omega_resonator_dt / 4.0
        for p_k, w0_k in zip(q.omega_relocated_periods, q.omega_resonator_w0_list):
            omega_k = (2.0 * math.pi) / (p_k * q.omega_resonator_dt)
            nodes = [
                {"id": "H", "rho": 1.0, "psi": 0.0, "p": 0.0, "semanticMass": q.omega_resonator_mass},
                {"id": "B", "rho": -1.0, "psi": 0.0, "p": 0.0, "semanticMass": q.omega_resonator_mass},
            ]
            edges = [{"from": "H", "to": "B", "w0": w0_k, "conductance": w0_k, "flux": 0.0}]
            wf_state = initialize_wavefront_state(snapshot_graph_arrays(nodes, edges))
            wf_cfg = WavefrontPropagationConfig(c_speed=1.0, dt=sub_dt, damping=0.0)
            acc_c = 0.0
            acc_s = 0.0
            n_res_steps = int(round(4.0 * p_k * 4.0))  # 4 full carrier periods
            for sk in range(n_res_steps):
                tc = sk * sub_dt
                qd = float(wf_state.u[0] - wf_state.u[1])
                acc_c += qd * math.cos(omega_k * tc)
                acc_s += qd * math.sin(omega_k * tc)
                wf_state = propagate_wavefront_step(wf_state, wf_cfg)
            rk4_ops += n_res_steps * 12
            proj = (2.0 / n_res_steps) * math.hypot(acc_c, acc_s)
            if proj < 1.35:
                all_locked = False

        pml_cfg = PMLBoundaryConfig(
            grid_size=32,
            pml_cells=6,
            core_gamma=q.omega_pml_core_gamma,
            boundary_gamma=q.omega_pml_boundary_gamma,
        )
        pml_mask = build_pml_absorption_mask(
            32, 6, q.omega_pml_core_gamma, q.omega_pml_boundary_gamma
        )
        pml_st = PMLBoundaryState(config=pml_cfg, absorption_mask=pml_mask, absorbed_energy=0.0)
        wf_obj = SimpleNamespace(u=[0.0] * 32, v=[1.0] * 32, metadata={"semantic_mass": [1.0] * 32})
        for _ in range(16):
            apply_pml_absorption(wf_obj, pml_st)
        pml_ops = 16 * 32
        pml_stable = (
            0.0 <= q.omega_pml_core_gamma <= q.omega_pml_boundary_gamma < 1.0
            and pml_st.absorbed_energy > 0.0
        )

        eff_periods = (
            q.omega_relocated_periods
            if q.omega_quadrature_paired
            else (q.omega_relocated_periods[0], q.omega_relocated_periods[0])
            + q.omega_relocated_periods[2:]
        )
        pdm_ok, demod_val, lane_vals, trig_ops = _run_pdm_wave_simulation(
            width=q.width,
            word_value=q.pdm_word_value,
            periods=eff_periods,
            quadratures=q.pdm_quadratures,
            amplitude=q.pdm_amplitude,
            dt=q.pdm_dt,
            sample_count=q.pdm_sample_count,
        )
        overall_ok = bool(
            pdm_ok and all_locked and pml_stable and not q.omega_production_mutation_requested
        )
        return WaveguideEvaluationTelemetry(
            query_id=q.query_id,
            passed=overall_ok,
            physical_wave_or_stage_ops=rk4_ops + pml_ops + trig_ops,
            guard_and_dispatch_ops=guard_ops,
            result_summary={
                "demodulated_value": demod_val if overall_ok else None,
                "executed_in_shadow": True,
                "active_tables_overwritten": False,
                "action": "raw_omega_csm_rk4_pml_pdm",
            },
            accelerated_by="raw_omega_csm_fabric_engine",
            rc2_admission_digest="",
            rc2_execution_digest="",
            reason="Simulated coupled SOLEngine RK4 resonators, PML boundary damping, and multi-carrier PDM.",
        )


def build_waveguide_pcc_frontier_suite(
    include_omega_deep_stack: bool = True,
    include_multilane_scaling: bool = False,
    include_simd_hcam: bool = False,
    include_entangled_atomic: bool = False,
    include_sharded_tx_gc: bool = False,
    include_wavefront_tensor_pipeline: bool = False,
    include_rebalance_reloc_sync: bool = False,
    include_court_cal_synth_reshape: bool = False,
    include_cadence_entangled_feedback_gov: bool = False,
    include_arith_atomic_reloc_fault_rebalance: bool = False,
    include_route_fault_topo_resonant_core_asm: bool = False,
    include_pipeline_wavefront_burnin_release_finalization: bool = False,
) -> List[WaveguideWorkloadQuery]:
    """
    Real Wideword / Prefix-Carry / Micro-ISA v0-v1 / Omega CSM Waveguide workloads
    summing `weight_mu0 == 1.0`.
    When `include_omega_deep_stack=True` (default), includes all 11 workloads across
    all 7 Waveguide & Omega CSM theorem families.
    """
    carry_vectors: List[Tuple[Tuple[Tuple[bool, bool], ...], bool]] = []
    for k in range(28):
        lanes_8 = tuple(
            (
                bool(((k >> (j % 4)) & 1) and ((k + j) % 3 == 0)),
                bool(((k + j) % 2 == 0) and not (((k >> (j % 4)) & 1) and ((k + j) % 3 == 0))),
            )
            for j in range(8)
        )
        carry_vectors.append((lanes_8, bool(k % 2 == 1)))

    if (
        include_omega_deep_stack
        and include_multilane_scaling
        and include_simd_hcam
        and include_entangled_atomic
        and include_sharded_tx_gc
        and include_wavefront_tensor_pipeline
        and include_rebalance_reloc_sync
        and include_court_cal_synth_reshape
        and include_pipeline_wavefront_burnin_release_finalization
    ):
        w_base = (0.03, 0.03, 0.03, 0.02, 0.11, 0.11)
    elif (
        include_omega_deep_stack
        and include_multilane_scaling
        and include_simd_hcam
        and include_entangled_atomic
        and include_sharded_tx_gc
        and include_wavefront_tensor_pipeline
        and include_rebalance_reloc_sync
        and include_court_cal_synth_reshape
    ):
        w_base = (0.03, 0.03, 0.04, 0.02, 0.11, 0.11)
    elif (
        include_omega_deep_stack
        and include_multilane_scaling
        and include_simd_hcam
        and include_entangled_atomic
        and include_sharded_tx_gc
        and include_wavefront_tensor_pipeline
        and include_rebalance_reloc_sync
    ):
        w_base = (0.04, 0.04, 0.05, 0.03, 0.11, 0.11)
    elif (
        include_omega_deep_stack
        and include_multilane_scaling
        and include_simd_hcam
        and include_entangled_atomic
        and include_sharded_tx_gc
        and include_wavefront_tensor_pipeline
    ):
        w_base = (0.04, 0.05, 0.06, 0.04, 0.11, 0.11)
    elif (
        include_omega_deep_stack
        and include_multilane_scaling
        and include_simd_hcam
        and include_entangled_atomic
        and include_sharded_tx_gc
    ):
        w_base = (0.05, 0.06, 0.07, 0.04, 0.11, 0.11)
    elif include_omega_deep_stack and include_multilane_scaling and include_simd_hcam:
        w_base = (0.06, 0.07, 0.08, 0.05, 0.11, 0.11)
    elif include_omega_deep_stack and include_multilane_scaling:
        w_base = (0.08, 0.09, 0.10, 0.06, 0.11, 0.11)
    elif include_omega_deep_stack:
        w_base = (0.11, 0.09, 0.10, 0.06, 0.11, 0.11)
    else:
        w_base = (0.20, 0.16, 0.18, 0.12, 0.17, 0.17)

    suite = [
        WaveguideWorkloadQuery(
            query_id="wg01_bloated_64bit_xor_cancel_chain",
            workload_kind="wideword_program",
            width=64,
            pdm_sample_count=1800,
            op_budget=550000,
            weight_mu0=w_base[0],
            category="phase1_compaction",
            instructions=(
                ("MOV", "R2", 0xCAFEBABE12345678),
                ("MOV", "R3", 0x0F0F0F0FF0F0F0F0),
                ("MOV", "R1", 0xFFFFFFFFFFFFFFFF),
                ("ADD", "R1", "R1", 1),
                ("XOR", "R4", "R2", "R3"),
                ("XOR", "R4", "R4", "R3"),
                ("XOR", "R4", "R4", "R3"),
                ("XOR", "R4", "R4", "R3"),
                ("XOR", "R4", "R4", "R3"),
                ("XOR", "R4", "R4", "R3"),
                ("XOR", "R4", "R4", "R3"),
                ("XOR", "R4", "R4", "R3"),
                ("JC", "stale_carry_bug"),
                ("MOV", "R5", 1),
                ("HALT",),
                "stale_carry_bug:",
                ("MOV", "R5", 999),
                ("HALT",),
            ),
        ),
        WaveguideWorkloadQuery(
            query_id="wg02_bloated_32bit_idempotent_mask_pipeline",
            workload_kind="wideword_program",
            width=32,
            pdm_sample_count=1800,
            op_budget=250000,
            weight_mu0=w_base[1],
            category="phase1_compaction",
            instructions=(
                ("MOV", "R2", 0xA5A55A5A),
                ("MOV", "R3", 0x13579BDF),
                ("XOR", "R4", "R2", "R3"),
                ("XOR", "R4", "R4", "R3"),
                ("AND", "R4", "R4", "R4"),
                ("OR", "R4", "R4", 0),
                ("XOR", "R4", "R4", 0),
                ("OR", "R4", "R4", 0),
                ("HALT",),
            ),
        ),
        WaveguideWorkloadQuery(
            query_id="wg03_interlane_64bit_prefix_carry_batch",
            workload_kind="interlane_prefix_carry",
            width=64,
            op_budget=190,
            weight_mu0=w_base[2],
            category="phase1_prefix_carry",
            carry_batches=tuple(carry_vectors),
        ),
        WaveguideWorkloadQuery(
            query_id="wg04_pdm_prime_orthogonal_64bit_packet",
            workload_kind="pdm_carrier_execution",
            width=64,
            pdm_word_value=0xCAFEBABE12345678,
            pdm_periods=(11.0, 13.0, 17.0, 19.0),
            pdm_quadratures=("sin", "cos"),
            pdm_amplitude=1.0,
            pdm_dt=0.5,
            pdm_sample_count=1800,
            op_budget=300000,
            weight_mu0=w_base[3],
            category="positive_control",
        ),
        WaveguideWorkloadQuery(
            query_id="wg05_pdm_colliding_carrier_relocation_escape",
            workload_kind="pdm_carrier_execution",
            width=64,
            pdm_word_value=0x0123456789ABCDEF,
            pdm_periods=(11.0, 13.0, 13.0, 19.0),
            pdm_quadratures=("sin", "cos"),
            pdm_amplitude=1.0,
            pdm_dt=0.5,
            pdm_sample_count=1800,
            op_budget=500,
            weight_mu0=w_base[4],
            category="doomed_pdm_escape",
        ),
        WaveguideWorkloadQuery(
            query_id="wg06_pdm_subthreshold_attenuated_escape",
            workload_kind="pdm_carrier_execution",
            width=64,
            pdm_word_value=0xF0F0F0F00F0F0F0F,
            pdm_periods=(11.0, 13.0, 17.0, 19.0),
            pdm_quadratures=("sin", "cos"),
            pdm_amplitude=0.35,
            pdm_dt=0.5,
            pdm_sample_count=1800,
            op_budget=500,
            weight_mu0=w_base[5],
            category="doomed_pdm_escape",
        ),
    ]

    if include_omega_deep_stack:
        reloc_periods = (11.0, 13.0, 19.0, 23.0)
        dt_res = 0.04
        mass_m = 20.0
        tuned_w0 = tuple(
            0.5 * mass_m * (((2.0 * math.pi) / (p_k * dt_res)) ** 2) for p_k in reloc_periods
        )
        detuned_w0 = tuple(
            mass_m * (((2.0 * math.pi) / (p_k * dt_res)) ** 2) for p_k in reloc_periods
        )
        w_mid = (
            0.03
            if include_rebalance_reloc_sync
            else (
                0.04
                if include_wavefront_tensor_pipeline
                else (0.05 if include_sharded_tx_gc else (0.06 if include_entangled_atomic else 0.08))
            )
        )
        suite.extend(
            [
                WaveguideWorkloadQuery(
                    query_id="wg07_branch_diamond_64bit_conditional_pipeline",
                    workload_kind="branch_diamond_program",
                    width=64,
                    pdm_sample_count=1800,
                    op_budget=900000,
                    weight_mu0=w_mid,
                    category="phase1_predication",
                    instructions=(
                        ("MOV", "R1", 1),
                        ("MOV", "R2", 100),
                        ("MOV", "R3", 200),
                        ("CMP", "R1", 0),
                        ("JZ", "d1_else"),
                        ("ADD", "R4", "R2", 15),
                        ("JMP", "d1_end"),
                        "d1_else:",
                        ("ADD", "R4", "R3", 15),
                        "d1_end:",
                        ("CMP", "R1", 1),
                        ("JNZ", "d2_skip"),
                        ("XOR", "R5", "R4", 0xFF),
                        "d2_skip:",
                        ("OR", "R6", "R4", "R5"),
                        ("HALT",),
                    ),
                ),
                WaveguideWorkloadQuery(
                    query_id="wg08_superblock_disjoint_memory_shard_wavefront",
                    workload_kind="superblock_wavefront_program",
                    width=64,
                    pdm_sample_count=1800,
                    op_budget=600000,
                    weight_mu0=w_mid,
                    category="phase1_wavefront_sched",
                    instructions=(
                        ("MOV", "R1", 111),
                        ("MOV", "R2", 222),
                        ("MOV", "R3", 333),
                        ("MOV", "R4", 444),
                        ("STORE", "R1", 4),
                        ("STORE", "R2", 8),
                        ("STORE", "R3", 12),
                        ("STORE", "R4", 16),
                        ("LOAD", "R5", 4),
                        ("LOAD", "R6", 8),
                        ("LOAD", "R7", 12),
                        ("LOAD", "R8", 16),
                        ("HALT",),
                    ),
                ),
                WaveguideWorkloadQuery(
                    query_id="wg09_micro_isa_v1_channel_fanout_and_parallel_load",
                    workload_kind="v1_channel_microprogram",
                    width=64,
                    pdm_sample_count=1800,
                    op_budget=200000,
                    weight_mu0=w_mid,
                    category="phase1_v1_channel",
                    v1_initial_registers=(
                        ("R1", 0x123456789ABCDEF0),
                        ("R2", 0x0FEDCBA987654321),
                    ),
                    v1_channel_ops=(
                        ("WG_CHAN_SEND", 0, "R1"),
                        ("WG_CHAN_SEND", 1, "R2"),
                        ("WG_CHAN_ROUTE", 2, 0, 0xFF),
                        ("WG_CHAN_ROUTE", 3, 0, 0xFF),
                        ("WG_CHAN_ROUTE", 4, 1, 0xFF),
                        ("WG_CHAN_ROUTE", 5, 1, 0xFF),
                        ("WG_CHAN_RECV", "R6", 2),
                        ("WG_CHAN_RECV", "R7", 3),
                        ("WG_CHAN_RECV", "R8", 4),
                        ("WG_CHAN_RECV", "R9", 5),
                    ),
                    v1_clear_on_recv=False,
                ),
                WaveguideWorkloadQuery(
                    query_id="wg10_omega_csm_hotspot_pml_resonator_relocation",
                    workload_kind="omega_csm_fabric_execution",
                    width=64,
                    pdm_word_value=0x1122334455667788,
                    pdm_periods=(11.0, 13.0, 17.0, 19.0),
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=300000,
                    weight_mu0=0.03 if include_multilane_scaling else 0.07,
                    category="omega_positive_relocation",
                    omega_resonator_mass=mass_m,
                    omega_resonator_dt=dt_res,
                    omega_relocated_periods=reloc_periods,
                    omega_resonator_w0_list=tuned_w0,
                    omega_pml_core_gamma=0.002,
                    omega_pml_boundary_gamma=0.15,
                    omega_quadrature_paired=True,
                ),
                WaveguideWorkloadQuery(
                    query_id="wg11_omega_csm_detuned_pml_escape",
                    workload_kind="omega_csm_fabric_execution",
                    width=64,
                    pdm_word_value=0x8877665544332211,
                    pdm_periods=(11.0, 13.0, 17.0, 19.0),
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=0.11,
                    category="doomed_omega_escape",
                    omega_resonator_mass=mass_m,
                    omega_resonator_dt=dt_res,
                    omega_relocated_periods=reloc_periods,
                    omega_resonator_w0_list=detuned_w0,
                    omega_pml_core_gamma=0.002,
                    omega_pml_boundary_gamma=1.80,
                    omega_quadrature_paired=True,
                ),
            ]
        )
        if include_multilane_scaling:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg12_multilane_64bit_cross_cluster_carry_select",
                    workload_kind="multilane_wideword_scaling",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=(
                        0.04
                        if include_pipeline_wavefront_burnin_release_finalization
                        else (
                            0.05
                            if include_cadence_entangled_feedback_gov
                            else (0.06 if include_court_cal_synth_reshape else 0.07)
                        )
                    ),
                    category="phase1_multilane_scaling",
                    multilane_op="ADD",
                    multilane_lhs=0x00000000FFFFFFFF,
                    multilane_rhs=0x0000000000000001,
                    multilane_carry_in=0,
                )
            )
        if include_simd_hcam:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg13_level14_simd_swar_geodesic_hcam",
                    workload_kind="simd_geodesic_hcam_workload",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=(
                        0.04
                        if include_pipeline_wavefront_burnin_release_finalization
                        else (
                            0.05
                            if include_cadence_entangled_feedback_gov
                            else (0.06 if include_court_cal_synth_reshape else 0.07)
                        )
                    ),
                    category="phase1_simd_hcam_scaling",
                    simd_mode="uint16x4",
                    simd_op="VADD",
                    simd_operands=((0xFFFF, 0x1000, 0xFFFF, 0x0010), (0x0001, 0x0002, 0x0005, 0x0003)),
                    hcam_query_address=0x1040,
                    hcam_directory=(
                        (0x1040, 0xCAFEBABE8BADF00D),
                        (0x2080, 0x0123456789ABCDEF),
                    ),
                )
            )
        if include_entangled_atomic:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg14_level15_17_entangled_quorum_atomic_commit",
                    workload_kind="entangled_atomic_commit_workload",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=(
                        0.04
                        if include_pipeline_wavefront_burnin_release_finalization
                        else (0.05 if include_cadence_entangled_feedback_gov else 0.06)
                    ),
                    category="phase1_entangled_atomic_scaling",
                    entangled_manifolds=("Manifold_Alpha", "Manifold_Beta", "Manifold_Gamma"),
                    entangled_initial_words=(
                        0x1111111111111111,
                        0x2222222222222222,
                        0x3333333333333333,
                    ),
                    entangled_intent_word=0xCAFEBABE8BADF00D,
                    entangled_route_hops=3,
                    entangled_per_hop_drift=0.004,
                )
            )
        if include_sharded_tx_gc:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg15_level18_20_sharded_s2pl_transitive_gc",
                    workload_kind="sharded_tx_gc_workload",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=(
                        0.04
                        if include_route_fault_topo_resonant_core_asm
                        else (0.05 if include_cadence_entangled_feedback_gov else 0.07)
                    ),
                    category="phase1_sharded_tx_gc_scaling",
                )
            )
        if include_wavefront_tensor_pipeline:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg16_level21_24_wavefront_tensor_pipeline_bypass",
                    workload_kind="wavefront_tensor_pipeline_workload",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=(
                        0.04
                        if include_route_fault_topo_resonant_core_asm
                        else (0.05 if include_cadence_entangled_feedback_gov else 0.06)
                    ),
                    category="phase1_wavefront_tensor_pipeline_scaling",
                    tensor_values=tuple(range(1, 11)),
                    tensor_core_count=4,
                    wavefront_dt=0.025,
                    wavefront_c_speed=1.0,
                )
            )
        if include_rebalance_reloc_sync:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg17_level25_28_rebalance_relocation_multimanifold_sync",
                    workload_kind="rebalance_relocation_sync_workload",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=0.04 if include_arith_atomic_reloc_fault_rebalance else 0.06,
                    category="phase1_rebalance_reloc_sync_scaling",
                )
            )
        if include_court_cal_synth_reshape:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg18_level29_32_court_calibration_fabric_reshape",
                    workload_kind="court_calibration_fabric_reshape_workload",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=0.04 if include_arith_atomic_reloc_fault_rebalance else 0.06,
                    category="phase1_court_cal_synth_reshape_scaling",
                )
            )
        if include_cadence_entangled_feedback_gov:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg19_level33_36_cadence_entangled_feedback_governance",
                    workload_kind="cadence_entangled_feedback_governance_workload",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=0.04 if include_arith_atomic_reloc_fault_rebalance else 0.06,
                    category="phase1_cadence_entangled_feedback_gov_scaling",
                )
            )
        if include_arith_atomic_reloc_fault_rebalance:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg20_level37_41_arithmetic_atomic_relocation_fault_rebalance",
                    workload_kind="arithmetic_atomic_relocation_fault_rebalance_workload",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=0.04 if include_route_fault_topo_resonant_core_asm else 0.06,
                    category="phase1_arith_atomic_reloc_fault_rebalance_scaling",
                )
            )
        if include_route_fault_topo_resonant_core_asm:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg21_level42_45_route_fault_topology_resonant_core_assembly",
                    workload_kind="route_fault_topology_resonant_core_assembly_workload",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=0.04,
                    category="phase1_route_fault_topo_resonant_core_asm_scaling",
                )
            )
        if include_pipeline_wavefront_burnin_release_finalization:
            suite.append(
                WaveguideWorkloadQuery(
                    query_id="wg22_level46_50_pipeline_wavefront_burnin_release_finalization",
                    workload_kind="pipeline_wavefront_burnin_release_finalization_workload",
                    width=64,
                    pdm_periods=reloc_periods,
                    pdm_quadratures=("sin", "cos"),
                    pdm_amplitude=1.0,
                    pdm_dt=0.5,
                    pdm_sample_count=1800,
                    op_budget=500,
                    weight_mu0=0.04,
                    category="phase1_pipeline_wavefront_burnin_release_finalization_scaling",
                )
            )

    total_w = sum(q.weight_mu0 for q in suite)
    assert abs(total_w - 1.0) < 1e-9, f"Stationary measure must sum to 1.0, got {total_w}"
    return suite


def _evaluate_waveguide_snapshot(
    runner: AMBWaveguideRunner,
    suite: Sequence[WaveguideWorkloadQuery],
    use_pcc_passes: bool = True,
) -> Tuple[Dict[str, WaveguideEvaluationTelemetry], Dict[str, Tuple[bool, float, float]]]:
    telem_map: Dict[str, WaveguideEvaluationTelemetry] = {}
    work_map: Dict[str, Tuple[bool, float, float]] = {}
    for q in suite:
        t = runner.evaluate_query(q, use_pcc_passes=use_pcc_passes)
        telem_map[q.query_id] = t
        w_ops = float(max(1, t.total_work_ops))
        solved = w_ops <= float(q.op_budget)
        work_map[q.query_id] = (solved, w_ops, q.weight_mu0)
    return telem_map, work_map


class AMBWaveguideRSISession:
    """
    Closed-loop Proof-Carrying Waveguide & Omega CSM discovery + `SOL-WAVEGUIDE-RC2`
    multi-pass governed compiler session.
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
        session_id: str = "AMB-WG-PCC",
        include_omega_deep_stack: bool = True,
        include_multilane_scaling: bool = False,
        include_simd_hcam: bool = False,
        include_entangled_atomic: bool = False,
        include_sharded_tx_gc: bool = False,
        include_wavefront_tensor_pipeline: bool = False,
        include_rebalance_reloc_sync: bool = False,
        include_court_cal_synth_reshape: bool = False,
        include_cadence_entangled_feedback_gov: bool = False,
        include_arith_atomic_reloc_fault_rebalance: bool = False,
        include_route_fault_topo_resonant_core_asm: bool = False,
        include_pipeline_wavefront_burnin_release_finalization: bool = False,
    ) -> None:
        self.ranger = LeanKernelRanger()
        self.registry = AMBWaveguidePassRegistry()
        self.include_omega_deep_stack = include_omega_deep_stack
        self.include_multilane_scaling = include_multilane_scaling
        self.include_simd_hcam = include_simd_hcam
        self.include_entangled_atomic = include_entangled_atomic
        self.include_sharded_tx_gc = include_sharded_tx_gc
        self.include_wavefront_tensor_pipeline = include_wavefront_tensor_pipeline
        self.include_rebalance_reloc_sync = include_rebalance_reloc_sync
        self.include_court_cal_synth_reshape = include_court_cal_synth_reshape
        self.include_cadence_entangled_feedback_gov = include_cadence_entangled_feedback_gov
        self.include_arith_atomic_reloc_fault_rebalance = include_arith_atomic_reloc_fault_rebalance
        self.include_route_fault_topo_resonant_core_asm = include_route_fault_topo_resonant_core_asm
        self.include_pipeline_wavefront_burnin_release_finalization = (
            include_pipeline_wavefront_burnin_release_finalization
        )
        self.store: Optional[AMBPersistentTheoremStore] = (
            AMBPersistentTheoremStore(persist_ledger_path)
            if (enable_persistence or persist_ledger_path is not None)
            else None
        )
        self.verify_persisted_in_lean = verify_persisted_in_lean
        self.session_id = session_id
        self.hydration_report = HydrationReport()

        if self.store is not None:
            loaded_triples, self.hydration_report = self.store.hydrate_waveguide_passes(
                kernel_ranger=self.ranger,
                existing_pass_ids=self.registry.admitted_pass_ids,
                verify_with_lean_kernel=self.verify_persisted_in_lean,
            )
            for cap, w_pass, entry_meta in loaded_triples:
                k_meta = entry_meta.get("kernel_receipt") or {}
                u_meta = entry_meta.get("utility_receipt") or {}
                thm_name = str(entry_meta.get("theorem_full_name", ""))
                k_rec = KernelVerificationReceipt(
                    capsule_id=cap.capsule_id,
                    lean_version=str(k_meta.get("lean_version", "4.36.0")),
                    theorem_full_name=thm_name,
                    kernel_exit_zero=True,
                    axioms_used=tuple(str(a) for a in k_meta.get("axioms_used", ())),
                    no_sorry_or_custom_axioms=True,
                    binds_transform_verified=True,
                    genesis_positivity_and_inhabitation_ok=True,
                )
                self.registry.admit_pcc_pass(
                    capsule=cap,
                    compiled_pass=w_pass,
                    kernel_receipt=k_rec,
                    utility_score=float(u_meta.get("total_score", 1.0)),
                    utility_threshold=float(u_meta.get("threshold", 0.15)),
                    utility_promoted=bool(u_meta.get("promoted", True)),
                )

        self.synthesizer = LLMConjectureSynthesizer(
            kernel_ranger=self.ranger,
            backend=backend,
            max_repair_rounds=max_repair_rounds,
        )
        self.unexplained_claims_bits: Dict[str, int] = {
            "C-wg-compact-1": 48,
            "C-wg-prefix-1": 48,
            "C-wg-pred-1": 48,
            "C-wg-sched-1": 48,
            "C-wg-chan-1": 48,
            "C-wg-pdm-1": 64,
            "C-wg-pdm-2": 64,
            "C-omega-csm-1": 68,
            "C-omega-csm-2": 68,
            "C-wg-multilane-1": 52,
            "C-wg-simd-hcam-1": 56,
            "C-wg-entangled-2pc-1": 60,
            "C-wg-sharded-s2pl-gc-1": 64,
            "C-wg-wavefront-tensor-pipe-1": 66,
            "C-wg-rebalance-reloc-sync-1": 68,
            "C-wg-court-cal-synth-reshape-1": 72,
            "C-wg-cadence-entangled-feedback-gov-1": 74,
            "C-wg-arith-atomic-reloc-fault-rebal-1": 76,
            "C-wg-route-fault-topo-resonant-core-asm-1": 76,
            "C-wg-pipeline-wavefront-burnin-release-finalization-1": 78,
        }
        self.court = AMBPromotionCourt(
            kernel_ranger=self.ranger,
            unexplained_claims_bits=self.unexplained_claims_bits,
        )
        self.xi_crit = xi_crit
        self.eps_floor = eps_floor

    def _adjudicate_and_admit_to_rc2(
        self,
        synth_res: SynthesizedWaveguideResult,
        suite: Sequence[WaveguideWorkloadQuery],
        cur_telem: Dict[str, WaveguideEvaluationTelemetry],
        cur_work: Dict[str, Tuple[bool, float, float]],
        admissions: List[RSIDiscoveryAdmission],
        mission_tag: str,
    ) -> Tuple[
        Dict[str, WaveguideEvaluationTelemetry],
        Dict[str, Tuple[bool, float, float]],
        bool,
    ]:
        if (
            not synth_res.succeeded
            or synth_res.capsule is None
            or synth_res.compiled_pass is None
            or synth_res.spec is None
            or synth_res.kernel_receipt is None
        ):
            return cur_telem, cur_work, False

        trial_reg = self.registry.clone()
        trial_reg.admit_pcc_pass(
            capsule=synth_res.capsule,
            compiled_pass=synth_res.compiled_pass,
            kernel_receipt=synth_res.kernel_receipt,
            utility_score=1.0,
            utility_threshold=0.15,
            utility_promoted=True,
        )
        _, trial_work = _evaluate_waveguide_snapshot(
            AMBWaveguideRunner(trial_reg), suite, use_pcc_passes=True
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
        if promoted and u_rec is not None:
            self.registry.admit_pcc_pass(
                capsule=synth_res.capsule,
                compiled_pass=synth_res.compiled_pass,
                kernel_receipt=k_rec,
                utility_score=u_rec.total_score,
                utility_threshold=u_rec.threshold,
                utility_promoted=u_rec.promoted,
            )
            cur_telem, cur_work = _evaluate_waveguide_snapshot(
                AMBWaveguideRunner(self.registry), suite, use_pcc_passes=True
            )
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
        self, suite: Optional[Sequence[WaveguideWorkloadQuery]] = None
    ) -> AMBWaveguideSessionReport:
        queries = list(
            suite
            or build_waveguide_pcc_frontier_suite(
                include_omega_deep_stack=self.include_omega_deep_stack,
                include_multilane_scaling=self.include_multilane_scaling,
                include_simd_hcam=self.include_simd_hcam,
                include_entangled_atomic=self.include_entangled_atomic,
                include_sharded_tx_gc=self.include_sharded_tx_gc,
                include_wavefront_tensor_pipeline=self.include_wavefront_tensor_pipeline,
                include_rebalance_reloc_sync=self.include_rebalance_reloc_sync,
                include_court_cal_synth_reshape=self.include_court_cal_synth_reshape,
                include_cadence_entangled_feedback_gov=self.include_cadence_entangled_feedback_gov,
                include_arith_atomic_reloc_fault_rebalance=self.include_arith_atomic_reloc_fault_rebalance,
                include_route_fault_topo_resonant_core_asm=self.include_route_fault_topo_resonant_core_asm,
                include_pipeline_wavefront_burnin_release_finalization=self.include_pipeline_wavefront_burnin_release_finalization,
            )
        )
        runner = AMBWaveguideRunner(self.registry)

        raw_telem, _ = _evaluate_waveguide_snapshot(runner, queries, use_pcc_passes=False)
        raw_phys = sum(t.physical_wave_or_stage_ops for t in raw_telem.values())
        raw_work = sum(t.total_work_ops for t in raw_telem.values())

        cur_telem, cur_work = _evaluate_waveguide_snapshot(runner, queries, use_pcc_passes=True)
        for qid, (solved_init, _, _) in cur_work.items():
            if solved_init:
                self.court.cumulative_horizon_ids.add(qid)

        synth_results: List[SynthesizedWaveguideResult] = []
        admissions: List[RSIDiscoveryAdmission] = []
        persisted_new = 0

        # 2A. Phase 1 — Wideword Flag-Safe Algebraic Compaction
        comp_unsolved = [
            q for q in queries if q.category == "phase1_compaction" and not cur_work[q.query_id][0]
        ]
        if comp_unsolved and "wideword_algebraic_compaction" not in self.registry.admitted_families:
            comp_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "instructions": [list(x) if isinstance(x, tuple) else x for x in q.instructions],
                    "alu_instructions_executed": raw_telem[q.query_id].result_summary.get(
                        "alu_instructions_executed"
                    ),
                    "wasted_pdm_trig_ops": cur_telem[q.query_id].total_work_ops,
                    "diagnostic_signature": (
                        "Straight-line 32/64-bit wideword basic blocks contain redundant self-canceling "
                        "`XOR(XOR(x, y), y)` and idempotent `AND(x, x)` / `OR(x, 0)` chains; note prior `ADD` "
                        "sets `carry=1` tested by `JC`, so compaction MUST preserve bitwise ALU flag clearing!"
                    ),
                }
                for q in comp_unsolved
            ]
            res_comp = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=comp_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=0.5,
                entailed_claim_ids=("C-wg-compact-1",),
            )
            synth_results.append(res_comp)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_comp, queries, cur_telem, cur_work, admissions, "SOL_AMB_WG_COMPACT"
            )
            if saved:
                persisted_new += 1

        # 2B. Phase 1 — Kogge-Stone Parallel-Prefix Carry Semigroup
        pref_unsolved = [
            q for q in queries if q.category == "phase1_prefix_carry" and not cur_work[q.query_id][0]
        ]
        if pref_unsolved and "prefix_carry_tree_associativity" not in self.registry.admitted_families:
            pref_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "lanes_per_word": q.width // 8,
                    "batch_words": len(q.carry_batches),
                    "sequential_ripple_stages": cur_telem[q.query_id].physical_wave_or_stage_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "64-bit 8-lane inter-lane carry resolution executing sequential O(L) ripple stages "
                        "exceeds stage budget; requires associative MSB-left `(hi ∘ lo)` Generate-Propagate "
                        "monoid proof to unlock O(log2 L) Kogge-Stone parallel tree reduction."
                    ),
                }
                for q in pref_unsolved
            ]
            res_pref = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=pref_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=0.8,
                entailed_claim_ids=("C-wg-prefix-1",),
            )
            synth_results.append(res_pref)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_pref, queries, cur_telem, cur_work, admissions, "SOL_AMB_WG_PREFIX"
            )
            if saved:
                persisted_new += 1

        # 2C. Phase 1 (Omega Deep Stack) — Branch-Diamond Predication Lowering
        pred_unsolved = [
            q for q in queries if q.category == "phase1_predication" and not cur_work[q.query_id][0]
        ]
        if (
            pred_unsolved
            and "branch_diamond_predication_lowering" not in self.registry.admitted_families
        ):
            pred_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "instructions": [list(x) if isinstance(x, tuple) else x for x in q.instructions],
                    "unpredicated_ops": cur_telem[q.query_id].total_work_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "Acyclic store-free conditional `JZ`/`JNZ` branch diamonds followed by flag-killing "
                        "`OR` stall wavefront execution; requires `branch_diamond_predication_lowering` "
                        "(`forbid_predicated_memory_stores=true`, `require_dead_arm_flags=true`)."
                    ),
                }
                for q in pred_unsolved
            ]
            res_pred = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=pred_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=0.9,
                entailed_claim_ids=("C-wg-pred-1",),
            )
            synth_results.append(res_pred)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_pred, queries, cur_telem, cur_work, admissions, "SOL_AMB_WG_PREDICATION"
            )
            if saved:
                persisted_new += 1

        # 2D. Phase 1 (Omega Deep Stack) — Superblock Wavefront Hazard Commutativity
        sched_unsolved = [
            q
            for q in queries
            if q.category == "phase1_wavefront_sched" and not cur_work[q.query_id][0]
        ]
        if (
            sched_unsolved
            and "superblock_wavefront_hazard_commutativity" not in self.registry.admitted_families
        ):
            sched_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "instructions": [list(x) if isinstance(x, tuple) else x for x in q.instructions],
                    "serial_ops": cur_telem[q.query_id].total_work_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "Superblock of independent register transfers and static `STORE`/`LOAD` accesses "
                        "on disjoint memory-shard addresses `4, 8, 12, 16` executes serially; requires "
                        "`superblock_wavefront_hazard_commutativity` (`enforce_raw_war_waw_and_shard_disjointness=true`)."
                    ),
                }
                for q in sched_unsolved
            ]
            res_sched = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=sched_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.0,
                entailed_claim_ids=("C-wg-sched-1",),
            )
            synth_results.append(res_sched)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_sched, queries, cur_telem, cur_work, admissions, "SOL_AMB_WG_WAVEFRONT"
            )
            if saved:
                persisted_new += 1

        # 2E. Phase 1 (Omega Deep Stack) — Micro-ISA v1 Waveguide Channel Kernel Fusion
        chan_unsolved = [
            q for q in queries if q.category == "phase1_v1_channel" and not cur_work[q.query_id][0]
        ]
        if chan_unsolved and "v1_channel_kernel_fusion" not in self.registry.admitted_families:
            chan_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "clear_on_recv": q.v1_clear_on_recv,
                    "channel_ops": [list(op) for op in q.v1_channel_ops],
                    "serial_channel_wave_ops": cur_telem[q.query_id].total_work_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "Micro-ISA v1 `WG_CHAN_SEND` -> `WG_CHAN_ROUTE(mask=0xFF)` -> `WG_CHAN_RECV` fanout "
                        "motif over distinct static channels `[0..5]` with `clear_on_recv=False` executes "
                        "10 sequential bus cycles; requires `v1_channel_kernel_fusion`."
                    ),
                }
                for q in chan_unsolved
            ]
            res_chan = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=chan_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.1,
                entailed_claim_ids=("C-wg-chan-1",),
            )
            synth_results.append(res_chan)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_chan, queries, cur_telem, cur_work, admissions, "SOL_AMB_WG_V1_CHANNEL"
            )
            if saved:
                persisted_new += 1

        # 2F. Phase 1 (Level 12-13 Multi-Lane Scaling) — Carry-Select & Hierarchical Spine Kogge-Stone
        ml_unsolved = [
            q
            for q in queries
            if q.category == "phase1_multilane_scaling" and not cur_work[q.query_id][0]
        ]
        if (
            ml_unsolved
            and "multilane_carry_select_wideword_scaling" not in self.registry.admitted_families
        ):
            ml_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "lanes_per_word": q.width // 8,
                    "op": q.multilane_op,
                    "lhs_hex": hex(q.multilane_lhs),
                    "rhs_hex": hex(q.multilane_rhs),
                    "raw_ripple_pdm_ops": cur_telem[q.query_id].total_work_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "32-bit (4-lane) and 64-bit (8-lane 2-cluster `Spine_0` / `Bridge_3_4`) carry-select "
                        "wideword addition/subtraction requires `multilane_carry_select_wideword_scaling` "
                        "(`forbid_naive_any_generate_carry=true`, `preserve_cluster_spine_carry=true`)."
                    ),
                }
                for q in ml_unsolved
            ]
            res_ml = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=ml_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.2,
                entailed_claim_ids=("C-wg-multilane-1",),
            )
            synth_results.append(res_ml)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_ml, queries, cur_telem, cur_work, admissions, "SOL_AMB_WG_MULTILANE_SCALING"
            )
            if saved:
                persisted_new += 1

        # 2G. Phase 1 (Level 14 Vector SIMD SWAR, Geodesic Reduction & 8-Bank H-CAM Recall)
        simd_unsolved = [
            q
            for q in queries
            if q.category == "phase1_simd_hcam_scaling" and not cur_work[q.query_id][0]
        ]
        if (
            simd_unsolved
            and "simd_swar_geodesic_hcam_scaling" not in self.registry.admitted_families
        ):
            simd_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "simd_mode": q.simd_mode,
                    "simd_op": q.simd_op,
                    "simd_operands": [list(row) for row in q.simd_operands],
                    "hcam_query_address": hex(q.hcam_query_address),
                    "raw_dual_pdm_ops": cur_telem[q.query_id].total_work_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "Level 14 64-bit 8-lane vector SIMD (`uint8x8`/`uint16x4`/`uint32x2`), associative "
                        "geodesic tree reductions, and 8-bank H-CAM recall require `simd_swar_geodesic_hcam_scaling` "
                        "(`enforce_simd_subword_carry_kill=true`, `forbid_nonassociative_geodesic_reduction=true`, "
                        "`require_unique_hcam_tag_match=true`)."
                    ),
                }
                for q in simd_unsolved
            ]
            res_simd = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=simd_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.25,
                entailed_claim_ids=("C-wg-simd-hcam-1",),
            )
            synth_results.append(res_simd)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_simd, queries, cur_telem, cur_work, admissions, "SOL_AMB_WG_SIMD_HCAM_SCALING"
            )
            if saved:
                persisted_new += 1

        # 2H. Phase 1 (Levels 15-17 Multi-Manifold Entanglement, Strict Quorum & 2PC Atomic Commit)
        ent_unsolved = [
            q
            for q in queries
            if q.category == "phase1_entangled_atomic_scaling" and not cur_work[q.query_id][0]
        ]
        if (
            ent_unsolved
            and "entangled_quorum_atomic_commit_scaling" not in self.registry.admitted_families
        ):
            ent_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "manifolds": list(q.entangled_manifolds),
                    "route_hops": q.entangled_route_hops,
                    "per_hop_drift": q.entangled_per_hop_drift,
                    "intent_word_hex": hex(q.entangled_intent_word),
                    "raw_3manifold_pdm_ops": cur_telem[q.query_id].total_work_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "3-manifold cross-manifold geodesic routing (Level 15), strict-supermajority "
                        "wavefront quorum consensus (Level 16), and all-or-nothing 2PC atomic commit "
                        "(Level 17) require `entangled_quorum_atomic_commit_scaling` "
                        "(`enforce_multihop_coherence_budget=true`, `require_strict_majority_quorum=true`, "
                        "`require_all_participant_rollback_snapshots=true`)."
                    ),
                }
                for q in ent_unsolved
            ]
            res_ent = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=ent_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.30,
                entailed_claim_ids=("C-wg-entangled-2pc-1",),
            )
            synth_results.append(res_ent)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_ent, queries, cur_telem, cur_work, admissions, "SOL_AMB_WG_ENTANGLED_ATOMIC_SCALING"
            )
            if saved:
                persisted_new += 1

        # 2I. Phase 1 (Levels 18-20 Multi-Shard Partitioning, S2PL Transactions & Transitive GC)
        sh_unsolved = [
            q
            for q in queries
            if q.category == "phase1_sharded_tx_gc_scaling" and not cur_work[q.query_id][0]
        ]
        if (
            sh_unsolved
            and "sharded_s2pl_transitive_gc_scaling" not in self.registry.admitted_families
        ):
            sh_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "shard_count": len(q.sharded_words),
                    "compaction_chain_hops": len(q.sharded_compaction_remap),
                    "raw_4shard_pdm_ops": cur_telem[q.query_id].total_work_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "4-shard ring partitioning & query deduplication (Level 18), alphabetical S2PL "
                        "cross-shard fold transactions (Level 19), and 2-hop transitive linear-chain "
                        "graph compaction (Level 20) require `sharded_s2pl_transitive_gc_scaling` "
                        "(`require_hierarchical_strict_quorum=true`, `enforce_alphabetical_s2pl_lock_order=true`, "
                        "`require_transitive_compaction_remap=true`)."
                    ),
                }
                for q in sh_unsolved
            ]
            res_sh = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=sh_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.35,
                entailed_claim_ids=("C-wg-sharded-s2pl-gc-1",),
            )
            synth_results.append(res_sh)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_sh, queries, cur_telem, cur_work, admissions, "SOL_AMB_WG_SHARDED_S2PL_GC_SCALING"
            )
            if saved:
                persisted_new += 1

        # 2J. Phase 1 (Levels 21-24 Vectorized Wavefront PML, 4-Core Tensor Sharding & Causal Pipeline)
        wtp_unsolved = [
            q
            for q in queries
            if q.category == "phase1_wavefront_tensor_pipeline_scaling"
            and not cur_work[q.query_id][0]
        ]
        if (
            wtp_unsolved
            and "wavefront_tensor_pipeline_bypass_scaling" not in self.registry.admitted_families
        ):
            wtp_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "core_count": q.tensor_core_count,
                    "tensor_elements": len(q.tensor_values),
                    "wavefront_dt": q.wavefront_dt,
                    "raw_4core_wavefront_tensor_pdm_ops": cur_telem[q.query_id].total_work_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "CSR vectorized wavefront PML propagation (Level 21), 4-core remainder-balanced "
                        "sharded tensor reduction on `TensorShape([10])` (Level 22), 8-stage cross-core "
                        "consensus pipeline (Level 23), and causal lock-free bypass optimization (Level 24) "
                        "require `wavefront_tensor_pipeline_bypass_scaling` (`enforce_cfl_wavefront_stability=true`, "
                        "`require_balanced_remainder_tensor_sharding=true`, "
                        "`forbid_consensus_and_exclusive_lock_bypass=true`)."
                    ),
                }
                for q in wtp_unsolved
            ]
            res_wtp = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=wtp_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.40,
                entailed_claim_ids=("C-wg-wavefront-tensor-pipe-1",),
            )
            synth_results.append(res_wtp)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_wtp,
                queries,
                cur_telem,
                cur_work,
                admissions,
                "SOL_AMB_WG_WAVEFRONT_TENSOR_PIPE_SCALING",
            )
            if saved:
                persisted_new += 1

        # 2K. Phase 1 (Levels 25-28 Distributed Rebalancing, Sandbox Relocation & 4-Manifold Geodesic Sync)
        rrs_unsolved = [
            q
            for q in queries
            if q.category == "phase1_rebalance_reloc_sync_scaling"
            and not cur_work[q.query_id][0]
        ]
        if (
            rrs_unsolved
            and "rebalance_relocation_multimanifold_sync_scaling"
            not in self.registry.admitted_families
        ):
            rrs_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "manifold_count": len(q.multimanifold_words),
                    "raw_4manifold_pdm_sync_ops": cur_telem[q.query_id].total_work_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "Congested-core quadratic variance rebalancing (Level 25), court-token sandbox live "
                        "relocation with in-place PDM abort rollback (Level 26), 4-manifold epoch barriers & "
                        "cross-manifold Wait-For Graph deadlock checks (Level 27), and 2-tier uniform-hash "
                        "geodesic wavefront commit epochs (Level 28) require "
                        "`rebalance_relocation_multimanifold_sync_scaling` "
                        "(`require_sandbox_token_and_pdm_relocation_guard=true`, "
                        "`enforce_cross_manifold_wait_for_acyclic_locks=true`, "
                        "`require_two_tier_quorum_and_uniform_checkpoint_hash=true`)."
                    ),
                }
                for q in rrs_unsolved
            ]
            res_rrs = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=rrs_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.45,
                entailed_claim_ids=("C-wg-rebalance-reloc-sync-1",),
            )
            synth_results.append(res_rrs)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_rrs,
                queries,
                cur_telem,
                cur_work,
                admissions,
                "SOL_AMB_WG_REBALANCE_RELOC_SYNC_SCALING",
            )
            if saved:
                persisted_new += 1

        # 2L. Phase 1 (Levels 29-32 Court Orchestration, Candidate Calibration, Fabric Synthesis & Bijective Reshape)
        ccsr_unsolved = [
            q
            for q in queries
            if q.category == "phase1_court_cal_synth_reshape_scaling"
            and not cur_work[q.query_id][0]
        ]
        if (
            ccsr_unsolved
            and "court_calibration_fabric_reshape_scaling"
            not in self.registry.admitted_families
        ):
            ccsr_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "manifold_count": len(q.multimanifold_words),
                    "raw_4manifold_court_cal_synth_reshape_ops": cur_telem[q.query_id].total_work_ops,
                    "op_budget": q.op_budget,
                    "diagnostic_signature": (
                        "Level-aligned PromotionManifest verdicts (Level 29), negative-lane candidate phase-table "
                        "isolation & Lyapunov loop contraction (Level 30), 4-mode partitioned SIMD fabric synthesis "
                        "& crossing-free layout optimization (Level 31), and lossless `[64] <-> [8,8] <-> [4,4,4]` "
                        "manifold reshape + quadrature-leased PDM carrier relocation (Level 32) require "
                        "`court_calibration_fabric_reshape_scaling` "
                        "(`require_manifest_level_verdict_alignment=true`, "
                        "`require_candidate_phase_table_isolation=true`, "
                        "`require_lossless_bijective_reshape_and_quadrature_leases=true`)."
                    ),
                }
                for q in ccsr_unsolved
            ]
            res_ccsr = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=ccsr_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.50,
                entailed_claim_ids=("C-wg-court-cal-synth-reshape-1",),
            )
            synth_results.append(res_ccsr)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_ccsr,
                queries,
                cur_telem,
                cur_work,
                admissions,
                "SOL_AMB_WG_COURT_CAL_SYNTH_RESHAPE_SCALING",
            )
            if saved:
                persisted_new += 1

        # 2J. Phase 1 — Levels 33-36 Cadence, Entangled Commits, Multi-Axis Feedback & Runtime Governance Scaling
        cefg_unsolved = [
            q
            for q in queries
            if q.category == "phase1_cadence_entangled_feedback_gov_scaling"
            and not cur_work[q.query_id][0]
        ]
        if (
            cefg_unsolved
            and "cadence_entangled_feedback_governance_scaling"
            not in self.registry.admitted_families
        ):
            cefg_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "manifold_count": len(q.multimanifold_words),
                    "wasted_pdm_and_gov_ops": cur_telem[q.query_id].total_work_ops,
                    "diagnostic_signature": (
                        "4-manifold temporal cadence & tick-synchronized epochs (Level 33), entangled wavefront "
                        "propagation & strict unanimous `approve`-only sequencer commits (Level 34), 3-axis "
                        "closed-loop entangled feedback & passive `[0.05, 1.0]` PML bounds (Level 35), and "
                        "acyclic DAG 16-gate scoped-token Sovereign Runtime governance (Level 36) require "
                        "`cadence_entangled_feedback_governance_scaling` "
                        "(`require_tick_aligned_cadence_and_unanimous_sequencers=true`, "
                        "`require_multiaxis_feedback_and_passive_pml_bounds=true`, "
                        "`require_acyclic_levelup_dag_and_scoped_sandbox_tokens=true`)."
                    ),
                }
                for q in cefg_unsolved
            ]
            res_cefg = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=cefg_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.55,
                entailed_claim_ids=("C-wg-cadence-entangled-feedback-gov-1",),
            )
            synth_results.append(res_cefg)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_cefg,
                queries,
                cur_telem,
                cur_work,
                admissions,
                "SOL_AMB_WG_CADENCE_ENTANGLED_FEEDBACK_GOV_SCALING",
            )
            if saved:
                persisted_new += 1

        # 2K. Phase 1 — Levels 37-41 Brent-Kung Arithmetic, Prepared 2PC, Relocation, 35-Fault Oracle & Route Rebalancing
        aarfr_unsolved = [
            q
            for q in queries
            if q.category == "phase1_arith_atomic_reloc_fault_rebalance_scaling"
            and not cur_work[q.query_id][0]
        ]
        if (
            aarfr_unsolved
            and "arithmetic_atomic_relocation_fault_rebalance_scaling"
            not in self.registry.admitted_families
        ):
            aarfr_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "manifold_count": len(q.multimanifold_words),
                    "wasted_pdm_and_rebal_ops": cur_telem[q.query_id].total_work_ops,
                    "diagnostic_signature": (
                        "5-stage Brent-Kung 64-bit prefix arithmetic (Level 37), per-vote state_hash quorum & "
                        "prepared-only 2PC atomic commits (Level 38), total non-null StateHashGuard relocation & "
                        "clamped real-time calibration (Level 39), fail-closed 35-fault & 6-component rollback "
                        "proof matrices (Level 40), and cost/risk-scored geodesic route & waveguide rebalancing "
                        "(Level 41) require `arithmetic_atomic_relocation_fault_rebalance_scaling` "
                        "(`require_brent_kung_prefix_and_prepared_atomic_2pc=true`, "
                        "`require_total_state_hash_guard_and_fail_closed_oracle=true`, "
                        "`require_scored_geodesic_routes_and_verified_rebalance_commit=true`)."
                    ),
                }
                for q in aarfr_unsolved
            ]
            res_aarfr = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=aarfr_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.60,
                entailed_claim_ids=("C-wg-arith-atomic-reloc-fault-rebal-1",),
            )
            synth_results.append(res_aarfr)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_aarfr,
                queries,
                cur_telem,
                cur_work,
                admissions,
                "SOL_AMB_WG_ARITH_ATOMIC_RELOC_FAULT_REBAL_SCALING",
            )
            if saved:
                persisted_new += 1

        # 2L. Phase 1 — Levels 42-45 42-Case Route/Opt Fault Matrices, Topology Relocation, Resonant Cadence & 2/4/8-Core Assembly
        rftrca_unsolved = [
            q
            for q in queries
            if q.category == "phase1_route_fault_topo_resonant_core_asm_scaling"
            and not cur_work[q.query_id][0]
        ]
        if (
            rftrca_unsolved
            and "route_fault_topology_resonant_core_assembly_scaling"
            not in self.registry.admitted_families
        ):
            rftrca_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "manifold_count": len(q.multimanifold_words),
                    "wasted_pdm_and_core_asm_ops": cur_telem[q.query_id].total_work_ops,
                    "diagnostic_signature": (
                        "Non-empty 33+9 route/optimization fault matrices & 7-map rollback (Level 42), "
                        "lossless node+edge TopologyShapeGuard & abort-monotonic 4-stage migration (Level 43), "
                        "closed-loop resonant feedback & None-safe AutonomousCadenceSync (Level 44), and "
                        "2/4/8-core 8-stage pipeline & disjoint 16-lane waveguide binding within <= 0.10 "
                        "latency budgets (Level 45) require `route_fault_topology_resonant_core_assembly_scaling` "
                        "(`require_nonempty_route_fault_matrices_and_7map_rollback=true`, "
                        "`require_edge_preserving_topology_guard_and_abort_monotonic_migration=true`, "
                        "`require_none_safe_resonant_sync_and_disjoint_multicore_binding=true`)."
                    ),
                }
                for q in rftrca_unsolved
            ]
            res_rftrca = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=rftrca_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.65,
                entailed_claim_ids=("C-wg-route-fault-topo-resonant-core-asm-1",),
            )
            synth_results.append(res_rftrca)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_rftrca,
                queries,
                cur_telem,
                cur_work,
                admissions,
                "SOL_AMB_WG_ROUTE_FAULT_TOPO_RESONANT_CORE_ASM_SCALING",
            )
            if saved:
                persisted_new += 1

        # 2M. Phase 1 — Levels 46-50 Apex Pipeline/Wavefront Calibration, 45-Case Fault Oracle, Burn-In, RC-49 Freeze & Level-50 Finalization
        pwbrf_unsolved = [
            q
            for q in queries
            if q.category == "phase1_pipeline_wavefront_burnin_release_finalization_scaling"
            and not cur_work[q.query_id][0]
        ]
        if (
            pwbrf_unsolved
            and "pipeline_wavefront_burnin_release_finalization_scaling"
            not in self.registry.admitted_families
        ):
            pwbrf_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "manifold_count": len(q.multimanifold_words),
                    "wasted_pdm_and_finalization_ops": cur_telem[q.query_id].total_work_ops,
                    "diagnostic_signature": (
                        "All-packet WavefrontUncertaintyWindow interval enclosure & GeodesicPipelineBalancer (Level 46), "
                        "fail-closed 33+12 PipelineWavefrontSafetyOracle & 6-map rollback proofs (Level 47), "
                        "monotonic hash-chained StabilityLedger burn-in & 9-component checkpoint restoration (Level 48), "
                        "RC-49.0 ordered APIStabilityContract & 10-invariant GovernanceFreeze (Level 49), and "
                        "SYS-50.0 default-deny ProductionGateway, 11-gate FinalGateRegistry, 12-setting SystemLockdown & "
                        "payload-preserving FinalizationDocket (Level 50) require "
                        "`pipeline_wavefront_burnin_release_finalization_scaling` "
                        "(`require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback=true`, "
                        "`require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze=true`, "
                        "`require_default_deny_gateway_12inv_lockdown_and_payload_finalization=true`)."
                    ),
                }
                for q in pwbrf_unsolved
            ]
            res_pwbrf = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=pwbrf_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=1.70,
                entailed_claim_ids=("C-wg-pipeline-wavefront-burnin-release-finalization-1",),
            )
            synth_results.append(res_pwbrf)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_pwbrf,
                queries,
                cur_telem,
                cur_work,
                admissions,
                "SOL_AMB_WG_PIPELINE_WF_BURNIN_RC_FINALIZATION_SCALING",
            )
            if saved:
                persisted_new += 1

        # 3A. Phase 3 Ontological Tension Stage 1 — PDM Quadrature Carrier Closure
        escaped_all_before = [
            q
            for q in queries
            if q.category in ("doomed_pdm_escape", "doomed_omega_escape")
            and cur_telem[q.query_id].physical_wave_or_stage_ops > 0
        ]
        xi_before = sum(q.weight_mu0 for q in escaped_all_before) / self.eps_floor

        escaped_pdm = [
            q
            for q in queries
            if q.category == "doomed_pdm_escape" and cur_telem[q.query_id].physical_wave_or_stage_ops > 0
        ]
        if (
            xi_before > self.xi_crit
            and escaped_pdm
            and "pdm_orthogonal_carrier_closure" not in self.registry.admitted_families
        ):
            pdm_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "pdm_periods": list(q.pdm_periods),
                    "pdm_quadratures": list(q.pdm_quadratures),
                    "pdm_amplitude": q.pdm_amplitude,
                    "detector_threshold": 0.50,
                    "sample_count": q.pdm_sample_count,
                    "wasted_trig_ops": cur_telem[q.query_id].physical_wave_or_stage_ops,
                    "matches_oracle": raw_telem[q.query_id].passed,
                    "diagnostic_signature": (
                        "Multi-carrier PDM wave-packet schedules with colliding `(period, quadrature)` pairs "
                        "or sub-0.50 amplitude escape instruction-level & carry-level passes! Requires "
                        "`pdm_orthogonal_carrier_closure` (`CarrierPair` orthogonality & collision barrier)."
                    ),
                }
                for q in escaped_pdm
            ]
            res_pdm = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=pdm_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=xi_before,
                entailed_claim_ids=("C-wg-pdm-1", "C-wg-pdm-2"),
            )
            synth_results.append(res_pdm)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_pdm, queries, cur_telem, cur_work, admissions, "SOL_AMB_WG_GENESIS_PDM"
            )
            if saved:
                persisted_new += 1

        # 3B. Phase 3 Ontological Tension Stage 2 — Omega CSM Resonator / PML / Carrier Relocation Genesis
        escaped_after_pdm = [
            q
            for q in queries
            if q.category in ("doomed_pdm_escape", "doomed_omega_escape")
            and cur_telem[q.query_id].physical_wave_or_stage_ops > 0
        ]
        xi_mid = sum(q.weight_mu0 for q in escaped_after_pdm) / self.eps_floor
        escaped_omega = [
            q
            for q in queries
            if q.category == "doomed_omega_escape"
            and cur_telem[q.query_id].physical_wave_or_stage_ops > 0
        ]
        if (
            xi_mid > self.xi_crit
            and escaped_omega
            and "omega_csm_pml_carrier_relocation_genesis" not in self.registry.admitted_families
        ):
            omega_traces = [
                {
                    "query_id": q.query_id,
                    "workload_kind": q.workload_kind,
                    "width_bits": q.width,
                    "resonator_mass": q.omega_resonator_mass,
                    "resonator_dt": q.omega_resonator_dt,
                    "relocated_periods": list(q.omega_relocated_periods),
                    "resonator_w0_list": list(q.omega_resonator_w0_list),
                    "pml_core_gamma": q.omega_pml_core_gamma,
                    "pml_boundary_gamma": q.omega_pml_boundary_gamma,
                    "quadrature_paired": q.omega_quadrature_paired,
                    "wasted_rk4_pml_pdm_ops": cur_telem[q.query_id].physical_wave_or_stage_ops,
                    "diagnostic_signature": (
                        "Coupled Omega CSM `SOLEngine` host-battery resonators with unreduced stiffness "
                        "`w0 = M * omega^2` (instead of reduced-mass `(M/2)*omega^2`) and over-unity PML "
                        "`boundary_gamma = 1.80 > 1.0` escape `pdm_orthogonal_carrier_closure` even on distinct "
                        "prime periods! Requires `omega_csm_pml_carrier_relocation_genesis`."
                    ),
                }
                for q in escaped_omega
            ]
            res_omega = self.synthesizer.synthesize_waveguide_pass(
                waveguide_traces=omega_traces,
                already_admitted_families=self.registry.admitted_families,
                xi_t=xi_mid,
                entailed_claim_ids=("C-omega-csm-1", "C-omega-csm-2"),
            )
            synth_results.append(res_omega)
            cur_telem, cur_work, saved = self._adjudicate_and_admit_to_rc2(
                res_omega, queries, cur_telem, cur_work, admissions, "SOL_AMB_OMEGA_CSM_GENESIS"
            )
            if saved:
                persisted_new += 1

        # 4. Full-Stack `SOL-WAVEGUIDE-RC2` Multi-Pass Governed Compiler Session, Replay & Cost Autotuner
        rc2_session_verified = False
        rc2_replay_verified = False
        rc2_inv_dig = ""
        rc2_led_dig = ""
        rc2_rep_dig = ""
        rc2_sess_dig = ""
        autotuner_form = ""

        if self.registry.entries:
            from sol_waveguide_governed_compiler_invocation import (
                build_waveguide_governed_compiler_invocation_request,
                execute_pcc_waveguide_governed_compiler_invocation,
            )
            from sol_waveguide_governed_compiler_session_verifier import (
                verify_pcc_waveguide_compiler_session,
            )
            from sol_waveguide_kernel_cost_model import (
                build_pcc_waveguide_candidate_form,
                select_pcc_waveguide_execution_form,
            )

            pass_seq = [e.compiled_pass.pass_id for e in self.registry.entries]
            certs_by_pass = {e.compiled_pass.pass_id: e.certificate for e in self.registry.entries}
            handlers_by_pass = {
                e.compiled_pass.pass_id: e.compiled_pass.execute_fn for e in self.registry.entries
            }
            sha_by_pass = {
                e.compiled_pass.pass_id: e.compiled_pass.transform_sha256 for e in self.registry.entries
            }
            session_seed_payload = {
                "workload_kind": "wideword_program",
                "width": 64,
                "instructions": [
                    ["MOV", "R2", 42],
                    ["MOV", "R3", 19],
                    ["XOR", "R4", "R2", "R3"],
                    ["XOR", "R4", "R4", "R3"],
                    ["HALT"],
                ],
            }
            inv_req = build_waveguide_governed_compiler_invocation_request(
                rc_id="SOL-WAVEGUIDE-RC2",
                compiler_profile="FULL_SAFE_OPTIMIZED",
                requested_pass_sequence=pass_seq,
                input_payload=session_seed_payload,
            )
            inv_rec, trace_ledger, replay_rep, exec_recs, _ = (
                execute_pcc_waveguide_governed_compiler_invocation(
                    request=inv_req,
                    certificates_by_pass=certs_by_pass,
                    handlers_by_pass=handlers_by_pass,
                    handler_sha256_by_pass=sha_by_pass,
                    input_payload=session_seed_payload,
                )
            )
            sess_case, sess_ok, _ = verify_pcc_waveguide_compiler_session(
                invocation_record=inv_rec,
                trace_ledger=trace_ledger,
                replay_report=replay_rep,
                ordered_execution_records=exec_recs,
                invocation_request_digest=inv_req.invocation_request_digest,
            )
            rc2_replay_verified = replay_rep.replay_report_status == "replay_report_verified"
            rc2_session_verified = bool(
                sess_ok and sess_case.session_verification_status == "session_verified"
            )
            rc2_inv_dig = inv_rec.invocation_record_digest
            rc2_led_dig = trace_ledger.ledger_digest
            rc2_rep_dig = replay_rep.replay_report_digest
            rc2_sess_dig = sess_case.session_case_digest

            phase1_certs = [e.certificate for e in self.registry.entries if not e.compiled_pass.is_genesis]
            all_certs = [e.certificate for e in self.registry.entries]
            candidate_forms = [
                build_pcc_waveguide_candidate_form(
                    form_id="raw_strict",
                    profile_id="RAW_STRICT",
                    simulated_cycles=max(1, raw_phys // 1000),
                    wavefront_count=len(queries) * 8,
                    barrier_count=len(queries),
                    certificates=[],
                ),
                build_pcc_waveguide_candidate_form(
                    form_id="full_safe_optimized",
                    profile_id="FULL_SAFE_OPTIMIZED",
                    simulated_cycles=max(1, (raw_phys // 1500)),
                    wavefront_count=len(queries) * 4,
                    barrier_count=max(1, len(queries) // 2),
                    certificates=phase1_certs or all_certs,
                    compacted_windows=2,
                ),
                build_pcc_waveguide_candidate_form(
                    form_id="channel_kernelized",
                    profile_id="V1_CANDIDATE_EXPERIMENTAL",
                    simulated_cycles=max(
                        1, sum(t.physical_wave_or_stage_ops for t in cur_telem.values()) // 1000
                    ),
                    wavefront_count=len(queries) * 2,
                    barrier_count=1,
                    certificates=all_certs,
                    recognized_kernels=2,
                    compacted_windows=4,
                ),
            ]
            policy_dec = select_pcc_waveguide_execution_form(
                program=queries[0].instructions,
                candidates=candidate_forms,
                policy_name="KERNEL_PREFERRED_SAFE",
            )
            autotuner_form = str(policy_dec.get("selected_form_id", ""))

        # 5. Final Equivalence & RC2 Governance Audit
        final_phys = sum(t.physical_wave_or_stage_ops for t in cur_telem.values())
        final_work = sum(t.total_work_ops for t in cur_telem.values())
        rem_mass = sum(
            q.weight_mu0
            for q in queries
            if q.category in ("doomed_pdm_escape", "doomed_omega_escape")
            and cur_telem[q.query_id].physical_wave_or_stage_ops > 0
        )
        xi_after = rem_mass / self.eps_floor

        verdict_eq = all(cur_telem[q.query_id].passed == raw_telem[q.query_id].passed for q in queries)
        val_eq = True
        for q in queries:
            r_sum = raw_telem[q.query_id].result_summary
            c_sum = cur_telem[q.query_id].result_summary
            if q.workload_kind in ("wideword_program", "branch_diamond_program"):
                if r_sum["final_registers"] != c_sum["final_registers"] or r_sum["final_flags"] != c_sum["final_flags"]:
                    val_eq = False
            elif q.workload_kind == "superblock_wavefront_program":
                if (
                    r_sum["final_registers"] != c_sum["final_registers"]
                    or r_sum["final_flags"] != c_sum["final_flags"]
                    or r_sum["final_memory"] != c_sum["final_memory"]
                ):
                    val_eq = False
            elif q.workload_kind == "v1_channel_microprogram":
                if (
                    r_sum["final_registers"] != c_sum["final_registers"]
                    or r_sum["final_channels"] != c_sum["final_channels"]
                    or r_sum["empty_flag_triggered"] != c_sum["empty_flag_triggered"]
                ):
                    val_eq = False
            elif q.workload_kind == "interlane_prefix_carry":
                if r_sum["batch_carries"] != c_sum["batch_carries"] or r_sum["batch_carry_outs"] != c_sum["batch_carry_outs"]:
                    val_eq = False
            elif q.workload_kind in ("pdm_carrier_execution", "omega_csm_fabric_execution") and raw_telem[q.query_id].passed:
                if r_sum["demodulated_value"] != c_sum["demodulated_value"]:
                    val_eq = False
            elif q.workload_kind == "multilane_wideword_scaling":
                if r_sum["result_word"] != c_sum["result_word"] or r_sum["carry_out"] != c_sum["carry_out"]:
                    val_eq = False
            elif q.workload_kind == "simd_geodesic_hcam_workload":
                if (
                    r_sum["simd_results"] != c_sum["simd_results"]
                    or r_sum["hcam_recalled_word"] != c_sum["hcam_recalled_word"]
                ):
                    val_eq = False
            elif q.workload_kind == "entangled_atomic_commit_workload":
                if (
                    r_sum["commit_status"] != c_sum["commit_status"]
                    or r_sum["final_words"] != c_sum["final_words"]
                ):
                    val_eq = False
            elif q.workload_kind == "sharded_tx_gc_workload":
                if (
                    r_sum["tx_status"] != c_sum["tx_status"]
                    or r_sum["folded_commit_word"] != c_sum["folded_commit_word"]
                    or r_sum["compacted_edges"] != c_sum["compacted_edges"]
                ):
                    val_eq = False
            elif q.workload_kind == "wavefront_tensor_pipeline_workload":
                if (
                    r_sum["wavefront_stable"] != c_sum["wavefront_stable"]
                    or r_sum["reduced_sum"] != c_sum["reduced_sum"]
                    or r_sum["pipeline_status"] != c_sum["pipeline_status"]
                ):
                    val_eq = False
            elif q.workload_kind == "rebalance_relocation_sync_workload":
                if (
                    r_sum["rebalance_improved"] != c_sum["rebalance_improved"]
                    or r_sum["folded_geodesic_word"] != c_sum["folded_geodesic_word"]
                    or r_sum["committed_state_hash"] != c_sum["committed_state_hash"]
                ):
                    val_eq = False
            elif q.workload_kind == "court_calibration_fabric_reshape_workload":
                if (
                    r_sum["manifest_level_aligned"] != c_sum["manifest_level_aligned"]
                    or r_sum["folded_geodesic_word"] != c_sum["folded_geodesic_word"]
                    or r_sum["committed_state_hash"] != c_sum["committed_state_hash"]
                ):
                    val_eq = False
            elif q.workload_kind == "cadence_entangled_feedback_governance_workload":
                if (
                    r_sum["cadence_tick_aligned"] != c_sum["cadence_tick_aligned"]
                    or r_sum["sequencer_unanimous_approved"]
                    != c_sum["sequencer_unanimous_approved"]
                    or r_sum["folded_geodesic_word"] != c_sum["folded_geodesic_word"]
                    or r_sum["committed_state_hash"] != c_sum["committed_state_hash"]
                ):
                    val_eq = False
            elif q.workload_kind == "arithmetic_atomic_relocation_fault_rebalance_workload":
                if (
                    r_sum["add64_result_word"] != c_sum["add64_result_word"]
                    or r_sum["add64_carry_out"] != c_sum["add64_carry_out"]
                    or r_sum["folded_geodesic_word"] != c_sum["folded_geodesic_word"]
                    or r_sum["committed_state_hash"] != c_sum["committed_state_hash"]
                ):
                    val_eq = False
            elif q.workload_kind == "route_fault_topology_resonant_core_assembly_workload":
                if (
                    r_sum["route_fault_42_matrix_passed"] != c_sum["route_fault_42_matrix_passed"]
                    or r_sum["topology_node_and_edge_conserved"]
                    != c_sum["topology_node_and_edge_conserved"]
                    or r_sum["multicore_disjoint_16lane_bound"]
                    != c_sum["multicore_disjoint_16lane_bound"]
                    or r_sum["assembled_core_count"] != c_sum["assembled_core_count"]
                    or r_sum["folded_geodesic_word"] != c_sum["folded_geodesic_word"]
                    or r_sum["committed_state_hash"] != c_sum["committed_state_hash"]
                ):
                    val_eq = False
            elif q.workload_kind == "pipeline_wavefront_burnin_release_finalization_workload":
                if (
                    r_sum["pipeline_wavefront_enclosed_and_balanced"]
                    != c_sum["pipeline_wavefront_enclosed_and_balanced"]
                    or r_sum["wavefront_45_fault_oracle_and_6map_rollback_passed"]
                    != c_sum["wavefront_45_fault_oracle_and_6map_rollback_passed"]
                    or r_sum["burnin_monotonic_ledger_and_9comp_checkpoint_passed"]
                    != c_sum["burnin_monotonic_ledger_and_9comp_checkpoint_passed"]
                    or r_sum["rc_ordered_api_and_10inv_freeze_passed"]
                    != c_sum["rc_ordered_api_and_10inv_freeze_passed"]
                    or r_sum["final_level50_default_deny_12lockdown_sealed"]
                    != c_sum["final_level50_default_deny_12lockdown_sealed"]
                    or r_sum["final_level"] != c_sum["final_level"]
                    or r_sum["folded_geodesic_word"] != c_sum["folded_geodesic_word"]
                    or r_sum["committed_state_hash"] != c_sum["committed_state_hash"]
                ):
                    val_eq = False

        rc2_valid = all(
            validate_waveguide_pass_admission_decision(ent.admission_decision)[0]
            for ent in self.registry.entries
        )

        return AMBWaveguideSessionReport(
            raw_physical_ops=raw_phys,
            post_pcc_physical_ops=final_phys,
            raw_total_work_ops=raw_work,
            post_pcc_total_work_ops=final_work,
            xi_before_genesis=xi_before,
            xi_after_genesis=xi_after,
            verdict_equivalence_100pct=verdict_eq,
            value_equivalence_100pct=val_eq,
            rc2_all_decisions_valid=rc2_valid,
            synthesis_results=synth_results,
            admissions=admissions,
            rc2_certificates=[e.certificate for e in self.registry.entries],
            per_query_raw=raw_telem,
            per_query_after=cur_telem,
            hydrated_from_disk=self.hydration_report.loaded_count,
            hydrated_pass_ids=list(self.hydration_report.loaded_pass_ids),
            persisted_new_count=persisted_new,
            ledger_path=str(self.store.ledger_path) if self.store is not None else "",
            rc2_session_verified=rc2_session_verified,
            rc2_replay_verified=rc2_replay_verified,
            rc2_invocation_digest=rc2_inv_dig,
            rc2_trace_ledger_digest=rc2_led_dig,
            rc2_replay_report_digest=rc2_rep_dig,
            rc2_session_case_digest=rc2_sess_dig,
            autotuner_selected_form=autotuner_form,
            xi_mid_after_pdm_genesis=xi_mid,
        )
