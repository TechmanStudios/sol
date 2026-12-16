#!/usr/bin/env python3
"""
Demo CLI: Levels 21–24 Vectorized CSR Wavefront PML, 4-Core Multi-Sequencer Tensor Flow,
8-Stage Execution Pipeline DAG & Causal Lock-Free Optimization Omega (ω) CSM Ladder
(`tools/sol-amb/sol_amb/demo_logos_omega_level21_24_wavefront_tensor_pipeline_loop.py`)
========================================================================================
Steps `sol_sovereign_runtime` incrementally across 14 Sovereign upgrades:
  `10 -> 11 -> 12 -> 13 -> 14 -> 15 -> 16 -> 17 -> 18 -> 19 -> 20 -> 21 -> 22 -> 23 -> 24`
under sextuple Lean 4.36.0 Proof-Carrying Code (`ProofCarryingPassCertificate`),
`SOL-WAVEGUIDE-RC2`, ALL 20 Sovereign Rangers (`48/48` composite arithmetic + atomic-consensus
gates + 17 specialized Level 18-24 `PromotionCourt` report reviews), multi-cycle shadow burn-in,
live 4-Core x 65-Basin (`260`-Basin) `SOLEngine` RK4 simulation, and 6-way adversarial fault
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

from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel21To24Bridge
from tools.cloud.job_entrypoint import verify_sacred_hashes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Level 10 -> 24 Vectorized Wavefront PML, 4-Core Tensor Flow & Causal Pipeline 20-Ranger Ladder"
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
        help="Also execute live 4-Core x 65-basin (260-basin) SOLEngine RK4 suite across Levels 21-24.",
    )
    parser.add_argument(
        "--burnin-cycles",
        type=int,
        default=4,
        help="Number of bounded Levels 21-24 shadow burn-in cycles.",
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

    bridge = AMBLogosOmegaLevel21To24Bridge(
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

    r24 = rep.level24_optimization_fast_report
    comp = r24.optimization_report.performance_comparison
    print("=" * 124)
    print(
        f"LEVELS 21 -> 22 -> 23 -> 24 WAVEFRONT PML, 4-CORE TENSOR FLOW, 8-STAGE PIPELINE & CAUSAL BYPASS LADDER "
        f"(mode={args.mode}, rt={args.runtime_mode})"
    )
    print("=" * 124)
    print(f"Hydrated From Disk Ledger     : {rep.hydrated_from_ledger}")
    print(
        f"Sextuple Lean 4 PCC Certs     : "
        f"omega={rep.omega_rc2_admission_decision.admission_status} | "
        f"multilane={rep.multilane_rc2_admission_decision.admission_status} | "
        f"simd_hcam={rep.simd_hcam_rc2_admission_decision.admission_status} | "
        f"entangled_2pc={rep.entangled_atomic_rc2_admission_decision.admission_status} | "
        f"sharded_s2pl_gc={rep.sharded_tx_gc_rc2_admission_decision.admission_status} | "
        f"wavefront_tensor_pipe={rep.wavefront_tensor_pipeline_rc2_admission_decision.admission_status}"
    )
    print(
        f"18th Theorem Lean 4 Binding   : {rep.wavefront_tensor_pipeline_pcc_certificate.certificate_id} "
        f"({rep.wavefront_tensor_pipeline_pcc_certificate.lean_theorem_full_name})"
    )
    print(
        f"Incremental Sovereign Ladder  : 10 -> {rep.level11_runtime_result.final_level} -> "
        f"{rep.level12_runtime_result.final_level} -> {rep.level13_runtime_result.final_level} -> "
        f"{rep.level14_runtime_result.final_level} -> {rep.level15_runtime_result.final_level} -> "
        f"{rep.level16_runtime_result.final_level} -> {rep.level17_runtime_result.final_level} -> "
        f"{rep.level18_runtime_result.final_level} -> {rep.level19_runtime_result.final_level} -> "
        f"{rep.level20_runtime_result.final_level} -> {rep.level21_runtime_result.final_level} (Wavefront PML) -> "
        f"{rep.level22_runtime_result.final_level} (4-Core Tensor) -> "
        f"{rep.level23_runtime_result.final_level} (8-Stage Pipeline) -> "
        f"{rep.level24_runtime_result.final_level} (Causal Bypass Opt)"
    )
    print(
        f"20 Sovereign Rangers -> Court : PromotionCourt={rep.promotion_court_approved} "
        f"({len(rep.ranger_packets)} packets across {len(rep.ranger_actors)} Rangers) | "
        f"WA_20={rep.waveguide_arithmetic_20_gates_all_passed} | "
        f"AC_28={rep.atomic_consensus_28_gates_all_passed} | "
        f"CourtReviews17={rep.court_specialized_reviews_all_passed}"
    )
    print(f"Ranger Roster (20)            : {rep.ranger_actors}")
    print(
        f"Wavefront / Tensor / Pipeline : laplacian_F0={r24.laplacian_momentum_conserved} (|F|={r24.laplacian_net_force:.2e}) | "
        f"CFL={r24.cfl_courant_ok} (nu={r24.cfl_metrics['courant_number']:.4f}) | "
        f"PML_refl={r24.pml_report.reflection_score:.5f} | "
        f"balanced_shards={r24.all_tensor_sharding_balanced} | "
        f"consensus_factorized={r24.cross_core_consensus_factorized} | "
        f"opt_speedup={comp.get('improvement_pct', 0.0):.2f}%"
    )
    print(
        f"Tamper-Evident RuntimeLedger  : valid={rep.runtime_ledger_report.passed_validation} "
        f"({len(rep.runtime_ledger_report.entries)} entries)"
    )
    if rep.burnin_report is not None:
        print(
            f"Levels 21-24 Burn-In ({rep.burnin_report.result.cycles_completed} cyc)  : "
            f"passed_audit={rep.burnin_report.passed_audit} | "
            f"registry_stable={rep.burnin_carrier_registry_stable} | "
            f"active_untouched={rep.burnin_active_tables_untouched}"
        )
    print(
        f"Sacred SHA-256 Immutability   : verified "
        f"(sol_engine={sacred_after['sol_engine_sha256'][:12]}.., unchanged={sacred_unchanged})"
    )
    print("-" * 124)
    c_hex = {k: f"0x{v:016x}" for k, v in sorted(r24.core_wideword_outputs.items())}
    print(
        f"  [L21-24 FAST] ok={r24.all_assertions_passed} | "
        f"reduce_sum={r24.tensor_reduce_sum_report.result.assembled_values} | "
        f"bypasses={len(r24.bypass_report.bypass_routes_applied)} | cores={c_hex}"
    )
    if rep.level24_260basin_full_rk4_report is not None:
        r_rk4 = rep.level24_260basin_full_rk4_report
        print("-" * 124)
        print(
            f"  [L21-24 260-BASIN RK4] ok={r_rk4.all_assertions_passed} | "
            f"basins={r_rk4.total_semantic_basins} | "
            f"PML_refl={r_rk4.pml_report.reflection_score:.5f} | "
            f"opt_speedup={r_rk4.optimization_report.performance_comparison.get('improvement_pct', 0.0):.2f}%"
        )
    print("-" * 124)
    for fc in rep.fault_audit_cases:
        print(
            f"  [FAULT AUDIT] {fc.fault_id:52s} | blocked/quar={str(fc.blocked_or_quarantined):5s} | "
            f"rollback={str(fc.rollback_verified):5s} | active_intact={str(fc.active_registry_untouched):5s}"
        )
    print("=" * 124)

    ok = bool(
        rep.rc2_capability_valid
        and rep.final_sovereign_level == 24
        and rep.level11_fast_report.all_cases_passed
        and rep.level12_32bit_fast_report.all_cases_passed
        and rep.level13_64bit_fast_report.all_cases_passed
        and rep.level14_simd_hcam_fast_report.all_cases_passed
        and rep.level17_atomic_commit_fast_report.all_cases_passed
        and rep.level20_gc_compaction_fast_report.passed
        and rep.level21_wavefront_fast_report.all_assertions_passed
        and rep.level22_tensor_fast_report.all_assertions_passed
        and rep.level23_pipeline_fast_report.all_assertions_passed
        and rep.level24_optimization_fast_report.all_assertions_passed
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
        and rep.court_specialized_reviews_all_passed
        and rep.promotion_court_approved
        and len(rep.ranger_actors) == 20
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
            rep.level24_260basin_full_rk4_report is None
            or (
                rep.level24_260basin_full_rk4_report.all_assertions_passed
                and rep.level24_260basin_full_rk4_report.total_semantic_basins == 260
            )
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
