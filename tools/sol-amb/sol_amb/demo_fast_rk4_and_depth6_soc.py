#!/usr/bin/env python3
"""
Unified Live & Cold-Boot Runner for `v0.62.0` (`209 -> 213` Global Claims, `66/66` Lean 4.36.0 Jobs):
Proof-Carrying Vectorized Fast RK4 Physics Accelerator &
`Depth-6` Pointer-Indirect + 8-Channel `SOL-WAVEGUIDE-RC2` Co-Processor SoC
(`tools/sol-amb/sol_amb/demo_fast_rk4_and_depth6_soc.py`)
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from pathlib import Path
from typing import Any, Dict

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_SCRATCH = _SOL_ROOT / "scratch"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_RSI, _SCRATCH):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from coding_library.library_agent import LuminaLibraryAgent
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from sol_lumina_waveguide_bridge import execute_depth6_pointer_soc_on_waveguide
from tools.cloud.job_entrypoint import verify_sacred_hashes

from sol_amb.fast_rk4_and_depth6_soc_pcc import (
    CANONICAL_DEPTH6_COPROC_ROM,
    CANONICAL_DEPTH6_POINTER_WALK_ROM,
    FastRK4AndDepth6SoCSynthesizer,
    benchmark_fast_vs_sacred_rk4,
    execute_depth6_pointer_soc_on_fast_rk4,
    execute_regfile_4x2bit_on_fast_rk4,
)
from sol_amb.frontier_discovery_lab import FreeFormLeanVerifier
from sol_amb.hippocampal_dream_architect import ZeroLLMGuardBackend
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import SolLLMBackend


def run_cold_boot_verification(rsi_dir: Path) -> Dict[str, Any]:
    """Re-verify all 4 `v0.62.0` missions (`A1`, `A2`, `L9`, `B3`) with `0` LLM calls."""
    t0 = time.time()
    guard = ZeroLLMGuardBackend()
    verifier = FreeFormLeanVerifier(LeanKernelRanger())
    lib = LuminaLibraryAgent()
    tag = uuid.uuid4().hex[:6].upper()

    data = json.loads((rsi_dir / "amb_fast_rk4_depth6_soc_pcc.json").read_text(encoding="utf-8"))
    lean_verified = 0
    for rec in data["missions"].values():
        base_ns = rec["lean_namespace"]
        cold_ns = f"{base_ns}_COLD_{tag}"
        cold_src = rec["lean_code"].replace(base_ns, cold_ns)
        rcpt = verifier.verify_freeform_discovery(cold_ns, rec["theorem_name"], rec["witness_name"], cold_src)
        assert rcpt.approved, f"Cold-boot Lean 4.36.0 failure on {base_ns}: {rcpt.rejection_reasons}"
        lean_verified += 1

    # 1. Re-verify Fast RK4 vs Sacred SOLEngine `< 1e-12` lockstep parity
    bench = benchmark_fast_vs_sacred_rk4(soc_cycles=1, regfile_cycles=2)
    assert bench["max_field_err"] < 1e-12 and bench["all_binary_exact"] is True

    # 2. Re-execute promoted `regfile_4x2bit` (`D = 5`) and `pointer_coprocessor_soc_2bit` (`D = 6`)
    rf4_code = lib.load_component("regfile_4x2bit") or ""
    soc6_code = lib.load_component("pointer_coprocessor_soc_2bit") or ""
    assert rf4_code and soc6_code, "Missing promoted Coding Library v6 components"

    rf4_res = execute_regfile_4x2bit_on_fast_rk4(
        rf4_code,
        [(1, 0, 1, 1, 1, 0, 1), (1, 1, 1, 0, 1, 1, 1), (0, 0, 0, 0, 0, 0, 1)],
    )
    walk_seq = [1, 1, 1, 1, 0]
    coproc_seq = [1, 1, 1, 1]
    rk4_walk = execute_depth6_pointer_soc_on_fast_rk4(soc6_code, CANONICAL_DEPTH6_POINTER_WALK_ROM, walk_seq)
    rk4_coproc = execute_depth6_pointer_soc_on_fast_rk4(soc6_code, CANONICAL_DEPTH6_COPROC_ROM, coproc_seq)

    wg32_walk = execute_depth6_pointer_soc_on_waveguide(CANONICAL_DEPTH6_POINTER_WALK_ROM, walk_seq, width=32, autotune=True)
    wg64_coproc = execute_depth6_pointer_soc_on_waveguide(CANONICAL_DEPTH6_COPROC_ROM, coproc_seq, width=64, autotune=True)
    assert rk4_walk["trace"] == wg32_walk["trace"]
    assert rk4_coproc["trace"] == wg64_coproc["trace"]

    assert guard.calls_attempted == 0
    assert bool(verify_sacred_hashes(_SOL_ROOT))

    summary = {
        "cold_boot_verified": True,
        "llm_calls_made": guard.calls_attempted,
        "lean_theorems_reverified": lean_verified,
        "fast_vs_sacred_max_field_err": bench["max_field_err"],
        "fast_vs_sacred_speedup": bench["soc_speedup_ratio"],
        "regfile_4x2bit_cycles": rf4_res["cycles_passed"],
        "depth6_soc_rk4_cycles": rk4_walk["cycles_passed"] + rk4_coproc["cycles_passed"],
        "depth6_soc_rk4_steps": rk4_walk["total_rk4_steps"] + rk4_coproc["total_rk4_steps"],
        "cross_target_depth6_eq_waveguide_channels": True,
        "sacred_hashes_verified": True,
        "elapsed_sec": round(time.time() - t0, 3),
    }
    print(f"[COLD-BOOT v0.62.0] 100% PASS (0 LLM calls): {json.dumps(summary, indent=2)}")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run v0.62.0 Fast RK4 Accelerator & Depth-6 Pointer Co-Processor SoC")
    parser.add_argument("--rsi-dir", type=Path, default=_SOL_ROOT / "data" / "rsi")
    parser.add_argument("--stage-a-effort", type=str, default="high", choices=["low", "medium", "high"])
    parser.add_argument("--stage-b-effort", type=str, default="low", choices=["low", "medium", "high"])
    parser.add_argument("--budget-usd", type=float, default=2.50)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--cold-boot-verify", action="store_true")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)

    if args.cold_boot_verify:
        run_cold_boot_verification(args.rsi_dir)
        return 0

    t0 = time.time()
    backend = SolLLMBackend(
        budget_overrides={
            "timeout_sec": 300.0,
            "max_cost_per_cycle_usd": max(float(args.budget_usd), 2.50),
            "max_calls_per_cycle": 60,
        },
        verbose=True,
    )
    verifier = FreeFormLeanVerifier(LeanKernelRanger())

    cost_before = float(backend.llm.session_cost_usd)
    calls_before = int(backend.llm.session_calls)

    synth = FastRK4AndDepth6SoCSynthesizer(
        backend=backend,
        verifier=verifier,
        output_path=args.rsi_dir / "amb_fast_rk4_depth6_soc_pcc.json",
        stage_a_effort=args.stage_a_effort,
        stage_b_effort=args.stage_b_effort,
        verbose=True,
    )
    res = synth.run_all(resume=args.resume)
    ledger_res = compile_neuro_symbolic_ledger(rsi_dir=args.rsi_dir)
    assert bool(verify_sacred_hashes(_SOL_ROOT))

    report = {
        "status": "PASS",
        "stage_a_effort": args.stage_a_effort,
        "stage_b_effort": args.stage_b_effort,
        "llm_calls": int(backend.llm.session_calls) - calls_before,
        "true_cost_usd": round(float(backend.llm.session_cost_usd) - cost_before, 6),
        "hybrid_telemetry_summary": res["hybrid_telemetry_summary"],
        "elapsed_sec": round(time.time() - t0, 3),
        "missions": list(res["missions"].keys()),
        "ledger_global_claims": ledger_res["global_claims"],
    }
    print(f"\n[v0.62.0 COMPLETE] {json.dumps(report, indent=2)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
