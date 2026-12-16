#!/usr/bin/env python3
"""
Demo CLI: Levels 18–20 Multi-Shard Partitioning, S2PL Deadlock-Free Distributed Transactions
& Safe Root-Reachability Transitive Manifold GC Omega (ω) CSM Ladder
(`tools/sol-amb/sol_amb/demo_logos_omega_level18_20_sharded_tx_gc_loop.py`)
============================================================================================
Steps `sol_sovereign_runtime` incrementally across 10 Sovereign upgrades:
  `10 -> 11 -> 12 -> 13 -> 14 -> 15 -> 16 -> 17 -> 18 -> 19 -> 20`
under quintuple Lean 4.36.0 Proof-Carrying Code (`ProofCarryingPassCertificate`),
`SOL-WAVEGUIDE-RC2`, ALL 16 Sovereign Rangers (`48/48` composite arithmetic + atomic-consensus
gates + 8 specialized Level 18-20 `PromotionCourt` report reviews), multi-cycle shadow burn-in,
live 4-Shard x 65-Basin (`260`-Basin) `SOLEngine` RK4 simulation, and 6-way adversarial fault
& automatic rollback auditing.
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

from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel18To20Bridge
from tools.cloud.job_entrypoint import verify_sacred_hashes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Level 10 -> 20 Multi-Shard Partitioning, S2PL Transactions & Transitive GC 16-Ranger Ladder"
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
        help="Also execute live 4 x 65-basin (260-basin) 4-Shard SOLEngine RK4 suite across Levels 18-20.",
    )
    parser.add_argument(
        "--burnin-cycles",
        type=int,
        default=4,
        help="Number of bounded Levels 18-20 shadow burn-in cycles.",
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

    bridge = AMBLogosOmegaLevel18To20Bridge(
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

    c_fast = rep.level20_gc_compaction_fast_report.case_outcomes[0]
    print("=" * 122)
    print(
        f"LEVELS 18 -> 19 -> 20 SHARDED PARTITIONING, S2PL TRANSACTIONS & TRANSITIVE GC LADDER "
        f"(mode={args.mode}, rt={args.runtime_mode})"
    )
    print("=" * 122)
    print(f"Hydrated From Disk Ledger     : {rep.hydrated_from_ledger}")
    print(
        f"Quintuple Lean 4 PCC Certs    : "
        f"omega={rep.omega_rc2_admission_decision.admission_status} | "
        f"multilane={rep.multilane_rc2_admission_decision.admission_status} | "
        f"simd_hcam={rep.simd_hcam_rc2_admission_decision.admission_status} | "
        f"entangled_2pc={rep.entangled_atomic_rc2_admission_decision.admission_status} | "
        f"sharded_s2pl_gc={rep.sharded_tx_gc_rc2_admission_decision.admission_status}"
    )
    print(
        f"17th Theorem Lean 4 Binding   : {rep.sharded_tx_gc_pcc_certificate.certificate_id} "
        f"({rep.sharded_tx_gc_pcc_certificate.lean_theorem_full_name})"
    )
    print(
        f"Incremental Sovereign Ladder  : 10 -> {rep.level11_runtime_result.final_level} -> "
        f"{rep.level12_runtime_result.final_level} -> {rep.level13_runtime_result.final_level} -> "
        f"{rep.level14_runtime_result.final_level} -> {rep.level15_runtime_result.final_level} -> "
        f"{rep.level16_runtime_result.final_level} -> {rep.level17_runtime_result.final_level} -> "
        f"{rep.level18_runtime_result.final_level} (Shards) -> "
        f"{rep.level19_runtime_result.final_level} (S2PL TX) -> "
        f"{rep.level20_runtime_result.final_level} (Transitive GC)"
    )
    print(
        f"16 Sovereign Rangers -> Court : PromotionCourt={rep.promotion_court_approved} "
        f"({len(rep.ranger_packets)} packets across {len(rep.ranger_actors)} Rangers) | "
        f"WA_20={rep.waveguide_arithmetic_20_gates_all_passed} | "
        f"AC_28={rep.atomic_consensus_28_gates_all_passed} | "
        f"CourtReviews8={rep.court_specialized_reviews_all_passed}"
    )
    print(f"Ranger Roster (16)            : {rep.ranger_actors}")
    print(
        f"S2PL & Transitive GC Proofs   : clean_abort={c_fast.clean_abort_verified} | "
        f"zombie_locks={c_fast.post_commit_zombie_locks} | "
        f"zero_dangling_edges={c_fast.compacted_dangling_edges_absent} | "
        f"tombstones={c_fast.tombstones_emitted}"
    )
    print(
        f"Tamper-Evident RuntimeLedger  : valid={rep.runtime_ledger_report.passed_validation} "
        f"({len(rep.runtime_ledger_report.entries)} entries)"
    )
    if rep.burnin_report is not None:
        print(
            f"Levels 18-20 Burn-In ({rep.burnin_report.result.cycles_completed} cyc)  : "
            f"passed_audit={rep.burnin_report.passed_audit} | "
            f"registry_stable={rep.burnin_carrier_registry_stable} | "
            f"active_untouched={rep.burnin_active_tables_untouched}"
        )
    print(
        f"Sacred SHA-256 Immutability   : verified "
        f"(sol_engine={sacred_after['sol_engine_sha256'][:12]}.., unchanged={sacred_unchanged})"
    )
    print("-" * 122)
    s_hex = {k: f"0x{v:016x}" for k, v in sorted(c_fast.shard_words.items())}
    print(
        f"  [L18-20 FAST] {c_fast.case_id} | ok={c_fast.passed} | "
        f"fold_commit=0x{c_fast.expected_committed_word:016x} | shards={s_hex}"
    )
    if rep.level20_260basin_full_rk4_report is not None:
        c_rk4 = rep.level20_260basin_full_rk4_report.case_outcomes[0]
        print("-" * 122)
        print(
            f"  [L18-20 260-BASIN RK4] {c_rk4.case_id} | ok={c_rk4.passed} | "
            f"basins={rep.level20_260basin_full_rk4_report.total_semantic_basins_Simulated} | "
            f"fold_commit=0x{c_rk4.expected_committed_word:016x}"
        )
    print("-" * 122)
    for fc in rep.fault_audit_cases:
        print(
            f"  [FAULT AUDIT] {fc.fault_id:52s} | blocked/quar={str(fc.blocked_or_quarantined):5s} | "
            f"rollback={str(fc.rollback_verified):5s} | active_intact={str(fc.active_registry_untouched):5s}"
        )
    print("=" * 122)

    ok = bool(
        rep.rc2_capability_valid
        and rep.final_sovereign_level == 20
        and rep.level11_fast_report.all_cases_passed
        and rep.level12_32bit_fast_report.all_cases_passed
        and rep.level13_64bit_fast_report.all_cases_passed
        and rep.level14_simd_hcam_fast_report.all_cases_passed
        and rep.level17_atomic_commit_fast_report.all_cases_passed
        and rep.level18_sharding_fast_report.passed
        and rep.level19_transaction_fast_report.passed
        and rep.level20_gc_compaction_fast_report.passed
        and c_fast.clean_abort_verified
        and c_fast.post_commit_zombie_locks == 0
        and c_fast.compacted_dangling_edges_absent
        and c_fast.compacted_transitive_edges_present
        and rep.waveguide_arithmetic_20_gates_all_passed
        and rep.atomic_consensus_28_gates_all_passed
        and rep.hcam_all_packets_ready
        and rep.simd_all_packets_ready
        and rep.entanglement_all_packets_ready
        and rep.consensus_all_packets_ready
        and rep.atomic_commit_all_packets_ready
        and rep.shard_all_packets_ready
        and rep.transaction_all_packets_ready
        and rep.gc_all_packets_ready
        and rep.court_specialized_reviews_all_passed
        and rep.promotion_court_approved
        and len(rep.ranger_actors) == 16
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
            rep.level20_260basin_full_rk4_report is None
            or (
                rep.level20_260basin_full_rk4_report.passed
                and rep.level20_260basin_full_rk4_report.total_semantic_basins_Simulated == 260
            )
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
