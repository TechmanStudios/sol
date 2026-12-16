#!/usr/bin/env python3
"""
End-to-End Verification Suite: Levels 33–36 Multi-Manifold Temporal Cadence & Tick-Aligned
Consensus, Entangled Wavefront Propagation & Unanimous Synchronized Sequencer Commits,
Multi-Axis Closed-Loop Entangled Feedback Contraction & Passive PML Damping, and Acyclic
DAG Scheduled Sovereign Runtime Governance Omega (ω) CSM Architecture
(`tools/sol-amb/tests/test_logos_omega_level33_36_cadence_entangled_feedback_governance.py`)
============================================================================================
Verifies:
  1. Lean 4.36.0 `AMB.SOL.CadenceEntangledFeedbackGovernance` zero-custom-axiom theorems
     (10 theorems & Lakatosian refutations across Level 33 cadence skew diameter / candidate
     centering collapse / tick-aligned commit barriers, Level 34 multi-hop entangled wavefront
     validity / unanimous `approve`-only sequencer barriers / state-hash checkpoint epochs,
     Level 35 3-axis box-clamped L1-Lyapunov feedback contraction / passive PML damping bounds,
     and Level 36 acyclic topological `LevelUpSequence` DAG precedence / scoped `RuntimeToken`
     & 16-gate `RuntimeGovernor` invariance) + live `lakatos_check_waveguide_physics` probes,
  2. All 4 hardened `sol-core` formal seams:
     - Seam 33: Cross-tick checkpoint skew blocked in `evaluate_cadence_commit_barrier` +
       isolated `CAND_CADENCE_TABLE_*` candidate skew collapse (`simulate_candidate_cadence_sync_steps`,
       `verify_candidate_cadence_profile_isolation`),
     - Seam 34: Non-approve (`"hold"`, `"abstain"`) & conflicting duplicate sequencer votes
       blocked in `evaluate_synchronized_commit_barrier` + cryptographic `state_hash`
       agreement enforced in `EntangledCommitEpoch` (`verify_entangled_epoch_checkpoint_hashes`),
     - Seam 35: Simultaneous 3-axis (`phase_drift`, `cadence_drift`, `carrier_error`)
       contraction in `sol_entangled_feedback_loop` + passive PML ceiling (`gamma <= 1.0`) in
       `validate_pml_feedback_adjustment`,
     - Seam 36: `sandbox_scope` & court-authorization enforcement in `validate_runtime_token` /
       `validate_sandbox_court_token` / `execute_sandbox_runtime_command`, acyclic topological
       DAG verification (`verify_topological_order_soundness`), and constructive 16-gate
       synthesis in `build_runtime_governance_report`,
  3. Incremental `Level 10 -> 11 -> ... -> 32 -> 33 -> 34 -> 35 -> 36` Sovereign Runtime ladder
     in both `"sandbox"` and `"shadow"` modes, nonuple Lean 4.36.0 PCC gating, ALL 31 Sovereign
     Rangers (`48/48` composite gates + 86 specialized `PromotionCourt` reviews/verdicts) ->
     `PromotionCourt`, 4-cycle `[33, 34, 35, 36]` shadow burn-in, and 6-way adversarial fault
     injection + automatic rollback audit,
  4. Live `4 x 65 = 260`-basin 4-Manifold `SOLEngine` RK4 execution across Levels 33–36 with
     bit-exact state-hash parity + sacred SHA-256 immutability verification.
"""

from __future__ import annotations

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
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel33To36Bridge
from sol_amb.realizer_dsl import WaveguidePhysicsSpec, lakatos_check_waveguide_physics
from sol_entangled_commit_epoch import (
    EntangledCommitCheckpoint,
    commit_shadow_entangled_epoch,
    evaluate_entangled_commit_barrier,
    register_entangled_commit_checkpoint,
    start_entangled_commit_epoch,
    verify_entangled_epoch_checkpoint_hashes,
)
from sol_entangled_feedback_loop import (
    EntangledFeedbackLoopPolicy,
    build_entangled_feedback_loop,
    run_shadow_entangled_feedback_loop,
)
from sol_entangled_wavefront_calibration import (
    EntangledCalibrationObservation,
    EntangledCalibrationTarget,
)
from sol_entangled_wavefront_propagation import (
    build_entangled_propagation_intent,
)
from sol_levelup_sequence import (
    LevelUpDependency,
    LevelUpStep,
    build_levelup_sequence,
    topological_sort_levelup_steps,
    verify_topological_order_soundness,
)
from sol_logos_level33_36_cadence_entangled_feedback_governance_omega_csm import (
    OmegaLogosCadenceEntangledFeedbackGovernanceVM,
)
from sol_multimanifold_cadence_sync import (
    CadenceSyncIntent,
    build_cadence_sync_group,
    execute_shadow_cadence_sync,
    plan_multimanifold_cadence_sync,
    simulate_candidate_cadence_sync_steps,
    verify_candidate_cadence_profile_isolation,
)
from sol_multimanifold_transaction_consensus import MultiManifoldTransactionIntent
from sol_runtime_governor import (
    RuntimeGovernancePolicy,
    build_runtime_governance_report,
)
from sol_runtime_ledger import (
    append_runtime_event,
    attach_rollback_reference,
    attach_runtime_evidence,
    build_runtime_ledger,
)
from sol_runtime_token_vault import (
    RuntimeToken,
    RuntimeTokenScope,
    issue_shadow_token,
    validate_runtime_token,
    validate_sandbox_court_token,
)
from sol_sovereign_runtime import (
    SovereignRuntimeCommand,
    SovereignRuntimePolicy,
    build_sovereign_runtime,
    execute_sandbox_runtime_command,
)
from sol_synchronized_sequencer_commit import (
    SequencerCommitVote,
    build_synchronized_commit_intent,
    collect_synchronized_commit_votes,
    evaluate_synchronized_commit_barrier,
)
from sol_temporal_cadence import CadenceWindow, build_temporal_cadence_profile
from sol_transaction_cadence_epoch import (
    CadenceConsensusCheckpoint,
    commit_shadow_cadence_epoch,
    evaluate_cadence_commit_barrier,
    register_cadence_checkpoint,
    start_transaction_cadence_epoch,
    verify_tick_aligned_cadence_epoch,
)
from sol_waveguide_boundary import (
    PMLBoundaryConfig,
    PMLBoundaryState,
    build_pml_absorption_mask,
    validate_pml_feedback_adjustment,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_cadence_entangled_feedback_governance_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for thm in (
        "AMB.SOL.CadenceEntangledFeedbackGovernance.sol_omega_cadence_skew_diameter_and_sync_collapse",
        "AMB.SOL.CadenceEntangledFeedbackGovernance.sol_omega_cadence_commit_barrier_tick_alignment_soundness",
        "AMB.SOL.CadenceEntangledFeedbackGovernance.sol_omega_cross_tick_cadence_skew_rejected_witness",
        "AMB.SOL.CadenceEntangledFeedbackGovernance.sol_omega_entangled_propagation_and_unanimous_sequencer_barrier_soundness",
        "AMB.SOL.CadenceEntangledFeedbackGovernance.sol_omega_non_approve_hold_vote_rejected_witness",
        "AMB.SOL.CadenceEntangledFeedbackGovernance.sol_omega_entangled_epoch_state_hash_agreement_soundness",
        "AMB.SOL.CadenceEntangledFeedbackGovernance.sol_omega_multiaxis_entangled_feedback_lyapunov_contraction",
        "AMB.SOL.CadenceEntangledFeedbackGovernance.sol_omega_pml_passive_energy_damping_bounds",
        "AMB.SOL.CadenceEntangledFeedbackGovernance.sol_omega_topological_levelup_dag_acyclic_precedence_and_cycle_impossibility",
        "AMB.SOL.CadenceEntangledFeedbackGovernance.sol_omega_scoped_runtime_token_and_16_gate_governor_invariance",
    ):
        ranger.register_theorem_binding(thm, "audit_cadence_entangled_fb_gov", "sha_cefg")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="LEVEL33_36_CADENCE_ENTANGLED_FEEDBACK_GOVERNANCE_OMEGA_CSM",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract(
                "g_l36", "Levels 33-36 Cadence Entangled Feedback Governance audit", 1, "l36_v1"
            ),
            lean_theorem_full_name=thm,
            target_pass_id="audit_cadence_entangled_fb_gov",
            target_transform_sha256="sha_cefg",
            ast_interface_bits=24,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed for {thm}: {rec.rejection_reason}"
        assert set(rec.axioms_used).issubset(allowed_axioms)

    # All 3 Lakatosian probes catch cross-tick cadence skew / hold votes, over-unity PML, and scope-mismatched tokens
    err_cad_seq = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_cadence_and_hold_vote",
            description="Cross-tick checkpoint skew and hold sequencer vote",
            law_family="cadence_entangled_feedback_governance_scaling",
            lean_proof_tactics="rfl",
            require_tick_aligned_cadence_and_unanimous_sequencers=False,
        )
    )
    assert err_cad_seq is not None and "Seams 33 & 34" in err_cad_seq["reason"]

    err_pml = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_overunity_pml",
            description="Over-unity PML feedback adjustment > 1.0",
            law_family="cadence_entangled_feedback_governance_scaling",
            lean_proof_tactics="rfl",
            require_multiaxis_feedback_and_passive_pml_bounds=False,
        )
    )
    assert err_pml is not None and "Seam 35" in err_pml["reason"]

    err_tok = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_unscoped_token",
            description="Shadow token attempting sandbox_core execution",
            law_family="cadence_entangled_feedback_governance_scaling",
            lean_proof_tactics="rfl",
            require_acyclic_levelup_dag_and_scoped_sandbox_tokens=False,
        )
    )
    assert err_tok is not None and "Seam 36" in err_tok["reason"]


def test_four_hardened_seams_level33_to_36() -> None:
    # Seam 33: Tick-aligned TransactionCadenceEpoch barrier & isolated candidate cadence skew collapse
    profiles = {
        "manifold_0": build_temporal_cadence_profile("manifold_0", 1.0, 0.000),
        "manifold_1": build_temporal_cadence_profile("manifold_1", 1.0, 0.036),
    }
    cg = build_cadence_sync_group(["manifold_0", "manifold_1"], profiles)
    sync_intent = CadenceSyncIntent("INT_SEAM33", ["manifold_0", "manifold_1"], target_skew=0.05)
    sync_plan = plan_multimanifold_cadence_sync(sync_intent, cg)
    sync_rep = execute_shadow_cadence_sync(sync_plan)
    cand_profiles, cand_skew = simulate_candidate_cadence_sync_steps(sync_plan)
    assert abs(sync_rep.global_skew - 0.036) < 1e-9
    assert cand_skew < 1e-9
    assert sync_rep.metadata["candidate_post_sync_skew"] < 1e-9
    assert profiles["manifold_1"].phase_offset == 0.036
    assert verify_candidate_cadence_profile_isolation(profiles, cand_profiles) is True
    assert verify_candidate_cadence_profile_isolation(profiles, profiles) is False

    win = CadenceWindow(0, 8, active=True)
    tx_skew = MultiManifoldTransactionIntent(
        "TX_SKEW",
        ["manifold_0", "manifold_1"],
        metadata={
            "cadence_window": win,
            "rollback_snapshots": True,
            "snapshot_ids": {"manifold_0": "S0", "manifold_1": "S1"},
        },
    )
    ep_skew = start_transaction_cadence_epoch(tx_skew, cg)
    register_cadence_checkpoint(ep_skew, CadenceConsensusCheckpoint("CP0", "manifold_0", 1, True))
    register_cadence_checkpoint(ep_skew, CadenceConsensusCheckpoint("CP1", "manifold_1", 7, True))
    assert evaluate_cadence_commit_barrier(ep_skew) is False
    assert verify_tick_aligned_cadence_epoch(ep_skew) is False
    rep_skew = commit_shadow_cadence_epoch(ep_skew)
    assert rep_skew.success is False
    assert rep_skew.decision.status == "aborted"

    ep_aligned = start_transaction_cadence_epoch(tx_skew, cg)
    register_cadence_checkpoint(ep_aligned, CadenceConsensusCheckpoint("CP0_OK", "manifold_0", 4, True))
    register_cadence_checkpoint(ep_aligned, CadenceConsensusCheckpoint("CP1_OK", "manifold_1", 4, True))
    assert evaluate_cadence_commit_barrier(ep_aligned) is True
    assert verify_tick_aligned_cadence_epoch(ep_aligned) is True
    rep_aligned = commit_shadow_cadence_epoch(ep_aligned)
    assert rep_aligned.success is True
    assert rep_aligned.decision.status == "committed"
    assert rep_aligned.decision.committed_tick == 4

    # Seam 34: Strict unanimous `approve`-only sequencer barrier & state-hash checkpoint agreement
    seq_intent = build_synchronized_commit_intent(["SEQ_0", "SEQ_1"], ep_aligned, ep_aligned)
    hold_votes = collect_synchronized_commit_votes(seq_intent, {"SEQ_0": "approve", "SEQ_1": "hold"})
    abstain_votes = collect_synchronized_commit_votes(seq_intent, {"SEQ_0": "approve", "SEQ_1": "abstain"})
    conflict_votes = [
        SequencerCommitVote("SEQ_0", "approve"),
        SequencerCommitVote("SEQ_0", "reject"),
        SequencerCommitVote("SEQ_1", "approve"),
    ]
    ok_votes = collect_synchronized_commit_votes(seq_intent, {"SEQ_0": "approve", "SEQ_1": "approve"})
    assert evaluate_synchronized_commit_barrier(seq_intent, hold_votes).satisfied is False
    assert evaluate_synchronized_commit_barrier(seq_intent, abstain_votes).satisfied is False
    assert evaluate_synchronized_commit_barrier(seq_intent, conflict_votes).satisfied is False
    assert evaluate_synchronized_commit_barrier(seq_intent, ok_votes).satisfied is True

    prop_intent = build_entangled_propagation_intent(
        ["manifold_0", "manifold_1"],
        "sha_src",
        "sha_dst",
        {"max_phase_drift": 0.05},
    )
    prop_intent.metadata.update(
        {"rollback_snapshots": True, "snapshot_ids": {"manifold_0": "S0", "manifold_1": "S1"}}
    )
    ent_ep_bad = start_entangled_commit_epoch(tx_skew, prop_intent, cg)
    register_entangled_commit_checkpoint(
        ent_ep_bad, EntangledCommitCheckpoint("ECP0", "manifold_0", True, state_hash="sha_101")
    )
    register_entangled_commit_checkpoint(
        ent_ep_bad, EntangledCommitCheckpoint("ECP1", "manifold_1", True, state_hash="sha_202")
    )
    assert evaluate_entangled_commit_barrier(ent_ep_bad).satisfied is False
    assert verify_entangled_epoch_checkpoint_hashes(ent_ep_bad) is False
    assert commit_shadow_entangled_epoch(ent_ep_bad).success is False

    ent_ep_ok = start_entangled_commit_epoch(tx_skew, prop_intent, cg)
    register_entangled_commit_checkpoint(
        ent_ep_ok, EntangledCommitCheckpoint("ECP0_OK", "manifold_0", True, state_hash="sha_101")
    )
    register_entangled_commit_checkpoint(
        ent_ep_ok, EntangledCommitCheckpoint("ECP1_OK", "manifold_1", True, state_hash="sha_101")
    )
    assert evaluate_entangled_commit_barrier(ent_ep_ok).satisfied is True
    assert verify_entangled_epoch_checkpoint_hashes(ent_ep_ok) is True
    assert commit_shadow_entangled_epoch(ent_ep_ok).success is True

    # Seam 35: Simultaneous 3-axis (`phase`, `cadence`, `carrier`) contraction & passive PML ceiling
    fb_pol = EntangledFeedbackLoopPolicy(
        max_steps=4,
        max_phase_adjustment=0.03,
        max_cadence_adjustment=0.03,
        max_carrier_adjustment=0.03,
        max_damping_adjustment=0.015,
        max_pml_absorption_adjustment=0.03,
        max_route_damping_adjustment=0.015,
        abort_thresholds={"max_drift": 0.10, "max_cadence_drift": 0.10, "max_carrier_error": 0.10},
    )
    cal_targets = [EntangledCalibrationTarget("T0", "manifold_0", "manifold_1", "EL_0_1")]
    fb_loop = build_entangled_feedback_loop(cal_targets, fb_pol)
    fb_obs = [
        EntangledCalibrationObservation(
            manifold_id="manifold_0",
            phase_coherence=0.96,
            phase_drift=0.040,
            global_phase_skew=0.036,
            cadence_drift=0.036,
            carrier_phase_error=0.032,
            crosstalk=0.01,
            boundary_reflection=0.01,
            active_mass=1.0,
            lane_timing=0.99,
            pml_effectiveness=0.97,
        )
    ]
    fb_rep = run_shadow_entangled_feedback_loop(fb_loop, fb_obs)
    assert fb_rep.passed_gates is True
    assert fb_rep.result.final_state.drift < 0.010
    assert fb_rep.result.final_state.cadence_drift < 0.010
    assert fb_rep.result.final_state.carrier_error < 0.010

    pml_state = PMLBoundaryState(
        config=PMLBoundaryConfig(32, 6, 0.002, 0.15, 0),
        absorption_mask=build_pml_absorption_mask(32, 6, 0.002, 0.15),
    )
    assert (
        validate_pml_feedback_adjustment(
            pml_state,
            {
                "adjustments": [{"pml_adjustment": 1.15}],
                "policy": {"min_pml_absorption": 0.05, "max_pml_absorption": 1.0},
            },
        )
        is False
    )
    assert (
        validate_pml_feedback_adjustment(
            pml_state,
            {
                "adjustments": [{"pml_adjustment": 0.02}],
                "policy": {"min_pml_absorption": 0.05, "max_pml_absorption": 1.0},
            },
        )
        is True
    )

    # Seam 36: Scoped RuntimeToken validation, acyclic DAG verification & constructive 16-gate governor report
    shadow_tok = issue_shadow_token(RuntimeTokenScope(36, "levelup_step", "shadow_only", False))
    req_sbx_scope = RuntimeTokenScope(36, "levelup_step", "sandbox_core", False)
    assert validate_runtime_token(shadow_tok, req_sbx_scope).validated is False
    assert validate_sandbox_court_token(shadow_tok, req_sbx_scope).validated is False

    court_tok = RuntimeToken(
        token_id="TOK_COURT_SBX_36",
        court_authorization_id="COURT_AUTH_36",
        scope=req_sbx_scope,
        expires_at=time.time() + 300.0,
        ranger_observer_id="Sovereign Runtime Ranger",
        rollback_required=True,
        rollback_reference="SNAP_36",
        active=True,
    )
    assert validate_sandbox_court_token(court_tok, req_sbx_scope).validated is True

    rt_pol = SovereignRuntimePolicy(allow_production_execution=False)
    rt = build_sovereign_runtime(rt_pol)
    rt.active_level = 35
    bad_sbx = execute_sandbox_runtime_command(
        rt,
        SovereignRuntimeCommand("CMD_BAD_SBX", 36, "levelup_step", {}, mode="sandbox"),
        shadow_tok,
        req_sbx_scope,
    )
    assert bad_sbx.success is False

    good_cmd = SovereignRuntimeCommand("CMD_GOOD_SBX", 36, "levelup_step", {}, mode="sandbox")
    good_sbx = execute_sandbox_runtime_command(
        rt,
        good_cmd,
        court_tok,
        req_sbx_scope,
    )
    assert good_sbx.success is True

    seq_steps = [
        LevelUpStep("S35", 35, "Feedback"),
        LevelUpStep("S33", 33, "Cadence"),
        LevelUpStep("S36", 36, "Runtime"),
        LevelUpStep("S34", 34, "Entangled"),
    ]
    seq_deps = [
        LevelUpDependency(dependent_level=34, prerequisite_level=33),
        LevelUpDependency(dependent_level=35, prerequisite_level=34),
        LevelUpDependency(dependent_level=36, prerequisite_level=35),
    ]
    seq = build_levelup_sequence(seq_steps, seq_deps)
    ordered = topological_sort_levelup_steps(seq)
    assert [s.level for s in ordered] == [33, 34, 35, 36]
    assert verify_topological_order_soundness(seq, ordered) is True
    assert verify_topological_order_soundness(seq, list(reversed(ordered))) is False

    gov_pol = RuntimeGovernancePolicy()
    rt_missing_ev = build_sovereign_runtime(rt_pol)
    gov_missing = build_runtime_governance_report(rt_missing_ev, seq, gov_pol)
    assert gov_missing.policy_satisfied is False

    rt_ledger = build_runtime_ledger()
    append_runtime_event(rt_ledger, good_cmd)
    attach_runtime_evidence(rt_ledger, {"evidence_id": "EV_36", "payload": {"status": "passed"}})
    attach_rollback_reference(rt_ledger, {"rollback_id": "SNAP_36", "state_checksum": "sha_36"})
    rt.ledger = rt_ledger
    rt.evidence = {"test_summary": {"status": "passed"}}
    rt.active_token = court_tok
    rt.ranger_observer_id = "Sovereign Runtime Ranger"
    rt.rollback_reference = "SNAP_36"
    gov_ok = build_runtime_governance_report(rt, seq, gov_pol)
    assert gov_ok.policy_satisfied is True


def test_sovereign_ladder_level10_to_36_all_31_rangers_86_court_reviews_burnin_and_6_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaLevel33To36Bridge(synthesis_mode="auto")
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
    ] == list(range(11, 37))
    assert rep.final_sovereign_level == 36

    assert len(rep.ranger_actors) == 31
    assert set(rep.ranger_actors) == {
        "Atomic Commit Ranger",
        "Atomic Consensus Ranger",
        "Boundary Ranger",
        "Cadence Ranger",
        "Calibration Ranger",
        "Carry Ranger",
        "Consensus Ranger",
        "Court Ranger",
        "Entangled Commit Ranger",
        "Entangled Feedback Ranger",
        "Entanglement Ranger",
        "Fabric Ranger",
        "Fabric Synthesis Ranger",
        "GC Ranger",
        "HCAM Ranger",
        "Manifold Sync Ranger",
        "Optimization Ranger",
        "PDM Ranger",
        "Phase Ranger",
        "Pipeline Ranger",
        "Rebalancer Ranger",
        "Relocation Ranger",
        "Reshape Ranger",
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
    assert rep.cadence_ranger_all_packets_ready is True
    assert rep.entangled_commit_ranger_all_packets_ready is True
    assert rep.entangled_feedback_ranger_all_packets_ready is True
    assert rep.sovereign_runtime_ranger_all_packets_ready is True
    assert rep.court_specialized_reviews_count == 86
    assert rep.court_specialized_reviews_all_passed is True
    assert rep.promotion_court_approved is True
    assert rep.runtime_ledger_report.passed_validation is True

    entry_types = {e.entry_type for e in rep.runtime_ledger_report.entries}
    assert "omega_csm_level33_36_cadence_entangled_feedback_governance_execution" in entry_types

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

    # Also verify pure shadow runtime mode reaches Level 36 cleanly without mutations
    rep_shadow = bridge.run(
        runtime_mode="shadow",
        include_full_sol_engine=False,
        burnin_cycles=1,
        run_fault_audit=False,
    )
    assert rep_shadow.final_sovereign_level == 36
    assert rep_shadow.promotion_court_approved is True
    assert rep_shadow.court_specialized_reviews_count == 86
    assert rep_shadow.court_specialized_reviews_all_passed is True


def test_live_260_basin_4_manifold_full_sol_engine_rk4_cadence_entangled_feedback_governance_parity() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    vm = OmegaLogosCadenceEntangledFeedbackGovernanceVM(manifold_count=4, core_count=4)

    rep_fast = vm.run_level33_36_suite(backend="coupled_wavefront_pdm")
    rep_rk4 = vm.run_level33_36_suite(backend="full_sol_engine_rk4")

    assert rep_fast.all_assertions_passed is True
    assert rep_rk4.all_assertions_passed is True
    assert rep_rk4.total_semantic_basins == 260
    assert rep_rk4.reproducibility_hash == rep_fast.reproducibility_hash
    assert rep_rk4.manifold_state_digest == rep_fast.manifold_state_digest
    assert rep_rk4.candidate_cadence_isolated is True
    assert rep_rk4.cross_tick_skew_probe_rejected is True
    assert rep_rk4.hold_vote_probe_rejected is True
    assert rep_rk4.divergent_state_hash_probe_rejected is True
    assert rep_rk4.passive_pml_adjustment_valid is True
    assert rep_rk4.over_unity_pml_probe_rejected is True
    assert rep_rk4.wrong_scope_token_probe_rejected is True
    assert rep_rk4.topological_order_sound is True
    assert rep_rk4.topological_ordered_levels == [33, 34, 35, 36]
    assert rep_rk4.runtime_governance_report.policy_satisfied is True

    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    assert sacred_before == sacred_after
    assert len(sacred_after["sol_engine_sha256"]) == 64
