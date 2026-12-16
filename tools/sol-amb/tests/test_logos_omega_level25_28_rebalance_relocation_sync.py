#!/usr/bin/env python3
"""
End-to-End Verification Suite: Levels 25–28 Distributed Shard & Manifold Rebalancing,
Token-Gated Sandbox Live Relocation & PDM Stability Loop, Multi-Manifold Epoch/Lock/Wavefront
Synchronization & 2-Tier Transactional Geodesic Propagation Omega (ω) CSM Architecture
(`tools/sol-amb/tests/test_logos_omega_level25_28_rebalance_relocation_sync.py`)
=============================================================================================
Verifies:
  1. Lean 4.36.0 `AMB.SOL.RebalanceRelocationSync` zero-custom-axiom theorems (13 theorems &
     Lakatosian refutations across Level 25 quadratic congestion variance & core-domain totality,
     Level 26 court-token sandbox PDM gate & exact in-place pre-snapshot rollback, Level 27
     epoch barrier completeness, cross-manifold Wait-For Graph deadlock exclusion & contractive
     phase-nudge alignment, and Level 28 2-tier quorum intersection & uniform-hash wavefront
     checkpoint commits) + live `lakatos_check_waveguide_physics` probes,
  2. All 4 hardened `sol-core` formal seams (`compute_load_aware_placement_cost` &
     `verify_placement_domain_totality`, in-place `rollback_sandbox_relocation` &
     `verify_relocation_rollback_exactness`, `detect_wait_for_graph_cycle` &
     `compute_post_adjustment_phase_skew`, and `verify_exact_two_tier_quorum` &
     `verify_wavefront_checkpoint_hash_consensus`),
  3. Incremental `Level 10 -> 11 -> ... -> 24 -> 25 -> 26 -> 27 -> 28` Sovereign Runtime ladder,
     septuple Lean 4.36.0 PCC gating, ALL 24 Sovereign Rangers (`48/48` composite gates + 33
     specialized `PromotionCourt` reviews) -> `PromotionCourt`, multi-cycle shadow burn-in,
     and 6-way adversarial fault injection + automatic rollback audit,
  4. Live `4 x 65 = 260`-basin 4-Manifold `SOLEngine` RK4 rebalance, sandbox relocation,
     multi-manifold synchronization, and 2-tier geodesic transaction commit + sacred SHA-256
     immutability verification.
"""

from __future__ import annotations

import copy
import sys
import time
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_RSI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_amb.contracts import ComputableGuardContract, SymbolicConjectureCapsule
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel25To28Bridge
from sol_amb.realizer_dsl import WaveguidePhysicsSpec, lakatos_check_waveguide_physics
from sol_geodesic_propagation_update import GeodesicPropagationIntent
from sol_global_lock_boundary import (
    CrossManifoldLockIntent,
    collect_manifold_lock_boundaries,
    detect_cross_manifold_deadlock,
    detect_wait_for_graph_cycle,
    plan_global_lock_boundary,
)
from sol_live_relocation import (
    LiveRelocationToken,
    verify_relocation_rollback_exactness,
)
from sol_logos_level25_28_rebalance_relocation_sync_omega_csm import (
    OmegaLogosRebalanceRelocationSyncVM,
)
from sol_manifold_placement import (
    PlacementMap,
    compute_load_aware_placement_cost,
    verify_placement_domain_totality,
)
from sol_multimanifold_coordinator import build_coordination_group
from sol_multimanifold_transaction_consensus import (
    MultiManifoldTransactionIntent,
    TransactionConsensusVote,
    build_transaction_consensus_epoch,
    verify_exact_two_tier_quorum,
)
from sol_relocation_trial import (
    RelocationTrialPolicy,
    build_relocation_trial,
    run_sandbox_live_relocation_trial,
)
from sol_shard_rebalancer import RebalancePlan, RebalancePolicy
from sol_transaction_wavefront_epoch import (
    WavefrontPropagationCheckpoint,
    commit_shadow_wavefront_transaction,
    evaluate_wavefront_commit_barrier,
    register_wavefront_checkpoint,
    start_wavefront_transaction_epoch,
    verify_wavefront_checkpoint_hash_consensus,
)
from sol_wavefront_alignment_coordinator import (
    capture_cross_manifold_wavefront_state,
    compute_post_adjustment_phase_skew,
    plan_wavefront_alignment_adjustment,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_rebalance_relocation_sync_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for thm in (
        "AMB.SOL.RebalanceRelocationSync.sol_omega_rebalance_overload_to_underload_strictly_reduces_variance",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_placement_move_preserves_valid_core_domain",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_cardinality_only_cost_blind_to_overload_witness",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_sandbox_token_and_pdm_gate_soundness",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_relocation_abort_restores_exact_pre_snapshot",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_unwritten_rollback_mutated_plan_leak_witness",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_epoch_barrier_prevents_unregistered_proceed",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_global_lock_rank_excludes_cross_manifold_wait_cycle",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_cross_manifold_single_shard_deadlock_witness",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_clamped_half_nudge_strictly_contracts_skew",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_two_tier_quorum_intersection_and_no_split_commit",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_wavefront_checkpoint_uniform_hash_commit_sound",
        "AMB.SOL.RebalanceRelocationSync.sol_omega_divergent_checkpoint_hash_split_state_witness",
    ):
        ranger.register_theorem_binding(thm, "audit_rebalance_reloc_sync", "sha_rrs")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="LEVEL25_28_REBALANCE_RELOCATION_SYNC_OMEGA_CSM",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract(
                "g_l28", "Levels 25-28 Rebalance Relocation Sync audit", 1, "l28_v1"
            ),
            lean_theorem_full_name=thm,
            target_pass_id="audit_rebalance_reloc_sync",
            target_transform_sha256="sha_rrs",
            ast_interface_bits=24,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed for {thm}: {rec.rejection_reason}"
        assert set(rec.axioms_used).issubset(allowed_axioms)

    # All 3 Lakatosian probes catch non-sandbox token, 2-manifold lock cycle, and split-hash checkpoints
    err_tok = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_sandbox_tok",
            description="Non-sandbox relocation token",
            law_family="rebalance_relocation_multimanifold_sync_scaling",
            lean_proof_tactics="rfl",
            require_sandbox_token_and_pdm_relocation_guard=False,
        )
    )
    assert err_tok is not None and "sandbox_scope=False" in err_tok["reason"]

    err_cyc = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_2cycle",
            description="2-manifold single-shard lock cycle",
            law_family="rebalance_relocation_multimanifold_sync_scaling",
            lean_proof_tactics="rfl",
            enforce_cross_manifold_wait_for_acyclic_locks=False,
        )
    )
    assert err_cyc is not None and "Wait-For Graph cycle" in err_cyc["reason"]

    err_hash = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_split_hash",
            description="Divergent checkpoint state_hash commit",
            law_family="rebalance_relocation_multimanifold_sync_scaling",
            lean_proof_tactics="rfl",
            require_two_tier_quorum_and_uniform_checkpoint_hash=False,
        )
    )
    assert err_hash is not None and "sha256_A != sha256_B" in err_hash["reason"]


def test_four_hardened_sol_core_seams_level25_to_28() -> None:
    # Seam 1 (Level 25): Load-aware placement cost & valid core-domain totality
    valid_cores = ["core_0", "core_1", "core_2", "core_3"]
    pm_before = PlacementMap(
        "PM_BEFORE",
        {"manifold_0": "core_0", "manifold_1": "core_0"},
        {"shard_0": "core_0", "shard_1": "core_1"},
    )
    pm_after = PlacementMap(
        "PM_AFTER",
        {"manifold_0": "core_1", "manifold_1": "core_0"},
        {"shard_0": "core_0", "shard_1": "core_1"},
    )
    pm_orphan = PlacementMap("PM_ORPHAN", {"manifold_0": "core_99"}, {"shard_0": "core_0"})
    assert verify_placement_domain_totality(pm_after, valid_cores) is True
    assert verify_placement_domain_totality(pm_orphan, valid_cores) is False

    base_loads = {"core_0": 4.0, "core_1": 0.5, "core_2": 1.0, "core_3": 1.0}
    c_before = compute_load_aware_placement_cost(
        pm_before, base_loads, boundary_pairs=[("manifold_0", "shard_1")]
    ).estimated_cost
    c_after = compute_load_aware_placement_cost(
        pm_after, base_loads, boundary_pairs=[("manifold_0", "shard_1")]
    ).estimated_cost
    assert c_after < c_before and (c_before - c_after) >= 0.40

    # Seam 2 (Level 26): In-place `plan.placement_map` restoration on PDM drift abort
    pm_init = PlacementMap("PM_SANDBOX_SEAM2", {"manifold_0": "core_0"}, {"shard_0": "core_0"})
    plan_drift = RebalancePlan(
        plan_id="PLAN_SEAM2_DRIFT",
        candidates=[],
        policy=RebalancePolicy(),
        topology_reference=None,
        core_group_reference=None,
        metadata={
            "placement_map": copy.deepcopy(pm_init),
            "rebalance_report_accepted": True,
            "rollback_snapshots_present": True,
            "drift_breach": True,
        },
    )
    plan_drift.placement_map = plan_drift.metadata["placement_map"]
    tok_sb = LiveRelocationToken(
        token_id="TOK_SEAM2",
        court_authorization_id="AUTH_SEAM2",
        sandbox_scope=True,
        source_id="core_0",
        target_id="core_1",
        expiration=time.time() + 120.0,
        max_relocation_steps=3,
        rollback_required=True,
        ranger_observer_id="Relocation Ranger",
    )
    trial_st = build_relocation_trial(plan_drift, RelocationTrialPolicy())
    trial_rep = run_sandbox_live_relocation_trial(trial_st, tok_sb)
    assert trial_rep.passed_gates is False
    assert trial_rep.decision.decision == "rollback"
    assert plan_drift.placement_map.manifold_to_core["manifold_0"] == "core_0"
    assert verify_relocation_rollback_exactness(trial_st.snapshot, plan_drift.placement_map) is True

    # Seam 3 (Level 27): Cross-manifold 2-actor single-shard Wait-For cycle & contractive phase nudge
    assert detect_wait_for_graph_cycle([("T0", "T1"), ("T1", "T0")]) is True
    assert detect_wait_for_graph_cycle([("T0", "T1"), ("T1", "T2")]) is False
    glb = collect_manifold_lock_boundaries(
        [
            {"manifold_id": "manifold_0", "lock_ordering": ["shard_0"]},
            {"manifold_id": "manifold_1", "lock_ordering": ["shard_0"]},
        ]
    )
    cyc_plan = plan_global_lock_boundary(
        CrossManifoldLockIntent("L_SEAM3", {"manifold_0": ["shard_0"], "manifold_1": ["shard_0"]}),
        glb,
    )
    cyc_plan.metadata["actor_lock_requests"] = [
        {"actor": "T0", "holds": [("manifold_0", "shard_0")], "requests": [("manifold_1", "shard_0")]},
        {"actor": "T1", "holds": [("manifold_1", "shard_0")], "requests": [("manifold_0", "shard_0")]},
    ]
    assert detect_cross_manifold_deadlock(cyc_plan) is True

    obs = capture_cross_manifold_wavefront_state(
        [
            {"manifold_id": "manifold_0", "phase_skew": 0.04},
            {"manifold_id": "manifold_1", "phase_skew": 0.015},
        ]
    )
    w_plan = plan_wavefront_alignment_adjustment(obs, policy=None)
    skew_audit = compute_post_adjustment_phase_skew(w_plan)
    assert skew_audit["strictly_contracted"] is True
    assert skew_audit["after_max_skew"] == 0.02 < skew_audit["before_max_skew"]

    # Seam 4 (Level 28): Exact rational 2-tier quorum (zero `-0.02` slack) & uniform checkpoint hash
    grp3 = build_coordination_group(
        [{"manifold_id": "manifold_0"}, {"manifold_id": "manifold_1"}, {"manifold_id": "manifold_2"}],
        ["core_0", "core_1", "core_2"],
    )
    tx3 = MultiManifoldTransactionIntent("TX_SEAM4", ["manifold_0", "manifold_1", "manifold_2"])
    ep3 = build_transaction_consensus_epoch(tx3, grp3)
    votes_3_of_3 = [
        TransactionConsensusVote("manifold_0", "V0", "approve", weight=1.0),
        TransactionConsensusVote("manifold_1", "V1", "approve", weight=1.0),
        TransactionConsensusVote("manifold_2", "V2", "approve", weight=1.0),
    ]
    votes_1_veto = [
        TransactionConsensusVote("manifold_0", "V0", "approve", weight=1.0),
        TransactionConsensusVote("manifold_1", "V1", "approve", weight=1.0),
        TransactionConsensusVote("manifold_2", "V2", "reject", weight=1.0),
    ]
    assert verify_exact_two_tier_quorum(ep3, votes_3_of_3) is True
    assert verify_exact_two_tier_quorum(ep3, votes_1_veto) is False

    w_ep = start_wavefront_transaction_epoch(
        tx3, GeodesicPropagationIntent("GP_SEAM4", "manifold_0", "manifold_2", ["shard_0"])
    )
    register_wavefront_checkpoint(w_ep, WavefrontPropagationCheckpoint("C0", "manifold_0", True, "h_same"))
    register_wavefront_checkpoint(w_ep, WavefrontPropagationCheckpoint("C1", "manifold_1", True, "h_same"))
    register_wavefront_checkpoint(w_ep, WavefrontPropagationCheckpoint("C2", "manifold_2", True, "h_diff"))
    assert evaluate_wavefront_commit_barrier(w_ep) is False
    assert verify_wavefront_checkpoint_hash_consensus(w_ep) is False
    assert commit_shadow_wavefront_transaction(w_ep).passed_gates is False


def test_sovereign_ladder_level10_to_28_all_24_rangers_33_court_reviews_burnin_and_6_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaLevel25To28Bridge(synthesis_mode="auto")
    rep = bridge.run(
        runtime_mode="sandbox",
        include_full_sol_engine=False,
        burnin_cycles=3,
        run_fault_audit=True,
    )

    assert rep.rc2_capability_valid is True
    assert rep.omega_pcc_certificate.kernel_approved is True
    assert rep.multilane_pcc_certificate.kernel_approved is True
    assert rep.simd_hcam_pcc_certificate.kernel_approved is True
    assert rep.entangled_atomic_pcc_certificate.kernel_approved is True
    assert rep.sharded_tx_gc_pcc_certificate.kernel_approved is True
    assert rep.wavefront_tensor_pipeline_pcc_certificate.kernel_approved is True
    assert rep.rebalance_reloc_sync_pcc_certificate.kernel_approved is True

    assert [
        rep.level11_runtime_result.final_level,
        rep.level12_runtime_result.final_level,
        rep.level13_runtime_result.final_level,
        rep.level14_runtime_result.final_level,
        rep.level15_runtime_result.final_level,
        rep.level16_runtime_result.final_level,
        rep.level17_runtime_result.final_level,
        rep.level18_runtime_result.final_level,
        rep.level19_runtime_result.final_level,
        rep.level20_runtime_result.final_level,
        rep.level21_runtime_result.final_level,
        rep.level22_runtime_result.final_level,
        rep.level23_runtime_result.final_level,
        rep.level24_runtime_result.final_level,
        rep.level25_runtime_result.final_level,
        rep.level26_runtime_result.final_level,
        rep.level27_runtime_result.final_level,
        rep.level28_runtime_result.final_level,
    ] == list(range(11, 29))
    assert rep.final_sovereign_level == 28

    # ALL 24 Sovereign Rangers patrolled and approved by PromotionCourt + 33 specialized Court reviews!
    assert len(rep.ranger_actors) == 24
    assert set(rep.ranger_actors) == {
        "Atomic Commit Ranger",
        "Atomic Consensus Ranger",
        "Boundary Ranger",
        "Carry Ranger",
        "Consensus Ranger",
        "Entanglement Ranger",
        "Fabric Ranger",
        "GC Ranger",
        "HCAM Ranger",
        "Manifold Sync Ranger",
        "Optimization Ranger",
        "PDM Ranger",
        "Phase Ranger",
        "Pipeline Ranger",
        "Rebalancer Ranger",
        "Relocation Ranger",
        "SIMD Ranger",
        "Shard Ranger",
        "Sovereign Runtime Ranger",
        "Tensor Ranger",
        "Transaction Propagation Ranger",
        "Transaction Ranger",
        "Wavefront Ranger",
        "Waveguide Arithmetic Ranger",
    }
    assert rep.waveguide_arithmetic_20_gates_all_passed is True
    assert rep.atomic_consensus_28_gates_all_passed is True
    assert rep.hcam_all_packets_ready is True
    assert rep.simd_all_packets_ready is True
    assert rep.entanglement_all_packets_ready is True
    assert rep.consensus_all_packets_ready is True
    assert rep.atomic_commit_all_packets_ready is True
    assert rep.shard_all_packets_ready is True
    assert rep.transaction_all_packets_ready is True
    assert rep.gc_all_packets_ready is True
    assert rep.wavefront_all_packets_ready is True
    assert rep.tensor_all_packets_ready is True
    assert rep.pipeline_all_packets_ready is True
    assert rep.optimization_all_packets_ready is True
    assert rep.rebalancer_all_packets_ready is True
    assert rep.relocation_all_packets_ready is True
    assert rep.manifold_sync_all_packets_ready is True
    assert rep.transaction_propagation_all_packets_ready is True
    assert rep.court_specialized_reviews_all_passed is True
    assert rep.promotion_court_approved is True
    assert rep.runtime_ledger_report.passed_validation is True

    entry_types = {e.entry_type for e in rep.runtime_ledger_report.entries}
    assert "omega_csm_level25_28_rebalance_relocation_sync_execution" in entry_types

    assert rep.burnin_report is not None and rep.burnin_report.passed_audit is True
    assert rep.burnin_carrier_registry_stable is True
    assert rep.burnin_active_tables_untouched is True

    assert len(rep.fault_audit_cases) == 6
    assert rep.all_fault_audits_passed is True
    for fc in rep.fault_audit_cases:
        assert fc.blocked_or_quarantined is True, fc.fault_id
        assert fc.rollback_verified is True, fc.fault_id
        assert fc.active_registry_untouched is True, fc.fault_id


def test_live_260_basin_4_manifold_full_sol_engine_rk4_rebalance_relocation_sync_and_geodesic_tx() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    vm = OmegaLogosRebalanceRelocationSyncVM(backend="full_sol_engine_rk4", manifold_count=4)

    rep_rk4 = vm.execute_rebalance_relocation_sync_suite()
    assert rep_rk4.all_assertions_passed is True
    assert rep_rk4.total_semantic_basins == 260
    assert rep_rk4.placement_domain_total is True
    assert rep_rk4.rebalance_report.before_cost > rep_rk4.rebalance_report.after_cost
    assert rep_rk4.relocation_trial_report.passed_gates is True
    assert rep_rk4.pdm_stability_report.is_stable is True
    assert rep_rk4.drift_abort_rollback_exact is True
    assert rep_rk4.cross_manifold_two_cycle_caught is True
    assert rep_rk4.post_nudge_skew_audit["strictly_contracted"] is True
    assert rep_rk4.coordination_report.passed_gates is True
    assert rep_rk4.exact_two_tier_quorum_ok is True
    assert rep_rk4.uniform_checkpoint_hash_ok is True
    assert rep_rk4.split_hash_probe_rejected is True
    assert rep_rk4.wavefront_transaction_report.passed_gates is True

    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    assert sacred_before == sacred_after
