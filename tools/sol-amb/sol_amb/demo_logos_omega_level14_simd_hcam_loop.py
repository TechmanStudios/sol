#!/usr/bin/env python3
"""
Demo CLI: Level 14 Vector SIMD SWAR, Geodesic Tree Reductions & 8-Bank H-CAM
Associative Recall Omega (ω) CSM Scaling & 9-Ranger Sovereign Ladder
(`tools/sol-amb/sol_amb/demo_logos_omega_level14_simd_hcam_loop.py`)
============================================================================
Steps `sol_sovereign_runtime` incrementally across:
  - Level 11: 16-bit 2-lane dual-bus (`OmegaLogosLevel11VM`),
  - Level 12: 32-bit 4-lane WideWord + depth-2 Kogge-Stone (`OmegaLogosMultiLaneVM(32)`),
  - Level 13: 64-bit 8-lane 2-Cluster `Spine_0` + depth-3 Kogge-Stone (`OmegaLogosMultiLaneVM(64)`),
  - Level 14: 64-bit 8-lane Partitioned SWAR Vector SIMD (`uint8x8`, `uint16x4`, `uint32x2`),
              Geodesic Tree Reduction (`VREDUCE_SUM`, `VREDUCE_XOR`), and 8-Bank H-CAM
              Associative Recall (`OmegaLogosSimdHcamVM`),
under triple Lean 4.36.0 Proof-Carrying Code (`ProofCarryingPassCertificate`),
`SOL-WAVEGUIDE-RC2`, ALL 9 Sovereign Rangers (`Phase`, `Boundary`, `PDM`, `Carry`,
`Fabric`, 20-gate `WaveguideArithmetic`, `HCAM`, `SIMD`, `SovereignRuntime`),
`PromotionCourt`, multi-cycle shadow burn-in, and 6-way adversarial fault/rollback auditing.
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

from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel14Bridge
from tools.cloud.job_entrypoint import verify_sacred_hashes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Level 11 -> 12 -> 13 -> 14 Vector SIMD + Geodesic + H-CAM Omega (ω) CSM 9-Ranger Ladder"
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
        help="Also execute live 65-basin 2-Cluster SOLEngine RK4 suite across Level 14 H-CAM + Partitioned SWAR SIMD + Geodesic Reductions.",
    )
    parser.add_argument(
        "--burnin-cycles",
        type=int,
        default=4,
        help="Number of bounded Level 14 shadow burn-in cycles.",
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

    bridge = AMBLogosOmegaLevel14Bridge(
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

    print("=" * 114)
    print(
        f"LEVEL 14 VECTOR SIMD SWAR, GEODESIC REDUCTION & 8-BANK H-CAM OMEGA (ω) CSM LADDER "
        f"(mode={args.mode}, rt={args.runtime_mode})"
    )
    print("=" * 114)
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
        f"Level 14 SIMD+HCAM PCC Cert   : {rep.simd_hcam_pcc_certificate.certificate_id} "
        f"({rep.simd_hcam_pcc_certificate.lean_theorem_full_name})"
    )
    print(
        f"RC2 Capability & Admission    : {rep.rc2_capability_resolution.capability_status} | "
        f"omega={rep.omega_rc2_admission_decision.admission_status} | "
        f"multilane={rep.multilane_rc2_admission_decision.admission_status} | "
        f"simd_hcam={rep.simd_hcam_rc2_admission_decision.admission_status}"
    )
    print(
        f"Incremental Sovereign Ladder  : 10 -> {rep.level11_runtime_result.final_level} (16b) -> "
        f"{rep.level12_runtime_result.final_level} (32b, 4L) -> "
        f"{rep.level13_runtime_result.final_level} (64b, 8L, 2-Cluster) -> "
        f"{rep.level14_runtime_result.final_level} (64b SWAR SIMD + Geodesic + 8-Bank H-CAM)"
    )
    print(
        f"9 Sovereign Rangers -> Court  : PromotionCourt={rep.promotion_court_approved} "
        f"({len(rep.ranger_packets)} packets across {len(rep.ranger_actors)} Rangers) | "
        f"20-Gate WA={rep.waveguide_arithmetic_20_gates_all_passed} | "
        f"HCAM={rep.hcam_all_packets_ready} | SIMD={rep.simd_all_packets_ready}"
    )
    print(f"Ranger Roster                 : {rep.ranger_actors}")
    print(
        f"Tamper-Evident RuntimeLedger  : valid={rep.runtime_ledger_report.passed_validation} "
        f"({len(rep.runtime_ledger_report.entries)} entries)"
    )
    if rep.burnin_report is not None:
        print(
            f"Level 14 Burn-In ({rep.burnin_report.result.cycles_completed} cycles)   : "
            f"passed_audit={rep.burnin_report.passed_audit} | "
            f"registry_stable={rep.burnin_carrier_registry_stable} | "
            f"active_untouched={rep.burnin_active_tables_untouched}"
        )
    print(
        f"Sacred SHA-256 Immutability   : verified "
        f"(sol_engine={sacred_after['sol_engine_sha256'][:12]}.., unchanged={sacred_unchanged})"
    )
    print("-" * 114)
    for hc in rep.level14_simd_hcam_fast_report.hcam_cases:
        print(
            f"  [L14 HCAM FAST] {hc.case_id:34s} | ok={str(hc.passed):5s} | "
            f"addr=0x{hc.query_address:04x} | exp=0x{hc.expected_word:016x} | rec=0x{hc.assembled_word:016x}"
        )
    for sc in rep.level14_simd_hcam_fast_report.simd_cases:
        print(
            f"  [L14 SIMD FAST] {sc.case_id:34s} | ok={str(sc.passed):5s} | "
            f"{sc.mode:8s} {sc.op:12s} | res={sc.final_results}"
        )
    if rep.level14_simd_hcam_full_rk4_report is not None:
        print("-" * 114)
        for hc in rep.level14_simd_hcam_full_rk4_report.hcam_cases:
            print(
                f"  [L14 HCAM 65-BASIN RK4] {hc.case_id:26s} | ok={str(hc.passed):5s} | "
                f"rec=0x{hc.assembled_word:016x} | mass={hc.min_active_register_mass:.1f}"
            )
        for sc in rep.level14_simd_hcam_full_rk4_report.simd_cases:
            print(
                f"  [L14 SIMD 65-BASIN RK4] {sc.case_id:26s} | ok={str(sc.passed):5s} | "
                f"{sc.mode:8s} {sc.op:12s} | res={sc.final_results} | mass={sc.min_active_register_mass:.1f}"
            )
    print("-" * 114)
    for fc in rep.fault_audit_cases:
        print(
            f"  [FAULT AUDIT] {fc.fault_id:48s} | blocked/quar={str(fc.blocked_or_quarantined):5s} | "
            f"rollback={str(fc.rollback_verified):5s} | active_intact={str(fc.active_registry_untouched):5s}"
        )
    print("=" * 114)

    ok = bool(
        rep.rc2_capability_valid
        and rep.final_sovereign_level == 14
        and rep.level11_fast_report.all_cases_passed
        and rep.level12_32bit_fast_report.all_cases_passed
        and rep.level13_64bit_fast_report.all_cases_passed
        and rep.level14_simd_hcam_fast_report.all_cases_passed
        and rep.waveguide_arithmetic_20_gates_all_passed
        and rep.hcam_all_packets_ready
        and rep.simd_all_packets_ready
        and rep.promotion_court_approved
        and len(rep.ranger_actors) == 9
        and rep.runtime_ledger_report.passed_validation
        and rep.all_fault_audits_passed
        and sacred_unchanged
        and (
            rep.burnin_report is None
            or (
                rep.burnin_report.passed_audit
                and rep.burnin_carrier_registry_stable
                and rep.burnin_active_tables_untouched
            )
        )
        and (
            rep.level14_simd_hcam_full_rk4_report is None
            or rep.level14_simd_hcam_full_rk4_report.all_cases_passed
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
