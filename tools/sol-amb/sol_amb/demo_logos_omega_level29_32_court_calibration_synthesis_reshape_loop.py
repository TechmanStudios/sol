#!/usr/bin/env python3
"""
Demo CLI: Levels 29–32 Court-Supervised Multi-Manifold Orchestration,
Distributed Calibration Loops, Waveguide Fabric Synthesis & 4-Mode Partitioned SIMD,
and Lossless 1D/2D/3D Manifold Reshape & Leased PDM Carrier Relocation Omega (ω) CSM Ladder
(`tools/sol-amb/sol_amb/demo_logos_omega_level29_32_court_calibration_synthesis_reshape_loop.py`)
=================================================================================================
Steps `sol_sovereign_runtime` incrementally across 22 Sovereign upgrades:
  `10 -> 11 -> 12 -> 13 -> 14 -> 15 -> 16 -> 17 -> 18 -> 19 -> 20 -> 21 -> 22 -> 23 -> 24 -> 25 -> 26 -> 27 -> 28 -> 29 -> 30 -> 31 -> 32`
under octuple Lean 4.36.0 Proof-Carrying Code (`ProofCarryingPassCertificate`),
`SOL-WAVEGUIDE-RC2`, ALL 28 Sovereign Rangers (`48/48` composite arithmetic + atomic-consensus
gates + 58 specialized Level 18-32 `PromotionCourt` report/packet/docket/manifest reviews),
multi-cycle shadow burn-in, live 4-Manifold x 65-Basin (`260`-Basin) `SOLEngine` RK4 simulation,
and 6-way adversarial fault & automatic rollback auditing.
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

from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel29To32Bridge
from tools.cloud.job_entrypoint import verify_sacred_hashes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Level 10 -> 32 Court Orchestration, Distributed Calibration, Fabric Synthesis & Manifold Reshape 28-Ranger Ladder"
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
        help="Also execute live 4-Manifold x 65-basin (260-basin) SOLEngine RK4 suite across Levels 29-32.",
    )
    parser.add_argument(
        "--burnin-cycles",
        type=int,
        default=4,
        help="Number of bounded Levels 29-32 shadow burn-in cycles.",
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

    bridge = AMBLogosOmegaLevel29To32Bridge(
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

    r32 = rep.level32_reshape_fast_report
    lyap = r32.lyapunov_contraction_audit
    cost_pre = r32.bounded_routing_cost_before["bounded_total_cost"]
    cost_post = r32.bounded_routing_cost_after["bounded_total_cost"]
    print("=" * 132)
    print(
        f"LEVELS 29 -> 30 -> 31 -> 32 COURT ORCHESTRATION, DISTRIBUTED CALIBRATION, FABRIC SYNTHESIS & MANIFOLD RESHAPE LADDER "
        f"(mode={args.mode}, rt={args.runtime_mode})"
    )
    print("=" * 132)
    print(f"Hydrated From Disk Ledger     : {rep.hydrated_from_ledger}")
    print(
        f"Octuple Lean 4 PCC Certs      : "
        f"omega={rep.omega_rc2_admission_decision.admission_status} | "
        f"multilane={rep.multilane_rc2_admission_decision.admission_status} | "
        f"simd_hcam={rep.simd_hcam_rc2_admission_decision.admission_status} | "
        f"entangled_2pc={rep.entangled_atomic_rc2_admission_decision.admission_status} | "
        f"sharded_s2pl_gc={rep.sharded_tx_gc_rc2_admission_decision.admission_status} | "
        f"wavefront_tensor_pipe={rep.wavefront_tensor_pipeline_rc2_admission_decision.admission_status} | "
        f"rebalance_reloc_sync={rep.rebalance_reloc_sync_rc2_admission_decision.admission_status} | "
        f"court_cal_synth_reshape={rep.court_cal_synth_reshape_rc2_admission_decision.admission_status}"
    )
    print(
        f"20th Theorem Lean 4 Binding   : {rep.court_cal_synth_reshape_pcc_certificate.certificate_id} "
        f"({rep.court_cal_synth_reshape_pcc_certificate.lean_theorem_full_name})"
    )
    print(
        f"Incremental Sovereign Ladder  : 10 -> {rep.level11_runtime_result.final_level} -> "
        f"{rep.level12_runtime_result.final_level} -> {rep.level13_runtime_result.final_level} -> "
        f"{rep.level14_runtime_result.final_level} -> {rep.level15_runtime_result.final_level} -> "
        f"{rep.level16_runtime_result.final_level} -> {rep.level17_runtime_result.final_level} -> "
        f"{rep.level18_runtime_result.final_level} -> {rep.level19_runtime_result.final_level} -> "
        f"{rep.level20_runtime_result.final_level} -> {rep.level21_runtime_result.final_level} -> "
        f"{rep.level22_runtime_result.final_level} -> {rep.level23_runtime_result.final_level} -> "
        f"{rep.level24_runtime_result.final_level} -> {rep.level25_runtime_result.final_level} -> "
        f"{rep.level26_runtime_result.final_level} -> {rep.level27_runtime_result.final_level} -> "
        f"{rep.level28_runtime_result.final_level} -> "
        f"{rep.level29_runtime_result.final_level} (Court) -> "
        f"{rep.level30_runtime_result.final_level} (Calibration) -> "
        f"{rep.level31_runtime_result.final_level} (Fabric Synth) -> "
        f"{rep.level32_runtime_result.final_level} (Reshape)"
    )
    print(
        f"28 Sovereign Rangers -> Court : PromotionCourt={rep.promotion_court_approved} "
        f"({len(rep.ranger_packets)} packets across {len(rep.ranger_actors)} Rangers) | "
        f"WA_20={rep.waveguide_arithmetic_20_gates_all_passed} | "
        f"AC_28={rep.atomic_consensus_28_gates_all_passed} | "
        f"CourtReviews({rep.court_specialized_reviews_count})={rep.court_specialized_reviews_all_passed}"
    )
    print(f"Ranger Roster (28)            : {rep.ranger_actors}")
    print(
        f"Court / Cal / Synth / Reshape : manifest_aligned={r32.level29_manifest_level_consistent} | "
        f"lyapunov_drift={lyap['initial_drift']:.4f}->{lyap['final_drift']:.4f} | "
        f"cand_lane={r32.candidate_phase_table.lane_id} | "
        f"layout_cost={cost_pre:.2f}->{cost_post:.2f} | "
        f"bijective_64_8x8_4x4x4={r32.bijective_roundtrip_all_ok} | "
        f"cochannel_blocked={r32.cochannel_collision_probe_rejected}"
    )
    print(
        f"Tamper-Evident RuntimeLedger  : valid={rep.runtime_ledger_report.passed_validation} "
        f"({len(rep.runtime_ledger_report.entries)} entries)"
    )
    if rep.burnin_report is not None:
        print(
            f"Levels 29-32 Burn-In ({rep.burnin_report.result.cycles_completed} cyc)  : "
            f"passed_audit={rep.burnin_report.passed_audit} | "
            f"registry_stable={rep.burnin_carrier_registry_stable} | "
            f"active_untouched={rep.burnin_active_tables_untouched}"
        )
    print(
        f"Sacred SHA-256 Immutability   : verified "
        f"(sol_engine={sacred_after['sol_engine_sha256'][:12]}.., unchanged={sacred_unchanged})"
    )
    print("-" * 132)
    m_hex = {k: f"0x{v:016x}" for k, v in sorted(r32.manifold_wideword_outputs.items())}
    print(
        f"  [L29-32 FAST] ok={r32.all_assertions_passed} | "
        f"hash={r32.reproducibility_hash} | manifolds={m_hex}"
    )
    if rep.level32_260basin_full_rk4_report is not None:
        r_rk4 = rep.level32_260basin_full_rk4_report
        print("-" * 132)
        print(
            f"  [L29-32 260-BASIN RK4] ok={r_rk4.all_assertions_passed} | "
            f"basins={r_rk4.total_semantic_basins} | "
            f"hash={r_rk4.reproducibility_hash} | "
            f"parity={r_rk4.reproducibility_hash == r32.reproducibility_hash}"
        )
    print("-" * 132)
    for fc in rep.fault_audit_cases:
        print(
            f"  [FAULT AUDIT] {fc.fault_id:54s} | blocked/quar={str(fc.blocked_or_quarantined):5s} | "
            f"rollback={str(fc.rollback_verified):5s} | active_intact={str(fc.active_registry_untouched):5s}"
        )
    print("=" * 132)

    ok = bool(
        rep.rc2_capability_valid
        and rep.final_sovereign_level == 32
        and rep.level11_fast_report.all_cases_passed
        and rep.level12_32bit_fast_report.all_cases_passed
        and rep.level13_64bit_fast_report.all_cases_passed
        and rep.level14_simd_hcam_fast_report.all_cases_passed
        and rep.level17_atomic_commit_fast_report.all_cases_passed
        and rep.level20_gc_compaction_fast_report.passed
        and rep.level24_optimization_fast_report.all_assertions_passed
        and rep.level28_propagation_fast_report.all_assertions_passed
        and rep.level29_court_fast_report.all_assertions_passed
        and rep.level30_calibration_fast_report.all_assertions_passed
        and rep.level31_fabric_synthesis_fast_report.all_assertions_passed
        and rep.level32_reshape_fast_report.all_assertions_passed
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
        and rep.wavefront_all_packets_ready
        and rep.tensor_all_packets_ready
        and rep.pipeline_all_packets_ready
        and rep.optimization_all_packets_ready
        and rep.rebalancer_all_packets_ready
        and rep.relocation_all_packets_ready
        and rep.manifold_sync_all_packets_ready
        and rep.transaction_propagation_all_packets_ready
        and rep.court_ranger_all_packets_ready
        and rep.calibration_ranger_all_packets_ready
        and rep.fabric_synthesis_ranger_all_packets_ready
        and rep.reshape_ranger_all_packets_ready
        and rep.court_specialized_reviews_count == 58
        and rep.court_specialized_reviews_all_passed
        and rep.promotion_court_approved
        and len(rep.ranger_actors) == 28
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
            rep.level32_260basin_full_rk4_report is None
            or (
                rep.level32_260basin_full_rk4_report.all_assertions_passed
                and rep.level32_260basin_full_rk4_report.total_semantic_basins == 260
                and rep.level32_260basin_full_rk4_report.reproducibility_hash
                == rep.level32_reshape_fast_report.reproducibility_hash
            )
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
