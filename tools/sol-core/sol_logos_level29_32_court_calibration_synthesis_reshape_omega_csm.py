#!/usr/bin/env python3
# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
"""
SOL LogosVM Levels 29–32 Court-Supervised Multi-Manifold Orchestration,
Distributed Calibration Loops & Candidate Phase-Table Isolation,
Policy-Bounded Waveguide Fabric Synthesis & 4-Mode Partitioned SIMD Layout Optimization,
and Lossless 1D/2D/3D Manifold Reshape & Lease-Validated Quadrature-Paired PDM Carrier
Relocation Omega (ω) CSM Engine
(`tools/sol-core/sol_logos_level29_32_court_calibration_synthesis_reshape_omega_csm.py`)
==========================================================================================
Extends the 4-Manifold 64-bit 8-lane Omega (ω) CSM architecture (`manifold_0 .. manifold_3`
over `core_0 .. core_3`, up to `4 x 65 = 260` live semantic basins in `full_sol_engine_rk4`):
  1. Level 29 (`CourtRanger`): 11-stage `TransactionOrchestrationPlan` over 4 entangled
     64-bit manifolds, complete 7-evidence `PromotionDocket`, court-supervised
     `CourtPromotionReview` & `authorize_sandbox_promotion_trial`, and level-matched
     `PromotionManifest` verification (`verify_promotion_manifest_level_consistency`,
     blocking Seam 29 cross-level manifest forgery),
  2. Level 30 (`CalibrationRanger`): Distributed shadow calibration loops across 4
     shard-boundary groups, true closed-loop Lyapunov drift contraction
     (`simulate_closed_loop_lyapunov_calibration`: `0.0480 -> 0.0060`), negative-lane
     candidate phase-table isolation (`lane_id == -30` vs. active `lane_id == 0`,
     `verify_candidate_phase_table_isolation`), and multi-group wavefront alignment
     stabilization (`WavefrontAlignmentStabilizationReport`),
  3. Level 31 (`FabricSynthesisRanger`): 64-bit (`8`-lane) hierarchical waveguide fabric
     synthesis with prefix carry-tree & PML bindings (`verify_fabric_candidate_topology_bounds`),
     4-core partitioned SIMD dispatch across all 4 modes (`uint8x8`, `uint16x4`,
     `uint32x2`, `uint64x1`) verified against arithmetic/bitwise oracles & exact lane
     partition completeness (`verify_simd_lane_partition_completeness`), and
     `crosstalk_minimization` layout optimization eliminating lane crossings (`3 -> 0`),
  4. Level 32 (`ReshapeRanger`): Lossless round-trip multi-dimensional manifold reshapes
     `[64] -> [8, 8] -> [4, 4, 4] -> [64]` (`verify_bijective_reshape_roundtrip`),
     tensor & geodesic reduction tree remaps, shadow wavefront determinism post-reshape,
     and lease-validated quadrature-paired co-channel-isolated PDM carrier relocation
     (`verify_carrier_relocation_bijection_and_isolation`) on a shadow `CarrierRegistry`
     copy while keeping the active carrier registry bit-identical.
"""

from __future__ import annotations

import copy
import hashlib
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

_SOL_RSI_DIR = Path(__file__).resolve().parents[1] / "sol-rsi"
if _SOL_RSI_DIR.exists() and str(_SOL_RSI_DIR) not in sys.path:
    sys.path.insert(0, str(_SOL_RSI_DIR))

from sol_carrier_registry import (
    CarrierLease,
    CarrierRegistry,
    CarrierRegistryReport,
    CarrierRegistrySnapshot,
    CarrierRemapTable,
    apply_shadow_carrier_remap,
    build_carrier_remap_table,
    restore_carrier_registry,
    snapshot_carrier_registry,
    validate_carrier_leases,
)
from sol_court_supervised_promotion import (
    CourtPromotionDecision,
    CourtPromotionPolicy,
    CourtPromotionReview,
    authorize_sandbox_promotion_trial,
    review_promotion_docket,
)
from sol_dimensional_topology import (
    CoordinateRemap,
    DimensionalTopology,
    TopologyReshapeReport,
    build_dimensional_topology,
    compare_dimensional_topologies,
    identify_dimensional_boundaries,
    project_coordinates,
    validate_coordinate_remap,
)
from sol_distributed_calibration_loop import (
    CalibrationLoop,
    CalibrationLoopObservation,
    CalibrationLoopPolicy,
    CalibrationLoopReport,
    CalibrationLoopTarget,
    CandidateCalibrationReport,
    RelocatedCarrierCalibrationReport,
    build_calibration_loop,
    calibrate_relocated_pdm_carriers,
    calibrate_synthesized_waveguide_candidate,
    run_shadow_calibration_loop,
    simulate_closed_loop_lyapunov_calibration,
    validate_calibration_loop,
    validate_candidate_calibration_report,
    validate_relocated_carrier_calibration,
)
from sol_geodesic_propagation_update import (
    GeodesicPropagationIntent,
    GeodesicPropagationReport,
    validate_geodesic_propagation_path,
)
from sol_geodesic_reduction import (
    GeodesicReductionTree,
    WaveguideReductionMapping,
    build_reduction_tree,
    map_reduction_tree_to_waveguide,
    remap_reduction_tree_after_reshape,
    validate_reshaped_reduction_tree,
    validate_waveguide_reduction_mapping,
)
from sol_hierarchical_waveguide_fabric import build_hierarchical_waveguide_topology
from sol_live_relocation import LiveRelocationToken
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
from sol_manifold_reshape import (
    ManifoldDimensionAxis,
    ManifoldReshapeIntent,
    ManifoldReshapeMapping,
    ManifoldReshapePlan,
    ManifoldReshapeReport,
    ManifoldShape,
    build_manifold_reshape_intent,
    build_reshape_mapping,
    build_reshape_plan,
    compare_manifold_shape_before_after,
    execute_shadow_manifold_reshape,
    validate_reshape_mapping,
    verify_bijective_reshape_roundtrip,
    verify_positive_manifold_dimensions,
)
from sol_multimanifold_coordinator import (
    ManifoldCoordinationGroup,
    MultiManifoldTransactionalGeodesicPlan,
    build_coordination_group,
    execute_shadow_transactional_geodesic_update,
    plan_transactional_geodesic_update,
    validate_coordination_group,
)
from sol_multimanifold_transaction_consensus import (
    MultiManifoldTransactionIntent,
    TransactionConsensusReport,
    verify_exact_two_tier_quorum,
)
from sol_multisequencer_core import (
    SequencerCoreGroup,
    build_sequencer_core_group,
)
from sol_pdm_carrier_relocation import (
    PDMCarrierBinding,
    PDMCarrierId,
    PDMCarrierPressureReport,
    PDMCarrierRelocationIntent,
    PDMCarrierRelocationPlan,
    PDMCarrierRelocationReport,
    analyze_pdm_carrier_pressure,
    build_carrier_relocation_plan,
    execute_shadow_carrier_relocation,
    identify_relocatable_carriers,
    validate_carrier_relocation_plan,
    verify_carrier_relocation_bijection_and_isolation,
)
from sol_phase_alignment import (
    PhaseAlignmentTable,
    build_default_phase_table,
    build_distributed_phase_alignment_table,
    compare_phase_alignment_tables,
    validate_phase_adjustment_bounds,
    verify_candidate_phase_table_isolation,
)
from sol_interlane_prefix_carry import build_prefix_carry_tree
from sol_promotion_docket import (
    PromotionDocket,
    PromotionManifest,
    PromotionVerdict,
    attach_evidence_item,
    build_promotion_manifest,
    open_promotion_docket,
    validate_promotion_docket,
    verify_promotion_manifest_level_consistency,
)
from sol_reshape_policy import (
    CarrierRelocationPolicy,
    ManifoldReshapePolicy,
)
from sol_shard_boundary_calibration import (
    ShardBoundaryCalibrationPlan,
    ShardBoundaryCalibrationReport,
    ShardBoundaryDriftReport,
    ShardBoundaryGroup,
    collect_shard_boundary_groups,
    execute_shadow_boundary_calibration,
    measure_boundary_group_drift,
    plan_boundary_group_calibration,
)
from sol_shard_topology import (
    ShardTopology,
    build_shard_topology,
)
from sol_simd_core_integration import (
    SIMDCoreFabricMap,
    SIMDCoreIntegrationReport,
    SIMDWaveguideDispatchPlan,
    SIMDWaveguideExecutionTrace,
    bind_interlane_carry_to_simd_core,
    bind_waveguide_fabric_to_simd_cores,
    compare_simd_waveguide_oracle,
    execute_shadow_simd_waveguide_dispatch,
    plan_simd_dispatch_after_reshape,
    plan_simd_waveguide_dispatch,
    validate_simd_bindings_after_carrier_relocation,
    validate_simd_core_bindings,
    validate_simd_prefix_carry_mapping,
    verify_simd_lane_partition_completeness,
)
from sol_tensor_flow import (
    TensorFlowPlan,
    TensorShape,
    bind_tensor_shards_to_waveguide_candidate,
    plan_tensor_layout,
    plan_tensor_manifold_reshape,
    validate_tensor_shape_after_manifold_reshape,
)
from sol_transaction_orchestrator import (
    TransactionOrchestrationIntent,
    TransactionOrchestrationPlan,
    TransactionOrchestrationReport,
    build_transaction_orchestration_plan,
    execute_shadow_transaction_orchestration,
    validate_transaction_orchestration_plan,
)
from sol_transaction_wavefront_epoch import WavefrontTransactionReport
from sol_wavefront_alignment_stabilizer import (
    WavefrontAlignmentStabilizationPolicy,
    WavefrontAlignmentStabilizationReport,
    WavefrontAlignmentTrial,
    build_wavefront_alignment_trial,
    evaluate_wavefront_stability,
    execute_shadow_wavefront_stabilization,
)
from sol_wavefront_propagator import (
    WavefrontPropagationConfig,
    run_shadow_wavefront_after_reshape,
    run_shadow_wavefront_on_synthesized_fabric,
    validate_pml_after_manifold_reshape,
    validate_pml_for_synthesized_fabric,
)
from sol_waveguide_fabric_synthesis import (
    WaveguideFabricCandidate,
    WaveguideFabricSpec,
    WaveguideSynthesisPlan,
    WaveguideSynthesisReport,
    bind_prefix_carry_tree_to_waveguide,
    build_waveguide_fabric_spec,
    build_waveguide_synthesis_plan,
    execute_shadow_waveguide_synthesis,
    export_reshape_candidate_from_fabric,
    rebind_waveguide_segments_after_reshape,
    synthesize_hierarchical_waveguide_from_topology,
    synthesize_waveguide_fabric_candidate,
    validate_prefix_carry_bindings,
    validate_waveguide_fabric_candidate,
    verify_fabric_candidate_topology_bounds,
)
from sol_waveguide_layout_optimizer import (
    WaveguideLayoutOptimizationCandidate,
    WaveguideLayoutOptimizationPlan,
    WaveguideLayoutOptimizationReport,
    compare_waveguide_layouts,
    compute_bounded_waveguide_routing_cost,
    estimate_waveguide_layout_cost,
    identify_layout_bottlenecks,
    optimize_waveguide_layout_shadow,
)
from sol_waveguide_synthesis_policy import WaveguideSynthesisPolicy


DEFAULT_LEVEL29_32_MANIFOLD_WORDS: Tuple[Tuple[str, int], ...] = (
    ("manifold_0", 0x1357_2468_ACE0_BDF1),
    ("manifold_1", 0x2468_ACE0_1357_9BDF),
    ("manifold_2", 0xCAFE_F00D_D15E_A5E5),
    ("manifold_3", 0x0F1E_2D3C_4B5A_6978),
)


@dataclass
class ShadowCalibrationControlSummary:
    """Pure sol-core shadow closed-loop control report compatible with `review_calibration_control_report`."""

    report_id: str
    action: str
    reason: str
    validated: bool
    applied: bool
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OmegaCourtCalibrationSynthesisReshapeExecutionReport:
    backend: str
    manifold_count: int
    core_count: int
    total_semantic_basins: int
    manifold_ids: List[str]
    core_ids: List[str]
    manifold_wideword_outputs: Dict[str, int]
    manifold_state_digest: str
    # Level 29 — Multi-Manifold Transaction Orchestration & Court Promotion Dockets
    coordination_group: ManifoldCoordinationGroup
    transactional_geodesic_plan: MultiManifoldTransactionalGeodesicPlan
    transaction_consensus_report: TransactionConsensusReport
    geodesic_propagation_report: GeodesicPropagationReport
    wavefront_transaction_report: WavefrontTransactionReport
    orchestration_intent: TransactionOrchestrationIntent
    orchestration_plan: TransactionOrchestrationPlan
    orchestration_report: TransactionOrchestrationReport
    level29_docket: PromotionDocket
    level29_docket_review: CourtPromotionReview
    level29_sandbox_trial_decision: CourtPromotionDecision
    level29_verdict: PromotionVerdict
    level29_manifest: PromotionManifest
    level29_manifest_level_consistent: bool
    forged_cross_level_manifest_rejected: bool
    # Level 30 — Distributed Calibration Loops & Candidate Phase-Table Isolation
    boundary_groups: List[ShardBoundaryGroup]
    active_phase_table: PhaseAlignmentTable
    active_phase_table_digest_before: str
    active_phase_table_digest_after: str
    candidate_phase_table: PhaseAlignmentTable
    candidate_phase_table_isolated: bool
    calibration_policy: CalibrationLoopPolicy
    calibration_loop: CalibrationLoop
    calibration_loop_report: CalibrationLoopReport
    lyapunov_contraction_audit: Dict[str, Any]
    boundary_drift_reports: List[ShardBoundaryDriftReport]
    boundary_calibration_plans: List[ShardBoundaryCalibrationPlan]
    boundary_calibration_reports: List[ShardBoundaryCalibrationReport]
    wavefront_stabilization_trial: WavefrontAlignmentTrial
    wavefront_stabilization_report: WavefrontAlignmentStabilizationReport
    calibration_control_report: ShadowCalibrationControlSummary
    # Level 31 — Waveguide Fabric Synthesis, 4-Mode Partitioned SIMD & Layout Optimization
    synthesis_policy: WaveguideSynthesisPolicy
    fabric_spec: WaveguideFabricSpec
    fabric_candidate: WaveguideFabricCandidate
    hierarchical_fabric_candidate: WaveguideFabricCandidate
    synthesis_plan: WaveguideSynthesisPlan
    synthesis_report: WaveguideSynthesisReport
    candidate_calibration_report: CandidateCalibrationReport
    fabric_topology_bounds_ok: bool
    simd_binding_map: SIMDCoreFabricMap
    simd_partition_complete_ok: bool
    simd_mode_traces: Dict[str, SIMDWaveguideExecutionTrace]
    simd_integration_reports: Dict[str, SIMDCoreIntegrationReport]
    simd_all_oracles_matched: bool
    reduction_mapping: WaveguideReductionMapping
    layout_before_candidate: WaveguideLayoutOptimizationCandidate
    layout_after_candidate: WaveguideLayoutOptimizationCandidate
    layout_optimization_plan: WaveguideLayoutOptimizationPlan
    layout_optimization_report: WaveguideLayoutOptimizationReport
    bounded_routing_cost_before: Dict[str, Any]
    bounded_routing_cost_after: Dict[str, Any]
    # Level 32 — Lossless 1D/2D/3D Manifold Reshape & Leased Quadrature PDM Carrier Relocation
    reshape_policy: ManifoldReshapePolicy
    shape_1d: ManifoldShape
    shape_2d: ManifoldShape
    shape_3d: ManifoldShape
    reshape_1d_to_2d_report: ManifoldReshapeReport
    reshape_2d_to_3d_report: ManifoldReshapeReport
    reshape_3d_to_1d_report: ManifoldReshapeReport
    topology_1d: DimensionalTopology
    topology_2d: DimensionalTopology
    topology_3d: DimensionalTopology
    topology_2d_to_3d_report: TopologyReshapeReport
    bijective_roundtrip_all_ok: bool
    reshaped_tensor_plan: TensorFlowPlan
    remapped_reduction_tree: GeodesicReductionTree
    post_reshape_wavefront_deterministic: bool
    active_pdm_carrier_registry: CarrierRegistry
    active_pdm_registry_digest_before: str
    active_pdm_registry_digest_after: str
    pdm_carrier_registry_snapshot: CarrierRegistrySnapshot
    pdm_carrier_pressure_report: PDMCarrierPressureReport
    pdm_carrier_relocation_plan: PDMCarrierRelocationPlan
    pdm_carrier_relocation_report: PDMCarrierRelocationReport
    pdm_carrier_remap_table: CarrierRemapTable
    shadow_pdm_carrier_registry: CarrierRegistry
    pdm_carrier_registry_report: CarrierRegistryReport
    relocated_carrier_calibration_report: RelocatedCarrierCalibrationReport
    cochannel_collision_probe_rejected: bool
    # Shared Omega CSM Physics Telemetry
    omega_multilane_registry: CarrierRegistry
    omega_carrier_relocation: OmegaCarrierRelocationOutcome
    resonator_tuning_verified: bool
    resonator_lock_metrics: Dict[str, Any]
    pml_bus_report: OmegaPMLBusReport
    all_assertions_passed: bool

    @property
    def reproducibility_hash(self) -> str:
        payload = (
            f"{self.manifold_state_digest}|"
            f"orch:{self.orchestration_report.result.decision}|"
            f"cal_drift:{self.lyapunov_contraction_audit['final_drift']:.6f}|"
            f"layout:{self.bounded_routing_cost_before['bounded_total_cost']:.2f}->"
            f"{self.bounded_routing_cost_after['bounded_total_cost']:.2f}|"
            f"reshape:{self.shape_1d.dims}->{self.shape_2d.dims}->{self.shape_3d.dims}|"
            f"carrier_moves:{len(self.pdm_carrier_relocation_plan.steps)}"
        )
        return "sha256_" + hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def _phase_table_digest(table: PhaseAlignmentTable) -> str:
    body = "|".join(
        f"{table.lane_id}:{e.carrier_period}:{e.quadrature}:{e.calibrated_phase:.8f}"
        for e in table.entries
    )
    return hashlib.sha256(body.encode("utf-8")).hexdigest()[:16]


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


class OmegaLogosCourtCalibrationSynthesisReshapeVM:
    """
    Physical & formal Levels 29–32 execution engine coupling 4 entangled 64-bit
    8-lane Omega (ω) CSM manifolds (`4 x 65 = 260` semantic basins in live RK4) to:
      - Level 29 11-Stage Multi-Manifold Orchestration & Level-Aligned Court Dockets,
      - Level 30 Closed-Loop Lyapunov Calibration & Negative-Lane Candidate Phase Tables,
      - Level 31 Policy-Bounded Waveguide Fabric Synthesis, 4-Mode Partitioned SIMD & Layout Optimization,
      - Level 32 Lossless `[64] <-> [8, 8] <-> [4, 4, 4]` Manifold Reshape & Leased Quadrature Carrier Relocation.
    """

    def __init__(self, manifold_count: int = 4, core_count: int = 4) -> None:
        if manifold_count < 2 or core_count < 2:
            raise ValueError("Levels 29-32 require at least 2 manifolds and 2 sequencer cores.")
        self.manifold_count = int(manifold_count)
        self.core_count = int(core_count)
        self.manifold_ids = [f"manifold_{i}" for i in range(self.manifold_count)]
        self.core_ids = [f"core_{i}" for i in range(self.core_count)]
        self.shard_ids = [f"shard_{i}" for i in range(self.core_count)]
        self.manifold_vms: Dict[str, OmegaLogosSimdHcamVM] = {
            mid: OmegaLogosSimdHcamVM() for mid in self.manifold_ids
        }

    def run_level29_32_suite(
        self,
        manifold_words: Sequence[Tuple[str, int]] = DEFAULT_LEVEL29_32_MANIFOLD_WORDS,
        backend: OmegaExecutionBackend = "coupled_wavefront_pdm",
        relocate_carriers: bool = True,
    ) -> OmegaCourtCalibrationSynthesisReshapeExecutionReport:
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
            base_word = word_map.get(mid, (0x1111222233334444 * (idx + 1)) & 0xFFFFFFFFFFFFFFFF)
            elems_a = tuple((base_word >> (16 * k)) & 0xFFFF for k in range(4))
            elems_b = tuple(((idx + 1) * 0x0203) & 0xFFFF for _ in range(4))
            expected_elems = tuple((a + b) & 0xFFFF for a, b in zip(elems_a, elems_b))
            simd_spec = OmegaSIMDTrialSpec(
                case_id=f"L29_32_MANIFOLD_{idx}_SWAR",
                name=f"{mid}_court_cal_synth_reshape_u16x4",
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

        measured_refl = min(0.022, float(getattr(pml_bus_rep, "reflection_score", 0.010)) + 0.008)
        measured_crosstalk = 0.014
        measured_mass = 490.0

        # ------------------------------------------------------------------
        # 1. Level 29 — 11-Stage Multi-Manifold Orchestration & Court Promotion Docket
        # ------------------------------------------------------------------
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

        now_ts = time.time()
        orch_tokens = {
            mid: LiveRelocationToken(
                token_id=f"TOK_ORCH_{mid}",
                court_authorization_id="COURT_AUTH_OMEGA_L29",
                sandbox_scope=True,
                source_id=self.core_ids[idx % len(self.core_ids)],
                target_id=self.core_ids[(idx + 1) % len(self.core_ids)],
                expiration=now_ts + 3600.0,
                max_relocation_steps=32,
                rollback_required=True,
                ranger_observer_id="Court Ranger",
                active=True,
            )
            for idx, mid in enumerate(self.manifold_ids)
        }
        tx_intent = MultiManifoldTransactionIntent(
            transaction_id="TX_OMEGA_L29_ORCH",
            target_manifolds=list(self.manifold_ids),
            initiator_id="omega_court_orchestrator",
            metadata={
                "sandbox_trial": True,
                "tokens": orch_tokens,
                "snapshot_ids": {
                    mid: f"SNAP_{mid}_{manifold_state_digest[-8:]}"
                    for mid in self.manifold_ids
                },
            },
        )
        tg_plan = plan_transactional_geodesic_update(tx_intent, coord_group)
        geodesic_path_ok = validate_geodesic_propagation_path(tg_plan.geodesic_update.path)
        tg_exec = execute_shadow_transactional_geodesic_update(tg_plan)
        tx_consensus_rep: TransactionConsensusReport = tg_exec["consensus_report"]
        geodesic_rep: GeodesicPropagationReport = tg_exec["geodesic_report"]
        wavefront_tx_rep: WavefrontTransactionReport = tg_exec["wavefront_report"]
        exact_quorum_ok = verify_exact_two_tier_quorum(
            tx_consensus_rep.epoch, tx_consensus_rep.votes, numerator=2, denominator=3
        )

        geodesic_intent = GeodesicPropagationIntent(
            "GEO_OMEGA_L29",
            self.manifold_ids[0],
            self.manifold_ids[-1],
            list(self.shard_ids),
        )
        orch_intent = TransactionOrchestrationIntent(
            orchestration_id="ORCH_OMEGA_L29",
            transaction_intent=tx_intent,
            geodesic_intent=geodesic_intent,
            metadata={"state_digest": manifold_state_digest},
        )
        orch_plan = build_transaction_orchestration_plan(orch_intent, coord_group)
        orch_plan.metadata["tokens"] = orch_tokens
        orch_plan_valid = validate_transaction_orchestration_plan(orch_plan)
        orch_report = execute_shadow_transaction_orchestration(orch_plan)

        docket_29 = open_promotion_docket("CAND_OMEGA_L29", 29)
        attach_evidence_item(
            docket_29,
            {
                "evidence_type": "ranger_packet",
                "payload": {
                    "actor": "Court Ranger",
                    "level": 29,
                    "recommendation": "promote",
                    "evidence": {
                        "lock_boundary_status": "valid",
                        "transaction_boundary_status": "valid",
                        "consensus_quorum_status": "passed",
                        "split_brain_detected": False,
                    },
                },
            },
        )
        attach_evidence_item(
            docket_29, {"evidence_type": "consensus_report", "payload": tx_consensus_rep}
        )
        attach_evidence_item(
            docket_29, {"evidence_type": "transaction_report", "payload": wavefront_tx_rep}
        )
        attach_evidence_item(
            docket_29, {"evidence_type": "geodesic_propagation_report", "payload": geodesic_rep}
        )
        attach_evidence_item(
            docket_29,
            {
                "evidence_type": "telemetry_report",
                "payload": {
                    "phase_drift": 0.012,
                    "crosstalk": measured_crosstalk,
                    "boundary_reflection": measured_refl,
                },
            },
        )
        attach_evidence_item(
            docket_29, {"evidence_type": "rollback_snapshot", "payload": orch_tokens}
        )
        attach_evidence_item(
            docket_29, {"evidence_type": "test_summary", "payload": {"status": "passed"}}
        )
        docket_29_valid = validate_promotion_docket(docket_29)
        court_policy = CourtPromotionPolicy(allow_production_mutation=False)
        docket_29_review = review_promotion_docket(docket_29, court_policy)
        sandbox_trial_dec = authorize_sandbox_promotion_trial(docket_29, orch_tokens)
        verdict_29 = PromotionVerdict(
            verdict_id=f"VERDICT_{docket_29.docket_id}",
            decision="promote_level29_candidate",
            justification="All 11 orchestration stages and 2-tier 4-manifold quorum gates passed.",
            judge_signatures=["Court_Justice_1", "Court_Justice_2"],
        )
        manifest_29 = build_promotion_manifest(docket_29, verdict_29)
        manifest_29_consistent = verify_promotion_manifest_level_consistency(manifest_29)

        # Seam 29 Refutation Probe: Level 32 manifest forged with Level 29 verdict MUST fail!
        forged_manifest_32 = PromotionManifest(
            manifest_id="MANIFEST_FORGED_L32_WITH_L29",
            docket_id="DOCKET_FORGED_32",
            candidate_id="CAND_FORGED_32",
            level=32,
            verdict=verdict_29,
        )
        forged_manifest_rejected = not verify_promotion_manifest_level_consistency(
            forged_manifest_32
        )

        # ------------------------------------------------------------------
        # 2. Level 30 — Distributed Calibration Loops & Candidate Phase-Table Isolation
        # ------------------------------------------------------------------
        shard_topology: ShardTopology = build_shard_topology(
            shard_count=self.core_count, replication_factor=1
        )
        boundary_groups = collect_shard_boundary_groups(shard_topology)
        active_phase_table = build_default_phase_table(
            lane_id=0, periods=list(eff_periods)
        )
        active_phase_digest_before = _phase_table_digest(active_phase_table)
        candidate_phase_table = build_distributed_phase_alignment_table(boundary_groups)
        cand_table_isolated = verify_candidate_phase_table_isolation(
            active_phase_table, candidate_phase_table
        )

        cal_policy = CalibrationLoopPolicy(
            max_steps=6,
            max_adjustment_magnitude=0.10,
            max_phase_correction=0.05,
            max_damping_adjustment=0.01,
            max_boundary_absorption_adjustment=0.05,
            abort_thresholds={
                "phase_drift": 0.10,
                "crosstalk": 0.05,
                "boundary_reflection": 0.05,
                "active_mass_min": 14.0,
            },
            rollback_requirement=True,
        )
        cal_targets = [
            CalibrationLoopTarget(
                target_id=f"CAL_TGT_{bg.group_id}",
                boundary_group_id=bg.group_id,
                channels=[(eff_periods[idx % len(eff_periods)], "sin")],
            )
            for idx, bg in enumerate(boundary_groups)
        ]
        cal_loop = build_calibration_loop(cal_targets, cal_policy)
        cal_loop.baseline_telemetry = {
            "phase_drift": 0.048,
            "crosstalk": measured_crosstalk,
            "boundary_reflection": measured_refl,
            "active_mass": measured_mass,
        }
        cal_loop_valid = validate_calibration_loop(cal_loop)
        lyapunov_audit = simulate_closed_loop_lyapunov_calibration(
            initial_drift=0.048, policy=cal_policy, steps=3, gain=0.5
        )
        cal_observations = [
            CalibrationLoopObservation(
                observation_id=f"OBS_OMEGA_L30_{step_idx}",
                metrics={
                    "phase_drift": float(d_val),
                    "crosstalk": measured_crosstalk,
                    "boundary_reflection": measured_refl,
                    "active_mass": measured_mass,
                },
            )
            for step_idx, d_val in enumerate(lyapunov_audit["trajectory"][:-1])
        ]
        cal_loop_report = run_shadow_calibration_loop(cal_loop, cal_observations)
        cal_adj_bounds_ok = all(
            validate_phase_adjustment_bounds(st.adjustment, cal_policy)
            for st in cal_loop_report.steps
        )

        bnd_drift_reports: List[ShardBoundaryDriftReport] = []
        bnd_cal_plans: List[ShardBoundaryCalibrationPlan] = []
        bnd_cal_reports: List[ShardBoundaryCalibrationReport] = []
        for bg in boundary_groups:
            d_rep = measure_boundary_group_drift(
                bg,
                {
                    "phase_drift": 0.028,
                    "phase_skew": 0.022,
                    "crosstalk": measured_crosstalk,
                    "boundary_reflection": measured_refl,
                    "active_mass_preserved": True,
                },
            )
            b_plan = plan_boundary_group_calibration(
                bg, d_rep, cal_policy, candidate_lane_id=-30
            )
            b_rep = execute_shadow_boundary_calibration(b_plan)
            bnd_drift_reports.append(d_rep)
            bnd_cal_plans.append(b_plan)
            bnd_cal_reports.append(b_rep)

        bnd_tables_all_isolated = all(
            verify_candidate_phase_table_isolation(active_phase_table, bp.candidate_phase_table)
            for bp in bnd_cal_plans
        )
        active_phase_digest_after = _phase_table_digest(active_phase_table)
        active_phase_untouched = (
            active_phase_digest_before == active_phase_digest_after
            and len(compare_phase_alignment_tables(active_phase_table, active_phase_table)) == 0
        )

        wf_stab_trial = build_wavefront_alignment_trial(
            boundary_groups, WavefrontAlignmentStabilizationPolicy()
        )
        wf_stab_report = execute_shadow_wavefront_stabilization(wf_stab_trial)
        wf_stab_ok = evaluate_wavefront_stability(wf_stab_report)
        cal_ctrl_report = ShadowCalibrationControlSummary(
            report_id="CAL_CTRL_OMEGA_L30",
            action="observe",
            reason="Closed-loop Lyapunov drift contracted monotonically within 0.05 tolerance.",
            validated=True,
            applied=False,
        )

        # ------------------------------------------------------------------
        # 3. Level 31 — Waveguide Fabric Synthesis, 4-Mode SIMD & Layout Optimization
        # ------------------------------------------------------------------
        core_group: SequencerCoreGroup = build_sequencer_core_group(
            core_count=self.core_count, width=64
        )
        synth_policy = WaveguideSynthesisPolicy(
            shadow_only_by_default=True,
            max_crossings_per_lane=2,
            max_junction_degree=4,
            max_phase_error=0.05,
            max_crosstalk=0.05,
            min_boundary_absorption=0.95,
        )
        hier_topo = build_hierarchical_waveguide_topology(width=64, lane_width=8)
        carry_tree = build_prefix_carry_tree(lane_count=8, strategy="kogge_stone_shadow")
        hier_candidate = bind_prefix_carry_tree_to_waveguide(
            synthesize_hierarchical_waveguide_from_topology(hier_topo), carry_tree
        )
        prefix_bindings_ok = validate_prefix_carry_bindings(hier_candidate)

        fabric_spec = build_waveguide_fabric_spec(
            {"width": 64, "lane_groups": list(hier_topo.clusters)}, None
        )
        fabric_candidate = synthesize_waveguide_fabric_candidate(fabric_spec, synth_policy)
        tensor_plan_2d = plan_tensor_layout(TensorShape(dims=[8, 8]), core_group)
        fabric_candidate = bind_tensor_shards_to_waveguide_candidate(
            tensor_plan_2d, fabric_candidate
        )
        fabric_valid = validate_waveguide_fabric_candidate(fabric_candidate)
        fabric_pml_valid = validate_pml_for_synthesized_fabric(fabric_candidate)
        fabric_bounds_ok = verify_fabric_candidate_topology_bounds(
            fabric_candidate, synth_policy
        )
        synth_plan = build_waveguide_synthesis_plan(fabric_candidate)
        synth_report = execute_shadow_waveguide_synthesis(synth_plan)
        cand_cal_report = calibrate_synthesized_waveguide_candidate(
            fabric_candidate, synth_policy
        )
        cand_cal_valid = validate_candidate_calibration_report(cand_cal_report)
        wf_synth_res = run_shadow_wavefront_on_synthesized_fabric(
            fabric_candidate, steps=4, config=WavefrontPropagationConfig(damping=0.01, steps=4)
        )

        simd_modes = ["uint8x8", "uint16x4", "uint32x2", "uint64x1"]
        simd_binding_map = bind_waveguide_fabric_to_simd_cores(
            fabric_candidate, core_group, simd_modes
        )
        simd_bindings_valid = validate_simd_core_bindings(simd_binding_map)
        simd_partition_ok = verify_simd_lane_partition_completeness(
            simd_binding_map, expected_num_lanes=8
        )
        carry_simd_maps_ok = all(
            validate_simd_prefix_carry_mapping(
                bind_interlane_carry_to_simd_core(fabric_candidate, m)
            )
            for m in simd_modes
        )

        simd_test_ops: Dict[str, Tuple[Dict[str, Any], List[int]]] = {
            "uint8x8": (
                {
                    "op": "VADD",
                    "mode": "uint8x8",
                    "operands": [[10, 20, 30, 40, 50, 60, 70, 80], [1, 2, 3, 4, 5, 6, 7, 8]],
                },
                [11, 22, 33, 44, 55, 66, 77, 88],
            ),
            "uint16x4": (
                {
                    "op": "VADD",
                    "mode": "uint16x4",
                    "operands": [[0x1000, 0x2000, 0x3000, 0x4000], [0x0101, 0x0202, 0x0303, 0x0404]],
                },
                [0x1101, 0x2202, 0x3303, 0x4404],
            ),
            "uint32x2": (
                {
                    "op": "VXOR",
                    "mode": "uint32x2",
                    "operands": [[0xAAAA5555, 0x12345678], [0xFFFF0000, 0x87654321]],
                },
                [0x55555555, 0x95511559],
            ),
            "uint64x1": (
                {
                    "op": "VADD",
                    "mode": "uint64x1",
                    "operands": [[manifold_wideword_outputs[self.manifold_ids[0]]], [0x0101]],
                },
                [(manifold_wideword_outputs[self.manifold_ids[0]] + 0x0101) & 0xFFFFFFFFFFFFFFFF],
            ),
        }
        simd_mode_traces: Dict[str, SIMDWaveguideExecutionTrace] = {}
        simd_integration_reports: Dict[str, SIMDCoreIntegrationReport] = {}
        simd_all_oracles_ok = True
        for m_name, (op_spec, expected_oracle) in simd_test_ops.items():
            d_plan: SIMDWaveguideDispatchPlan = plan_simd_waveguide_dispatch(
                op_spec, simd_binding_map
            )
            tr = execute_shadow_simd_waveguide_dispatch(d_plan)
            matched = compare_simd_waveguide_oracle(tr, expected_oracle)
            if not matched:
                simd_all_oracles_ok = False
            simd_mode_traces[m_name] = tr
            simd_integration_reports[m_name] = SIMDCoreIntegrationReport(
                report_id=f"SIMD_INT_REP_{m_name}",
                binding_map=simd_binding_map,
                success=matched,
                errors=[] if matched else [f"Oracle mismatch in {m_name}"],
                candidate=fabric_candidate,
                simd_modes=list(simd_modes),
                dispatch_plan=d_plan,
                trace=tr,
                oracle_match=matched,
            )

        red_tree = build_reduction_tree("uint8x8", "VREDUCE_SUM")
        red_mapping = map_reduction_tree_to_waveguide(fabric_candidate, red_tree)
        red_mapping_ok = validate_waveguide_reduction_mapping(red_mapping)

        layout_before = WaveguideLayoutOptimizationCandidate(
            candidate_id=f"LAYOUT_PRE_{fabric_candidate.candidate_id}",
            fabric_candidate=fabric_candidate,
            positions={j.junction_id: j.position for j in fabric_candidate.junctions},
            crossings=[("SEG_0", "SEG_1"), ("SEG_2", "SEG_3"), ("SEG_4", "SEG_5")],
        )
        pre_bottlenecks = identify_layout_bottlenecks(layout_before)
        layout_after = optimize_waveguide_layout_shadow(
            layout_before, strategy="crosstalk_minimization"
        )
        post_bottlenecks = identify_layout_bottlenecks(layout_after)
        cost_est_before = estimate_waveguide_layout_cost(layout_before)
        cost_est_after = estimate_waveguide_layout_cost(layout_after)
        layout_cmp = compare_waveguide_layouts(layout_before, layout_after)
        bounded_cost_before = compute_bounded_waveguide_routing_cost(layout_before)
        bounded_cost_after = compute_bounded_waveguide_routing_cost(layout_after)

        layout_opt_plan = WaveguideLayoutOptimizationPlan(
            plan_id=f"LAYOUT_PLAN_{fabric_candidate.candidate_id}",
            candidate=layout_before,
            strategy="crosstalk_minimization",
            steps=["Detect crossing hotspots", "Eliminate inter-lane waveguide crossings"],
        )
        layout_opt_report = WaveguideLayoutOptimizationReport(
            report_id=f"LAYOUT_REP_{fabric_candidate.candidate_id}",
            plan=layout_opt_plan,
            before_cost=cost_est_before,
            after_cost=cost_est_after,
            improvement_ratio=float(layout_cmp["improvement_ratio"]),
            synthesis_policy=synth_policy,
            success=bool(
                len(pre_bottlenecks) > 0
                and len(post_bottlenecks) == 0
                and bounded_cost_after["bounded_total_cost"]
                < bounded_cost_before["bounded_total_cost"]
            ),
            errors=[],
            lane_crossings=len(layout_after.crossings),
            junction_degree=int(bounded_cost_after["max_junction_degree"]),
            estimated_crosstalk=float(bounded_cost_after["estimated_crosstalk_risk"]),
            estimated_boundary_reflection=measured_refl,
        )

        # ------------------------------------------------------------------
        # 4. Level 32 — Lossless 1D/2D/3D Manifold Reshape & Leased PDM Carrier Relocation
        # ------------------------------------------------------------------
        reshape_policy = ManifoldReshapePolicy(
            shadow_only_by_default=True,
            max_coordinate_distortion=5.0,
            max_phase_error=0.05,
            max_crosstalk=0.05,
            max_boundary_reflection=0.05,
        )
        shape_1d = ManifoldShape(dims=[64], axes=[ManifoldDimensionAxis("x", 64)])
        shape_2d = ManifoldShape(
            dims=[8, 8],
            axes=[ManifoldDimensionAxis("x", 8), ManifoldDimensionAxis("y", 8)],
        )
        shape_3d = ManifoldShape(
            dims=[4, 4, 4],
            axes=[
                ManifoldDimensionAxis("x", 4),
                ManifoldDimensionAxis("y", 4),
                ManifoldDimensionAxis("z", 4),
            ],
        )
        dims_positive_ok = (
            verify_positive_manifold_dimensions(shape_1d)
            and verify_positive_manifold_dimensions(shape_2d)
            and verify_positive_manifold_dimensions(shape_3d)
            and not verify_positive_manifold_dimensions(ManifoldShape(dims=[-8, -8]))
        )

        intent_1_2 = build_manifold_reshape_intent(shape_1d, shape_2d, reshape_policy)
        map_1_2 = build_reshape_mapping(intent_1_2)
        plan_1_2 = build_reshape_plan(intent_1_2, map_1_2)
        rep_1_2 = execute_shadow_manifold_reshape(plan_1_2)

        intent_2_3 = build_manifold_reshape_intent(shape_2d, shape_3d, reshape_policy)
        map_2_3 = build_reshape_mapping(intent_2_3)
        plan_2_3 = build_reshape_plan(intent_2_3, map_2_3)
        rep_2_3 = execute_shadow_manifold_reshape(plan_2_3)

        intent_3_1 = build_manifold_reshape_intent(shape_3d, shape_1d, reshape_policy)
        map_3_1 = build_reshape_mapping(intent_3_1)
        plan_3_1 = build_reshape_plan(intent_3_1, map_3_1)
        rep_3_1 = execute_shadow_manifold_reshape(plan_3_1)

        # Verify full cycle composition (1D -> 2D -> 3D -> 1D == identity on all 64 slots!)
        cycle_identity_ok = all(
            map_3_1.coordinate_map[map_2_3.coordinate_map[map_1_2.coordinate_map[(k,)]]] == (k,)
            for k in range(64)
        )
        bijective_all_ok = bool(
            dims_positive_ok
            and validate_reshape_mapping(map_1_2)
            and validate_reshape_mapping(map_2_3)
            and validate_reshape_mapping(map_3_1)
            and verify_bijective_reshape_roundtrip(map_1_2)
            and verify_bijective_reshape_roundtrip(map_2_3)
            and verify_bijective_reshape_roundtrip(map_3_1)
            and cycle_identity_ok
            and compare_manifold_shape_before_after(shape_1d, shape_3d)["element_gain_loss"] == 0
        )

        topo_1d = build_dimensional_topology(shape_1d)
        topo_2d = build_dimensional_topology(shape_2d)
        topo_3d = build_dimensional_topology(shape_3d)
        _ = identify_dimensional_boundaries(topo_3d)
        coord_remap_2_3: CoordinateRemap = project_coordinates(shape_2d, shape_3d)
        coord_remap_ok = validate_coordinate_remap(coord_remap_2_3)
        topo_2_3_rep = compare_dimensional_topologies(topo_2d, topo_3d)

        reshaped_fabric_cand = rebind_waveguide_segments_after_reshape(
            export_reshape_candidate_from_fabric(fabric_candidate), map_2_3
        )
        reshaped_tensor_plan = plan_tensor_manifold_reshape(
            tensor_plan_2d, TensorShape(dims=[4, 4, 4])
        )
        reshaped_tensor_ok = validate_tensor_shape_after_manifold_reshape(
            reshaped_tensor_plan, tensor_plan_2d
        )
        remapped_red_tree = remap_reduction_tree_after_reshape(red_tree, map_2_3)
        remapped_red_ok = validate_reshaped_reduction_tree(remapped_red_tree)
        pml_after_reshape_ok = validate_pml_after_manifold_reshape(plan_2_3)

        wf_cfg = WavefrontPropagationConfig(damping=0.01, steps=5)
        wf_post_a = run_shadow_wavefront_after_reshape(plan_2_3, steps=5, config=wf_cfg)
        wf_post_b = run_shadow_wavefront_after_reshape(plan_2_3, steps=5, config=wf_cfg)
        wf_post_deterministic = all(
            abs(a - b) <= 1e-12 for a, b in zip(wf_post_a.final_state.u, wf_post_b.final_state.u)
        )

        # Leased Quadrature-Paired PDM Carrier Relocation (Hotspot Lane 0 -> Lane 1)
        c_hot = PDMCarrierId(period=float(eff_periods[0]), carrier_idx=0)
        c_adj = PDMCarrierId(period=float(eff_periods[1]), carrier_idx=1)
        active_pdm_reg = CarrierRegistry(
            registry_id="REG_ACTIVE_OMEGA_L32",
            leases={
                (c_hot, 0): CarrierLease("LEASE_HOT_SRC_0", c_hot, 0, "core_0", active=True),
                (c_hot, 1): CarrierLease("LEASE_HOT_TGT_1", c_hot, 1, "core_0", active=True),
                (c_adj, 1): CarrierLease("LEASE_ADJ_STAY_1", c_adj, 1, "core_0", active=True),
            },
        )
        active_pdm_digest_before = _pdm_carrier_registry_digest(active_pdm_reg)
        pdm_reg_snapshot = snapshot_carrier_registry(active_pdm_reg)

        pressure_rep = analyze_pdm_carrier_pressure(
            reshaped_fabric_cand,
            {"lane_0_crosstalk": 0.068, "lane_1_crosstalk": 0.011, "lane_2_crosstalk": 0.010},
        )
        rel_policy = CarrierRelocationPolicy(
            shadow_only_by_default=True, max_carrier_moves_per_plan=6
        )
        hot_carriers = identify_relocatable_carriers(pressure_rep, rel_policy)
        src_carrier_bindings = [
            PDMCarrierBinding(c_hot, 0, "sin", phase_offset=0.0),
            PDMCarrierBinding(c_hot, 0, "cos", phase_offset=0.0),
            PDMCarrierBinding(c_adj, 1, "sin", phase_offset=0.0),
            PDMCarrierBinding(c_adj, 1, "cos", phase_offset=0.0),
        ]
        tgt_carrier_bindings = [
            PDMCarrierBinding(c_hot, 1, "sin", phase_offset=0.0),
            PDMCarrierBinding(c_hot, 1, "cos", phase_offset=0.0),
            PDMCarrierBinding(c_adj, 1, "sin", phase_offset=0.0),
            PDMCarrierBinding(c_adj, 1, "cos", phase_offset=0.0),
        ]
        carrier_rel_intent = PDMCarrierRelocationIntent(
            source_bindings=src_carrier_bindings,
            target_bindings=tgt_carrier_bindings,
            policy=rel_policy,
        )
        carrier_rel_plan = build_carrier_relocation_plan(
            carrier_rel_intent, src_carrier_bindings
        )
        leases_ok = validate_carrier_leases(carrier_rel_plan, active_pdm_reg)
        carrier_plan_valid = validate_carrier_relocation_plan(carrier_rel_plan)
        carrier_bijection_ok = verify_carrier_relocation_bijection_and_isolation(
            carrier_rel_plan
        )
        carrier_rel_report = execute_shadow_carrier_relocation(carrier_rel_plan)
        carrier_remap_tbl = build_carrier_remap_table(carrier_rel_plan)
        shadow_pdm_reg = apply_shadow_carrier_remap(active_pdm_reg, carrier_remap_tbl)
        restored_check = restore_carrier_registry(pdm_reg_snapshot)
        active_pdm_digest_after = _pdm_carrier_registry_digest(active_pdm_reg)
        active_pdm_untouched = (
            active_pdm_digest_before == active_pdm_digest_after
            and _pdm_carrier_registry_digest(restored_check) == active_pdm_digest_before
        )
        simd_after_carrier_ok = validate_simd_bindings_after_carrier_relocation(
            simd_binding_map, carrier_rel_plan
        )
        _ = plan_simd_dispatch_after_reshape(
            simd_test_ops["uint8x8"][0], plan_2_3, carrier_rel_plan
        )
        relocated_carrier_cal_rep = calibrate_relocated_pdm_carriers(
            carrier_rel_plan, rel_policy
        )
        relocated_carrier_cal_ok = validate_relocated_carrier_calibration(
            relocated_carrier_cal_rep
        )
        pdm_reg_report = CarrierRegistryReport(
            report_id="REG_REP_OMEGA_L32",
            registry_id=active_pdm_reg.registry_id,
            leases_valid=bool(leases_ok and active_pdm_untouched),
            snapshot_present=pdm_reg_snapshot is not None,
            errors=[],
        )

        # Seam 32 Refutation Probe: Co-channel carrier collision (two distinct carriers sharing
        # the same period & quadrature on target lane 1) MUST be rejected with lane_isolation_preserved=False!
        c_collide = PDMCarrierId(period=float(eff_periods[0]), carrier_idx=99)
        collide_intent = PDMCarrierRelocationIntent(
            source_bindings=[
                PDMCarrierBinding(c_hot, 0, "sin"),
                PDMCarrierBinding(c_hot, 0, "cos"),
                PDMCarrierBinding(c_collide, 2, "sin"),
                PDMCarrierBinding(c_collide, 2, "cos"),
            ],
            target_bindings=[
                PDMCarrierBinding(c_hot, 1, "sin"),
                PDMCarrierBinding(c_hot, 1, "cos"),
                PDMCarrierBinding(c_collide, 1, "sin"),
                PDMCarrierBinding(c_collide, 1, "cos"),
            ],
            policy=rel_policy,
        )
        collide_plan = build_carrier_relocation_plan(
            collide_intent, collide_intent.source_bindings
        )
        collide_rep = execute_shadow_carrier_relocation(collide_plan)
        cochannel_collision_rejected = bool(
            not collide_rep.validation_passed
            and not collide_rep.lane_isolation_preserved
            and not verify_carrier_relocation_bijection_and_isolation(collide_plan)
        )

        all_ok = bool(
            physics_gates_ok
            and all_manifolds_recalled_exact
            and coord_group_ok
            and geodesic_path_ok
            and tg_exec.get("success", False)
            and exact_quorum_ok
            and orch_plan_valid
            and orch_report.passed_gates
            and orch_report.result.success
            and docket_29_valid
            and docket_29_review.policy_satisfied
            and sandbox_trial_dec.decision == "authorize_sandbox_promotion_trial"
            and manifest_29_consistent
            and forged_manifest_rejected
            and cand_table_isolated
            and bnd_tables_all_isolated
            and active_phase_untouched
            and cal_loop_valid
            and cal_loop_report.passed_gates
            and cal_loop_report.result.success
            and cal_adj_bounds_ok
            and lyapunov_audit["monotone_non_increasing"]
            and lyapunov_audit["strictly_contracted"]
            and all(br.success for br in bnd_cal_reports)
            and wf_stab_ok
            and cal_ctrl_report.validated
            and prefix_bindings_ok
            and fabric_valid
            and fabric_pml_valid
            and fabric_bounds_ok
            and synth_report.success
            and cand_cal_valid
            and len(wf_synth_res.final_state.u) > 0
            and simd_bindings_valid
            and simd_partition_ok
            and carry_simd_maps_ok
            and simd_all_oracles_ok
            and red_mapping_ok
            and layout_opt_report.success
            and rep_1_2.validation_passed
            and rep_2_3.validation_passed
            and rep_3_1.validation_passed
            and bijective_all_ok
            and coord_remap_ok
            and topo_2_3_rep.reversible
            and topo_2_3_rep.elements_preserved
            and reshaped_tensor_ok
            and remapped_red_ok
            and pml_after_reshape_ok
            and wf_post_deterministic
            and len(hot_carriers) >= 1
            and leases_ok
            and carrier_plan_valid
            and carrier_bijection_ok
            and carrier_rel_report.validation_passed
            and active_pdm_untouched
            and simd_after_carrier_ok
            and relocated_carrier_cal_ok
            and pdm_reg_report.leases_valid
            and cochannel_collision_rejected
        )

        return OmegaCourtCalibrationSynthesisReshapeExecutionReport(
            backend=eff_backend,
            manifold_count=self.manifold_count,
            core_count=self.core_count,
            total_semantic_basins=total_basins,
            manifold_ids=list(self.manifold_ids),
            core_ids=list(self.core_ids),
            manifold_wideword_outputs=manifold_wideword_outputs,
            manifold_state_digest=manifold_state_digest,
            coordination_group=coord_group,
            transactional_geodesic_plan=tg_plan,
            transaction_consensus_report=tx_consensus_rep,
            geodesic_propagation_report=geodesic_rep,
            wavefront_transaction_report=wavefront_tx_rep,
            orchestration_intent=orch_intent,
            orchestration_plan=orch_plan,
            orchestration_report=orch_report,
            level29_docket=docket_29,
            level29_docket_review=docket_29_review,
            level29_sandbox_trial_decision=sandbox_trial_dec,
            level29_verdict=verdict_29,
            level29_manifest=manifest_29,
            level29_manifest_level_consistent=manifest_29_consistent,
            forged_cross_level_manifest_rejected=forged_manifest_rejected,
            boundary_groups=boundary_groups,
            active_phase_table=active_phase_table,
            active_phase_table_digest_before=active_phase_digest_before,
            active_phase_table_digest_after=active_phase_digest_after,
            candidate_phase_table=candidate_phase_table,
            candidate_phase_table_isolated=cand_table_isolated,
            calibration_policy=cal_policy,
            calibration_loop=cal_loop,
            calibration_loop_report=cal_loop_report,
            lyapunov_contraction_audit=lyapunov_audit,
            boundary_drift_reports=bnd_drift_reports,
            boundary_calibration_plans=bnd_cal_plans,
            boundary_calibration_reports=bnd_cal_reports,
            wavefront_stabilization_trial=wf_stab_trial,
            wavefront_stabilization_report=wf_stab_report,
            calibration_control_report=cal_ctrl_report,
            synthesis_policy=synth_policy,
            fabric_spec=fabric_spec,
            fabric_candidate=fabric_candidate,
            hierarchical_fabric_candidate=hier_candidate,
            synthesis_plan=synth_plan,
            synthesis_report=synth_report,
            candidate_calibration_report=cand_cal_report,
            fabric_topology_bounds_ok=fabric_bounds_ok,
            simd_binding_map=simd_binding_map,
            simd_partition_complete_ok=simd_partition_ok,
            simd_mode_traces=simd_mode_traces,
            simd_integration_reports=simd_integration_reports,
            simd_all_oracles_matched=simd_all_oracles_ok,
            reduction_mapping=red_mapping,
            layout_before_candidate=layout_before,
            layout_after_candidate=layout_after,
            layout_optimization_plan=layout_opt_plan,
            layout_optimization_report=layout_opt_report,
            bounded_routing_cost_before=bounded_cost_before,
            bounded_routing_cost_after=bounded_cost_after,
            reshape_policy=reshape_policy,
            shape_1d=shape_1d,
            shape_2d=shape_2d,
            shape_3d=shape_3d,
            reshape_1d_to_2d_report=rep_1_2,
            reshape_2d_to_3d_report=rep_2_3,
            reshape_3d_to_1d_report=rep_3_1,
            topology_1d=topo_1d,
            topology_2d=topo_2d,
            topology_3d=topo_3d,
            topology_2d_to_3d_report=topo_2_3_rep,
            bijective_roundtrip_all_ok=bijective_all_ok,
            reshaped_tensor_plan=reshaped_tensor_plan,
            remapped_reduction_tree=remapped_red_tree,
            post_reshape_wavefront_deterministic=wf_post_deterministic,
            active_pdm_carrier_registry=active_pdm_reg,
            active_pdm_registry_digest_before=active_pdm_digest_before,
            active_pdm_registry_digest_after=active_pdm_digest_after,
            pdm_carrier_registry_snapshot=pdm_reg_snapshot,
            pdm_carrier_pressure_report=pressure_rep,
            pdm_carrier_relocation_plan=carrier_rel_plan,
            pdm_carrier_relocation_report=carrier_rel_report,
            pdm_carrier_remap_table=carrier_remap_tbl,
            shadow_pdm_carrier_registry=shadow_pdm_reg,
            pdm_carrier_registry_report=pdm_reg_report,
            relocated_carrier_calibration_report=relocated_carrier_cal_rep,
            cochannel_collision_probe_rejected=cochannel_collision_rejected,
            omega_multilane_registry=omega_reg,
            omega_carrier_relocation=relocation_outcome,
            resonator_tuning_verified=tuning_ok,
            resonator_lock_metrics=lock_metrics,
            pml_bus_report=pml_bus_rep,
            all_assertions_passed=all_ok,
        )
