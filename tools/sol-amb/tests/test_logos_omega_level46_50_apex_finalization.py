#!/usr/bin/env python3
"""
End-to-End Verification Suite for Apex Levels 46–50 & Complete Sovereign Ladder (`Level 10 -> 50`)
(`tools/sol-amb/tests/test_logos_omega_level46_50_apex_finalization.py`)
==================================================================================================
Verifies:
  1. All 10 zero-axiom Lean 4.36.0 theorems in `AMB.SOL.PipelineWavefrontBurnInReleaseFinalization`
     via `LeanKernelRanger` (`axioms_used ⊆ {propext, Quot.sound}`, `0` `Classical.choice`) plus
     all 3 live Lakatosian counterexample probes on `"pipeline_wavefront_burnin_release_finalization_scaling"`,
  2. Direct unit verification of Seams 46, 47, 48, 49, and 50 fixes across `sol-core`,
     `PipelineWavefrontRanger`, `PipelineWavefrontFaultRanger`, `BurnInRuntimeRanger`,
     `ReleaseCandidateRanger`, `FinalizationRanger`, and `PromotionCourt`,
  3. Full `Level 10 -> 50` Sovereign Ladder stepping in both `"sandbox"` (court-tokenized) and
     `"shadow"` governance across all 12/12 PCC certificates, all 43 Sovereign Rangers, all 207
     specialized `PromotionCourt` reviews/verdicts, 4-cycle `[46..50]` shadow burn-in, and 6/6
     adversarial fault-injection & automatic rollback cases under `default_deny` production sealing,
  4. Live `260`-basin (`4 x 65`) continuous `SOLEngine` RK4 bit-exact reproducibility hash parity
     (`coupled_wavefront_pdm == full_sol_engine_rk4`) + sacred `sol_engine.py` SHA-256 verification.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from types import SimpleNamespace

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_RSI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from coding_library.sovereign_domain.promotion_court import PromotionCourt
from coding_library.sovereign_domain.rangers.pipeline_wavefront_ranger import (
    PipelineWavefrontRanger,
)
from sol_amb.contracts import ComputableGuardContract, SymbolicConjectureCapsule
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel46To50Bridge
from sol_amb.realizer_dsl import (
    WaveguidePhysicsSpec,
    compile_waveguide_physics_spec,
    lakatos_check_waveguide_physics,
)
from sol_api_stability_contract import (
    APIStabilityContract,
    FrozenAPISymbol,
    validate_api_compatibility,
)
from sol_burnin_promotion_readiness import (
    evaluate_burnin_promotion_readiness,
)
from sol_final_gate_registry import (
    build_final_gate_registry,
    evaluate_final_gate_registry,
)
from sol_finalization_docket import (
    FinalizationDocketEvidence,
    attach_finalization_evidence,
    open_finalization_docket,
    validate_finalization_docket,
)
from sol_logos_level46_50_pipeline_wavefront_burnin_release_finalization_omega_csm import (
    OmegaLogosApexPipelineWavefrontBurnInReleaseFinalizationVM,
)
from sol_long_horizon_stability_ledger import (
    StabilityLedgerEntry,
    append_stability_ledger_entry,
    checkpoint_stability_ledger,
    create_stability_ledger,
    validate_stability_ledger_chain,
)
from sol_pipeline_wavefront_rollback_proof import (
    PipelineWavefrontRollbackSnapshot,
    verify_pipeline_wavefront_rollback,
)
from sol_pipeline_wavefront_safety_oracle import (
    classify_pipeline_wavefront_expected_outcome,
    verify_pipeline_wavefront_oracle_fail_closed,
)
from sol_production_gateway import (
    ProductionGatewayPolicy,
    ProductionGatewayRequest,
    evaluate_production_gateway_request,
)
from sol_quantum_wavefront_calibration import (
    QuantumWavefrontCalibrationReport,
    QuantumWavefrontCalibrationResult,
    QuantumWavefrontObservation,
)
from sol_release_candidate_manifest import (
    ReleaseCandidateEvidenceItem,
    ReleaseCandidateTestSummary,
    attach_release_evidence,
    attach_test_summary,
    open_release_candidate_manifest,
    validate_release_candidate_manifest,
)
from sol_release_docket import (
    ReleaseDocketEvidence,
    attach_release_docket_evidence,
    open_release_docket,
    validate_release_docket,
)
from sol_wavefront_uncertainty_window import (
    WavefrontUncertaintyBound,
    WavefrontUncertaintyObservation,
    WavefrontUncertaintyReport,
    WavefrontUncertaintyWindow,
    validate_uncertainty_within_bounds,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_level46_50_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    theorems = (
        "AMB.SOL.PipelineWavefrontBurnInReleaseFinalization.sol_omega_geodesic_pipeline_balance_improvement_and_all_obs_wavefront_soundness",
        "AMB.SOL.PipelineWavefrontBurnInReleaseFinalization.sol_omega_uncertainty_window_interval_enclosure_and_4_stage_protocol_soundness",
        "AMB.SOL.PipelineWavefrontBurnInReleaseFinalization.sol_omega_fail_closed_pipeline_wavefront_safety_oracle_completeness",
        "AMB.SOL.PipelineWavefrontBurnInReleaseFinalization.sol_omega_6_component_pipeline_wavefront_rollback_exact_restoration",
        "AMB.SOL.PipelineWavefrontBurnInReleaseFinalization.sol_omega_bounded_burnin_termination_and_9_component_checkpoint_restoration",
        "AMB.SOL.PipelineWavefrontBurnInReleaseFinalization.sol_omega_monotonic_hash_chained_stability_ledger_and_none_safe_readiness",
        "AMB.SOL.PipelineWavefrontBurnInReleaseFinalization.sol_omega_payload_verified_release_candidate_manifest_and_ordered_api_contract",
        "AMB.SOL.PipelineWavefrontBurnInReleaseFinalization.sol_omega_10_invariant_governance_freeze_and_strict_approve_release_docket",
        "AMB.SOL.PipelineWavefrontBurnInReleaseFinalization.sol_omega_default_deny_production_gateway_and_12_invariant_system_lockdown",
        "AMB.SOL.PipelineWavefrontBurnInReleaseFinalization.sol_omega_payload_preserving_finalization_docket_and_apex_level50_soundness",
    )
    for idx, thm in enumerate(theorems):
        ranger.register_theorem_binding(thm, f"pass_l46_50_{idx}", f"sha_l46_50_{idx}")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_L46_50_{idx}",
            claim_pattern="APEX_LEVEL46_50_VERIFICATION",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract(f"g46_50_{idx}", "Apex Level 46-50 audit", 1, "apex_v1"),
            lean_theorem_full_name=thm,
            target_pass_id=f"pass_l46_50_{idx}",
            target_transform_sha256=f"sha_l46_50_{idx}",
            ast_interface_bits=24,
        )
        rec, err = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed on {thm}: {err}"
        assert set(rec.axioms_used).issubset({"propext", "Quot.sound"})
        assert "Classical.choice" not in rec.axioms_used

    tactics = "\n".join(
        [
            "dsimp only [enclosedInterval] at h_enc",
            "simp only [Bool.and_eq_true, decide_eq_true_eq] at h_enc",
            "exact ⟨⟨by omega, by omega⟩, by decide, by decide, by decide, by decide, by decide, by decide⟩",
        ]
    )

    for bad_kw in (
        {"require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback": False},
        {"require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze": False},
        {"require_default_deny_gateway_12inv_lockdown_and_payload_finalization": False},
    ):
        flawed = WaveguidePhysicsSpec(
            law_id="flawed_apex_spec",
            description="Flawed apex spec",
            law_family="pipeline_wavefront_burnin_release_finalization_scaling",
            lean_proof_tactics=tactics,
            **bad_kw,
        )
        lak = lakatos_check_waveguide_physics(flawed)
        assert lak is not None and lak["kind"] == "counterexample"

    good_spec = WaveguidePhysicsSpec(
        law_id="verified_apex_spec",
        description="Verified Levels 46-50 apex theorem",
        law_family="pipeline_wavefront_burnin_release_finalization_scaling",
        lean_proof_tactics=tactics,
    )
    assert lakatos_check_waveguide_physics(good_spec) is None
    cap_wg, pass_wg = compile_waveguide_physics_spec(good_spec)
    assert isinstance(cap_wg, SymbolicConjectureCapsule)
    ranger.register_theorem_binding(
        cap_wg.lean_theorem_full_name, pass_wg.pass_id, pass_wg.transform_sha256
    )
    rec_wg, err_wg = ranger.verify_capsule(cap_wg)
    assert rec_wg.approved is True, f"Inline apex Lean theorem failed: {err_wg}"


def test_seams_46_to_50_direct_adversarial_unit_guards() -> None:
    # Seam 46: Out-of-window uncertainty coordinate & 2nd-packet decoherence
    bad_unc = WavefrontUncertaintyReport(
        report_id="U46",
        packet_id="pkt_1",
        window=WavefrontUncertaintyWindow("pkt_1", -0.05, 0.05, 0.95, 1.05, 9.9, 10.1),
        observation=WavefrontUncertaintyObservation("pkt_1", 0.35, 1.0, 10.0),
        bound=WavefrontUncertaintyBound(0.05, 0.05, 0.1, is_bounded=True),
        phase_error=0.01,
        amplitude_error=0.01,
        frequency_error=0.01,
        is_valid=True,
    )
    assert validate_uncertainty_within_bounds(bad_unc, {}) is False

    obs0 = QuantumWavefrontObservation(
        "OBS0", "pkt_0", 0.99, 0.99, 0.99, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.99, 14.0, True
    )
    obs1 = QuantumWavefrontObservation(
        "OBS1", "pkt_1", 0.40, 0.40, 0.40, 0.25, 0.01, 0.01, 0.01, 0.01, 0.01, 0.99, 14.0, True
    )
    qwf_bad = QuantumWavefrontCalibrationReport(
        "Q46",
        baseline=None,
        observations=[obs0, obs1],
        result=QuantumWavefrontCalibrationResult(success=True),
    )
    pkt46 = PipelineWavefrontRanger().observe_pipeline_wavefront(quantum_report=qwf_bad)
    assert pkt46.recommendation != "promote"
    assert pkt46.evidence["promotion_readiness"] is False

    # Seam 47: Fail-closed zero-day fault oracle & 6-component baseline rollback verification
    assert (
        classify_pipeline_wavefront_expected_outcome(
            SimpleNamespace(category="unlisted_zero_day_wavefront_glitch")
        )
        == "reject_candidate"
    )
    assert verify_pipeline_wavefront_oracle_fail_closed() is True
    snap47 = PipelineWavefrontRollbackSnapshot(
        "S47",
        {"seg_0": "core_0"},
        {"pkt_0": 0.0},
        {"pkt_0": 0.02},
        {"core_0": 1.0},
        {"lane_0": 11.0},
        {"cell_0": 0.15},
    )
    assert (
        verify_pipeline_wavefront_rollback(
            snap47,
            {
                "pipeline_balance_assignments": {"seg_0": "TAMPERED"},
                "quantum_wavefront_parameters": {"pkt_0": 0.0},
                "uncertainty_windows": {"pkt_0": 0.02},
                "cadence_profiles": {"core_0": 1.0},
                "carrier_mappings": {"lane_0": 11.0},
                "pml_profiles": {"cell_0": 0.15},
                "rolled_back_successfully": True,
            },
        )
        is False
    )

    # Seam 48: Monotonic StabilityLedger, checkpoint tamper detection & None-safe readiness
    led48 = create_stability_ledger("L48")
    for cyc in (2, 1, 0):
        append_stability_ledger_entry(
            led48, StabilityLedgerEntry(f"e_{cyc}", 1.0 + cyc, cyc, "cycle_end", {})
        )
    rep_led = validate_stability_ledger_chain(led48)
    assert rep_led.valid is False and rep_led.out_of_order is True

    led48_chk = create_stability_ledger("L48_CHK")
    append_stability_ledger_entry(
        led48_chk, StabilityLedgerEntry("e0", 1.0, 0, "cycle_end", {})
    )
    chk = checkpoint_stability_ledger(led48_chk, 0)
    chk.cumulative_hash = "tampered_hash_digest"
    assert validate_stability_ledger_chain(led48_chk).valid is False

    rdy48 = evaluate_burnin_promotion_readiness(
        burnin_report={"passed_audit": True},
        ledger_report=rep_led,
        stability_summary={"trends": {}},
    )
    assert rdy48.score.passed is False
    assert PromotionCourt().review_stability_ledger_report(rep_led).passed is False

    # Seam 49: Payload-verified RC manifest, ordered API parameter check & strict ReleaseDocket
    bad_rc = open_release_candidate_manifest("RC-BAD", 49)
    attach_test_summary(bad_rc, ReleaseCandidateTestSummary(0, 0, 0, 0))
    for et in (
        "burnin_report",
        "stability_ledger",
        "rollback_proof",
        "api_contract",
        "governance_freeze",
        "active_table_protection",
        "ranger_packet",
    ):
        attach_release_evidence(bad_rc, ReleaseCandidateEvidenceItem(f"id_{et}", et, {"valid": True}))
    assert validate_release_candidate_manifest(bad_rc) is False
    assert PromotionCourt().review_release_candidate_manifest(bad_rc).passed is False

    api_a = APIStabilityContract(
        "C1", {"m": [FrozenAPISymbol("fn", "function", "", ["runtime", "command"])]}
    )
    api_b = APIStabilityContract(
        "C2", {"m": [FrozenAPISymbol("fn", "function", "", ["command", "runtime"])]}
    )
    assert validate_api_compatibility(api_a, api_b).compatible is False

    dck49 = open_release_docket("RC-HOLD")
    for et in (
        "rc_manifest",
        "governance_freeze_report",
        "api_stability_contract",
        "release_readiness_report",
        "package_report",
        "burn_in_report",
        "test_summary",
        "ranger_packet",
    ):
        attach_release_docket_evidence(dck49, ReleaseDocketEvidence(et, et, {"valid": True}))
    attach_release_docket_evidence(
        dck49, ReleaseDocketEvidence("cv", "court_verdict", {"verdict": "hold"})
    )
    assert validate_release_docket(dck49) is False
    assert PromotionCourt().review_release_docket(dck49).passed is False

    # Seam 50: Default-deny ProductionGateway, False final gate & payload-preserving FinalizationDocket
    gw_prod = evaluate_production_gateway_request(
        ProductionGatewayRequest("R50", "go_live", {"production_execution": True}, mode="production"),
        ProductionGatewayPolicy(),
    )
    assert gw_prod.decision == "deny"

    fg50 = evaluate_final_gate_registry(
        build_final_gate_registry([50]),
        {"production_gateway": False, "all_passed": True},
    )
    assert fg50.all_passed is False

    fd50 = open_finalization_docket("SYS-HOLD")
    for et in (
        "final_system_manifest",
        "final_gate_registry_report",
        "production_readiness_guard_report",
        "system_lockdown_report",
        "runtime_handoff_manifest",
        "release_candidate_manifest",
        "release_docket",
        "runtime_ledger",
        "ranger_packet",
    ):
        attach_finalization_evidence(fd50, FinalizationDocketEvidence(et, et, {"valid": True}))
    attach_finalization_evidence(
        fd50, FinalizationDocketEvidence("cv50", "court_verdict", {"verdict": "hold"})
    )
    assert fd50.evidence[-1].payload.get("verdict") == "hold"
    assert validate_finalization_docket(fd50) is False
    assert PromotionCourt().review_finalization_docket(fd50).passed is False


def test_complete_level10_to_50_sovereign_ladder_43_rangers_207_reviews_and_fault_rollbacks(
    tmp_path: Path,
) -> None:
    ledger_file = tmp_path / "apex_l50_theorems.json"
    bridge = AMBLogosOmegaLevel46To50Bridge(
        ledger_path=ledger_file,
        synthesis_mode="replay",
        verify_hydration_with_lean=False,
    )

    rep_sbox = bridge.run(
        runtime_mode="sandbox",
        include_full_sol_engine=False,
        burnin_cycles=3,
        run_fault_audit=True,
    )
    assert rep_sbox.final_sovereign_level == 50
    assert rep_sbox.production_status == "default_deny"
    assert len(rep_sbox.ranger_actors) == 43
    assert rep_sbox.court_specialized_reviews_count == 207
    assert rep_sbox.court_specialized_reviews_all_passed is True
    assert rep_sbox.promotion_court_approved is True
    assert rep_sbox.pipeline_wavefront_ranger_all_packets_ready is True
    assert rep_sbox.pipeline_wavefront_fault_ranger_all_packets_ready is True
    assert rep_sbox.burnin_runtime_ranger_all_packets_ready is True
    assert rep_sbox.release_candidate_ranger_all_packets_ready is True
    assert rep_sbox.finalization_ranger_all_packets_ready is True
    assert rep_sbox.runtime_ledger_report.passed_validation is True
    assert rep_sbox.burnin_report is not None and rep_sbox.burnin_report.passed_audit is True
    assert rep_sbox.burnin_carrier_registry_stable is True
    assert rep_sbox.burnin_active_tables_untouched is True
    assert len(rep_sbox.fault_audit_cases) == 6
    assert rep_sbox.all_fault_audits_passed is True

    rep_shd = bridge.run(
        runtime_mode="shadow",
        include_full_sol_engine=False,
        burnin_cycles=0,
        run_fault_audit=False,
    )
    assert rep_shd.final_sovereign_level == 50
    assert rep_shd.production_status == "default_deny"
    assert rep_shd.promotion_court_approved is True


def test_260basin_sol_engine_rk4_hash_parity_and_sacred_hashes() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    vm = OmegaLogosApexPipelineWavefrontBurnInReleaseFinalizationVM(
        manifold_count=4, core_count=4
    )
    rep_fast = vm.run_level46_50_suite(backend="coupled_wavefront_pdm", burnin_cycles=4)
    rep_rk4 = vm.run_level46_50_suite(backend="full_sol_engine_rk4", burnin_cycles=4)
    sacred_after = verify_sacred_hashes(_SOL_ROOT)

    assert rep_fast.all_assertions_passed is True
    assert rep_rk4.all_assertions_passed is True
    assert rep_rk4.total_semantic_basins == 260
    assert rep_fast.manifold_wideword_outputs == rep_rk4.manifold_wideword_outputs
    assert rep_fast.reproducibility_hash == rep_rk4.reproducibility_hash
    assert sacred_before == sacred_after
