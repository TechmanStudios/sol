#!/usr/bin/env python3
"""
Tests for Omega (ω) CSM & Full-Stack SOL-Waveguide RC2 Deep Dive
(`tools/sol-amb/tests/test_omega_waveguide_deep_dive.py`)
================================================================
Covers:
  1. All 8 empirical Omega CSM & Micro-ISA v0/v1 Lakatosian counterexample probes
     (`PSTORE_WO` write-clobber, leaked arm-local flags, overlapping memory-shard RAW hazard,
      `clear_on_recv=True` duplicate receive conflict, `route_mask=0` disabled route,
      live `SOLEngine` RK4 unreduced `w0=M*omega^2` detuning, `WaveguideBoundary` over-unity
      PML amplification blowup, and split-quadrature carrier relocation collision) + TCB
     confinement against `AMB.SOL.OmegaWaveguide` / `sol_omega_`.
  2. Multi-pass `SOL-WAVEGUIDE-RC2` governed compiler invocation, `WaveguideExecutionTraceLedger`,
     deterministic pass replay verification (`verify_pcc_waveguide_governed_pass_replay`),
     session verification (`verify_pcc_waveguide_compiler_session`), frozen `RC1` rejection,
     tamper detection, shadow-only immutability, and PCC cost-model autotuner ranking.
  3. Full 7-theorem / 11-workload discovery session, 2-stage Ontological Tension collapse
     (`Ξ_t : 6.60 -> 2.20 -> 0.00`), Lean 4.36.0 zero-custom-axiom audit, and 0-LLM cold boot.
  4. Live Gemini 4 (`gemini-4-carbon` / `gemini-4-neon`) Omega CSM Phase 3 Genesis synthesis smoke test.
"""

from __future__ import annotations

import math
import os
import sys
from dataclasses import replace
from pathlib import Path

import pytest

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_waveguide_compiler_pass_admission import build_proof_carrying_pass_certificate
from sol_waveguide_governed_compiler_invocation import (
    build_waveguide_governed_compiler_invocation_request,
    execute_pcc_waveguide_governed_compiler_invocation,
)
from sol_waveguide_governed_compiler_session_verifier import verify_pcc_waveguide_compiler_session
from sol_waveguide_governed_pass_replay import verify_pcc_waveguide_governed_pass_replay
from sol_waveguide_kernel_cost_model import (
    build_pcc_waveguide_candidate_form,
    select_pcc_waveguide_execution_form,
)

from sol_amb.demo_waveguide_pcc_loop import build_waveguide_replay_script
from sol_amb.lean_kernel_ranger import ALLOWED_FOUNDATIONAL_AXIOMS, LeanKernelRanger
from sol_amb.llm_synthesizer import LLMConjectureSynthesizer, ScriptedReplayLLMBackend, SolLLMBackend
from sol_amb.realizer_dsl import (
    WaveguidePhysicsSpec,
    compile_waveguide_physics_spec,
    lakatos_check_waveguide_physics,
    sanitize_confined_tactics,
)
from sol_amb.waveguide_inventor import AMBWaveguidePassRegistry, AMBWaveguideRSISession


def test_omega_waveguide_all_8_lakatos_counterexamples_and_tcb_confinement() -> None:
    """
    Verifies all 8 empirical Lakatosian counterexample probes across the 4 new
    Omega CSM & Micro-ISA v0/v1 waveguide theorem families plus TCB confinement.
    """
    # 1. Branch-diamond untaken PSTORE_WO memory corruption
    e1 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_pstore",
            description="Allows untaken arm STORE",
            law_family="branch_diamond_predication_lowering",
            lean_proof_tactics="cases cond <;> rfl",
            forbid_predicated_memory_stores=False,
        )
    )
    assert e1 is not None and e1["kind"] == "counterexample"
    assert "forbid_predicated_memory_stores=true" in e1["reason"]

    # 2. Branch-diamond externally visible arm-local flag leak
    e2 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_flag_leak",
            description="Ignores externally visible arm carry flag",
            law_family="branch_diamond_predication_lowering",
            lean_proof_tactics="cases cond <;> rfl",
            require_dead_arm_flags=False,
        )
    )
    assert e2 is not None and e2["kind"] == "counterexample"
    assert "require_dead_arm_flags=true" in e2["reason"]

    # 3. Superblock overlapping static memory-shard RAW hazard
    e3 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_shard_overlap",
            description="Batches overlapping STORE/LOAD in same wavefront",
            law_family="superblock_wavefront_hazard_commutativity",
            lean_proof_tactics="rfl",
            enforce_raw_war_waw_and_shard_disjointness=False,
        )
    )
    assert e3 is not None and e3["kind"] == "counterexample"
    assert "enforce_raw_war_waw_and_shard_disjointness=true" in e3["reason"]

    # 4. Micro-ISA v1 channel duplicate destructive receive conflict
    e4 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_dup_recv",
            description="Allows duplicate RECV under clear_on_recv=True",
            law_family="v1_channel_kernel_fusion",
            lean_proof_tactics="rfl",
            forbid_duplicate_clear_on_recv_channel=False,
        )
    )
    assert e4 is not None and e4["kind"] == "counterexample"
    assert "CHANNEL_ROUTE_CONFLICT" in e4["reason"]

    # 5. Micro-ISA v1 channel disabled route_mask=0 trap
    e5 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_zero_mask",
            description="Allows WG_CHAN_ROUTE with route_mask=0",
            law_family="v1_channel_kernel_fusion",
            lean_proof_tactics="rfl",
            require_nonzero_route_mask=False,
        )
    )
    assert e5 is not None and e5["kind"] == "counterexample"
    assert "require_nonzero_route_mask=true" in e5["reason"]

    # 6. Omega CSM coupled SOLEngine RK4 resonator unreduced w0 = M * omega^2 detuning
    e6 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_unreduced_w0",
            description="Uses unreduced w0 = M * omega^2 instead of (M/2) * omega^2",
            law_family="omega_csm_pml_carrier_relocation_genesis",
            lean_proof_tactics="rfl",
            lean_bridge_tactics="rfl",
            use_reduced_mass_resonator_tuning=False,
        )
    )
    assert e6 is not None and e6["kind"] == "counterexample"
    assert "sqrt(2)*omega" in e6["reason"]

    # 7. WaveguideBoundary over-unity PML damping energy amplification blowup
    e7 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_pml_gamma",
            description="Allows boundary_gamma = 2.2 > 1.0",
            law_family="omega_csm_pml_carrier_relocation_genesis",
            lean_proof_tactics="rfl",
            lean_bridge_tactics="rfl",
            enforce_subunity_pml_damping=False,
        )
    )
    assert e7 is not None and e7["kind"] == "counterexample"
    assert "enforce_subunity_pml_damping=true" in e7["reason"]

    # 8. Split-quadrature PDM carrier relocation collision
    e8 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_split_quad",
            description="Splits sin/cos quadrature pair across colliding target lane",
            law_family="omega_csm_pml_carrier_relocation_genesis",
            lean_proof_tactics="rfl",
            lean_bridge_tactics="rfl",
            preserve_quadrature_pair_relocation=False,
        )
    )
    assert e8 is not None and e8["kind"] == "counterexample"
    assert "preserve_quadrature_pair_relocation=true" in e8["reason"]

    # 9. TCB tactic confinement blocks `AMB.SOL.OmegaWaveguide` and `sol_omega_` shortcuts
    with pytest.raises(ValueError, match="Forbidden declaration/escape token"):
        sanitize_confined_tactics("exact AMB.SOL.OmegaWaveguide.sol_omega_predicated_diamond_sound")
    with pytest.raises(ValueError, match="Forbidden declaration/escape token"):
        sanitize_confined_tactics("apply sol_omega_pml_lyapunov_contraction")


def test_rc2_multipass_session_trace_ledger_replay_verifier_and_cost_autotuner() -> None:
    """
    Verifies multi-pass `SOL-WAVEGUIDE-RC2` governed compiler sessions, deterministic
    trace-ledger replay, session verification, `RC1` freeze blocking, production-mutation
    blocking, tamper detection, and PCC cost-model autotuner policy selection.
    """
    spec_pred = WaveguidePhysicsSpec(
        law_id="test_pred_select",
        description="Store-free dead-flag diamond predication",
        law_family="branch_diamond_predication_lowering",
        lean_proof_tactics="cases cond <;> rfl",
    )
    spec_sched = WaveguidePhysicsSpec(
        law_id="test_sched_wf",
        description="Disjoint shard wavefront commutativity",
        law_family="superblock_wavefront_hazard_commutativity",
        lean_proof_tactics="dsimp only [execLoad, execStore, execParallelStoreLoad, updS]\nsimp only [h_disj, Bool.false_eq_true, ite_false]",
    )
    ranger = LeanKernelRanger()
    reg = AMBWaveguidePassRegistry()
    for sp in (spec_pred, spec_sched):
        cap, wp = compile_waveguide_physics_spec(sp)
        ranger.register_theorem_binding(cap.lean_theorem_full_name, wp.pass_id, wp.transform_sha256)
        k_rec, _ = ranger.verify_capsule(cap)
        assert k_rec.approved
        reg.admit_pcc_pass(cap, wp, k_rec, utility_score=2.5, utility_threshold=0.15, utility_promoted=True)

    pass_seq = [e.compiled_pass.pass_id for e in reg.entries]
    certs = {e.compiled_pass.pass_id: e.certificate for e in reg.entries}
    handlers = {e.compiled_pass.pass_id: e.compiled_pass.execute_fn for e in reg.entries}
    shas = {e.compiled_pass.pass_id: e.compiled_pass.transform_sha256 for e in reg.entries}
    payload = {
        "workload_kind": "superblock_wavefront_program",
        "width": 64,
        "instructions": [
            ["MOV", "R1", 10],
            ["MOV", "R2", 20],
            ["STORE", "R1", 4],
            ["STORE", "R2", 8],
            ["HALT"],
        ],
    }

    # 1. Valid RC2 multi-pass session -> invocation_verified + replay_report_verified + session_verified
    req_rc2 = build_waveguide_governed_compiler_invocation_request(
        rc_id="SOL-WAVEGUIDE-RC2",
        compiler_profile="FULL_SAFE_OPTIMIZED",
        requested_pass_sequence=pass_seq,
        input_payload=payload,
    )
    inv_rec, ledger, replay_rep, exec_recs, final_out = execute_pcc_waveguide_governed_compiler_invocation(
        request=req_rc2,
        certificates_by_pass=certs,
        handlers_by_pass=handlers,
        handler_sha256_by_pass=shas,
        input_payload=payload,
    )
    assert inv_rec.invocation_status == "invocation_verified"
    assert inv_rec.executed_pass_count == 2
    assert inv_rec.rejected_pass_count == 0
    assert replay_rep.replay_report_status == "replay_report_verified"
    assert final_out.get("enable_verified_wavefront_scheduling") is True
    sess_case, sess_ok, _ = verify_pcc_waveguide_compiler_session(
        inv_rec, ledger, replay_rep, exec_recs, req_rc2.invocation_request_digest
    )
    assert sess_ok is True
    assert sess_case.session_verification_status == "session_verified"

    # 2. Frozen RC1 blocks multi-pass PCC session (`invocation_rejected_verified` -> `session_rejection_verified`)
    req_rc1 = build_waveguide_governed_compiler_invocation_request(
        rc_id="SOL-WAVEGUIDE-RC1",
        compiler_profile="FULL_SAFE_OPTIMIZED",
        requested_pass_sequence=pass_seq,
        input_payload=payload,
    )
    inv_rc1, led_rc1, rep_rc1, recs_rc1, _ = execute_pcc_waveguide_governed_compiler_invocation(
        request=req_rc1,
        certificates_by_pass=certs,
        handlers_by_pass=handlers,
        handler_sha256_by_pass=shas,
        input_payload=payload,
    )
    assert inv_rc1.invocation_status == "invocation_rejected_verified"
    assert inv_rc1.executed_pass_count == 0
    assert inv_rc1.rejected_pass_count == 2
    case_rc1, ok_rc1, _ = verify_pcc_waveguide_compiler_session(
        inv_rc1, led_rc1, rep_rc1, recs_rc1, req_rc1.invocation_request_digest
    )
    assert ok_rc1 is True
    assert case_rc1.session_verification_status == "session_rejection_verified"

    # 3. Production-mutation request strictly blocked (`invocation_blocked`)
    req_mut = build_waveguide_governed_compiler_invocation_request(
        rc_id="SOL-WAVEGUIDE-RC2",
        compiler_profile="FULL_SAFE_OPTIMIZED",
        requested_pass_sequence=pass_seq,
        production_mutation_requested=True,
        input_payload=payload,
    )
    inv_mut, _, _, _, _ = execute_pcc_waveguide_governed_compiler_invocation(
        request=req_mut,
        certificates_by_pass=certs,
        handlers_by_pass=handlers,
        handler_sha256_by_pass=shas,
        input_payload=payload,
    )
    assert inv_mut.invocation_status == "invocation_blocked"
    assert "COMPILER_INVOCATION_PRODUCTION_MUTATION_FORBIDDEN" in inv_mut.reason_codes

    # 4. Tampered handler output fails deterministic replay verification (`replay_report_failed`)
    tampered_handlers = dict(handlers)
    tampered_handlers[pass_seq[1]] = lambda _p: {"tampered": True}
    bad_replay = verify_pcc_waveguide_governed_pass_replay(
        trace_ledger=ledger,
        execution_records_by_digest={r.execution_record_digest: r for r in exec_recs},
        certificates_by_pass=certs,
        handlers_by_pass=tampered_handlers,
        handler_sha256_by_pass=shas,
        input_payloads_by_digest={req_rc2.input_payload_digest: payload},
    )
    assert bad_replay.replay_report_status == "replay_report_failed"
    assert bad_replay.failed_replay_count >= 1

    # 5. PCC Cost-Model Autotuner rejects uncertified/tampered optimized forms and selects certified form
    bad_cert = replace(reg.entries[0].certificate, kernel_approved=False)
    candidates = [
        build_pcc_waveguide_candidate_form(
            form_id="raw_strict",
            profile_id="RAW_STRICT",
            simulated_cycles=100,
            wavefront_count=20,
            barrier_count=4,
            certificates=[],
        ),
        build_pcc_waveguide_candidate_form(
            form_id="full_safe_optimized",
            profile_id="FULL_SAFE_OPTIMIZED",
            simulated_cycles=10,  # Fast, but certificate is invalid!
            wavefront_count=3,
            barrier_count=1,
            certificates=[bad_cert],
        ),
        build_pcc_waveguide_candidate_form(
            form_id="channel_kernelized",
            profile_id="V1_CANDIDATE_EXPERIMENTAL",
            simulated_cycles=25,  # Valid Lean 4 PCC certificates!
            wavefront_count=5,
            barrier_count=1,
            certificates=list(certs.values()),
            recognized_kernels=2,
        ),
    ]
    assert candidates[1]["safe"] is False
    dec_opt = select_pcc_waveguide_execution_form(
        program=[], candidates=candidates, policy_name="LOWEST_SIMULATED_CYCLES"
    )
    assert dec_opt["selected_form_id"] == "channel_kernelized"
    dec_strict = select_pcc_waveguide_execution_form(
        program=[], candidates=candidates, policy_name="STRICT_ONLY"
    )
    assert dec_strict["selected_form_id"] == "raw_strict"


def test_omega_waveguide_7_theorem_session_end_to_end_and_cold_boot_hydration(
    tmp_path: Path,
) -> None:
    """
    Runs all 7 Waveguide & Omega CSM theorem discoveries across all 11 workloads,
    verifying the 2-stage Ontological Tension cascade (`6.60 -> 2.20 -> 0.00`),
    shadow-only carrier relocation, multi-pass `RC2` session verification, and 0-LLM cold boot.
    """
    ledger_file = tmp_path / "omega_waveguide_7_theorems.json"
    backend_1 = ScriptedReplayLLMBackend(
        build_waveguide_replay_script(include_omega_deep_stack=True),
        model_label="gemini-4-carbon (replay)",
    )
    session_1 = AMBWaveguideRSISession(
        backend=backend_1,
        max_repair_rounds=3,
        persist_ledger_path=ledger_file,
        enable_persistence=True,
        session_id="TEST-OMEGA-WG-1",
        include_omega_deep_stack=True,
    )
    rep_1 = session_1.run()

    assert rep_1.hydrated_from_disk == 0
    assert rep_1.persisted_new_count == 7
    assert len(rep_1.admissions) == 7
    assert all(a.promoted for a in rep_1.admissions)
    assert all(
        a.kernel_receipt.approved
        and set(a.kernel_receipt.axioms_used).issubset(ALLOWED_FOUNDATIONAL_AXIOMS)
        for a in rep_1.admissions
    )
    # 2-stage Ontological Tension collapse: 6.60 -> 2.20 (after PDM closure) -> 0.00 (after Omega CSM Genesis)!
    assert rep_1.xi_before_genesis > 6.0
    assert 2.0 < rep_1.xi_mid_after_pdm_genesis < rep_1.xi_before_genesis
    assert rep_1.xi_after_genesis == 0.0
    assert rep_1.verdict_equivalence_100pct is True
    assert rep_1.value_equivalence_100pct is True
    assert rep_1.rc2_all_decisions_valid is True
    assert rep_1.rc2_session_verified is True
    assert rep_1.rc2_replay_verified is True
    assert rep_1.autotuner_selected_form == "channel_kernelized"
    assert len(rep_1.rc2_certificates) == 7

    # Shadow-only Sovereign Runtime check on Omega CSM relocation workloads
    omega_pos = rep_1.per_query_after["wg10_omega_csm_hotspot_pml_resonator_relocation"]
    assert omega_pos.passed is True
    assert omega_pos.result_summary["demodulated_value"] == 0x1122334455667788
    assert omega_pos.result_summary["executed_in_shadow"] is True
    assert omega_pos.result_summary["active_tables_overwritten"] is False

    omega_doomed = rep_1.per_query_after["wg11_omega_csm_detuned_pml_escape"]
    assert omega_doomed.passed is False
    assert omega_doomed.physical_wave_or_stage_ops == 0

    for qid, telem in rep_1.per_query_after.items():
        assert len(telem.rc2_execution_digest) == 64, f"Missing RC2 execution digest on {qid}"

    # Cold-boot hydration of all 7 theorems with 0 LLM calls!
    zero_backend = ScriptedReplayLLMBackend([], model_label="gemini-4-carbon (must-not-call)")
    session_2 = AMBWaveguideRSISession(
        backend=zero_backend,
        persist_ledger_path=ledger_file,
        enable_persistence=True,
        verify_persisted_in_lean=True,
        session_id="TEST-OMEGA-WG-2",
        include_omega_deep_stack=True,
    )
    assert session_2.hydration_report.loaded_count == 7
    rep_2 = session_2.run()
    assert len(zero_backend.calls) == 0
    assert rep_2.post_pcc_physical_ops == rep_1.post_pcc_physical_ops
    assert rep_2.rc2_session_verified is True
    assert rep_2.rc2_replay_verified is True


def test_live_gemini4_omega_csm_genesis_synthesis_smoke() -> None:
    """
    Live Gemini 4 (`gemini-4-carbon` / `gemini-4-neon`) smoke test synthesizing and proving
    Phase 3 `omega_csm_pml_carrier_relocation_genesis` (`OmegaResonatorPMLSpec` reduced-mass
    resonance + PML Lyapunov contraction bridge) in `Lean 4.36.0` and admitting it to `SOL-WAVEGUIDE-RC2`.
    """
    env_file = _SOL_ROOT / ".env"
    has_key = bool(os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY"))
    if not has_key and env_file.exists():
        has_key = "GOOGLE_API_KEY=" in env_file.read_text(encoding="utf-8", errors="ignore")
    if not has_key:
        pytest.skip("No Gemini API key configured for live Omega CSM Genesis synthesis test.")

    ranger = LeanKernelRanger()
    synth = LLMConjectureSynthesizer(
        kernel_ranger=ranger,
        backend=SolLLMBackend(),
        max_repair_rounds=3,
    )
    already = (
        "wideword_algebraic_compaction",
        "prefix_carry_tree_associativity",
        "branch_diamond_predication_lowering",
        "superblock_wavefront_hazard_commutativity",
        "v1_channel_kernel_fusion",
        "pdm_orthogonal_carrier_closure",
    )
    res = synth.synthesize_waveguide_pass(
        waveguide_traces=[
            {
                "query_id": "wg11_omega_csm_detuned_pml_escape",
                "workload_kind": "omega_csm_fabric_execution",
                "width_bits": 64,
                "resonator_mass": 20.0,
                "resonator_dt": 0.04,
                "relocated_periods": [11.0, 13.0, 19.0, 23.0],
                "pml_boundary_gamma": 1.80,
                "diagnostic_signature": (
                    "Coupled Omega CSM SOLEngine host-battery resonators require reduced-mass tuning "
                    "`2 * w0 = M * omega^2` and sub-unity PML damping `0 <= gamma <= scale` with "
                    "shadow quadrature-paired carrier relocation (`omega_csm_pml_carrier_relocation_genesis`)."
                ),
            }
        ],
        already_admitted_families=already,
        xi_t=2.20,
        entailed_claim_ids=("C-omega-csm-1", "C-omega-csm-2"),
    )
    assert res.succeeded is True
    assert res.spec is not None and res.spec.law_family == "omega_csm_pml_carrier_relocation_genesis"
    assert res.kernel_receipt is not None and res.kernel_receipt.approved is True
    assert set(res.kernel_receipt.axioms_used).issubset(ALLOWED_FOUNDATIONAL_AXIOMS)
    assert all(
        tr.model_used in ("gemini-4-carbon", "gemini-4-neon")
        for tr in res.history
        if tr.model_used
    )
