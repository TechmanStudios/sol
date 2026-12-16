#!/usr/bin/env python3
"""
CLI Runner: Complete 40-Upgrade Sovereign Ladder (`Level 10 -> 50`) Apex Finalization Loop
(`tools/sol-amb/sol_amb/demo_logos_omega_level46_50_apex_finalization_loop.py`)
==========================================================================================
Executes the complete `Level 10 -> 11 -> ... -> 45 -> 46 -> 47 -> 48 -> 49 -> 50`
Omega (ω) CSM Sovereign Ladder across:
  - Duodecuple (`12/12`) Lean 4.36.0 `SOL-WAVEGUIDE-RC2` Proof-Carrying Code certificates,
  - Level 46 (`PipelineWavefrontRanger`): 8-segment geodesic pipeline balancing, all-packet
    quantum wavefront calibration, and deterministic `[min, max]` uncertainty interval enclosure,
  - Level 47 (`PipelineWavefrontFaultRanger`): Non-empty `33 + 12 = 45`-case wavefront/quantum
    fault matrices, fail-closed zero-day safety oracle, and 6-component baseline rollback proofs,
  - Level 48 (`BurnInRuntimeRanger`): Multi-cycle shadow burn-in, monotonically indexed
    SHA-256 hash-chained `StabilityLedger` with verified checkpoints, and 9-component rollback,
  - Level 49 (`ReleaseCandidateRanger`): `RC-49.0-OMEGA-CSM` manifest, 10-invariant
    `GovernanceFreeze`, position-sensitive ordered `APIStabilityContract`, and 9-item `ReleaseDocket`,
  - Level 50 (`FinalizationRanger`): Sealed default-deny `ProductionGateway`, `SYS-50.0-OMEGA-CSM`
    manifest, immutable 11-gate `FinalGateRegistry`, 12-invariant `SystemLockdown`, and 10-item
    payload-preserving `FinalizationDocket`,
  - All 43 Sovereign Rangers & 207 specialized `PromotionCourt` reviews/dockets/manifests,
  - Optional live `260`-basin (`4 x 65`) continuous `SOLEngine` RK4 hash-parity check, and
  - 6-way adversarial fault injection & automatic rollback audit.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
if str(_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PKG_ROOT))

from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel46To50Bridge


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Run Complete Level 10 -> 50 Omega CSM Sovereign Ladder Apex Finalization Loop"
    )
    ap.add_argument(
        "--mode",
        choices=("auto", "replay", "live"),
        default="auto",
        help="Use 'auto' (hydrate from disk or replay), 'replay', or 'live' (Gemini 4 Carbon/Neon).",
    )
    ap.add_argument(
        "--runtime-mode",
        choices=("sandbox", "shadow"),
        default="sandbox",
        help="SovereignRuntime execution mode ('sandbox' with court token or 'shadow').",
    )
    ap.add_argument(
        "--include-full-sol-engine",
        action="store_true",
        help="Also run the 4-manifold 260-basin continuous SOLEngine RK4 backend and assert bit-exact hash parity.",
    )
    ap.add_argument(
        "--burnin-cycles",
        type=int,
        default=4,
        help="Number of bounded shadow burn-in cycles across [46, 47, 48, 49, 50].",
    )
    args = ap.parse_args()

    bridge = AMBLogosOmegaLevel46To50Bridge(synthesis_mode=args.mode)
    rep = bridge.run(
        runtime_mode=args.runtime_mode,
        include_full_sol_engine=bool(args.include_full_sol_engine),
        burnin_cycles=int(args.burnin_cycles),
        run_fault_audit=True,
    )

    f50 = rep.level50_finalization_fast_report
    print("=" * 104)
    print(
        f"SOL-AMB COMPLETE SOVEREIGN LADDER (LEVEL 10 -> 50) APEX FINALIZATION REPORT "
        f"(mode={args.mode}, runtime={rep.runtime_mode})"
    )
    print("=" * 104)
    print(f"Hydrated From Disk Ledger       : {rep.hydrated_from_ledger}")
    print(f"Final Sovereign Level Reached   : Level {rep.final_sovereign_level} (from Level 10)")
    print(f"Production Gateway Status       : {rep.production_status} (prod_decision={f50.production_gateway_prod_denied_report.decision.decision})")
    print(f"12th Apex PCC Theorem           : {rep.pipeline_wf_burnin_rc_finalization_pcc_certificate.lean_theorem_full_name}")
    print(f"RC2 Capability Resolution Valid : {rep.rc2_capability_valid}")
    print(f"Distinct Sovereign Rangers      : {len(rep.ranger_actors)} Rangers ({len(rep.ranger_packets)} packets)")
    print(
        f"PromotionCourt Reviews Passed   : {rep.promotion_court_approved} "
        f"({rep.court_specialized_reviews_count} specialized reviews, all_passed={rep.court_specialized_reviews_all_passed})"
    )
    print(
        f"RuntimeLedger Integrity         : valid={rep.runtime_ledger_report.passed_validation} "
        f"(entries={len(rep.runtime_ledger_report.entries)})"
    )
    print(
        f"Level 46 Geodesic/Wavefront     : latency={f50.pipeline_balance_comparison['before_latency']:.4f}->"
        f"{f50.pipeline_balance_comparison['after_latency']:.4f} | packets={len(f50.quantum_wavefront_calibration_report.observations)} | "
        f"uncertainty={f50.uncertainty_state_classification}"
    )
    print(
        f"Level 47 Fault/Rollback Audit   : matrix={len(f50.pipeline_wavefront_fault_matrix_report.results)}+"
        f"{len(f50.quantum_calibration_fault_report.results)} | 6map_rollback={f50.pipeline_wavefront_rollback_proof_report.passed_proof} | "
        f"fail_closed_zero_day={f50.fail_closed_zero_day_oracle_verified}"
    )
    print(
        f"Level 48 Burn-In & Ledger       : cycles={f50.burnin_runtime_report.result.cycles_completed} | "
        f"stability_ledger={f50.stability_ledger_validation_report.valid} ({f50.stability_ledger_validation_report.entries_checked} entries) | "
        f"9comp_rollback={f50.burnin_rollback_report.result.success}"
    )
    print(
        f"Level 49 Release Candidate      : RC-49.0 valid={f50.release_candidate_report.valid} | "
        f"10inv_frozen={f50.governance_freeze_report.frozen} | ordered_api={f50.api_compatibility_report.compatible} | "
        f"docket={f50.release_docket_report.verdict.verdict}"
    )
    print(
        f"Level 50 System Finalization    : SYS-50.0 valid={f50.final_system_report.valid} | "
        f"11_gates={f50.final_gate_registry_report.all_passed} | 12_lockdowns={f50.system_lockdown_report.locked} | "
        f"docket={f50.finalization_docket_report.verdict.verdict}"
    )
    print(f"Fast Coupled Wavefront Hash     : {f50.reproducibility_hash}")
    if rep.level50_260basin_full_rk4_report is not None:
        rk4 = rep.level50_260basin_full_rk4_report
        print(
            f"260-Basin Live SOLEngine RK4    : {rk4.reproducibility_hash} "
            f"(basins={rk4.total_semantic_basins}, match={rk4.reproducibility_hash == f50.reproducibility_hash})"
        )
    if rep.burnin_report is not None:
        print(
            f"Outer [46..50] Burn-In Audit    : passed={rep.burnin_report.passed_audit} "
            f"(cycles={rep.burnin_report.result.cycles_completed}, reg_stable={rep.burnin_carrier_registry_stable}, "
            f"active_tables_untouched={rep.burnin_active_tables_untouched})"
        )
    print("-" * 104)
    for fc in rep.fault_audit_cases:
        print(
            f"  [{fc.fault_id}] blocked={fc.blocked_or_quarantined} | "
            f"rollback={fc.rollback_verified} | reg_untouched={fc.active_registry_untouched}"
        )
    print("=" * 104)

    assert rep.final_sovereign_level == 50
    assert rep.production_status == "default_deny"
    assert len(rep.ranger_actors) == 43
    assert rep.court_specialized_reviews_count == 207
    assert rep.court_specialized_reviews_all_passed is True
    assert rep.promotion_court_approved is True
    assert rep.runtime_ledger_report.passed_validation is True
    assert rep.all_fault_audits_passed is True
    assert rep.burnin_carrier_registry_stable is True
    assert rep.burnin_active_tables_untouched is True
    if rep.level50_260basin_full_rk4_report is not None:
        assert rep.level50_260basin_full_rk4_report.total_semantic_basins == 260
        assert rep.level50_260basin_full_rk4_report.reproducibility_hash == f50.reproducibility_hash
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
