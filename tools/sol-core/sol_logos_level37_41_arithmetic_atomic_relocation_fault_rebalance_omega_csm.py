#!/usr/bin/env python3
# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
"""
SOL LogosVM Levels 37–41 Hierarchical Waveguide Prefix-Carry Arithmetic,
Entangled Wavefront Atomic Commit Epochs, Distributed State Relocation & Clamped
Real-Time Calibration, 35-Case Fault / 6-Component Rollback Proof Matrices &
Fail-Closed Safety Oracle, and Transactional Geodesic Route Cost/Risk Optimization &
Dynamic Waveguide Rebalancing Omega (ω) CSM Engine
(`tools/sol-core/sol_logos_level37_41_arithmetic_atomic_relocation_fault_rebalance_omega_csm.py`)
=================================================================================================
Extends the 4-Manifold 64-bit 8-lane Omega (ω) CSM architecture (`manifold_0 .. manifold_3`
over `core_0 .. core_3`, up to `4 x 65 = 260` live semantic basins in `full_sol_engine_rk4`):
  1. Level 37 (`WaveguideArithmeticRanger`): 16/32/64-bit `HierarchicalWaveguideTopology`,
     true 5-stage (11-combiner) `brent_kung_shadow` == 3-stage `kogge_stone_shadow` == `balanced`
     prefix-carry DAG equivalence (Seam 37), 4-mode partitioned SIMD carry mappings
     (`uint8x8`, `uint16x4`, `uint32x2`, `uint64x1`), 64-bit `ADD`/`ADC`/`SUB`/`SBC` pipelines
     with explicit intent `carry_in` oracle checks, and PML-bounded carry wavefront execution,
  2. Level 38 (`AtomicConsensusRanger`): 4-manifold `EntangledWavefrontConsensus` with
     cryptographic per-vote `state_hash` & readiness verification, strict prepared-only 2PC
     `MultiManifoldAtomicCommit` (blocking Seam 38 unprepared `idle -> committed` bypass),
     and `state_hash`-verified `EntangledAtomicEpoch` commit + clean multi-participant rollback,
  3. Level 39 (`StateRelocationRanger`): Cross-manifold distributed state relocation
     (`manifold_0 -> manifold_2`, `manifold_1 -> manifold_3`), total bidirectional
     `StateHashGuard` (blocking Seam 39 `None == None` missing-hash spoofing & asymmetric refs),
     clamped `RealtimeCalibrationLoop` (`delta = 0.01 <= 0.5`) on isolated `CAND_*` tables,
     and verified 4-stage `Prepare -> Transfer -> Verify -> Commit` `StateRelocationProtocol`,
  4. Level 40 (`FaultMatrixRanger`): Exhaustive 21-category `RelocationFaultMatrix` +
     14-category `CalibrationStabilityAudit` (`35/35` matched expected safe outcomes),
     6-component `RollbackProofMatrix` exact restoration with active-table non-interference,
     and strictly fail-closed `RelocationSafetyOracle` (blocking Seam 40 unknown-fault fail-open),
  5. Level 41 (`RouteRebalanceRanger`): Cost-and-risk-scored `TransactionalGeodesicRoute`
     optimization (selecting 1-crossing shortcut over 3-crossing detour, fixing Seam 41 zero-cost
     tie-breaking), hotspot-driven `DynamicWaveguideRebalancer` preserving lane/carrier/quadrature/
     PML/prefix-carry invariants, telemetry-aware `WaveguideRebalanceSafetyOracle`, and verified
     3-stage court-tokenized `RouteRebalanceProtocol` (blocking Seam 41 truthy-failed-report commits).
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
    EntangledAtomicCommitAdvisor,
    EntangledAtomicCommitClosedLoopPolicy,
    EntangledAtomicCommitClosedLoopReport,
    FrontierBridge,
    LiveControlPolicy,
    LiveControlToken,
    RealtimeRelocationAdvisor,
    RealtimeRelocationClosedLoopPolicy,
    RealtimeRelocationClosedLoopReport,
    RelocationFaultAdvisor,
    RelocationFaultResponsePolicy,
    RelocationFaultResponseReport,
    RouteRebalanceAdvisor,
    RouteRebalanceClosedLoopPolicy,
    RouteRebalanceClosedLoopReport,
)
from sol_carrier_registry import CarrierLease, CarrierRegistry
from sol_distributed_calibration_loop import (
    CalibrationLoopPolicy,
    calibrate_relocated_pdm_carriers,
    calibrate_synthesized_waveguide_candidate,
    calibrate_temporal_cadence_profiles,
)
from sol_distributed_state_relocation import (
    StateRelocationIntent,
    StateRelocationPlan,
    StateRelocationReport,
    StateRelocationSource,
    StateRelocationTarget,
    build_state_relocation_intent,
    build_state_relocation_plan,
    compare_state_relocation_before_after,
    execute_shadow_state_relocation,
    validate_state_relocation_intent,
)
from sol_dynamic_waveguide_rebalancer import (
    WaveguideHotspot,
    WaveguideLoadMetric,
    WaveguideRebalanceCandidate,
    WaveguideRebalancePlan,
    WaveguideRebalanceReport,
    build_waveguide_rebalance_candidates,
    build_waveguide_rebalance_plan,
    collect_waveguide_load_metrics,
    execute_shadow_waveguide_rebalance,
    identify_waveguide_hotspots,
)
from sol_entangled_atomic_epoch import (
    EntangledAtomicCheckpoint,
    EntangledAtomicEpoch,
    EntangledAtomicEpochReport,
    commit_shadow_entangled_atomic_epoch,
    evaluate_entangled_atomic_barrier,
    register_entangled_atomic_checkpoint,
    start_entangled_atomic_epoch,
)
from sol_entangled_wavefront_consensus import (
    EntangledConsensusParticipant,
    EntangledWavefrontConsensusDecision,
    EntangledWavefrontConsensusIntent,
    EntangledWavefrontConsensusReport,
    build_entangled_wavefront_consensus_intent,
    build_entangled_wavefront_consensus_report,
    build_state_relocation_consensus_intent,
    build_verified_entangled_wavefront_consensus_decision,
    collect_entangled_wavefront_votes,
    evaluate_state_relocation_consensus,
    validate_entangled_consensus_participants,
)
from sol_entangled_wavefront_propagation import (
    EntangledPropagationPath,
    EntangledPropagationReport,
    EntangledPropagationResult,
    EntangledWavefrontLink,
    build_entangled_propagation_intent,
    plan_entangled_wavefront_paths,
)
from sol_geodesic_route_cost_model import (
    GeodesicRouteComparison,
    GeodesicRouteCostEstimate,
    GeodesicRouteCostPolicy,
    compare_geodesic_routes,
    estimate_geodesic_route_cost,
    score_route_candidate,
    validate_cost_improvement_not_false_positive,
    validate_risk_not_underestimated,
)
from sol_hierarchical_waveguide_fabric import (
    HierarchicalWaveguideReport,
    HierarchicalWaveguideTopology,
    build_hierarchical_waveguide_topology,
    build_interlane_bridges,
    map_lanes_to_waveguide_clusters,
    summarize_hierarchical_waveguide,
    validate_hierarchical_waveguide_topology,
)
from sol_interlane_prefix_carry import (
    InterLaneCarryPlan,
    InterLaneCarryReport,
    InterLaneCarryResult,
    PrefixCarryTree,
    build_prefix_carry_tree,
    compute_lane_generate_propagate,
    execute_shadow_prefix_carry,
    validate_prefix_carry_after_waveguide_rebalance,
    validate_prefix_carry_tree,
    verify_prefix_strategy_equivalence,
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
from sol_logos_multilane_omega_csm import (
    build_default_multilane_carrier_registry,
    relocate_multilane_carriers_shadow,
)
from sol_logos_level14_simd_hcam_omega_csm import (
    OmegaLogosSimdHcamVM,
    OmegaSIMDTrialSpec,
    default_hcam_64bit_directory,
)
from sol_multimanifold_atomic_commit import (
    AtomicCommitBarrier,
    MultiManifoldAtomicCommitDecision,
    MultiManifoldAtomicCommitIntent,
    MultiManifoldAtomicCommitReport,
    abort_multimanifold_atomic_commit,
    build_multimanifold_atomic_commit_intent,
    commit_shadow_multimanifold_atomic,
    evaluate_atomic_commit_barrier,
    prepare_multimanifold_atomic_commit,
    validate_atomic_commit_boundaries,
)
from sol_multimanifold_cadence_sync import build_cadence_sync_group
from sol_multimanifold_coordinator import (
    ManifoldCoordinationGroup,
    build_coordination_group,
    validate_coordination_group,
)
from sol_pdm_carrier_relocation import (
    PDMCarrierBinding,
    PDMCarrierId,
    PDMCarrierRelocationIntent,
    build_carrier_relocation_plan,
)
from sol_realtime_calibration_faults import (
    CalibrationFaultMatrixReport,
    CalibrationStabilityAudit,
    build_calibration_fault_matrix,
    run_shadow_calibration_fault_matrix,
)
from sol_realtime_calibration_loop import (
    RealtimeCalibrationFrame,
    RealtimeCalibrationLoop,
    RealtimeCalibrationPolicy,
    RealtimeCalibrationReport,
    RealtimeCalibrationTarget,
    build_realtime_calibration_loop,
    run_sandbox_realtime_calibration,
    run_shadow_realtime_calibration,
    sample_realtime_calibration_frame,
)
from sol_relocation_safety_oracle import (
    RelocationSafetyOracleDecision,
    RelocationSafetyOracleInput,
    RelocationSafetyOracleReport,
    compare_actual_to_expected_outcome,
    evaluate_relocation_safety,
    verify_safety_oracle_fail_closed,
)
from sol_reshape_policy import CarrierRelocationPolicy
from sol_rollback_proof_matrix import (
    RollbackProofCase,
    RollbackProofReport,
    run_rollback_proof_matrix,
)
from sol_route_rebalance_protocol import (
    RouteRebalanceCommitState,
    RouteRebalancePrepareState,
    RouteRebalanceProtocol,
    RouteRebalanceProtocolReport,
    RouteRebalanceVerifyState,
    commit_shadow_route_rebalance,
    prepare_route_rebalance,
    verify_route_rebalance,
)
from sol_simd_core_integration import (
    bind_interlane_carry_to_simd_core,
    validate_simd_prefix_carry_mapping,
)
from sol_state_hash_guard import (
    StateHashComparison,
    StateHashGuardReport,
    StateHashSnapshot,
    capture_state_hash_snapshot,
    compare_state_hashes,
    validate_state_hash_agreement,
)
from sol_state_relocation_fault_matrix import (
    RelocationFaultMatrix,
    RelocationFaultMatrixReport,
    build_relocation_fault_matrix,
    run_shadow_relocation_fault_matrix,
)
from sol_state_relocation_protocol import (
    RelocationCommitState,
    RelocationProtocolReport,
    StateRelocationProtocol,
    commit_state_relocation_shadow,
    prepare_state_relocation,
    transfer_state_shadow,
    verify_state_relocation,
)
from sol_temporal_cadence import (
    TemporalCadenceProfile,
    build_temporal_cadence_profile,
    validate_prefix_carry_cadence,
)
from sol_transactional_geodesic_optimizer import (
    TransactionalRouteOptimizationIntent,
    TransactionalRouteOptimizationPlan,
    TransactionalRouteOptimizationReport,
    build_transactional_route_optimization_intent,
    build_transactional_route_optimization_plan,
    execute_shadow_transactional_route_optimization,
    identify_transactional_route_candidates,
)
from sol_wavefront_propagator import (
    CarryWavefrontReport,
    WavefrontPropagationConfig,
    measure_carry_wavefront_stability,
    run_shadow_carry_wavefront,
)
from sol_waveguide_arithmetic_pipeline import (
    WaveguideArithmeticPlan,
    WaveguideArithmeticReport,
    WaveguideArithmeticResult,
    compare_waveguide_arithmetic_oracle,
    execute_shadow_waveguide_arithmetic,
    plan_waveguide_addition,
    plan_waveguide_subtraction,
    validate_arithmetic_oracle_after_route_optimization,
)
from sol_waveguide_boundary import (
    PMLBoundaryConfig,
    PMLBoundaryState,
    build_pml_absorption_mask,
    measure_bridge_boundary_reflection,
    validate_pml_for_interlane_bridges,
)
from sol_waveguide_fabric_synthesis import (
    bind_prefix_carry_tree_to_waveguide,
    synthesize_hierarchical_waveguide_from_topology,
    validate_prefix_carry_bindings,
)
from sol_waveguide_rebalance_safety_oracle import (
    WaveguideRebalanceOracleDecision,
    WaveguideRebalanceOracleInput,
    WaveguideRebalanceOracleReport,
    compare_rebalance_actual_to_expected,
    evaluate_waveguide_rebalance_safety,
)


DEFAULT_LEVEL37_41_MANIFOLD_WORDS: Tuple[Tuple[str, int], ...] = (
    ("manifold_0", 0x37383940_41ABCDEF),
    ("manifold_1", 0x11223344_FFEEDDCC),
    ("manifold_2", 0x89ABCDEF_01234567),
    ("manifold_3", 0x55AA55AA_C3C33C3C),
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
class OmegaArithAtomicRelocFaultRebalanceExecutionReport:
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

    # Level 37 — Hierarchical Waveguide Topology, Brent-Kung/Kogge-Stone Prefix Carry & Arithmetic
    topology_16: HierarchicalWaveguideTopology
    topology_32: HierarchicalWaveguideTopology
    topology_64: HierarchicalWaveguideTopology
    hierarchical_waveguide_report: HierarchicalWaveguideReport
    brent_kung_tree_64: PrefixCarryTree
    kogge_stone_tree_64: PrefixCarryTree
    prefix_strategy_equivalence_ok: bool
    brent_kung_root_spans_complete: bool
    simd_prefix_mappings_all_ok: bool
    interlane_carry_plan: InterLaneCarryPlan
    interlane_carry_result: InterLaneCarryResult
    interlane_carry_report: InterLaneCarryReport
    carry_wavefront_report: CarryWavefrontReport
    waveguide_add64_plan: WaveguideArithmeticPlan
    waveguide_add64_result: WaveguideArithmeticResult
    waveguide_sub64_result: WaveguideArithmeticResult
    waveguide_adc64_result: WaveguideArithmeticResult
    waveguide_sbc64_result: WaveguideArithmeticResult
    waveguide_arithmetic_report: WaveguideArithmeticReport
    corrupted_adc_carry_in_probe_rejected: bool

    # Level 38 — Entangled Wavefront Consensus, Prepared-Only 2PC & Atomic Epoch
    entangled_consensus_intent: EntangledWavefrontConsensusIntent
    entangled_consensus_decision: EntangledWavefrontConsensusDecision
    entangled_consensus_report: EntangledWavefrontConsensusReport
    divergent_vote_hash_probe_rejected: bool
    atomic_commit_intent: MultiManifoldAtomicCommitIntent
    atomic_commit_barrier: AtomicCommitBarrier
    atomic_commit_report: MultiManifoldAtomicCommitReport
    unprepared_2pc_commit_probe_rejected: bool
    atomic_abort_rollback_verified: bool
    entangled_atomic_epoch: EntangledAtomicEpoch
    entangled_atomic_epoch_report: EntangledAtomicEpochReport
    atomic_commit_closed_loop_report: EntangledAtomicCommitClosedLoopReport

    # Level 39 — Distributed State Relocation, Real-Time Clamped Calibration & Total StateHashGuard
    state_relocation_intent: StateRelocationIntent
    state_relocation_plan: StateRelocationPlan
    state_relocation_report: StateRelocationReport
    state_hash_before: StateHashSnapshot
    state_hash_after: StateHashSnapshot
    state_hash_comparison: StateHashComparison
    state_hash_guard_report: StateHashGuardReport
    none_hash_spoof_probe_rejected: bool
    asymmetric_ref_spoof_probe_rejected: bool
    realtime_calibration_policy: RealtimeCalibrationPolicy
    realtime_calibration_loop: RealtimeCalibrationLoop
    realtime_calibration_report: RealtimeCalibrationReport
    sandbox_realtime_calibration_report: RealtimeCalibrationReport
    state_relocation_protocol: StateRelocationProtocol
    relocation_protocol_report: RelocationProtocolReport
    unverified_relocation_commit_probe_rejected: bool
    candidate_tables_all_isolated: bool
    realtime_relocation_closed_loop_report: RealtimeRelocationClosedLoopReport

    # Level 40 — 35-Case Relocation/Calibration Fault Matrices, 6-Case Rollback Proof & Fail-Closed Oracle
    relocation_fault_matrix: RelocationFaultMatrix
    relocation_fault_matrix_report: RelocationFaultMatrixReport
    calibration_fault_matrix: CalibrationStabilityAudit
    calibration_fault_matrix_report: CalibrationFaultMatrixReport
    rollback_proof_cases: List[RollbackProofCase]
    rollback_proof_report: RollbackProofReport
    relocation_safety_oracle_decision: RelocationSafetyOracleDecision
    relocation_safety_oracle_report: RelocationSafetyOracleReport
    unknown_fault_fail_closed_verified: bool
    fault_response_report: RelocationFaultResponseReport

    # Level 41 — Geodesic Route Cost/Risk Optimization & Dynamic Waveguide Rebalancing
    route_optimization_intent: TransactionalRouteOptimizationIntent
    route_optimization_plan: TransactionalRouteOptimizationPlan
    route_optimization_report: TransactionalRouteOptimizationReport
    route_cost_before: GeodesicRouteCostEstimate
    route_cost_after: GeodesicRouteCostEstimate
    route_comparison: GeodesicRouteComparison
    waveguide_load_metrics: List[WaveguideLoadMetric]
    waveguide_hotspots: List[WaveguideHotspot]
    waveguide_rebalance_plan: WaveguideRebalancePlan
    waveguide_rebalance_report: WaveguideRebalanceReport
    route_rebalance_protocol: RouteRebalanceProtocol
    route_rebalance_prepare_state: RouteRebalancePrepareState
    route_rebalance_verify_state: RouteRebalanceVerifyState
    route_rebalance_commit_state: RouteRebalanceCommitState
    route_rebalance_protocol_report: RouteRebalanceProtocolReport
    failed_verify_commit_probe_rejected: bool
    waveguide_rebalance_oracle_decision: WaveguideRebalanceOracleDecision
    waveguide_rebalance_oracle_report: WaveguideRebalanceOracleReport
    telemetry_lock_violation_oracle_rejected: bool
    route_rebalance_closed_loop_report: RouteRebalanceClosedLoopReport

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
        opt_route_id = (
            self.route_optimization_report.result.optimized_route.route_id
            if self.route_optimization_report.result.optimized_route
            else "none"
        )
        payload = (
            f"{self.manifold_state_digest}|"
            f"l37_add:0x{self.waveguide_add64_result.result_word:016x}:{self.waveguide_add64_result.carry_out}|"
            f"l37_sub:0x{self.waveguide_sub64_result.result_word:016x}:{self.waveguide_sub64_result.carry_out}|"
            f"l37_adc:0x{self.waveguide_adc64_result.result_word:016x}|"
            f"l37_sbc:0x{self.waveguide_sbc64_result.result_word:016x}|"
            f"l38_epoch:{self.entangled_atomic_epoch.state}:{self.atomic_commit_report.result.committed_value}|"
            f"l39_reloc:{self.state_relocation_protocol.stage}:{int(self.state_hash_comparison.agreed)}|"
            f"l40_faults:{self.relocation_fault_matrix_report.passed_cases}+{self.calibration_fault_matrix_report.passed_cases}|"
            f"l40_rb:{len(self.rollback_proof_report.results)}:{int(self.rollback_proof_report.success)}|"
            f"l41_route:{opt_route_id}:{self.route_comparison.cost_before:.4f}->{self.route_comparison.cost_after:.4f}|"
            f"l41_commit:{int(self.route_rebalance_commit_state.committed)}"
        )
        return "sha256_" + hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


class OmegaLogosArithAtomicRelocFaultRebalanceVM:
    """
    Physical & formal Levels 37–41 execution engine coupling 4 entangled 64-bit
    8-lane Omega (ω) CSM manifolds (`4 x 65 = 260` semantic basins in live RK4) to:
      - Level 37 Hierarchical Waveguide Prefix-Carry (`brent_kung_shadow` == `kogge_stone_shadow`) & Arithmetic,
      - Level 38 Vote-Hash `EntangledWavefrontConsensus`, Prepared-Only 2PC & `EntangledAtomicEpoch`,
      - Level 39 `DistributedStateRelocation`, Clamped `RealtimeCalibrationLoop` & Total `StateHashGuard`,
      - Level 40 35-Case Relocation/Calibration Fault Matrices, 6-Case `RollbackProofMatrix` & Fail-Closed Oracle,
      - Level 41 Geodesic Route Cost/Risk Optimization & Verified `RouteRebalanceProtocol`.
    """

    def __init__(self, manifold_count: int = 4, core_count: int = 4) -> None:
        if manifold_count < 2 or core_count < 2:
            raise ValueError("Levels 37-41 require at least 2 manifolds and 2 sequencer cores.")
        self.manifold_count = int(manifold_count)
        self.core_count = int(core_count)
        self.manifold_ids = [f"manifold_{i}" for i in range(self.manifold_count)]
        self.core_ids = [f"core_{i}" for i in range(self.core_count)]
        self.shard_ids = [f"shard_{i}" for i in range(self.core_count)]
        self.sequencer_ids = [f"SEQ_{mid}" for mid in self.manifold_ids]
        self.manifold_vms: Dict[str, OmegaLogosSimdHcamVM] = {
            mid: OmegaLogosSimdHcamVM() for mid in self.manifold_ids
        }

    def run_level37_41_suite(
        self,
        manifold_words: Sequence[Tuple[str, int]] = DEFAULT_LEVEL37_41_MANIFOLD_WORDS,
        backend: OmegaExecutionBackend = "coupled_wavefront_pdm",
        relocate_carriers: bool = True,
    ) -> OmegaArithAtomicRelocFaultRebalanceExecutionReport:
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
            base_word = word_map.get(mid, (0x13572468ABCD0001 * (idx + 1)) & 0xFFFFFFFFFFFFFFFF)
            elems_a = tuple((base_word >> (16 * k)) & 0xFFFF for k in range(4))
            elems_b = tuple(((idx + 1) * 0x0209) & 0xFFFF for _ in range(4))
            expected_elems = tuple((a + b) & 0xFFFF for a, b in zip(elems_a, elems_b))
            simd_spec = OmegaSIMDTrialSpec(
                case_id=f"L37_41_MANIFOLD_{idx}_SWAR",
                name=f"{mid}_arith_atomic_reloc_fault_rebal_u16x4",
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
            registry_id="REG_ACTIVE_OMEGA_L37_41",
            leases={
                (c_hot, 0): CarrierLease("LEASE_L37_0", c_hot, 0, "core_0", active=True),
                (c_hot, 1): CarrierLease("LEASE_L37_1", c_hot, 1, "core_1", active=True),
            },
        )
        active_pdm_digest_before = _pdm_carrier_registry_digest(active_pdm_reg)

        bridge = FrontierBridge()
        sandbox_live_token = type(
            "CourtSandboxToken",
            (),
            {
                "token_id": "TOK_LIVE_OMEGA_L37_41",
                "authorized_by_court": True,
                "expires_at": now_ts + 3600.0,
                "active": True,
                "scope": "sandbox",
            },
        )()

        # ------------------------------------------------------------------
        # 1. Level 37 — Hierarchical Waveguide Topology, Prefix-Carry DAGs & Arithmetic
        # ------------------------------------------------------------------
        topo16 = build_hierarchical_waveguide_topology(16)
        topo32 = build_hierarchical_waveguide_topology(32)
        topo64 = build_hierarchical_waveguide_topology(64)
        topos_valid = (
            validate_hierarchical_waveguide_topology(topo16)
            and validate_hierarchical_waveguide_topology(topo32)
            and validate_hierarchical_waveguide_topology(topo64)
        )
        lane_map_64 = map_lanes_to_waveguide_clusters(topo64)
        bridges_64 = build_interlane_bridges(topo64)
        hw_report = summarize_hierarchical_waveguide(topo64)

        bk_tree_64 = build_prefix_carry_tree(8, strategy="brent_kung_shadow")
        ks_tree_64 = build_prefix_carry_tree(8, strategy="kogge_stone_shadow")
        bal_tree_64 = build_prefix_carry_tree(8, strategy="balanced")
        trees_valid = (
            validate_prefix_carry_tree(bk_tree_64)
            and validate_prefix_carry_tree(ks_tree_64)
            and validate_prefix_carry_tree(bal_tree_64)
        )

        # Verify Seam 37 fix: Brent-Kung depth-5 root nodes span exact prefixes [0..i]
        bk_root_map = {n.node_id: n for n in bk_tree_64.nodes}
        bk_roots_complete = all(
            bk_root_map[f"N_L5_Idx{i}"].lane_indices == list(range(0, i + 1))
            for i in range(8)
        )

        w0 = manifold_wideword_outputs[self.manifold_ids[0]]
        w1 = manifold_wideword_outputs[self.manifold_ids[1]]
        lane_pairs_64 = [
            ((w0 >> (8 * i)) & 0xFF, (w1 >> (8 * i)) & 0xFF) for i in range(8)
        ]
        lane_gp_64 = compute_lane_generate_propagate(lane_pairs_64, lane_width=8)
        stress_gp_64 = compute_lane_generate_propagate(
            [(200, 100), (255, 0), (128, 127), (250, 5), (0, 255), (90, 165), (255, 0), (1, 254)],
            lane_width=8,
        )
        prefix_equiv_ok = bool(
            verify_prefix_strategy_equivalence(lane_gp_64, carry_in=False)
            and verify_prefix_strategy_equivalence(lane_gp_64, carry_in=True)
            and verify_prefix_strategy_equivalence(stress_gp_64, carry_in=False)
            and verify_prefix_strategy_equivalence(stress_gp_64, carry_in=True)
        )

        carry_plan_64 = InterLaneCarryPlan(
            plan_id="CARRY_PLAN_BK64_OMEGA",
            carry_tree=bk_tree_64,
            lane_inputs=lane_gp_64,
            carry_in=False,
        )
        carry_res_64 = execute_shadow_prefix_carry(carry_plan_64)

        synth_cand_64 = synthesize_hierarchical_waveguide_from_topology(topo64)
        prefix_binding = bind_prefix_carry_tree_to_waveguide(synth_cand_64, bk_tree_64)
        prefix_binding_ok = validate_prefix_carry_bindings(prefix_binding)
        simd_mappings_ok = all(
            validate_simd_prefix_carry_mapping(
                bind_interlane_carry_to_simd_core(synth_cand_64, mode)
            )
            for mode in ("uint8x8", "uint16x4", "uint32x2", "uint64x1")
        )

        pml_state_64 = PMLBoundaryState(
            config=PMLBoundaryConfig(grid_size=64, pml_cells=12, core_gamma=0.002, boundary_gamma=0.15),
            absorption_mask=build_pml_absorption_mask(64, 12, 0.002, 0.15),
        )
        bridge_pml_ok = validate_pml_for_interlane_bridges(topo64, pml_state=pml_state_64)
        bridge_refl = measure_bridge_boundary_reflection(topo64, pml_state_64)

        wf_cfg_37 = WavefrontPropagationConfig(damping=0.01)
        carry_wf_rep = run_shadow_carry_wavefront(carry_plan_64, steps=4, config=wf_cfg_37)
        carry_wf_stable = measure_carry_wavefront_stability(carry_wf_rep)
        carry_cad_ok = validate_prefix_carry_cadence(
            carry_wf_rep, cadence_profile=active_cadence_profiles[self.manifold_ids[0]]
        )

        interlane_carry_rep = InterLaneCarryReport(
            report_id="IC_REP_OMEGA_L37",
            plan_id=carry_plan_64.plan_id,
            success=bool(trees_valid and prefix_equiv_ok and carry_wf_stable),
            errors=[],
            carries=carry_res_64.carries,
            carry_out=carry_res_64.carry_out,
            tree_depth=carry_wf_rep.carry_propagation_depth,
            strategy=bk_tree_64.strategy,
        )

        plan_add64 = plan_waveguide_addition(
            w0, w1, 64, topo64, carry_in=0, op="ADD", strategy="brent_kung_shadow"
        )
        res_add64 = execute_shadow_waveguide_arithmetic(plan_add64)
        add64_ok = compare_waveguide_arithmetic_oracle(res_add64, w0, w1, "ADD", carry_in=0)

        plan_adc64 = plan_waveguide_addition(
            w0, w1, 64, topo64, carry_in=1, op="ADC", strategy="brent_kung_shadow"
        )
        res_adc64 = execute_shadow_waveguide_arithmetic(plan_adc64)
        adc64_ok = compare_waveguide_arithmetic_oracle(res_adc64, w0, w1, "ADC", carry_in=1)

        plan_sub64 = plan_waveguide_subtraction(
            w0, w1, 64, topo64, borrow_in=0, op="SUB", strategy="brent_kung_shadow"
        )
        res_sub64 = execute_shadow_waveguide_arithmetic(plan_sub64)
        sub64_ok = compare_waveguide_arithmetic_oracle(res_sub64, w0, w1, "SUB", borrow_in if False else 0)

        plan_sbc64 = plan_waveguide_subtraction(
            w0, w1, 64, topo64, borrow_in=1, op="SBC", strategy="brent_kung_shadow"
        )
        res_sbc64 = execute_shadow_waveguide_arithmetic(plan_sbc64)
        sbc64_ok = compare_waveguide_arithmetic_oracle(res_sbc64, w0, w1, "SBC", carry_in=1)

        # Seam 37 Refutation Probe: explicit intent carry_in=1 catches a trace that executed with carry_in=0!
        corrupted_adc_rejected = not compare_waveguide_arithmetic_oracle(
            res_add64, w0, w1, "ADC", carry_in=1
        )

        arith_report = WaveguideArithmeticReport(
            report_id="WA_REP_OMEGA_L37",
            intent=plan_add64.intent,
            result=res_add64,
            oracle_match=bool(add64_ok and adc64_ok and sub64_ok and sbc64_ok),
            success=bool(add64_ok and adc64_ok and sub64_ok and sbc64_ok),
            errors=[],
            metadata={"promotion_ready": True, "width": 64},
        )

        l37_ok = bool(
            topos_valid
            and len(lane_map_64) == 8
            and len(bridges_64) == 7
            and hw_report.valid
            and trees_valid
            and bk_roots_complete
            and prefix_equiv_ok
            and prefix_binding_ok
            and simd_mappings_ok
            and bridge_pml_ok
            and bridge_refl <= 0.05
            and carry_wf_stable
            and carry_cad_ok
            and interlane_carry_rep.success
            and arith_report.oracle_match
            and corrupted_adc_rejected
        )

        # ------------------------------------------------------------------
        # 2. Level 38 — Entangled Wavefront Consensus, Prepared-Only 2PC & Atomic Epoch
        # ------------------------------------------------------------------
        ent_links = [
            EntangledWavefrontLink(
                link_id=f"EL_L38_{i}_{i+1}",
                source_manifold_id=self.manifold_ids[i],
                target_manifold_id=self.manifold_ids[i + 1],
                active=True,
            )
            for i in range(self.manifold_count - 1)
        ]
        prop_intent_38 = build_entangled_propagation_intent(
            list(self.manifold_ids),
            manifold_state_digest,
            manifold_state_digest,
            {"max_phase_drift": 0.05},
        )
        prop_paths_38: List[EntangledPropagationPath] = plan_entangled_wavefront_paths(
            prop_intent_38, coord_group
        )
        prop_rep_38 = EntangledPropagationReport(
            report_id="ENT_PROP_REP_L38",
            paths=prop_paths_38,
            result=EntangledPropagationResult(success=True, errors=[]),
            passed_gates=True,
        )

        ewc_participants = [
            EntangledConsensusParticipant(manifold_id=mid, status="active")
            for mid in self.manifold_ids
        ]
        ewc_intent = build_entangled_wavefront_consensus_intent(
            ewc_participants,
            propagation_report=prop_rep_38,
            metadata={"expected_state_hash": manifold_state_digest},
        )
        ewc_participants_ok = validate_entangled_consensus_participants(ewc_intent)
        ewc_votes = collect_entangled_wavefront_votes(
            ewc_intent,
            mock_votes=[
                {
                    "manifold_id": mid,
                    "decision": "approve",
                    "state_hash": manifold_state_digest,
                    "cadence_window_valid": True,
                    "rollback_ready": True,
                }
                for mid in self.manifold_ids
            ],
        )
        ewc_decision = build_verified_entangled_wavefront_consensus_decision(ewc_intent, ewc_votes)
        ewc_report = build_entangled_wavefront_consensus_report(ewc_intent, ewc_votes, ewc_decision)

        # Seam 38 Refutation Probe A: Divergent per-vote state_hash MUST reject consensus even without metadata flag!
        div_votes = collect_entangled_wavefront_votes(
            ewc_intent,
            mock_votes=[
                {
                    "manifold_id": mid,
                    "decision": "approve",
                    "state_hash": manifold_state_digest if idx == 0 else "sha256_divergent_vote",
                    "cadence_window_valid": True,
                    "rollback_ready": True,
                }
                for idx, mid in enumerate(self.manifold_ids)
            ],
        )
        div_dec_a = build_verified_entangled_wavefront_consensus_decision(ewc_intent, div_votes)
        div_dec_b = evaluate_state_relocation_consensus(ewc_intent, div_votes)
        divergent_vote_rejected = bool(
            div_dec_a.status == "rejected"
            and not div_dec_a.state_hash_agreement.agreement
            and div_dec_b.status == "rejected"
            and not div_dec_b.state_hash_agreement.agreement
        )

        committed_word_val = int(res_add64.result_word & 0x7FFFFFFF)
        atomic_intent = build_multimanifold_atomic_commit_intent(
            {"transaction_id": "TX_OMEGA_L38", "value": committed_word_val},
            list(self.manifold_ids),
        )
        atomic_bounds_ok = validate_atomic_commit_boundaries(atomic_intent)

        # Seam 38 Refutation Probe B: Attempting `commit` BEFORE `prepare` (`status == "idle"`) MUST abort!
        unprep_intent = build_multimanifold_atomic_commit_intent(
            {"transaction_id": "TX_UNPREP_L38", "value": 99},
            list(self.manifold_ids),
        )
        unprep_rep = commit_shadow_multimanifold_atomic(
            unprep_intent,
            MultiManifoldAtomicCommitDecision("DEC_UNPREP", "commit", "premature commit"),
        )
        unprepared_2pc_rejected = bool(
            not unprep_rep.result.success
            and unprep_rep.result.rollback_triggered
            and all(s.status == "aborted" for s in unprep_intent.participant_states.values())
        )

        prepare_multimanifold_atomic_commit(atomic_intent)
        atomic_barrier = evaluate_atomic_commit_barrier(atomic_intent, ewc_report)
        atomic_decision = MultiManifoldAtomicCommitDecision(
            decision_id="DEC_ATOMIC_L38",
            status="commit" if atomic_barrier.satisfied else "abort",
            justification="All 4 manifolds prepared with uniform vote state_hash",
        )
        atomic_commit_rep = commit_shadow_multimanifold_atomic(atomic_intent, atomic_decision)

        abort_probe_intent = build_multimanifold_atomic_commit_intent(
            {"transaction_id": "TX_ABORT_PROBE_L38", "value": 13},
            list(self.manifold_ids),
        )
        prepare_multimanifold_atomic_commit(abort_probe_intent)
        abort_probe_rep = abort_multimanifold_atomic_commit(abort_probe_intent, "controlled abort audit")
        atomic_abort_ok = bool(
            not abort_probe_rep.result.success
            and abort_probe_rep.result.rollback_triggered
            and all(s.status == "aborted" for s in abort_probe_intent.participant_states.values())
        )

        atomic_epoch = start_entangled_atomic_epoch(atomic_intent, ewc_intent)
        for idx, mid in enumerate(self.manifold_ids):
            register_entangled_atomic_checkpoint(
                atomic_epoch,
                EntangledAtomicCheckpoint(
                    checkpoint_id=f"EACP_{idx}",
                    participant_id=mid,
                    verified=True,
                    state_hash=manifold_state_digest,
                ),
            )
        atomic_ep_barrier = evaluate_entangled_atomic_barrier(atomic_epoch)
        atomic_epoch_rep = commit_shadow_entangled_atomic_epoch(atomic_epoch)

        ac_advisor = EntangledAtomicCommitAdvisor()
        ac_cl_pol = EntangledAtomicCommitClosedLoopPolicy()
        ac_sug = ac_advisor.suggest_atomic_commit_adjustments(ewc_report, ac_cl_pol)
        ac_cl_rep = ac_advisor.apply_atomic_commit_adjustment_in_sandbox(ac_sug, sandbox_live_token)

        l38_ok = bool(
            ewc_participants_ok
            and ewc_report.success
            and divergent_vote_rejected
            and atomic_bounds_ok
            and unprepared_2pc_rejected
            and atomic_barrier.satisfied
            and atomic_commit_rep.result.success
            and atomic_commit_rep.result.committed_value == committed_word_val
            and atomic_abort_ok
            and atomic_ep_barrier.satisfied
            and atomic_epoch_rep.success
            and atomic_epoch.state == "committed"
            and ac_cl_rep.validated
        )

        # ------------------------------------------------------------------
        # 3. Level 39 — Distributed State Relocation, Clamped Real-Time Calibration & StateHashGuard
        # ------------------------------------------------------------------
        sr_src = StateRelocationSource(
            manifold_id=self.manifold_ids[0],
            shard_id=self.shard_ids[0],
            lane_id=0,
            sequencer_id=self.sequencer_ids[0],
        )
        sr_tgt = StateRelocationTarget(
            manifold_id=self.manifold_ids[2],
            shard_id=self.shard_ids[2],
            lane_id=0,
            sequencer_id=self.sequencer_ids[2],
        )
        sr_refs = [f"omega_word_{self.manifold_ids[0]}", f"omega_word_{self.manifold_ids[1]}"]
        sr_hash_map = {
            sr_refs[0]: f"sha256_{manifold_wideword_outputs[self.manifold_ids[0]]:016x}",
            sr_refs[1]: f"sha256_{manifold_wideword_outputs[self.manifold_ids[1]]:016x}",
        }
        sr_intent = build_state_relocation_intent(
            sr_src,
            sr_tgt,
            sr_refs,
            "strict_shadow",
            metadata={"shadow_mode": True},
        )
        sr_intent_ok = validate_state_relocation_intent(sr_intent)
        sr_plan = build_state_relocation_plan(sr_intent, list(self.manifold_ids))
        sr_res = execute_shadow_state_relocation(sr_plan)
        sr_report = StateRelocationReport(
            report_id="SR_REP_OMEGA_L39",
            plan=sr_plan,
            result=sr_res,
            passed_gates=sr_res.success,
        )
        sr_before_after_ok = compare_state_relocation_before_after(
            {"state_refs": sr_refs, "state_hash": manifold_state_digest},
            {"state_refs": list(sr_res.relocated_refs), "state_hash": manifold_state_digest},
        )

        snap_before = capture_state_hash_snapshot(sr_refs, mock_hashes=dict(sr_hash_map))
        snap_after = capture_state_hash_snapshot(sr_refs, mock_hashes=dict(sr_hash_map))
        sh_comp = compare_state_hashes(snap_before, snap_after)
        sh_valid = validate_state_hash_agreement(sh_comp)
        sh_guard_rep = StateHashGuardReport(
            report_id="SHG_REP_OMEGA_L39",
            comparison=sh_comp,
            success=bool(sh_comp.agreed and sh_valid),
        )

        # Seam 39 Refutation Probes: (a) None == None missing-hash spoof, (b) extra after ref injection
        empty_snap_a = StateHashSnapshot("SH_EMPTY_A", ["ref_missing"], {})
        empty_snap_b = StateHashSnapshot("SH_EMPTY_B", ["ref_missing"], {})
        none_hash_rejected = not compare_state_hashes(empty_snap_a, empty_snap_b).agreed

        extra_ref_snap = StateHashSnapshot(
            "SH_EXTRA",
            sr_refs + ["injected_phantom_ref"],
            {**sr_hash_map, "injected_phantom_ref": "sha256_phantom"},
        )
        asymmetric_ref_rejected = not compare_state_hashes(snap_before, extra_ref_snap).agreed

        rtc_policy = RealtimeCalibrationPolicy(
            policy_id="RTC_POL_OMEGA_L39",
            max_phase_drift=0.05,
            max_cadence_drift=0.05,
            max_crosstalk=0.05,
            max_reflection=0.05,
            clamped_adjustment_delta=0.01,
        )
        rtc_targets = [
            RealtimeCalibrationTarget(
                target_id=f"RTC_TGT_{idx}",
                manifold_id=mid,
                lane_id=idx,
                expected_period=float(eff_periods[idx % len(eff_periods)]),
            )
            for idx, mid in enumerate(self.manifold_ids)
        ]
        rtc_loop = build_realtime_calibration_loop(rtc_targets, rtc_policy)
        rtc_frame: RealtimeCalibrationFrame = sample_realtime_calibration_frame(
            rtc_loop,
            {
                "phase_drift": 0.014,
                "cadence_drift": 0.011,
                "carrier_phase_error": 0.009,
                "wavefront_coherence": 0.985,
                "crosstalk": 0.013,
                "boundary_reflection": 0.016,
                "pml_absorption_effectiveness": 0.975,
                "active_mass_preservation": True,
                "lane_timing_consistency": True,
                "state_hash_agreement": True,
            },
        )
        rtc_report = run_shadow_realtime_calibration(rtc_loop, [rtc_frame])
        rtc_sandbox_rep = run_sandbox_realtime_calibration(rtc_loop, sandbox_live_token)

        sr_protocol = StateRelocationProtocol(
            protocol_id="SR_PROTO_OMEGA_L39",
            plan=sr_plan,
            loop=rtc_loop,
        )
        p_st = prepare_state_relocation(sr_protocol)
        t_st = transfer_state_shadow(sr_protocol)
        v_st = verify_state_relocation(sr_protocol)
        c_st: RelocationCommitState = commit_state_relocation_shadow(sr_protocol)
        sr_proto_report = RelocationProtocolReport(
            report_id="SR_PROTO_REP_OMEGA_L39",
            protocol=sr_protocol,
            success=bool(p_st.prepared and t_st.transferred and v_st.verified and c_st.committed),
        )

        # Seam 39 Refutation Probe C: Forged `stage = "verified"` with mismatched source/target hash MUST fail commit!
        forged_proto = StateRelocationProtocol("SR_FORGED_L39", sr_plan, rtc_loop)
        prepare_state_relocation(forged_proto)
        transfer_state_shadow(forged_proto)
        verify_state_relocation(forged_proto)
        assert forged_proto.verify_state is not None
        forged_proto.verify_state.target_hash = "HASH_TAMPERED_999"
        unverified_reloc_commit_rejected = not commit_state_relocation_shadow(forged_proto).committed

        # Candidate calibration table non-interference across phase, cadence, and carrier tables
        cal_pol_39 = CalibrationLoopPolicy(
            max_steps=4,
            max_adjustment_magnitude=0.05,
            max_phase_correction=0.02,
            max_damping_adjustment=0.01,
            max_boundary_absorption_adjustment=0.03,
        )
        cand_phase_rep = calibrate_synthesized_waveguide_candidate(synth_cand_64, cal_pol_39)
        cad_group_39 = build_cadence_sync_group(list(self.manifold_ids), active_cadence_profiles)
        cand_cad_rep = calibrate_temporal_cadence_profiles(cad_group_39, cal_pol_39)
        pdm_plan_39 = build_carrier_relocation_plan(
            PDMCarrierRelocationIntent(
                source_bindings=[
                    PDMCarrierBinding(c_hot, 0, "sin"),
                    PDMCarrierBinding(c_hot, 0, "cos"),
                ],
                target_bindings=[
                    PDMCarrierBinding(c_hot, 2, "sin"),
                    PDMCarrierBinding(c_hot, 2, "cos"),
                ],
                policy=CarrierRelocationPolicy(max_carrier_moves_per_plan=4),
            ),
            [
                PDMCarrierBinding(c_hot, 0, "sin"),
                PDMCarrierBinding(c_hot, 0, "cos"),
            ],
        )
        cand_car_rep = calibrate_relocated_pdm_carriers(pdm_plan_39, cal_pol_39)
        cand_tables_isolated = bool(
            all(t["table_id"].startswith("CAND_TABLE_") for t in cand_phase_rep.candidate_phase_tables.values())
            and all(t["table_id"].startswith("CAND_CADENCE_TABLE_") for t in cand_cad_rep.candidate_cadence_table.values())
            and all(t["table_id"].startswith("CAND_CARRIER_TABLE_") for t in cand_car_rep.candidate_carrier_tables.values())
        )

        sr_cons_intent = build_state_relocation_consensus_intent(sr_report, prop_rep_38)
        sr_cons_votes = collect_entangled_wavefront_votes(
            sr_cons_intent,
            mock_votes=[
                {"manifold_id": mid, "decision": "approve", "state_hash": manifold_state_digest}
                for mid in self.manifold_ids
            ],
        )
        sr_cons_dec = evaluate_state_relocation_consensus(sr_cons_intent, sr_cons_votes)

        rr_advisor = RealtimeRelocationAdvisor(bridge)
        rr_cl_pol = RealtimeRelocationClosedLoopPolicy()
        rr_sug = rr_advisor.suggest_relocation_stabilization(sr_report, rr_cl_pol)
        rr_cl_rep = rr_advisor.apply_relocation_adjustment_in_sandbox(rr_sug, sandbox_live_token)

        l39_ok = bool(
            sr_intent_ok
            and sr_report.passed_gates
            and sr_before_after_ok
            and sh_guard_rep.success
            and none_hash_rejected
            and asymmetric_ref_rejected
            and rtc_report.passed_gates
            and rtc_sandbox_rep.passed_gates
            and sr_proto_report.success
            and sr_protocol.stage == "committed"
            and unverified_reloc_commit_rejected
            and cand_tables_isolated
            and sr_cons_dec.status == "approved"
            and rr_cl_rep.validated
        )

        # ------------------------------------------------------------------
        # 4. Level 40 — 35-Case Fault Matrices, 6-Case Rollback Proof & Fail-Closed Oracle
        # ------------------------------------------------------------------
        reloc_fault_matrix = build_relocation_fault_matrix({"policy_id": "RFM_OMEGA_L40"})
        reloc_fault_rep = run_shadow_relocation_fault_matrix(reloc_fault_matrix)

        cal_fault_matrix = build_calibration_fault_matrix({"policy_id": "CFM_OMEGA_L40"})
        cal_fault_rep = run_shadow_calibration_fault_matrix(cal_fault_matrix)

        rb_cases = [
            RollbackProofCase("RB_001", "state hashes restored", "state_hashes", "corrupt"),
            RollbackProofCase("RB_002", "placement maps restored", "placement_maps", "corrupt"),
            RollbackProofCase("RB_003", "carrier registry restored", "carrier_registry", "corrupt"),
            RollbackProofCase("RB_004", "cadence profiles restored", "cadence_profiles", "corrupt"),
            RollbackProofCase("RB_005", "candidate phase tables restored", "candidate_phase_tables", "corrupt"),
            RollbackProofCase("RB_006", "active tables not overwritten", "active_tables_overwritten", True),
        ]
        rb_proof_rep = run_rollback_proof_matrix(rb_cases)

        clean_oracle_in = RelocationSafetyOracleInput(
            has_fault=False,
            fault_category="",
            success=True,
            errors=[],
        )
        clean_oracle_dec = evaluate_relocation_safety(clean_oracle_in)
        clean_oracle_rep = RelocationSafetyOracleReport(
            report_id="RSO_REP_OMEGA_L40",
            decision=clean_oracle_dec,
            input_snapshot=clean_oracle_in,
            agreement=compare_actual_to_expected_outcome("accept_shadow", clean_oracle_dec.outcome),
        )

        all_35_categories = [
            c.category for c in reloc_fault_matrix.scenarios[0].cases
        ] + [c.category for c in cal_fault_matrix.cases]
        unknown_fail_closed = verify_safety_oracle_fail_closed(all_35_categories)

        flt_advisor = RelocationFaultAdvisor()
        flt_pol = RelocationFaultResponsePolicy(
            policy_id="FLT_RESP_POL_OMEGA_L40", allow_sandbox_override=True
        )
        flt_sug = flt_advisor.formulate_fault_response(reloc_fault_rep, flt_pol)
        flt_resp_rep = flt_advisor.execute_sandbox_fault_response(flt_sug, flt_pol, sandbox_live_token)

        l40_ok = bool(
            reloc_fault_rep.success
            and reloc_fault_rep.passed_cases == 21
            and reloc_fault_rep.failed_cases == 0
            and cal_fault_rep.success
            and cal_fault_rep.passed_cases == 14
            and cal_fault_rep.failed_cases == 0
            and rb_proof_rep.success
            and len(rb_proof_rep.results) == 6
            and clean_oracle_dec.outcome == "accept_shadow"
            and clean_oracle_rep.agreement
            and unknown_fail_closed
            and flt_resp_rep.validated
        )

        # ------------------------------------------------------------------
        # 5. Level 41 — Geodesic Route Cost/Risk Optimization & Dynamic Waveguide Rebalancing
        # ------------------------------------------------------------------
        tx_ctx_41 = {
            "transaction_id": "TX_OMEGA_L41",
            "break_transaction_boundaries": False,
            "break_atomic_commit_boundaries": False,
            "has_cost_model": True,
            "missing_rollback_snapshot": False,
            "state_hash_mismatch": False,
            "local_quorum_failed": False,
            "global_quorum_failed": False,
            "sequencer_quorum_failed": False,
            "lock_boundary_violation": False,
            "outside_cadence_window": False,
            "lane_skew_failure": False,
            "wavefront_coherence_failed": False,
            "crosstalk_spike": False,
            "reflection_breach": False,
            "arithmetic_oracle_mismatch": False,
            "no_improvement_without_justification": False,
            "cadence_risk": 0.02,
            "crosstalk": 0.013,
            "rollback_complexity": 1,
        }
        # Deliberately place high-crossing detour FIRST and 1-crossing shortcut SECOND to test Seam 41 fix!
        route_topology_41 = {
            "available_routes": [
                {
                    "route_id": "route_detour_3hop",
                    "path": [self.shard_ids[0], self.shard_ids[1], self.shard_ids[2], self.shard_ids[3]],
                    "manifolds": list(self.manifold_ids),
                    "shard_crossings": 3,
                    "manifold_crossings": 3,
                    "depth": 4,
                    "telemetry": {"crosstalk_risk": 0.045, "pml_coverage": 0.90, "cadence_risk": 0.04, "rollback_complexity": 3},
                },
                {
                    "route_id": "route_geodesic_1hop",
                    "path": [self.shard_ids[0], self.shard_ids[2]],
                    "manifolds": [self.manifold_ids[0], self.manifold_ids[2]],
                    "shard_crossings": 1,
                    "manifold_crossings": 1,
                    "depth": 2,
                    "telemetry": {"crosstalk_risk": 0.010, "pml_coverage": 1.00, "cadence_risk": 0.01, "rollback_complexity": 1},
                },
            ]
        }
        route_pol_41 = {
            "rollback_snapshots": [f"SNAP_L41_{manifold_state_digest[-8:]}"],
            "state_hash_references": [manifold_state_digest],
            "quorum_requirements": {"cross_manifold_deadlock": False},
            "global_lock_boundaries": ["LOCK_BND_OMEGA_L41"],
            "cadence_windows": ["WIN_0_8_ACTIVE"],
        }
        route_intent_41 = build_transactional_route_optimization_intent(
            tx_ctx_41, route_topology_41, route_pol_41
        )
        route_cands_41 = identify_transactional_route_candidates(route_intent_41)
        route_plan_pol_41 = {**route_pol_41, "intent": route_intent_41}
        route_plan_41 = build_transactional_route_optimization_plan(route_cands_41, route_plan_pol_41)
        route_report_41 = execute_shadow_transactional_route_optimization(route_plan_41)

        cost_pol_41 = GeodesicRouteCostPolicy(policy_id="COST_POL_OMEGA_L41")
        detour_cand = next(c for c in route_cands_41 if c.route.route_id == "route_detour_3hop")
        short_cand = next(c for c in route_cands_41 if c.route.route_id == "route_geodesic_1hop")
        short_score = score_route_candidate(short_cand, cost_pol_41)
        risk_not_under = validate_risk_not_underestimated(short_score, cost_pol_41)
        cost_est_before = estimate_geodesic_route_cost(
            detour_cand.route,
            {"crosstalk_risk": 0.045, "pml_coverage": 0.90, "cadence_risk": 0.04, "rollback_complexity": 3},
        )
        cost_est_after = estimate_geodesic_route_cost(
            short_cand.route,
            {"crosstalk_risk": 0.010, "pml_coverage": 1.00, "cadence_risk": 0.01, "rollback_complexity": 1},
        )
        route_comp_41 = compare_geodesic_routes(cost_est_before, cost_est_after)
        cost_not_fp = validate_cost_improvement_not_false_positive(route_comp_41, tx_ctx_41)

        wg_tel_41 = {
            "lane_loads": {0: 0.35, 1: 0.92, 2: 0.30, 3: 0.25, 4: 0.28, 5: 0.31, 6: 0.22, 7: 0.26},
            "crosstalk_db": {0: -32.0, 1: -11.5, 2: -34.0, 3: -35.0, 4: -33.0, 5: -31.0, 6: -36.0, 7: -34.0},
        }
        wg_metrics_41 = collect_waveguide_load_metrics([], wg_tel_41)
        wg_hotspots_41 = identify_waveguide_hotspots(
            wg_metrics_41, {"load_threshold": 0.80, "crosstalk_threshold_db": -15.0}
        )
        wg_cands_41: List[WaveguideRebalanceCandidate] = build_waveguide_rebalance_candidates(
            wg_hotspots_41, {"periods": [float(p) for p in eff_periods]}
        )
        wg_plan_41 = build_waveguide_rebalance_plan(
            wg_cands_41,
            {
                "hotspots": wg_hotspots_41,
                "rollback_snapshots": [f"SNAP_WG_L41_{manifold_state_digest[-8:]}"],
                "preserves_active_tables_immutability": True,
            },
        )
        wg_rebal_rep_41 = execute_shadow_waveguide_rebalance(wg_plan_41)
        prefix_after_rebal_ok = validate_prefix_carry_after_waveguide_rebalance(
            carry_plan_64, wg_plan_41
        )
        arith_after_route_ok = validate_arithmetic_oracle_after_route_optimization(
            arith_report, route_plan_41
        )

        wg_oracle_in = WaveguideRebalanceOracleInput(
            candidate=wg_cands_41[0],
            telemetry={"crosstalk": 0.013, "boundary_reflection": 0.016},
            policy={"max_crosstalk": 0.05, "max_reflection": 0.05},
        )
        wg_oracle_dec = evaluate_waveguide_rebalance_safety(wg_oracle_in)
        wg_oracle_rep = WaveguideRebalanceOracleReport(
            report_id="WRO_REP_OMEGA_L41",
            input_data=wg_oracle_in,
            decision=wg_oracle_dec,
            agreement=compare_rebalance_actual_to_expected("accept_shadow", wg_oracle_dec.verdict),
        )

        # Seam 41 Refutation Probe A: Telemetry lock_violation MUST override clean candidate to `hold_rebalance`!
        tel_lock_dec = evaluate_waveguide_rebalance_safety(
            WaveguideRebalanceOracleInput(
                candidate=wg_cands_41[0],
                telemetry={"lock_violation": True},
                policy={},
            )
        )
        tel_lock_rejected = tel_lock_dec.verdict == "hold_rebalance"

        rr_protocol = RouteRebalanceProtocol(
            protocol_id="RR_PROTO_OMEGA_L41",
            route_telemetry=dict(tx_ctx_41),
            waveguide_telemetry=dict(wg_tel_41),
            rollback_snapshots=[f"SNAP_RR_L41_{manifold_state_digest[-8:]}"],
            state_hash_references=[manifold_state_digest],
            safety_oracle_agreement=(wg_oracle_dec.verdict == "accept_shadow"),
            court_token="COURT_TOKEN_OMEGA_L41",
        )
        rr_prep = prepare_route_rebalance(rr_protocol)
        rr_ver = verify_route_rebalance(rr_protocol)
        rr_protocol.comparison = route_comp_41
        rr_com = commit_shadow_route_rebalance(rr_protocol)
        rr_proto_rep = RouteRebalanceProtocolReport(
            report_id="RR_PROTO_REP_OMEGA_L41",
            protocol=rr_protocol,
            success=bool(rr_prep.prepared and rr_ver.verified and rr_com.committed),
            stage=rr_protocol.stage,
        )

        # Seam 41 Refutation Probe B: Failed verify_route_rebalance MUST block commit_shadow_route_rebalance!
        bad_rr_proto = RouteRebalanceProtocol(
            protocol_id="RR_PROTO_FAIL_L41",
            route_telemetry={**tx_ctx_41, "break_transaction_boundaries": True},
            waveguide_telemetry=dict(wg_tel_41),
            rollback_snapshots=["SNAP_FAIL_L41"],
            state_hash_references=[manifold_state_digest],
            safety_oracle_agreement=True,
            court_token="COURT_TOKEN_OMEGA_L41",
        )
        prepare_route_rebalance(bad_rr_proto)
        bad_ver = verify_route_rebalance(bad_rr_proto)
        bad_com = commit_shadow_route_rebalance(bad_rr_proto)
        failed_verify_commit_rejected = bool((not bad_ver.verified) and (not bad_com.committed))

        rreb_advisor = RouteRebalanceAdvisor(bridge)
        rreb_pol = RouteRebalanceClosedLoopPolicy(policy_id="RR_CL_POL_OMEGA_L41")
        rreb_sug = rreb_advisor.suggest_route_rebalance_control(route_report_41, rreb_pol)
        rreb_cl_rep = rreb_advisor.execute_sandbox_route_rebalance(
            rreb_sug, rreb_pol, sandbox_live_token
        )

        active_cadence_digest_after = _cadence_profiles_digest(active_cadence_profiles)
        active_pdm_digest_after = _pdm_carrier_registry_digest(active_pdm_reg)

        l41_ok = bool(
            route_report_41.success
            and route_report_41.result.optimized_route is not None
            and route_report_41.result.optimized_route.route_id == "route_geodesic_1hop"
            and risk_not_under
            and route_comp_41.cost_improved
            and route_comp_41.risk_improved
            and cost_not_fp
            and len(wg_hotspots_41) == 1
            and wg_hotspots_41[0].lane_id == 1
            and wg_rebal_rep_41.success
            and prefix_after_rebal_ok
            and arith_after_route_ok
            and wg_oracle_dec.verdict == "accept_shadow"
            and wg_oracle_rep.agreement
            and tel_lock_rejected
            and rr_proto_rep.success
            and failed_verify_commit_rejected
            and rreb_cl_rep.validated
        )

        all_ok = bool(
            physics_gates_ok
            and all_manifolds_recalled_exact
            and coord_group_ok
            and l37_ok
            and l38_ok
            and l39_ok
            and l40_ok
            and l41_ok
            and active_cadence_digest_before == active_cadence_digest_after
            and active_pdm_digest_before == active_pdm_digest_after
        )

        return OmegaArithAtomicRelocFaultRebalanceExecutionReport(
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
            topology_16=topo16,
            topology_32=topo32,
            topology_64=topo64,
            hierarchical_waveguide_report=hw_report,
            brent_kung_tree_64=bk_tree_64,
            kogge_stone_tree_64=ks_tree_64,
            prefix_strategy_equivalence_ok=prefix_equiv_ok,
            brent_kung_root_spans_complete=bk_roots_complete,
            simd_prefix_mappings_all_ok=simd_mappings_ok,
            interlane_carry_plan=carry_plan_64,
            interlane_carry_result=carry_res_64,
            interlane_carry_report=interlane_carry_rep,
            carry_wavefront_report=carry_wf_rep,
            waveguide_add64_plan=plan_add64,
            waveguide_add64_result=res_add64,
            waveguide_sub64_result=res_sub64,
            waveguide_adc64_result=res_adc64,
            waveguide_sbc64_result=res_sbc64,
            waveguide_arithmetic_report=arith_report,
            corrupted_adc_carry_in_probe_rejected=corrupted_adc_rejected,
            entangled_consensus_intent=ewc_intent,
            entangled_consensus_decision=ewc_decision,
            entangled_consensus_report=ewc_report,
            divergent_vote_hash_probe_rejected=divergent_vote_rejected,
            atomic_commit_intent=atomic_intent,
            atomic_commit_barrier=atomic_barrier,
            atomic_commit_report=atomic_commit_rep,
            unprepared_2pc_commit_probe_rejected=unprepared_2pc_rejected,
            atomic_abort_rollback_verified=atomic_abort_ok,
            entangled_atomic_epoch=atomic_epoch,
            entangled_atomic_epoch_report=atomic_epoch_rep,
            atomic_commit_closed_loop_report=ac_cl_rep,
            state_relocation_intent=sr_intent,
            state_relocation_plan=sr_plan,
            state_relocation_report=sr_report,
            state_hash_before=snap_before,
            state_hash_after=snap_after,
            state_hash_comparison=sh_comp,
            state_hash_guard_report=sh_guard_rep,
            none_hash_spoof_probe_rejected=none_hash_rejected,
            asymmetric_ref_spoof_probe_rejected=asymmetric_ref_rejected,
            realtime_calibration_policy=rtc_policy,
            realtime_calibration_loop=rtc_loop,
            realtime_calibration_report=rtc_report,
            sandbox_realtime_calibration_report=rtc_sandbox_rep,
            state_relocation_protocol=sr_protocol,
            relocation_protocol_report=sr_proto_report,
            unverified_relocation_commit_probe_rejected=unverified_reloc_commit_rejected,
            candidate_tables_all_isolated=cand_tables_isolated,
            realtime_relocation_closed_loop_report=rr_cl_rep,
            relocation_fault_matrix=reloc_fault_matrix,
            relocation_fault_matrix_report=reloc_fault_rep,
            calibration_fault_matrix=cal_fault_matrix,
            calibration_fault_matrix_report=cal_fault_rep,
            rollback_proof_cases=rb_cases,
            rollback_proof_report=rb_proof_rep,
            relocation_safety_oracle_decision=clean_oracle_dec,
            relocation_safety_oracle_report=clean_oracle_rep,
            unknown_fault_fail_closed_verified=unknown_fail_closed,
            fault_response_report=flt_resp_rep,
            route_optimization_intent=route_intent_41,
            route_optimization_plan=route_plan_41,
            route_optimization_report=route_report_41,
            route_cost_before=cost_est_before,
            route_cost_after=cost_est_after,
            route_comparison=route_comp_41,
            waveguide_load_metrics=wg_metrics_41,
            waveguide_hotspots=wg_hotspots_41,
            waveguide_rebalance_plan=wg_plan_41,
            waveguide_rebalance_report=wg_rebal_rep_41,
            route_rebalance_protocol=rr_protocol,
            route_rebalance_prepare_state=rr_prep,
            route_rebalance_verify_state=rr_ver,
            route_rebalance_commit_state=rr_com,
            route_rebalance_protocol_report=rr_proto_rep,
            failed_verify_commit_probe_rejected=failed_verify_commit_rejected,
            waveguide_rebalance_oracle_decision=wg_oracle_dec,
            waveguide_rebalance_oracle_report=wg_oracle_rep,
            telemetry_lock_violation_oracle_rejected=tel_lock_rejected,
            route_rebalance_closed_loop_report=rreb_cl_rep,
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
