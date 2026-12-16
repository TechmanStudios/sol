#!/usr/bin/env python3
"""
End-to-End Verification Suite: Levels 18–20 Multi-Shard Partitioning, S2PL Deadlock-Free
Distributed Transaction Coordination & Safe Root-Reachability Transitive Manifold GC
(`tools/sol-amb/tests/test_logos_omega_level18_20_sharded_tx_gc.py`)
========================================================================================
Verifies:
  1. Lean 4.36.0 `AMB.SOL.ShardedTxGC` zero-custom-axiom theorems (11 theorems &
     Lakatosian refutations for 2-tier hierarchical shard quorum intersection, idempotent
     vs. non-idempotent query-hop deduplication, S2PL lock compatibility & deadlock freedom,
     shrinking-phase zombie-lock release, root-reachability safe orphan GC, and transitive
     path-compressed multi-hop graph compaction) + live `lakatos_check_waveguide_physics`,
  2. Multi-hop linear-chain transitive graph compaction fix (`A -> B -> C -> D -> ('A','D')`
     with zero dangling edges), zero-slack 2-tier hierarchical shard quorum, and deterministic
     S2PL post-commit shrinking-phase cleanup (`finalize_s2pl_transaction_cleanup`),
  3. Incremental `Level 10 -> 11 -> 12 -> 13 -> 14 -> 15 -> 16 -> 17 -> 18 -> 19 -> 20`
     Sovereign Runtime ladder, quintuple Lean 4.36.0 PCC gating, ALL 16 Sovereign Rangers
     (`48/48` composite gates + 8 specialized `PromotionCourt` reviews) -> `PromotionCourt`,
     multi-cycle shadow burn-in, and 6-way adversarial fault-injection + rollback audit,
  4. Live `4 x 65 = 260`-basin 4-Shard `SOLEngine` RK4 sharded fan-out query optimization,
     S2PL 4-shard fold transaction commit, and transitive manifold GC + sacred SHA-256 checks.
"""

from __future__ import annotations

import sys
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
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel18To20Bridge
from sol_amb.realizer_dsl import WaveguidePhysicsSpec, lakatos_check_waveguide_physics
from sol_graph_compaction import (
    analyze_compaction_candidates,
    build_compaction_plan,
    execute_shadow_compaction,
    resolve_transitive_node_remap,
)
from sol_graph_kernel import GCSnapshot
from sol_logos_level18_20_sharded_tx_gc_omega_csm import (
    OmegaLogosShardedTxGcVM,
    evaluate_strict_hierarchical_shard_quorum,
    finalize_s2pl_transaction_cleanup,
    verify_no_dangling_compaction_edges,
)
from sol_shard_consensus import ShardConsensusVote, build_shard_consensus_group
from sol_shard_lock_scheduler import clear_active_locks, get_active_locks, request_locks
from sol_shard_topology import build_shard_topology
from sol_transaction_coordinator import (
    TransactionIntent,
    TransactionParticipant,
    build_transaction,
    clear_active_transactions,
    get_active_transactions,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_sharded_s2pl_transitive_gc_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for thm in (
        "AMB.SOL.ShardedTxGC.sol_omega_hierarchical_shard_quorum_intersection",
        "AMB.SOL.ShardedTxGC.sol_omega_hierarchical_submajority_shard_split_witness",
        "AMB.SOL.ShardedTxGC.sol_omega_idempotent_merge_dedup_sound",
        "AMB.SOL.ShardedTxGC.sol_omega_nonidempotent_sum_dedup_witness",
        "AMB.SOL.ShardedTxGC.sol_omega_lock_compat_symm_and_exclusive_mutex",
        "AMB.SOL.ShardedTxGC.sol_omega_s2pl_canonical_order_no_wait_cycle",
        "AMB.SOL.ShardedTxGC.sol_omega_unsorted_shard_deadlock_witness",
        "AMB.SOL.ShardedTxGC.sol_omega_s2pl_shrinking_phase_releases_all_tx_locks",
        "AMB.SOL.ShardedTxGC.sol_omega_gc_orphan_removal_preserves_root_paths",
        "AMB.SOL.ShardedTxGC.sol_omega_transitive_remap_no_dangling_endpoints",
        "AMB.SOL.ShardedTxGC.sol_omega_one_step_compaction_dangling_edge_witness",
    ):
        ranger.register_theorem_binding(thm, "audit_sharded_tx_gc", "sha_sharded_tx_gc")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="LEVEL18_20_SHARDED_S2PL_GC_OMEGA_CSM",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract("g_l20", "Levels 18-20 Sharded S2PL GC audit", 1, "l20_v1"),
            lean_theorem_full_name=thm,
            target_pass_id="audit_sharded_tx_gc",
            target_transform_sha256="sha_sharded_tx_gc",
            ast_interface_bits=24,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed for {thm}: {rec.rejection_reason}"
        assert set(rec.axioms_used).issubset(allowed_axioms)

    # All 3 Lakatosian probes catch 4-shard 50% split, unsorted S2PL deadlock, and 1-step dangling edge
    err_hq = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_hq",
            description="Non-strict 50% global shard quorum",
            law_family="sharded_s2pl_transitive_gc_scaling",
            lean_proof_tactics="rfl",
            require_hierarchical_strict_quorum=False,
        )
    )
    assert err_hq is not None and "ZERO shard intersection" in err_hq["reason"]

    err_lock = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_lock",
            description="Unsorted S2PL lock acquisition",
            law_family="sharded_s2pl_transitive_gc_scaling",
            lean_proof_tactics="rfl",
            enforce_alphabetical_s2pl_lock_order=False,
        )
    )
    assert err_lock is not None and "deadlock_detected=True" in err_lock["reason"]

    err_comp = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_comp",
            description="Naive 1-step multi-hop compaction",
            law_family="sharded_s2pl_transitive_gc_scaling",
            lean_proof_tactics="rfl",
            require_transitive_compaction_remap=False,
        )
    )
    assert err_comp is not None and "DANGLING EDGE" in err_comp["reason"]


def test_multihop_transitive_compaction_strict_hierarchical_quorum_and_s2pl_cleanup() -> None:
    # 1. Multi-hop 3-relay linear chain `M_REG_0 -> R1 -> R2 -> R3 -> HCAM_Bank_0`
    snap = GCSnapshot(
        nodes=[
            {"id": "M_REG_0", "rho": 1.0},
            {"id": "R1", "rho": 1.0},
            {"id": "R2", "rho": 1.0},
            {"id": "R3", "rho": 1.0},
            {"id": "HCAM_Bank_0", "rho": 1.0},
        ],
        edges=[
            {"from": "M_REG_0", "to": "R1"},
            {"from": "R1", "to": "R2"},
            {"from": "R2", "to": "R3"},
            {"from": "R3", "to": "HCAM_Bank_0"},
        ],
    )
    cands = analyze_compaction_candidates(snap)
    assert [c.candidate_node_id for c in cands] == ["R1", "R2", "R3"]
    plan = build_compaction_plan(cands)
    plan.metadata["snapshot"] = snap
    assert resolve_transitive_node_remap(plan.node_remap.mapping, "R3") == "M_REG_0"

    comp_res = execute_shadow_compaction(plan)
    assert comp_res.success is True
    assert verify_no_dangling_compaction_edges(comp_res.compacted_snapshot) is True
    assert [n["id"] for n in comp_res.compacted_snapshot.nodes] == ["M_REG_0", "HCAM_Bank_0"]
    assert [(e["from"], e["to"]) for e in comp_res.compacted_snapshot.edges] == [
        ("M_REG_0", "HCAM_Bank_0")
    ]

    # 2. Strict 2-tier hierarchical shard quorum rejects 2-of-4 global split and approves 3-of-4
    topo4 = build_shard_topology(4)
    grp4 = build_shard_consensus_group(topo4)
    split_2_of_4 = {
        f"shard_{i}": [
            ShardConsensusVote(f"shard_{i}_v{v}", "p1", "approve" if i < 2 else "reject", 1.0)
            for v in range(3)
        ]
        for i in range(4)
    }
    _, g_tie = evaluate_strict_hierarchical_shard_quorum(split_2_of_4, grp4, bft_two_thirds=False)
    assert g_tie.quorum_reached is False

    quorum_3_of_4 = {
        f"shard_{i}": [
            ShardConsensusVote(f"shard_{i}_v{v}", "p2", "approve" if i < 3 else "reject", 1.0)
            for v in range(3)
        ]
        for i in range(4)
    }
    _, g_ok = evaluate_strict_hierarchical_shard_quorum(quorum_3_of_4, grp4, bft_two_thirds=True)
    assert g_ok.quorum_reached is True

    # 3. S2PL post-commit shrinking-phase cleanup leaves 0 zombie locks/transactions
    clear_active_locks()
    clear_active_transactions()
    request_locks("TX_CLEANUP_TEST", ["shard_0", "shard_1"], mode="exclusive")
    tx = build_transaction(
        TransactionIntent("INT_CLEAN", "ADD_WORD", 99, 64),
        [TransactionParticipant("shard_0"), TransactionParticipant("shard_1")],
    )
    tx.transaction_id.tx_id = "TX_CLEANUP_TEST"
    assert len(get_active_locks()) == 2 and len(get_active_transactions()) == 1
    stats = finalize_s2pl_transaction_cleanup("TX_CLEANUP_TEST")
    assert stats["released_locks"] == 2
    assert stats["remaining_locks_for_tx"] == 0
    assert stats["remaining_tx_entries"] == 0


def test_sovereign_ladder_level10_to_20_all_16_rangers_court_reviews_burnin_and_6_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaLevel18To20Bridge(synthesis_mode="auto")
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
    ] == [11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
    assert rep.final_sovereign_level == 20

    # ALL 16 Sovereign Rangers patrolled and approved by PromotionCourt + 8 specialized Court reviews!
    assert len(rep.ranger_actors) == 16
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
        "PDM Ranger",
        "Phase Ranger",
        "SIMD Ranger",
        "Shard Ranger",
        "Sovereign Runtime Ranger",
        "Transaction Ranger",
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
    assert rep.court_specialized_reviews_all_passed is True
    assert rep.promotion_court_approved is True
    assert rep.runtime_ledger_report.passed_validation is True

    entry_types = {e.entry_type for e in rep.runtime_ledger_report.entries}
    assert "omega_csm_level18_20_sharded_tx_gc_execution" in entry_types

    assert rep.burnin_report is not None and rep.burnin_report.passed_audit is True
    assert rep.burnin_carrier_registry_stable is True
    assert rep.burnin_active_tables_untouched is True

    assert len(rep.fault_audit_cases) == 6
    assert rep.all_fault_audits_passed is True
    for fc in rep.fault_audit_cases:
        assert fc.blocked_or_quarantined is True, fc.fault_id
        assert fc.rollback_verified is True, fc.fault_id
        assert fc.active_registry_untouched is True, fc.fault_id


def test_live_260_basin_4_shard_full_sol_engine_rk4_sharded_s2pl_and_transitive_gc() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    vm = OmegaLogosShardedTxGcVM(shard_count=4, replication_factor=2)

    rep_rk4 = vm.execute_suite(backend="full_sol_engine_rk4")
    assert rep_rk4.passed is True
    assert rep_rk4.total_semantic_basins_Simulated == 260
    c0 = rep_rk4.case_outcomes[0]
    assert c0.passed is True
    assert c0.shard_words == {
        "shard_0": 0x4444333322221111,
        "shard_1": 0xCAFEBABE8BADF00D,
        "shard_2": 0x8877665544332211,
        "shard_3": 0xDEADBEEFFEEDFACE,
    }
    expected_fold = (
        0x4444333322221111
        ^ 0xCAFEBABE8BADF00D
        ^ 0x8877665544332211
        ^ 0xDEADBEEFFEEDFACE
    )
    assert c0.expected_committed_word == expected_fold
    assert all(v == expected_fold for v in c0.committed_shard_words.values())
    assert c0.clean_abort_verified is True
    assert c0.post_commit_zombie_locks == 0
    assert c0.compacted_dangling_edges_absent is True
    assert c0.compacted_transitive_edges_present is True

    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    assert sacred_before == sacred_after
