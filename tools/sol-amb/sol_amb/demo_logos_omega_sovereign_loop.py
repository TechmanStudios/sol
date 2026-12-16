#!/usr/bin/env python3
"""
CLI Demo: Live `LogosVM` Level 11 & `sol_sovereign_runtime` Omega (ω) CSM Loop
(`tools/sol-amb/sol_amb/demo_logos_omega_sovereign_loop.py`)
==============================================================================
Demonstrates end-to-end execution of the Lean 4.36.0 machine-checked Omega CSM
laws inside `OmegaLogosLevel11VM` and `sol_sovereign_runtime`, patrolled by
`PhaseRanger`, `BoundaryRanger`, `PDMRanger`, and `SovereignRuntimeRanger`
with `PromotionCourt` adjudication, multi-cycle shadow burn-in, and 5-way
adversarial fault-injection & rollback verification.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
for _p in (_PKG_ROOT, _SOL_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_amb.omega_sovereign_bridge import AMBLogosOmegaSovereignBridge
from tools.cloud.job_entrypoint import verify_sacred_hashes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Live LogosVM Level 11 & Sovereign Runtime Omega (ω) CSM Integration"
    )
    parser.add_argument(
        "--mode",
        choices=("auto", "replay", "live"),
        default="auto",
        help="Theorem resolution mode: 'auto' hydrates from ledger or replays, 'live' invokes Gemini 4 (Carbon/Neon).",
    )
    parser.add_argument(
        "--runtime-mode",
        choices=("shadow", "sandbox"),
        default="sandbox",
        help="SovereignRuntimeState execution mode ('shadow' or court-token 'sandbox').",
    )
    parser.add_argument(
        "--include-full-sol-engine",
        action="store_true",
        help="Also run full 17-basin SOLEngine RK4 Level 11 LOAD_16/QUERY_16 verification.",
    )
    parser.add_argument(
        "--burnin-cycles",
        type=int,
        default=5,
        help="Number of bounded shadow burn-in cycles to execute.",
    )
    args = parser.parse_args()

    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    bridge = AMBLogosOmegaSovereignBridge(synthesis_mode=args.mode)
    report = bridge.run(
        runtime_mode=args.runtime_mode,
        include_full_sol_engine=args.include_full_sol_engine,
        burnin_cycles=args.burnin_cycles,
        run_fault_audit=True,
    )
    sacred_after = verify_sacred_hashes(_SOL_ROOT)

    print("=" * 100)
    print(
        f"LOGOSVM LEVEL 11 & SOVEREIGN RUNTIME OMEGA (ω) CSM INTEGRATION "
        f"(mode={args.mode}, runtime={report.runtime_mode})"
    )
    print("=" * 100)
    print(f"Hydrated From Disk Ledger   : {report.hydrated_from_ledger}")
    print(
        f"PCC Certificate             : {report.pcc_certificate.certificate_id} "
        f"(digest={report.pcc_certificate.certificate_digest[:16]}...)"
    )
    print(
        f"Lean 4.36.0 Theorem         : {report.pcc_certificate.lean_theorem_full_name} "
        f"(axioms={report.pcc_certificate.axioms_used})"
    )
    print(
        f"RC2 Runtime Capability      : {report.rc2_capability_resolution.capability_status} | "
        f"pass_admission={report.rc2_admission_decision.admission_status}"
    )
    fast = report.fast_execution_report
    print(
        f"Carrier Relocation (Shadow) : {list(fast.relocation_outcome.source_periods)} -> "
        f"{list(fast.periods)} | quadrature_paired={fast.relocation_outcome.quadrature_pairing_preserved} | "
        f"active_overwritten={fast.active_tables_overwritten}"
    )
    print(
        f"Reduced-Mass Resonators     : verified={fast.resonator_tuning_verified} | "
        f"locked={fast.resonator_all_locked} (min_proj={fast.resonator_min_projection:.3f})"
    )
    print(
        f"Parabolic PML Bus Damper    : passed={fast.pml_report.passed_gates} | "
        f"absorbed_E={fast.pml_report.absorbed_energy:.4f} | "
        f"reflection={fast.pml_report.reflection_score:.4f}"
    )
    print(
        f"Sovereign Runtime Verdict   : success={report.sovereign_runtime_result.success} | "
        f"final_level={report.sovereign_runtime_result.final_level} | "
        f"PromotionCourt={report.promotion_court_approved} ({len(report.ranger_packets)} Ranger packets)"
    )
    print(
        f"Tamper-Evident Ledger       : valid={report.runtime_ledger_report.passed_validation} "
        f"({len(report.runtime_ledger_report.entries)} entries)"
    )
    if report.burnin_report is not None:
        print(
            f"Shadow Burn-In ({report.burnin_report.result.cycles_completed} cycles)   : "
            f"passed_audit={report.burnin_report.passed_audit} | "
            f"registry_stable={report.burnin_carrier_registry_stable} | "
            f"active_untouched={report.burnin_active_tables_untouched}"
        )
    print(
        f"Sacred SHA-256 Immutability : verified (sol_engine={sacred_after['sol_engine_sha256'][:12]}.., "
        f"unchanged={sacred_before == sacred_after})"
    )
    print("-" * 100)
    for c in fast.cases:
        print(
            f"  [FAST {c.backend}] {c.case_id:<32} | passed={str(c.passed):<5} | "
            f"expected=0x{c.expected_word:04x} | recalled=0x{c.recalled_word:04x}"
        )
    if report.full_engine_execution_report is not None:
        print("-" * 100)
        for c in report.full_engine_execution_report.cases:
            print(
                f"  [FULL {c.backend}] {c.case_id:<32} | passed={str(c.passed):<5} | "
                f"expected=0x{c.expected_word:04x} | recalled=0x{c.recalled_word:04x} | "
                f"min_mass={c.min_active_register_mass:.2f}"
            )
    print("-" * 100)
    for fc in report.fault_audit_cases:
        print(
            f"  [FAULT AUDIT] {fc.fault_id:<36} | blocked/quar={fc.blocked_or_quarantined} | "
            f"rollback={fc.rollback_verified} | active_intact={fc.active_registry_untouched}"
        )
    print("=" * 100)

    ok = (
        report.rc2_capability_valid
        and report.sovereign_runtime_result.success
        and fast.all_cases_passed
        and (report.full_engine_execution_report is None or report.full_engine_execution_report.all_cases_passed)
        and report.promotion_court_approved
        and report.runtime_ledger_report.passed_validation
        and report.burnin_carrier_registry_stable
        and report.burnin_active_tables_untouched
        and report.all_fault_audits_passed
        and sacred_before == sacred_after
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
