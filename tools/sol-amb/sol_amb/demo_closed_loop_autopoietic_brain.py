#!/usr/bin/env python3
"""
CLI Runner for the Closed-Loop Autopoietic Brain (`demo_closed_loop_autopoietic_brain.py`)
==========================================================================================
Runs the calibrated Two-Stage `gemini-4-carbon` / `gemini-4-neon` + `Lean 4.36.0`
Hippocampal Dream Architect across Challenges `H1`–`H3`, consolidates the certified
`id >= 1000` ensembles via `DreamCycle` into `data/memory_graph.json`, and verifies
`0`-LLM cold-boot persistence under `ZeroLLMGuardBackend`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
for _p in (_PKG_ROOT, _SOL_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_amb.hippocampal_dream_architect import run_closed_loop_autopoietic_brain


def main() -> int:
    parser = argparse.ArgumentParser(description="SOL-AMB Closed-Loop Autopoietic Brain Runner")
    parser.add_argument("--workers", type=int, default=4, help="Parallel Stage-A Gemini 4 workers (default: 4)")
    parser.add_argument("--max-waves", type=int, default=2, help="Max waves per challenge (default: 2)")
    parser.add_argument("--max-usd", type=float, default=0.85, help="Target true-USD ceiling (default: 0.85)")
    parser.add_argument("--hard-cap-usd", type=float, default=1.00, help="Hard true-USD circuit breaker (default: 1.00)")
    parser.add_argument(
        "--output",
        type=Path,
        default=_SOL_ROOT / "data" / "rsi" / "amb_hippocampal_dreams.json",
        help="Output JSON artifact path",
    )
    args = parser.parse_args()

    result = run_closed_loop_autopoietic_brain(
        workers=args.workers,
        max_waves_per_challenge=args.max_waves,
        max_target_usd=args.max_usd,
        hard_cap_usd=args.hard_cap_usd,
        output_path=args.output,
        verbose=True,
    )
    ok = bool(result.get("all_challenges_solved")) and bool(result.get("cold_boot_zero_llm_passed"))
    print(
        json.dumps(
            {
                "all_challenges_solved": result.get("all_challenges_solved"),
                "cold_boot_zero_llm_passed": result.get("cold_boot_zero_llm_passed"),
                "true_thinking_inclusive_cost_usd": result.get("true_thinking_inclusive_cost_usd"),
                "elapsed_sec": result.get("elapsed_sec"),
                "output": str(args.output),
            },
            indent=2,
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
