#!/usr/bin/env python3
"""
End-to-End Verification Suite: Levels 15–17 Multi-Manifold Cross-Manifold Entanglement,
Strict-Supermajority Wavefront Quorum Consensus & Distributed 2-Phase Atomic State Commit
(`tools/sol-amb/tests/test_logos_omega_level15_17_entangled_atomic.py`)
=========================================================================================
Verifies:
  1. Lean 4.36.0 `AMB.SOL.EntangledAtomic` zero-custom-axiom theorems (10 theorems &
     Lakatosian refutations for multi-hop phase-coherence triangle bounds, strict-supermajority
     quorum intersection, single-voting split-brain immunity, canonical lock-order deadlock
     freedom, and 2PC all-or-nothing atomicity & single-failure snapshot restoration) +
     live `lakatos_check_waveguide_physics` probes,
  2. Zero-slack `evaluate_strict_supermajority_quorum` vs 50% split-brain & canonical
     ascending lock-order verification + deterministic 2PC clean-abort restoration proof,
  3. Incremental `Level 10 -> 11 -> 12 -> 13 -> 14 -> 15 -> 16 -> 17` Sovereign Runtime ladder,
     quadruple Lean 4.36.0 PCC gating, ALL 13 Sovereign Rangers (`20/20` `WaveguideArithmetic` +
     `28/28` `AtomicConsensus` = `48/48` composite architectural gates) -> `PromotionCourt`,
     multi-cycle shadow burn-in, and 6-way adversarial fault-injection + triple rollback,
  4. Live `3 x 65 = 195`-basin Multi-Manifold `SOLEngine` RK4 cross-manifold entangled
     routing, 3-sequencer strict-supermajority quorum consensus, and 2PC atomic commit +
     sacred SHA-256 immutability checks.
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
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel15To17Bridge
from sol_amb.realizer_dsl import WaveguidePhysicsSpec, lakatos_check_waveguide_physics
from sol_logos_level15_17_entangled_atomic_omega_csm import (
    OmegaLogosEntangledAtomicVM,
    default_level15_17_entangled_atomic_cases,
    verify_canonical_strict_lock_order,
)
from sol_wavefront_consensus import ConsensusVote, evaluate_strict_supermajority_quorum
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_entangled_atomic_consensus_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for thm in (
        "AMB.SOL.EntangledAtomic.sol_omega_multihop_phase_drift_triangle_bound",
        "AMB.SOL.EntangledAtomic.sol_omega_multihop_coherence_stability_preserved",
        "AMB.SOL.EntangledAtomic.sol_omega_unbounded_hop_decoherence_witness",
        "AMB.SOL.EntangledAtomic.sol_omega_quorum_intersection_nonempty",
        "AMB.SOL.EntangledAtomic.sol_omega_consensus_unique_committed_hash",
        "AMB.SOL.EntangledAtomic.sol_omega_submajority_split_brain_witness",
        "AMB.SOL.EntangledAtomic.sol_omega_strict_lock_order_no_cycle_deadlock",
        "AMB.SOL.EntangledAtomic.sol_omega_2pc_all_or_nothing_atomicity",
        "AMB.SOL.EntangledAtomic.sol_omega_2pc_single_abort_restores_all_snapshots",
        "AMB.SOL.EntangledAtomic.sol_omega_missing_snapshot_torn_state_witness",
    ):
        ranger.register_theorem_binding(thm, "audit_entangled_2pc", "sha_entangled_2pc")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="LEVEL15_17_ENTANGLED_ATOMIC_OMEGA_CSM",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract("g_l17", "Levels 15-17 Entangled 2PC audit", 1, "l17_v1"),
            lean_theorem_full_name=thm,
            target_pass_id="audit_entangled_2pc",
            target_transform_sha256="sha_entangled_2pc",
            ast_interface_bits=24,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed for {thm}: {rec.rejection_reason}"
        assert set(rec.axioms_used).issubset(allowed_axioms)

    # All 3 Lakatosian probes catch 3-hop decoherence, 50% split-brain, and missing rollback snapshots
    err_coh = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_coh",
            description="Unbounded hop drift",
            law_family="entangled_quorum_atomic_commit_scaling",
            lean_proof_tactics="rfl",
            enforce_multihop_coherence_budget=False,
        )
    )
    assert err_coh is not None and "phase_coherence=0.88" in err_coh["reason"]

    err_quorum = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_quorum",
            description="50% split-brain quorum",
            law_family="entangled_quorum_atomic_commit_scaling",
            lean_proof_tactics="rfl",
            require_strict_majority_quorum=False,
        )
    )
    assert err_quorum is not None and "split-brain" in err_quorum["reason"]

    err_snap = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_snap",
            description="Missing 2PC rollback snapshots",
            law_family="entangled_quorum_atomic_commit_scaling",
            lean_proof_tactics="rfl",
            require_all_participant_rollback_snapshots=False,
        )
    )
    assert err_snap is not None and "torn" in err_snap["reason"]


def test_strict_supermajority_quorum_lock_order_and_2pc_clean_abort() -> None:
    # 4-node 2-vs-2 tie MUST fail strict supermajority (eliminating 50% split-brain!)
    tie_votes = [
        ConsensusVote("s0", "v0", "p1", "approve", 1.0),
        ConsensusVote("s1", "v1", "p1", "approve", 1.0),
        ConsensusVote("s2", "v2", "p1", "reject", 1.0),
        ConsensusVote("s3", "v3", "p1", "reject", 1.0),
    ]
    assert evaluate_strict_supermajority_quorum(tie_votes, bft_two_thirds=False).quorum_reached is False
    assert evaluate_strict_supermajority_quorum(tie_votes, bft_two_thirds=True).quorum_reached is False

    # 3-of-4 passes both strict majority (6 > 4) and 2/3 BFT (9 >= 8); 2-of-3 passes 2/3 BFT (6 >= 6 & 4 > 3)
    three_of_four = tie_votes[:2] + [
        ConsensusVote("s2", "v2", "p1", "approve", 1.0),
        ConsensusVote("s3", "v3", "p1", "reject", 1.0),
    ]
    assert evaluate_strict_supermajority_quorum(three_of_four, bft_two_thirds=True).quorum_reached is True

    two_of_three = [
        ConsensusVote("s0", "v0", "p2", "approve", 1.0),
        ConsensusVote("s1", "v1", "p2", "approve", 1.0),
        ConsensusVote("s2", "v2", "p2", "reject", 1.0),
    ]
    assert evaluate_strict_supermajority_quorum(two_of_three, bft_two_thirds=True).quorum_reached is True

    one_of_two = [
        ConsensusVote("s0", "v0", "p3", "approve", 1.0),
        ConsensusVote("s1", "v1", "p3", "reject", 1.0),
    ]
    assert evaluate_strict_supermajority_quorum(one_of_two, bft_two_thirds=False).quorum_reached is False

    # Canonical ascending lock ordering & clean abort restoration
    assert verify_canonical_strict_lock_order(
        ["SHARD_Manifold_Alpha", "SHARD_Manifold_Beta", "SHARD_Manifold_Gamma"]
    ) is True
    assert verify_canonical_strict_lock_order(
        ["SHARD_Manifold_Gamma", "SHARD_Manifold_Beta", "SHARD_Manifold_Alpha"]
    ) is False

    abort_proof = OmegaLogosEntangledAtomicVM().verify_2pc_clean_abort_restoration()
    assert abort_proof.aborted_cleanly is True
    assert abort_proof.rollback_triggered is True
    assert abort_proof.zero_torn_participants is True
    assert abort_proof.restored_states == abort_proof.initial_states


def test_sovereign_ladder_level10_to_17_all_13_rangers_48_gates_burnin_and_6_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaLevel15To17Bridge(synthesis_mode="auto")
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

    assert [
        rep.level11_runtime_result.final_level,
        rep.level12_runtime_result.final_level,
        rep.level13_runtime_result.final_level,
        rep.level14_runtime_result.final_level,
        rep.level15_runtime_result.final_level,
        rep.level16_runtime_result.final_level,
        rep.level17_runtime_result.final_level,
    ] == [11, 12, 13, 14, 15, 16, 17]
    assert rep.final_sovereign_level == 17

    expected_words = [0x8004000410020000, 0xCAFEBABE8BADF00D]
    for idx, c in enumerate(rep.level17_atomic_commit_fast_report.cases):
        assert c.passed is True
        assert all(v == expected_words[idx] for v in c.final_participant_words.values())

    # ALL 13 Sovereign Rangers patrolled and approved by PromotionCourt (20 + 28 = 48 composite gates)!
    assert len(rep.ranger_actors) == 13
    assert set(rep.ranger_actors) == {
        "Atomic Commit Ranger",
        "Atomic Consensus Ranger",
        "Boundary Ranger",
        "Carry Ranger",
        "Consensus Ranger",
        "Entanglement Ranger",
        "Fabric Ranger",
        "HCAM Ranger",
        "PDM Ranger",
        "Phase Ranger",
        "SIMD Ranger",
        "Sovereign Runtime Ranger",
        "Waveguide Arithmetic Ranger",
    }
    assert rep.waveguide_arithmetic_20_gates_all_passed is True
    assert rep.atomic_consensus_28_gates_all_passed is True
    assert rep.hcam_all_packets_ready is True
    assert rep.simd_all_packets_ready is True
    assert rep.entanglement_all_packets_ready is True
    assert rep.consensus_all_packets_ready is True
    assert rep.atomic_commit_all_packets_ready is True
    assert rep.promotion_court_approved is True
    assert rep.runtime_ledger_report.passed_validation is True

    entry_types = {e.entry_type for e in rep.runtime_ledger_report.entries}
    assert "omega_csm_level15_17_entangled_atomic_execution" in entry_types

    assert rep.burnin_report is not None and rep.burnin_report.passed_audit is True
    assert rep.burnin_carrier_registry_stable is True
    assert rep.burnin_active_tables_untouched is True

    assert len(rep.fault_audit_cases) == 6
    assert rep.all_fault_audits_passed is True
    for fc in rep.fault_audit_cases:
        assert fc.blocked_or_quarantined is True, fc.fault_id
        assert fc.rollback_verified is True, fc.fault_id
        assert fc.active_registry_untouched is True, fc.fault_id


def test_live_195_basin_3_manifold_full_sol_engine_rk4_entangled_quorum_and_2pc_parity() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    vm = OmegaLogosEntangledAtomicVM()
    cases = default_level15_17_entangled_atomic_cases()

    rep_rk4 = vm.execute_suite(
        cases=cases,
        backend="full_sol_engine_rk4",
        target_level=17,
    )
    assert rep_rk4.total_rk4_basins_per_trial == 195
    assert rep_rk4.all_level15_entanglement_passed is True
    assert rep_rk4.all_level16_consensus_passed is True
    assert rep_rk4.all_level17_atomic_commit_passed is True
    assert rep_rk4.all_cases_passed is True
    assert rep_rk4.active_tables_overwritten is False
    assert rep_rk4.worst_min_active_register_mass > 100.0

    assert rep_rk4.cases[0].final_participant_words == {
        "Manifold_Alpha": 0x8004000410020000,
        "Manifold_Beta": 0x8004000410020000,
        "Manifold_Gamma": 0x8004000410020000,
    }
    assert rep_rk4.cases[1].final_participant_words == {
        "Manifold_Alpha": 0xCAFEBABE8BADF00D,
        "Manifold_Beta": 0xCAFEBABE8BADF00D,
        "Manifold_Gamma": 0xCAFEBABE8BADF00D,
    }

    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    assert sacred_before == sacred_after
