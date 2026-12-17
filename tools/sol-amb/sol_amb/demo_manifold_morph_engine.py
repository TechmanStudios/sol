#!/usr/bin/env python3
"""
CLI Runner for SOL-AMB Morphogenic Manifold Engine (`demo_manifold_morph_engine.py`)
====================================================================================
Executes 4-worker parallel spatiotemporal tensor flow & Proof-Carrying Manifold
Morphing across Missions M1-M4 inside the configurable `[$0.50, $1.00]` run budget
window, persisting verified morphisms and Lean 4.36.0 proofs to
`data/rsi/amb_manifold_morphisms.json`.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
if str(_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PKG_ROOT))

from sol_amb.manifold_morph_engine import (
    AdaptiveBudgetGovernor,
    MorphogenicEngineReport,
    SOLMorphogenicManifoldEngine,
)


def print_morphogenic_summary(report: MorphogenicEngineReport, out_path: Path) -> None:
    print("\n" + "=" * 98)
    print("SOL-AMB MORPHOGENIC MANIFOLD ENGINE — PARALLEL GEMINI 4 + LEAN 4.36.0 SUMMARY")
    print("=" * 98)
    print(f"Timestamp (UTC)          : {report.timestamp_utc}")
    print(f"Wall-Clock Elapsed       : {report.wall_clock_sec:.2f}s (parallel workers={report.workers_parallelism})")
    print(f"Sacred Hashes Intact     : {report.sacred_hashes_intact}")
    print(f"Missions Solved          : {report.missions_solved}/{report.total_missions}")
    print(f"Pareto Deepening Waves   : {report.pareto_deepening_waves_run}")
    if report.llm_telemetry:
        t = report.llm_telemetry
        lo, hi = report.budget_target_window_usd
        print(
            f"Current Run Telemetry    : {t.get('last_run_calls', t.get('session_calls', 0))} HTTP attempts "
            f"(Carbon={t.get('last_run_carbon_calls', 0)}, Neon={t.get('last_run_neon_calls', 0)}), "
            f"in={t.get('last_run_tokens_in', 0):,d} + out={t.get('last_run_tokens_out', 0):,d} "
            f"(vis={t.get('last_run_visible_tokens_out', 0):,d}, think={t.get('last_run_thinking_tokens', 0):,d}), "
            f"true_cost=${t.get('last_run_cost_usd', t.get('session_cost_usd', 0.0)):.4f} "
            f"(target window ${lo:.2f}-${hi:.2f})"
        )
        print(
            f"Cumulative Ledger Totals : {t.get('session_calls', 0)} calls, "
            f"tokens={t.get('session_tokens_in', 0):,d}+{t.get('session_tokens_out', 0):,d}, "
            f"cost=${t.get('session_cost_usd', 0.0):.4f}"
        )

    for mr in report.missions:
        print("\n" + "-" * 98)
        print(f"[{mr.mission_id}] {mr.title}")
        print(
            f"  Solved / Waves     : {mr.solved} (waves={mr.waves_executed}, "
            f"candidates={mr.candidates_evaluated}, winner={mr.winning_persona})"
        )
        print(f"  Pareto Progression : {mr.pareto_progression} (best={mr.best_pareto_score:.3f})")
        print(f"  Winning Hypothesis : {mr.winning_hypothesis[:220]}")
        print(f"  Winning Metrics    : {json.dumps(mr.winning_metrics)}")
        print(
            f"  Lean 4.36.0 Thm    : {mr.lean_theorem_full_name} (axioms={mr.lean_axioms}, "
            f"witness={mr.lean_witness_full_name})"
        )

    print("\n" + "=" * 98)
    print(f"Persisted Morphogenic Manifold Artifact -> {out_path}")
    print("=" * 98)


def main() -> int:
    ap = argparse.ArgumentParser(description="Run SOL-AMB Parallel Morphogenic Manifold Engine")
    ap.add_argument("--min-budget-usd", "--min-usd", dest="min_budget_usd", type=float, default=0.50)
    ap.add_argument("--max-budget-usd", "--max-usd", dest="max_budget_usd", type=float, default=1.25)
    ap.add_argument("--hard-cap-usd", type=float, default=1.50)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-waves", type=int, default=3)
    ap.add_argument("--resume-from", type=str, default="")
    ap.add_argument(
        "--out",
        type=str,
        default=str(_SOL_ROOT / "data" / "rsi" / "amb_manifold_morphisms.json"),
    )
    args = ap.parse_args()

    gov = AdaptiveBudgetGovernor(
        min_target_usd=args.min_budget_usd,
        max_target_usd=args.max_budget_usd,
        hard_cap_usd=args.hard_cap_usd,
    )
    out_path = Path(args.out)
    engine = SOLMorphogenicManifoldEngine(
        governor=gov,
        max_workers=args.workers,
        max_waves_per_mission=args.max_waves,
        verbose=True,
    )
    resume_path = Path(args.resume_from) if args.resume_from else None
    report = engine.run_all_missions(
        checkpoint_path=out_path.with_name("amb_manifold_morph_checkpoint.json"),
        resume_report_path=resume_path,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(asdict(report), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print_morphogenic_summary(report, out_path)
    return 0 if report.missions_solved == report.total_missions else 1


if __name__ == "__main__":
    raise SystemExit(main())
