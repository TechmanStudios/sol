#!/usr/bin/env python3
"""
End-to-End Verification Suite: Levels 37–41 Hierarchical Waveguide Prefix-Carry Arithmetic,
Entangled Wavefront Atomic Commit Epochs, Distributed State Relocation & Clamped Real-Time
Calibration, 35-Case Fault / 6-Component Rollback Proof Matrices & Fail-Closed Safety Oracle,
and Transactional Geodesic Route Cost/Risk Optimization & Dynamic Waveguide Rebalancing
Omega (ω) CSM Architecture
(`tools/sol-amb/tests/test_logos_omega_level37_41_arithmetic_atomic_relocation_fault_rebalance.py`)
==================================================================================================
Verifies:
  1. Lean 4.36.0 `AMB.SOL.ArithmeticAtomicRelocationFaultRebalance` zero-custom-axiom theorems
     (10 theorems & Lakatosian refutations across Level 37 5-stage 11-combiner Brent-Kung ==
     3-stage Kogge-Stone == linear ripple prefix carry & speculative carry-select muxing,
     Level 38 vote-hash quorum & prepared-only 2PC + unprepared/divergent-hash refutation,
     Level 39 total `Option`-hash `StateHashGuard` blocking `None == None` spoofing + 4-stage
     relocation & clamped real-time calibration nudges, Level 40 fail-closed
     `RelocationSafetyOracle` completeness across unknown fault categories & 6-component
     `RollbackProofMatrix` exact restoration, and Level 41 positive-weight affine geodesic
     route cost/risk Pareto selection & verified `RouteRebalanceProtocol` commit invariance)
     + live `lakatos_check_waveguide_physics` probes,
  2. All 5 hardened `sol-core` formal seams + Level 37–41 `PromotionDocket` / `PromotionManifest`:
     - Seam 37: True `2*log2(L)-1` Brent-Kung up-sweep + down-sweep DAG (`verify_prefix_strategy_equivalence`)
       and explicit `carry_in` oracle check in `compare_waveguide_arithmetic_oracle`,
     - Seam 38: Per-vote `state_hash` & readiness verification in `sol_entangled_wavefront_consensus`,
       prepared-only 2PC enforcement in `commit_shadow_multimanifold_atomic`, and `state_hash`
       checkpoint parity in `evaluate_entangled_atomic_barrier`,
     - Seam 39: Total bidirectional non-null/non-empty `compare_state_hashes` (`None == None` &
       asymmetric refs blocked) and 4-stage `source_hash == target_hash` enforcement in
       `commit_state_relocation_shadow`,
     - Seam 40: Strictly fail-closed `evaluate_relocation_safety` (`verify_safety_oracle_fail_closed`
       overriding unknown-fault `accept_shadow` fallthrough to `reject_candidate`),
     - Seam 41: Cost/risk-scored `identify_transactional_route_candidates`, verified
       `commit_shadow_route_rebalance` blocking truthy-failed-report commits, telemetry-aware
       `evaluate_waveguide_rebalance_safety`, and Level 37–41 `PromotionDocket` / cross-level
       `PromotionManifest` forgery rejection,
  3. Incremental `Level 10 -> 11 -> ... -> 36 -> 37 -> 38 -> 39 -> 40 -> 41` Sovereign Runtime
     ladder in both `"sandbox"` and `"shadow"` modes, decuple Lean 4.36.0 PCC gating, ALL 34
     Sovereign Rangers (`127/127` Level 37–41 gates + 123 specialized `PromotionCourt` reviews/verdicts)
     -> `PromotionCourt`, 4-cycle `[37, 38, 39, 40, 41]` shadow burn-in, and 6-way adversarial
     fault injection + automatic rollback audit,
  4. Live `4 x 65 = 260`-basin 4-Manifold `SOLEngine` RK4 execution across Levels 37–41 with
     bit-exact state-hash parity (`sha256_3ad0fe6acf24e615`) + sacred SHA-256 immutability verification.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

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
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel37To41Bridge
from sol_amb.realizer_dsl import WaveguidePhysicsSpec, lakatos_check_waveguide_physics
from sol_distributed_state_relocation import (
    StateRelocationSource,
    StateRelocationTarget,
    build_state_relocation_intent,
    build_state_relocation_plan,
)
from sol_entangled_atomic_epoch import (
    EntangledAtomicCheckpoint,
    commit_shadow_entangled_atomic_epoch,
    evaluate_entangled_atomic_barrier,
    register_entangled_atomic_checkpoint,
    start_entangled_atomic_epoch,
)
from sol_entangled_wavefront_consensus import (
    EntangledConsensusParticipant,
    build_entangled_wavefront_consensus_intent,
    build_verified_entangled_wavefront_consensus_decision,
    collect_entangled_wavefront_votes,
    evaluate_state_relocation_consensus,
)
from sol_hierarchical_waveguide_fabric import build_hierarchical_waveguide_topology
from sol_interlane_prefix_carry import (
    build_prefix_carry_tree,
    compute_lane_generate_propagate,
    verify_prefix_strategy_equivalence,
)
from sol_logos_level37_41_arithmetic_atomic_relocation_fault_rebalance_omega_csm import (
    OmegaLogosArithAtomicRelocFaultRebalanceVM,
)
from sol_multimanifold_atomic_commit import (
    MultiManifoldAtomicCommitDecision,
    build_multimanifold_atomic_commit_intent,
    commit_shadow_multimanifold_atomic,
    prepare_multimanifold_atomic_commit,
)
from sol_promotion_docket import (
    PromotionVerdict,
    attach_evidence_item,
    build_promotion_manifest,
    open_promotion_docket,
    validate_promotion_docket,
    verify_promotion_manifest_level_consistency,
)
from sol_realtime_calibration_loop import (
    RealtimeCalibrationPolicy,
    RealtimeCalibrationTarget,
    build_realtime_calibration_loop,
)
from sol_relocation_safety_oracle import (
    RelocationSafetyOracleInput,
    evaluate_relocation_safety,
    verify_safety_oracle_fail_closed,
)
from sol_route_rebalance_protocol import (
    RouteRebalanceProtocol,
    commit_shadow_route_rebalance,
    prepare_route_rebalance,
    verify_route_rebalance,
)
from sol_state_hash_guard import StateHashSnapshot, compare_state_hashes
from sol_state_relocation_protocol import (
    StateRelocationProtocol,
    commit_state_relocation_shadow,
    prepare_state_relocation,
    transfer_state_shadow,
    verify_state_relocation,
)
from sol_transactional_geodesic_optimizer import (
    build_transactional_route_optimization_intent,
    build_transactional_route_optimization_plan,
    identify_transactional_route_candidates,
)
from sol_waveguide_arithmetic_pipeline import (
    compare_waveguide_arithmetic_oracle,
    execute_shadow_waveguide_arithmetic,
    plan_waveguide_addition,
)
from sol_waveguide_rebalance_safety_oracle import (
    WaveguideRebalanceOracleInput,
    evaluate_waveguide_rebalance_safety,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_arithmetic_atomic_relocation_fault_rebalance_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for thm in (
        "AMB.SOL.ArithmeticAtomicRelocationFaultRebalance.sol_omega_brent_kung_8_equals_kogge_stone_8_and_ripple",
        "AMB.SOL.ArithmeticAtomicRelocationFaultRebalance.sol_omega_speculative_carry_select_add_sub_soundness",
        "AMB.SOL.ArithmeticAtomicRelocationFaultRebalance.sol_omega_vote_state_hash_quorum_and_prepared_2pc_soundness",
        "AMB.SOL.ArithmeticAtomicRelocationFaultRebalance.sol_omega_unprepared_2pc_or_divergent_vote_hash_rejected_witness",
        "AMB.SOL.ArithmeticAtomicRelocationFaultRebalance.sol_omega_total_state_hash_guard_and_4_stage_relocation_soundness",
        "AMB.SOL.ArithmeticAtomicRelocationFaultRebalance.sol_omega_clamped_realtime_calibration_nudge_bounds",
        "AMB.SOL.ArithmeticAtomicRelocationFaultRebalance.sol_omega_fail_closed_relocation_safety_oracle_completeness",
        "AMB.SOL.ArithmeticAtomicRelocationFaultRebalance.sol_omega_rollback_proof_snapshot_exact_restoration",
        "AMB.SOL.ArithmeticAtomicRelocationFaultRebalance.sol_omega_geodesic_route_pareto_cost_risk_selection_soundness",
        "AMB.SOL.ArithmeticAtomicRelocationFaultRebalance.sol_omega_verified_route_rebalance_commit_and_oracle_invariance",
    ):
        ranger.register_theorem_binding(thm, "audit_arith_atomic_reloc_fault_rebal", "sha_aarfr")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="LEVEL37_41_ARITHMETIC_ATOMIC_RELOCATION_FAULT_REBALANCE_OMEGA_CSM",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract(
                "g_l41",
                "Levels 37-41 Arithmetic Atomic Relocation Fault Rebalance audit",
                1,
                "l41_v1",
            ),
            lean_theorem_full_name=thm,
            target_pass_id="audit_arith_atomic_reloc_fault_rebal",
            target_transform_sha256="sha_aarfr",
            ast_interface_bits=24,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed for {thm}: {rec.rejection_reason}"
        assert set(rec.axioms_used).issubset(allowed_axioms)

    # All 3 Lakatosian probes catch Seams 37-38, Seams 39-40, and Seam 41
    err_37_38 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_bk_and_unprep_2pc",
            description="Placeholder Brent-Kung and unprepared 2PC commit",
            law_family="arithmetic_atomic_relocation_fault_rebalance_scaling",
            lean_proof_tactics="rfl",
            require_brent_kung_prefix_and_prepared_atomic_2pc=False,
        )
    )
    assert err_37_38 is not None and "Seams 37 & 38" in err_37_38["reason"]

    err_39_40 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_none_hash_and_fail_open_oracle",
            description="None == None hash spoof and fail-open unknown fault oracle",
            law_family="arithmetic_atomic_relocation_fault_rebalance_scaling",
            lean_proof_tactics="rfl",
            require_total_state_hash_guard_and_fail_closed_oracle=False,
        )
    )
    assert err_39_40 is not None and "Seams 39 & 40" in err_39_40["reason"]

    err_41 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_zero_cost_route_and_unverified_commit",
            description="Zero-cost route tie-breaking and failed-verify rebalance commit",
            law_family="arithmetic_atomic_relocation_fault_rebalance_scaling",
            lean_proof_tactics="rfl",
            require_scored_geodesic_routes_and_verified_rebalance_commit=False,
        )
    )
    assert err_41 is not None and "Seam 41" in err_41["reason"]


def test_five_hardened_seams_and_dockets_level37_to_41() -> None:
    # Seam 37: True 5-stage (11-combiner) Brent-Kung == Kogge-Stone == balanced prefix-carry DAG & ADC carry_in oracle
    bk_tree = build_prefix_carry_tree(8, "brent_kung_shadow")
    ks_tree = build_prefix_carry_tree(8, "kogge_stone_shadow")
    assert max(n.level for n in bk_tree.nodes) == 5
    assert max(n.level for n in ks_tree.nodes) == 3
    bk_combiners = [
        n for n in bk_tree.nodes if sum(1 for e in bk_tree.edges if e.target_node_id == n.node_id) == 2
    ]
    ks_combiners = [
        n for n in ks_tree.nodes if sum(1 for e in ks_tree.edges if e.target_node_id == n.node_id) == 2
    ]
    assert len(bk_combiners) == 11
    assert len(ks_combiners) == 17
    gp_sigs = compute_lane_generate_propagate(
        [(0xFF, 0x01 if i == 0 else 0x00) for i in range(8)]
    )
    assert verify_prefix_strategy_equivalence(gp_sigs, carry_in=False) is True
    assert verify_prefix_strategy_equivalence(gp_sigs, carry_in=True) is True

    topo64 = build_hierarchical_waveguide_topology(64)
    add_plan = plan_waveguide_addition(0x1234_5678_9ABC_DEF0, 0x0FED_CBA9_8765_4321, 64, topo64, carry_in=0, op="ADD")
    add_res = execute_shadow_waveguide_arithmetic(add_plan)
    assert compare_waveguide_arithmetic_oracle(
        add_res, 0x1234_5678_9ABC_DEF0, 0x0FED_CBA9_8765_4321, "ADD", carry_in=0
    ) is True
    assert compare_waveguide_arithmetic_oracle(
        add_res, 0x1234_5678_9ABC_DEF0, 0x0FED_CBA9_8765_4321, "ADC", carry_in=1
    ) is False

    # Seam 38: Per-vote state_hash & readiness verification, prepared-only 2PC, and atomic epoch state_hash parity
    ewc_i = build_entangled_wavefront_consensus_intent(
        [EntangledConsensusParticipant("M0", "active"), EntangledConsensusParticipant("M1", "active")],
        metadata={"expected_state_hash": "sha256_good"},
    )
    div_votes = collect_entangled_wavefront_votes(
        ewc_i,
        mock_votes=[
            {"manifold_id": "M0", "decision": "approve", "state_hash": "sha256_good"},
            {"manifold_id": "M1", "decision": "approve", "state_hash": "sha256_tampered"},
        ],
    )
    assert build_verified_entangled_wavefront_consensus_decision(ewc_i, div_votes).status == "rejected"
    assert evaluate_state_relocation_consensus(ewc_i, div_votes).status == "rejected"

    ac_unprep = build_multimanifold_atomic_commit_intent({"value": 42}, ["M0", "M1"])
    unprep_rep = commit_shadow_multimanifold_atomic(
        ac_unprep, MultiManifoldAtomicCommitDecision("D0", "commit", "premature")
    )
    assert unprep_rep.result.success is False
    assert unprep_rep.result.rollback_triggered is True

    ac_prep = build_multimanifold_atomic_commit_intent({"value": 42}, ["M0", "M1"])
    prepare_multimanifold_atomic_commit(ac_prep)
    prep_rep = commit_shadow_multimanifold_atomic(
        ac_prep, MultiManifoldAtomicCommitDecision("D1", "commit", "prepared")
    )
    assert prep_rep.result.success is True
    assert prep_rep.result.committed_value == 42

    ep_div = start_entangled_atomic_epoch(ac_prep, ewc_i)
    register_entangled_atomic_checkpoint(
        ep_div, EntangledAtomicCheckpoint("CP0", "M0", True, state_hash="sha_A")
    )
    register_entangled_atomic_checkpoint(
        ep_div, EntangledAtomicCheckpoint("CP1", "M1", True, state_hash="sha_B")
    )
    assert evaluate_entangled_atomic_barrier(ep_div).satisfied is False
    assert commit_shadow_entangled_atomic_epoch(ep_div).success is False

    # Seam 39: Total bidirectional StateHashGuard (`None == None` & asymmetric refs blocked) + 4-stage protocol
    snap_empty_a = StateHashSnapshot("S_A", ["r0"], {})
    snap_empty_b = StateHashSnapshot("S_B", ["r0"], {})
    assert compare_state_hashes(snap_empty_a, snap_empty_b).agreed is False

    snap_1 = StateHashSnapshot("S_1", ["r0"], {"r0": "sha_r0"})
    snap_12 = StateHashSnapshot("S_12", ["r0", "r1"], {"r0": "sha_r0", "r1": "sha_r1"})
    assert compare_state_hashes(snap_1, snap_12).agreed is False
    assert compare_state_hashes(snap_1, StateHashSnapshot("S_1B", ["r0"], {"r0": "sha_r0"})).agreed is True

    sr_intent = build_state_relocation_intent(
        StateRelocationSource("M0", "sh0", 0, "SEQ0"),
        StateRelocationTarget("M1", "sh1", 0, "SEQ1"),
        ["r0"],
        "strict_shadow",
        metadata={"shadow_mode": True},
    )
    sr_plan = build_state_relocation_plan(sr_intent, ["M0", "M1"])
    rtc_loop = build_realtime_calibration_loop(
        [RealtimeCalibrationTarget("T0", "M0", 0, 17.0)],
        RealtimeCalibrationPolicy("P39", clamped_adjustment_delta=0.01),
    )
    sr_proto = StateRelocationProtocol("PROTO_39", sr_plan, rtc_loop)
    assert commit_state_relocation_shadow(sr_proto).committed is False
    prepare_state_relocation(sr_proto)
    transfer_state_shadow(sr_proto)
    verify_state_relocation(sr_proto)
    assert sr_proto.verify_state is not None
    sr_proto.verify_state.target_hash = "TAMPERED_HASH"
    assert commit_state_relocation_shadow(sr_proto).committed is False

    # Seam 40: Fail-closed RelocationSafetyOracle on unknown fault categories
    unk_dec = evaluate_relocation_safety(
        RelocationSafetyOracleInput(has_fault=True, fault_category="brand_new_fault_xyz", success=False)
    )
    assert unk_dec.outcome == "reject_candidate"
    assert verify_safety_oracle_fail_closed(["brand_new_fault_xyz", "unknown_anomaly_99"]) is True

    # Seam 41: Cost/risk-scored geodesic routes, verified RouteRebalanceProtocol commit & telemetry safety oracle
    route_intent = build_transactional_route_optimization_intent(
        transaction_report={"depth": 4, "shard_crossings": 2},
        topology={
            "available_routes": [
                {"route_id": "detour_3hop", "path": ["s0", "s1", "s2", "s3"], "depth": 5, "shard_crossings": 3, "manifold_crossings": 3},
                {"route_id": "shortcut_1hop", "path": ["s0", "s3"], "depth": 2, "shard_crossings": 1, "manifold_crossings": 1},
            ]
        },
        policy={"rollback_snapshots": ["SNAP_0"]},
    )
    scored_cands = identify_transactional_route_candidates(route_intent)
    assert scored_cands[1].estimated_cost < scored_cands[0].estimated_cost
    route_plan = build_transactional_route_optimization_plan(
        scored_cands, {"intent": route_intent, "rollback_snapshots": ["SNAP_0"]}
    )
    assert route_plan.selected_candidate is not None
    assert route_plan.selected_candidate.route.route_id == "shortcut_1hop"

    bad_rr = RouteRebalanceProtocol(
        protocol_id="RR_SEAM41",
        route_telemetry={"break_transaction_boundaries": True},
        waveguide_telemetry={"lane_loads": {0: 0.9}},
        rollback_snapshots=["SNAP_0"],
        state_hash_references=["HASH_0"],
        safety_oracle_agreement=True,
        court_token="TOK_41",
    )
    prepare_route_rebalance(bad_rr)
    v_bad = verify_route_rebalance(bad_rr)
    assert v_bad.verified is False
    c_bad = commit_shadow_route_rebalance(bad_rr)
    assert c_bad.committed is False

    wro_dec = evaluate_waveguide_rebalance_safety(
        WaveguideRebalanceOracleInput(
            candidate={},
            telemetry={"lock_violation": True},
            policy={"max_crosstalk": 0.05},
        )
    )
    assert wro_dec.verdict == "hold_rebalance"

    # Level 37-41 PromotionDocket & cross-level PromotionManifest forgery rejection
    doc41 = open_promotion_docket("CAND_41", 41)
    assert validate_promotion_docket(doc41) is False
    for ev_t in (
        "ranger_packet",
        "transactional_route_optimization_report",
        "waveguide_rebalance_report",
        "route_rebalance_protocol_report",
        "waveguide_rebalance_oracle_report",
        "rollback_snapshot",
        "test_summary",
    ):
        attach_evidence_item(doc41, {"evidence_type": ev_t, "payload": {"present": True}})
    assert validate_promotion_docket(doc41) is True
    with pytest.raises(ValueError):
        build_promotion_manifest(
            doc41,
            PromotionVerdict("V_FORGED", "promote_level40_candidate", "forged"),
        )
    man41 = build_promotion_manifest(
        doc41,
        PromotionVerdict("V_OK41", "promote_level41_candidate", "verified"),
    )
    assert verify_promotion_manifest_level_consistency(man41) is True


def test_sovereign_ladder_level10_to_41_all_34_rangers_123_court_reviews_burnin_and_6_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaLevel37To41Bridge(synthesis_mode="auto")
    rep = bridge.run(
        runtime_mode="sandbox",
        include_full_sol_engine=False,
        burnin_cycles=4,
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
    assert rep.court_cal_synth_reshape_pcc_certificate.kernel_approved is True
    assert rep.cadence_entangled_feedback_gov_pcc_certificate.kernel_approved is True
    assert rep.arith_atomic_reloc_fault_rebal_pcc_certificate.kernel_approved is True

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
        rep.level29_runtime_result.final_level,
        rep.level30_runtime_result.final_level,
        rep.level31_runtime_result.final_level,
        rep.level32_runtime_result.final_level,
        rep.level33_runtime_result.final_level,
        rep.level34_runtime_result.final_level,
        rep.level35_runtime_result.final_level,
        rep.level36_runtime_result.final_level,
        rep.level37_runtime_result.final_level,
        rep.level38_runtime_result.final_level,
        rep.level39_runtime_result.final_level,
        rep.level40_runtime_result.final_level,
        rep.level41_runtime_result.final_level,
    ] == list(range(11, 42))
    assert rep.final_sovereign_level == 41

    assert len(rep.ranger_actors) == 34
    assert {
        "Waveguide Arithmetic Ranger",
        "Atomic Consensus Ranger",
        "State Relocation Ranger",
        "Fault Matrix Ranger",
        "Route Rebalance Ranger",
    }.issubset(set(rep.ranger_actors))
    assert rep.waveguide_arithmetic_20_gates_all_passed is True
    assert rep.atomic_consensus_28_gates_all_passed is True
    assert rep.state_relocation_31_gates_all_passed is True
    assert rep.fault_matrix_21_gates_all_passed is True
    assert rep.route_rebalance_27_gates_all_passed is True
    assert rep.state_relocation_ranger_all_packets_ready is True
    assert rep.fault_matrix_ranger_all_packets_ready is True
    assert rep.route_rebalance_ranger_all_packets_ready is True
    assert rep.court_specialized_reviews_count == 123
    assert rep.court_specialized_reviews_all_passed is True
    assert rep.promotion_court_approved is True
    assert rep.runtime_ledger_report.passed_validation is True

    entry_types = {e.entry_type for e in rep.runtime_ledger_report.entries}
    assert "omega_csm_level37_41_arith_atomic_reloc_fault_rebalance_execution" in entry_types

    assert rep.burnin_report is not None and rep.burnin_report.passed_audit is True
    assert rep.burnin_report.result.cycles_completed == 4
    assert rep.burnin_carrier_registry_stable is True
    assert rep.burnin_active_tables_untouched is True

    assert len(rep.fault_audit_cases) == 6
    assert rep.all_fault_audits_passed is True
    for fc in rep.fault_audit_cases:
        assert fc.blocked_or_quarantined is True, fc.fault_id
        assert fc.rollback_verified is True, fc.fault_id
        assert fc.active_registry_untouched is True, fc.fault_id

    # Also verify pure shadow runtime mode reaches Level 41 cleanly without mutations
    rep_shadow = bridge.run(
        runtime_mode="shadow",
        include_full_sol_engine=False,
        burnin_cycles=1,
        run_fault_audit=False,
    )
    assert rep_shadow.final_sovereign_level == 41
    assert rep_shadow.promotion_court_approved is True
    assert rep_shadow.court_specialized_reviews_count == 123
    assert rep_shadow.court_specialized_reviews_all_passed is True


def test_live_260_basin_4_manifold_full_sol_engine_rk4_level37_41_parity() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    vm = OmegaLogosArithAtomicRelocFaultRebalanceVM(manifold_count=4, core_count=4)

    rep_fast = vm.run_level37_41_suite(backend="coupled_wavefront_pdm")
    rep_rk4 = vm.run_level37_41_suite(backend="full_sol_engine_rk4")

    assert rep_fast.all_assertions_passed is True
    assert rep_rk4.all_assertions_passed is True
    assert rep_rk4.total_semantic_basins == 260
    assert rep_rk4.reproducibility_hash == rep_fast.reproducibility_hash
    assert rep_rk4.manifold_state_digest == rep_fast.manifold_state_digest
    assert rep_rk4.prefix_strategy_equivalence_ok is True
    assert rep_rk4.corrupted_adc_carry_in_probe_rejected is True
    assert rep_rk4.divergent_vote_hash_probe_rejected is True
    assert rep_rk4.unprepared_2pc_commit_probe_rejected is True
    assert rep_rk4.none_hash_spoof_probe_rejected is True
    assert rep_rk4.asymmetric_ref_spoof_probe_rejected is True
    assert rep_rk4.candidate_tables_all_isolated is True
    assert rep_rk4.relocation_fault_matrix_report.passed_cases == 21
    assert rep_rk4.calibration_fault_matrix_report.passed_cases == 14
    assert len(rep_rk4.rollback_proof_report.results) == 6
    assert rep_rk4.unknown_fault_fail_closed_verified is True
    assert rep_rk4.failed_verify_commit_probe_rejected is True
    assert rep_rk4.route_comparison.cost_after < rep_rk4.route_comparison.cost_before

    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    assert sacred_before == sacred_after
    assert len(sacred_after["sol_engine_sha256"]) == 64
