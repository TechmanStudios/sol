#!/usr/bin/env python3
"""
Demo CLI: 32-Bit (Level 12, 4-Lane) & 64-Bit (Level 13, 8-Lane 2-Cluster)
Multi-Lane Omega (ω) CSM Scaling & 7-Ranger Sovereign Ladder
(`tools/sol-amb/sol_amb/demo_logos_omega_multilane_loop.py`)
==========================================================================
Steps `sol_sovereign_runtime` incrementally across:
  - Level 11: 16-bit 2-lane dual-bus (`OmegaLogosLevel11VM`),
  - Level 12: 32-bit 4-lane WideWord + depth-2 Kogge-Stone (`OmegaLogosMultiLaneVM(32)`),
  - Level 13: 64-bit 8-lane 2-Cluster `Spine_0` + depth-3 Kogge-Stone (`OmegaLogosMultiLaneVM(64)`),
under dual Lean 4.36.0 Proof-Carrying Code (`ProofCarryingPassCertificate`),
`SOL-WAVEGUIDE-RC2`, 7 Sovereign Rangers (`Phase`, `Boundary`, `PDM`, `Carry`,
`Fabric`, 20-gate `WaveguideArithmetic`, `SovereignRuntime`), `PromotionCourt`,
multi-cycle 32/64-bit shadow burn-in, and 6-way adversarial fault/rollback auditing.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_ROOT / "tools" / "sol-core", _SOL_ROOT / "tools" / "sol-rsi"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_amb.omega_sovereign_bridge import AMBLogosOmegaMultiLaneBridge
from tools.cloud.job_entrypoint import verify_sacred_hashes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Level 11 -> 12 (32-bit) -> 13 (64-bit) Multi-Lane Omega (ω) CSM Sovereign Ladder"
    )
    parser.add_argument(
        "--mode",
        choices=("auto", "replay", "live"),
        default="auto",
        help="PCC synthesis/hydration mode ('auto' hydrates from disk or runs deterministic replay; 'live' calls Gemini 4 Carbon/Neon).",
    )
    parser.add_argument(
        "--runtime-mode",
        choices=("shadow", "sandbox"),
        default="sandbox",
        help="Sovereign runtime mode ('shadow' or court-token 'sandbox').",
    )
    parser.add_argument(
        "--include-full-sol-engine",
        action="store_true",
        help="Also execute live 33-basin (32-bit) and 65-basin (64-bit 2-Cluster) SOLEngine RK4 suites.",
    )
    parser.add_argument(
        "--burnin-cycles",
        type=int,
        default=4,
        help="Number of bounded 32-bit + 64-bit shadow burn-in cycles.",
    )
    parser.add_argument(
        "--ledger",
        type=str,
        default="",
        help="Optional path to persistent theorem ledger JSON.",
    )
    args = parser.parse_args()

    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    ledger_path = Path(args.ledger) if args.ledger else None

    bridge = AMBLogosOmegaMultiLaneBridge(
        ledger_path=ledger_path,
        synthesis_mode=args.mode,
    )
    rep = bridge.run(
        runtime_mode=args.runtime_mode,
        include_full_sol_engine=bool(args.include_full_sol_engine),
        burnin_cycles=int(args.burnin_cycles),
        run_fault_audit=True,
    )
    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    sacred_unchanged = sacred_before == sacred_after

    print("=" * 108)
    print(
        f"MULTI-LANE OMEGA (ω) CSM SCALING: LEVEL 11 (16B) -> LEVEL 12 (32B) -> LEVEL 13 (64B) "
        f"(mode={args.mode}, rt={args.runtime_mode})"
    )
    print("=" * 108)
    print(f"Hydrated From Disk Ledger     : {rep.hydrated_from_ledger}")
    print(
        f"Omega CSM Genesis PCC Cert    : {rep.omega_pcc_certificate.certificate_id} "
        f"({rep.omega_pcc_certificate.lean_theorem_full_name})"
    )
    print(
        f"Multi-Lane Carry PCC Cert     : {rep.multilane_pcc_certificate.certificate_id} "
        f"({rep.multilane_pcc_certificate.lean_theorem_full_name})"
    )
    print(
        f"RC2 Capability & Admission    : {rep.rc2_capability_resolution.capability_status} | "
        f"omega={rep.omega_rc2_admission_decision.admission_status} | "
        f"multilane={rep.multilane_rc2_admission_decision.admission_status}"
    )
    print(
        f"Incremental Sovereign Ladder  : 10 -> {rep.level11_runtime_result.final_level} (16b, 2L) -> "
        f"{rep.level12_runtime_result.final_level} (32b, 4L, KS-d2) -> "
        f"{rep.level13_runtime_result.final_level} (64b, 8L, 2-Cluster Spine_0, KS-d3)"
    )
    print(
        f"7 Sovereign Rangers -> Court  : PromotionCourt={rep.promotion_court_approved} "
        f"({len(rep.ranger_packets)} packets across {len(rep.ranger_actors)} Rangers) | "
        f"20-Gate WA={rep.waveguide_arithmetic_20_gates_all_passed}"
    )
    print(f"Ranger Roster                 : {rep.ranger_actors}")
    print(
        f"Tamper-Evident RuntimeLedger  : valid={rep.runtime_ledger_report.passed_validation} "
        f"({len(rep.runtime_ledger_report.entries)} entries)"
    )
    if rep.burnin_report is not None:
        print(
            f"32/64-Bit Burn-In ({rep.burnin_report.result.cycles_completed} cycles) : "
            f"passed_audit={rep.burnin_report.passed_audit} | "
            f"registry_stable={rep.burnin_carrier_registry_stable} | "
            f"active_untouched={rep.burnin_active_tables_untouched}"
        )
    print(
        f"Sacred SHA-256 Immutability   : verified "
        f"(sol_engine={sacred_after['sol_engine_sha256'][:12]}.., unchanged={sacred_unchanged})"
    )
    print("-" * 108)
    for tag, ml_r in (
        ("L12 32B FAST", rep.level12_32bit_fast_report),
        ("L13 64B FAST", rep.level13_64bit_fast_report),
    ):
        for c in ml_r.cases:
            w_hex = f"0x{c.recalled_word:0{ml_r.width // 4}x}"
            e_hex = f"0x{c.expected_word:0{ml_r.width // 4}x}"
            print(
                f"  [{tag}] {c.case_id:38s} | ok={str(c.passed):5s} | "
                f"exp={e_hex} | rec={w_hex} | cout={c.carry_out}"
            )
    if rep.level12_32bit_full_rk4_report and rep.level13_64bit_full_rk4_report:
        print("-" * 108)
        for tag, ml_r in (
            ("L12 32B 33-BASIN RK4", rep.level12_32bit_full_rk4_report),
            ("L13 64B 65-BASIN RK4", rep.level13_64bit_full_rk4_report),
        ):
            for c in ml_r.cases:
                w_hex = f"0x{c.recalled_word:0{ml_r.width // 4}x}"
                e_hex = f"0x{c.expected_word:0{ml_r.width // 4}x}"
                print(
                    f"  [{tag}] {c.case_id:38s} | ok={str(c.passed):5s} | "
                    f"exp={e_hex} | rec={w_hex} | cout={c.carry_out} | mass={c.min_active_register_mass:.1f}"
                )
    print("-" * 108)
    for fc in rep.fault_audit_cases:
        print(
            f"  [FAULT AUDIT] {fc.fault_id:43s} | blocked/quar={str(fc.blocked_or_quarantined):5s} | "
            f"rollback={str(fc.rollback_verified):5s} | active_intact={str(fc.active_registry_untouched):5s}"
        )
    print("=" * 108)

    ok = bool(
        rep.rc2_capability_valid
        and rep.final_sovereign_level == 13
        and rep.level11_fast_report.all_cases_passed
        and rep.level12_32bit_fast_report.all_cases_passed
        and rep.level13_64bit_fast_report.all_cases_passed
        and rep.waveguide_arithmetic_20_gates_all_passed
        and rep.promotion_court_approved
        and rep.runtime_ledger_report.passed_validation
        and rep.burnin_carrier_registry_stable
        and rep.burnin_active_tables_untouched
        and rep.all_fault_audits_passed
        and sacred_unchanged
        and (
            not args.include_full_sol_engine
            or (
                rep.level12_32bit_full_rk4_report is not None
                and rep.level12_32bit_full_rk4_report.all_cases_passed
                and rep.level13_64bit_full_rk4_report is not None
                and rep.level13_64bit_full_rk4_report.all_cases_passed
            )
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
