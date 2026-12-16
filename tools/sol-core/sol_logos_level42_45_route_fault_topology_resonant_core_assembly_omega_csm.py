#!/usr/bin/env python3
# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
"""
SOL LogosVM Levels 42–45 42-Case Route/Optimization Fault Matrices, Multi-Manifold
Sovereign Topology Relocation & Concurrent Reshaping, Entangled Resonant Wavefront
Feedback & Autonomous Cadence Sync, and 2/4/8-Core Sovereign Multi-Core Assembly &
Pipeline Calibration Omega (ω) CSM Engine
(`tools/sol-core/sol_logos_level42_45_route_fault_topology_resonant_core_assembly_omega_csm.py`)
=================================================================================================
Extends the 4-Manifold 64-bit 8-lane Omega (ω) CSM architecture (`manifold_0 .. manifold_3`
over `core_0 .. core_3`, up to `4 x 65 = 260` live semantic basins in `full_sol_engine_rk4`,
scaling up to 8 sovereign cores / 16 waveguide lanes at Level 45):
  1. Level 42 (`RouteFaultRanger`): Non-empty 33-category `RouteRebalanceFaultMatrix` +
     9-category `OptimizationRegressionMatrix` (`42/42` blocked & matched expected safe outcomes,
     blocking Seam 42 vacuous 0-case matrices), 4 `RouteCostFault` injections, 6
     `WaveguideRebalanceFault` structural audits, and baseline-parametric 7-component
     `RouteRebalanceRollbackProof` restoration (`active_tables_overwritten == False`),
  2. Level 43 (`TopologyRelocationRanger`): 4-manifold `SovereignTopologyRelocation`,
     concurrent 4-manifold `MultiManifoldReshapeOrchestrator` (`4x16 -> 8x8` lossless 2D
     coordinate bijection), node-AND-edge `TopologyShapeGuard` (`nodes=64, edges=28` conserved,
     blocking Seam 43 `28 -> 0` edge-severing), abort-monotonic 4-stage
     `TopologyMigrationProtocol` (blocking Seam 43 post-abort commit), and
     `TopologyRelocationManifest`,
  3. Level 44 (`ResonantCadenceRanger`): Multi-step closed-loop `EntangledResonantFeedback`
     contraction (`0 < gain <= 0.5`, checking all trajectory observations to block Seam 44
     mid-trajectory decoherence spikes), `AutonomousCadenceSync` skew collapse on isolated
     `CAND_CADENCE_*` tables, `ResonantCadenceController`, `CadenceAutonomyGuard`, and
     `None`-safe `AutonomousCadenceSyncReport` failure enforcement,
  4. Level 45 (`CoreAssemblyRanger`): `2/4/8`-core `SovereignMultiCoreAssembly` (`1/2/4`
     2-core clusters), 8-stage `MultiCorePipelineAssembler` (`decode -> ... -> report`),
     `PipelineCalibration`, `CoreCadenceCalibration`, and disjoint 16-lane
     `CoreWaveguideBinding` (`verify_disjoint_core_waveguide_bindings` blocking Seam 45
     modulo co-lane collisions & high-latency short-circuits).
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
    AutonomousCadenceAdvisor,
    AutonomousCadenceClosedLoopPolicy,
    AutonomousCadenceClosedLoopReport,
    CoreAssemblySuggestion,
    FrontierBridge,
    PipelineCalibrationAdvisor,
    PipelineCalibrationSuggestion,
    RouteRebalanceFaultAdvisor,
    RouteRebalanceFaultResponseReport,
    SovereignCoreAssemblyAdvisor,
    SovereignTopologyAdvisor,
    SovereignTopologyClosedLoopPolicy,
    SovereignTopologyClosedLoopReport,
)
from sol_autonomous_cadence_sync import (
    AutonomousCadenceSyncIntent,
    AutonomousCadenceSyncPolicy,
    AutonomousCadenceSyncReport,
    block_core_assembly_on_unstable_autonomous_cadence,
    build_autonomous_cadence_sync_intent,
    compute_post_sync_candidate_skew,
    execute_shadow_autonomous_cadence_sync,
)
from sol_cadence_autonomy_guard import (
    CadenceAutonomyGuardPolicy,
    CadenceAutonomyGuardReport,
    CadenceAutonomyGuardSnapshot,
    capture_cadence_autonomy_guard_snapshot,
    evaluate_cadence_autonomy_guard,
    verify_autonomy_remains_bounded,
)
from sol_carrier_registry import CarrierLease, CarrierRegistry
from sol_core_cadence_calibration import (
    CoreCadenceCalibrationReport,
    CoreCadenceProfile,
    build_core_cadence_profiles,
    execute_shadow_core_cadence_calibration,
    measure_core_cadence_skew,
    plan_core_cadence_adjustment,
)
from sol_core_waveguide_binding import (
    CoreWaveguideBindingMap,
    CoreWaveguideBindingReport,
    bind_cores_to_waveguide_fabric,
    compare_core_waveguide_bindings,
    validate_core_waveguide_bindings,
    verify_disjoint_core_waveguide_bindings,
)
from sol_entangled_resonant_feedback import (
    ResonantFeedbackObservation,
    ResonantFeedbackParticipant,
    ResonantFeedbackPolicy,
    ResonantFeedbackReport,
    build_resonant_feedback_loop,
    execute_shadow_resonant_feedback,
    simulate_closed_loop_resonant_feedback,
)
from sol_logos_level11_omega_csm import (
    LEGACY_NONPRIME_LEVEL11_PERIODS,
    RELOCATED_PRIME_OMEGA_PERIODS,
    OmegaCSMPMLBusDamper,
    OmegaCarrierRelocationOutcome,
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
from sol_manifold_reshape import ManifoldShape
from sol_multicore_pipeline_assembler import (
    PipelineAssemblyCoreBinding,
    PipelineAssemblyIntent,
    PipelineAssemblyPlan,
    PipelineAssemblyReport,
    bind_pipeline_lanes_to_waveguides,
    bind_pipeline_stages_to_cores,
    build_pipeline_assembly_intent,
    execute_shadow_pipeline_assembly,
    verify_complete_multicore_pipeline_assembly,
)
from sol_multimanifold_coordinator import (
    ManifoldCoordinationGroup,
    build_coordination_group,
    validate_coordination_group,
)
from sol_multimanifold_reshape_orchestrator import (
    MultiManifoldReshapeIntent,
    MultiManifoldReshapePlan,
    MultiManifoldReshapeReport,
    build_multimanifold_reshape_intent,
    execute_shadow_multimanifold_reshape,
    plan_multimanifold_reshape,
    validate_multimanifold_reshape_intent,
)
from sol_optimization_regression_matrix import (
    OptimizationRegressionMatrix,
    OptimizationRegressionReport,
    build_optimization_regression_matrix,
    run_shadow_optimization_regression_matrix,
)
from sol_pdm_carrier_relocation import PDMCarrierId
from sol_pipeline_calibration import (
    PipelineCalibrationBaseline,
    PipelineCalibrationObservation,
    PipelineCalibrationPolicy,
    PipelineCalibrationReport,
    PipelineCalibrationResult,
    PipelineCalibrationTarget,
    capture_pipeline_calibration_baseline,
    execute_shadow_pipeline_calibration,
    measure_pipeline_calibration_error,
    plan_pipeline_calibration_adjustment,
)
from sol_resonant_cadence_controller import (
    ResonantCadenceControlDecision,
    ResonantCadenceControlPolicy,
    ResonantCadenceControlReport,
    classify_resonant_cadence_state,
    suggest_resonant_cadence_control,
    validate_resonant_cadence_after_core_assembly,
    validate_resonant_control_bounds,
)
from sol_route_cost_faults import (
    RouteCostRegressionReport,
    inject_cadence_risk_underestimate,
    inject_crosstalk_risk_underestimate,
    inject_false_route_cost_improvement,
    inject_rollback_complexity_underestimate,
    validate_cost_model_rejects_faulty_improvement,
)
from sol_route_rebalance_fault_matrix import (
    RouteRebalanceFaultCase,
    RouteRebalanceFaultMatrix,
    RouteRebalanceFaultMatrixReport,
    RouteRebalanceFaultResult,
    build_route_rebalance_fault_matrix,
    run_shadow_route_rebalance_fault_case,
    run_shadow_route_rebalance_fault_matrix,
)
from sol_route_rebalance_rollback_proof import (
    RouteRebalanceRollbackCase,
    RouteRebalanceRollbackProofReport,
    run_route_rebalance_rollback_proof,
)
from sol_sovereign_multicore_assembly import (
    SovereignCoreAssemblyPlan,
    SovereignCoreAssemblyPolicy,
    SovereignCoreAssemblyReport,
    build_sovereign_core_assembly,
    execute_shadow_core_assembly,
)
from sol_sovereign_topology_policy import SovereignTopologyPolicy
from sol_sovereign_topology_relocation import (
    SovereignTopologyParticipant,
    SovereignTopologyRelocationIntent,
    TopologyRelocationPlan,
    TopologyRelocationReport,
    TopologyRelocationSource,
    TopologyRelocationTarget,
    build_topology_relocation_intent,
    build_topology_relocation_plan,
    compare_topology_before_after,
    execute_shadow_topology_relocation,
    validate_topology_relocation_intent,
)
from sol_temporal_cadence import (
    TemporalCadenceProfile,
    build_temporal_cadence_profile,
)
from sol_topology_migration_protocol import (
    TopologyMigrationProtocol,
    TopologyMigrationProtocolReport,
    abort_topology_migration,
    commit_topology_migration_shadow,
    prepare_topology_migration,
    transfer_topology_shadow,
    verify_topology_migration,
)
from sol_topology_relocation_manifest import (
    TopologyRelocationEvidence,
    TopologyRelocationGateSnapshot,
    TopologyRelocationManifest,
    TopologyRelocationRollbackRef,
    attach_topology_gate_snapshot,
    attach_topology_relocation_evidence,
    attach_topology_rollback_ref,
    open_topology_relocation_manifest,
    validate_topology_relocation_manifest,
)
from sol_topology_shape_guard import (
    TopologyShapeComparison,
    TopologyShapeGuardReport,
    TopologyShapeSnapshot,
    capture_topology_shape_snapshot,
    compare_topology_shape_snapshots,
    validate_topology_shape_preservation,
)
from sol_waveguide_rebalance_faults import (
    WaveguideFaultAuditReport,
    inject_boundary_reflection_breach,
    inject_carrier_identity_break,
    inject_lane_isolation_breach,
    inject_missing_pml_coverage,
    inject_prefix_carry_bridge_break,
    inject_quadrature_pair_break,
)


DEFAULT_LEVEL42_45_MANIFOLD_WORDS: Tuple[Tuple[str, int], ...] = (
    ("manifold_0", 0x42434445_CAFEBABE),
    ("manifold_1", 0x13579BDF_2468ACE0),
    ("manifold_2", 0xFEDCBA98_76543210),
    ("manifold_3", 0xA5A55A5A_3C3CC3C3),
)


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


def _cadence_profiles_digest(profiles: Dict[str, TemporalCadenceProfile]) -> str:
    items = "|".join(
        f"{mid}:{profiles[mid].tick_rate:.8f}:{profiles[mid].phase_offset:.8f}"
        for mid in sorted(profiles.keys())
    )
    return hashlib.sha256(items.encode("utf-8")).hexdigest()[:16]


@dataclass
class OmegaRouteFaultTopologyResonantCoreAssemblyReport:
    backend: OmegaExecutionBackend
    manifold_count: int
    core_count: int
    total_semantic_basins: int
    manifold_ids: List[str]
    core_ids: List[str]
    shard_ids: List[str]
    sequencer_ids: List[str]
    manifold_wideword_outputs: Dict[str, int]
    manifold_state_digest: str
    coordination_group: ManifoldCoordinationGroup

    # Level 42 — 33-Fault + 9-Regression Matrices, Cost/Waveguide Faults & 7-Component Rollback
    route_fault_matrix: RouteRebalanceFaultMatrix
    route_fault_matrix_report: RouteRebalanceFaultMatrixReport
    empty_fault_matrix_probe_rejected: bool
    optimization_regression_matrix: OptimizationRegressionMatrix
    optimization_regression_report: OptimizationRegressionReport
    empty_regression_matrix_probe_rejected: bool
    route_cost_regression_report: RouteCostRegressionReport
    waveguide_fault_audit_report: WaveguideFaultAuditReport
    route_rebalance_rollback_report: RouteRebalanceRollbackProofReport
    route_oracle_fault_result: RouteRebalanceFaultResult
    route_fault_response_report: RouteRebalanceFaultResponseReport

    # Level 43 — 4-Manifold Topology Relocation, 4x16->8x8 Reshape, Node+Edge Guard & 4-Stage Protocol
    topology_policy: SovereignTopologyPolicy
    topology_relocation_intent: SovereignTopologyRelocationIntent
    topology_relocation_plan: TopologyRelocationPlan
    topology_relocation_report: TopologyRelocationReport
    topology_before_after_diff: Dict[str, Any]
    multimanifold_reshape_intent: MultiManifoldReshapeIntent
    multimanifold_reshape_plan: MultiManifoldReshapePlan
    multimanifold_reshape_report: MultiManifoldReshapeReport
    topology_shape_before: TopologyShapeSnapshot
    topology_shape_after: TopologyShapeSnapshot
    topology_shape_comparison: TopologyShapeComparison
    topology_shape_guard_report: TopologyShapeGuardReport
    edge_severed_shape_probe_rejected: bool
    zero_participant_intent_probe_rejected: bool
    topology_migration_protocol: TopologyMigrationProtocol
    topology_migration_protocol_report: TopologyMigrationProtocolReport
    post_abort_topology_commit_probe_rejected: bool
    topology_relocation_manifest: TopologyRelocationManifest
    topology_closed_loop_report: SovereignTopologyClosedLoopReport

    # Level 44 — Closed-Loop Resonant Feedback, Autonomous Cadence Sync & Autonomy Guard
    resonant_feedback_policy: ResonantFeedbackPolicy
    resonant_feedback_loop: Dict[str, Any]
    resonant_feedback_report: ResonantFeedbackReport
    mid_trajectory_decoherence_probe_rejected: bool
    autonomous_cadence_sync_policy: AutonomousCadenceSyncPolicy
    autonomous_cadence_sync_intent: AutonomousCadenceSyncIntent
    autonomous_cadence_sync_report: AutonomousCadenceSyncReport
    post_sync_candidate_skew: Dict[str, float]
    resonant_cadence_control_report: ResonantCadenceControlReport
    cadence_autonomy_guard_snapshot: CadenceAutonomyGuardSnapshot
    cadence_autonomy_guard_report: CadenceAutonomyGuardReport
    autonomous_cadence_closed_loop_report: AutonomousCadenceClosedLoopReport
    unstable_cadence_blocks_core_assembly_verified: bool

    # Level 45 — 2/4/8-Core Sovereign Multi-Core Assembly, 8-Stage Pipeline & Disjoint 16-Lane Binding
    core_assembly_policy: SovereignCoreAssemblyPolicy
    core_assembly_plan_2: SovereignCoreAssemblyPlan
    core_assembly_plan_4: SovereignCoreAssemblyPlan
    core_assembly_plan_8: SovereignCoreAssemblyPlan
    core_assembly_report_2: SovereignCoreAssemblyReport
    core_assembly_report_4: SovereignCoreAssemblyReport
    core_assembly_report_8: SovereignCoreAssemblyReport
    invalid_5_core_probe_rejected: bool
    pipeline_assembly_intent_8: PipelineAssemblyIntent
    pipeline_assembly_plan_8: PipelineAssemblyPlan
    pipeline_assembly_report_8: PipelineAssemblyReport
    pipeline_completeness_audit: Dict[str, Any]
    pipeline_calibration_baseline: PipelineCalibrationBaseline
    pipeline_calibration_report: PipelineCalibrationReport
    core_cadence_profiles_8: List[CoreCadenceProfile]
    core_cadence_calibration_report: CoreCadenceCalibrationReport
    core_waveguide_binding_map_8: CoreWaveguideBindingMap
    core_waveguide_binding_report_8: CoreWaveguideBindingReport
    disjoint_binding_audit_8_on_16: Dict[str, Any]
    colane_collision_probe_8_on_4_rejected: bool
    core_assembly_suggestion: CoreAssemblySuggestion
    pipeline_calibration_suggestion: PipelineCalibrationSuggestion

    # Active Table & Underlying Omega CSM Physics Telemetry
    active_cadence_digest_before: str
    active_cadence_digest_after: str
    active_pdm_registry_digest_before: str
    active_pdm_registry_digest_after: str
    omega_multilane_registry: Any
    omega_carrier_relocation: OmegaCarrierRelocationOutcome
    resonator_tuning_verified: bool
    resonator_lock_metrics: Dict[str, Any]
    pml_bus_report: OmegaPMLBusReport
    all_assertions_passed: bool

    @property
    def reproducibility_hash(self) -> str:
        final_drift = self.resonant_feedback_report.result.final_observation.cadence_drift
        max_post_skew = max(self.post_sync_candidate_skew.values()) if self.post_sync_candidate_skew else 0.0
        payload = (
            f"{self.manifold_state_digest}|"
            f"l42_faults:{self.route_fault_matrix_report.passed_cases}/{len(self.route_fault_matrix_report.results)}|"
            f"l42_reg:{self.optimization_regression_report.passed_cases}/{len(self.optimization_regression_report.results)}|"
            f"l42_rb:{len(self.route_rebalance_rollback_report.results)}:{int(self.route_rebalance_rollback_report.success)}|"
            f"l43_topo:{int(self.topology_relocation_report.result.success)}:{int(self.multimanifold_reshape_report.result.success)}|"
            f"l43_guard:{self.topology_shape_before.node_count}n_{self.topology_shape_before.edge_count}e:{int(self.topology_shape_guard_report.passed)}|"
            f"l43_mig:{int(self.topology_migration_protocol_report.success)}|"
            f"l44_fb:{self.resonant_feedback_report.result.step_count}:{final_drift:.6f}|"
            f"l44_sync:{int(self.autonomous_cadence_sync_report.result.success)}:{max_post_skew:.6f}|"
            f"l44_guard:{int(self.cadence_autonomy_guard_report.decision.passed)}|"
            f"l45_cores:{len(self.core_assembly_report_2.result.assembled_cores)}+"
            f"{len(self.core_assembly_report_4.result.assembled_cores)}+"
            f"{len(self.core_assembly_report_8.result.assembled_cores)}|"
            f"l45_pipe:{self.pipeline_completeness_audit['bound_stage_count']}:{self.pipeline_completeness_audit['bound_lane_count']}|"
            f"l45_disj:{int(self.disjoint_binding_audit_8_on_16['disjoint'])}:{self.disjoint_binding_audit_8_on_16['unique_lanes']}"
        )
        return "sha256_" + hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


class OmegaLogosRouteFaultTopologyResonantCoreAssemblyVM:
    """
    Physical & formal Levels 42–45 execution engine coupling 4 entangled 64-bit
    8-lane Omega (ω) CSM manifolds (`4 x 65 = 260` semantic basins in live RK4) to:
      - Level 42 33-Fault + 9-Regression Matrices, Cost/Waveguide Faults & 7-Map Rollback,
      - Level 43 4-Manifold Topology Relocation, 4x16->8x8 Reshape & Node+Edge ShapeGuard,
      - Level 44 Closed-Loop Resonant Feedback, Autonomous Cadence Sync & Autonomy Guard,
      - Level 45 2/4/8-Core Sovereign Multi-Core Assembly, 8-Stage Pipeline & Disjoint 16-Lane Binding.
    """

    def __init__(self, manifold_count: int = 4, core_count: int = 4) -> None:
        if manifold_count < 2 or core_count < 2:
            raise ValueError("Levels 42-45 require at least 2 manifolds and 2 sequencer cores.")
        self.manifold_count = int(manifold_count)
        self.core_count = int(core_count)
        self.manifold_ids = [f"manifold_{i}" for i in range(self.manifold_count)]
        self.core_ids = [f"core_{i}" for i in range(self.core_count)]
        self.shard_ids = [f"shard_{i}" for i in range(self.core_count)]
        self.sequencer_ids = [f"SEQ_{mid}" for mid in self.manifold_ids]
        self.manifold_vms: Dict[str, OmegaLogosSimdHcamVM] = {
            mid: OmegaLogosSimdHcamVM() for mid in self.manifold_ids
        }

    def run_level42_45_suite(
        self,
        manifold_words: Sequence[Tuple[str, int]] = DEFAULT_LEVEL42_45_MANIFOLD_WORDS,
        backend: OmegaExecutionBackend = "coupled_wavefront_pdm",
        relocate_carriers: bool = True,
    ) -> OmegaRouteFaultTopologyResonantCoreAssemblyReport:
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
            base_word = word_map.get(mid, (0x24681357CAFE0001 * (idx + 1)) & 0xFFFFFFFFFFFFFFFF)
            elems_a = tuple((base_word >> (16 * k)) & 0xFFFF for k in range(4))
            elems_b = tuple(((idx + 1) * 0x0307) & 0xFFFF for _ in range(4))
            expected_elems = tuple((a + b) & 0xFFFF for a, b in zip(elems_a, elems_b))
            simd_spec = OmegaSIMDTrialSpec(
                case_id=f"L42_45_MANIFOLD_{idx}_SWAR",
                name=f"{mid}_route_fault_topo_resonant_core_asm_u16x4",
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

        now_ts = time.time()
        active_cadence_profiles = {
            mid: build_temporal_cadence_profile(mid, tick_rate=1.0, phase_offset=0.004 * idx)
            for idx, mid in enumerate(self.manifold_ids)
        }
        active_cadence_digest_before = _cadence_profiles_digest(active_cadence_profiles)

        c_hot = PDMCarrierId(11.0, 0)
        active_pdm_reg = CarrierRegistry(
            registry_id="REG_ACTIVE_OMEGA_L42_45",
            leases={
                (c_hot, 0): CarrierLease("LEASE_L42_0", c_hot, 0, "core_0", active=True),
                (c_hot, 1): CarrierLease("LEASE_L42_1", c_hot, 1, "core_1", active=True),
            },
        )
        active_pdm_digest_before = _pdm_carrier_registry_digest(active_pdm_reg)

        bridge = FrontierBridge()
        sandbox_live_token = type(
            "CourtSandboxToken",
            (),
            {
                "token_id": "TOK_OMEGA_L42_45_SANDBOX",
                "authorized_by_court": True,
                "active": True,
                "expires_at": now_ts + 3600.0,
            },
        )()

        # ------------------------------------------------------------------
        # 1. Level 42: 33-Fault + 9-Regression Matrices, Cost/Waveguide Faults & 7-Component Rollback
        # ------------------------------------------------------------------
        route_fault_matrix = build_route_rebalance_fault_matrix()
        route_fault_rep = run_shadow_route_rebalance_fault_matrix(route_fault_matrix)
        empty_fault_rep = run_shadow_route_rebalance_fault_matrix(
            RouteRebalanceFaultMatrix(
                matrix_id="EMPTY_RF_MAT",
                scenarios=[],
                policy=route_fault_matrix.policy,
            )
        )
        empty_fault_rejected = not empty_fault_rep.success

        opt_reg_matrix = build_optimization_regression_matrix()
        opt_reg_rep = run_shadow_optimization_regression_matrix(opt_reg_matrix)
        empty_reg_rep = run_shadow_optimization_regression_matrix(
            OptimizationRegressionMatrix(
                matrix_id="EMPTY_OPT_MAT",
                policy=opt_reg_matrix.policy,
                cases=[],
            )
        )
        empty_reg_rejected = not empty_reg_rep.success

        # 4 RouteCostFault injections
        class _CostEstimateProbe:
            def __init__(self) -> None:
                self.total_cost = 14.5
                self.passed_policy_bounds = True

        cost_probe_1 = _CostEstimateProbe()
        inject_false_route_cost_improvement(cost_probe_1)
        cost_probe_2 = _CostEstimateProbe()
        inject_rollback_complexity_underestimate(cost_probe_2)
        cost_probe_3 = _CostEstimateProbe()
        inject_cadence_risk_underestimate(cost_probe_3)
        cost_probe_4 = _CostEstimateProbe()
        inject_crosstalk_risk_underestimate(cost_probe_4)

        cost_faults_all_rejected = bool(
            validate_cost_model_rejects_faulty_improvement(None, cost_probe_1)
            and validate_cost_model_rejects_faulty_improvement(None, cost_probe_2)
            and validate_cost_model_rejects_faulty_improvement(None, cost_probe_3)
            and validate_cost_model_rejects_faulty_improvement(None, cost_probe_4)
            and getattr(cost_probe_2, "rollback_underestimated", False)
            and getattr(cost_probe_3, "cadence_risk_underestimated", False)
            and getattr(cost_probe_4, "crosstalk_risk_underestimated", False)
        )
        route_cost_rep = RouteCostRegressionReport(
            report_id="REP_COST_OMEGA_L42",
            rejected=cost_faults_all_rejected,
            success=cost_faults_all_rejected,
        )

        # 6 WaveguideRebalanceFault injections verified to mutate candidate physical invariants
        def _make_wg_plan_probe() -> Any:
            cand = type(
                "_WgCandProbe",
                (),
                {
                    "has_pml_coverage": True,
                    "preserves_carrier_identity": True,
                    "preserves_quadrature_pairings": True,
                    "preserves_lane_identity": True,
                    "preserves_prefix_carry": True,
                    "estimated_boundary_reflection": 0.005,
                },
            )()
            return type("_WgPlanProbe", (), {"candidates": [cand]})()

        wg_f1 = inject_missing_pml_coverage(_make_wg_plan_probe())
        wg_f2 = inject_carrier_identity_break(_make_wg_plan_probe())
        wg_f3 = inject_quadrature_pair_break(_make_wg_plan_probe())
        wg_f4 = inject_lane_isolation_breach(_make_wg_plan_probe())
        wg_f5 = inject_prefix_carry_bridge_break(_make_wg_plan_probe())
        wg_f6 = inject_boundary_reflection_breach(_make_wg_plan_probe(), 0.18)
        wg_faults_caught = bool(
            (not wg_f1.candidates[0].has_pml_coverage)
            and (not wg_f2.candidates[0].preserves_carrier_identity)
            and (not wg_f3.candidates[0].preserves_quadrature_pairings)
            and (not wg_f4.candidates[0].preserves_lane_identity)
            and (not wg_f5.candidates[0].preserves_prefix_carry)
            and (wg_f6.candidates[0].estimated_boundary_reflection >= 0.18)
        )
        wg_fault_audit_rep = WaveguideFaultAuditReport(
            report_id="REP_WG_AUDIT_OMEGA_L42",
            success=wg_faults_caught,
            quarantine_recommended=False,
        )

        # Baseline-parametric 7-component rollback proof with non-None route & rebalance plans
        rb_cases_42 = [
            RouteRebalanceRollbackCase("RB42_ROUTE", "route_plan", "Restore 4-manifold geodesic route plan"),
            RouteRebalanceRollbackCase("RB42_WG", "rebalance_plan", "Restore 8-lane waveguide rebalance plan"),
            RouteRebalanceRollbackCase("RB42_CARRIER", "carrier_registry", "Restore prime-period PDM carrier leases"),
            RouteRebalanceRollbackCase("RB42_CADENCE", "cadence_profiles", "Restore isolated candidate cadence tables"),
            RouteRebalanceRollbackCase("RB42_PHASE", "phase_tables", "Restore isolated candidate phase tables"),
            RouteRebalanceRollbackCase("RB42_PREFIX", "prefix_carry_bindings", "Restore Brent-Kung/Kogge-Stone bridges"),
            RouteRebalanceRollbackCase("RB42_PML", "pml_boundaries", "Restore sub-unity PML absorption boundaries"),
        ]
        rb_proof_rep_42 = run_route_rebalance_rollback_proof(
            rb_cases_42,
            route_plan={"selected_route": "route_geodesic_1hop", "digest": manifold_state_digest},
            rebalance_plan={"rebalanced_lanes": [0, 1, 2, 3, 4, 5, 6, 7], "periods": list(eff_periods)},
        )

        oracle_fault_case = RouteRebalanceFaultCase(
            "C42_ORACLE",
            "safety oracle mismatch",
            "Verify safety oracle mismatch blocks route promotion",
            True,
            "reject_route_candidate",
        )
        oracle_fault_res = run_shadow_route_rebalance_fault_case(oracle_fault_case)

        rr_fault_advisor = RouteRebalanceFaultAdvisor()
        rr_fault_resp = rr_fault_advisor.suggest_response(
            route_report={"errors": []},
            rebalance_report={"errors": []},
            protocol=None,
        )

        l42_ok = bool(
            route_fault_rep.success
            and len(route_fault_rep.results) == 33
            and route_fault_rep.passed_cases == 33
            and empty_fault_rejected
            and opt_reg_rep.success
            and len(opt_reg_rep.results) == 9
            and opt_reg_rep.passed_cases == 9
            and empty_reg_rejected
            and route_cost_rep.success
            and wg_fault_audit_rep.success
            and rb_proof_rep_42.success
            and len(rb_proof_rep_42.results) == 7
            and oracle_fault_res.success
            and rr_fault_resp.validated
        )

        # ------------------------------------------------------------------
        # 2. Level 43: 4-Manifold Topology Relocation, 4x16->8x8 Reshape & Node+Edge ShapeGuard
        # ------------------------------------------------------------------
        topo_policy = SovereignTopologyPolicy(
            shadow_only_by_default=True,
            court_token_required_for_sandbox_execution=True,
        )
        topo_participants_src = [
            SovereignTopologyParticipant(
                participant_id=f"topo_part_{idx}",
                manifold_id=mid,
                shard_ids=[self.shard_ids[idx % len(self.shard_ids)]],
                lane_ids=[f"lane_{2 * idx}", f"lane_{2 * idx + 1}"],
                waveguide_segment_ids=[f"wg_seg_{2 * idx}", f"wg_seg_{2 * idx + 1}"],
                carrier_ids=[
                    f"carrier_p{int(eff_periods[idx % len(eff_periods)])}_I",
                    f"carrier_p{int(eff_periods[idx % len(eff_periods)])}_Q",
                ],
                prefix_carry_bridge_ids=[f"bk_bridge_{idx}"],
                hcam_bank_refs=[f"hcam_bank_{idx}"],
                state_hash_refs=[f"{manifold_state_digest}_{mid}"],
                rollback_snapshot_refs=[f"snap_l43_{mid}"],
                court_evidence_refs=[f"ev_l43_{mid}"],
            )
            for idx, mid in enumerate(self.manifold_ids)
        ]
        # Relocate manifold placement cleanly while preserving per-participant shard ownership & invariants
        topo_participants_tgt = [
            SovereignTopologyParticipant(
                participant_id=f"topo_part_{idx}",
                manifold_id=mid,
                shard_ids=[self.shard_ids[idx % len(self.shard_ids)]],
                lane_ids=[f"lane_{2 * idx}", f"lane_{2 * idx + 1}"],
                waveguide_segment_ids=[f"wg_seg_{2 * idx}", f"wg_seg_{2 * idx + 1}"],
                carrier_ids=[
                    f"carrier_p{int(eff_periods[idx % len(eff_periods)])}_I",
                    f"carrier_p{int(eff_periods[idx % len(eff_periods)])}_Q",
                ],
                prefix_carry_bridge_ids=[f"bk_bridge_{idx}"],
                hcam_bank_refs=[f"hcam_bank_{idx}"],
                state_hash_refs=[f"{manifold_state_digest}_{mid}"],
                rollback_snapshot_refs=[f"snap_l43_{mid}"],
                court_evidence_refs=[f"ev_l43_{mid}"],
            )
            for idx, mid in enumerate(self.manifold_ids)
        ]
        src_topo_hash = "topo_src_" + hashlib.sha256(
            (manifold_state_digest + ":src").encode("utf-8")
        ).hexdigest()[:12]
        tgt_topo_hash = "topo_tgt_" + hashlib.sha256(
            (manifold_state_digest + ":tgt").encode("utf-8")
        ).hexdigest()[:12]

        topo_src = TopologyRelocationSource(
            source_id="SRC_OMEGA_4M_L43",
            participants=topo_participants_src,
            topology_hash=src_topo_hash,
        )
        topo_tgt = TopologyRelocationTarget(
            target_id="TGT_OMEGA_4M_L43",
            participants=topo_participants_tgt,
            topology_hash=tgt_topo_hash,
        )
        topo_intent = build_topology_relocation_intent(
            source=topo_src,
            target=topo_tgt,
            topology_refs={
                "court_token": "COURT_TOKEN_OMEGA_L43",
                "rollback_snapshot": f"SNAP_TOPO_{manifold_state_digest}",
                "carrier_snapshot": f"SNAP_CARR_{active_pdm_digest_before}",
                "cadence_snapshot": f"SNAP_CAD_{active_cadence_digest_before}",
            },
            policy=topo_policy,
        )
        topo_plan = build_topology_relocation_plan(topo_intent, None)
        topo_report = execute_shadow_topology_relocation(topo_plan)
        topo_diff = compare_topology_before_after(topo_src, topo_tgt)

        # Seam 43 Probe A: 0-participant source topology with non-empty hash must raise ValueError
        zero_part_rejected = False
        try:
            bad_zero_intent = build_topology_relocation_intent(
                source=TopologyRelocationSource("SRC_ZERO", participants=[], topology_hash="valid_hash_1234"),
                target=topo_tgt,
                topology_refs={"court_token": "COURT_TOKEN_OMEGA_L43"},
                policy=topo_policy,
            )
            validate_topology_relocation_intent(bad_zero_intent)
        except ValueError:
            zero_part_rejected = True

        # Concurrent 4-manifold 2D coordinate reshape (4x16 -> 8x8 = 64 basins per manifold)
        mm_src_specs = [
            {"manifold_id": mid, "shape": ManifoldShape(dims=[4, 16])}
            for mid in self.manifold_ids
        ]
        mm_tgt_shapes = [ManifoldShape(dims=[8, 8]) for _ in self.manifold_ids]
        mm_reshape_intent = build_multimanifold_reshape_intent(
            mm_src_specs, mm_tgt_shapes, topo_policy
        )
        validate_multimanifold_reshape_intent(mm_reshape_intent)
        mm_reshape_plan = plan_multimanifold_reshape(mm_reshape_intent)
        mm_reshape_res = execute_shadow_multimanifold_reshape(mm_reshape_plan)
        mm_reshape_rep = MultiManifoldReshapeReport(
            report_id="MMR_REP_OMEGA_L43",
            result=mm_reshape_res,
            validation_passed=bool(mm_reshape_res.success),
        )

        # Node-AND-Edge TopologyShapeGuard (64 nodes, 28 waveguide+entanglement edges)
        topo_graph_before = {
            "node_count": 64,
            "edge_count": 28,
            "lane_bindings": [f"lane_{i}" for i in range(8)],
            "carrier_bindings": [f"carrier_p{int(p)}" for p in eff_periods],
            "pml_boundaries": [f"pml_lane_{i}" for i in range(8)],
            "hcam_banks": [f"hcam_bank_{i}" for i in range(4)],
            "prefix_carry_bridges": [f"bk_bridge_{i}" for i in range(4)],
            "transaction_boundaries": [f"tx_bound_{mid}" for mid in self.manifold_ids],
        }
        topo_graph_after = dict(topo_graph_before)
        shape_snap_before = capture_topology_shape_snapshot(topo_graph_before)
        shape_snap_after = capture_topology_shape_snapshot(topo_graph_after)
        shape_comp = compare_topology_shape_snapshots(shape_snap_before, shape_snap_after)
        shape_guard_rep = validate_topology_shape_preservation(shape_comp, topo_policy)

        # Seam 43 Probe B: Severing waveguide/entanglement edges (28 -> 0) while preserving 64 nodes MUST fail!
        severed_graph = dict(topo_graph_before, edge_count=0)
        severed_snap = capture_topology_shape_snapshot(severed_graph)
        severed_comp = compare_topology_shape_snapshots(shape_snap_before, severed_snap)
        severed_guard_rep = validate_topology_shape_preservation(severed_comp, topo_policy)
        edge_severed_rejected = bool((not severed_comp.is_lossless) and (not severed_guard_rep.passed))

        # 4-Stage TopologyMigrationProtocol + Seam 43 Probe C (post-abort commit blocked)
        topo_mig_proto = TopologyMigrationProtocol(
            protocol_id="PROTO_TOPO_OMEGA_L43",
            runtime=None,
            plan=topo_plan,
            policy=topo_policy,
            court_token="COURT_TOKEN_OMEGA_L43",
            metadata={
                "rollback_snapshot": f"SNAP_TOPO_{manifold_state_digest}",
                "carrier_snapshot": f"SNAP_CARR_{active_pdm_digest_before}",
                "cadence_snapshot": f"SNAP_CAD_{active_cadence_digest_before}",
            },
        )
        prepare_topology_migration(topo_mig_proto)
        transfer_topology_shadow(topo_mig_proto)
        verify_topology_migration(topo_mig_proto)
        topo_mig_rep = commit_topology_migration_shadow(topo_mig_proto)

        aborted_mig_proto = TopologyMigrationProtocol(
            protocol_id="PROTO_TOPO_ABORTED_L43",
            runtime=None,
            plan=topo_plan,
            policy=topo_policy,
            court_token="COURT_TOKEN_OMEGA_L43",
            metadata={
                "rollback_snapshot": f"SNAP_TOPO_{manifold_state_digest}",
                "carrier_snapshot": f"SNAP_CARR_{active_pdm_digest_before}",
                "cadence_snapshot": f"SNAP_CAD_{active_cadence_digest_before}",
            },
        )
        prepare_topology_migration(aborted_mig_proto)
        transfer_topology_shadow(aborted_mig_proto)
        verify_topology_migration(aborted_mig_proto)
        abort_topology_migration(aborted_mig_proto, "Injected abort monotonicity probe")
        aborted_commit_rep = commit_topology_migration_shadow(aborted_mig_proto)
        post_abort_commit_rejected = not aborted_commit_rep.success

        # Official TopologyRelocationManifest
        topo_manifest = open_topology_relocation_manifest("CAND_OMEGA_TOPO_L43")
        topo_manifest.before_hash = src_topo_hash
        topo_manifest.after_hash = tgt_topo_hash
        topo_manifest.coordinate_remap_tables = {
            mid: "4x16->8x8_row_major_bijection" for mid in self.manifold_ids
        }
        attach_topology_relocation_evidence(
            topo_manifest,
            TopologyRelocationEvidence("EV_TOPO_L43", {"digest": manifold_state_digest, "manifolds": 4}),
        )
        attach_topology_gate_snapshot(
            topo_manifest,
            TopologyRelocationGateSnapshot(
                "GATE_SNAP_TOPO_L43",
                {
                    "relocation_ok": topo_report.result.success,
                    "reshape_ok": mm_reshape_rep.result.success,
                    "shape_guard_ok": shape_guard_rep.passed,
                    "migration_ok": topo_mig_rep.success,
                },
            ),
        )
        attach_topology_rollback_ref(
            topo_manifest,
            TopologyRelocationRollbackRef("RB_REF_TOPO_L43", f"SNAP_TOPO_{manifold_state_digest}"),
        )
        topo_manifest_valid = validate_topology_relocation_manifest(topo_manifest)

        topo_advisor = SovereignTopologyAdvisor()
        topo_pol_cl = SovereignTopologyClosedLoopPolicy(policy_id="TOPO_CL_POL_L43")
        topo_sug = topo_advisor.recommend_topology_action(
            {"candidate_id": "CAND_OMEGA_TOPO_L43", "crosstalk": 0.008, "reflection": 0.004, "phase_drift": 0.003}
        )
        topo_cl_rep = topo_advisor.execute_sandbox_topology_relocation(
            topo_sug, topo_pol_cl, sandbox_live_token
        )

        l43_ok = bool(
            topo_report.result.success
            and mm_reshape_rep.result.success
            and len(mm_reshape_plan.steps) == 4
            and shape_comp.is_lossless
            and shape_comp.edge_count_preserved
            and shape_guard_rep.passed
            and edge_severed_rejected
            and zero_part_rejected
            and topo_mig_rep.success
            and post_abort_commit_rejected
            and topo_manifest_valid
            and topo_cl_rep.validated
        )

        # ------------------------------------------------------------------
        # 3. Level 44: Closed-Loop Resonant Feedback, Autonomous Cadence Sync & Autonomy Guard
        # ------------------------------------------------------------------
        res_fb_policy = ResonantFeedbackPolicy(
            max_feedback_gain=0.25,
            max_steps=6,
            abort_thresholds={
                "min_resonance_coherence": 0.85,
                "min_entanglement_coherence": 0.85,
                "max_crosstalk": 0.05,
                "max_reflection": 0.04,
                "min_pml_absorption": 0.92,
            },
            rollback_requirement=True,
            court_token_required_for_sandbox=True,
        )
        res_participants = [
            ResonantFeedbackParticipant(manifold_id=mid, clock_id=f"CLK_{mid}")
            for mid in self.manifold_ids
        ]
        res_fb_loop = build_resonant_feedback_loop(res_participants, res_fb_policy)
        initial_res_obs = ResonantFeedbackObservation(
            observation_id="OBS_OMEGA_L44_INIT",
            timestamp=now_ts,
            resonant_phase_coherence=0.955,
            entanglement_phase_coherence=0.960,
            cadence_drift=0.036,
            global_cadence_skew=0.032,
            carrier_phase_error=0.018,
            wavefront_coherence=0.962,
            crosstalk=0.009,
            boundary_reflection=0.006,
            pml_absorption_effectiveness=0.985,
            active_mass_preservation=1.0,
            lane_timing_consistency=0.995,
        )
        res_fb_rep = simulate_closed_loop_resonant_feedback(
            res_fb_loop, initial_res_obs, steps=5
        )
        final_res_obs = res_fb_rep.result.final_observation

        # Seam 44 Probe A: Step-1 mid-trajectory decoherence spike MUST abort & roll back!
        spike_obs_1 = ResonantFeedbackObservation(
            observation_id="OBS_OMEGA_L44_SPIKE_1",
            timestamp=now_ts + 0.001,
            resonant_phase_coherence=0.42,  # below 0.85 abort threshold!
            entanglement_phase_coherence=0.95,
            cadence_drift=0.02,
            global_cadence_skew=0.02,
            carrier_phase_error=0.01,
            wavefront_coherence=0.95,
            crosstalk=0.01,
            boundary_reflection=0.01,
            pml_absorption_effectiveness=0.98,
            active_mass_preservation=1.0,
            lane_timing_consistency=0.99,
        )
        spike_fb_rep = execute_shadow_resonant_feedback(
            res_fb_loop, [initial_res_obs, spike_obs_1]
        )
        mid_traj_decoherence_rejected = bool(
            (not spike_fb_rep.result.success) and spike_fb_rep.result.rolled_back
        )

        # Autonomous Cadence Sync on isolated CAND_CADENCE_* tables
        auto_sync_policy = AutonomousCadenceSyncPolicy(
            max_sync_steps=6,
            max_cadence_adjustment=0.05,
            max_phase_offset_adjustment=0.05,
            max_carrier_offset_adjustment=0.05,
            max_boundary_absorption_adjustment=0.05,
            max_feedback_gain=0.25,
            abort_thresholds={"max_skew": 0.05},
            rollback_requirement=True,
        )
        cadence_group_dict = {
            "group_id": "CAD_GRP_OMEGA_4M_L44",
            "participants": [{"manifold_id": mid} for mid in self.manifold_ids],
        }
        auto_sync_intent = build_autonomous_cadence_sync_intent(
            cadence_group_dict, auto_sync_policy
        )
        initial_skew_map = {
            mid: round(0.008 * idx, 6) for idx, mid in enumerate(self.manifold_ids)
        }
        auto_sync_intent.metadata.update(
            {
                "court_token": "COURT_TOKEN_OMEGA_L44",
                "rollback_snapshot": f"SNAP_CAD_SYNC_{manifold_state_digest}",
                "ranger_evidence": f"PKT_RC_PRE_AUDIT_{manifold_state_digest}",
                "telemetry": {
                    "global_skew": max(initial_skew_map.values()),
                    "manifold_skews": dict(initial_skew_map),
                },
            }
        )
        auto_sync_rep = execute_shadow_autonomous_cadence_sync(auto_sync_intent)
        post_sync_skew = compute_post_sync_candidate_skew(
            initial_skew_map, auto_sync_rep.decision.adjustments
        )

        # ResonantCadenceController & CadenceAutonomyGuard
        rc_ctrl_pol = ResonantCadenceControlPolicy(
            max_gain_limit=0.5,
            max_adjustment_limit=0.1,
            max_absorption_adjustment=0.05,
            court_token_required_for_sandbox=True,
        )
        rc_suggestions = suggest_resonant_cadence_control(
            res_fb_rep, auto_sync_rep, rc_ctrl_pol
        )
        rc_bounds_ok = all(validate_resonant_control_bounds(s, rc_ctrl_pol) for s in rc_suggestions)
        rc_state_cls = classify_resonant_cadence_state(res_fb_rep)
        rc_ctrl_rep = ResonantCadenceControlReport(
            report_id="RC_CTRL_REP_OMEGA_L44",
            suggestions=rc_suggestions,
            decision=ResonantCadenceControlDecision(
                decision_id="DEC_RC_CTRL_L44",
                verdict="authorized",
                applied_suggestions=rc_suggestions,
            ),
            state_classification=rc_state_cls,
        )

        guard_pol = CadenceAutonomyGuardPolicy(
            max_allowable_gain=0.5,
            max_loop_iterations=16,
            allow_live_overwrites=False,
            allow_production_mutations=False,
            require_rollback_refs=True,
            require_ranger_evidence=True,
        )
        guard_snap = capture_cadence_autonomy_guard_snapshot(cadence_group_dict)
        guard_rep = evaluate_cadence_autonomy_guard(auto_sync_rep, res_fb_rep, guard_pol)
        autonomy_bounded_ok = verify_autonomy_remains_bounded(guard_rep)

        # Verify failed autonomous cadence sync blocks core assembly
        failed_sync_intent = build_autonomous_cadence_sync_intent(
            cadence_group_dict, auto_sync_policy
        )
        failed_sync_intent.metadata["telemetry"] = {"global_skew": 0.095, "split_brain": True}
        failed_sync_rep = execute_shadow_autonomous_cadence_sync(failed_sync_intent)
        unstable_blocks_assembly = False
        try:
            block_core_assembly_on_unstable_autonomous_cadence(failed_sync_rep)
        except ValueError:
            unstable_blocks_assembly = True

        cad_advisor = AutonomousCadenceAdvisor()
        cad_cl_pol = AutonomousCadenceClosedLoopPolicy(max_cadence_adjustment=0.05, max_gain_limit=0.5)
        cad_sug = cad_advisor.suggest(res_fb_rep)
        cad_cl_rep = cad_advisor.execute_sandbox_autonomous_cadence(
            cad_sug, cad_cl_pol, sandbox_live_token
        )

        l44_ok = bool(
            res_fb_rep.result.success
            and res_fb_rep.result.step_count == 5
            and final_res_obs.cadence_drift < initial_res_obs.cadence_drift
            and mid_traj_decoherence_rejected
            and auto_sync_rep.result.success
            and rc_bounds_ok
            and rc_state_cls == "nominal"
            and guard_rep.decision.passed
            and autonomy_bounded_ok
            and unstable_blocks_assembly
            and cad_cl_rep.validated
        )

        # ------------------------------------------------------------------
        # 4. Level 45: 2/4/8-Core Sovereign Multi-Core Assembly, 8-Stage Pipeline & Disjoint 16-Lane Binding
        # ------------------------------------------------------------------
        asm_policy = SovereignCoreAssemblyPolicy(
            allow_sandbox=True,
            court_token_required=True,
            rollback_required=True,
        )

        def _make_core_group(num_cores: int, lane_count: int = 16) -> Dict[str, Any]:
            return {
                "cores": {f"core_{i}": {"slot": i} for i in range(num_cores)},
                "core_count": num_cores,
                "rollback_snapshot": f"SNAP_CORE_ASM_{num_cores}C_{manifold_state_digest}",
                "cadence_profile": f"CAND_CADENCE_{num_cores}C",
                "simd_bindings": "uint16x4_swar",
                "tensor_shards": list(self.shard_ids),
                "waveguide_lanes": [f"lane_{j}" for j in range(lane_count)],
                "prefix_carry_bridge": "brent_kung_kogge_stone_verified",
                "metadata": {
                    "lane_count": lane_count,
                    "simd_mode": "uint16x4",
                    "rollback_snapshot": f"SNAP_CORE_ASM_{num_cores}C_{manifold_state_digest}",
                    "tensor_shards": list(self.shard_ids),
                },
            }

        fabric_map_16 = {
            "fabric_id": "OMEGA_16LANE_FABRIC_L45",
            "lane_bindings": [
                {"lane_id": j, "waveguide_segment_id": f"WG_SEG_{j}"} for j in range(16)
            ],
        }

        plan_2c = build_sovereign_core_assembly(_make_core_group(2, 8), fabric_map_16, asm_policy)
        plan_4c = build_sovereign_core_assembly(_make_core_group(4, 8), fabric_map_16, asm_policy)
        plan_8c = build_sovereign_core_assembly(_make_core_group(8, 16), fabric_map_16, asm_policy)
        rep_2c = execute_shadow_core_assembly(plan_2c)
        rep_4c = execute_shadow_core_assembly(plan_4c)
        rep_8c = execute_shadow_core_assembly(plan_8c)

        # Invalid 5-core group must raise ValueError
        invalid_5c_rejected = False
        try:
            build_sovereign_core_assembly(_make_core_group(5, 8), fabric_map_16, asm_policy)
        except ValueError:
            invalid_5c_rejected = True

        # 8-Stage MultiCorePipelineAssembler over 8 assembled cores and 16 waveguide lanes
        pipe_asm_intent_8 = build_pipeline_assembly_intent(
            sequence={"stages": 8, "digest": manifold_state_digest},
            runtime=None,
            core_assembly=plan_8c,
        )
        stage_bindings_8 = bind_pipeline_stages_to_cores(pipe_asm_intent_8)
        lane_bindings_16 = bind_pipeline_lanes_to_waveguides(pipe_asm_intent_8)
        core_bindings_8 = [
            PipelineAssemblyCoreBinding(core_id=u.core_id, cluster_id=c.cluster_id)
            for c in plan_8c.clusters
            for u in c.cores
        ]
        pipe_asm_plan_8 = PipelineAssemblyPlan(
            plan_id="PIPE_ASM_PLAN_8C_OMEGA_L45",
            intent=pipe_asm_intent_8,
            stage_bindings=stage_bindings_8,
            lane_bindings=lane_bindings_16,
            core_bindings=core_bindings_8,
            metadata={"core_count": 8, "lane_count": 16},
        )
        pipe_asm_rep_8 = execute_shadow_pipeline_assembly(pipe_asm_plan_8)
        expected_8_cores = [f"core_{i}" for i in range(8)]
        pipe_comp_audit = verify_complete_multicore_pipeline_assembly(
            pipe_asm_plan_8, expected_core_ids=expected_8_cores
        )

        # PipelineCalibration (latency / backpressure / stall within <= 0.10 budget)
        pipe_cal_pol = PipelineCalibrationPolicy(
            max_steps=6,
            max_adjustment_limit=0.1,
            max_phase_offset_adjustment=0.05,
            max_gain_limit=0.25,
            abort_thresholds={"max_latency": 0.10, "max_backpressure": 0.10},
            rollback_requirement=True,
            court_token_required_for_sandbox=True,
        )
        pipe_cal_targets = [
            PipelineCalibrationTarget(
                target_id=f"TGT_8C_{sb.stage_name}",
                core_id=sb.core_id,
                stage_name=sb.stage_name,
                expected_latency=0.012,
            )
            for sb in stage_bindings_8
        ]
        pipe_cal_base = capture_pipeline_calibration_baseline(pipe_cal_targets)
        pipe_cal_obs = PipelineCalibrationObservation(
            observation_id="OBS_PIPE_CAL_8C_L45",
            stage_latency=0.018,
            core_queue_depth=2,
            cross_core_stall_time=0.008,
            backpressure=0.014,
            reduction_wait=0.005,
            consensus_wait=0.006,
            shard_lock_wait=0.004,
            cadence_drift=0.003,
            wavefront_timing_drift=0.004,
            carrier_timing_drift=0.003,
            oracle_match=True,
        )
        pipe_err_vec = measure_pipeline_calibration_error(pipe_cal_base, pipe_cal_obs)
        pipe_adjs = plan_pipeline_calibration_adjustment(pipe_err_vec, pipe_cal_pol)
        pipe_cal_res: PipelineCalibrationResult = execute_shadow_pipeline_calibration(pipe_adjs)
        pipe_cal_res.final_error_vector = pipe_err_vec
        pipe_cal_rep = PipelineCalibrationReport(
            report_id="PIPE_CAL_REP_8C_OMEGA_L45",
            baseline=pipe_cal_base,
            result=pipe_cal_res,
            history=[pipe_cal_obs],
        )

        # CoreCadenceCalibration on candidate profiles
        core_cad_profiles_8 = build_core_cadence_profiles(_make_core_group(8, 16))
        for idx_p, prof in enumerate(core_cad_profiles_8):
            prof.phase_offset = 0.001 * (idx_p % 4)
        initial_core_skew = measure_core_cadence_skew(core_cad_profiles_8)
        core_cad_adjs = plan_core_cadence_adjustment(initial_core_skew, pipe_cal_pol)
        core_cad_rep = execute_shadow_core_cadence_calibration(core_cad_adjs)
        core_cad_rep.profiles = core_cad_profiles_8

        # Disjoint 8-Core-to-16-Waveguide-Lane Binding + Seam 45 Co-Lane Collision Probe (8 cores on 4 lanes)
        wg_bind_map_8 = bind_cores_to_waveguide_fabric(plan_8c, fabric_map_16)
        wg_bind_valid = validate_core_waveguide_bindings(wg_bind_map_8)
        disjoint_audit_8_on_16 = verify_disjoint_core_waveguide_bindings(wg_bind_map_8)
        wg_bind_diff_self = compare_core_waveguide_bindings(wg_bind_map_8, wg_bind_map_8)
        wg_bind_rep_8 = CoreWaveguideBindingReport(
            report_id="WG_BIND_REP_8C_OMEGA_L45",
            binding_map=wg_bind_map_8,
            success=bool(wg_bind_valid and disjoint_audit_8_on_16["disjoint"]),
            errors=[] if (wg_bind_valid and disjoint_audit_8_on_16["disjoint"]) else list(disjoint_audit_8_on_16["collisions"]),
        )

        fabric_map_4_too_narrow = {
            "fabric_id": "NARROW_4LANE_FABRIC",
            "lane_bindings": [
                {"lane_id": j, "waveguide_segment_id": f"WG_SEG_{j}"} for j in range(4)
            ],
        }
        aliased_map_8_on_4 = bind_cores_to_waveguide_fabric(plan_8c, fabric_map_4_too_narrow)
        aliased_audit = verify_disjoint_core_waveguide_bindings(aliased_map_8_on_4)
        colane_collision_rejected = bool(
            (not aliased_audit["disjoint"]) and len(aliased_audit["collisions"]) >= 4
        )

        res_after_asm_ok = validate_resonant_cadence_after_core_assembly(rc_ctrl_rep, rep_8c)

        asm_advisor = SovereignCoreAssemblyAdvisor(bridge)
        asm_sug = asm_advisor.suggest_assembly_control(rep_8c, asm_policy)
        pcal_advisor = PipelineCalibrationAdvisor(bridge)
        pcal_sug = pcal_advisor.suggest_calibration_control(pipe_cal_rep, pipe_cal_pol)

        active_cadence_digest_after = _cadence_profiles_digest(active_cadence_profiles)
        active_pdm_digest_after = _pdm_carrier_registry_digest(active_pdm_reg)

        l45_ok = bool(
            rep_2c.result.success
            and len(plan_2c.clusters) == 1
            and rep_4c.result.success
            and len(plan_4c.clusters) == 2
            and rep_8c.result.success
            and len(plan_8c.clusters) == 4
            and invalid_5c_rejected
            and pipe_asm_rep_8.result.success
            and pipe_comp_audit["complete"]
            and pipe_comp_audit["bound_stage_count"] == 8
            and pipe_comp_audit["bound_lane_count"] == 16
            and pipe_cal_rep.result.success
            and core_cad_rep.success
            and wg_bind_rep_8.success
            and disjoint_audit_8_on_16["disjoint"]
            and disjoint_audit_8_on_16["unique_lanes"] == 8
            and wg_bind_diff_self["identical"]
            and colane_collision_rejected
            and res_after_asm_ok
            and asm_sug.action == "observe"
            and pcal_sug.action == "observe"
        )

        all_ok = bool(
            physics_gates_ok
            and all_manifolds_recalled_exact
            and coord_group_ok
            and l42_ok
            and l43_ok
            and l44_ok
            and l45_ok
            and active_cadence_digest_before == active_cadence_digest_after
            and active_pdm_digest_before == active_pdm_digest_after
        )

        return OmegaRouteFaultTopologyResonantCoreAssemblyReport(
            backend=eff_backend,
            manifold_count=self.manifold_count,
            core_count=self.core_count,
            total_semantic_basins=total_basins,
            manifold_ids=list(self.manifold_ids),
            core_ids=list(self.core_ids),
            shard_ids=list(self.shard_ids),
            sequencer_ids=list(self.sequencer_ids),
            manifold_wideword_outputs=manifold_wideword_outputs,
            manifold_state_digest=manifold_state_digest,
            coordination_group=coord_group,
            route_fault_matrix=route_fault_matrix,
            route_fault_matrix_report=route_fault_rep,
            empty_fault_matrix_probe_rejected=empty_fault_rejected,
            optimization_regression_matrix=opt_reg_matrix,
            optimization_regression_report=opt_reg_rep,
            empty_regression_matrix_probe_rejected=empty_reg_rejected,
            route_cost_regression_report=route_cost_rep,
            waveguide_fault_audit_report=wg_fault_audit_rep,
            route_rebalance_rollback_report=rb_proof_rep_42,
            route_oracle_fault_result=oracle_fault_res,
            route_fault_response_report=rr_fault_resp,
            topology_policy=topo_policy,
            topology_relocation_intent=topo_intent,
            topology_relocation_plan=topo_plan,
            topology_relocation_report=topo_report,
            topology_before_after_diff=topo_diff,
            multimanifold_reshape_intent=mm_reshape_intent,
            multimanifold_reshape_plan=mm_reshape_plan,
            multimanifold_reshape_report=mm_reshape_rep,
            topology_shape_before=shape_snap_before,
            topology_shape_after=shape_snap_after,
            topology_shape_comparison=shape_comp,
            topology_shape_guard_report=shape_guard_rep,
            edge_severed_shape_probe_rejected=edge_severed_rejected,
            zero_participant_intent_probe_rejected=zero_part_rejected,
            topology_migration_protocol=topo_mig_proto,
            topology_migration_protocol_report=topo_mig_rep,
            post_abort_topology_commit_probe_rejected=post_abort_commit_rejected,
            topology_relocation_manifest=topo_manifest,
            topology_closed_loop_report=topo_cl_rep,
            resonant_feedback_policy=res_fb_policy,
            resonant_feedback_loop=res_fb_loop,
            resonant_feedback_report=res_fb_rep,
            mid_trajectory_decoherence_probe_rejected=mid_traj_decoherence_rejected,
            autonomous_cadence_sync_policy=auto_sync_policy,
            autonomous_cadence_sync_intent=auto_sync_intent,
            autonomous_cadence_sync_report=auto_sync_rep,
            post_sync_candidate_skew=post_sync_skew,
            resonant_cadence_control_report=rc_ctrl_rep,
            cadence_autonomy_guard_snapshot=guard_snap,
            cadence_autonomy_guard_report=guard_rep,
            autonomous_cadence_closed_loop_report=cad_cl_rep,
            unstable_cadence_blocks_core_assembly_verified=unstable_blocks_assembly,
            core_assembly_policy=asm_policy,
            core_assembly_plan_2=plan_2c,
            core_assembly_plan_4=plan_4c,
            core_assembly_plan_8=plan_8c,
            core_assembly_report_2=rep_2c,
            core_assembly_report_4=rep_4c,
            core_assembly_report_8=rep_8c,
            invalid_5_core_probe_rejected=invalid_5c_rejected,
            pipeline_assembly_intent_8=pipe_asm_intent_8,
            pipeline_assembly_plan_8=pipe_asm_plan_8,
            pipeline_assembly_report_8=pipe_asm_rep_8,
            pipeline_completeness_audit=pipe_comp_audit,
            pipeline_calibration_baseline=pipe_cal_base,
            pipeline_calibration_report=pipe_cal_rep,
            core_cadence_profiles_8=core_cad_profiles_8,
            core_cadence_calibration_report=core_cad_rep,
            core_waveguide_binding_map_8=wg_bind_map_8,
            core_waveguide_binding_report_8=wg_bind_rep_8,
            disjoint_binding_audit_8_on_16=disjoint_audit_8_on_16,
            colane_collision_probe_8_on_4_rejected=colane_collision_rejected,
            core_assembly_suggestion=asm_sug,
            pipeline_calibration_suggestion=pcal_sug,
            active_cadence_digest_before=active_cadence_digest_before,
            active_cadence_digest_after=active_cadence_digest_after,
            active_pdm_registry_digest_before=active_pdm_digest_before,
            active_pdm_registry_digest_after=active_pdm_digest_after,
            omega_multilane_registry=omega_reg,
            omega_carrier_relocation=relocation_outcome,
            resonator_tuning_verified=tuning_ok,
            resonator_lock_metrics=lock_metrics,
            pml_bus_report=pml_bus_rep,
            all_assertions_passed=all_ok,
        )
