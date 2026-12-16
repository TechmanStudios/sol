#!/usr/bin/env python3
"""
Verification Suite: Phase 2 Option B — Proof-Carrying Waveguide RC2 & Wideword/PDM Compaction
(`tools/sol-amb/tests/test_waveguide_pcc_synthesis.py`)
=============================================================================================
Tests:
  1. `SOL-WAVEGUIDE-RC1` vs `SOL-WAVEGUIDE-RC2` Proof-Carrying Code (PCC) Governance:
     - Frozen `RC1` blocks valid PCC passes (`PASS_ADMISSION_RC1_PCC_PASS_FORBIDDEN`).
     - `RC2` blocks forged/`sorryAx`/custom-axiom/low-utility/tampered-digest certificates.
     - `execute_pcc_waveguide_governed_pass` blocks handler SHA-256 spoofing.
  2. Live Wideword / PrefixCarry / PDM Lakatosian counterexamples & TCB tactic confinement:
     - Stale ALU `carry` flag clobber on `JC` branch (`preserve_alu_flags=False`),
     - Reversed non-commutative carry composition (`right_to_left_msb_first=False`),
     - Colliding PDM `(period, quadrature)` carriers & sub-0.50 amplitude collapse,
     - TCB confinement blocking `AMB.SOL.Waveguide` / `sol_wg_` shortcuts.
  3. End-to-end `AMBWaveguideRSISession` replay + cold-boot `AMBPersistentTheoremStore`
     hydration (`0` redundant LLM calls on Run 2) + disk tamper rejection.
  4. Live Gemini 4 (`gemini-4-carbon` / `gemini-4-neon`) Waveguide PCC theorem &
     Lean 4.36.0 proof synthesis smoke test admitted into `SOL-WAVEGUIDE-RC2`.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_waveguide_compiler_pass_admission import (
    build_proof_carrying_pass_certificate,
    build_waveguide_pass_admission_request,
    evaluate_pcc_waveguide_pass_admission,
    validate_waveguide_pass_admission_decision,
)
from sol_waveguide_governed_pass_execution import (
    build_waveguide_governed_pass_execution_request,
    execute_pcc_waveguide_governed_pass,
)

from sol_amb.demo_waveguide_pcc_loop import build_waveguide_replay_script
from sol_amb.lean_kernel_ranger import ALLOWED_FOUNDATIONAL_AXIOMS, LeanKernelRanger
from sol_amb.llm_synthesizer import (
    LLMConjectureSynthesizer,
    ScriptedReplayLLMBackend,
    SolLLMBackend,
)
from sol_amb.persistent_store import AMBPersistentTheoremStore
from sol_amb.realizer_dsl import (
    WaveguidePhysicsSpec,
    lakatos_check_waveguide_physics,
    sanitize_confined_tactics,
)
from sol_amb.waveguide_inventor import AMBWaveguideRSISession


def test_waveguide_pcc_rc1_vs_rc2_governance_and_handler_binding() -> None:
    """
    Verifies Proof-Carrying Code admission & execution gates across RC1 and RC2.
    """
    valid_sha = "a" * 64
    valid_cert = build_proof_carrying_pass_certificate(
        pass_id="amb_pcc_prefix_carry_tree_associativity_kogge",
        capsule_id="CAP_WG_PREFIX_KOGGE",
        law_family="prefix_carry_tree_associativity",
        is_genesis=False,
        lean_theorem_full_name="AMB.Synth.WG_kogge.thm_wg",
        lean_version="4.36.0",
        axioms_used=[],
        transform_sha256=valid_sha,
        kernel_approved=True,
        utility_score=3.25,
        utility_threshold=0.15,
        utility_promoted=True,
    )

    # 1. RC1 MUST block dynamic PCC passes even with a valid Lean 4 certificate!
    req_rc1 = build_waveguide_pass_admission_request(
        rc_id="SOL-WAVEGUIDE-RC1",
        requested_pass="amb_pcc_prefix_carry_tree_associativity_kogge",
        requested_profile="FULL_SAFE_OPTIMIZED",
    )
    dec_rc1 = evaluate_pcc_waveguide_pass_admission(req_rc1, valid_cert)
    assert dec_rc1.admission_status == "pass_blocked"
    assert "PASS_ADMISSION_RC1_PCC_PASS_FORBIDDEN" in dec_rc1.reason_codes

    # 2. RC2 admits valid Lean 4 K_0 + PromotionCourt PCC pass!
    req_rc2 = build_waveguide_pass_admission_request(
        rc_id="SOL-WAVEGUIDE-RC2",
        requested_pass="amb_pcc_prefix_carry_tree_associativity_kogge",
        requested_profile="FULL_SAFE_OPTIMIZED",
    )
    dec_rc2 = evaluate_pcc_waveguide_pass_admission(req_rc2, valid_cert)
    assert dec_rc2.admission_status == "pass_admitted"
    assert "PASS_ADMISSION_RC2_PCC_PASS_ADMITTED" in dec_rc2.reason_codes
    assert validate_waveguide_pass_admission_decision(dec_rc2)[0] is True

    # 3. RC2 blocks `sorryAx` or custom axioms!
    sorry_cert = build_proof_carrying_pass_certificate(
        pass_id="amb_pcc_prefix_carry_tree_associativity_kogge",
        capsule_id="CAP_WG_SORRY",
        law_family="prefix_carry_tree_associativity",
        is_genesis=False,
        lean_theorem_full_name="AMB.Synth.WG_sorry.thm_wg",
        lean_version="4.36.0",
        axioms_used=["sorryAx"],
        transform_sha256=valid_sha,
        kernel_approved=True,
        utility_score=3.25,
        utility_threshold=0.15,
        utility_promoted=True,
    )
    dec_sorry = evaluate_pcc_waveguide_pass_admission(req_rc2, sorry_cert)
    assert dec_sorry.admission_status == "pass_blocked"
    assert "PASS_ADMISSION_PCC_AXIOM_VIOLATION" in dec_sorry.reason_codes

    # 4. RC2 blocks unpromoted tautologies (`utility_score < utility_threshold`)!
    taut_cert = build_proof_carrying_pass_certificate(
        pass_id="amb_pcc_prefix_carry_tree_associativity_kogge",
        capsule_id="CAP_WG_TAUT",
        law_family="prefix_carry_tree_associativity",
        is_genesis=False,
        lean_theorem_full_name="AMB.Synth.WG_taut.thm_wg",
        lean_version="4.36.0",
        axioms_used=[],
        transform_sha256=valid_sha,
        kernel_approved=True,
        utility_score=-0.40,
        utility_threshold=0.15,
        utility_promoted=False,
    )
    dec_taut = evaluate_pcc_waveguide_pass_admission(req_rc2, taut_cert)
    assert dec_taut.admission_status == "pass_blocked"
    assert "PASS_ADMISSION_PCC_UTILITY_BELOW_THRESHOLD" in dec_taut.reason_codes

    # 5. Governed execution blocks spoofed Python handler with mismatched SHA-256!
    payload = {"workload_kind": "interlane_prefix_carry", "lane_signals": [[True, False], [False, True]]}
    exec_req = build_waveguide_governed_pass_execution_request(
        rc_id="SOL-WAVEGUIDE-RC2",
        requested_pass="amb_pcc_prefix_carry_tree_associativity_kogge",
        requested_profile="FULL_SAFE_OPTIMIZED",
        input_payload=payload,
        admission_decision_digest=dec_rc2.decision_digest,
        admission_status=dec_rc2.admission_status,
    )
    rec_spoof, out_spoof = execute_pcc_waveguide_governed_pass(
        exec_req,
        pcc_certificate=valid_cert,
        pcc_handler_fn=lambda p: {"spoofed": True},
        handler_transform_sha256="b" * 64,  # Mismatched handler hash!
        admission_decision=dec_rc2,
        input_payload=payload,
    )
    assert rec_spoof.execution_status == "pass_rejected"
    assert rec_spoof.pass_rejected is True
    assert out_spoof is None
    assert "PASS_ADMISSION_PCC_HASH_MISMATCH" in rec_spoof.reason_codes


def test_waveguide_lakatos_counterexamples_and_tcb_confinement() -> None:
    """
    Verifies all 4 live Wideword / PrefixCarry / PDM Lakatosian counterexample traps
    plus TCB tactic confinement against `AMB.SOL.Waveguide` shortcuts.
    """
    # 1. Stale ALU carry flag clobber on `JC` branch
    err_flag = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_mov_flags",
            description="Flag-oblivious MOV replacement",
            law_family="wideword_algebraic_compaction",
            lean_proof_tactics="rfl",
            preserve_alu_flags=False,
        )
    )
    assert err_flag is not None and err_flag["kind"] == "counterexample"
    assert "JC" in err_flag["reason"]

    # 2. Reversed non-commutative Generate-Propagate composition
    err_comm = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_rev_gp",
            description="Reversed lo-compose-hi carry reduction",
            law_family="prefix_carry_tree_associativity",
            lean_proof_tactics="rfl",
            right_to_left_msb_first=False,
        )
    )
    assert err_comm is not None and err_comm["kind"] == "counterexample"
    assert "NON-COMMUTATIVE" in err_comm["reason"]

    # 3. Colliding PDM `(period, quadrature)` carriers
    err_coll = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_pdm_coll",
            description="Duplicate carrier period schedule",
            law_family="pdm_orthogonal_carrier_closure",
            lean_proof_tactics="rfl",
            lean_bridge_tactics="rfl",
            require_distinct_period_quadrature=False,
        )
    )
    assert err_coll is not None and err_coll["kind"] == "counterexample"
    assert "colliding" in err_coll["reason"]

    # 4. Sub-threshold PDM carrier amplitude (`0.40 < 0.50`)
    err_amp = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_pdm_amp",
            description="Sub-threshold carrier amplitude",
            law_family="pdm_orthogonal_carrier_closure",
            lean_proof_tactics="rfl",
            lean_bridge_tactics="rfl",
            min_amplitude_threshold=0.40,
        )
    )
    assert err_amp is not None and err_amp["kind"] == "counterexample"
    assert "0.40 < 0.5" in err_amp["reason"]

    # 5. TCB confinement rejects `AMB.SOL.Waveguide` / `sol_wg_`
    with pytest.raises(ValueError, match="Forbidden declaration/escape token"):
        sanitize_confined_tactics("exact AMB.SOL.Waveguide.sol_wg_prefix_carry_monoid_assoc hi mid lo")


def test_waveguide_pcc_session_end_to_end_and_cold_boot_hydration(tmp_path: Path) -> None:
    """
    Runs full Waveguide PCC discovery + Lakatos repair + Lean 4.36.0 verification +
    `SOL-WAVEGUIDE-RC2` admission + disk persistence, followed by a 0-LLM-call cold boot
    and tamper rejection test.
    """
    ledger_file = tmp_path / "amb_waveguide_pcc.json"

    # --- RUN 1: Cold-start discovery & RC2 admission (3-theorem Option B core subset) ---
    backend_1 = ScriptedReplayLLMBackend(
        build_waveguide_replay_script(include_omega_deep_stack=False),
        model_label="gemini-4-carbon (replay)",
    )
    session_1 = AMBWaveguideRSISession(
        backend=backend_1,
        max_repair_rounds=3,
        persist_ledger_path=ledger_file,
        enable_persistence=True,
        session_id="TEST-WG-RUN1",
        include_omega_deep_stack=False,
    )
    rep_1 = session_1.run()

    assert rep_1.hydrated_from_disk == 0
    assert rep_1.persisted_new_count == 3
    assert len(rep_1.admissions) == 3
    assert all(a.promoted for a in rep_1.admissions)
    assert all(
        a.kernel_receipt.approved
        and set(a.kernel_receipt.axioms_used).issubset(ALLOWED_FOUNDATIONAL_AXIOMS)
        for a in rep_1.admissions
    )
    # Compaction & PDM Genesis each triggered Round-1 Lakatos refutations -> repaired on Round 2!
    assert rep_1.admissions[0].repair_rounds == 2
    assert rep_1.admissions[1].repair_rounds == 1
    assert rep_1.admissions[2].repair_rounds == 2
    assert rep_1.verdict_equivalence_100pct is True
    assert rep_1.value_equivalence_100pct is True
    assert rep_1.rc2_all_decisions_valid is True
    assert len(rep_1.rc2_certificates) == 3
    assert rep_1.xi_before_genesis > 2.0
    assert rep_1.xi_after_genesis == 0.0
    assert rep_1.post_pcc_physical_ops < rep_1.raw_physical_ops // 5
    # Verify non-empty RC2 governed execution digests on all 6 accelerated queries!
    for qid, telem in rep_1.per_query_after.items():
        assert len(telem.rc2_execution_digest) == 64, f"Missing RC2 execution digest on {qid}"

    # --- RUN 2: Cold-boot hydration with ZERO LLM calls ---
    empty_backend_2 = ScriptedReplayLLMBackend([], model_label="gemini-4-carbon (must-not-call)")
    session_2 = AMBWaveguideRSISession(
        backend=empty_backend_2,
        persist_ledger_path=ledger_file,
        enable_persistence=True,
        verify_persisted_in_lean=True,
        session_id="TEST-WG-RUN2",
        include_omega_deep_stack=False,
    )
    assert session_2.hydration_report.loaded_count == 3
    assert session_2.hydration_report.rejected_count == 0
    rep_2 = session_2.run()
    assert len(empty_backend_2.calls) == 0
    assert rep_2.post_pcc_physical_ops == rep_1.post_pcc_physical_ops
    assert rep_2.verdict_equivalence_100pct is True
    assert rep_2.value_equivalence_100pct is True
    assert rep_2.rc2_all_decisions_valid is True

    # --- RUN 3: Disk Tamper Rejection ---
    raw_json = json.loads(ledger_file.read_text(encoding="utf-8"))
    raw_json["entries"][0]["spec"]["preserve_alu_flags"] = False
    ledger_file.write_text(json.dumps(raw_json, indent=2), encoding="utf-8")

    ranger_3 = LeanKernelRanger()
    store_3 = AMBPersistentTheoremStore(ledger_file)
    loaded_3, hyd_3 = store_3.hydrate_waveguide_passes(ranger_3, verify_with_lean_kernel=True)
    assert len(loaded_3) == 2
    assert hyd_3.rejected_count == 1
    assert hyd_3.rejected_entries[0]["reason"] == "ENTRY_INTEGRITY_HASH_MISMATCH"


def test_live_gemini4_waveguide_pcc_synthesis_smoke() -> None:
    """
    Live end-to-end smoke test: calls `gemini-4-carbon` / `gemini-4-neon` (`SolLLMBackend`)
    to synthesize and prove the Kogge-Stone parallel-prefix carry semigroup in `Lean 4.36.0`
    and admit it into `SOL-WAVEGUIDE-RC2`.
    """
    env_file = _SOL_ROOT / ".env"
    has_key = bool(os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY"))
    if not has_key and env_file.exists():
        has_key = "GOOGLE_API_KEY=" in env_file.read_text(encoding="utf-8", errors="ignore")
    if not has_key:
        pytest.skip("No Gemini API key configured for live Waveguide PCC synthesis test.")

    ranger = LeanKernelRanger()
    synthesizer = LLMConjectureSynthesizer(
        kernel_ranger=ranger,
        backend=SolLLMBackend(),
        max_repair_rounds=3,
    )
    prefix_trace = [
        {
            "query_id": "wg03_interlane_64bit_prefix_carry_batch",
            "workload_kind": "interlane_prefix_carry",
            "width_bits": 64,
            "lanes_per_word": 8,
            "batch_words": 28,
            "sequential_ripple_stages": 224,
            "op_budget": 190,
            "diagnostic_signature": (
                "64-bit 8-lane inter-lane carry resolution executing sequential O(L) ripple stages "
                "exceeds budget; requires associative MSB-left `(hi ∘ lo)` Generate-Propagate monoid "
                "proof (`prefix_carry_tree_associativity`) to unlock O(log2 L) Kogge-Stone parallel reduction."
            ),
        }
    ]
    res = synthesizer.synthesize_waveguide_pass(
        waveguide_traces=prefix_trace,
        already_admitted_families=(),
        xi_t=0.6,
        entailed_claim_ids=("C-wg-prefix-live",),
    )
    assert res.succeeded is True, f"Live Gemini 4 Waveguide PCC synthesis failed: {res.history}"
    assert res.spec is not None and res.spec.law_family == "prefix_carry_tree_associativity"
    assert res.kernel_receipt is not None and res.kernel_receipt.approved is True
    assert set(res.kernel_receipt.axioms_used).issubset(ALLOWED_FOUNDATIONAL_AXIOMS)
    for turn in res.history:
        assert turn.model_used in ("gemini-4-carbon", "gemini-4-neon")
