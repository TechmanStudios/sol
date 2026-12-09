# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
# See LICENSE in the repository root for details.
"""
SOL Sovereign Domain - Ranger Corps & WideWord
=============================================
Sovereignty layer for the new SOL WideWord Architecture.
"""

from coding_library.sovereign_domain.mission import RangerMission
from coding_library.sovereign_domain.evidence_packet import SovereignPacket
from coding_library.sovereign_domain.domain_registry import SovereignDomain
from coding_library.sovereign_domain.promotion_court import (
    PromotionCourt,
    PromotionGateResult,
    CalibrationCorrectionDecision
)
from coding_library.sovereign_domain.frontier_bridge import (
    FrontierBridge,
    BoundedCorrectionPolicy,
    CandidateCorrection,
    FrontierClosedLoopController,
    FrontierDriftController,
    FrontierDriftRecommendation,
    FrontierDriftSignal,
    FrontierClosedLoopDriver,
    LiveControlPolicy,
    LiveControlToken,
    LiveMutationRequest,
    LiveMutationResult,
    RollbackSnapshot,
    RouteRebalanceFaultAdvisor,
    RouteRebalanceFaultSuggestion,
    RouteRebalanceFaultResponsePolicy,
    RouteRebalanceFaultResponseReport
)


# Rangers
from coding_library.sovereign_domain.rangers.phase_ranger import PhaseRanger
from coding_library.sovereign_domain.rangers.mass_ranger import MassRanger
from coding_library.sovereign_domain.rangers.boundary_ranger import BoundaryRanger
from coding_library.sovereign_domain.rangers.byte_lane_ranger import ByteLaneRanger
from coding_library.sovereign_domain.rangers.carry_ranger import CarryRanger
from coding_library.sovereign_domain.rangers.telemetry_ranger import TelemetryRanger
from coding_library.sovereign_domain.rangers.memory_ranger import MemoryRanger
from coding_library.sovereign_domain.rangers.signal_ranger import SignalRanger
from coding_library.sovereign_domain.rangers.drift_ranger import DriftRanger
from coding_library.sovereign_domain.rangers.kernel_ranger import KernelRanger
from coding_library.sovereign_domain.rangers.court_ranger import CourtRanger
from coding_library.sovereign_domain.rangers.sequencer_ranger import SequencerRanger
from coding_library.sovereign_domain.rangers.pdm_ranger import PDMRanger
from coding_library.sovereign_domain.rangers.frontier_ranger import FrontierRanger
from coding_library.sovereign_domain.rangers.live_control_ranger import LiveControlRanger
from coding_library.sovereign_domain.rangers.fabric_ranger import FabricRanger
from coding_library.sovereign_domain.rangers.hcam_ranger import HCamRanger
from coding_library.sovereign_domain.rangers.simd_ranger import SimdRanger
from coding_library.sovereign_domain.rangers.entanglement_ranger import EntanglementRanger
from coding_library.sovereign_domain.rangers.calibration_ranger import CalibrationRanger
from coding_library.sovereign_domain.rangers.fabric_synthesis_ranger import FabricSynthesisRanger
from coding_library.sovereign_domain.rangers.route_fault_ranger import RouteFaultRanger


# H-CAM memory models
from sol_hcam_banking import (
    HierarchicalHCAMTopology,
    HCAMQuery,
    HCAMBankRoute,
    HCAMResponseRoute,
    HCAMBankedRecallPlan,
    HCAMReductionNode,
    HCAMReductionTree,
    HCAMRecallReport
)

# SIMD and geodesic reduction models
from sol_simd_modes import (
    SIMDMode,
    SIMDExecutionPlan,
    SIMDLaneGroup,
    SIMDInstruction,
    SIMDInstructionResult,
    SIMDReductionPlan,
    SIMDExecutionReport
)

from sol_geodesic_reduction import (
    GeodesicReductionNode,
    GeodesicReductionEdge,
    GeodesicReductionTree,
    GeodesicReductionReport,
    CrossManifoldReductionRoute
)

# WideWord Fabric
from sol_wideword_fabric import (
    WaveguideLane,
    WaveguideLaneGroup,
    WideWordFabricTopology,
    WideWordFabricExecutionPlan,
    WideWordFabricReport
)

# WideWord Instructions
from sol_wideword_instruction import (
    WideWordInstruction,
    WideWordInstructionResult,
    WordCommitPacket,
    InstructionGateReport
)

# PDM Executor Dataclasses
from sol_pdm_executor import (
    PDMExecutionPlan,
    PDMExecutionTrace,
    PDMDemodulationResult,
    PDMExecutionReport
)

# Cross-Manifold Routing and Entanglement models
from sol_cross_manifold_routing import (
    ManifoldDomain,
    CrossManifoldRoute,
    GeodesicRoutePlan,
    GeodesicRouteHop,
    CrossManifoldTransferRequest,
    CrossManifoldTransferResult,
    CrossManifoldRoutingReport,
    AtomicGeodesicRoutePlan,
    plan_atomic_cross_manifold_commit,
    execute_shadow_atomic_route_commit
)

from sol_entanglement_stability import (
    EntanglementLink,
    EntanglementObservation,
    EntanglementStabilityReport,
    EntanglementGuardDecision
)

# Wavefront Consensus and Entangled Sequencer models
from sol_wavefront_consensus import (
    WavefrontConsensusNode,
    WavefrontConsensusGroup,
    ConsensusProposal,
    ConsensusVote,
    ConsensusQuorum,
    ConsensusDecision,
    WavefrontConsensusReport,
    propose_atomic_commit_state,
    collect_atomic_commit_votes,
    evaluate_atomic_commit_quorum
)

from sol_entangled_sequencer import (
    EntangledSequencerState,
    EntangledSequencerPair,
    EntangledSequencerGroup,
    SequencerSyncObservation,
    SequencerSyncReport
)

# Atomic Commit models
from sol_atomic_commit import (
    AtomicCommitParticipant,
    AtomicCommitTransaction,
    AtomicCommitIntent,
    AtomicPrepareResult,
    AtomicCommitDecision,
    AtomicCommitResult,
    AtomicRollbackResult,
    AtomicCommitReport,
    DistributedRollbackSnapshot,
    capture_participant_snapshots,
    restore_participant_snapshots,
    prepare_transaction,
    decide_atomic_commit,
    commit_transaction,
    rollback_transaction,
    validate_no_active_commit_during_relocation,
    block_relocation_during_prepare_commit
)

from coding_library.sovereign_domain.frontier_bridge import (
    FrontierBridge,
    BoundedCorrectionPolicy,
    CandidateCorrection,
    FrontierClosedLoopController,
    FrontierDriftController,
    FrontierDriftRecommendation,
    FrontierDriftSignal,
    FrontierClosedLoopDriver,
    LiveControlPolicy,
    LiveControlToken,
    LiveMutationRequest,
    LiveMutationResult,
    RollbackSnapshot,
    FrontierEntanglementAdvisor,
    EntanglementStabilizationSuggestion,
    FrontierConsensusAdvisor,
    ConsensusStabilizationSuggestion,
    RelocationControlSuggestion,
    RelocationClosedLoopPolicy,
    RelocationClosedLoopReport,
    suggest_relocation_control_adjustment,
    validate_relocation_control_bounds
)

from coding_library.sovereign_domain.rangers.consensus_ranger import ConsensusRanger
from coding_library.sovereign_domain.rangers.atomic_commit_ranger import AtomicCommitRanger
from coding_library.sovereign_domain.rangers.shard_ranger import ShardRanger
from coding_library.sovereign_domain.rangers.transaction_ranger import TransactionRanger
from coding_library.sovereign_domain.rangers.gc_ranger import GCRanger
from coding_library.sovereign_domain.rangers.wavefront_ranger import WavefrontRanger
from coding_library.sovereign_domain.rangers.relocation_ranger import RelocationRanger
from coding_library.sovereign_domain.rangers.manifold_sync_ranger import ManifoldSyncRanger

from sol_multimanifold_coordinator import (
    ManifoldCoordinationDomain,
    ManifoldCoordinationGroup,
    MultiManifoldRebalanceIntent,
    MultiManifoldCoordinationStep,
    MultiManifoldCoordinationPlan,
    MultiManifoldCoordinationResult,
    MultiManifoldCoordinationReport,
    build_coordination_group,
    validate_coordination_group,
    plan_multi_manifold_rebalance,
    execute_shadow_coordination_plan,
    summarize_coordination_result,
    MultiManifoldTransactionalGeodesicPlan,
    plan_transactional_geodesic_update,
    execute_shadow_transactional_geodesic_update
)

from sol_global_lock_boundary import (
    GlobalLockBoundary,
    ManifoldLockBoundary,
    CrossManifoldLockIntent,
    GlobalLockBoundaryPlan,
    GlobalLockBoundaryReport,
    collect_manifold_lock_boundaries,
    validate_cross_manifold_lock_boundaries,
    plan_global_lock_boundary,
    detect_global_lock_conflict,
    detect_cross_manifold_deadlock,
    validate_locks_for_geodesic_transaction
)

from sol_wavefront_alignment_coordinator import (
    WavefrontAlignmentDomain,
    WavefrontAlignmentTarget,
    CrossManifoldWavefrontObservation,
    WavefrontAlignmentPlan,
    WavefrontAlignmentReport,
    capture_cross_manifold_wavefront_state,
    measure_global_phase_alignment,
    measure_global_boundary_reflection,
    plan_wavefront_alignment_adjustment,
    execute_shadow_wavefront_alignment,
    validate_alignment_for_propagation,
    measure_propagation_phase_error
)

from sol_coordination_epoch import (
    CoordinationEpoch,
    EpochParticipant,
    EpochBarrier,
    EpochConsensusDecision,
    EpochSynchronizationReport,
    start_coordination_epoch,
    register_epoch_participant,
    evaluate_epoch_barrier,
    commit_shadow_epoch,
    abort_epoch
)

from sol_live_relocation import (
    MultiManifoldRelocationRequest,
    MultiManifoldRelocationSnapshot,
    build_multi_manifold_relocation_request,
    validate_multi_manifold_relocation_tokens,
    capture_multi_manifold_snapshots,
    rollback_multi_manifold_relocation
)

from sol_pdm_relocation_telemetry import (
    aggregate_multi_manifold_pdm_telemetry,
    evaluate_global_relocation_stability,
    capture_transaction_propagation_baseline,
    sample_transaction_propagation_frame,
    evaluate_transaction_propagation_stability
)

from sol_shard_rebalancer import (
    plan_coordinated_rebalance_across_manifolds,
    validate_coordinated_rebalance
)

from sol_wavefront_consensus import (
    propose_coordination_epoch_state,
    collect_multimanifold_coordination_votes,
    evaluate_multimanifold_quorum
)

from coding_library.sovereign_domain.frontier_bridge import (
    GlobalCoordinationAdvisor,
    GlobalCoordinationSuggestion,
    GeodesicTransactionAdvisor,
    GeodesicTransactionSuggestion
)

from sol_multimanifold_transaction_consensus import (
    MultiManifoldTransactionIntent,
    MultiManifoldTransactionBoundary,
    ManifoldTransactionParticipant,
    TransactionConsensusEpoch,
    TransactionConsensusVote,
    TransactionConsensusDecision,
    TransactionConsensusReport,
    build_transaction_consensus_epoch,
    validate_transaction_boundaries,
    collect_transaction_consensus_votes,
    evaluate_transaction_consensus_quorum,
    build_transaction_consensus_report
)

from sol_geodesic_propagation_update import (
    GeodesicPropagationIntent,
    GeodesicPropagationPath,
    GeodesicPropagationStep,
    GeodesicPropagationUpdate,
    GeodesicPropagationResult,
    GeodesicPropagationReport,
    plan_geodesic_propagation,
    validate_geodesic_propagation_path,
    execute_shadow_geodesic_propagation,
    compare_propagation_before_after
)

from sol_transaction_wavefront_epoch import (
    TransactionWavefrontEpoch,
    WavefrontCommitBarrier,
    WavefrontPropagationCheckpoint,
    WavefrontTransactionResult,
    WavefrontTransactionReport,
    start_wavefront_transaction_epoch,
    register_wavefront_checkpoint,
    evaluate_wavefront_commit_barrier,
    commit_shadow_wavefront_transaction,
    abort_wavefront_transaction
)

from coding_library.sovereign_domain.rangers.transaction_propagation_ranger import TransactionPropagationRanger

from sol_transaction_orchestrator import (
    TransactionOrchestrationIntent,
    TransactionOrchestrationStage,
    TransactionOrchestrationPlan,
    TransactionOrchestrationState,
    TransactionOrchestrationResult,
    TransactionOrchestrationReport,
    build_transaction_orchestration_plan,
    validate_transaction_orchestration_plan,
    execute_shadow_transaction_orchestration,
    summarize_transaction_orchestration
)

from sol_promotion_docket import (
    PromotionDocket,
    PromotionEvidenceItem,
    PromotionGateSnapshot,
    PromotionHearing,
    PromotionVerdict,
    PromotionManifest,
    open_promotion_docket,
    attach_evidence_item,
    attach_gate_snapshot,
    validate_promotion_docket,
    build_promotion_manifest
)

from sol_court_supervised_promotion import (
    CourtPromotionPolicy,
    CourtPromotionReview,
    CourtPromotionDecision,
    CourtPromotionReport,
    review_promotion_docket,
    evaluate_promotion_readiness,
    authorize_sandbox_promotion_trial,
    reject_or_hold_promotion,
    review_calibration_loop_report,
    review_boundary_calibration_report,
    review_wavefront_stabilization_report,
    review_calibration_control_report
)

from sol_distributed_calibration_loop import (
    CalibrationLoopId,
    CalibrationLoopPolicy,
    CalibrationLoopTarget,
    CalibrationLoopObservation,
    CalibrationLoopAdjustment,
    CalibrationLoopStep,
    CalibrationLoopResult,
    CalibrationLoopReport,
    CalibrationLoop,
    build_calibration_loop,
    validate_calibration_loop,
    run_shadow_calibration_loop,
    run_sandbox_calibration_loop,
    summarize_calibration_loop
)

from sol_shard_boundary_calibration import (
    ShardBoundaryGroup,
    ShardBoundaryCalibrationTarget,
    ShardBoundaryDriftReport,
    ShardBoundaryCalibrationPlan,
    ShardBoundaryCalibrationReport,
    collect_shard_boundary_groups,
    measure_boundary_group_drift,
    plan_boundary_group_calibration,
    execute_shadow_boundary_calibration
)

from sol_wavefront_alignment_stabilizer import (
    WavefrontAlignmentStabilizationPolicy,
    WavefrontAlignmentTrial,
    WavefrontAlignmentAdjustment,
    WavefrontAlignmentStabilityResult,
    WavefrontAlignmentStabilizationReport,
    build_wavefront_alignment_trial,
    measure_wavefront_alignment_error,
    suggest_wavefront_alignment_adjustment,
    execute_shadow_wavefront_stabilization,
    evaluate_wavefront_stability
)

from sol_phase_alignment import (
    build_distributed_phase_alignment_table,
    compare_phase_alignment_tables,
    validate_phase_adjustment_bounds
)

from sol_wavefront_alignment_coordinator import (
    coordinate_boundary_group_alignment,
    evaluate_distributed_alignment_stability
)

from sol_pdm_relocation_telemetry import (
    capture_calibration_baseline,
    sample_calibration_frame,
    evaluate_calibration_stability
)

from coding_library.sovereign_domain.frontier_bridge import (
    CalibrationClosedLoopPolicy,
    CalibrationControlSuggestion,
    CalibrationClosedLoopReport,
    DistributedCalibrationAdvisor
)


from sol_live_relocation import (
    LiveRelocationToken,
    SandboxRelocationRequest,
    SandboxRelocationPlan,
    SandboxRelocationSnapshot,
    SandboxRelocationStep,
    SandboxRelocationResult,
    SandboxRelocationReport,
    build_sandbox_relocation_request,
    validate_live_relocation_token,
    capture_sandbox_relocation_snapshot,
    execute_sandbox_relocation_step,
    rollback_sandbox_relocation,
    summarize_sandbox_relocation
)

from sol_pdm_relocation_telemetry import (
    PDMRelocationTelemetryFrame,
    PDMRelocationTelemetryLoop,
    PDMRelocationStabilityReport,
    PDMRelocationAbortSignal,
    capture_pdm_relocation_baseline,
    sample_pdm_relocation_frame,
    evaluate_pdm_relocation_stability,
    detect_relocation_abort_signal
)

from sol_relocation_trial import (
    RelocationTrialPolicy,
    RelocationTrialState,
    RelocationTrialStep,
    RelocationTrialDecision,
    RelocationTrialReport,
    build_relocation_trial,
    run_shadow_relocation_trial,
    run_sandbox_live_relocation_trial,
    evaluate_relocation_trial
)

# Wavefront and PML models
from sol_wavefront_propagator import (
    WavefrontState,
    WavefrontPropagationConfig,
    WavefrontPropagationStep,
    WavefrontPropagationReport,
    initialize_wavefront_state,
    propagate_wavefront_step,
    compute_wavefront_energy,
    compare_wavefront_states
)

from sol_waveguide_boundary import (
    PMLBoundaryConfig,
    PMLBoundaryState,
    PMLAbsorptionReport,
    build_pml_absorption_mask,
    apply_pml_absorption,
    measure_boundary_reflection
)

# Multi-Sequencer Core and Tensor Flow models
from sol_multisequencer_core import (
    SequencerCoreId,
    SequencerCoreState,
    SequencerCoreGroup,
    MultiSequencerExecutionPlan,
    MultiSequencerExecutionResult,
    MultiSequencerReport,
    build_sequencer_core_group,
    assign_fabric_to_core,
    plan_parallel_execution,
    execute_shadow_parallel_plan,
    summarize_core_group
)

from sol_tensor_flow import (
    TensorShape,
    TensorShard,
    TensorFlowPlan,
    TensorFlowOperation,
    TensorFlowResult,
    TensorFlowReport,
    plan_tensor_layout,
    shard_tensor,
    execute_shadow_tensor_op,
    assemble_tensor_result
)

from sol_simd_modes import plan_tensor_simd_mode

# Level 31 Waveguide Fabric Synthesis and SIMD Integration imports
from sol_waveguide_fabric_synthesis import (
    WaveguideFabricSpec,
    WaveguideSegment,
    WaveguideJunction,
    WaveguideLaneBinding,
    WaveguideBoundaryBinding,
    WaveguideFabricCandidate,
    WaveguideSynthesisPlan,
    WaveguideSynthesisReport,
    build_waveguide_fabric_spec,
    synthesize_waveguide_fabric_candidate,
    validate_waveguide_fabric_candidate,
    build_waveguide_synthesis_plan,
    execute_shadow_waveguide_synthesis,
    export_reshape_candidate_from_fabric,
    validate_synthesized_fabric_after_reshape,
    rebind_waveguide_segments_after_reshape
)
from sol_waveguide_synthesis_policy import (
    WaveguideSynthesisPolicy,
    WaveguideConstraint,
    WaveguideSynthesisGateResult,
    WaveguideSynthesisCostEstimate
)
from sol_simd_core_integration import (
    SIMDCoreBinding,
    SIMDCoreFabricMap,
    SIMDWaveguideDispatchPlan,
    SIMDWaveguideExecutionTrace,
    SIMDCoreIntegrationReport,
    bind_waveguide_fabric_to_simd_cores,
    validate_simd_core_bindings,
    plan_simd_waveguide_dispatch,
    execute_shadow_simd_waveguide_dispatch,
    compare_simd_waveguide_oracle,
    validate_simd_bindings_after_carrier_relocation,
    plan_simd_dispatch_after_reshape
)
from sol_waveguide_layout_optimizer import (
    WaveguideLayoutOptimizationCandidate,
    WaveguideLayoutOptimizationPlan,
    WaveguideLayoutOptimizationReport,
    estimate_waveguide_layout_cost,
    identify_layout_bottlenecks,
    optimize_waveguide_layout_shadow,
    compare_waveguide_layouts
)
from sol_tensor_flow import (
    TensorShardBinding,
    export_tensor_waveguide_constraints,
    bind_tensor_shards_to_waveguide_candidate,
    plan_tensor_manifold_reshape,
    validate_tensor_shape_after_manifold_reshape
)
from sol_geodesic_reduction import (
    WaveguideReductionMapping,
    map_reduction_tree_to_waveguide,
    validate_waveguide_reduction_mapping,
    build_reduction_tree,
    remap_reduction_tree_after_reshape,
    validate_reshaped_reduction_tree
)
from sol_wavefront_propagator import (
    ShadowWavefrontExecutionResult,
    initialize_wavefront_from_synthesized_candidate,
    run_shadow_wavefront_on_synthesized_fabric,
    validate_pml_for_synthesized_fabric
)
from sol_distributed_calibration_loop import (
    CandidateCalibrationReport,
    calibrate_synthesized_waveguide_candidate,
    validate_candidate_calibration_report
)
from coding_library.sovereign_domain.frontier_bridge import (
    WaveguideSynthesisAdvisor,
    WaveguideSynthesisSuggestion
)
from sol_court_supervised_promotion import (
    review_waveguide_synthesis_report,
    review_simd_core_integration_report,
    review_waveguide_layout_optimization_report,
    review_fabric_synthesis_packet
)

from sol_manifold_reshape import (
    ManifoldDimensionAxis,
    ManifoldShape,
    ManifoldReshapeIntent,
    ManifoldReshapeMapping,
    ManifoldReshapePlan,
    ManifoldReshapeResult,
    ManifoldReshapeReport,
    build_manifold_reshape_intent,
    build_reshape_mapping,
    validate_reshape_mapping,
    build_reshape_plan,
    execute_shadow_manifold_reshape,
    compare_manifold_shape_before_after
)
from sol_dimensional_topology import (
    DimensionalBoundary,
    DimensionalTopology,
    DimensionalProjection,
    CoordinateRemap,
    TopologyReshapeReport,
    build_dimensional_topology,
    project_coordinates,
    validate_coordinate_remap,
    identify_dimensional_boundaries,
    compare_dimensional_topologies
)
from sol_pdm_carrier_relocation import (
    PDMCarrierId,
    PDMCarrierBinding,
    PDMCarrierPressureReport,
    PDMCarrierRelocationIntent,
    PDMCarrierRelocationStep,
    PDMCarrierRelocationPlan,
    PDMCarrierRelocationResult,
    PDMCarrierRelocationReport,
    analyze_pdm_carrier_pressure,
    identify_relocatable_carriers,
    build_carrier_relocation_plan,
    validate_carrier_relocation_plan,
    execute_shadow_carrier_relocation
)
from sol_carrier_registry import (
    CarrierLease,
    CarrierRegistry,
    CarrierRegistrySnapshot,
    CarrierRemapTable,
    CarrierRegistryReport,
    snapshot_carrier_registry,
    build_carrier_remap_table,
    validate_carrier_leases,
    apply_shadow_carrier_remap,
    restore_carrier_registry
)
from sol_reshape_policy import (
    ManifoldReshapePolicy,
    CarrierRelocationPolicy,
    ReshapeCarrierGateResult
)
from sol_wavefront_propagator import (
    initialize_wavefront_after_reshape,
    run_shadow_wavefront_after_reshape,
    validate_pml_after_manifold_reshape
)
from sol_distributed_calibration_loop import (
    RelocatedCarrierCalibrationReport,
    calibrate_relocated_pdm_carriers,
    validate_relocated_carrier_calibration
)
from coding_library.sovereign_domain.frontier_bridge import (
    ReshapeCarrierSuggestion,
    ManifoldReshapeAdvisor,
    CarrierRelocationAdvisor
)
from sol_court_supervised_promotion import (
    review_manifold_reshape_report,
    review_pdm_carrier_relocation_report,
    review_carrier_registry_report,
    review_reshape_ranger_packet
)
from coding_library.sovereign_domain.rangers.reshape_ranger import ReshapeRanger


from sol_geodesic_reduction import (
    TensorReductionTree,
    build_tensor_reduction_tree,
    validate_tensor_reduction_tree,
    execute_shadow_tensor_reduction
)

from sol_wavefront_consensus import (
    propose_multicore_execution_state,
    collect_multicore_votes,
    evaluate_multicore_quorum
)

from coding_library.sovereign_domain.rangers.tensor_ranger import TensorRanger

# Multi-Core Execution Pipeline
from sol_multicore_pipeline import (
    PipelineStage,
    PipelineTask,
    PipelineDependency,
    PipelineWorkQueue,
    PipelineSchedule,
    PipelineExecutionTrace,
    PipelineExecutionReport,
    PipelineBackpressureSignal,
    PipelineStallReport,
    build_pipeline,
    validate_pipeline,
    topological_sort_tasks,
    assign_tasks_to_cores,
    execute_shadow_pipeline,
    summarize_pipeline_execution,
    detect_backpressure,
    detect_pipeline_stalls,
    recommend_pipeline_rebalance,
    apply_shadow_optimization,
    apply_shadow_bypass,
    generate_optimized_pipeline_report
)

from coding_library.sovereign_domain.rangers.pipeline_ranger import PipelineRanger

# Distributed Pipeline Optimization and Bypass
from sol_pipeline_optimizer import (
    PipelineOptimizationPolicy,
    PipelineOptimizationCandidate,
    PipelineOptimizationPlan,
    PipelineOptimizationResult,
    PipelineOptimizationReport,
    analyze_pipeline_bottlenecks,
    identify_rebalance_candidates,
    build_optimization_plan,
    execute_shadow_optimization,
    compare_pipeline_performance
)

from sol_lockfree_bypass import (
    BypassChannel,
    BypassRoute,
    BypassEligibilityReport,
    BypassExecutionPlan,
    BypassExecutionReport,
    identify_bypassable_dependencies,
    validate_bypass_route,
    build_bypass_plan,
    execute_shadow_bypass
)

from sol_shard_lock_scheduler import (
    LockBoundary,
    LockBoundaryOptimization,
    LockBoundaryReport,
    analyze_cross_core_lock_boundaries,
    suggest_lock_boundary_reduction,
    validate_lock_boundary_optimization
)

from sol_transaction_coordinator import validate_bypass_for_transactions

from coding_library.sovereign_domain.rangers.optimization_ranger import OptimizationRanger
from coding_library.sovereign_domain.rangers.rebalancer_ranger import RebalancerRanger

# Shard Rebalancing and Manifold Placement models
from sol_shard_rebalancer import (
    ShardLoadMetric,
    CoreGroupLoadMetric,
    ManifoldPlacement,
    ShardPlacement,
    RebalanceCandidate,
    RebalancePolicy,
    RebalancePlan,
    RebalanceResult,
    RebalanceReport,
    collect_rebalance_metrics,
    identify_rebalance_candidates,
    build_rebalance_plan,
    validate_rebalance_plan,
    execute_shadow_rebalance,
    compare_rebalance_before_after,
    promote_rebalance_plan_to_sandbox_trial,
    validate_rebalance_for_live_trial
)

from sol_manifold_placement import (
    PlacementPolicy,
    PlacementConstraint,
    PlacementCostEstimate,
    PlacementMove,
    PlacementMap,
    estimate_placement_cost,
    plan_manifold_move,
    validate_placement_constraints,
    apply_shadow_placement_move,
    apply_sandbox_relocation_move,
    restore_sandbox_placement
)


# Graph Compaction models
from sol_graph_compaction import (
    GraphCompactionCandidate,
    GraphCompactionPlan,
    GraphCompactionResult,
    GraphCompactionReport,
    NodeRemapTable,
    EdgeRemapTable,
    analyze_compaction_candidates,
    build_compaction_plan,
    validate_compaction_plan,
    execute_shadow_compaction,
    build_remap_tables
)

# Manifold GC models
from sol_manifold_gc import (
    ManifoldGCPolicy,
    ReachabilityRoot,
    ReachabilityReport,
    ManifoldTombstone,
    GCCollectionPlan,
    GCCollectionReport,
    mark_reachable_nodes,
    identify_orphan_nodes,
    identify_stale_edges,
    build_gc_collection_plan,
    execute_shadow_gc
)

# Sequence Lifecycle models
from sol_sequence_lifecycle import (
    SequenceLifecycleState,
    SequenceCompactionPlan,
    SequenceGCReport,
    analyze_sequence_lifecycle,
    identify_completed_sequences,
    identify_abandoned_sequences,
    build_sequence_compaction_plan
)

# GC snapshot models
from sol_graph_kernel import (
    GCSnapshot,
    snapshot_for_gc,
    validate_snapshot_integrity,
    compare_snapshot_before_after
)

# Transaction Coordinator models
from sol_transaction_coordinator import (
    TransactionId,
    DistributedTransaction,
    TransactionParticipant,
    TransactionIntent,
    TransactionPrepareReport,
    TransactionCommitReport,
    TransactionAbortReport,
    TransactionCoordinatorReport,
    build_transaction,
    prepare_distributed_transaction,
    commit_distributed_transaction,
    abort_distributed_transaction,
    summarize_transaction,
    validate_no_active_commit_during_relocation,
    block_relocation_during_prepare_commit
)

# Shard Lock Scheduler models
from sol_shard_lock_scheduler import (
    ShardLock,
    ShardLockRequest,
    ShardLockGrant,
    ShardLockWait,
    ShardLockRelease,
    ShardLockSchedule,
    DeadlockDetectionReport,
    ShardLockSchedulerReport,
    request_locks,
    grant_locks_if_available,
    release_locks,
    build_wait_for_graph,
    detect_deadlock,
    prevent_deadlock,
    quiesce_sandbox_shard_for_relocation,
    release_sandbox_relocation_quiesce
)
# Sharding and Query Optimization
from sol_shard_topology import (
    ShardId,
    ShardDomain,
    ShardBoundary,
    ShardTopology,
    ShardGroup,
    ShardTopologyReport,
    build_shard_topology,
    validate_shard_topology,
    assign_manifold_to_shard,
    map_fabric_lanes_to_shards
)
from sol_cross_shard_query import (
    CrossShardQuery,
    CrossShardQueryPlan,
    CrossShardQueryHop,
    CrossShardQueryResult,
    CrossShardQueryReport,
    plan_cross_shard_query,
    validate_cross_shard_query_plan,
    execute_shadow_cross_shard_query,
    assemble_cross_shard_result
)
from sol_shard_consensus import (
    ShardConsensusGroup,
    ShardConsensusProposal,
    ShardConsensusVote,
    ShardConsensusDecision,
    HierarchicalConsensusReport,
    build_shard_consensus_group,
    propose_shard_state,
    collect_shard_votes,
    evaluate_local_quorum,
    evaluate_global_quorum
)
from sol_query_optimizer import (
    QueryCostEstimate,
    QueryTreeOptimization,
    OptimizedQueryPlan,
    estimate_query_cost,
    optimize_query_tree,
    compare_query_plans
)
from sol_cross_manifold_routing import (
    ShardedRoutePlan,
    plan_sharded_cross_manifold_transfer,
    validate_sharded_route
)
# Level 33 Cadence and consensus timing imports
from sol_temporal_cadence import (
    CadenceClockId,
    TemporalCadenceProfile,
    CadenceTick,
    CadenceWindow,
    CadenceDriftObservation,
    CadenceStabilityReport,
    CadenceCorrectionPlan,
    build_temporal_cadence_profile,
    sample_cadence_tick,
    measure_cadence_drift,
    evaluate_cadence_stability,
    build_shadow_cadence_correction_plan
)
from sol_multimanifold_cadence_sync import (
    CadenceSyncParticipant,
    CadenceSyncGroup,
    CadenceSyncIntent,
    CadenceSyncPlan,
    CadenceSyncResult,
    CadenceSyncReport,
    build_cadence_sync_group,
    validate_cadence_sync_group,
    plan_multimanifold_cadence_sync,
    execute_shadow_cadence_sync,
    summarize_cadence_sync
)
from sol_transaction_cadence_epoch import (
    CadenceConsensusCheckpoint,
    CadenceCommitBarrier,
    TransactionCadenceEpoch,
    TransactionCadenceDecision,
    TransactionCadenceReport,
    start_transaction_cadence_epoch,
    register_cadence_checkpoint,
    evaluate_cadence_commit_barrier,
    commit_shadow_cadence_epoch,
    abort_cadence_epoch
)
from sol_multimanifold_transaction_consensus import (
    build_cadence_aware_transaction_consensus_epoch,
    validate_transaction_cadence_boundaries,
    evaluate_cadence_aware_quorum
)
from sol_geodesic_propagation_update import (
    validate_geodesic_propagation_cadence,
    measure_propagation_cadence_error
)
from sol_wavefront_alignment_coordinator import (
    WavefrontTemporalAlignmentReport,
    measure_wavefront_temporal_alignment,
    plan_temporal_wavefront_alignment_adjustment
)
from sol_distributed_calibration_loop import (
    TemporalCadenceCalibrationReport,
    calibrate_temporal_cadence_profiles,
    validate_cadence_calibration_report
)
from sol_pdm_carrier_relocation import (
    validate_carrier_relocation_cadence
)
from coding_library.sovereign_domain.frontier_bridge import (
    CadenceStabilizationSuggestion,
    CadenceClosedLoopPolicy,
    CadenceClosedLoopReport,
    TemporalCadenceAdvisor
)
from coding_library.sovereign_domain.rangers.cadence_ranger import CadenceRanger
from sol_court_supervised_promotion import (
    review_cadence_stability_report,
    review_cadence_sync_report,
    review_transaction_cadence_report,
    review_cadence_ranger_packet
)

# Level 34 Multi-Manifold Entangled Wavefront Propagation and Synchronized Sequencer Commits
from sol_entangled_wavefront_propagation import (
    EntangledWavefrontId,
    EntangledWavefrontParticipant,
    EntangledWavefrontLink,
    EntangledPropagationIntent,
    EntangledPropagationPath,
    EntangledPropagationStep,
    EntangledPropagationResult,
    EntangledPropagationReport,
    build_entangled_propagation_intent,
    plan_entangled_wavefront_paths,
    validate_entangled_propagation_paths,
    execute_shadow_entangled_propagation,
    compare_entangled_propagation_before_after
)
from sol_synchronized_sequencer_commit import (
    SequencerCommitIntent,
    SequencerCommitParticipant,
    SynchronizedCommitBarrier,
    SequencerCommitVote,
    SynchronizedCommitDecision,
    SynchronizedCommitResult,
    SynchronizedCommitReport,
    build_synchronized_commit_intent,
    validate_commit_participants,
    collect_synchronized_commit_votes,
    evaluate_synchronized_commit_barrier,
    execute_shadow_synchronized_commit
)
from sol_entangled_commit_epoch import (
    EntangledCommitEpoch,
    EntangledCommitCheckpoint,
    EntangledCommitBarrier,
    EntangledCommitState,
    EntangledCommitReport,
    start_entangled_commit_epoch,
    register_entangled_commit_checkpoint,
    evaluate_entangled_commit_barrier,
    commit_shadow_entangled_epoch,
    abort_entangled_epoch
)
from sol_multimanifold_transaction_consensus import (
    build_entangled_transaction_consensus_epoch,
    validate_entangled_transaction_boundaries,
    evaluate_entangled_transaction_quorum
)
from sol_temporal_cadence import (
    validate_entangled_commit_cadence
)
from sol_transaction_cadence_epoch import (
    measure_entangled_commit_cadence_error
)
from sol_wavefront_alignment_coordinator import (
    measure_entangled_wavefront_alignment,
    validate_entangled_wavefront_alignment
)
from sol_wavefront_propagator import (
    initialize_entangled_wavefront_state,
    run_shadow_entangled_wavefront_steps,
    validate_entangled_pml_boundaries
)
from sol_pdm_relocation_telemetry import (
    capture_entangled_wavefront_baseline,
    sample_entangled_wavefront_frame,
    evaluate_entangled_wavefront_stability
)
from sol_global_lock_boundary import (
    validate_locks_for_entangled_commit
)
from sol_multimanifold_coordinator import (
    plan_entangled_wavefront_transaction_commit,
    execute_shadow_entangled_wavefront_transaction_commit
)
from coding_library.sovereign_domain.frontier_bridge import (
    EntangledCommitAdvisor,
    EntangledCommitSuggestion,
    EntangledCommitClosedLoopPolicy,
    EntangledCommitClosedLoopReport
)
from coding_library.sovereign_domain.rangers.entangled_commit_ranger import EntangledCommitRanger
from sol_court_supervised_promotion import (
    review_entangled_propagation_report,
    review_synchronized_commit_report,
    review_entangled_commit_report,
    review_entangled_commit_ranger_packet
)


# Level 35 Multi-Manifold Entangled Wavefront Calibration and Feedback Loops
from sol_entangled_wavefront_calibration import (
    EntangledCalibrationTarget,
    EntangledCalibrationPolicy,
    EntangledCalibrationBaseline,
    EntangledCalibrationObservation,
    EntangledCalibrationAdjustment,
    EntangledCalibrationStep,
    EntangledCalibrationResult,
    EntangledCalibrationReport,
    build_entangled_calibration_targets,
    capture_entangled_calibration_baseline,
    measure_entangled_calibration_error,
    plan_entangled_calibration_adjustments,
    execute_shadow_entangled_calibration,
    summarize_entangled_calibration
)
from sol_entangled_feedback_loop import (
    EntangledFeedbackLoopId,
    EntangledFeedbackLoopPolicy,
    EntangledFeedbackLoopState,
    EntangledFeedbackSignal,
    EntangledFeedbackAction,
    EntangledFeedbackStep,
    EntangledFeedbackLoopResult,
    EntangledFeedbackLoopReport,
    build_entangled_feedback_loop,
    validate_entangled_feedback_loop,
    run_shadow_entangled_feedback_loop,
    run_sandbox_entangled_feedback_loop,
    evaluate_feedback_loop_stability
)
from sol_entangled_stability_controller import (
    EntangledStabilityControlPolicy,
    EntangledStabilityControlSuggestion,
    EntangledStabilityControlDecision,
    EntangledStabilityControlReport,
    suggest_entangled_stability_control,
    validate_entangled_control_bounds,
    classify_entangled_stability_state
)
from sol_entangled_wavefront_propagation import (
    export_entangled_propagation_calibration_targets,
    validate_propagation_after_calibration
)
from sol_synchronized_sequencer_commit import (
    validate_synchronized_commit_after_feedback
)
from sol_entangled_commit_epoch import (
    register_entangled_calibration_checkpoint,
    evaluate_entangled_calibration_barrier
)
from sol_temporal_cadence import (
    validate_cadence_after_entangled_feedback,
    measure_feedback_induced_cadence_drift
)
from sol_carrier_registry import (
    snapshot_carriers_before_feedback,
    validate_carrier_feedback_adjustment
)
from sol_waveguide_boundary import (
    validate_pml_feedback_adjustment,
    measure_pml_feedback_effectiveness
)
from sol_wavefront_alignment_coordinator import (
    PostFeedbackAlignmentReport,
    measure_post_feedback_wavefront_alignment,
    validate_post_feedback_alignment
)
from coding_library.sovereign_domain.frontier_bridge import (
    EntangledFeedbackAdvisor,
    EntangledFeedbackSuggestion,
    EntangledFeedbackClosedLoopPolicy,
    EntangledFeedbackClosedLoopReport
)
from coding_library.sovereign_domain.rangers.entangled_feedback_ranger import EntangledFeedbackRanger
from sol_court_supervised_promotion import (
    review_entangled_calibration_report,
    review_entangled_feedback_loop_report,
    review_entangled_stability_control_report,
    review_entangled_feedback_ranger_packet
)

# Level 36 Sovereign Runtime and Scheduled Level-Up Sequence
from sol_sovereign_runtime import (
    SovereignRuntimeId,
    SovereignRuntimePolicy,
    SovereignRuntimeState,
    SovereignRuntimeCommand,
    SovereignRuntimeEvent,
    SovereignRuntimeResult,
    SovereignRuntimeReport,
    build_sovereign_runtime,
    validate_sovereign_runtime,
    submit_runtime_command,
    execute_shadow_runtime_command,
    summarize_sovereign_runtime
)
from sol_levelup_sequence import (
    LevelUpSequenceId,
    LevelUpStep,
    LevelUpDependency,
    LevelUpSchedule,
    LevelUpExecutionTrace,
    LevelUpSequenceReport,
    build_levelup_sequence,
    validate_levelup_sequence,
    topological_sort_levelup_steps,
    execute_shadow_levelup_sequence,
    summarize_levelup_sequence
)
from sol_runtime_governor import (
    RuntimeGovernancePolicy,
    RuntimeGateSnapshot,
    RuntimeGovernanceDecision,
    RuntimeGovernanceReport,
    evaluate_runtime_gates,
    validate_runtime_evidence,
    decide_runtime_continuation,
    block_uncontrolled_execution
)
from sol_runtime_token_vault import (
    RuntimeToken,
    RuntimeTokenScope,
    RuntimeTokenLease,
    RuntimeTokenValidationReport,
    issue_shadow_token,
    validate_runtime_token,
    expire_runtime_token,
    revoke_runtime_token
)
from sol_runtime_ledger import (
    RuntimeLedgerEntry,
    RuntimeEvidenceReference,
    RuntimeRollbackReference,
    RuntimeLedgerReport,
    build_runtime_ledger,
    append_runtime_event,
    attach_runtime_evidence,
    attach_rollback_reference,
    validate_runtime_ledger
)
from sol_runtime_scheduler import (
    RuntimeSchedulePolicy,
    ScheduledLevelUpJob,
    RuntimeScheduleDecision,
    RuntimeScheduleReport,
    schedule_levelup_job,
    validate_scheduled_job,
    execute_due_shadow_jobs,
    hold_scheduled_job
)
from coding_library.sovereign_domain.rangers.sovereign_runtime_ranger import SovereignRuntimeRanger
from sol_court_supervised_promotion import (
    review_sovereign_runtime_report,
    review_levelup_sequence_report,
    review_runtime_governance_report,
    authorize_runtime_sandbox_step
)

# Level 37 Hierarchical Waveguide Fabric and Interlane Prefix-Carry Arithmetic
from sol_hierarchical_waveguide_fabric import (
    WaveguideHierarchyLevel,
    WaveguideFabricCluster,
    WaveguideLaneGroup,
    WaveguideSpine,
    InterLaneBridge,
    HierarchicalWaveguideTopology,
    HierarchicalWaveguideReport,
    build_hierarchical_waveguide_topology,
    validate_hierarchical_waveguide_topology,
    map_lanes_to_waveguide_clusters,
    build_interlane_bridges,
    summarize_hierarchical_waveguide
)
from sol_interlane_prefix_carry import (
    LaneCarryGeneratePropagate,
    PrefixCarryNode,
    PrefixCarryEdge,
    PrefixCarryTree,
    InterLaneCarryPlan,
    InterLaneCarryResult,
    InterLaneCarryReport,
    compute_lane_generate_propagate,
    build_prefix_carry_tree,
    validate_prefix_carry_tree,
    execute_shadow_prefix_carry,
    assemble_lane_carry_ins
)
from sol_waveguide_arithmetic_pipeline import (
    WaveguideArithmeticIntent,
    WaveguideArithmeticPlan,
    WaveguideArithmeticStage,
    WaveguideArithmeticTrace,
    WaveguideArithmeticResult,
    WaveguideArithmeticReport,
    plan_waveguide_addition,
    plan_waveguide_subtraction,
    execute_shadow_waveguide_arithmetic,
    compare_waveguide_arithmetic_oracle
)
from sol_prefix_carry import (
    export_prefix_tree_for_waveguide,
    validate_interlane_prefix_against_existing_carry
)
from sol_wideword_fabric import (
    build_hierarchical_waveguide_plan,
    attach_interlane_prefix_carry,
    validate_wideword_arithmetic_fabric
)
from sol_waveguide_fabric_synthesis import (
    synthesize_hierarchical_waveguide_from_topology,
    bind_prefix_carry_tree_to_waveguide,
    validate_prefix_carry_bindings
)
from sol_simd_core_integration import (
    bind_interlane_carry_to_simd_core,
    validate_simd_prefix_carry_mapping
)
from sol_wavefront_propagator import (
    CarryWavefrontReport,
    initialize_carry_wavefront_state,
    run_shadow_carry_wavefront,
    measure_carry_wavefront_stability
)
from sol_waveguide_boundary import (
    validate_pml_for_interlane_bridges,
    measure_bridge_boundary_reflection
)
from sol_temporal_cadence import (
    validate_prefix_carry_cadence,
    measure_carry_cadence_error
)
from sol_court_supervised_promotion import (
    review_hierarchical_waveguide_report,
    review_interlane_prefix_carry_report,
    review_waveguide_arithmetic_report,
    review_waveguide_arithmetic_ranger_packet
)
from coding_library.sovereign_domain.rangers.waveguide_arithmetic_ranger import WaveguideArithmeticRanger

# Level 38 Multi-Manifold Atomic Commit and Consensus imports
from sol_entangled_wavefront_consensus import (
    EntangledConsensusParticipant,
    EntangledWavefrontConsensusIntent,
    EntangledWavefrontVote,
    EntangledWavefrontQuorum,
    EntangledConsensusStateHash,
    EntangledWavefrontConsensusDecision,
    EntangledWavefrontConsensusReport,
    build_entangled_wavefront_consensus_intent,
    validate_entangled_consensus_participants,
    collect_entangled_wavefront_votes,
    evaluate_entangled_wavefront_quorum,
    build_entangled_wavefront_consensus_report
)
from sol_multimanifold_atomic_commit import (
    MultiManifoldAtomicCommitIntent,
    AtomicCommitBoundary,
    AtomicCommitParticipantState,
    AtomicPrepareWavefront,
    AtomicCommitBarrier,
    MultiManifoldAtomicCommitDecision,
    MultiManifoldAtomicCommitResult,
    MultiManifoldAtomicCommitReport,
    build_multimanifold_atomic_commit_intent,
    validate_atomic_commit_boundaries,
    prepare_multimanifold_atomic_commit,
    evaluate_atomic_commit_barrier,
    commit_shadow_multimanifold_atomic,
    abort_multimanifold_atomic_commit
)
from sol_entangled_atomic_epoch import (
    EntangledAtomicEpoch,
    EntangledAtomicCheckpoint,
    EntangledAtomicBarrier,
    EntangledAtomicEpochState,
    EntangledAtomicEpochReport,
    start_entangled_atomic_epoch,
    register_entangled_atomic_checkpoint,
    evaluate_entangled_atomic_barrier,
    commit_shadow_entangled_atomic_epoch,
    abort_entangled_atomic_epoch
)
from sol_entangled_wavefront_propagation import (
    export_entangled_wavefront_consensus_state,
    validate_propagation_for_atomic_commit
)
from sol_synchronized_sequencer_commit import (
    prepare_synchronized_commit_for_atomic_epoch,
    validate_synchronized_commit_for_atomicity
)
from sol_entangled_commit_epoch import (
    register_atomic_prepare_checkpoint,
    register_atomic_consensus_checkpoint,
    register_atomic_rollback_checkpoint
)
from sol_global_lock_boundary import (
    validate_global_locks_for_multimanifold_atomic_commit
)
from sol_transaction_coordinator import (
    export_atomic_participant_state,
    validate_atomic_participant_prepare_state
)
from sol_atomic_commit import (
    block_partial_commit_risk
)
from sol_temporal_cadence import (
    validate_atomic_commit_cadence
)
from sol_transaction_cadence_epoch import (
    measure_atomic_commit_cadence_error
)
from sol_entangled_feedback_loop import (
    validate_feedback_stability_for_atomic_commit
)
from sol_waveguide_arithmetic_pipeline import (
    export_arithmetic_commit_evidence
)
from coding_library.sovereign_domain.frontier_bridge import (
    EntangledAtomicCommitAdvisor,
    EntangledAtomicCommitSuggestion,
    EntangledAtomicCommitClosedLoopPolicy,
    EntangledAtomicCommitClosedLoopReport
)
from coding_library.sovereign_domain.rangers.atomic_consensus_ranger import AtomicConsensusRanger
from sol_court_supervised_promotion import (
    review_entangled_wavefront_consensus_report,
    review_multimanifold_atomic_commit_report,
    review_entangled_atomic_epoch_report,
    review_atomic_consensus_ranger_packet
)


# Level 39 Distributed State Relocation and Real-Time Calibration imports
from sol_distributed_state_relocation import (
    StateRelocationIntent,
    StateRelocationParticipant,
    StateRelocationSource,
    StateRelocationTarget,
    StateRelocationPlan,
    StateRelocationStep,
    StateRelocationResult,
    StateRelocationReport,
    build_state_relocation_intent,
    validate_state_relocation_intent,
    build_state_relocation_plan,
    execute_shadow_state_relocation,
    compare_state_relocation_before_after
)
from sol_realtime_calibration_loop import (
    RealtimeCalibrationPolicy,
    RealtimeCalibrationTarget,
    RealtimeCalibrationFrame,
    RealtimeCalibrationAdjustment,
    RealtimeCalibrationLoop,
    RealtimeCalibrationResult,
    RealtimeCalibrationReport,
    build_realtime_calibration_loop,
    validate_realtime_calibration_loop,
    sample_realtime_calibration_frame,
    plan_realtime_calibration_adjustment,
    run_shadow_realtime_calibration,
    run_sandbox_realtime_calibration
)
from sol_state_relocation_protocol import (
    StateRelocationProtocol,
    RelocationPrepareState,
    RelocationTransferState,
    RelocationVerifyState,
    RelocationCommitState,
    RelocationAbortState,
    RelocationProtocolReport,
    prepare_state_relocation,
    transfer_state_shadow,
    verify_state_relocation,
    commit_state_relocation_shadow,
    abort_state_relocation
)
from sol_state_hash_guard import (
    StateHashSnapshot,
    StateHashComparison,
    StateHashGuardReport,
    capture_state_hash_snapshot,
    compare_state_hashes,
    validate_state_hash_agreement
)
from coding_library.sovereign_domain.frontier_bridge import (
    RealtimeRelocationAdvisor,
    RealtimeRelocationSuggestion,
    RealtimeRelocationClosedLoopPolicy,
    RealtimeRelocationClosedLoopReport
)
from coding_library.sovereign_domain.rangers.state_relocation_ranger import StateRelocationRanger
from sol_court_supervised_promotion import (
    review_state_relocation_report,
    review_realtime_calibration_report,
    review_relocation_protocol_report,
    review_state_relocation_ranger_packet
)

# Phase 40 imports
from sol_state_relocation_fault_matrix import (
    RelocationFaultCase,
    RelocationFaultInjection,
    RelocationFaultScenario,
    RelocationFaultResult,
    RelocationFaultMatrix,
    RelocationFaultMatrixReport,
    build_relocation_fault_matrix,
    inject_relocation_fault,
    run_shadow_relocation_fault_case,
    run_shadow_relocation_fault_matrix,
    summarize_relocation_fault_matrix
)
from sol_realtime_calibration_faults import (
    CalibrationFaultCase,
    CalibrationFaultInjection,
    CalibrationFaultResult,
    CalibrationStabilityAudit,
    CalibrationFaultMatrixReport,
    build_calibration_fault_matrix,
    inject_calibration_fault,
    run_shadow_calibration_fault_case,
    run_shadow_calibration_fault_matrix,
    summarize_calibration_fault_results
)
from sol_rollback_proof_matrix import (
    RollbackProofCase,
    RollbackProofSnapshot,
    RollbackProofResult,
    RollbackProofMatrix,
    RollbackProofReport,
    capture_rollback_proof_snapshot,
    inject_fault_then_rollback,
    verify_rollback_restores_state,
    run_rollback_proof_matrix,
    summarize_rollback_proof
)
from sol_relocation_safety_oracle import (
    RelocationSafetyOracleInput,
    RelocationSafetyOracleDecision,
    RelocationSafetyOracleReport,
    evaluate_relocation_safety,
    classify_expected_outcome,
    compare_actual_to_expected_outcome
)
from sol_distributed_state_relocation import (
    export_state_relocation_fault_targets,
    validate_relocation_result_against_fault_matrix
)
from sol_realtime_calibration_loop import (
    export_calibration_fault_targets,
    validate_calibration_fault_response
)
from sol_state_hash_guard import (
    inject_state_hash_mismatch,
    inject_partial_state_hash_mismatch
)
from sol_global_lock_boundary import (
    inject_lock_order_violation,
    inject_cross_manifold_deadlock
)
from sol_temporal_cadence import (
    inject_cadence_window_failure,
    inject_global_cadence_skew
)
from sol_waveguide_boundary import (
    inject_missing_pml_boundary,
    inject_boundary_reflection_breach
)
from sol_entangled_feedback_loop import (
    inject_runaway_feedback_gain,
    inject_feedback_nonconvergence,
    inject_feedback_rollback_failure
)
from sol_carrier_registry import (
    inject_carrier_registry_alias_to_active
)
from sol_pdm_carrier_relocation import (
    inject_carrier_lease_failure,
    inject_quadrature_pair_break
)
from coding_library.sovereign_domain.frontier_bridge import (
    RelocationFaultAdvisor,
    RelocationFaultSuggestion,
    RelocationFaultResponsePolicy,
    RelocationFaultResponseReport
)
from coding_library.sovereign_domain.rangers.fault_matrix_ranger import FaultMatrixRanger
from sol_court_supervised_promotion import (
    review_relocation_fault_matrix_report,
    review_calibration_fault_matrix_report,
    review_rollback_proof_report,
    review_safety_oracle_report,
    review_fault_matrix_ranger_packet,
    review_transactional_route_optimization_report,
    review_waveguide_rebalance_report,
    review_route_rebalance_protocol_report,
    review_waveguide_rebalance_oracle_report,
    review_route_rebalance_ranger_packet
)

# Phase 41 imports
from sol_transactional_geodesic_optimizer import (
    TransactionalGeodesicRoute,
    TransactionalRouteCandidate,
    TransactionalRouteOptimizationIntent,
    TransactionalRouteOptimizationPlan,
    TransactionalRouteOptimizationResult,
    TransactionalRouteOptimizationReport,
    build_transactional_route_optimization_intent,
    identify_transactional_route_candidates,
    build_transactional_route_optimization_plan,
    validate_transactional_route_optimization_plan,
    execute_shadow_transactional_route_optimization
)
from sol_geodesic_route_cost_model import (
    GeodesicRouteCostPolicy,
    GeodesicRouteCostEstimate,
    GeodesicRouteComparison,
    RouteOptimizationScore,
    estimate_geodesic_route_cost,
    estimate_transactional_route_risk,
    compare_geodesic_routes,
    score_route_candidate
)
from sol_dynamic_waveguide_rebalancer import (
    WaveguideLoadMetric,
    WaveguideHotspot,
    WaveguideRebalanceIntent,
    WaveguideRebalanceCandidate,
    WaveguideRebalancePlan,
    WaveguideRebalanceResult,
    WaveguideRebalanceReport,
    collect_waveguide_load_metrics,
    identify_waveguide_hotspots,
    build_waveguide_rebalance_candidates,
    build_waveguide_rebalance_plan,
    validate_waveguide_rebalance_plan,
    execute_shadow_waveguide_rebalance
)
from sol_route_rebalance_protocol import (
    RouteRebalanceProtocol,
    RouteRebalancePrepareState,
    RouteRebalanceVerifyState,
    RouteRebalanceCommitState,
    RouteRebalanceAbortState,
    RouteRebalanceProtocolReport,
    prepare_route_rebalance,
    verify_route_rebalance,
    commit_shadow_route_rebalance,
    abort_route_rebalance
)
from sol_waveguide_rebalance_safety_oracle import (
    WaveguideRebalanceOracleInput,
    WaveguideRebalanceOracleDecision,
    WaveguideRebalanceOracleReport,
    evaluate_waveguide_rebalance_safety,
    classify_rebalance_expected_outcome,
    compare_rebalance_actual_to_expected
)
from coding_library.sovereign_domain.frontier_bridge import (
    RouteRebalanceAdvisor,
    RouteRebalanceSuggestion,
    RouteRebalanceClosedLoopPolicy,
    RouteRebalanceClosedLoopReport
)
from coding_library.sovereign_domain.rangers.route_rebalance_ranger import RouteRebalanceRanger
from sol_interlane_prefix_carry import (
    validate_prefix_carry_after_waveguide_rebalance
)
from sol_waveguide_arithmetic_pipeline import (
    validate_arithmetic_oracle_after_route_optimization
)



__all__ = [
    "RangerMission",
    "SovereignPacket",
    "SovereignDomain",
    "PromotionCourt",
    "PromotionGateResult",
    "CalibrationCorrectionDecision",
    "FrontierBridge",
    "BoundedCorrectionPolicy",
    "CandidateCorrection",
    "FrontierClosedLoopController",
    "FrontierClosedLoopDriver",
    "PhaseRanger",
    "MassRanger",
    "BoundaryRanger",
    "ByteLaneRanger",
    "CarryRanger",
    "TelemetryRanger",
    "MemoryRanger",
    "SignalRanger",
    "DriftRanger",
    "KernelRanger",
    "CourtRanger",
    "SequencerRanger",
    "PDMRanger",
    "FrontierRanger",
    "LiveControlRanger",
    "FabricRanger",
    "HCamRanger",
    "SimdRanger",
    "EntanglementRanger",
    "ConsensusRanger",
    "SIMDMode",
    "SIMDExecutionPlan",
    "SIMDLaneGroup",
    "SIMDInstruction",
    "SIMDInstructionResult",
    "SIMDReductionPlan",
    "SIMDExecutionReport",
    "GeodesicReductionNode",
    "GeodesicReductionEdge",
    "GeodesicReductionTree",
    "GeodesicReductionReport",
    "CrossManifoldReductionRoute",
    "HierarchicalHCAMTopology",
    "HCAMQuery",
    "HCAMBankRoute",
    "HCAMResponseRoute",
    "HCAMBankedRecallPlan",
    "HCAMReductionNode",
    "HCAMReductionTree",
    "HCAMRecallReport",
    "LiveControlPolicy",
    "LiveControlToken",
    "LiveMutationRequest",
    "LiveMutationResult",
    "RollbackSnapshot",
    "WideWordInstruction",
    "WideWordInstructionResult",
    "WordCommitPacket",
    "InstructionGateReport",
    "PDMExecutionPlan",
    "PDMExecutionTrace",
    "PDMDemodulationResult",
    "PDMExecutionReport",
    "WaveguideLane",
    "WaveguideLaneGroup",
    "WideWordFabricTopology",
    "WideWordFabricExecutionPlan",
    "WideWordFabricReport",
    "ManifoldDomain",
    "CrossManifoldRoute",
    "GeodesicRoutePlan",
    "GeodesicRouteHop",
    "CrossManifoldTransferRequest",
    "CrossManifoldTransferResult",
    "CrossManifoldRoutingReport",
    "EntanglementLink",
    "EntanglementObservation",
    "EntanglementStabilityReport",
    "EntanglementGuardDecision",
    "FrontierEntanglementAdvisor",
    "EntanglementStabilizationSuggestion",
    "FrontierConsensusAdvisor",
    "ConsensusStabilizationSuggestion",
    "WavefrontConsensusNode",
    "WavefrontConsensusGroup",
    "ConsensusProposal",
    "ConsensusVote",
    "ConsensusQuorum",
    "ConsensusDecision",
    "WavefrontConsensusReport",
    "EntangledSequencerState",
    "EntangledSequencerPair",
    "EntangledSequencerGroup",
    "SequencerSyncObservation",
    "SequencerSyncReport",
    "propose_atomic_commit_state",
    "collect_atomic_commit_votes",
    "evaluate_atomic_commit_quorum",
    "AtomicGeodesicRoutePlan",
    "plan_atomic_cross_manifold_commit",
    "execute_shadow_atomic_route_commit",
    "AtomicCommitParticipant",
    "AtomicCommitTransaction",
    "AtomicCommitIntent",
    "AtomicPrepareResult",
    "AtomicCommitDecision",
    "AtomicCommitResult",
    "AtomicRollbackResult",
    "AtomicCommitReport",
    "DistributedRollbackSnapshot",
    "capture_participant_snapshots",
    "restore_participant_snapshots",
    "prepare_transaction",
    "decide_atomic_commit",
    "commit_transaction",
    "rollback_transaction",
    "AtomicCommitRanger",
    "ShardRanger",
    "ShardId",
    "ShardDomain",
    "ShardBoundary",
    "ShardTopology",
    "ShardGroup",
    "ShardTopologyReport",
    "build_shard_topology",
    "validate_shard_topology",
    "assign_manifold_to_shard",
    "map_fabric_lanes_to_shards",
    "CrossShardQuery",
    "CrossShardQueryPlan",
    "CrossShardQueryHop",
    "CrossShardQueryResult",
    "CrossShardQueryReport",
    "plan_cross_shard_query",
    "validate_cross_shard_query_plan",
    "execute_shadow_cross_shard_query",
    "assemble_cross_shard_result",
    "ShardConsensusGroup",
    "ShardConsensusProposal",
    "ShardConsensusVote",
    "ShardConsensusDecision",
    "HierarchicalConsensusReport",
    "build_shard_consensus_group",
    "propose_shard_state",
    "collect_shard_votes",
    "evaluate_local_quorum",
    "evaluate_global_quorum",
    "QueryCostEstimate",
    "QueryTreeOptimization",
    "OptimizedQueryPlan",
    "estimate_query_cost",
    "optimize_query_tree",
    "compare_query_plans",
    "ShardedRoutePlan",
    "plan_sharded_cross_manifold_transfer",
    "validate_sharded_route",
    "TransactionId",
    "DistributedTransaction",
    "TransactionParticipant",
    "TransactionIntent",
    "TransactionPrepareReport",
    "TransactionCommitReport",
    "TransactionAbortReport",
    "TransactionCoordinatorReport",
    "ShardLock",
    "ShardLockRequest",
    "ShardLockGrant",
    "ShardLockWait",
    "ShardLockRelease",
    "ShardLockSchedule",
    "DeadlockDetectionReport",
    "ShardLockSchedulerReport",
    "TransactionRanger",
    "GCRanger",
    "GraphCompactionCandidate",
    "GraphCompactionPlan",
    "GraphCompactionResult",
    "GraphCompactionReport",
    "NodeRemapTable",
    "EdgeRemapTable",
    "analyze_compaction_candidates",
    "build_compaction_plan",
    "validate_compaction_plan",
    "execute_shadow_compaction",
    "build_remap_tables",
    "ManifoldGCPolicy",
    "ReachabilityRoot",
    "ReachabilityReport",
    "ManifoldTombstone",
    "GCCollectionPlan",
    "GCCollectionReport",
    "mark_reachable_nodes",
    "identify_orphan_nodes",
    "identify_stale_edges",
    "build_gc_collection_plan",
    "execute_shadow_gc",
    "SequenceLifecycleState",
    "SequenceCompactionPlan",
    "SequenceGCReport",
    "analyze_sequence_lifecycle",
    "identify_completed_sequences",
    "identify_abandoned_sequences",
    "build_sequence_compaction_plan",
    "GCSnapshot",
    "snapshot_for_gc",
    "validate_snapshot_integrity",
    "compare_snapshot_before_after",
    "WavefrontRanger",
    "WavefrontState",
    "WavefrontPropagationConfig",
    "WavefrontPropagationStep",
    "WavefrontPropagationReport",
    "initialize_wavefront_state",
    "propagate_wavefront_step",
    "compute_wavefront_energy",
    "compare_wavefront_states",
    "PMLBoundaryConfig",
    "PMLBoundaryState",
    "PMLAbsorptionReport",
    "build_pml_absorption_mask",
    "apply_pml_absorption",
    "measure_boundary_reflection",
    "SequencerCoreId",
    "SequencerCoreState",
    "SequencerCoreGroup",
    "MultiSequencerExecutionPlan",
    "MultiSequencerExecutionResult",
    "MultiSequencerReport",
    "build_sequencer_core_group",
    "assign_fabric_to_core",
    "plan_parallel_execution",
    "execute_shadow_parallel_plan",
    "summarize_core_group",
    "TensorShape",
    "TensorShard",
    "TensorFlowPlan",
    "TensorFlowOperation",
    "TensorFlowResult",
    "TensorFlowReport",
    "plan_tensor_layout",
    "shard_tensor",
    "execute_shadow_tensor_op",
    "assemble_tensor_result",
    "plan_tensor_simd_mode",
    "TensorReductionTree",
    "build_tensor_reduction_tree",
    "validate_tensor_reduction_tree",
    "execute_shadow_tensor_reduction",
    "propose_multicore_execution_state",
    "collect_multicore_votes",
    "evaluate_multicore_quorum",
    "TensorRanger",
    "PipelineStage",
    "PipelineTask",
    "PipelineDependency",
    "PipelineWorkQueue",
    "PipelineSchedule",
    "PipelineExecutionTrace",
    "PipelineExecutionReport",
    "PipelineBackpressureSignal",
    "PipelineStallReport",
    "build_pipeline",
    "validate_pipeline",
    "topological_sort_tasks",
    "assign_tasks_to_cores",
    "execute_shadow_pipeline",
    "summarize_pipeline_execution",
    "detect_backpressure",
    "detect_pipeline_stalls",
    "recommend_pipeline_rebalance",
    "PipelineRanger",
    "apply_shadow_optimization",
    "apply_shadow_bypass",
    "generate_optimized_pipeline_report",
    "PipelineOptimizationPolicy",
    "PipelineOptimizationCandidate",
    "PipelineOptimizationPlan",
    "PipelineOptimizationResult",
    "PipelineOptimizationReport",
    "analyze_pipeline_bottlenecks",
    "identify_rebalance_candidates",
    "build_optimization_plan",
    "execute_shadow_optimization",
    "compare_pipeline_performance",
    "BypassChannel",
    "BypassRoute",
    "BypassEligibilityReport",
    "BypassExecutionPlan",
    "BypassExecutionReport",
    "identify_bypassable_dependencies",
    "validate_bypass_route",
    "build_bypass_plan",
    "execute_shadow_bypass",
    "LockBoundary",
    "LockBoundaryOptimization",
    "LockBoundaryReport",
    "analyze_cross_core_lock_boundaries",
    "suggest_lock_boundary_reduction",
    "validate_lock_boundary_optimization",
    "validate_bypass_for_transactions",
    "OptimizationRanger",
    "RebalancerRanger",
    "ShardLoadMetric",
    "CoreGroupLoadMetric",
    "ManifoldPlacement",
    "ShardPlacement",
    "RebalanceCandidate",
    "RebalancePolicy",
    "RebalancePlan",
    "RebalanceResult",
    "RebalanceReport",
    "collect_rebalance_metrics",
    "identify_rebalance_candidates",
    "build_rebalance_plan",
    "validate_rebalance_plan",
    "execute_shadow_rebalance",
    "compare_rebalance_before_after",
    "PlacementPolicy",
    "PlacementConstraint",
    "PlacementCostEstimate",
    "PlacementMove",
    "PlacementMap",
    "estimate_placement_cost",
    "plan_manifold_move",
    "validate_placement_constraints",
    "apply_shadow_placement_move",
    "apply_sandbox_relocation_move",
    "restore_sandbox_placement",
    "RelocationRanger",
    "LiveRelocationToken",
    "SandboxRelocationRequest",
    "SandboxRelocationPlan",
    "SandboxRelocationSnapshot",
    "SandboxRelocationStep",
    "SandboxRelocationResult",
    "SandboxRelocationReport",
    "build_sandbox_relocation_request",
    "validate_live_relocation_token",
    "capture_sandbox_relocation_snapshot",
    "execute_sandbox_relocation_step",
    "rollback_sandbox_relocation",
    "summarize_sandbox_relocation",
    "PDMRelocationTelemetryFrame",
    "PDMRelocationTelemetryLoop",
    "PDMRelocationStabilityReport",
    "PDMRelocationAbortSignal",
    "capture_pdm_relocation_baseline",
    "sample_pdm_relocation_frame",
    "evaluate_pdm_relocation_stability",
    "detect_relocation_abort_signal",
    "RelocationTrialPolicy",
    "RelocationTrialState",
    "RelocationTrialStep",
    "RelocationTrialDecision",
    "RelocationTrialReport",
    "build_relocation_trial",
    "run_shadow_relocation_trial",
    "run_sandbox_live_relocation_trial",
    "evaluate_relocation_trial",
    "RelocationControlSuggestion",
    "RelocationClosedLoopPolicy",
    "RelocationClosedLoopReport",
    "suggest_relocation_control_adjustment",
    "validate_relocation_control_bounds",
    "promote_rebalance_plan_to_sandbox_trial",
    "validate_rebalance_for_live_trial",
    "quiesce_sandbox_shard_for_relocation",
    "release_sandbox_relocation_quiesce",
    "ManifoldCoordinationDomain",
    "ManifoldCoordinationGroup",
    "MultiManifoldRebalanceIntent",
    "MultiManifoldCoordinationStep",
    "MultiManifoldCoordinationPlan",
    "MultiManifoldCoordinationResult",
    "MultiManifoldCoordinationReport",
    "build_coordination_group",
    "validate_coordination_group",
    "plan_multi_manifold_rebalance",
    "execute_shadow_coordination_plan",
    "summarize_coordination_result",
    "GlobalLockBoundary",
    "ManifoldLockBoundary",
    "CrossManifoldLockIntent",
    "GlobalLockBoundaryPlan",
    "GlobalLockBoundaryReport",
    "collect_manifold_lock_boundaries",
    "validate_cross_manifold_lock_boundaries",
    "plan_global_lock_boundary",
    "detect_global_lock_conflict",
    "detect_cross_manifold_deadlock",
    "WavefrontAlignmentDomain",
    "WavefrontAlignmentTarget",
    "CrossManifoldWavefrontObservation",
    "WavefrontAlignmentPlan",
    "WavefrontAlignmentReport",
    "capture_cross_manifold_wavefront_state",
    "measure_global_phase_alignment",
    "measure_global_boundary_reflection",
    "plan_wavefront_alignment_adjustment",
    "execute_shadow_wavefront_alignment",
    "CoordinationEpoch",
    "EpochParticipant",
    "EpochBarrier",
    "EpochConsensusDecision",
    "EpochSynchronizationReport",
    "start_coordination_epoch",
    "register_epoch_participant",
    "evaluate_epoch_barrier",
    "commit_shadow_epoch",
    "abort_epoch",
    "MultiManifoldRelocationRequest",
    "MultiManifoldRelocationSnapshot",
    "build_multi_manifold_relocation_request",
    "validate_multi_manifold_relocation_tokens",
    "capture_multi_manifold_snapshots",
    "rollback_multi_manifold_relocation",
    "aggregate_multi_manifold_pdm_telemetry",
    "evaluate_global_relocation_stability",
    "plan_coordinated_rebalance_across_manifolds",
    "validate_coordinated_rebalance",
    "propose_coordination_epoch_state",
    "collect_multimanifold_coordination_votes",
    "evaluate_multimanifold_quorum",
    "GlobalCoordinationAdvisor",
    "GlobalCoordinationSuggestion",
    "ManifoldSyncRanger",
    "TransactionPropagationRanger",
    "TransactionOrchestrationIntent",
    "TransactionOrchestrationStage",
    "TransactionOrchestrationPlan",
    "TransactionOrchestrationState",
    "TransactionOrchestrationResult",
    "TransactionOrchestrationReport",
    "build_transaction_orchestration_plan",
    "validate_transaction_orchestration_plan",
    "execute_shadow_transaction_orchestration",
    "summarize_transaction_orchestration",
    "PromotionDocket",
    "PromotionEvidenceItem",
    "PromotionGateSnapshot",
    "PromotionHearing",
    "PromotionVerdict",
    "PromotionManifest",
    "open_promotion_docket",
    "attach_evidence_item",
    "attach_gate_snapshot",
    "validate_promotion_docket",
    "build_promotion_manifest",
    "CourtPromotionPolicy",
    "CourtPromotionReview",
    "CourtPromotionDecision",
    "CourtPromotionReport",
    "review_promotion_docket",
    "evaluate_promotion_readiness",
    "authorize_sandbox_promotion_trial",
    "reject_or_hold_promotion",
    "review_calibration_loop_report",
    "review_boundary_calibration_report",
    "review_wavefront_stabilization_report",
    "review_calibration_control_report",
    "CalibrationLoopId",
    "CalibrationLoopPolicy",
    "CalibrationLoopTarget",
    "CalibrationLoopObservation",
    "CalibrationLoopAdjustment",
    "CalibrationLoopStep",
    "CalibrationLoopResult",
    "CalibrationLoopReport",
    "CalibrationLoop",
    "build_calibration_loop",
    "validate_calibration_loop",
    "run_shadow_calibration_loop",
    "run_sandbox_calibration_loop",
    "summarize_calibration_loop",
    "ShardBoundaryGroup",
    "ShardBoundaryCalibrationTarget",
    "ShardBoundaryDriftReport",
    "ShardBoundaryCalibrationPlan",
    "ShardBoundaryCalibrationReport",
    "collect_shard_boundary_groups",
    "measure_boundary_group_drift",
    "plan_boundary_group_calibration",
    "execute_shadow_boundary_calibration",
    "WavefrontAlignmentStabilizationPolicy",
    "WavefrontAlignmentTrial",
    "WavefrontAlignmentAdjustment",
    "WavefrontAlignmentStabilityResult",
    "WavefrontAlignmentStabilizationReport",
    "build_wavefront_alignment_trial",
    "measure_wavefront_alignment_error",
    "suggest_wavefront_alignment_adjustment",
    "execute_shadow_wavefront_stabilization",
    "evaluate_wavefront_stability",
    "build_distributed_phase_alignment_table",
    "compare_phase_alignment_tables",
    "validate_phase_adjustment_bounds",
    "coordinate_boundary_group_alignment",
    "evaluate_distributed_alignment_stability",
    "capture_calibration_baseline",
    "sample_calibration_frame",
    "evaluate_calibration_stability",
    "CalibrationClosedLoopPolicy",
    "CalibrationControlSuggestion",
    "CalibrationClosedLoopReport",
    "DistributedCalibrationAdvisor",
    "CalibrationRanger",
    "WaveguideFabricSpec",
    "WaveguideSegment",
    "WaveguideJunction",
    "WaveguideLaneBinding",
    "WaveguideBoundaryBinding",
    "WaveguideFabricCandidate",
    "WaveguideSynthesisPlan",
    "WaveguideSynthesisReport",
    "build_waveguide_fabric_spec",
    "synthesize_waveguide_fabric_candidate",
    "validate_waveguide_fabric_candidate",
    "build_waveguide_synthesis_plan",
    "execute_shadow_waveguide_synthesis",
    "WaveguideSynthesisPolicy",
    "WaveguideConstraint",
    "WaveguideSynthesisGateResult",
    "WaveguideSynthesisCostEstimate",
    "SIMDCoreBinding",
    "SIMDCoreFabricMap",
    "SIMDWaveguideDispatchPlan",
    "SIMDWaveguideExecutionTrace",
    "SIMDCoreIntegrationReport",
    "bind_waveguide_fabric_to_simd_cores",
    "validate_simd_core_bindings",
    "plan_simd_waveguide_dispatch",
    "execute_shadow_simd_waveguide_dispatch",
    "compare_simd_waveguide_oracle",
    "WaveguideLayoutOptimizationCandidate",
    "WaveguideLayoutOptimizationPlan",
    "WaveguideLayoutOptimizationReport",
    "estimate_waveguide_layout_cost",
    "identify_layout_bottlenecks",
    "optimize_waveguide_layout_shadow",
    "compare_waveguide_layouts",
    "TensorShardBinding",
    "export_tensor_waveguide_constraints",
    "bind_tensor_shards_to_waveguide_candidate",
    "WaveguideReductionMapping",
    "map_reduction_tree_to_waveguide",
    "validate_waveguide_reduction_mapping",
    "ShadowWavefrontExecutionResult",
    "initialize_wavefront_from_synthesized_candidate",
    "run_shadow_wavefront_on_synthesized_fabric",
    "validate_pml_for_synthesized_fabric",
    "CandidateCalibrationReport",
    "calibrate_synthesized_waveguide_candidate",
    "validate_candidate_calibration_report",
    "WaveguideSynthesisAdvisor",
    "WaveguideSynthesisSuggestion",
    "review_waveguide_synthesis_report",
    "review_simd_core_integration_report",
    "review_waveguide_layout_optimization_report",
    "review_fabric_synthesis_packet",
    "FabricSynthesisRanger",
    
    # Phase 32 Reshape and Carrier relocation exports
    "ManifoldDimensionAxis",
    "ManifoldShape",
    "ManifoldReshapeIntent",
    "ManifoldReshapeMapping",
    "ManifoldReshapePlan",
    "ManifoldReshapeResult",
    "ManifoldReshapeReport",
    "build_manifold_reshape_intent",
    "build_reshape_mapping",
    "validate_reshape_mapping",
    "build_reshape_plan",
    "execute_shadow_manifold_reshape",
    "compare_manifold_shape_before_after",
    "DimensionalBoundary",
    "DimensionalTopology",
    "DimensionalProjection",
    "CoordinateRemap",
    "TopologyReshapeReport",
    "build_dimensional_topology",
    "project_coordinates",
    "validate_coordinate_remap",
    "identify_dimensional_boundaries",
    "compare_dimensional_topologies",
    "PDMCarrierId",
    "PDMCarrierBinding",
    "PDMCarrierPressureReport",
    "PDMCarrierRelocationIntent",
    "PDMCarrierRelocationStep",
    "PDMCarrierRelocationPlan",
    "PDMCarrierRelocationResult",
    "PDMCarrierRelocationReport",
    "analyze_pdm_carrier_pressure",
    "identify_relocatable_carriers",
    "build_carrier_relocation_plan",
    "validate_carrier_relocation_plan",
    "execute_shadow_carrier_relocation",
    "CarrierLease",
    "CarrierRegistry",
    "CarrierRegistrySnapshot",
    "CarrierRemapTable",
    "CarrierRegistryReport",
    "snapshot_carrier_registry",
    "build_carrier_remap_table",
    "validate_carrier_leases",
    "apply_shadow_carrier_remap",
    "restore_carrier_registry",
    "ManifoldReshapePolicy",
    "CarrierRelocationPolicy",
    "ReshapeCarrierGateResult",
    "initialize_wavefront_after_reshape",
    "run_shadow_wavefront_after_reshape",
    "validate_pml_after_manifold_reshape",
    "RelocatedCarrierCalibrationReport",
    "calibrate_relocated_pdm_carriers",
    "validate_relocated_carrier_calibration",
    "ReshapeCarrierSuggestion",
    "ManifoldReshapeAdvisor",
    "CarrierRelocationAdvisor",
    "review_manifold_reshape_report",
    "review_pdm_carrier_relocation_report",
    "review_carrier_registry_report",
    "review_reshape_ranger_packet",
    "ReshapeRanger",
    "export_reshape_candidate_from_fabric",
    "validate_synthesized_fabric_after_reshape",
    "rebind_waveguide_segments_after_reshape",
    "validate_simd_bindings_after_carrier_relocation",
    "plan_simd_dispatch_after_reshape",
    "plan_tensor_manifold_reshape",
    "validate_tensor_shape_after_manifold_reshape",
    "build_reduction_tree",
    "remap_reduction_tree_after_reshape",
    "validate_reshaped_reduction_tree",
    "CadenceClockId",
    "TemporalCadenceProfile",
    "CadenceTick",
    "CadenceWindow",
    "CadenceDriftObservation",
    "CadenceStabilityReport",
    "CadenceCorrectionPlan",
    "build_temporal_cadence_profile",
    "sample_cadence_tick",
    "measure_cadence_drift",
    "evaluate_cadence_stability",
    "build_shadow_cadence_correction_plan",
    "CadenceSyncParticipant",
    "CadenceSyncGroup",
    "CadenceSyncIntent",
    "CadenceSyncPlan",
    "CadenceSyncResult",
    "CadenceSyncReport",
    "build_cadence_sync_group",
    "validate_cadence_sync_group",
    "plan_multimanifold_cadence_sync",
    "execute_shadow_cadence_sync",
    "summarize_cadence_sync",
    "CadenceConsensusCheckpoint",
    "CadenceCommitBarrier",
    "TransactionCadenceEpoch",
    "TransactionCadenceDecision",
    "TransactionCadenceReport",
    "start_transaction_cadence_epoch",
    "register_cadence_checkpoint",
    "evaluate_cadence_commit_barrier",
    "commit_shadow_cadence_epoch",
    "abort_cadence_epoch",
    "build_cadence_aware_transaction_consensus_epoch",
    "validate_transaction_cadence_boundaries",
    "evaluate_cadence_aware_quorum",
    "validate_geodesic_propagation_cadence",
    "measure_propagation_cadence_error",
    "WavefrontTemporalAlignmentReport",
    "measure_wavefront_temporal_alignment",
    "plan_temporal_wavefront_alignment_adjustment",
    "TemporalCadenceCalibrationReport",
    "calibrate_temporal_cadence_profiles",
    "validate_cadence_calibration_report",
    "validate_carrier_relocation_cadence",
    "CadenceStabilizationSuggestion",
    "CadenceClosedLoopPolicy",
    "CadenceClosedLoopReport",
    "TemporalCadenceAdvisor",
    "CadenceRanger",
    "review_cadence_stability_report",
    "review_cadence_sync_report",
    "review_transaction_cadence_report",
    "review_cadence_ranger_packet",
    "EntangledWavefrontId",
    "EntangledWavefrontParticipant",
    "EntangledWavefrontLink",
    "EntangledPropagationIntent",
    "EntangledPropagationPath",
    "EntangledPropagationStep",
    "EntangledPropagationResult",
    "EntangledPropagationReport",
    "build_entangled_propagation_intent",
    "plan_entangled_wavefront_paths",
    "validate_entangled_propagation_paths",
    "execute_shadow_entangled_propagation",
    "compare_entangled_propagation_before_after",
    "SequencerCommitIntent",
    "SequencerCommitParticipant",
    "SynchronizedCommitBarrier",
    "SequencerCommitVote",
    "SynchronizedCommitDecision",
    "SynchronizedCommitResult",
    "SynchronizedCommitReport",
    "build_synchronized_commit_intent",
    "validate_commit_participants",
    "collect_synchronized_commit_votes",
    "evaluate_synchronized_commit_barrier",
    "execute_shadow_synchronized_commit",
    "EntangledCommitEpoch",
    "EntangledCommitCheckpoint",
    "EntangledCommitBarrier",
    "EntangledCommitState",
    "EntangledCommitReport",
    "start_entangled_commit_epoch",
    "register_entangled_commit_checkpoint",
    "evaluate_entangled_commit_barrier",
    "commit_shadow_entangled_epoch",
    "abort_entangled_epoch",
    "build_entangled_transaction_consensus_epoch",
    "validate_entangled_transaction_boundaries",
    "evaluate_entangled_transaction_quorum",
    "validate_entangled_commit_cadence",
    "measure_entangled_commit_cadence_error",
    "measure_entangled_wavefront_alignment",
    "validate_entangled_wavefront_alignment",
    "initialize_entangled_wavefront_state",
    "run_shadow_entangled_wavefront_steps",
    "validate_entangled_pml_boundaries",
    "capture_entangled_wavefront_baseline",
    "sample_entangled_wavefront_frame",
    "evaluate_entangled_wavefront_stability",
    "validate_locks_for_entangled_commit",
    "plan_entangled_wavefront_transaction_commit",
    "execute_shadow_entangled_wavefront_transaction_commit",
    "EntangledCommitAdvisor",
    "EntangledCommitSuggestion",
    "EntangledCommitClosedLoopPolicy",
    "EntangledCommitClosedLoopReport",
    "EntangledCommitRanger",
    "review_entangled_propagation_report",
    "review_synchronized_commit_report",
    "review_entangled_commit_report",
    "review_entangled_commit_ranger_packet",
    "EntangledCalibrationTarget",
    "EntangledCalibrationPolicy",
    "EntangledCalibrationBaseline",
    "EntangledCalibrationObservation",
    "EntangledCalibrationAdjustment",
    "EntangledCalibrationStep",
    "EntangledCalibrationResult",
    "EntangledCalibrationReport",
    "build_entangled_calibration_targets",
    "capture_entangled_calibration_baseline",
    "measure_entangled_calibration_error",
    "plan_entangled_calibration_adjustments",
    "execute_shadow_entangled_calibration",
    "summarize_entangled_calibration",
    "EntangledFeedbackLoopId",
    "EntangledFeedbackLoopPolicy",
    "EntangledFeedbackLoopState",
    "EntangledFeedbackSignal",
    "EntangledFeedbackAction",
    "EntangledFeedbackStep",
    "EntangledFeedbackLoopResult",
    "EntangledFeedbackLoopReport",
    "build_entangled_feedback_loop",
    "validate_entangled_feedback_loop",
    "run_shadow_entangled_feedback_loop",
    "run_sandbox_entangled_feedback_loop",
    "evaluate_feedback_loop_stability",
    "EntangledStabilityControlPolicy",
    "EntangledStabilityControlSuggestion",
    "EntangledStabilityControlDecision",
    "EntangledStabilityControlReport",
    "suggest_entangled_stability_control",
    "validate_entangled_control_bounds",
    "classify_entangled_stability_state",
    "export_entangled_propagation_calibration_targets",
    "validate_propagation_after_calibration",
    "validate_synchronized_commit_after_feedback",
    "register_entangled_calibration_checkpoint",
    "evaluate_entangled_calibration_barrier",
    "validate_cadence_after_entangled_feedback",
    "measure_feedback_induced_cadence_drift",
    "snapshot_carriers_before_feedback",
    "validate_carrier_feedback_adjustment",
    "validate_pml_feedback_adjustment",
    "measure_pml_feedback_effectiveness",
    "PostFeedbackAlignmentReport",
    "measure_post_feedback_wavefront_alignment",
    "validate_post_feedback_alignment",
    "EntangledFeedbackAdvisor",
    "EntangledFeedbackSuggestion",
    "EntangledFeedbackClosedLoopPolicy",
    "EntangledFeedbackClosedLoopReport",
    "EntangledFeedbackRanger",
    "review_entangled_calibration_report",
    "review_entangled_feedback_loop_report",
    "review_entangled_stability_control_report",
    "review_entangled_feedback_ranger_packet",
    "SovereignRuntimeId",
    "SovereignRuntimePolicy",
    "SovereignRuntimeState",
    "SovereignRuntimeCommand",
    "SovereignRuntimeEvent",
    "SovereignRuntimeResult",
    "SovereignRuntimeReport",
    "build_sovereign_runtime",
    "validate_sovereign_runtime",
    "submit_runtime_command",
    "execute_shadow_runtime_command",
    "summarize_sovereign_runtime",
    "LevelUpSequenceId",
    "LevelUpStep",
    "LevelUpDependency",
    "LevelUpSchedule",
    "LevelUpExecutionTrace",
    "LevelUpSequenceReport",
    "build_levelup_sequence",
    "validate_levelup_sequence",
    "topological_sort_levelup_steps",
    "execute_shadow_levelup_sequence",
    "summarize_levelup_sequence",
    "RuntimeGovernancePolicy",
    "RuntimeGateSnapshot",
    "RuntimeGovernanceDecision",
    "RuntimeGovernanceReport",
    "evaluate_runtime_gates",
    "validate_runtime_evidence",
    "decide_runtime_continuation",
    "block_uncontrolled_execution",
    "RuntimeToken",
    "RuntimeTokenScope",
    "RuntimeTokenLease",
    "RuntimeTokenValidationReport",
    "issue_shadow_token",
    "validate_runtime_token",
    "expire_runtime_token",
    "revoke_runtime_token",
    "RuntimeLedgerEntry",
    "RuntimeEvidenceReference",
    "RuntimeRollbackReference",
    "RuntimeLedgerReport",
    "build_runtime_ledger",
    "append_runtime_event",
    "attach_runtime_evidence",
    "attach_rollback_reference",
    "validate_runtime_ledger",
    "RuntimeSchedulePolicy",
    "ScheduledLevelUpJob",
    "RuntimeScheduleDecision",
    "RuntimeScheduleReport",
    "schedule_levelup_job",
    "validate_scheduled_job",
    "execute_due_shadow_jobs",
    "hold_scheduled_job",
    "SovereignRuntimeRanger",
    "review_sovereign_runtime_report",
    "review_levelup_sequence_report",
    "review_runtime_governance_report",
    "authorize_runtime_sandbox_step",
    "WaveguideHierarchyLevel",
    "WaveguideFabricCluster",
    "WaveguideLaneGroup",
    "WaveguideSpine",
    "InterLaneBridge",
    "HierarchicalWaveguideTopology",
    "HierarchicalWaveguideReport",
    "build_hierarchical_waveguide_topology",
    "validate_hierarchical_waveguide_topology",
    "map_lanes_to_waveguide_clusters",
    "build_interlane_bridges",
    "summarize_hierarchical_waveguide",
    "LaneCarryGeneratePropagate",
    "PrefixCarryNode",
    "PrefixCarryEdge",
    "PrefixCarryTree",
    "InterLaneCarryPlan",
    "InterLaneCarryResult",
    "InterLaneCarryReport",
    "compute_lane_generate_propagate",
    "build_prefix_carry_tree",
    "validate_prefix_carry_tree",
    "execute_shadow_prefix_carry",
    "assemble_lane_carry_ins",
    "WaveguideArithmeticIntent",
    "WaveguideArithmeticPlan",
    "WaveguideArithmeticStage",
    "WaveguideArithmeticTrace",
    "WaveguideArithmeticResult",
    "WaveguideArithmeticReport",
    "plan_waveguide_addition",
    "plan_waveguide_subtraction",
    "execute_shadow_waveguide_arithmetic",
    "compare_waveguide_arithmetic_oracle",
    "export_prefix_tree_for_waveguide",
    "validate_interlane_prefix_against_existing_carry",
    "build_hierarchical_waveguide_plan",
    "attach_interlane_prefix_carry",
    "validate_wideword_arithmetic_fabric",
    "synthesize_hierarchical_waveguide_from_topology",
    "bind_prefix_carry_tree_to_waveguide",
    "validate_prefix_carry_bindings",
    "bind_interlane_carry_to_simd_core",
    "validate_simd_prefix_carry_mapping",
    "CarryWavefrontReport",
    "initialize_carry_wavefront_state",
    "run_shadow_carry_wavefront",
    "measure_carry_wavefront_stability",
    "validate_pml_for_interlane_bridges",
    "measure_bridge_boundary_reflection",
    "validate_prefix_carry_cadence",
    "measure_carry_cadence_error",
    "review_hierarchical_waveguide_report",
    "review_interlane_prefix_carry_report",
    "review_waveguide_arithmetic_report",
    "review_waveguide_arithmetic_ranger_packet",
    "WaveguideArithmeticRanger",
    "EntangledConsensusParticipant",
    "EntangledWavefrontConsensusIntent",
    "EntangledWavefrontVote",
    "EntangledWavefrontQuorum",
    "EntangledConsensusStateHash",
    "EntangledWavefrontConsensusDecision",
    "EntangledWavefrontConsensusReport",
    "build_entangled_wavefront_consensus_intent",
    "validate_entangled_consensus_participants",
    "collect_entangled_wavefront_votes",
    "evaluate_entangled_wavefront_quorum",
    "build_entangled_wavefront_consensus_report",
    "MultiManifoldAtomicCommitIntent",
    "AtomicCommitBoundary",
    "AtomicCommitParticipantState",
    "AtomicPrepareWavefront",
    "AtomicCommitBarrier",
    "MultiManifoldAtomicCommitDecision",
    "MultiManifoldAtomicCommitResult",
    "MultiManifoldAtomicCommitReport",
    "build_multimanifold_atomic_commit_intent",
    "validate_atomic_commit_boundaries",
    "prepare_multimanifold_atomic_commit",
    "evaluate_atomic_commit_barrier",
    "commit_shadow_multimanifold_atomic",
    "abort_multimanifold_atomic_commit",
    "EntangledAtomicEpoch",
    "EntangledAtomicCheckpoint",
    "EntangledAtomicBarrier",
    "EntangledAtomicEpochState",
    "EntangledAtomicEpochReport",
    "start_entangled_atomic_epoch",
    "register_entangled_atomic_checkpoint",
    "evaluate_entangled_atomic_barrier",
    "commit_shadow_entangled_atomic_epoch",
    "abort_entangled_atomic_epoch",
    "export_entangled_wavefront_consensus_state",
    "validate_propagation_for_atomic_commit",
    "prepare_synchronized_commit_for_atomic_epoch",
    "validate_synchronized_commit_for_atomicity",
    "register_atomic_prepare_checkpoint",
    "register_atomic_consensus_checkpoint",
    "register_atomic_rollback_checkpoint",
    "validate_global_locks_for_multimanifold_atomic_commit",
    "export_atomic_participant_state",
    "validate_atomic_participant_prepare_state",
    "block_partial_commit_risk",
    "validate_atomic_commit_cadence",
    "measure_atomic_commit_cadence_error",
    "validate_feedback_stability_for_atomic_commit",
    "export_arithmetic_commit_evidence",
    "EntangledAtomicCommitAdvisor",
    "EntangledAtomicCommitSuggestion",
    "EntangledAtomicCommitClosedLoopPolicy",
    "EntangledAtomicCommitClosedLoopReport",
    "AtomicConsensusRanger",
    "review_entangled_wavefront_consensus_report",
    "review_multimanifold_atomic_commit_report",
    "review_entangled_atomic_epoch_report",
    "review_atomic_consensus_ranger_packet",
    
    # Phase 39 exports
    "StateRelocationIntent",
    "StateRelocationParticipant",
    "StateRelocationSource",
    "StateRelocationTarget",
    "StateRelocationPlan",
    "StateRelocationStep",
    "StateRelocationResult",
    "StateRelocationReport",
    "build_state_relocation_intent",
    "validate_state_relocation_intent",
    "build_state_relocation_plan",
    "execute_shadow_state_relocation",
    "compare_state_relocation_before_after",
    
    "RealtimeCalibrationPolicy",
    "RealtimeCalibrationTarget",
    "RealtimeCalibrationFrame",
    "RealtimeCalibrationAdjustment",
    "RealtimeCalibrationLoop",
    "RealtimeCalibrationResult",
    "RealtimeCalibrationReport",
    "build_realtime_calibration_loop",
    "validate_realtime_calibration_loop",
    "sample_realtime_calibration_frame",
    "plan_realtime_calibration_adjustment",
    "run_shadow_realtime_calibration",
    "run_sandbox_realtime_calibration",
    
    "StateRelocationProtocol",
    "RelocationPrepareState",
    "RelocationTransferState",
    "RelocationVerifyState",
    "RelocationCommitState",
    "RelocationAbortState",
    "RelocationProtocolReport",
    "prepare_state_relocation",
    "transfer_state_shadow",
    "verify_state_relocation",
    "commit_state_relocation_shadow",
    "abort_state_relocation",
    
    "StateHashSnapshot",
    "StateHashComparison",
    "StateHashGuardReport",
    "capture_state_hash_snapshot",
    "compare_state_hashes",
    "validate_state_hash_agreement",
    
    "RealtimeRelocationAdvisor",
    "RealtimeRelocationSuggestion",
    "RealtimeRelocationClosedLoopPolicy",
    "RealtimeRelocationClosedLoopReport",
    "StateRelocationRanger",
    
    "review_state_relocation_report",
    "review_realtime_calibration_report",
    "review_relocation_protocol_report",
    "review_state_relocation_ranger_packet",

    # Phase 40 exports
    "RelocationFaultCase",
    "RelocationFaultInjection",
    "RelocationFaultScenario",
    "RelocationFaultResult",
    "RelocationFaultMatrix",
    "RelocationFaultMatrixReport",
    "build_relocation_fault_matrix",
    "inject_relocation_fault",
    "run_shadow_relocation_fault_case",
    "run_shadow_relocation_fault_matrix",
    "summarize_relocation_fault_matrix",
    
    "CalibrationFaultCase",
    "CalibrationFaultInjection",
    "CalibrationFaultResult",
    "CalibrationStabilityAudit",
    "CalibrationFaultMatrixReport",
    "build_calibration_fault_matrix",
    "inject_calibration_fault",
    "run_shadow_calibration_fault_case",
    "run_shadow_calibration_fault_matrix",
    "summarize_calibration_fault_results",
    
    "RollbackProofCase",
    "RollbackProofSnapshot",
    "RollbackProofResult",
    "RollbackProofMatrix",
    "RollbackProofReport",
    "capture_rollback_proof_snapshot",
    "inject_fault_then_rollback",
    "verify_rollback_restores_state",
    "run_rollback_proof_matrix",
    "summarize_rollback_proof",
    
    "RelocationSafetyOracleInput",
    "RelocationSafetyOracleDecision",
    "RelocationSafetyOracleReport",
    "evaluate_relocation_safety",
    "classify_expected_outcome",
    "compare_actual_to_expected_outcome",
    
    "export_state_relocation_fault_targets",
    "validate_relocation_result_against_fault_matrix",
    
    "export_calibration_fault_targets",
    "validate_calibration_fault_response",
    
    "inject_state_hash_mismatch",
    "inject_partial_state_hash_mismatch",
    
    "inject_lock_order_violation",
    "inject_cross_manifold_deadlock",
    
    "inject_cadence_window_failure",
    "inject_global_cadence_skew",
    
    "inject_missing_pml_boundary",
    "inject_boundary_reflection_breach",
    
    "inject_runaway_feedback_gain",
    "inject_feedback_nonconvergence",
    "inject_feedback_rollback_failure",
    
    "inject_carrier_registry_alias_to_active",
    "inject_carrier_lease_failure",
    "inject_quadrature_pair_break",
    
    "RelocationFaultAdvisor",
    "RelocationFaultSuggestion",
    "RelocationFaultResponsePolicy",
    "RelocationFaultResponseReport",
    
    "FaultMatrixRanger",
    
    "review_relocation_fault_matrix_report",
    "review_calibration_fault_matrix_report",
    "review_rollback_proof_report",
    "review_safety_oracle_report",
    "review_fault_matrix_ranger_packet",
    
    # Phase 41
    "TransactionalGeodesicRoute",
    "TransactionalRouteCandidate",
    "TransactionalRouteOptimizationIntent",
    "TransactionalRouteOptimizationPlan",
    "TransactionalRouteOptimizationResult",
    "TransactionalRouteOptimizationReport",
    "build_transactional_route_optimization_intent",
    "identify_transactional_route_candidates",
    "build_transactional_route_optimization_plan",
    "validate_transactional_route_optimization_plan",
    "execute_shadow_transactional_route_optimization",
    
    "GeodesicRouteCostPolicy",
    "GeodesicRouteCostEstimate",
    "GeodesicRouteComparison",
    "RouteOptimizationScore",
    "estimate_geodesic_route_cost",
    "estimate_transactional_route_risk",
    "compare_geodesic_routes",
    "score_route_candidate",
    
    "WaveguideLoadMetric",
    "WaveguideHotspot",
    "WaveguideRebalanceIntent",
    "WaveguideRebalanceCandidate",
    "WaveguideRebalancePlan",
    "WaveguideRebalanceResult",
    "WaveguideRebalanceReport",
    "collect_waveguide_load_metrics",
    "identify_waveguide_hotspots",
    "build_waveguide_rebalance_candidates",
    "build_waveguide_rebalance_plan",
    "validate_waveguide_rebalance_plan",
    "execute_shadow_waveguide_rebalance",
    
    "RouteRebalanceProtocol",
    "RouteRebalancePrepareState",
    "RouteRebalanceVerifyState",
    "RouteRebalanceCommitState",
    "RouteRebalanceAbortState",
    "RouteRebalanceProtocolReport",
    "prepare_route_rebalance",
    "verify_route_rebalance",
    "commit_shadow_route_rebalance",
    "abort_route_rebalance",
    
    "WaveguideRebalanceOracleInput",
    "WaveguideRebalanceOracleDecision",
    "WaveguideRebalanceOracleReport",
    "evaluate_waveguide_rebalance_safety",
    "classify_rebalance_expected_outcome",
    "compare_rebalance_actual_to_expected",
    
    "RouteRebalanceAdvisor",
    "RouteRebalanceSuggestion",
    "RouteRebalanceClosedLoopPolicy",
    "RouteRebalanceClosedLoopReport",
    
    "RouteRebalanceRanger",
    
    "review_transactional_route_optimization_report",
    "review_waveguide_rebalance_report",
    "review_route_rebalance_protocol_report",
    "review_waveguide_rebalance_oracle_report",
    "review_route_rebalance_ranger_packet",
    "validate_prefix_carry_after_waveguide_rebalance",
    "validate_arithmetic_oracle_after_route_optimization",
    "FrontierDriftController",
    "FrontierDriftRecommendation",
    "FrontierDriftSignal",
]


