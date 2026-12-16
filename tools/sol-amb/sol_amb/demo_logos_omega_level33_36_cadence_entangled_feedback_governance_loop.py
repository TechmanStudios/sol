#!/usr/bin/env python3
"""
Demo CLI: Levels 33–36 Multi-Manifold Temporal Cadence & Tick-Aligned Consensus,
Entangled Wavefront Propagation & Unanimous Synchronized Sequencer Commits,
Multi-Axis Closed-Loop Entangled Feedback Contraction & Passive PML Damping,
and Acyclic DAG Scheduled Sovereign Runtime Governance Omega (ω) CSM Ladder
(`tools/sol-amb/sol_amb/demo_logos_omega_level33_36_cadence_entangled_feedback_governance_loop.py`)
===================================================================================================
Steps `sol_sovereign_runtime` incrementally across 26 Sovereign upgrades:
  `10 -> 11 -> 12 -> 13 -> 14 -> 15 -> 16 -> 17 -> 18 -> 19 -> 20 -> 21 -> 22 -> 23 -> 24 -> 25 -> 26 -> 27 -> 28 -> 29 -> 30 -> 31 -> 32 -> 33 -> 34 -> 35 -> 36`
under nonuple Lean 4.36.0 Proof-Carrying Code (`ProofCarryingPassCertificate`),
`SOL-WAVEGUIDE-RC2`, ALL 31 Sovereign Rangers (`48/48` composite arithmetic + atomic-consensus
gates + 86 specialized Level 18-36 `PromotionCourt` report/packet/docket/manifest reviews),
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

from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel33To36Bridge
from tools.cloud.job_entrypoint import verify_sacred_hashes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Level 10 -> 36 Temporal Cadence, Entangled Commits, Multi-Axis Feedback & Runtime Governance 31-Ranger Ladder"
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
        help="Also execute live 4-Manifold x 65-basin (260-basin) SOLEngine RK4 suite across Levels 33-36.",
    )
    parser.add_argument(
        "--burnin-cycles",
        type=int,
        default=4,
        help="Number of bounded Levels 33-36 shadow burn-in cycles.",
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

    bridge = AMBLogosOmegaLevel33To36Bridge(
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

    r36 = rep.level36_sovereign_runtime_fast_report
    fb = r36.entangled_feedback_loop_report.result.final_state
    gates_true = sum(1 for v in r36.runtime_gate_snapshot.gates_status.values() if v)
    gates_tot = len(r36.runtime_gate_snapshot.gates_status)
    print("=" * 136)
    print(
        f"LEVELS 33 -> 34 -> 35 -> 36 TEMPORAL CADENCE, ENTANGLED SEQUENCER COMMITS, MULTI-AXIS FEEDBACK & RUNTIME GOVERNANCE LADDER "
        f"(mode={args.mode}, rt={args.runtime_mode})"
    )
    print("=" * 136)
    print(f"Hydrated From Disk Ledger     : {rep.hydrated_from_ledger}")
    print(
        f"Nonuple Lean 4 PCC Certs      : "
        f"omega={rep.omega_rc2_admission_decision.admission_status} | "
        f"multilane={rep.multilane_rc2_admission_decision.admission_status} | "
        f"simd_hcam={rep.simd_hcam_rc2_admission_decision.admission_status} | "
        f"entangled_2pc={rep.entangled_atomic_rc2_admission_decision.admission_status} | "
        f"sharded_s2pl_gc={rep.sharded_tx_gc_rc2_admission_decision.admission_status} | "
        f"wavefront_tensor_pipe={rep.wavefront_tensor_pipeline_rc2_admission_decision.admission_status} | "
        f"rebalance_reloc_sync={rep.rebalance_reloc_sync_rc2_admission_decision.admission_status} | "
        f"court_cal_synth_reshape={rep.court_cal_synth_reshape_rc2_admission_decision.admission_status} | "
        f"cadence_entangled_fb_gov={rep.cadence_entangled_feedback_gov_rc2_admission_decision.admission_status}"
    )
    print(
        f"21st Theorem Lean 4 Binding   : {rep.cadence_entangled_feedback_gov_pcc_certificate.certificate_id} "
        f"({rep.cadence_entangled_feedback_gov_pcc_certificate.lean_theorem_full_name})"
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
        f"{rep.level28_runtime_result.final_level} -> {rep.level29_runtime_result.final_level} -> "
        f"{rep.level30_runtime_result.final_level} -> {rep.level31_runtime_result.final_level} -> "
        f"{rep.level32_runtime_result.final_level} -> "
        f"{rep.level33_runtime_result.final_level} (Cadence) -> "
        f"{rep.level34_runtime_result.final_level} (Entangled Commit) -> "
        f"{rep.level35_runtime_result.final_level} (Entangled Feedback) -> "
        f"{rep.level36_runtime_result.final_level} (Runtime Governance)"
    )
    print(
        f"31 Sovereign Rangers -> Court : PromotionCourt={rep.promotion_court_approved} "
        f"({len(rep.ranger_packets)} packets across {len(rep.ranger_actors)} Rangers) | "
        f"WA_20={rep.waveguide_arithmetic_20_gates_all_passed} | "
        f"AC_28={rep.atomic_consensus_28_gates_all_passed} | "
        f"CourtReviews({rep.court_specialized_reviews_count})={rep.court_specialized_reviews_all_passed}"
    )
    print(f"Ranger Roster (31)            : {rep.ranger_actors}")
    print(
        f"Cadence / Entangled / FB / Gov: cad_skew={r36.cadence_sync_report.global_skew:.4f}->{r36.candidate_post_sync_skew:.4f} | "
        f"tick={r36.transaction_cadence_report.decision.committed_tick} | "
        f"seq_bar={r36.synchronized_commit_barrier.satisfied} | "
        f"fb_drift=(phase={fb.drift:.4f}, cad={fb.cadence_drift:.4f}, car={fb.carrier_error:.4f}) | "
        f"dag={r36.topological_ordered_levels} | gates={gates_true}/{gates_tot}"
    )
    print(
        f"Tamper-Evident RuntimeLedger  : valid={rep.runtime_ledger_report.passed_validation} "
        f"({len(rep.runtime_ledger_report.entries)} entries)"
    )
    if rep.burnin_report is not None:
        print(
            f"Levels 33-36 Burn-In ({rep.burnin_report.result.cycles_completed} cyc)  : "
            f"passed_audit={rep.burnin_report.passed_audit} | "
            f"registry_stable={rep.burnin_carrier_registry_stable} | "
            f"active_untouched={rep.burnin_active_tables_untouched}"
        )
    print(
        f"Sacred SHA-256 Immutability   : verified "
        f"(sol_engine={sacred_after['sol_engine_sha256'][:12]}.., unchanged={sacred_unchanged})"
    )
    print("-" * 136)
    m_hex = {k: f"0x{v:016x}" for k, v in sorted(r36.manifold_wideword_outputs.items())}
    print(
        f"  [L33-36 FAST] ok={r36.all_assertions_passed} | "
        f"hash={r36.reproducibility_hash} | manifolds={m_hex}"
    )
    if rep.level36_260basin_full_rk4_report is not None:
        r_rk4 = rep.level36_260basin_full_rk4_report
        print("-" * 136)
        print(
            f"  [L33-36 260-BASIN RK4] ok={r_rk4.all_assertions_passed} | "
            f"basins={r_rk4.total_semantic_basins} | "
            f"hash={r_rk4.reproducibility_hash} | "
            f"parity={r_rk4.reproducibility_hash == r36.reproducibility_hash}"
        )
    print("-" * 136)
    for fc in rep.fault_audit_cases:
        print(
            f"  [FAULT AUDIT] {fc.fault_id:58s} | blocked/quar={str(fc.blocked_or_quarantined):5s} | "
            f"rollback={str(fc.rollback_verified):5s} | active_intact={str(fc.active_registry_untouched):5s}"
        )
    print("=" * 136)

    ok = bool(
        rep.rc2_capability_valid
        and rep.final_sovereign_level == 36
        and rep.level11_fast_report.all_cases_passed
        and rep.level12_32bit_fast_report.all_cases_passed
        and rep.level13_64bit_fast_report.all_cases_passed
        and rep.level14_simd_hcam_fast_report.all_cases_passed
        and rep.level17_atomic_commit_fast_report.all_cases_passed
        and rep.level20_gc_compaction_fast_report.passed
        and rep.level24_optimization_fast_report.all_assertions_passed
        and rep.level28_propagation_fast_report.all_assertions_passed
        and rep.level32_reshape_fast_report.all_assertions_passed
        and rep.level33_cadence_fast_report.all_assertions_passed
        and rep.level34_entangled_commit_fast_report.all_assertions_passed
        and rep.level35_entangled_feedback_fast_report.all_assertions_passed
        and rep.level36_sovereign_runtime_fast_report.all_assertions_passed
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
        and rep.cadence_ranger_all_packets_ready
        and rep.entangled_commit_ranger_all_packets_ready
        and rep.entangled_feedback_ranger_all_packets_ready
        and rep.sovereign_runtime_ranger_all_packets_ready
        and rep.court_specialized_reviews_count == 86
        and rep.court_specialized_reviews_all_passed
        and rep.promotion_court_approved
        and len(rep.ranger_actors) == 31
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
            rep.level36_260basin_full_rk4_report is None
            or (
                rep.level36_260basin_full_rk4_report.all_assertions_passed
                and rep.level36_260basin_full_rk4_report.total_semantic_basins == 260
                and rep.level36_260basin_full_rk4_report.reproducibility_hash
                == rep.level36_sovereign_runtime_fast_report.reproducibility_hash
            )
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
