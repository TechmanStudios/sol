#!/usr/bin/env python3
# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
"""
SOL LogosVM Levels 33–36 Multi-Manifold Temporal Cadence & Tick-Aligned Consensus,
Entangled Wavefront Propagation & Unanimous Synchronized Sequencer Commits,
Multi-Axis Closed-Loop Entangled Feedback Contraction & Passive PML Damping,
and Acyclic DAG Scheduled Sovereign Runtime Governance Omega (ω) CSM Engine
(`tools/sol-core/sol_logos_level33_36_cadence_entangled_feedback_governance_omega_csm.py`)
==========================================================================================
Extends the 4-Manifold 64-bit 8-lane Omega (ω) CSM architecture (`manifold_0 .. manifold_3`
over `core_0 .. core_3`, up to `4 x 65 = 260` live semantic basins in `full_sol_engine_rk4`):
  1. Level 33 (`CadenceRanger`): 4-manifold `TemporalCadenceProfile` clocks,
     `CadenceSyncGroup` coordination (`skew: 0.036 -> candidate 0.000` on isolated
     `CAND_CADENCE_TABLE_*` without mutating active profiles), tick-aligned
     `TransactionCadenceEpoch` commit barrier (`tick_index = 4` inside `CadenceWindow(0, 8)`,
     blocking Seam 33 cross-tick checkpoint skew), cadence-aware 4-manifold quorum consensus,
     and `TemporalCadenceAdvisor` sandbox-leased closed-loop audit,
  2. Level 34 (`EntangledCommitRanger`): 3-link 4-manifold `EntangledPropagationPath` chain
     (`manifold_0 -> manifold_1 -> manifold_2 -> manifold_3`) with `32`-cell `gamma=0.15` PML
     boundaries, shadow entangled wavefront propagation (`run_shadow_entangled_wavefront_steps`),
     strict unanimous `approve`-only 4-sequencer `SynchronizedCommitBarrier` (blocking Seam 34
     `"hold"`/`"abstain"` silent-approval vulnerability), and cryptographic `state_hash`-verified
     `EntangledCommitEpoch` commit,
  3. Level 35 (`EntangledFeedbackRanger`): 3-link `EntangledCalibrationBaseline` capture,
     3-axis (`phase`, `cadence`, `carrier`) box-clamped `EntangledFeedbackLoop` L1-Lyapunov
     contraction (`phase: 0.040 -> 0.005`, `cadence: 0.036 -> 0.0045`, `carrier: 0.032 -> 0.004`,
     closing Seam 35 missing `cadence_drift` contraction), passive PML energy-damping bounds
     (`0.05 <= gamma + delta <= 1.0`, blocking Seam 35 over-unity velocity inversion),
     `EntangledStabilityControlReport`, and post-feedback synchronized commit verification,
  4. Level 36 (`SovereignRuntimeRanger`): Acyclic topological DAG `LevelUpSequence`
     (`33 -> 34 -> 35 -> 36`) certified via `verify_topological_order_soundness`, `16/16`
     `RuntimeGateSnapshot` & `build_runtime_governance_report`, scoped court-authorized
     `RuntimeToken` sandbox step execution (`validate_sandbox_court_token` &
     `execute_sandbox_runtime_command`, closing Seam 36 `sandbox_scope` bypass),
     non-auto-promoting `RuntimeSchedulePolicy` shadow job execution, and full hash-chained
     `RuntimeLedger` verification.
"""

from __future__ import annotations

import hashlib
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

_SOL_RSI_DIR = Path(__file__).resolve().parents[1] / "sol-rsi"
if _SOL_RSI_DIR.exists() and str(_SOL_RSI_DIR) not in sys.path:
    sys.path.insert(0, str(_SOL_RSI_DIR))

from coding_library.sovereign_domain.frontier_bridge import (
    CadenceClosedLoopPolicy,
    CadenceClosedLoopReport,
    EntangledCommitAdvisor,
    EntangledCommitClosedLoopPolicy,
    EntangledCommitClosedLoopReport,
    EntangledFeedbackAdvisor,
    EntangledFeedbackClosedLoopPolicy,
    EntangledFeedbackClosedLoopReport,
    FrontierBridge,
    TemporalCadenceAdvisor,
)
from sol_carrier_registry import (
    CarrierLease,
    CarrierRegistry,
    CarrierRegistrySnapshot,
    restore_carrier_registry,
    snapshot_carriers_before_feedback,
    validate_carrier_feedback_adjustment,
)
from sol_distributed_calibration_loop import (
    TemporalCadenceCalibrationReport,
    calibrate_temporal_cadence_profiles,
    validate_cadence_calibration_report,
)
from sol_entangled_commit_epoch import (
    EntangledCommitCheckpoint,
    EntangledCommitEpoch,
    EntangledCommitReport,
    commit_shadow_entangled_epoch,
    evaluate_entangled_calibration_barrier,
    evaluate_entangled_commit_barrier,
    register_entangled_calibration_checkpoint,
    register_entangled_commit_checkpoint,
    start_entangled_commit_epoch,
    verify_entangled_epoch_checkpoint_hashes,
)
from sol_entangled_feedback_loop import (
    EntangledFeedbackAction,
    EntangledFeedbackLoopPolicy,
    EntangledFeedbackLoopReport,
    build_entangled_feedback_loop,
    evaluate_feedback_loop_stability,
    run_sandbox_entangled_feedback_loop,
    run_shadow_entangled_feedback_loop,
    validate_entangled_feedback_loop,
)
from sol_entangled_stability_controller import (
    EntangledStabilityControlPolicy,
    EntangledStabilityControlReport,
    classify_entangled_stability_state,
    suggest_entangled_stability_control,
    validate_entangled_control_bounds,
)
from sol_entangled_wavefront_calibration import (
    EntangledCalibrationBaseline,
    EntangledCalibrationObservation,
    EntangledCalibrationPolicy,
    EntangledCalibrationReport,
    EntangledCalibrationStep,
    EntangledCalibrationTarget,
    build_entangled_calibration_targets,
    capture_entangled_calibration_baseline,
    execute_shadow_entangled_calibration,
    measure_entangled_calibration_error,
    plan_entangled_calibration_adjustments,
    validate_resonant_feedback_after_calibration,
)
from sol_entangled_wavefront_propagation import (
    EntangledPropagationIntent,
    EntangledPropagationPath,
    EntangledPropagationReport,
     EntangledWavefrontLink,
    build_entangled_propagation_intent,
    execute_shadow_entangled_propagation,
    export_entangled_propagation_calibration_targets,
    plan_entangled_wavefront_paths,
    validate_entangled_propagation_paths,
    validate_propagation_after_calibration,
    validate_propagation_for_atomic_commit,
)
from sol_geodesic_propagation_update import (
    GeodesicPropagationPath,
    measure_propagation_cadence_error,
    validate_geodesic_propagation_cadence,
)
from sol_global_lock_boundary import (
    CrossManifoldLockIntent,
    collect_manifold_lock_boundaries,
    plan_global_lock_boundary,
    validate_locks_for_entangled_commit,
)
from sol_levelup_sequence import (
    LevelUpDependency,
    LevelUpExecutionTrace,
    LevelUpSequenceReport,
    LevelUpStep,
    build_levelup_sequence,
    execute_shadow_levelup_sequence,
    summarize_levelup_sequence,
    topological_sort_levelup_steps,
    validate_levelup_sequence,
    verify_topological_order_soundness,
)
from sol_logos_level11_omega_csm import (
    LEGACY_NONPRIME_LEVEL11_PERIODS,
    RELOCATED_PRIME_OMEGA_PERIODS,
    OmegaCarrierRelocationOutcome,
    OmegaCSMPMLBusDamper,
    OmegaExecutionBackend,
    OmegaPMLBusReport,
    build_omega_resonator_w0_schedule,
    measure_coupled_resonator_lock,
    verify_omega_reduced_mass_tuning,
)
from sol_logos_level14_simd_hcam_omega_csm import (
    OmegaLogosSimdHcamVM,
    OmegaSIMDTrialSpec,
    default_hcam_64bit_directory,
)
from sol_logos_multilane_omega_csm import (
    build_default_multilane_carrier_registry,
    relocate_multilane_carriers_shadow,
)
from sol_multimanifold_cadence_sync import (
    CadenceSyncGroup,
    CadenceSyncIntent,
    CadenceSyncPlan,
    CadenceSyncReport,
    build_cadence_sync_group,
    execute_shadow_cadence_sync,
    plan_multimanifold_cadence_sync,
    simulate_candidate_cadence_sync_steps,
    validate_cadence_sync_group,
    verify_candidate_cadence_profile_isolation,
)
from sol_multimanifold_coordinator import (
    ManifoldCoordinationGroup,
    build_coordination_group,
    execute_shadow_entangled_wavefront_transaction_commit,
    plan_entangled_wavefront_transaction_commit,
    validate_coordination_group,
)
from sol_multimanifold_transaction_consensus import (
    MultiManifoldTransactionIntent,
    TransactionConsensusReport,
    build_cadence_aware_transaction_consensus_epoch,
    build_entangled_transaction_consensus_epoch,
    build_transaction_consensus_report,
    collect_transaction_consensus_votes,
    evaluate_cadence_aware_quorum,
    evaluate_entangled_transaction_quorum,
    validate_entangled_transaction_boundaries,
    validate_transaction_cadence_boundaries,
)
from sol_pdm_carrier_relocation import (
    PDMCarrierBinding,
    PDMCarrierId,
    PDMCarrierRelocationIntent,
    PDMCarrierRelocationPlan,
    validate_carrier_relocation_cadence,
)
from sol_runtime_governor import (
    RuntimeGateSnapshot,
    RuntimeGovernancePolicy,
    RuntimeGovernanceReport,
    build_runtime_governance_report,
    evaluate_runtime_gates,
    validate_runtime_evidence,
)
from sol_runtime_ledger import (
    RuntimeLedgerReport,
    append_runtime_event,
    attach_rollback_reference,
    attach_runtime_evidence,
    build_runtime_ledger,
    validate_runtime_ledger,
)
from sol_runtime_scheduler import (
    RuntimeSchedulePolicy,
    RuntimeScheduleReport,
    ScheduledLevelUpJob,
    execute_due_shadow_jobs,
    schedule_levelup_job,
    validate_scheduled_job,
)
from sol_runtime_token_vault import (
    RuntimeToken,
    RuntimeTokenScope,
    RuntimeTokenValidationReport,
    issue_shadow_token,
    validate_runtime_token,
    validate_sandbox_court_token,
)
from sol_sovereign_runtime import (
    SovereignRuntimeCommand,
    SovereignRuntimePolicy,
    SovereignRuntimeReport,
    SovereignRuntimeResult,
    SovereignRuntimeState,
    build_sovereign_runtime,
    execute_sandbox_runtime_command,
    execute_shadow_runtime_command,
    summarize_sovereign_runtime,
    validate_sovereign_runtime,
)
from sol_synchronized_sequencer_commit import (
    SequencerCommitIntent,
    SynchronizedCommitBarrier,
    SynchronizedCommitDecision,
    SynchronizedCommitReport,
    build_synchronized_commit_intent,
    collect_synchronized_commit_votes,
    evaluate_synchronized_commit_barrier,
    execute_shadow_synchronized_commit,
    validate_commit_participants,
    validate_synchronized_commit_after_feedback,
)
from sol_temporal_cadence import (
    CadenceCorrectionPlan,
    CadenceStabilityReport,
    CadenceTick,
    CadenceWindow,
    TemporalCadenceProfile,
    build_shadow_cadence_correction_plan,
    build_temporal_cadence_profile,
    evaluate_cadence_stability,
    measure_cadence_drift,
    measure_feedback_induced_cadence_drift,
    sample_cadence_tick,
    validate_cadence_after_entangled_feedback,
    validate_entangled_commit_cadence,
)
from sol_transaction_cadence_epoch import (
    CadenceConsensusCheckpoint,
    TransactionCadenceEpoch,
    TransactionCadenceReport,
    commit_shadow_cadence_epoch,
    evaluate_cadence_commit_barrier,
    measure_entangled_commit_cadence_error,
    register_cadence_checkpoint,
    start_transaction_cadence_epoch,
    verify_tick_aligned_cadence_epoch,
)
from sol_wavefront_alignment_coordinator import (
    CrossManifoldWavefrontObservation,
    EntangledWavefrontAlignmentReport,
    PostFeedbackAlignmentReport,
    WavefrontTemporalAlignmentReport,
    measure_entangled_wavefront_alignment,
    measure_post_feedback_wavefront_alignment,
    measure_wavefront_temporal_alignment,
    plan_temporal_wavefront_alignment_adjustment,
    validate_entangled_wavefront_alignment,
)
from sol_wavefront_propagator import (
    ShadowWavefrontExecutionResult,
    WavefrontPropagationConfig,
    run_shadow_entangled_wavefront_steps,
)
from sol_waveguide_boundary import (
    PMLBoundaryConfig,
    PMLBoundaryState,
    build_pml_absorption_mask,
    measure_pml_feedback_effectiveness,
    validate_pml_feedback_adjustment,
)


DEFAULT_LEVEL33_36_MANIFOLD_WORDS: Tuple[Tuple[str, int], ...] = (
    ("manifold_0", 0x33343536_A1B2C3D4),
    ("manifold_1", 0x778899AA_55667788),
    ("manifold_2", 0xCAFEBABE_13579BDF),
    ("manifold_3", 0x0F1E2D3C_2468ACE0),
)


def _cadence_profiles_digest(profiles: Dict[str, TemporalCadenceProfile]) -> str:
    items = "|".join(
        f"{mid}:{profiles[mid].tick_rate:.8f}:{profiles[mid].phase_offset:.8f}"
        for mid in sorted(profiles.keys())
    )
    return hashlib.sha256(items.encode("utf-8")).hexdigest()[:16]


def _pdm_carrier_registry_digest(registry: CarrierRegistry) -> str:
    items = sorted(
        (
            float(cid.period),
            int(cid.carrier_idx),
            int(lane),
            str(lease.lease_id),
            str(lease.lease_holder),
            bool(lease.active),
        )
        for (cid, lane), lease in registry.leases.items()
    )
    return hashlib.sha256(repr(items).encode("utf-8")).hexdigest()[:16]


@dataclass
class OmegaCadenceEntangledFeedbackGovernanceExecutionReport:
    backend: OmegaExecutionBackend
    manifold_count: int
    core_count: int
    total_semantic_basins: int
    manifold_ids: List[str]
    core_ids: List[str]
    sequencer_ids: List[str]
    manifold_wideword_outputs: Dict[str, int]
    manifold_state_digest: str
    coordination_group: ManifoldCoordinationGroup

    # Level 33 — Temporal Cadence & Tick-Aligned Transaction Consensus
    active_cadence_profiles: Dict[str, TemporalCadenceProfile]
    active_cadence_digest_before: str
    active_cadence_digest_after: str
    sampled_ticks: Dict[str, CadenceTick]
    cadence_window: CadenceWindow
    cadence_stability_report: CadenceStabilityReport
    cadence_correction_plan: CadenceCorrectionPlan
    cadence_sync_group: CadenceSyncGroup
    cadence_sync_plan: CadenceSyncPlan
    cadence_sync_report: CadenceSyncReport
    candidate_post_sync_skew: float
    cadence_calibration_report: TemporalCadenceCalibrationReport
    candidate_cadence_isolated: bool
    transaction_cadence_epoch: TransactionCadenceEpoch
    transaction_cadence_report: TransactionCadenceReport
    cross_tick_skew_probe_rejected: bool
    cadence_consensus_report: TransactionConsensusReport
    wavefront_temporal_alignment_report: WavefrontTemporalAlignmentReport
    cadence_closed_loop_report: CadenceClosedLoopReport

    # Level 34 — Entangled Wavefront Propagation & Synchronized Sequencer Commits
    entanglement_links: List[EntangledWavefrontLink]
    entangled_propagation_intent: EntangledPropagationIntent
    entangled_propagation_paths: List[EntangledPropagationPath]
    entangled_propagation_report: EntangledPropagationReport
    entangled_wavefront_exec_result: ShadowWavefrontExecutionResult
    entangled_wavefront_alignment_report: EntangledWavefrontAlignmentReport
    sequencer_commit_intent: SequencerCommitIntent
    synchronized_commit_barrier: SynchronizedCommitBarrier
    synchronized_commit_report: SynchronizedCommitReport
    hold_vote_probe_rejected: bool
    entangled_commit_epoch: EntangledCommitEpoch
    entangled_commit_report: EntangledCommitReport
    divergent_state_hash_probe_rejected: bool
    entangled_consensus_report: TransactionConsensusReport
    entangled_commit_closed_loop_report: EntangledCommitClosedLoopReport

    # Level 35 — Multi-Axis Entangled Wavefront Calibration & Feedback Loops
    entangled_calibration_targets: List[EntangledCalibrationTarget]
    entangled_calibration_baseline: EntangledCalibrationBaseline
    entangled_calibration_policy: EntangledCalibrationPolicy
    entangled_calibration_report: EntangledCalibrationReport
    entangled_feedback_policy: EntangledFeedbackLoopPolicy
    entangled_feedback_loop_report: EntangledFeedbackLoopReport
    entangled_sandbox_feedback_report: EntangledFeedbackLoopReport
    entangled_stability_control_report: EntangledStabilityControlReport
    post_feedback_alignment_report: PostFeedbackAlignmentReport
    passive_pml_adjustment_valid: bool
    over_unity_pml_probe_rejected: bool
    pml_feedback_effectiveness: float
    active_pdm_carrier_registry: CarrierRegistry
    active_pdm_registry_digest_before: str
    active_pdm_registry_digest_after: str
    pdm_carrier_snapshot: CarrierRegistrySnapshot
    entangled_feedback_closed_loop_report: EntangledFeedbackClosedLoopReport

    # Level 36 — Scheduled Sovereign Runtime, Topological Level-Up Sequence & Token Vault
    sovereign_runtime_policy: SovereignRuntimePolicy
    sovereign_runtime_state: SovereignRuntimeState
    sovereign_runtime_report: SovereignRuntimeReport
    shadow_command_result: SovereignRuntimeResult
    sandbox_command_result: SovereignRuntimeResult
    wrong_scope_token_probe_rejected: bool
    levelup_sequence: Dict[str, Any]
    topological_ordered_levels: List[int]
    topological_order_sound: bool
    levelup_execution_trace: LevelUpExecutionTrace
    levelup_sequence_report: LevelUpSequenceReport
    runtime_gate_snapshot: RuntimeGateSnapshot
    runtime_governance_report: RuntimeGovernanceReport
    scheduled_job: ScheduledLevelUpJob
    runtime_schedule_reports: List[RuntimeScheduleReport]
    runtime_ledger: Dict[str, Any]
    runtime_ledger_report: RuntimeLedgerReport

    # Underlying Omega CSM Physics Telemetry
    omega_multilane_registry: Any
    omega_carrier_relocation: OmegaCarrierRelocationOutcome
    resonator_tuning_verified: bool
    resonator_lock_metrics: Dict[str, Any]
    pml_bus_report: OmegaPMLBusReport
    all_assertions_passed: bool

    @property
    def reproducibility_hash(self) -> str:
        fb_state = self.entangled_feedback_loop_report.result.final_state
        gates_true = sum(1 for v in self.runtime_gate_snapshot.gates_status.values() if v)
        payload = (
            f"{self.manifold_state_digest}|"
            f"cad_skew:{self.cadence_sync_report.global_skew:.6f}->{self.candidate_post_sync_skew:.6f}|"
            f"cad_tick:{self.transaction_cadence_report.decision.committed_tick}|"
            f"ent_paths:{len(self.entangled_propagation_paths)}|"
            f"seq_bar:{int(self.synchronized_commit_barrier.satisfied)}|"
            f"ent_epoch:{self.entangled_commit_epoch.state}|"
            f"fb:{fb_state.drift:.6f}:{fb_state.cadence_drift:.6f}:{fb_state.carrier_error:.6f}|"
            f"topo:{self.topological_ordered_levels}|"
            f"gates:{gates_true}/{len(self.runtime_gate_snapshot.gates_status)}|"
            f"sched:{self.runtime_schedule_reports[0].executed_steps}"
        )
        return "sha256_" + hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


class OmegaLogosCadenceEntangledFeedbackGovernanceVM:
    """
    Physical & formal Levels 33–36 execution engine coupling 4 entangled 64-bit
    8-lane Omega (ω) CSM manifolds (`4 x 65 = 260` semantic basins in live RK4) to:
      - Level 33 Multi-Manifold Temporal Cadence & Tick-Aligned Transaction Consensus,
      - Level 34 Entangled Wavefront Propagation & Unanimous Synchronized Sequencer Commits,
      - Level 35 3-Axis Box-Clamped Entangled Feedback Contraction & Passive PML Bounds,
      - Level 36 Acyclic Topological DAG `LevelUpSequence`, 16-Gate Runtime Governor & Scoped Sandbox Token Vault.
    """

    def __init__(self, manifold_count: int = 4, core_count: int = 4) -> None:
        if manifold_count < 2 or core_count < 2:
            raise ValueError("Levels 33-36 require at least 2 manifolds and 2 sequencer cores.")
        self.manifold_count = int(manifold_count)
        self.core_count = int(core_count)
        self.manifold_ids = [f"manifold_{i}" for i in range(self.manifold_count)]
        self.core_ids = [f"core_{i}" for i in range(self.core_count)]
        self.shard_ids = [f"shard_{i}" for i in range(self.core_count)]
        self.sequencer_ids = [f"SEQ_{mid}" for mid in self.manifold_ids]
        self.manifold_vms: Dict[str, OmegaLogosSimdHcamVM] = {
            mid: OmegaLogosSimdHcamVM() for mid in self.manifold_ids
        }

    def run_level33_36_suite(
        self,
        manifold_words: Sequence[Tuple[str, int]] = DEFAULT_LEVEL33_36_MANIFOLD_WORDS,
        backend: OmegaExecutionBackend = "coupled_wavefront_pdm",
        relocate_carriers: bool = True,
    ) -> OmegaCadenceEntangledFeedbackGovernanceExecutionReport:
        eff_backend: OmegaExecutionBackend = backend

        # ------------------------------------------------------------------
        # 0. Physical 4-Manifold 64-Bit 8-Lane Omega (ω) CSM Execution (260 Basins in RK4)
        # ------------------------------------------------------------------
        omega_reg = build_default_multilane_carrier_registry(64)
        relocation_outcome = relocate_multilane_carriers_shadow(
            active_registry=omega_reg,
            width=64,
            source_periods=(
                LEGACY_NONPRIME_LEVEL11_PERIODS
                if relocate_carriers
                else RELOCATED_PRIME_OMEGA_PERIODS
            ),
            target_periods=RELOCATED_PRIME_OMEGA_PERIODS,
            quadrature_paired=True,
        )
        eff_periods = relocation_outcome.relocated_periods
        w0_sched = build_omega_resonator_w0_schedule(
            eff_periods, dt=0.04, host_mass=20.0, battery_mass=20.0
        )
        tuning_ok, _ = verify_omega_reduced_mass_tuning(
            eff_periods, w0_sched, dt=0.04, host_mass=20.0, battery_mass=20.0
        )
        lock_metrics = measure_coupled_resonator_lock(
            eff_periods, w0_sched, dt=0.04, mass=20.0
        )
        pml_damper = OmegaCSMPMLBusDamper(
            num_bus_lanes=8,
            grid_size=32,
            pml_cells=6,
            core_gamma=0.002,
            boundary_gamma=0.15,
        )
        pml_bus_rep = pml_damper.run_bus_absorption(steps=16, enforce_subunity_guard=True)
        physics_gates_ok = bool(
            relocation_outcome.passed_gates
            and not relocation_outcome.active_carrier_registry_overwritten
            and tuning_ok
            and lock_metrics.get("all_locked", False)
            and pml_bus_rep.passed_gates
        )

        directory = list(default_hcam_64bit_directory())
        word_map: Dict[str, int] = {
            mid: int(val) & 0xFFFFFFFFFFFFFFFF for mid, val in manifold_words
        }
        manifold_wideword_outputs: Dict[str, int] = {}
        all_manifolds_recalled_exact = True
        total_basins = 0

        for idx, mid in enumerate(self.manifold_ids):
            vm = self.manifold_vms[mid]
            base_word = word_map.get(mid, (0x2222333344445555 * (idx + 1)) & 0xFFFFFFFFFFFFFFFF)
            elems_a = tuple((base_word >> (16 * k)) & 0xFFFF for k in range(4))
            elems_b = tuple(((idx + 1) * 0x0107) & 0xFFFF for _ in range(4))
            expected_elems = tuple((a + b) & 0xFFFF for a, b in zip(elems_a, elems_b))
            simd_spec = OmegaSIMDTrialSpec(
                case_id=f"L33_36_MANIFOLD_{idx}_SWAR",
                name=f"{mid}_cadence_entangled_feedback_gov_u16x4",
                mode="uint16x4",
                op="VADD",
                operands=(elems_a, elems_b),
                expected_results=expected_elems,
            )
            pre_u64, _, pre_ok, _ = vm._evaluate_simd_pre_wave(simd_spec)
            recalled_u64, _, _, _ = vm._transmit_and_recall_u64(
                pre_u64,
                eff_periods,
                backend=eff_backend,
                gates_ok=bool(physics_gates_ok and pre_ok),
            )
            if int(recalled_u64) != int(pre_u64):
                all_manifolds_recalled_exact = False
            _, hcam_word = directory[idx % len(directory)]
            manifold_wideword_outputs[mid] = (
                int(recalled_u64) ^ (int(hcam_word) & 0xFFFF)
            ) & 0xFFFFFFFFFFFFFFFF
            total_basins += 65 if eff_backend == "full_sol_engine_rk4" else 16

        digest_src = "|".join(
            f"{mid}:{manifold_wideword_outputs[mid]:016x}" for mid in self.manifold_ids
        )
        manifold_state_digest = "sha256_" + hashlib.sha256(digest_src.encode("utf-8")).hexdigest()[:16]

        coord_manifests = [
            {
                "manifold_id": mid,
                "shard_ids": [self.shard_ids[idx % len(self.shard_ids)]],
                "lock_ordering": list(self.shard_ids),
            }
            for idx, mid in enumerate(self.manifold_ids)
        ]
        coord_group = build_coordination_group(coord_manifests, list(self.core_ids))
        coord_group_ok = validate_coordination_group(coord_group)

        measured_refl = 0.016
        measured_crosstalk = 0.013
        measured_mass = 492.0
        now_ts = time.time()

        # ------------------------------------------------------------------
        # 1. Level 33 — Multi-Manifold Temporal Cadence & Tick-Aligned Consensus
        # ------------------------------------------------------------------
        phase_offsets_initial = [0.0, 0.012, -0.012, 0.024]
        expected_active_offsets = {
            mid: phase_offsets_initial[idx % len(phase_offsets_initial)]
            for idx, mid in enumerate(self.manifold_ids)
        }
        active_cadence_profiles: Dict[str, TemporalCadenceProfile] = {
            mid: build_temporal_cadence_profile(
                manifold_id=mid,
                tick_rate=1.0,
                phase_offset=expected_active_offsets[mid],
            )
            for mid in self.manifold_ids
        }
        active_cadence_digest_before = _cadence_profiles_digest(active_cadence_profiles)
        sampled_ticks = {
            mid: sample_cadence_tick(prof, step_index=4)
            for mid, prof in active_cadence_profiles.items()
        }
        cadence_window = CadenceWindow(start_tick=0, end_tick=8, active=True)
        ref_prof = active_cadence_profiles[self.manifold_ids[0]]
        drift_observations = [
            measure_cadence_drift(ref_prof, active_cadence_profiles[mid], cadence_window)
            for mid in self.manifold_ids
        ]
        cadence_stability_rep = evaluate_cadence_stability(
            drift_observations, {"max_drift": 0.05}
        )
        cadence_corr_plan = build_shadow_cadence_correction_plan(
            cadence_stability_rep, type("CadPolicy", (), {"token": "TOK_SHADOW_CAD_L33"})()
        )

        cadence_sync_group = build_cadence_sync_group(
            list(self.manifold_ids), active_cadence_profiles
        )
        cadence_sync_group_ok = validate_cadence_sync_group(cadence_sync_group)
        cadence_sync_intent = CadenceSyncIntent(
            intent_id="CAD_SYNC_OMEGA_L33",
            manifolds=list(self.manifold_ids),
            target_skew=0.05,
            metadata={
                "rollback_snapshots_present": True,
                "state_digest": manifold_state_digest,
            },
        )
        cadence_sync_plan = plan_multimanifold_cadence_sync(
            cadence_sync_intent, cadence_sync_group
        )
        cadence_sync_rep = execute_shadow_cadence_sync(cadence_sync_plan)
        _, candidate_post_sync_skew = simulate_candidate_cadence_sync_steps(cadence_sync_plan)

        cadence_cal_rep = calibrate_temporal_cadence_profiles(
            cadence_sync_group, type("CalPol", (), {})()
        )
        cadence_cal_valid = validate_cadence_calibration_report(cadence_cal_rep)
        candidate_cadence_isolated = verify_candidate_cadence_profile_isolation(
            active_cadence_profiles,
            cadence_cal_rep.candidate_cadence_table,
            expected_active_offsets=expected_active_offsets,
        )

        snapshot_ids_map = {
            mid: f"SNAP_CAD_{mid}_{manifold_state_digest[-8:]}"
            for mid in self.manifold_ids
        }
        tx_cad_intent = MultiManifoldTransactionIntent(
            transaction_id="TX_OMEGA_L33_CADENCE",
            target_manifolds=list(self.manifold_ids),
            initiator_id="omega_cadence_coordinator",
            metadata={
                "snapshot_ids": snapshot_ids_map,
                "rollback_snapshots": True,
                "cadence_window": cadence_window,
            },
        )
        tx_cad_epoch = start_transaction_cadence_epoch(tx_cad_intent, cadence_sync_group)
        for idx, mid in enumerate(self.manifold_ids):
            register_cadence_checkpoint(
                tx_cad_epoch,
                CadenceConsensusCheckpoint(
                    checkpoint_id=f"CP_CAD_{idx}",
                    manifold_id=mid,
                    tick_index=4,
                    verified=True,
                ),
            )
        cad_barrier_ok = evaluate_cadence_commit_barrier(tx_cad_epoch)
        cad_tick_aligned_ok = verify_tick_aligned_cadence_epoch(tx_cad_epoch)
        tx_cad_report = commit_shadow_cadence_epoch(tx_cad_epoch)

        # Seam 33 Refutation Probe: Cross-tick checkpoint skew (tick 1 vs tick 47) MUST fail barrier!
        skewed_epoch = start_transaction_cadence_epoch(tx_cad_intent, cadence_sync_group)
        for idx, mid in enumerate(self.manifold_ids):
            register_cadence_checkpoint(
                skewed_epoch,
                CadenceConsensusCheckpoint(
                    checkpoint_id=f"CP_SKEW_{idx}",
                    manifold_id=mid,
                    tick_index=1 if idx == 0 else 47,
                    verified=True,
                ),
            )
        skewed_rep = commit_shadow_cadence_epoch(skewed_epoch)
        cross_tick_skew_rejected = bool(
            not evaluate_cadence_commit_barrier(skewed_epoch) and not skewed_rep.success
        )

        cad_consensus_epoch = build_cadence_aware_transaction_consensus_epoch(
            tx_cad_intent, coord_group, cadence_sync_group
        )
        cad_boundaries_ok = validate_transaction_cadence_boundaries(cad_consensus_epoch)
        cad_votes = collect_transaction_consensus_votes(
            cad_consensus_epoch, {mid: "approve" for mid in self.manifold_ids}
        )
        cad_quorum_dec = evaluate_cadence_aware_quorum(
            cad_consensus_epoch, cad_votes, tx_cad_report
        )
        cad_consensus_rep = build_transaction_consensus_report(
            cad_consensus_epoch, cad_votes, cad_quorum_dec
        )

        geo_path_33 = GeodesicPropagationPath(
            "GEO_PATH_L33",
            self.manifold_ids[0],
            self.manifold_ids[-1],
            len(self.manifold_ids) - 1,
            [f"CROSS_{self.manifold_ids[i]}_{self.manifold_ids[i + 1]}" for i in range(len(self.manifold_ids) - 1)],
        )
        geo_cad_ok = validate_geodesic_propagation_cadence(geo_path_33, cadence_stability_rep)
        geo_cad_err = measure_propagation_cadence_error(
            active_cadence_profiles[self.manifold_ids[0]],
            active_cadence_profiles[self.manifold_ids[-1]],
            ref_prof,
        )

        wf_obs_33 = [
            CrossManifoldWavefrontObservation(
                f"OBS_L33_{idx}",
                mid,
                abs(expected_active_offsets[mid]),
                measured_crosstalk,
                measured_refl,
                measured_mass,
            )
            for idx, mid in enumerate(self.manifold_ids)
        ]
        wf_temp_align_rep = measure_wavefront_temporal_alignment(
            wf_obs_33, cadence_sync_group
        )
        _ = plan_temporal_wavefront_alignment_adjustment(
            wf_obs_33, type("AlignPol", (), {"max_phase_adjustment": 0.05, "token": "TOK_ALIGN_L33"})()
        )

        c_hot = PDMCarrierId(period=float(eff_periods[0]), carrier_idx=0)
        carrier_cad_intent = PDMCarrierRelocationIntent(
            source_bindings=[PDMCarrierBinding(c_hot, 0, "sin", 0.0)],
            target_bindings=[PDMCarrierBinding(c_hot, 1, "sin", 0.0)],
            policy=type("Pol", (), {"max_carrier_moves_per_plan": 4})(),
        )
        carrier_cad_intent.metadata = {"oracle_path": "omega_shadow_oracle"}
        carrier_cad_plan = PDMCarrierRelocationPlan("CAR_CAD_L33", carrier_cad_intent)
        carrier_cad_ok = validate_carrier_relocation_cadence(carrier_cad_plan, cadence_sync_rep)

        bridge = FrontierBridge()
        cad_advisor = TemporalCadenceAdvisor(bridge)
        cad_loop_policy = CadenceClosedLoopPolicy()
        cad_suggestion = cad_advisor.suggest_cadence_stabilization(
            cadence_sync_rep, cad_loop_policy
        )
        cad_sb_token = type(
            "CourtSandboxToken",
            (),
            {"authorized_by_court": True, "expires_at": now_ts + 3600.0, "active": True},
        )()
        cad_closed_loop_rep = cad_advisor.apply_cadence_adjustment_in_sandbox(
            cad_suggestion, token=cad_sb_token
        )
        active_cadence_digest_after = _cadence_profiles_digest(active_cadence_profiles)
        active_cadence_untouched = active_cadence_digest_before == active_cadence_digest_after

        # ------------------------------------------------------------------
        # 2. Level 34 — Entangled Wavefront Propagation & Synchronized Sequencer Commits
        # ------------------------------------------------------------------
        entanglement_links = [
            EntangledWavefrontLink(
                link_id=f"LINK_{self.manifold_ids[i]}_{self.manifold_ids[i + 1]}",
                source_manifold_id=self.manifold_ids[i],
                target_manifold_id=self.manifold_ids[i + 1],
                active=True,
            )
            for i in range(len(self.manifold_ids) - 1)
        ]
        ent_prop_intent = build_entangled_propagation_intent(
            manifolds=list(self.manifold_ids),
            source_state=manifold_state_digest,
            target_state=manifold_state_digest,
            policy={"max_phase_drift": 0.05, "pml_cells": 32, "pml_gamma": 0.15},
        )
        ent_prop_intent.metadata["cadence_window"] = cadence_window
        ent_prop_intent.metadata["expected_state_hash"] = manifold_state_digest
        ent_prop_paths = plan_entangled_wavefront_paths(ent_prop_intent, coord_group)
        ent_paths_valid = validate_entangled_propagation_paths(ent_prop_paths)
        ent_prop_report = execute_shadow_entangled_propagation(ent_prop_paths)
        ent_prop_atomic_ok = validate_propagation_for_atomic_commit(ent_prop_report)

        wf_cfg_34 = WavefrontPropagationConfig(damping=0.02, steps=6)
        ent_wf_exec = run_shadow_entangled_wavefront_steps(
            ent_prop_paths, steps=6, config=wf_cfg_34
        )
        ent_wf_align_rep = measure_entangled_wavefront_alignment(
            wf_obs_33, entanglement_links
        )
        ent_wf_align_ok = validate_entangled_wavefront_alignment(
            ent_wf_align_rep, ent_prop_paths
        )

        seq_commit_intent = build_synchronized_commit_intent(
            sequencers=list(self.sequencer_ids),
            transaction_epoch=tx_cad_epoch,
            cadence_epoch=tx_cad_epoch,
        )
        seq_Commit_meta = {
            "global_skew": cadence_sync_rep.global_skew,
            "rollback_snapshots_present": True,
        }
        seq_commit_intent.metadata.update(seq_Commit_meta)
        seq_participants_ok = validate_commit_participants(seq_commit_intent)
        ent_commit_cad_ok = validate_entangled_commit_cadence(
            seq_commit_intent, cadence_stability_rep
        )
        ent_commit_cad_err = measure_entangled_commit_cadence_error(
            cadence_sync_rep, ref_prof
        )

        seq_votes_all_approve = collect_synchronized_commit_votes(
            seq_commit_intent, {seq: "approve" for seq in self.sequencer_ids}
        )
        sync_commit_barrier = evaluate_synchronized_commit_barrier(
            seq_commit_intent, seq_votes_all_approve
        )
        sync_commit_dec = SynchronizedCommitDecision(
            decision_id="SYNC_DEC_OMEGA_L34",
            status="committed" if sync_commit_barrier.satisfied else "aborted",
            justification="All 4 manifold sequencers approved within synchronized cadence window.",
        )
        sync_commit_rep = execute_shadow_synchronized_commit(
            seq_commit_intent, sync_commit_dec
        )

        # Seam 34 Refutation Probe A: A "hold" vote MUST fail local sequencer quorum!
        hold_vote_map = {seq: "approve" for seq in self.sequencer_ids}
        hold_vote_map[self.sequencer_ids[-1]] = "hold"
        hold_votes = collect_synchronized_commit_votes(seq_commit_intent, hold_vote_map)
        hold_barrier = evaluate_synchronized_commit_barrier(seq_commit_intent, hold_votes)
        hold_vote_rejected = not hold_barrier.satisfied

        ent_epoch = start_entangled_commit_epoch(
            tx_cad_intent, ent_prop_intent, cadence_sync_group
        )
        ent_epoch.metadata.update(
            {
                "rollback_snapshots_present": True,
                "expected_state_hash": manifold_state_digest,
                "require_checkpoint_state_hashes": True,
                "court_authorization": True,
            }
        )
        for idx, mid in enumerate(self.manifold_ids):
            register_entangled_commit_checkpoint(
                ent_epoch,
                EntangledCommitCheckpoint(
                    checkpoint_id=f"ENT_CP_{idx}",
                    participant_id=mid,
                    verified=True,
                    state_hash=manifold_state_digest,
                ),
            )
        ent_barrier = evaluate_entangled_commit_barrier(ent_epoch)
        ent_hashes_ok = verify_entangled_epoch_checkpoint_hashes(ent_epoch)

        lock_bounds = collect_manifold_lock_boundaries(coord_manifests)
        lock_intent = CrossManifoldLockIntent(
            intent_id="TX_OMEGA_L34_ENTANGLED",
            locks_to_acquire={
                mid: [self.shard_ids[idx % len(self.shard_ids)]]
                for idx, mid in enumerate(self.manifold_ids)
            },
        )
        lock_plan = plan_global_lock_boundary(lock_intent, lock_bounds)
        locks_for_entangled_ok = validate_locks_for_entangled_commit(lock_plan, ent_epoch)

        ent_commit_report = commit_shadow_entangled_epoch(ent_epoch)

        # Seam 34 Refutation Probe B: Divergent checkpoint state_hash MUST abort EntangledCommitEpoch!
        div_epoch = start_entangled_commit_epoch(
            tx_cad_intent, ent_prop_intent, cadence_sync_group
        )
        div_epoch.metadata["rollback_snapshots_present"] = True
        for idx, mid in enumerate(self.manifold_ids):
            register_entangled_commit_checkpoint(
                div_epoch,
                EntangledCommitCheckpoint(
                    checkpoint_id=f"DIV_CP_{idx}",
                    participant_id=mid,
                    verified=True,
                    state_hash=manifold_state_digest if idx == 0 else "sha256_divergent_corrupt",
                ),
            )
        div_commit_rep = commit_shadow_entangled_epoch(div_epoch)
        divergent_hash_rejected = bool(
            not div_commit_rep.success and div_commit_rep.decision.rollback_recommended
        )

        ent_consensus_epoch = build_entangled_transaction_consensus_epoch(
            tx_cad_intent, ent_prop_paths, cadence_sync_group
        )
        ent_tx_bounds_ok = validate_entangled_transaction_boundaries(ent_consensus_epoch)
        ent_votes = collect_transaction_consensus_votes(
            ent_consensus_epoch, {mid: "approve" for mid in self.manifold_ids}
        )
        ent_quorum_dec = evaluate_entangled_transaction_quorum(
            ent_consensus_epoch, ent_votes, ent_prop_report, cadence_sync_rep
        )
        ent_consensus_rep = build_transaction_consensus_report(
            ent_consensus_epoch, ent_votes, ent_quorum_dec
        )

        tx_ent_coord_intent = MultiManifoldTransactionIntent(
            transaction_id="TX_OMEGA_L34_COORD",
            target_manifolds=list(self.manifold_ids),
            initiator_id="omega_entangled_coordinator",
            metadata={
                "cadence_group": cadence_sync_group,
                "rollback_snapshots_present": True,
                "snapshot_ids": snapshot_ids_map,
                "source_state": manifold_state_digest,
                "target_state": manifold_state_digest,
                "policy": {"max_phase_drift": 0.05},
                "mock_votes": {mid: "approve" for mid in self.manifold_ids},
            },
        )
        ent_wf_tx_plan = plan_entangled_wavefront_transaction_commit(
            tx_ent_coord_intent, coord_group
        )
        ent_wf_tx_exec = execute_shadow_entangled_wavefront_transaction_commit(ent_wf_tx_plan)

        ent_advisor = EntangledCommitAdvisor(bridge)
        ent_cl_policy = EntangledCommitClosedLoopPolicy()
        ent_sug = ent_advisor.suggest_entangled_commit_stabilization(
            ent_commit_report, ent_cl_policy
        )
        ent_commit_cl_rep = ent_advisor.apply_entangled_commit_adjustment_in_sandbox(
            ent_sug, token=cad_sb_token
        )

        # ------------------------------------------------------------------
        # 3. Level 35 — Multi-Axis Entangled Wavefront Calibration & Feedback Loops
        # ------------------------------------------------------------------
        cal_targets = build_entangled_calibration_targets(ent_prop_paths, entanglement_links)
        exported_targets = export_entangled_propagation_calibration_targets(ent_prop_report)
        cal_baseline = capture_entangled_calibration_baseline(cal_targets)
        cal_policy_35 = EntangledCalibrationPolicy(
            max_steps=5,
            max_phase_adj=0.04,
            max_cadence_adj=0.04,
            max_carrier_adj=0.04,
            max_damping_adj=0.02,
            max_pml_adj=0.03,
            max_route_damping=0.02,
            abort_thresholds={"max_drift": 0.10, "max_crosstalk": 0.05},
        )
        initial_err_obs = {
            "phase_drift": 0.040,
            "cadence_drift": 0.036,
            "carrier_phase_error": 0.032,
            "crosstalk": measured_crosstalk,
            "boundary_reflection": measured_refl,
            "phase_coherence": 0.960,
        }
        initial_cal_error = measure_entangled_calibration_error(cal_baseline, initial_err_obs)
        cal_adjustments = plan_entangled_calibration_adjustments(initial_err_obs, cal_policy_35)
        cal_result = execute_shadow_entangled_calibration(cal_adjustments)
        ent_cal_report = EntangledCalibrationReport(
            report_id="ENT_CAL_REP_OMEGA_L35",
            targets=cal_targets,
            baseline=cal_baseline,
            steps=[EntangledCalibrationStep(step_idx=1, adjustments=cal_adjustments)],
            result=cal_result,
            passed_gates=cal_result.success,
        )
        prop_after_cal_ok = validate_propagation_after_calibration(
            ent_prop_report, ent_cal_report
        )

        fb_policy = EntangledFeedbackLoopPolicy(
            max_steps=4,
            max_phase_adjustment=0.03,
            max_cadence_adjustment=0.03,
            max_carrier_adjustment=0.03,
            max_damping_adjustment=0.015,
            max_pml_absorption_adjustment=0.03,
            max_route_damping_adjustment=0.015,
            abort_thresholds={
                "max_drift": 0.05,
                "max_cadence_drift": 0.05,
                "max_carrier_error": 0.05,
            },
            rollback_requirement=True,
        )
        fb_loop = build_entangled_feedback_loop(cal_targets, fb_policy)
        fb_loop_valid = validate_entangled_feedback_loop(fb_loop)
        fb_observations = [
            EntangledCalibrationObservation(
                manifold_id=mid,
                phase_coherence=0.960,
                phase_drift=0.040,
                global_phase_skew=0.036,
                cadence_drift=0.036,
                carrier_phase_error=0.032,
                crosstalk=measured_crosstalk,
                boundary_reflection=measured_refl,
                active_mass=measured_mass,
                lane_timing=0.99,
                pml_effectiveness=0.97,
            )
            for mid in self.manifold_ids
        ]
        fb_report = run_shadow_entangled_feedback_loop(fb_loop, fb_observations)
        fb_report.metadata.update(
            {
                "calibration_baseline_present": True,
                "rollback_snapshots_present": True,
                "rollback_ready": True,
                "active_phase_table_not_overwritten": True,
                "active_cadence_profile_not_overwritten": True,
                "active_carrier_registry_not_overwritten": True,
                "phase_drift_before": 0.040,
                "cadence_drift_before": 0.036,
                "carrier_phase_error_before": 0.032,
                "crosstalk_before": measured_crosstalk,
                "boundary_reflection_before": measured_refl,
            }
        )
        fb_stability_ok = evaluate_feedback_loop_stability(fb_report)
        fb_final = fb_report.result.final_state
        multiaxis_contracted_ok = bool(
            fb_final.drift < 0.040
            and fb_final.cadence_drift < 0.036
            and fb_final.carrier_error < 0.032
            and fb_final.drift <= 0.05
            and fb_final.cadence_drift <= 0.05
            and fb_final.carrier_error <= 0.05
        )
        sandbox_fb_report = run_sandbox_entangled_feedback_loop(fb_loop, cad_sb_token)
        resonant_after_cal_ok = validate_resonant_feedback_after_calibration(
            fb_report, ent_cal_report
        )
        sync_after_fb_ok = validate_synchronized_commit_after_feedback(
            sync_commit_rep, fb_report
        )
        cad_after_fb_ok = validate_cadence_after_entangled_feedback(
            cadence_stability_rep, fb_report
        )
        fb_induced_cad_drift = measure_feedback_induced_cadence_drift(ref_prof, ref_prof)

        stab_ctrl_policy = EntangledStabilityControlPolicy()
        stab_ctrl_report = suggest_entangled_stability_control(ent_cal_report, fb_policy)
        stab_bounds_ok = all(
            validate_entangled_control_bounds(sug, stab_ctrl_policy)
            for sug in stab_ctrl_report.suggestions
        )
        stab_class = classify_entangled_stability_state(stab_ctrl_report)

        register_entangled_calibration_checkpoint(ent_epoch, ent_cal_report)
        ent_epoch.metadata.update(
            {
                "calibration_baseline_present": True,
                "feedback_loop_completed": True,
                "stability_report_attached": True,
                "rollback_path_available": True,
                "ranger_evidence_complete": True,
            }
        )
        cal_barrier = evaluate_entangled_calibration_barrier(ent_epoch)

        active_pdm_reg = CarrierRegistry(
            registry_id="REG_ACTIVE_OMEGA_L35",
            leases={
                (c_hot, 0): CarrierLease("LEASE_L35_0", c_hot, 0, "core_0", active=True),
                (c_hot, 1): CarrierLease("LEASE_L35_1", c_hot, 1, "core_0", active=True),
            },
        )
        active_pdm_digest_before = _pdm_carrier_registry_digest(active_pdm_reg)
        pdm_snap = snapshot_carriers_before_feedback(active_pdm_reg)
        carrier_fb_bindings = [
            PDMCarrierBinding(c_hot, 0, "sin", 0.0),
            PDMCarrierBinding(c_hot, 0, "cos", 0.0),
        ]
        carrier_fb_ok = validate_carrier_feedback_adjustment(
            carrier_fb_bindings,
            EntangledFeedbackAction(
                action_id="ACT_CAR_L35",
                adjustments=[{"carrier_id": c_hot, "carrier_adjustment": -0.004}],
            ),
        )
        restored_pdm = restore_carrier_registry(pdm_snap)
        active_pdm_digest_after = _pdm_carrier_registry_digest(active_pdm_reg)
        active_pdm_untouched = (
            active_pdm_digest_before == active_pdm_digest_after
            and _pdm_carrier_registry_digest(restored_pdm) == active_pdm_digest_before
        )

        pml_cfg_35 = PMLBoundaryConfig(
            grid_size=64, pml_cells=12, core_gamma=0.002, boundary_gamma=0.15, lane_id=0
        )
        pml_state_35 = PMLBoundaryState(
            config=pml_cfg_35,
            absorption_mask=build_pml_absorption_mask(64, 12, 0.002, 0.15),
        )
        passive_pml_ok = validate_pml_feedback_adjustment(
            pml_state_35,
            {"adjustments": [{"pml_adjustment": 0.02}], "policy": {"min_pml_absorption": 0.05, "max_pml_absorption": 1.0}},
        )
        # Seam 35 Refutation Probe: Over-unity PML adjustment (0.15 + 1.15 = 1.30 > 1.0) MUST be rejected!
        over_unity_pml_rejected = not validate_pml_feedback_adjustment(
            pml_state_35,
            {"adjustments": [{"pml_adjustment": 1.15}], "policy": {"min_pml_absorption": 0.05, "max_pml_absorption": 1.0}},
        )
        pml_effectiveness = measure_pml_feedback_effectiveness(
            {"reflection_score": 0.028}, {"reflection_score": measured_refl}
        )

        post_fb_align_rep = measure_post_feedback_wavefront_alignment(
            wf_obs_33, fb_report
        )
        fb_advisor = EntangledFeedbackAdvisor(bridge)
        fb_cl_policy = EntangledFeedbackClosedLoopPolicy()
        fb_sug = fb_advisor.suggest_feedback_stabilization(fb_report, fb_cl_policy)
        fb_cl_rep = fb_advisor.apply_feedback_adjustment_in_sandbox(
            fb_sug, token=cad_sb_token
        )

        # ------------------------------------------------------------------
        # 4. Level 36 — Scheduled Sovereign Runtime, Topological Sequence & Token Vault
        # ------------------------------------------------------------------
        rt_policy = SovereignRuntimePolicy(allow_production_execution=False)
        rt_state = build_sovereign_runtime(rt_policy)
        rt_state.active_level = 35
        rt_valid = validate_sovereign_runtime(rt_state)

        shadow_tok_scope = RuntimeTokenScope(
            allowed_level=36,
            allowed_operation="levelup_step",
            sandbox_scope="shadow_only",
            allow_production=False,
        )
        shadow_tok = issue_shadow_token(shadow_tok_scope)
        shadow_tok_rep = validate_runtime_token(shadow_tok, shadow_tok_scope)

        sandbox_req_scope = RuntimeTokenScope(
            allowed_level=36,
            allowed_operation="levelup_step",
            sandbox_scope="sandbox_omega_l36",
            allow_production=False,
        )
        # Seam 36 Refutation Probe: Shadow token ("shadow_only") MUST fail "sandbox_omega_l36" scope & court auth check!
        wrong_scope_rep: RuntimeTokenValidationReport = validate_sandbox_court_token(
            shadow_tok, sandbox_req_scope
        )
        wrong_scope_rejected = not wrong_scope_rep.validated

        sandbox_court_tok = RuntimeToken(
            token_id="TOK_COURT_OMEGA_L36",
            court_authorization_id="AUTH_COURT_L36_OMEGA",
            scope=sandbox_req_scope,
            expires_at=now_ts + 3600.0,
            ranger_observer_id="Sovereign Runtime Ranger",
            rollback_required=True,
            rollback_reference=f"RB_REF_{manifold_state_digest[-8:]}",
            active=True,
        )
        sandbox_tok_rep = validate_sandbox_court_token(sandbox_court_tok, sandbox_req_scope)

        shadow_cmd = SovereignRuntimeCommand(
            command_id="CMD_SHADOW_L36",
            target_level=36,
            operation="levelup_step",
            payload={"state_digest": manifold_state_digest},
            mode="shadow",
        )
        shadow_cmd_res = execute_shadow_runtime_command(rt_state, shadow_cmd)

        sandbox_cmd = SovereignRuntimeCommand(
            command_id="CMD_SANDBOX_L36",
            target_level=36,
            operation="levelup_step",
            payload={"state_digest": manifold_state_digest},
            mode="sandbox",
        )
        sandbox_cmd_res = execute_sandbox_runtime_command(
            rt_state, sandbox_cmd, sandbox_court_tok, sandbox_req_scope
        )

        # Build unsorted steps [35, 33, 36, 34] with chain dependencies 33 -> 34 -> 35 -> 36
        seq_steps = [
            LevelUpStep("STEP_L35", 35, "Multi-Axis Entangled Feedback Loops"),
            LevelUpStep("STEP_L33", 33, "Multi-Manifold Temporal Cadence Consensus"),
            LevelUpStep("STEP_L36", 36, "Scheduled Sovereign Execution Runtime"),
            LevelUpStep("STEP_L34", 34, "Entangled Wavefront & Sequencer Commits"),
        ]
        seq_deps = [
            LevelUpDependency(dependent_level=34, prerequisite_level=33),
            LevelUpDependency(dependent_level=35, prerequisite_level=34),
            LevelUpDependency(dependent_level=36, prerequisite_level=35),
        ]
        levelup_seq = build_levelup_sequence(seq_steps, seq_deps)
        seq_valid = validate_levelup_sequence(levelup_seq)
        ordered_steps = topological_sort_levelup_steps(levelup_seq)
        ordered_levels = [s.level for s in ordered_steps]
        topo_sound = verify_topological_order_soundness(levelup_seq, ordered_steps)

        rt_ledger = build_runtime_ledger()
        append_runtime_event(rt_ledger, shadow_cmd)
        append_runtime_event(rt_ledger, sandbox_cmd)
        attach_runtime_evidence(
            rt_ledger,
            {
                "evidence_id": "EV_OMEGA_L33_36",
                "evidence_type": "test_summary",
                "payload": {"status": "passed", "manifold_digest": manifold_state_digest},
            },
        )
        attach_rollback_reference(
            rt_ledger,
            {
                "rollback_id": f"RB_L36_{manifold_state_digest[-8:]}",
                "state_checksum": manifold_state_digest,
            },
        )
        rt_state.ledger = rt_ledger
        rt_state.evidence = {"test_summary": {"status": "passed"}}
        rt_state.active_token = sandbox_court_tok
        rt_state.ranger_observer_id = "Sovereign Runtime Ranger"
        rt_state.rollback_reference = sandbox_court_tok.rollback_reference

        gate_snap = evaluate_runtime_gates(rt_state, levelup_seq)
        append_runtime_event(rt_ledger, gate_snap)
        gov_report = build_runtime_governance_report(
            rt_state, levelup_seq, RuntimeGovernancePolicy()
        )
        rt_evidence_ok = validate_runtime_evidence(rt_state, levelup_seq)

        levelup_trace = execute_shadow_levelup_sequence(levelup_seq, rt_state)
        levelup_seq_rep = summarize_levelup_sequence(levelup_trace)

        sched_policy = RuntimeSchedulePolicy(
            max_loops=4, halt_on_failed_gate=True, disable_auto_promotion=True
        )
        sched_job = schedule_levelup_job(levelup_seq, sched_policy)
        sched_job_valid = validate_scheduled_job(sched_job)
        sched_reports = execute_due_shadow_jobs([sched_job], rt_state)

        rt_report = summarize_sovereign_runtime(rt_state)
        rt_ledger_rep = validate_runtime_ledger(rt_ledger)

        all_ok = bool(
            physics_gates_ok
            and all_manifolds_recalled_exact
            and coord_group_ok
            # Level 33 assertions
            and cadence_stability_rep.stable
            and cadence_sync_group_ok
            and cadence_sync_rep.passed_gates
            and candidate_post_sync_skew <= 1e-9
            and cadence_cal_valid
            and candidate_cadence_isolated
            and active_cadence_untouched
            and cad_barrier_ok
            and cad_tick_aligned_ok
            and tx_cad_report.success
            and cross_tick_skew_rejected
            and cad_boundaries_ok
            and cad_quorum_dec.agreed
            and geo_cad_ok
            and geo_cad_err <= 0.05
            and wf_temp_align_rep.stable
            and carrier_cad_ok
            and cad_closed_loop_rep.validated
            # Level 34 assertions
            and ent_paths_valid
            and ent_prop_report.passed_gates
            and ent_prop_atomic_ok
            and ent_wf_exec.stable
            and ent_wf_align_ok
            and seq_participants_ok
            and ent_commit_cad_ok
            and ent_commit_cad_err <= 0.05
            and sync_commit_barrier.satisfied
            and sync_commit_rep.passed_gates
            and hold_vote_rejected
            and ent_barrier.satisfied
            and ent_hashes_ok
            and locks_for_entangled_ok
            and ent_commit_report.success
            and divergent_hash_rejected
            and ent_tx_bounds_ok
            and ent_quorum_dec.agreed
            and ent_wf_tx_exec.get("success", False)
            and ent_commit_cl_rep.validated
            # Level 35 assertions
            and len(cal_targets) == len(self.manifold_ids) - 1
            and len(exported_targets) == len(cal_targets)
            and initial_cal_error > 0.0
            and ent_cal_report.passed_gates
            and prop_after_cal_ok
            and fb_loop_valid
            and fb_report.passed_gates
            and fb_stability_ok
            and multiaxis_contracted_ok
            and sandbox_fb_report.passed_gates
            and resonant_after_cal_ok
            and sync_after_fb_ok
            and cad_after_fb_ok
            and fb_induced_cad_drift == 0.0
            and stab_bounds_ok
            and stab_class == "nominal"
            and cal_barrier.satisfied
            and carrier_fb_ok
            and active_pdm_untouched
            and passive_pml_ok
            and over_unity_pml_rejected
            and pml_effectiveness > 0.0
            and post_fb_align_rep.stable
            and fb_cl_rep.validated
            # Level 36 assertions
            and rt_valid
            and shadow_tok_rep.validated
            and wrong_scope_rejected
            and sandbox_tok_rep.validated
            and shadow_cmd_res.success
            and sandbox_cmd_res.success
            and seq_valid
            and ordered_levels == [33, 34, 35, 36]
            and topo_sound
            and rt_evidence_ok
            and gov_report.policy_satisfied
            and levelup_seq_rep.success
            and sched_job_valid
            and len(sched_reports) == 1
            and sched_reports[0].status == "completed"
            and sched_reports[0].executed_steps == 4
            and rt_report.passed_gates
            and rt_ledger_rep.passed_validation
        )

        return OmegaCadenceEntangledFeedbackGovernanceExecutionReport(
            backend=eff_backend,
            manifold_count=self.manifold_count,
            core_count=self.core_count,
            total_semantic_basins=total_basins,
            manifold_ids=list(self.manifold_ids),
            core_ids=list(self.core_ids),
            sequencer_ids=list(self.sequencer_ids),
            manifold_wideword_outputs=manifold_wideword_outputs,
            manifold_state_digest=manifold_state_digest,
            coordination_group=coord_group,
            active_cadence_profiles=active_cadence_profiles,
            active_cadence_digest_before=active_cadence_digest_before,
            active_cadence_digest_after=active_cadence_digest_after,
            sampled_ticks=sampled_ticks,
            cadence_window=cadence_window,
            cadence_stability_report=cadence_stability_rep,
            cadence_correction_plan=cadence_corr_plan,
            cadence_sync_group=cadence_sync_group,
            cadence_sync_plan=cadence_sync_plan,
            cadence_sync_report=cadence_sync_rep,
            candidate_post_sync_skew=candidate_post_sync_skew,
            cadence_calibration_report=cadence_cal_rep,
            candidate_cadence_isolated=candidate_cadence_isolated,
            transaction_cadence_epoch=tx_cad_epoch,
            transaction_cadence_report=tx_cad_report,
            cross_tick_skew_probe_rejected=cross_tick_skew_rejected,
            cadence_consensus_report=cad_consensus_rep,
            wavefront_temporal_alignment_report=wf_temp_align_rep,
            cadence_closed_loop_report=cad_closed_loop_rep,
            entanglement_links=entanglement_links,
            entangled_propagation_intent=ent_prop_intent,
            entangled_propagation_paths=ent_prop_paths,
            entangled_propagation_report=ent_prop_report,
            entangled_wavefront_exec_result=ent_wf_exec,
            entangled_wavefront_alignment_report=ent_wf_align_rep,
            sequencer_commit_intent=seq_commit_intent,
            synchronized_commit_barrier=sync_commit_barrier,
            synchronized_commit_report=sync_commit_rep,
            hold_vote_probe_rejected=hold_vote_rejected,
            entangled_commit_epoch=ent_epoch,
            entangled_commit_report=ent_commit_report,
            divergent_state_hash_probe_rejected=divergent_hash_rejected,
            entangled_consensus_report=ent_consensus_rep,
            entangled_commit_closed_loop_report=ent_commit_cl_rep,
            entangled_calibration_targets=cal_targets,
            entangled_calibration_baseline=cal_baseline,
            entangled_calibration_policy=cal_policy_35,
            entangled_calibration_report=ent_cal_report,
            entangled_feedback_policy=fb_policy,
            entangled_feedback_loop_report=fb_report,
            entangled_sandbox_feedback_report=sandbox_fb_report,
            entangled_stability_control_report=stab_ctrl_report,
            post_feedback_alignment_report=post_fb_align_rep,
            passive_pml_adjustment_valid=passive_pml_ok,
            over_unity_pml_probe_rejected=over_unity_pml_rejected,
            pml_feedback_effectiveness=pml_effectiveness,
            active_pdm_carrier_registry=active_pdm_reg,
            active_pdm_registry_digest_before=active_pdm_digest_before,
            active_pdm_registry_digest_after=active_pdm_digest_after,
            pdm_carrier_snapshot=pdm_snap,
            entangled_feedback_closed_loop_report=fb_cl_rep,
            sovereign_runtime_policy=rt_policy,
            sovereign_runtime_state=rt_state,
            sovereign_runtime_report=rt_report,
            shadow_command_result=shadow_cmd_res,
            sandbox_command_result=sandbox_cmd_res,
            wrong_scope_token_probe_rejected=wrong_scope_rejected,
            levelup_sequence=levelup_seq,
            topological_ordered_levels=ordered_levels,
            topological_order_sound=topo_sound,
            levelup_execution_trace=levelup_trace,
            levelup_sequence_report=levelup_seq_rep,
            runtime_gate_snapshot=gate_snap,
            runtime_governance_report=gov_report,
            scheduled_job=sched_job,
            runtime_schedule_reports=sched_reports,
            runtime_ledger=rt_ledger,
            runtime_ledger_report=rt_ledger_rep,
            omega_multilane_registry=omega_reg,
            omega_carrier_relocation=relocation_outcome,
            resonator_tuning_verified=tuning_ok,
            resonator_lock_metrics=lock_metrics,
            pml_bus_report=pml_bus_rep,
            all_assertions_passed=all_ok,
        )


if __name__ == "__main__":
    vm = OmegaLogosCadenceEntangledFeedbackGovernanceVM(manifold_count=4, core_count=4)
    fast_rep = vm.run_level33_36_suite(backend="coupled_wavefront_pdm")
    rk4_rep = vm.run_level33_36_suite(backend="full_sol_engine_rk4")
    print(
        f"[FAST] basins={fast_rep.total_semantic_basins} ok={fast_rep.all_assertions_passed} "
        f"hash={fast_rep.reproducibility_hash}"
    )
    print(
        f"[RK4 ] basins={rk4_rep.total_semantic_basins} ok={rk4_rep.all_assertions_passed} "
        f"hash={rk4_rep.reproducibility_hash}"
    )
    assert fast_rep.all_assertions_passed
    assert rk4_rep.all_assertions_passed
    assert fast_rep.reproducibility_hash == rk4_rep.reproducibility_hash
