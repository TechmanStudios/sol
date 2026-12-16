#!/usr/bin/env python3
"""
Demo CLI: Full-Stack Omega (ω) CSM & SOL-WAVEGUIDE-RC2 Deep-Dive Loop
(`tools/sol-amb/sol_amb/demo_omega_waveguide_loop.py`)
=====================================================================
Runs end-to-end discovery, empirical Lakatosian falsification, `Lean 4.36.0`
proof verification, `AMBPromotionCourt` adjudication, and full multi-pass
`SOL-WAVEGUIDE-RC2` session + hash-chained trace ledger + deterministic pass
replay + session verification + PCC cost-model autotuning across all 7
Waveguide & Omega CSM theorem families and 11 workloads:
  1. `wideword_algebraic_compaction`
  2. `prefix_carry_tree_associativity`
  3. `branch_diamond_predication_lowering`
  4. `superblock_wavefront_hazard_commutativity`
  5. `v1_channel_kernel_fusion`
  6. `pdm_orthogonal_carrier_closure` (Phase 3 ΔL Stage 1)
  7. `omega_csm_pml_carrier_relocation_genesis` (Phase 3 ΔL Stage 2)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
if str(_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PKG_ROOT))

from sol_amb.demo_waveguide_pcc_loop import build_waveguide_replay_script
from sol_amb.llm_synthesizer import ScriptedReplayLLMBackend, SolLLMBackend
from sol_amb.waveguide_inventor import AMBWaveguideRSISession


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run Full-Stack Omega (ω) CSM & SOL-WAVEGUIDE-RC2 7-Theorem Discovery Loop"
    )
    parser.add_argument(
        "--mode",
        choices=("live", "replay"),
        default="replay",
        help="Use 'live' for Gemini 4 (Carbon/Neon) API calls or 'replay' for deterministic Lakatos+Lean4 test.",
    )
    parser.add_argument(
        "--persist",
        type=str,
        default="",
        help="Optional JSON ledger path to persist and hydrate promoted Omega CSM Waveguide theorems.",
    )
    args = parser.parse_args()

    if args.mode == "live":
        backend = SolLLMBackend(verbose=True)
    else:
        backend = ScriptedReplayLLMBackend(
            build_waveguide_replay_script(include_omega_deep_stack=True),
            model_label="gemini-4-carbon (replay)",
        )

    ledger_path = Path(args.persist) if args.persist else None
    session = AMBWaveguideRSISession(
        backend=backend,
        max_repair_rounds=3,
        persist_ledger_path=ledger_path,
        enable_persistence=bool(args.persist),
        include_omega_deep_stack=True,
    )
    report = session.run()

    print("=" * 100)
    print(f"SOL-AMB OMEGA (ω) CSM & FULL-STACK WAVEGUIDE RC2 DISCOVERY LOOP (mode={args.mode})")
    print("=" * 100)
    print(f"Hydrated from disk          : {report.hydrated_from_disk} ({report.hydrated_pass_ids})")
    print(f"Raw Physical RK4/PDM/Stage  : {report.raw_physical_ops:,}")
    print(f"Post-PCC Physical Ops       : {report.post_pcc_physical_ops:,}")
    phys_ratio = report.raw_physical_ops / max(1, report.post_pcc_physical_ops)
    work_ratio = report.raw_total_work_ops / max(1, report.post_pcc_total_work_ops)
    print(
        f"Physical Op Reduction       : {phys_ratio:.2f}x "
        f"({report.raw_total_work_ops:,} -> {report.post_pcc_total_work_ops:,} total ops = {work_ratio:.2f}x)"
    )
    print(
        f"2-Stage Ontological Ξ_t     : {report.xi_before_genesis:.2f} -> "
        f"{report.xi_mid_after_pdm_genesis:.2f} (post-PDM) -> "
        f"{report.xi_after_genesis:.2f} (post-Omega-CSM) [Ξ_crit = 2.00]"
    )
    print(f"100% Verdict Equivalence    : {report.verdict_equivalence_100pct}")
    print(f"100% Reg/Flag/Chan/Demod Eq : {report.value_equivalence_100pct}")
    print(
        f"RC2 PCC Decisions Valid     : {report.rc2_all_decisions_valid} "
        f"({len(report.rc2_certificates)} certificates minted)"
    )
    print(
        f"RC2 Multi-Pass Session      : verified={report.rc2_session_verified} | "
        f"replay_verified={report.rc2_replay_verified} | "
        f"autotuner={report.autotuner_selected_form}"
    )
    print(
        f"RC2 Session Digest Chain    : inv={report.rc2_invocation_digest[:12]}.. | "
        f"ledger={report.rc2_trace_ledger_digest[:12]}.. | "
        f"replay={report.rc2_replay_report_digest[:12]}.. | "
        f"case={report.rc2_session_case_digest[:12]}.."
    )
    print("-" * 100)

    for adm, cert in zip(report.admissions, report.rc2_certificates):
        score_str = f"{adm.utility_receipt.total_score:+.4f}" if adm.utility_receipt else "N/A"
        tag = "Phase-3 ΔL Genesis" if adm.is_genesis else "Phase-1 Channel"
        print(
            f"[{'ADMITTED TO RC2' if adm.promoted else 'BLOCKED'}] {adm.capsule_id} ({tag})\n"
            f"  Theorem : {adm.theorem_name} (axioms={list(adm.kernel_receipt.axioms_used)})\n"
            f"  Pass ID : {adm.pass_id} | Score={score_str} | Rounds={adm.repair_rounds} | Models={list(adm.models_used)}\n"
            f"  PCC Cert: {cert.certificate_id} (digest={cert.certificate_digest[:16]}...)"
        )

    print("-" * 100)
    for qid, t_raw in report.per_query_raw.items():
        t_pcc = report.per_query_after[qid]
        print(
            f"  {qid:48s} | ok={str(t_raw.passed):5s}->{str(t_pcc.passed):5s} | "
            f"ops={t_raw.total_work_ops:9,d}->{t_pcc.total_work_ops:7,d} | "
            f"via {t_pcc.accelerated_by} (rc2_exec={t_pcc.rc2_execution_digest[:10] or 'baseline'})"
        )
    print("=" * 100)

    if (
        not report.verdict_equivalence_100pct
        or not report.value_equivalence_100pct
        or not report.rc2_all_decisions_valid
        or not report.rc2_session_verified
        or not report.rc2_replay_verified
        or report.post_pcc_physical_ops >= report.raw_physical_ops
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
