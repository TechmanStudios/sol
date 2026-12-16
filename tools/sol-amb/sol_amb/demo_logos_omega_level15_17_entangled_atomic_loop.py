#!/usr/bin/env python3
"""
Demo CLI: Levels 15–17 Multi-Manifold Cross-Manifold Entanglement, Strict-Supermajority
Wavefront Quorum Consensus & Distributed 2-Phase Atomic State Commit Omega (ω) CSM Ladder
(`tools/sol-amb/sol_amb/demo_logos_omega_level15_17_entangled_atomic_loop.py`)
=========================================================================================
Steps `sol_sovereign_runtime` incrementally across 7 Sovereign upgrades:
  - Level 11: 16-bit 2-lane dual-bus (`OmegaLogosLevel11VM`),
  - Level 12: 32-bit 4-lane WideWord + depth-2 Kogge-Stone (`OmegaLogosMultiLaneVM(32)`),
  - Level 13: 64-bit 8-lane 2-Cluster `Spine_0` + depth-3 Kogge-Stone (`OmegaLogosMultiLaneVM(64)`),
  - Level 14: 64-bit Partitioned SWAR SIMD + Geodesic + 8-Bank H-CAM (`OmegaLogosSimdHcamVM`),
  - Level 15: 3-Manifold Cross-Manifold Geodesic Routing & Phase-Coherent Entanglement,
  - Level 16: 3-Sequencer Strict-Supermajority Wavefront Quorum Consensus (`2*W_app > W_tot`),
  - Level 17: Distributed 2-Phase Atomic State Commit & All-or-Nothing Rollback (`0` torn states),
under quadruple Lean 4.36.0 Proof-Carrying Code (`ProofCarryingPassCertificate`),
`SOL-WAVEGUIDE-RC2`, ALL 13 Sovereign Rangers (`48/48` composite arithmetic + atomic-consensus
gates), `PromotionCourt`, multi-cycle shadow burn-in, and 6-way adversarial fault/rollback auditing.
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

from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel15To17Bridge
from tools.cloud.job_entrypoint import verify_sacred_hashes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Level 10 -> 17 Multi-Manifold Entanglement, Strict Quorum & 2PC Atomic Commit 13-Ranger Ladder"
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
        help="Also execute live 3 x 65-basin (195-basin) Multi-Manifold SOLEngine RK4 suite across Levels 15-17.",
    )
    parser.add_argument(
        "--burnin-cycles",
        type=int,
        default=4,
        help="Number of bounded Levels 15-17 shadow burn-in cycles.",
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

    bridge = AMBLogosOmegaLevel15To17Bridge(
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

    print("=" * 118)
    print(
        f"LEVELS 15 -> 16 -> 17 MULTI-MANIFOLD ENTANGLEMENT, STRICT QUORUM & 2PC ATOMIC COMMIT LADDER "
        f"(mode={args.mode}, rt={args.runtime_mode})"
    )
    print("=" * 118)
    print(f"Hydrated From Disk Ledger     : {rep.hydrated_from_ledger}")
    print(
        f"Quadruple Lean 4 PCC Certs    : "
        f"omega={rep.omega_rc2_admission_decision.admission_status} | "
        f"multilane={rep.multilane_rc2_admission_decision.admission_status} | "
        f"simd_hcam={rep.simd_hcam_rc2_admission_decision.admission_status} | "
        f"entangled_2pc={rep.entangled_atomic_rc2_admission_decision.admission_status}"
    )
    print(
        f"16th Theorem Lean 4 Binding   : {rep.entangled_atomic_pcc_certificate.certificate_id} "
        f"({rep.entangled_atomic_pcc_certificate.lean_theorem_full_name})"
    )
    print(
        f"Incremental Sovereign Ladder  : 10 -> {rep.level11_runtime_result.final_level} (16b) -> "
        f"{rep.level12_runtime_result.final_level} (32b) -> {rep.level13_runtime_result.final_level} (64b) -> "
        f"{rep.level14_runtime_result.final_level} (SIMD+HCAM) -> "
        f"{rep.level15_runtime_result.final_level} (Entangle) -> "
        f"{rep.level16_runtime_result.final_level} (Quorum) -> "
        f"{rep.level17_runtime_result.final_level} (2PC Atomic)"
    )
    print(
        f"13 Sovereign Rangers -> Court : PromotionCourt={rep.promotion_court_approved} "
        f"({len(rep.ranger_packets)} packets across {len(rep.ranger_actors)} Rangers) | "
        f"20-Gate WA={rep.waveguide_arithmetic_20_gates_all_passed} | "
        f"28-Gate AC={rep.atomic_consensus_28_gates_all_passed} (48/48 Composite Gates)"
    )
    print(f"Ranger Roster (13)            : {rep.ranger_actors}")
    print(
        f"Clean Abort Snapshot Proof    : zero_torn={rep.level17_atomic_commit_fast_report.clean_abort_proof.zero_torn_participants} "
        f"(aborted={rep.level17_atomic_commit_fast_report.clean_abort_proof.aborted_cleanly}, "
        f"rolled_back={rep.level17_atomic_commit_fast_report.clean_abort_proof.rollback_triggered})"
    )
    print(
        f"Tamper-Evident RuntimeLedger  : valid={rep.runtime_ledger_report.passed_validation} "
        f"({len(rep.runtime_ledger_report.entries)} entries)"
    )
    if rep.burnin_report is not None:
        print(
            f"Levels 15-17 Burn-In ({rep.burnin_report.result.cycles_completed} cyc)  : "
            f"passed_audit={rep.burnin_report.passed_audit} | "
            f"registry_stable={rep.burnin_carrier_registry_stable} | "
            f"active_untouched={rep.burnin_active_tables_untouched}"
        )
    print(
        f"Sacred SHA-256 Immutability   : verified "
        f"(sol_engine={sacred_after['sol_engine_sha256'][:12]}.., unchanged={sacred_unchanged})"
    )
    print("-" * 118)
    for c in rep.level17_atomic_commit_fast_report.cases:
        words_hex = {k: f"0x{v:016x}" for k, v in c.final_participant_words.items() if v is not None}
        print(
            f"  [L15-17 FAST] {c.case_id:42s} | ok={str(c.passed):5s} | "
            f"hash={c.agreed_state_hash} | committed={words_hex}"
        )
    if rep.level17_195basin_full_rk4_report is not None:
        print("-" * 118)
        for c in rep.level17_195basin_full_rk4_report.cases:
            words_hex = {k: f"0x{v:016x}" for k, v in c.final_participant_words.items() if v is not None}
            min_m = min(c.manifold_min_masses.values())
            print(
                f"  [L15-17 195-BASIN RK4] {c.case_id:33s} | ok={str(c.passed):5s} | "
                f"min_mass={min_m:.1f} | committed={words_hex}"
            )
    print("-" * 118)
    for fc in rep.fault_audit_cases:
        print(
            f"  [FAULT AUDIT] {fc.fault_id:50s} | blocked/quar={str(fc.blocked_or_quarantined):5s} | "
            f"rollback={str(fc.rollback_verified):5s} | active_intact={str(fc.active_registry_untouched):5s}"
        )
    print("=" * 118)

    ok = bool(
        rep.rc2_capability_valid
        and rep.final_sovereign_level == 17
        and rep.level11_fast_report.all_cases_passed
        and rep.level12_32bit_fast_report.all_cases_passed
        and rep.level13_64bit_fast_report.all_cases_passed
        and rep.level14_simd_hcam_fast_report.all_cases_passed
        and rep.level15_entanglement_fast_report.all_level15_entanglement_passed
        and rep.level16_consensus_fast_report.all_level16_consensus_passed
        and rep.level17_atomic_commit_fast_report.all_cases_passed
        and rep.level17_atomic_commit_fast_report.clean_abort_proof.zero_torn_participants
        and rep.waveguide_arithmetic_20_gates_all_passed
        and rep.atomic_consensus_28_gates_all_passed
        and rep.hcam_all_packets_ready
        and rep.simd_all_packets_ready
        and rep.entanglement_all_packets_ready
        and rep.consensus_all_packets_ready
        and rep.atomic_commit_all_packets_ready
        and rep.promotion_court_approved
        and len(rep.ranger_actors) == 13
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
            rep.level17_195basin_full_rk4_report is None
            or rep.level17_195basin_full_rk4_report.all_cases_passed
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
