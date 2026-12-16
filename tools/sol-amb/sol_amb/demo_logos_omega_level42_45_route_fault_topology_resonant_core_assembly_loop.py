#!/usr/bin/env python3
"""
Demo CLI: Levels 42–45 42-Case Route/Optimization Fault Matrices, Multi-Manifold
Sovereign Topology Relocation & Concurrent Reshaping, Entangled Resonant Wavefront
Feedback & Autonomous Cadence Sync, and 2/4/8-Core Sovereign Multi-Core Assembly &
Pipeline Calibration Omega (ω) CSM Ladder
(`tools/sol-amb/sol_amb/demo_logos_omega_level42_45_route_fault_topology_resonant_core_assembly_loop.py`)
=========================================================================================================
Steps `sol_sovereign_runtime` incrementally across 35 Sovereign upgrades:
  `10 -> 11 -> ... -> 41 -> 42 -> 43 -> 44 -> 45`
under undecuple (`11/11`) Lean 4.36.0 Proof-Carrying Code (`ProofCarryingPassCertificate`),
`SOL-WAVEGUIDE-RC2`, ALL 38 Sovereign Rangers (158 specialized Level 18-45 `PromotionCourt`
report/packet/docket/manifest reviews), multi-cycle shadow burn-in, live 4-Manifold x 65-Basin
(`260`-Basin) `SOLEngine` RK4 simulation, and 6-way adversarial fault & automatic rollback auditing.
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

from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel42To45Bridge
from tools.cloud.job_entrypoint import verify_sacred_hashes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Level 10 -> 45 Route Fault, Topology Relocation, Resonant Cadence & Multi-Core Assembly 38-Ranger Ladder"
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
        help="Also execute live 4-Manifold x 65-basin (260-basin) SOLEngine RK4 suite across Levels 42-45.",
    )
    parser.add_argument(
        "--burnin-cycles",
        type=int,
        default=4,
        help="Number of bounded Levels 42-45 shadow burn-in cycles.",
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

    bridge = AMBLogosOmegaLevel42To45Bridge(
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

    r45 = rep.level45_core_assembly_fast_report
    b41 = rep.base_level41_session_report
    final_obs = r45.resonant_feedback_report.result.final_observation

    print("=" * 142)
    print(
        f"LEVELS 42 -> 43 -> 44 -> 45 ROUTE FAULT MATRICES, TOPOLOGY RELOCATION, RESONANT CADENCE & MULTI-CORE ASSEMBLY LADDER "
        f"(mode={args.mode}, rt={args.runtime_mode})"
    )
    print("=" * 142)
    print(f"Hydrated From Disk Ledger     : {rep.hydrated_from_ledger}")
    print(
        f"Undecuple Lean 4 PCC Certs    : "
        f"omega={rep.omega_rc2_admission_decision.admission_status} | "
        f"multilane={rep.multilane_rc2_admission_decision.admission_status} | "
        f"simd_hcam={rep.simd_hcam_rc2_admission_decision.admission_status} | "
        f"entangled_2pc={rep.entangled_atomic_rc2_admission_decision.admission_status} | "
        f"sharded_s2pl_gc={rep.sharded_tx_gc_rc2_admission_decision.admission_status} | "
        f"wavefront_tensor_pipe={rep.wavefront_tensor_pipeline_rc2_admission_decision.admission_status} | "
        f"rebalance_reloc_sync={rep.rebalance_reloc_sync_rc2_admission_decision.admission_status} | "
        f"court_cal_synth_reshape={rep.court_cal_synth_reshape_rc2_admission_decision.admission_status} | "
        f"cadence_entangled_fb_gov={rep.cadence_entangled_feedback_gov_rc2_admission_decision.admission_status} | "
        f"arith_atomic_reloc_fault_reb={rep.arith_atomic_reloc_fault_rebal_rc2_admission_decision.admission_status} | "
        f"route_fault_topo_res_core={rep.route_fault_topo_resonant_core_asm_rc2_admission_decision.admission_status}"
    )
    print(
        f"23rd Theorem Lean 4 Binding   : {rep.route_fault_topo_resonant_core_asm_pcc_certificate.certificate_id} "
        f"({rep.route_fault_topo_resonant_core_asm_pcc_certificate.lean_theorem_full_name})"
    )
    print(
        f"Incremental Sovereign Ladder  : 10 -> ... -> {b41.final_sovereign_level} -> "
        f"{rep.level42_runtime_result.final_level} (Route Faults) -> "
        f"{rep.level43_runtime_result.final_level} (Topology Reloc) -> "
        f"{rep.level44_runtime_result.final_level} (Resonant Cadence) -> "
        f"{rep.level45_runtime_result.final_level} (Multi-Core Assembly)"
    )
    print(
        f"38 Sovereign Rangers -> Court : PromotionCourt={rep.promotion_court_approved} "
        f"({len(rep.ranger_packets)} packets across {len(rep.ranger_actors)} Rangers) | "
        f"RF42={rep.route_fault_ranger_all_packets_ready} | "
        f"TR43={rep.topology_relocation_ranger_all_packets_ready} | "
        f"RC44={rep.resonant_cadence_ranger_all_packets_ready} | "
        f"CA45={rep.core_assembly_ranger_all_packets_ready} | "
        f"CourtReviews({rep.court_specialized_reviews_count})={rep.court_specialized_reviews_all_passed}"
    )
    print(f"Ranger Roster (38)            : {rep.ranger_actors}")
    print(
        f"L42-45 Core Verification      : "
        f"faults={r45.route_fault_matrix_report.passed_cases}+"
        f"{r45.optimization_regression_report.passed_cases}/42 (rb7={len(r45.route_rebalance_rollback_report.results)}/7) | "
        f"topo={r45.topology_shape_before.node_count}n/{r45.topology_shape_before.edge_count}e "
        f"(reshape_4x16_to_8x8={r45.multimanifold_reshape_report.result.success}) | "
        f"res_drift={final_obs.cadence_drift:.5f} (coh={final_obs.resonant_phase_coherence:.3f}) | "
        f"cores=2+4+8 (disjoint_16lane={r45.disjoint_binding_audit_8_on_16['disjoint']})"
    )
    print(
        f"Tamper-Evident RuntimeLedger  : valid={rep.runtime_ledger_report.passed_validation} "
        f"({len(rep.runtime_ledger_report.entries)} entries)"
    )
    if rep.burnin_report is not None:
        print(
            f"Levels 42-45 Burn-In ({rep.burnin_report.result.cycles_completed} cyc)  : "
            f"passed_audit={rep.burnin_report.passed_audit} | "
            f"registry_stable={rep.burnin_carrier_registry_stable} | "
            f"active_untouched={rep.burnin_active_tables_untouched}"
        )
    print(
        f"Sacred SHA-256 Immutability   : verified "
        f"(sol_engine={sacred_after['sol_engine_sha256'][:12]}.., unchanged={sacred_unchanged})"
    )
    print("-" * 142)
    m_hex = {k: f"0x{v:016x}" for k, v in sorted(r45.manifold_wideword_outputs.items())}
    print(
        f"  [L42-45 FAST] ok={r45.all_assertions_passed} | "
        f"hash={r45.reproducibility_hash} | manifolds={m_hex}"
    )
    if rep.level45_260basin_full_rk4_report is not None:
        r_rk4 = rep.level45_260basin_full_rk4_report
        print("-" * 142)
        print(
            f"  [L42-45 260-BASIN RK4] ok={r_rk4.all_assertions_passed} | "
            f"basins={r_rk4.total_semantic_basins} | "
            f"hash={r_rk4.reproducibility_hash} | "
            f"parity={r_rk4.reproducibility_hash == r45.reproducibility_hash}"
        )
    print("-" * 142)
    for fc in rep.fault_audit_cases:
        print(
            f"  [FAULT AUDIT] {fc.fault_id:58s} | blocked/quar={str(fc.blocked_or_quarantined):5s} | "
            f"rollback={str(fc.rollback_verified):5s} | active_intact={str(fc.active_registry_untouched):5s}"
        )
    print("=" * 142)

    ok = bool(
        rep.rc2_capability_valid
        and rep.final_sovereign_level == 45
        and b41.final_sovereign_level == 41
        and b41.promotion_court_approved
        and rep.level42_route_fault_fast_report.all_assertions_passed
        and rep.level43_topology_relocation_fast_report.all_assertions_passed
        and rep.level44_resonant_cadence_fast_report.all_assertions_passed
        and rep.level45_core_assembly_fast_report.all_assertions_passed
        and rep.route_fault_ranger_all_packets_ready
        and rep.topology_relocation_ranger_all_packets_ready
        and rep.resonant_cadence_ranger_all_packets_ready
        and rep.core_assembly_ranger_all_packets_ready
        and rep.court_specialized_reviews_count == 158
        and rep.court_specialized_reviews_all_passed
        and rep.promotion_court_approved
        and len(rep.ranger_actors) == 38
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
            rep.level45_260basin_full_rk4_report is None
            or (
                rep.level45_260basin_full_rk4_report.all_assertions_passed
                and rep.level45_260basin_full_rk4_report.total_semantic_basins == 260
                and rep.level45_260basin_full_rk4_report.reproducibility_hash
                == r45.reproducibility_hash
            )
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
