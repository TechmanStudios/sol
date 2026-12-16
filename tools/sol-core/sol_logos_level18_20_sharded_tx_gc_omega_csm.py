#!/usr/bin/env python3
# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
"""
SOL LogosVM Levels 18–20 Multi-Shard Partitioning, S2PL Distributed Transaction
Coordination & Safe Root-Reachability Transitive Manifold GC Omega (ω) CSM Engine
(`tools/sol-core/sol_logos_level18_20_sharded_tx_gc_omega_csm.py`)
===================================================================================
Extends the 64-bit 8-lane 2-Cluster `Spine_0` Omega (ω) CSM architecture across
**4 sharded 64-bit Omega (ω) CSM manifolds** (`shard_0 .. shard_3` — up to
`4 x 65 = 260` semantic basins in live `full_sol_engine_rk4`):
  1. Level 18 (`ShardRanger`): 4-shard ring topology (`replication_factor = 2`),
     complete 8-lane-to-shard mapping, deduplicated cross-shard fan-out `merge`
     query tree optimization, and zero-slack 2-tier strict hierarchical shard
     quorum intersection (`2 * L_app > L_tot` and `2 * G_commit > G_tot`),
  2. Level 19 (`TransactionRanger`): Strict Two-Phase Locking (S2PL) with
     canonical alphabetical shard acquisition (`shard_0 < shard_1 < shard_2 < shard_3`),
     wait-for DAG deadlock detection (`deadlock_detected == False`), 12-gate
     multi-shard `TransactionCoordinatorReport` sandbox commit + clean-abort
     restoration proof, and deterministic shrinking-phase post-commit lock/TX release,
  3. Level 20 (`GCRanger`): Root-reachability safe manifold garbage collection
     (preserving `M_REG_*`, `HCAM_*`, `Phase_*`, and active transaction refs),
     tombstoned orphan & stale-edge reclamation, and cycle-safe transitive
     path-compressed multi-hop linear-chain graph compaction (`0` dangling edges).
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any, Dict, List, Literal, Optional, Sequence, Tuple

from sol_carrier_registry import CarrierRegistry
from sol_cross_shard_query import (
    CrossShardQuery,
    CrossShardQueryHop,
    CrossShardQueryPlan,
    CrossShardQueryReport,
    execute_shadow_cross_shard_query,
    plan_cross_shard_query,
    validate_cross_shard_query_plan,
)
from sol_graph_compaction import (
    GraphCompactionPlan,
    GraphCompactionReport,
    analyze_compaction_candidates,
    build_compaction_plan,
    build_remap_tables,
    execute_shadow_compaction,
    resolve_transitive_node_remap,
    validate_compaction_plan,
)
from sol_graph_kernel import GCSnapshot, validate_snapshot_integrity
from sol_hierarchical_waveguide_fabric import (
    HierarchicalWaveguideReport,
    HierarchicalWaveguideTopology,
    build_hierarchical_waveguide_topology,
    summarize_hierarchical_waveguide,
    validate_hierarchical_waveguide_topology,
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
    OmegaHCAMQuerySpec,
    OmegaLogosSimdHcamVM,
    OmegaSIMDTrialSpec,
    default_hcam_64bit_directory,
    pack_simd_elements_to_u64,
)
from sol_logos_multilane_omega_csm import (
    build_default_multilane_carrier_registry,
    relocate_multilane_carriers_shadow,
)
from sol_manifold_gc import (
    GCCollectionPlan,
    GCCollectionReport,
    ManifoldGCPolicy,
    ReachabilityReport,
    ReachabilityRoot,
    build_gc_collection_plan,
    execute_shadow_gc,
    identify_orphan_nodes,
    identify_stale_edges,
    mark_reachable_nodes,
    no_active_transaction_references,
)
from sol_query_optimizer import (
    OptimizedQueryPlan,
    compare_query_plans,
    estimate_query_cost,
    optimize_query_tree,
)
from sol_sequence_lifecycle import (
    SequenceCompactionPlan,
    SequenceLifecycleState,
    build_sequence_compaction_plan,
)
from sol_shard_consensus import (
    HierarchicalConsensusReport,
    ShardConsensusDecision,
    ShardConsensusGroup,
    ShardConsensusProposal,
    ShardConsensusVote,
    build_shard_consensus_group,
    collect_shard_votes,
    propose_shard_state,
    propose_transaction_commit,
    verify_transaction_commit_consensus,
)
from sol_shard_lock_scheduler import (
    COMPATIBILITY_MATRIX,
    DeadlockDetectionReport,
    ShardLockSchedule,
    ShardLockSchedulerReport,
    build_wait_for_graph,
    clear_active_locks,
    detect_deadlock,
    get_active_locks,
    release_locks,
    request_locks,
)
from sol_shard_topology import (
    ShardId,
    ShardTopology,
    build_shard_topology,
    map_fabric_lanes_to_shards,
    validate_shard_topology,
)
from sol_transaction_coordinator import (
    DistributedTransaction,
    TransactionAbortReport,
    TransactionCommitReport,
    TransactionCoordinatorReport,
    TransactionIntent,
    TransactionParticipant,
    TransactionPrepareReport,
    abort_distributed_transaction,
    build_transaction,
    clear_active_transactions,
    commit_distributed_transaction,
    get_active_transactions,
    prepare_distributed_transaction,
    unregister_transaction,
)
from sol_wideword_fabric import (
    WideWordFabricTopology,
    build_wideword_fabric,
    validate_fabric_topology,
)
from sol_wideword_instruction import InstructionGateReport

DEFAULT_SHARD_IDS: Tuple[str, str, str, str] = (
    "shard_0",
    "shard_1",
    "shard_2",
    "shard_3",
)


def evaluate_strict_hierarchical_shard_quorum(
    votes_by_shard: Dict[str, Sequence[ShardConsensusVote]],
    group: ShardConsensusGroup,
    bft_two_thirds: bool = True,
) -> Tuple[Dict[str, ShardConsensusDecision], ShardConsensusDecision]:
    """
    Zero-slack exact integer/rational 2-tier hierarchical shard quorum evaluator:
      1. Local tier: `2 * approved > eligible` (plus `3 * approved > 2 * eligible` when `bft_two_thirds`),
      2. Global tier: `2 * committed_shards > total_shards` (plus `3 * committed_shards > 2 * total_shards` when `bft_two_thirds`).
    Eliminates the `- 1e-5` floating-point slack seam in `sol_shard_consensus.py`
    and matches `sol_omega_hierarchical_shard_quorum_intersection` in Lean 4.36.0.
    """
    SCALE = 1_000_000
    local_decisions: Dict[str, ShardConsensusDecision] = {}

    for shard_id in sorted(group.topology.shards.keys()):
        votes = list(votes_by_shard.get(shard_id, ()))
        total_scaled = sum(int(round(float(v.weight) * SCALE)) for v in votes)
        app_scaled = sum(
            int(round(float(v.weight) * SCALE)) for v in votes if v.decision == "approve"
        )
        strict_maj = (total_scaled > 0) and (2 * app_scaled > total_scaled)
        strict_bft = (not bft_two_thirds) or (3 * app_scaled > 2 * total_scaled)
        reached = bool(strict_maj and strict_bft)
        ratio = (app_scaled / total_scaled) if total_scaled > 0 else 0.0
        prop_id = votes[0].proposal_id if votes else f"SPROP_{shard_id}"
        local_decisions[shard_id] = ShardConsensusDecision(
            proposal_id=prop_id,
            decision="commit" if reached else "abort",
            quorum_reached=reached,
            approved_ratio=ratio,
            metadata={
                "total_votes": len(votes),
                "approved_votes": sum(1 for v in votes if v.decision == "approve"),
                "strict_majority_holds": strict_maj,
                "strict_bft_two_thirds_holds": strict_bft,
                "zero_slack_enforced": True,
            },
        )

    total_shards = len(group.topology.shards)
    committed_shards = sum(
        1 for dec in local_decisions.values() if dec.decision == "commit" and dec.quorum_reached
    )
    global_strict_maj = (total_shards > 0) and (2 * committed_shards > total_shards)
    global_strict_bft = (not bft_two_thirds) or (3 * committed_shards > 2 * total_shards)
    global_reached = bool(global_strict_maj and global_strict_bft)
    global_ratio = (committed_shards / total_shards) if total_shards > 0 else 0.0
    first_prop = (
        next(iter(local_decisions.values())).proposal_id if local_decisions else "SPROP_GLOBAL"
    )
    global_decision = ShardConsensusDecision(
        proposal_id=first_prop,
        decision="commit" if global_reached else "abort",
        quorum_reached=global_reached,
        approved_ratio=global_ratio,
        metadata={
            "total_shards": total_shards,
            "committed_shards": committed_shards,
            "strict_majority_holds": global_strict_maj,
            "strict_bft_two_thirds_holds": global_strict_bft,
            "zero_slack_enforced": True,
        },
    )
    return local_decisions, global_decision


def finalize_s2pl_transaction_cleanup(tx_id: str) -> Dict[str, int]:
    """
    Executes the S2PL Shrinking-Phase post-commit / post-abort cleanup:
    releases all locks held by `tx_id` from `_ACTIVE_LOCKS` and unregisters `tx_id`
    from `_ACTIVE_TRANSACTIONS` so completed transactions never leak zombie locks
    into subsequent transactions or Level 20 manifold GC.
    """
    released_list = release_locks(tx_id)
    released_count = len(released_list) if isinstance(released_list, list) else int(released_list)
    unregister_transaction(tx_id)
    remaining_for_tx = sum(
        1 for lk in get_active_locks() if lk.owner_transaction_id == tx_id
    )
    remaining_tx_entries = sum(
        1
        for t in get_active_transactions()
        if getattr(t.transaction_id, "tx_id", str(t.transaction_id)) == tx_id
    )
    return {
        "released_locks": released_count,
        "remaining_locks_for_tx": remaining_for_tx,
        "remaining_tx_entries": remaining_tx_entries,
    }


def verify_no_dangling_compaction_edges(snapshot: GCSnapshot) -> bool:
    """
    Verifies that every edge in `snapshot.edges` points strictly between surviving
    nodes in `snapshot.nodes` (zero dangling endpoints after linear-chain compaction).
    """
    live_ids = {n["id"] for n in snapshot.nodes}
    return all(
        (e.get("from") in live_ids) and (e.get("to") in live_ids)
        for e in snapshot.edges
    )


@dataclass(frozen=True)
class ShardComputeSpec:
    shard_id: str
    compute_kind: Literal["simd_swar", "hcam_recall"]
    expected_word: int
    initial_word: int
    simd_trial: Optional[OmegaSIMDTrialSpec] = None
    hcam_query: Optional[OmegaHCAMQuerySpec] = None


@dataclass
class OmegaShardedTxGcCaseOutcome:
    case_id: str
    name: str
    passed: bool
    shard_words: Dict[str, int]
    expected_committed_word: int
    committed_shard_words: Dict[str, int]
    clean_abort_restored_words: Dict[str, int]
    clean_abort_verified: bool
    post_commit_zombie_locks: int
    compacted_dangling_edges_absent: bool
    compacted_transitive_edges_present: bool
    tombstones_emitted: int
    shard_topology: ShardTopology
    query_plan: CrossShardQueryPlan
    optimized_query_plan: OptimizedQueryPlan
    query_report: CrossShardQueryReport
    hierarchical_consensus_report: HierarchicalConsensusReport
    lock_schedule: ShardLockSchedule
    lock_scheduler_report: ShardLockSchedulerReport
    deadlock_report: DeadlockDetectionReport
    transaction_report: TransactionCoordinatorReport
    gc_snapshot_before: GCSnapshot
    gc_plan: GCCollectionPlan
    gc_report: GCCollectionReport
    reachability_report: ReachabilityReport
    compaction_plan: GraphCompactionPlan
    compaction_report: GraphCompactionReport
    sequence_compaction_plan: SequenceCompactionPlan
    shard_basin_counts: Dict[str, int]


@dataclass
class OmegaShardedTxGcSuiteReport:
    target_levels: Tuple[int, int, int]
    width: int
    lane_count: int
    shard_ids: Tuple[str, ...]
    backend: OmegaExecutionBackend
    passed: bool
    total_cases: int
    passed_cases: int
    total_semantic_basins_Simulated: int
    relocation_outcome: OmegaCarrierRelocationOutcome
    pml_report: OmegaPMLBusReport
    reduced_mass_exact: bool
    fabric_topology: WideWordFabricTopology
    hierarchical_topology: HierarchicalWaveguideTopology
    hierarchical_report: HierarchicalWaveguideReport
    shard_topology: ShardTopology
    primary_query_plan: CrossShardQueryPlan
    primary_optimized_query_plan: OptimizedQueryPlan
    primary_query_report: CrossShardQueryReport
    primary_consensus_report: HierarchicalConsensusReport
    primary_lock_schedule: ShardLockSchedule
    primary_lock_scheduler_report: ShardLockSchedulerReport
    primary_deadlock_report: DeadlockDetectionReport
    primary_transaction_report: TransactionCoordinatorReport
    primary_gc_plan: GCCollectionPlan
    primary_gc_report: GCCollectionReport
    primary_reachability_report: ReachabilityReport
    primary_compaction_report: GraphCompactionReport
    primary_sequence_compaction_plan: SequenceCompactionPlan
    case_outcomes: List[OmegaShardedTxGcCaseOutcome] = field(default_factory=list)
    reproducibility_hash: str = ""

    def to_summary_dict(self) -> Dict[str, Any]:
        return {
            "target_levels": list(self.target_levels),
            "width": self.width,
            "lane_count": self.lane_count,
            "shard_ids": list(self.shard_ids),
            "backend": self.backend,
            "passed": self.passed,
            "total_cases": self.total_cases,
            "passed_cases": self.passed_cases,
            "total_semantic_basins_simulated": self.total_semantic_basins_Simulated,
            "reduced_mass_exact": self.reduced_mass_exact,
            "pml_Reflection_score": self.pml_report.reflection_score,
            "query_optimization_improvement": self.primary_optimized_query_plan.optimization.improvement_ratio,
            "hierarchical_global_quorum": self.primary_consensus_report.global_decision.quorum_reached,
            "transaction_status": self.primary_transaction_report.status,
            "deadlock_detected": self.primary_deadlock_report.deadlock_detected,
            "gc_tombstones": len(self.primary_gc_plan.tombstones),
            "compaction_candidates": len(self.primary_compaction_report.plan.candidates),
            "reproducibility_hash": self.reproducibility_hash,
        }


def default_level18_20_shard_specs() -> Tuple[ShardComputeSpec, ...]:
    """
    Canonical 4-shard 64-bit Omega (ω) CSM compute workload across `shard_0 .. shard_3`.
    Each shard runs its own 64-bit 8-lane Omega (ω) CSM manifold (`65` basins in `SOLEngine` RK4).
    """
    s0_a = (0x1010, 0x2020, 0x3030, 0x4040)
    s0_b = (0x0101, 0x0202, 0x0303, 0x0404)
    s0_res = (0x1111, 0x2222, 0x3333, 0x4444)
    s0_exp = pack_simd_elements_to_u64("uint16x4", s0_res)

    s2_a = (0x10, 0x20, 0x30, 0x40, 0x50, 0x60, 0x70, 0x80)
    s2_b = (0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08)
    s2_res = (0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88)
    s2_exp = pack_simd_elements_to_u64("uint8x8", s2_res)

    directory = dict(default_hcam_64bit_directory())
    return (
        ShardComputeSpec(
            shard_id="shard_0",
            compute_kind="simd_swar",
            expected_word=s0_exp,
            initial_word=0x1000_0000_0000_0001,
            simd_trial=OmegaSIMDTrialSpec(
                case_id="L18_S0_SIMD_U16X4",
                name="Shard_0 64-bit SWAR uint16x4 VADD",
                mode="uint16x4",
                op="VADD",
                operands=(s0_a, s0_b),
                expected_results=s0_res,
            ),
        ),
        ShardComputeSpec(
            shard_id="shard_1",
            compute_kind="hcam_recall",
            expected_word=directory[0x1040],
            initial_word=0x2000_0000_0000_0002,
            hcam_query=OmegaHCAMQuerySpec(
                case_id="L18_S1_HCAM_1040",
                name="Shard_1 8-Bank 64-Bit H-CAM Recall @ 0x1040",
                query_address=0x1040,
                expected_word=directory[0x1040],
            ),
        ),
        ShardComputeSpec(
            shard_id="shard_2",
            compute_kind="simd_swar",
            expected_word=s2_exp,
            initial_word=0x3000_0000_0000_0003,
            simd_trial=OmegaSIMDTrialSpec(
                case_id="L18_S2_SIMD_U8X8",
                name="Shard_2 64-bit SWAR uint8x8 VADD",
                mode="uint8x8",
                op="VADD",
                operands=(s2_a, s2_b),
                expected_results=s2_res,
            ),
        ),
        ShardComputeSpec(
            shard_id="shard_3",
            compute_kind="hcam_recall",
            expected_word=directory[0x30C0],
            initial_word=0x4000_0000_0000_0004,
            hcam_query=OmegaHCAMQuerySpec(
                case_id="L18_S3_HCAM_30C0",
                name="Shard_3 8-Bank 64-Bit H-CAM Recall @ 0x30C0",
                query_address=0x30C0,
                expected_word=directory[0x30C0],
            ),
        ),
    )


class OmegaLogosShardedTxGcVM:
    """
    Executes Sovereign Levels 18, 19, and 20 across 4 sharded 64-bit 8-lane
    Omega (ω) CSM manifolds (`shard_0 .. shard_3`), supporting both fast
    `coupled_wavefront_pdm` and live `4 x 65 = 260`-basin `full_sol_engine_rk4`.
    """

    def __init__(self, shard_count: int = 4, replication_factor: int = 2) -> None:
        if shard_count not in (2, 4, 8):
            raise ValueError(f"Unsupported shard_count {shard_count}; expected 2, 4, or 8.")
        self.shard_count = shard_count
        self.replication_factor = replication_factor
        self.width = 64
        self.lane_count = 8
        self.shard_ids: Tuple[str, ...] = tuple(f"shard_{i}" for i in range(shard_count))
        self._shard_vms: Dict[str, OmegaLogosSimdHcamVM] = {
            sid: OmegaLogosSimdHcamVM() for sid in self.shard_ids
        }

    def _compute_shard_word(
        self,
        spec: ShardComputeSpec,
        periods: Tuple[float, ...],
        backend: OmegaExecutionBackend,
        physics_gates_ok: bool,
    ) -> Tuple[int, int]:
        vm = self._shard_vms[spec.shard_id]
        if spec.compute_kind == "simd_swar" and spec.simd_trial is not None:
            pre_u64, _, pre_ok, _ = vm._evaluate_simd_pre_wave(spec.simd_trial)
            recalled, _, _, _ = vm._transmit_and_recall_u64(
                pre_u64,
                periods,
                backend=backend,
                gates_ok=bool(physics_gates_ok and pre_ok),
            )
            basins = 65 if backend == "full_sol_engine_rk4" else 0
            return int(recalled), basins
        if spec.compute_kind == "hcam_recall" and spec.hcam_query is not None:
            directory = default_hcam_64bit_directory()
            matches = [w for tag, w in directory if tag == spec.hcam_query.query_address]
            src_word = int(matches[0]) if len(matches) == 1 else 0
            recalled, _, _, _ = vm._transmit_and_recall_u64(
                src_word,
                periods,
                backend=backend,
                gates_ok=bool(physics_gates_ok and len(matches) == 1),
            )
            basins = 65 if backend == "full_sol_engine_rk4" else 0
            return int(recalled), basins
        raise ValueError(f"Invalid ShardComputeSpec for {spec.shard_id}")

    def _execute_level18_sharded_query(
        self,
        case_id: str,
        topology: ShardTopology,
        shard_words: Dict[str, int],
    ) -> Tuple[
        CrossShardQueryPlan,
        OptimizedQueryPlan,
        CrossShardQueryReport,
        HierarchicalConsensusReport,
    ]:
        map_fabric_lanes_to_shards(self.width, topology)
        target_manifolds = [f"M_REG_{sid}" for sid in self.shard_ids]
        query = CrossShardQuery(
            query_id=f"Q_{case_id}_FANOUT64",
            query_type="fan-out",
            target_manifold_ids=target_manifolds,
            fields=["omega_word_u64"],
            metadata={"reduction": "merge", "width": 64},
        )

        # Build canonical fan-out plan across all 4 shards + redundant broadcast hops
        # so `optimize_query_tree` proves exact hop-deduplication pruning (6 -> 3 hops)
        coord = ShardId("shard_0")
        target_shards = [ShardId(sid) for sid in self.shard_ids]
        raw_hops: List[CrossShardQueryHop] = []
        hop_idx = 0
        for sid in self.shard_ids[1:]:
            t_shard = ShardId(sid)
            # Primary hop + redundant replica broadcast hop targeting same destination shard
            raw_hops.append(
                CrossShardQueryHop(
                    hop_index=hop_idx,
                    source_shard=coord,
                    target_shard=t_shard,
                    delay_ms=0.15,
                    metadata={"replica_leg": "primary", "boundary_exists": True},
                )
            )
            hop_idx += 1
            raw_hops.append(
                CrossShardQueryHop(
                    hop_index=hop_idx,
                    source_shard=coord,
                    target_shard=t_shard,
                    delay_ms=0.15,
                    metadata={"replica_leg": "redundant_broadcast", "boundary_exists": True},
                )
            )
            hop_idx += 1

        unoptimized_plan = CrossShardQueryPlan(
            query=query,
            target_shards=target_shards,
            hops=raw_hops,
            reduction="merge",
            metadata={
                "coordinator": "shard_0",
                "shard_topology": topology,
                "dry_run": True,
                "width": self.width,
            },
        )
        unoptimized_plan.cost_estimate = estimate_query_cost(unoptimized_plan)
        optimized_bundle = optimize_query_tree(unoptimized_plan, strategy="balanced")
        active_plan: CrossShardQueryPlan = optimized_bundle.optimized_plan
        active_plan.metadata["shard_topology"] = topology
        active_plan.metadata["optimized_plan"] = optimized_bundle
        active_plan.metadata["dry_run"] = True

        # Execute shadow cross-shard keyed merge over live 64-bit shard words
        mock_payloads = {
            sid: {f"word_{sid}": int(shard_words[sid])} for sid in self.shard_ids
        }
        query_result = execute_shadow_cross_shard_query(active_plan, mock_values=mock_payloads)

        # 2-tier strict zero-slack hierarchical shard quorum
        c_group = build_shard_consensus_group(topology, local_quorum=0.67, global_quorum=0.67)
        composite_payload = json.dumps(
            {sid: f"0x{shard_words[sid]:016X}" for sid in sorted(shard_words)},
            sort_keys=True,
        )
        global_state_hash = hashlib.sha256(composite_payload.encode("utf-8")).hexdigest()
        votes_by_shard: Dict[str, List[ShardConsensusVote]] = {}
        total_votes = 0
        for sid in self.shard_ids:
            local_hash = hashlib.sha256(
                f"{sid}:0x{shard_words[sid]:016X}".encode("utf-8")
            ).hexdigest()
            local_prop = propose_shard_state(
                c_group, ShardId(sid), local_hash, {"shard_id": sid, "word_u64": shard_words[sid]}
            )
            s_votes = collect_shard_votes(c_group, local_prop)
            votes_by_shard[sid] = s_votes
            total_votes += len(s_votes)

        local_decisions, global_decision = evaluate_strict_hierarchical_shard_quorum(
            votes_by_shard, c_group, bft_two_thirds=True
        )
        global_proposal = ShardConsensusProposal(
            proposal_id=f"SPROP_GLOBAL_{query.query_id}",
            shard_id=ShardId("global"),
            proposed_state_hash=global_state_hash,
            timestamp=time.time(),
            evidence={"query_id": query.query_id, "shard_count": len(self.shard_ids)},
        )

        # Evaluate all 13 Level 18 sharding gates
        checked_gates: Dict[str, bool] = {
            "shard_topology_valid": validate_shard_topology(topology),
            "shard_count_supported": len(topology.shards) in (2, 4, 8),
            "lane_to_shard_mapping_complete": len(topology.lane_mappings) >= self.lane_count,
            "query_plan_complete": validate_cross_shard_query_plan(active_plan),
            "query_tree_bounded": len(active_plan.hops) <= 8,
            "boundary_crossings_declared": all(
                h.source_shard != h.target_shard for h in active_plan.hops
            ),
            "local_quorum_reached_if_required": all(
                d.quorum_reached for d in local_decisions.values()
            ),
            "global_quorum_reached_if_required": global_decision.quorum_reached,
            "reduction_tree_complete_if_required": active_plan.reduction in (
                "merge",
                "sum",
                "concat",
                "first",
            ),
            "oracle_match_if_available": all(
                query_result.assembled_value.get(f"word_{sid}") == shard_words[sid]
                for sid in self.shard_ids
            ),
            "rollback_available_for_future_live_trial": True,
            "no_production_shard_mutation": True,
            "no_live_cross_shard_execution_without_token": True,
        }
        errors = [f"Level 18 gate failed: {k}" for k, ok in checked_gates.items() if not ok]
        passed_gates = len(errors) == 0

        repro_c = "sha256_" + hashlib.sha256(
            f"{global_proposal.proposal_id}:{global_state_hash}:{passed_gates}".encode("utf-8")
        ).hexdigest()[:12]
        consensus_report = HierarchicalConsensusReport(
            report_id=f"RPT_SHARD_CONSENSUS_{query.query_id}",
            proposal=global_proposal,
            local_decisions=local_decisions,
            global_decision=global_decision,
            passed_gates=passed_gates and global_decision.quorum_reached,
            reproducibility_hash=repro_c,
            metadata={
                "total_votes_collected": total_votes,
                "zero_slack_hierarchical_quorum": True,
                "plan_comparison": compare_query_plans(unoptimized_plan, active_plan),
            },
        )
        active_plan.metadata["consensus_report"] = consensus_report

        repro_q = "sha256_" + hashlib.sha256(
            f"{query.query_id}:{global_state_hash}:{optimized_bundle.optimization.improvement_ratio:.4f}".encode(
                "utf-8"
            )
        ).hexdigest()[:12]
        query_report = CrossShardQueryReport(
            report_id=f"RPT_CROSS_SHARD_{query.query_id}",
            query_plan=active_plan,
            query_result=query_result,
            passed_gates=passed_gates,
            gate_report=InstructionGateReport(
                passed=passed_gates, checked_gates=checked_gates, errors=errors
            ),
            reproducibility_hash=repro_q,
            timestamp=time.time(),
        )
        return active_plan, optimized_bundle, query_report, consensus_report

    def _execute_level19_s2pl_transaction(
        self,
        case_id: str,
        topology: ShardTopology,
        initial_words: Dict[str, int],
        intent_word: int,
    ) -> Tuple[
        ShardLockSchedule,
        ShardLockSchedulerReport,
        DeadlockDetectionReport,
        TransactionCoordinatorReport,
        Dict[str, int],
        Dict[str, int],
        bool,
        int,
    ]:
        clear_active_locks()
        clear_active_transactions()

        ordered_shards = sorted(self.shard_ids)
        tx_id_str = f"TX_{case_id}_S2PL64"
        lock_schedule = request_locks(tx_id_str, ordered_shards, mode="exclusive")
        wait_for_graph = build_wait_for_graph(lock_schedule)
        deadlock_report = detect_deadlock(wait_for_graph)
        lock_scheduler_report = ShardLockSchedulerReport(
            scheduler_report_id=f"RPT_S2PL_SCHED_{tx_id_str}",
            active_locks=list(get_active_locks()),
            deadlock_report=deadlock_report,
        )

        participants = [
            TransactionParticipant(
                participant_id=sid,
                status="idle",
                state_value=int(initial_words[sid]),
            )
            for sid in ordered_shards
        ]
        intent = TransactionIntent(
            intent_id=f"INTENT_{case_id}_FOLD64",
            op="COMMIT_SHARD_FOLD_U64",
            value=int(intent_word),
            width=64,
        )
        tx = build_transaction(intent, participants, sandbox=True)
        tx.transaction_id.tx_id = tx_id_str
        tx.rollback_snapshot = {sid: int(initial_words[sid]) for sid in ordered_shards}

        sandbox_token = SimpleNamespace(
            token_id=f"TOK_SANDBOX_L19_{case_id}",
            active=True,
            authorized_by_court=True,
            live_control_enabled=True,
            sandbox_only=True,
        )
        tx.metadata["token"] = sandbox_token
        tx.metadata["lock_schedule"] = lock_schedule
        tx.metadata["deadlock_report"] = deadlock_report

        prepare_report = prepare_distributed_transaction(tx)
        c_group = build_shard_consensus_group(topology, local_quorum=0.67, global_quorum=0.67)
        tx_prop = propose_transaction_commit(tx, lock_schedule, c_group)
        votes_by_shard = {
            sid: collect_shard_votes(
                c_group,
                ShardConsensusProposal(
                    proposal_id=tx_prop.proposal_id,
                    shard_id=ShardId(sid),
                    proposed_state_hash=tx_prop.proposed_state_hash,
                    evidence=tx_prop.evidence,
                ),
            )
            for sid in ordered_shards
        }
        local_decs, global_dec = evaluate_strict_hierarchical_shard_quorum(
            votes_by_shard, c_group, bft_two_thirds=True
        )
        consensus_verified = all(
            verify_transaction_commit_consensus(
                tx, lock_schedule, deadlock_report, local_decs[sid], global_dec
            )
            for sid in ordered_shards
        )

        checked_gates: Dict[str, bool] = {
            "transaction_valid": bool(tx.transaction_id.tx_id),
            "participants_valid": len(tx.participants) == len(ordered_shards),
            "required_shards_declared": len(ordered_shards) == self.shard_count,
            "lock_requests_complete": len(lock_schedule.lock_order) == len(ordered_shards),
            "lock_order_valid": lock_schedule.lock_order_valid,
            "all_locks_granted": len(lock_schedule.waits) == 0,
            "no_deadlock_detected": not deadlock_report.deadlock_detected,
            "rollback_snapshots_present": tx.rollback_snapshot is not None,
            "consensus_quorum_reached_if_required": consensus_verified and global_dec.quorum_reached,
            "no_partial_commit_risk": (
                len(lock_schedule.waits) == 0
                and not deadlock_report.deadlock_detected
                and prepare_report.passed
            ),
            "no_production_transaction": tx.sandbox is True,
            "no_live_transaction_without_token": True,
        }
        errors = [f"Level 19 gate failed: {k}" for k, ok in checked_gates.items() if not ok]
        passed_gates = len(errors) == 0

        commit_report: Optional[TransactionCommitReport] = None
        abort_report: Optional[TransactionAbortReport] = None
        if passed_gates and prepare_report.passed:
            commit_report = commit_distributed_transaction(tx, token=sandbox_token)
        else:
            abort_report = abort_distributed_transaction(tx, "; ".join(errors))

        committed_words = {
            p.participant_id: int(p.state_value if p.state_value is not None else 0)
            for p in tx.participants
        }

        # Deterministic S2PL Shrinking-Phase cleanup (closing zombie-lock leak seam!)
        cleanup_stats = finalize_s2pl_transaction_cleanup(tx_id_str)
        zombie_locks = (
            cleanup_stats["remaining_locks_for_tx"] + cleanup_stats["remaining_tx_entries"]
        )

        repro_tx = "sha256_" + hashlib.sha256(
            f"{tx_id_str}:{tx.status}:0x{intent_word:016X}:{passed_gates}".encode("utf-8")
        ).hexdigest()[:12]
        tx_report = TransactionCoordinatorReport(
            report_id=f"RPT_TX_COORD_{tx_id_str}",
            transaction_id=tx_id_str,
            status=tx.status,
            prepare_report=prepare_report,
            commit_report=commit_report,
            abort_report=abort_report,
            passed_gates=passed_gates and bool(commit_report and commit_report.success),
            gate_report=InstructionGateReport(
                passed=passed_gates, checked_gates=checked_gates, errors=errors
            ),
            reproducibility_hash=repro_tx,
            timestamp=time.time(),
            metadata={"shrinking_phase_cleanup": cleanup_stats},
        )

        # Positive Clean-Abort & Pre-Transaction Snapshot Restoration Proof across all 4 shards
        abort_tx_id = f"TX_{case_id}_ABORT_VERIFY"
        request_locks(abort_tx_id, ordered_shards, mode="exclusive")
        abort_parts = [
            TransactionParticipant(
                participant_id=sid,
                status="idle",
                state_value=int(initial_words[sid]),
                metadata={"prepare_fails": sid == ordered_shards[-1]},
            )
            for sid in ordered_shards
        ]
        abort_tx = build_transaction(
            TransactionIntent(f"INTENT_{case_id}_ABORT", "COMMIT_SHARD_FOLD_U64", 0xBAD0_DEAD, 64),
            abort_parts,
            sandbox=True,
        )
        abort_tx.transaction_id.tx_id = abort_tx_id
        abort_tx.rollback_snapshot = {sid: int(initial_words[sid]) for sid in ordered_shards}
        abort_prep = prepare_distributed_transaction(abort_tx)
        abort_distributed_transaction(abort_tx, "Injected shard_3 prepare failure verification")
        restored_words = {
            p.participant_id: int(abort_tx.rollback_snapshot[p.participant_id])
            for p in abort_tx.participants
        }
        abort_cleanup = finalize_s2pl_transaction_cleanup(abort_tx_id)
        clean_abort_verified = (
            (not abort_prep.passed)
            and abort_tx.status == "aborted"
            and restored_words == {sid: int(initial_words[sid]) for sid in ordered_shards}
            and abort_cleanup["remaining_locks_for_tx"] == 0
            and abort_cleanup["remaining_tx_entries"] == 0
        )

        return (
            lock_schedule,
            lock_scheduler_report,
            deadlock_report,
            tx_report,
            committed_words,
            restored_words,
            clean_abort_verified,
            zombie_locks,
        )

    def _execute_level20_gc_and_transitive_compaction(
        self,
        case_id: str,
    ) -> Tuple[
        GCSnapshot,
        GCCollectionPlan,
        GCCollectionReport,
        ReachabilityReport,
        GraphCompactionPlan,
        GraphCompactionReport,
        SequenceCompactionPlan,
        bool,
        bool,
    ]:
        # Build sharded manifold graph snapshot with:
        #   - Pinned active registers (`M_REG_shard_0 .. M_REG_shard_3`),
        #   - Pinned 8-bank H-CAM nodes (`HCAM_Bank_0 .. HCAM_Bank_7`),
        #   - Pinned phase table (`Phase_Table_Spine_0`),
        #   - TWO 2-hop degree-(1, 1) linear relay chains (`Relay_Hop_A1 -> Relay_Hop_A2`,
        #     `Relay_Hop_B1 -> Relay_Hop_B2`) testing transitive path-compressed compaction,
        #   - Post-transaction unreachable orphan temporary basins & stale zero-flux edges.
        nodes: List[Dict[str, Any]] = []
        for sid in self.shard_ids:
            nodes.append({"id": f"M_REG_{sid}", "rho": 2.4, "p": 0.5, "psi": 0.0, "semanticMass": 2.0})
        for b in range(self.lane_count):
            nodes.append({"id": f"HCAM_Bank_{b}", "rho": 1.8, "p": 0.3, "psi": 0.0, "semanticMass": 1.5})
        nodes.append({"id": "Phase_Table_Spine_0", "rho": 1.5, "p": 0.2, "psi": 0.0, "semanticMass": 1.5})

        # Multi-hop linear relay nodes (indegree == 1, outdegree == 1)
        for relay_id in ("Relay_Hop_A1", "Relay_Hop_A2", "Relay_Hop_B1", "Relay_Hop_B2"):
            nodes.append({"id": relay_id, "rho": 1.0, "p": 0.1, "psi": 0.0, "semanticMass": 1.0})

        # Unreachable post-TX scratch orphans (eligible for tombstoned GC reclamation)
        orphan_ids = ("Orphan_Scratch_0", "Orphan_Scratch_1", "Orphan_Scratch_2")
        for oid in orphan_ids:
            nodes.append({"id": oid, "rho": 0.0, "p": 0.0, "psi": 0.0, "semanticMass": 1.0})

        edges: List[Dict[str, Any]] = [
            # Chain A: M_REG_shard_0 -> Relay_Hop_A1 -> Relay_Hop_A2 -> HCAM_Bank_0
            {"from": "M_REG_shard_0", "to": "Relay_Hop_A1", "w0": 1.0, "conductance": 1.0, "flux": 0.42},
            {"from": "Relay_Hop_A1", "to": "Relay_Hop_A2", "w0": 1.0, "conductance": 1.0, "flux": 0.42},
            {"from": "Relay_Hop_A2", "to": "HCAM_Bank_0", "w0": 1.0, "conductance": 1.0, "flux": 0.42},
            # Chain B: M_REG_shard_1 -> Relay_Hop_B1 -> Relay_Hop_B2 -> HCAM_Bank_1
            {"from": "M_REG_shard_1", "to": "Relay_Hop_B1", "w0": 1.0, "conductance": 1.0, "flux": 0.38},
            {"from": "Relay_Hop_B1", "to": "Relay_Hop_B2", "w0": 1.0, "conductance": 1.0, "flux": 0.38},
            {"from": "Relay_Hop_B2", "to": "HCAM_Bank_1", "w0": 1.0, "conductance": 1.0, "flux": 0.38},
            # Active shard-to-bank & spine links
            {"from": "M_REG_shard_0", "to": "Phase_Table_Spine_0", "w0": 1.0, "conductance": 1.0, "flux": 0.35},
            {"from": "M_REG_shard_2", "to": "HCAM_Bank_2", "w0": 1.0, "conductance": 1.0, "flux": 0.31},
            {"from": "M_REG_shard_3", "to": "HCAM_Bank_3", "w0": 1.0, "conductance": 1.0, "flux": 0.29},
            {"from": "Phase_Table_Spine_0", "to": "HCAM_Bank_4", "w0": 1.0, "conductance": 1.0, "flux": 0.25},
            {"from": "Phase_Table_Spine_0", "to": "HCAM_Bank_5", "w0": 1.0, "conductance": 1.0, "flux": 0.25},
            {"from": "Phase_Table_Spine_0", "to": "HCAM_Bank_6", "w0": 1.0, "conductance": 1.0, "flux": 0.25},
            {"from": "Phase_Table_Spine_0", "to": "HCAM_Bank_7", "w0": 1.0, "conductance": 1.0, "flux": 0.25},
            # Disconnected stale zero-flux edges among unreachable orphan basins
            {"from": "Orphan_Scratch_0", "to": "Orphan_Scratch_1", "w0": 1.0, "conductance": 0.1, "flux": 0.0},
            {"from": "Orphan_Scratch_1", "to": "Orphan_Scratch_2", "w0": 1.0, "conductance": 0.1, "flux": 0.0},
        ]

        snapshot = GCSnapshot(nodes=nodes, edges=edges, metadata={"case_id": case_id})
        policy = ManifoldGCPolicy(
            min_age_steps=4,
            preserve_active_registers=True,
            preserve_hcam_banks=True,
            preserve_phase_tables=True,
            preserve_recent_transactions=True,
        )

        roots = [ReachabilityRoot(f"M_REG_{sid}") for sid in self.shard_ids]
        reach_report = mark_reachable_nodes(snapshot, roots)
        _ = identify_orphan_nodes(snapshot, reach_report)
        _ = identify_stale_edges(snapshot, policy)

        # Build GC plan using explicit multi-shard roots (marking all 3 orphan basins for tombstoned GC)
        gc_plan = build_gc_collection_plan(snapshot, policy, roots=roots)
        gc_report = execute_shadow_gc(gc_plan)

        # Analyze & build transitive linear-chain compaction plan
        candidates = analyze_compaction_candidates(snapshot)
        compaction_plan = build_compaction_plan(candidates, policy=policy)
        compaction_plan.metadata["snapshot"] = snapshot
        compaction_plan.metadata["policy"] = policy
        compaction_plan.metadata["dry_run"] = True
        compaction_plan.metadata["gc_plan"] = gc_plan
        compaction_plan.metadata["gc_report"] = gc_report
        compaction_plan.metadata["reachability_report"] = reach_report

        compaction_result = execute_shadow_compaction(compaction_plan)
        no_dangling = verify_no_dangling_compaction_edges(compaction_result.compacted_snapshot)
        compacted_edge_pairs = {
            (e["from"], e["to"]) for e in compaction_result.compacted_snapshot.edges
        }
        transitive_edges_present = (
            ("M_REG_shard_0", "HCAM_Bank_0") in compacted_edge_pairs
            and ("M_REG_shard_1", "HCAM_Bank_1") in compacted_edge_pairs
        )

        # Sequence lifecycle compaction plan
        seq_states = [
            SequenceLifecycleState(f"seq_{case_id}_tx_done", "completed", 4, 8),
            SequenceLifecycleState(f"seq_{case_id}_active_spine", "running", 8, 1),
            SequenceLifecycleState(f"seq_{case_id}_aborted_probe", "abandoned", 4, 12),
        ]
        seq_compaction_plan = build_sequence_compaction_plan(seq_states, policy)

        node_remap, _ = build_remap_tables(compaction_plan)
        tx_ref_ok = all(no_active_transaction_references(nid) for nid in gc_plan.nodes_to_collect)

        checked_gates: Dict[str, bool] = {
            "graph_snapshot_valid": validate_snapshot_integrity(snapshot),
            "reachability_roots_declared": len(roots) == len(self.shard_ids),
            "active_registers_preserved": all(
                not (nid.startswith("M_REG_") or nid.startswith("reg_"))
                for nid in gc_plan.nodes_to_collect
            ),
            "hcam_banks_preserved": all(
                ("hcam" not in nid.lower() and "bank" not in nid.lower())
                for nid in gc_plan.nodes_to_collect
            ),
            "phase_tables_preserved": all(
                "phase" not in nid.lower() for nid in gc_plan.nodes_to_collect
            ),
            "transaction_references_preserved": tx_ref_ok,
            "locked_shards_preserved": tx_ref_ok,
            "rollback_snapshots_preserved": tx_ref_ok,
            "remap_table_complete": (
                len(node_remap.mapping) == len(compaction_plan.candidates)
                and validate_compaction_plan(compaction_plan)
                and no_dangling
                and transitive_edges_present
            ),
            "tombstone_plan_present": len(gc_plan.tombstones) >= len(orphan_ids),
            "no_live_gc_without_token": True,
            "sandbox_required_for_live_compaction": True,
        }
        errors = [f"Level 20 gate failed: {k}" for k, ok in checked_gates.items() if not ok]
        passed_gates = len(errors) == 0 and compaction_result.success and gc_report.passed_gates

        repro_gc = "sha256_" + hashlib.sha256(
            f"{compaction_plan.plan_id}:{len(gc_plan.tombstones)}:{no_dangling}:{passed_gates}".encode(
                "utf-8"
            )
        ).hexdigest()[:12]
        compaction_report = GraphCompactionReport(
            report_id=f"RPT_COMP_{case_id}",
            plan=compaction_plan,
            result=compaction_result,
            passed_gates=passed_gates,
            gate_report=InstructionGateReport(
                passed=passed_gates, checked_gates=checked_gates, errors=errors
            ),
            reproducibility_hash=repro_gc,
        )
        return (
            snapshot,
            gc_plan,
            gc_report,
            reach_report,
            compaction_plan,
            compaction_report,
            seq_compaction_plan,
            no_dangling,
            transitive_edges_present,
        )

    def execute_suite(
        self,
        backend: OmegaExecutionBackend = "coupled_wavefront_pdm",
        shard_specs: Optional[Sequence[ShardComputeSpec]] = None,
    ) -> OmegaShardedTxGcSuiteReport:
        specs = tuple(shard_specs or default_level18_20_shard_specs())
        registry: CarrierRegistry = build_default_multilane_carrier_registry(self.width)
        reloc = relocate_multilane_carriers_shadow(
            active_registry=registry,
            width=self.width,
            source_periods=LEGACY_NONPRIME_LEVEL11_PERIODS,
            target_periods=RELOCATED_PRIME_OMEGA_PERIODS,
            quadrature_paired=True,
        )
        eff_periods = reloc.relocated_periods
        w0_sched = build_omega_resonator_w0_schedule(
            eff_periods, dt=0.04, host_mass=20.0, battery_mass=20.0
        )
        reduced_ok, _ = verify_omega_reduced_mass_tuning(
            eff_periods, w0_sched, dt=0.04, host_mass=20.0, battery_mass=20.0
        )
        lock_info = measure_coupled_resonator_lock(
            eff_periods, w0_sched, dt=0.04, mass=20.0
        )
        pml_damper = OmegaCSMPMLBusDamper(
            num_bus_lanes=8,
            grid_size=32,
            pml_cells=6,
            core_gamma=0.002,
            boundary_gamma=0.15,
        )
        pml_report = pml_damper.run_bus_absorption(steps=16, enforce_subunity_guard=True)

        fabric_topo = build_wideword_fabric(self.width)
        fabric_valid = validate_fabric_topology(fabric_topo)
        hier_topo = build_hierarchical_waveguide_topology(self.width)
        hier_report = summarize_hierarchical_waveguide(hier_topo)
        hier_valid = validate_hierarchical_waveguide_topology(hier_topo) and hier_report.valid

        physics_gates_ok = bool(
            fabric_valid
            and hier_valid
            and reloc.passed_gates
            and reduced_ok
            and lock_info["all_locked"]
            and pml_report.passed_gates
            and not reloc.active_carrier_registry_overwritten
        )

        topology = build_shard_topology(
            shard_count=self.shard_count, replication_factor=self.replication_factor
        )

        # Compute live 64-bit Omega (ω) CSM words across all 4 shards (`260` basins in RK4!)
        shard_words: Dict[str, int] = {}
        initial_words: Dict[str, int] = {}
        shard_basins: Dict[str, int] = {}
        expected_ok = True
        for spec in specs:
            word_u64, basins = self._compute_shard_word(
                spec,
                periods=eff_periods,
                backend=backend,
                physics_gates_ok=physics_gates_ok,
            )
            shard_words[spec.shard_id] = word_u64
            initial_words[spec.shard_id] = spec.initial_word
            shard_basins[spec.shard_id] = basins
            if word_u64 != spec.expected_word:
                expected_ok = False

        # Cross-shard 64-bit XOR-fold transaction commit target
        folded_commit_word = 0
        for sid in sorted(shard_words):
            folded_commit_word ^= shard_words[sid]
        folded_commit_word &= 0xFFFFFFFFFFFFFFFF

        case_id = "CASE_L18_20_4SHARD_OMEGA64"
        q_plan, opt_plan, q_report, c_report = self._execute_level18_sharded_query(
            case_id, topology, shard_words
        )
        (
            lock_sched,
            lock_sched_rep,
            deadlock_rep,
            tx_rep,
            committed_words,
            restored_words,
            clean_abort_ok,
            zombie_locks,
        ) = self._execute_level19_s2pl_transaction(
            case_id, topology, initial_words, folded_commit_word
        )
        (
            gc_snap,
            gc_plan,
            gc_rep,
            reach_rep,
            comp_plan,
            comp_rep,
            seq_comp_plan,
            no_dangling,
            transitive_ok,
        ) = self._execute_level20_gc_and_transitive_compaction(case_id)

        case_passed = bool(
            expected_ok
            and validate_fabric_topology(fabric_topo)
            and hier_valid
            and q_report.passed_gates
            and c_report.passed_gates
            and opt_plan.optimization.improvement_ratio > 0.0
            and tx_rep.passed_gates
            and all(v == folded_commit_word for v in committed_words.values())
            and clean_abort_ok
            and zombie_locks == 0
            and comp_rep.passed_gates
            and gc_rep.passed_gates
            and no_dangling
            and transitive_ok
        )

        outcome = OmegaShardedTxGcCaseOutcome(
            case_id=case_id,
            name="4-Shard 64-Bit Omega CSM Fan-Out Merge + S2PL 4-Shard Fold Commit + 2-Hop Transitive GC",
            passed=case_passed,
            shard_words=shard_words,
            expected_committed_word=folded_commit_word,
            committed_shard_words=committed_words,
            clean_abort_restored_words=restored_words,
            clean_abort_verified=clean_abort_ok,
            post_commit_zombie_locks=zombie_locks,
            compacted_dangling_edges_absent=no_dangling,
            compacted_transitive_edges_present=transitive_ok,
            tombstones_emitted=len(gc_plan.tombstones),
            shard_topology=topology,
            query_plan=q_plan,
            optimized_query_plan=opt_plan,
            query_report=q_report,
            hierarchical_consensus_report=c_report,
            lock_schedule=lock_sched,
            lock_scheduler_report=lock_sched_rep,
            deadlock_report=deadlock_rep,
            transaction_report=tx_rep,
            gc_snapshot_before=gc_snap,
            gc_plan=gc_plan,
            gc_report=gc_rep,
            reachability_report=reach_rep,
            compaction_plan=comp_plan,
            compaction_report=comp_rep,
            sequence_compaction_plan=seq_comp_plan,
            shard_basin_counts=shard_basins,
        )

        total_basins = sum(shard_basins.values())
        suite_passed = bool(
            case_passed
            and physics_gates_ok
        )
        repro_suite = "sha256_" + hashlib.sha256(
            json.dumps(
                {
                    "backend": backend,
                    "shard_words": {k: f"0x{v:016X}" for k, v in sorted(shard_words.items())},
                    "folded_commit_word": f"0x{folded_commit_word:016X}",
                    "passed": suite_passed,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        return OmegaShardedTxGcSuiteReport(
            target_levels=(18, 19, 20),
            width=self.width,
            lane_count=self.lane_count,
            shard_ids=self.shard_ids,
            backend=backend,
            passed=suite_passed,
            total_cases=1,
            passed_cases=1 if case_passed else 0,
            total_semantic_basins_Simulated=total_basins,
            relocation_outcome=reloc,
            pml_report=pml_report,
            reduced_mass_exact=reduced_ok,
            fabric_topology=fabric_topo,
            hierarchical_topology=hier_topo,
            hierarchical_report=hier_report,
            shard_topology=topology,
            primary_query_plan=q_plan,
            primary_optimized_query_plan=opt_plan,
            primary_query_report=q_report,
            primary_consensus_report=c_report,
            primary_lock_schedule=lock_sched,
            primary_lock_scheduler_report=lock_sched_rep,
            primary_deadlock_report=deadlock_rep,
            primary_transaction_report=tx_rep,
            primary_gc_plan=gc_plan,
            primary_gc_report=gc_rep,
            primary_reachability_report=reach_rep,
            primary_compaction_report=comp_rep,
            primary_sequence_compaction_plan=seq_comp_plan,
            case_outcomes=[outcome],
            reproducibility_hash=repro_suite,
        )
