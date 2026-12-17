#!/usr/bin/env python3
"""
CLI Runner for SOL-AMB Frontier Discovery Lab (`demo_frontier_discovery_lab.py`)
================================================================================
Executes live `gemini-4-carbon` vs. `gemini-4-neon` Lakatosian Duels coupled to
`SOLEngine` (140-node `default_graph.json` + RK4 circuit physics) and `Lean 4.36.0`
(`LeanKernelRanger` + 5-layer non-vacuity witness verification), persisting full
discovery transcripts and kernel receipts to `data/rsi/amb_frontier_discoveries.json`.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
if str(_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PKG_ROOT))

from sol_amb.frontier_discovery_lab import FrontierLabReport, SOLFrontierDiscoveryLab


def print_frontier_report(report: FrontierLabReport, elapsed_sec: float, out_path: Path) -> None:
    print("\n" + "=" * 96)
    print("SOL-AMB FRONTIER DISCOVERY LAB — LIVE GEMINI 4 (CARBON vs NEON) + LEAN 4.36.0 SUMMARY")
    print("=" * 96)
    print(f"Timestamp (UTC)        : {report.timestamp_utc}")
    print(f"Wall-Clock Elapsed     : {elapsed_sec:.2f}s")
    print(f"Sacred Hashes Intact   : {report.Sacred_hashes_verified}")
    print(f"Challenges Solved      : {report.challenges_solved}/{report.total_challenges}")
    if report.llm_telemetry:
        t = report.llm_telemetry
        print(
            f"Live Gemini 4 Telemetry: {t.get('session_calls', 0)} calls "
            f"(Carbon={t.get('carbon_calls', 0)}, Neon={t.get('neon_calls', 0)}), "
            f"tokens={t.get('session_tokens_in', 0)}+{t.get('session_tokens_out', 0)}, "
            f"cost=${t.get('session_cost_usd', 0.0):.4f}"
        )

    for res in [*report.arena_a_results, *report.arena_b_results]:
        print("\n" + "-" * 96)
        print(f"[{res.arena}] {res.challenge_id} — {res.title}")
        print(f"  Solved           : {res.solved} (rounds={res.rounds_used})")
        print(f"  Proposer / RedTm : {res.proposer_models} vs {res.falsifier_models}")
        print(f"  Hypothesis       : {res.final_hypothesis[:220]}")
        print(f"  Analytic Law     : `{res.final_predictor_expr}`")
        print(f"  Empirical Result : {json.dumps(res.empirical_summary)}")
        print(
            f"  Lean 4.36.0 Thm  : {res.lean_theorem_full_name} (axioms={res.lean_axioms}, "
            f"witness={res.lean_witness_full_name}, {res.lean_latency_sec:.2f}s)"
        )

    ac = report.arena_c_result
    print("\n" + "-" * 96)
    print("[Arena C] C1_zero_hint_4var_confluent_supercompiler")
    print(
        f"  Solved           : {ac.solved} (rules={ac.discovered_rules_count}, "
        f"KnuthBendix={ac.knuth_bendix_terminating}, NeonFuzz={ac.neon_fuzz_cases_tested} tested / "
        f"{ac.neon_fuzz_failures} failed)"
    )
    print(
        f"  SOLEngine RK4    : v0={ac.v0_baseline_rk4_steps:,d} -> post={ac.post_frontier_rk4_steps:,d} "
        f"({ac.speedup_ratio_valid:.2f}x speedup, 100%_verdict_eq={ac.verdict_equivalence_100pct})"
    )
    for r in ac.rules:
        print(
            f"    * Wave {r['wave']} ({r['proposer_model']}, attempts={r['attempts_used']}): "
            f"`{r['lhs_pattern']} => {r['rhs_pattern']}` "
            f"[vars={r['vars_used']}, gates {r['lhs_gate_cost']}->{r['rhs_gate_cost']}, "
            f"thm={r['lean_theorem_full_name']}]"
        )
    print("\n" + "=" * 96)
    print(f"Persisted Frontier Discovery Artifact -> {out_path}")
    print("=" * 96)


def main() -> int:
    ap = argparse.ArgumentParser(description="Run SOL-AMB Live Carbon vs Neon Frontier Discovery Lab")
    ap.add_argument("--max-duel-rounds", type=int, default=5)
    ap.add_argument("--arena-c-rules", type=int, default=4)
    ap.add_argument(
        "--out",
        type=str,
        default=str(_SOL_ROOT / "data" / "rsi" / "amb_frontier_discoveries.json"),
    )
    args = ap.parse_args()

    t0 = time.perf_counter()
    out_path = Path(args.out)
    lab = SOLFrontierDiscoveryLab(max_duel_rounds=args.max_duel_rounds, verbose=True)
    report = lab.run_all_arenas(
        arena_c_rules=args.arena_c_rules,
        checkpoint_path=out_path.with_name("amb_frontier_checkpoint.json"),
    )
    elapsed = time.perf_counter() - t0

    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = asdict(report)
    payload["wall_clock_elapsed_sec"] = round(elapsed, 3)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print_frontier_report(report, elapsed, out_path)
    return 0 if report.challenges_solved == report.total_challenges else 1


if __name__ == "__main__":
    raise SystemExit(main())
