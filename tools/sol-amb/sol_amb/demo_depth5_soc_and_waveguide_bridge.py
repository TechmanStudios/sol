#!/usr/bin/env python3
"""
Unified Live & Cold-Boot Runner for `v0.61.0` (`205 -> 209` Global Claims, `64/64` Lean 4.36.0 Jobs):
Writable Scratchpad RAM `Depth-5` Load/Store SoC (`Coding Library v5`) &
Verified `Lumina -> SOL-WAVEGUIDE-RC2` Cross-Target Compiler Bridge
(`tools/sol-amb/sol_amb/demo_depth5_soc_and_waveguide_bridge.py`)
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
from sol_lumina_waveguide_bridge import execute_compiled_rom_on_waveguide
from tools.cloud.job_entrypoint import verify_sacred_hashes

from sol_amb.depth5_soc_and_waveguide_bridge_pcc import (
    CANONICAL_LOAD_STORE_ROM,
    CANONICAL_LOAD_STORE_RUN_EN,
    Depth5SoCAndWaveguideBridgeSynthesizer,
    execute_regfile_sequence_on_rk4,
    execute_stored_rom_on_rk4_load_store_soc,
)
from sol_amb.frontier_discovery_lab import FreeFormLeanVerifier
from sol_amb.hippocampal_dream_architect import ZeroLLMGuardBackend
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import SolLLMBackend


def run_cold_boot_verification(rsi_dir: Path) -> Dict[str, Any]:
    """Re-verify all 4 `v0.61.0` missions (`L7`, `L8`, `B1`, `B2`) with `0` LLM calls."""
    t0 = time.time()
    guard = ZeroLLMGuardBackend()
    verifier = FreeFormLeanVerifier(LeanKernelRanger())
    lib = LuminaLibraryAgent()
    tag = uuid.uuid4().hex[:6].upper()

    data = json.loads((rsi_dir / "amb_depth5_soc_waveguide_bridge_pcc.json").read_text(encoding="utf-8"))
    lean_verified = 0
    for rec in data["missions"].values():
        base_ns = rec["lean_namespace"]
        cold_ns = f"{base_ns}_COLD_{tag}"
        cold_src = rec["lean_code"].replace(base_ns, cold_ns)
        rcpt = verifier.verify_freeform_discovery(cold_ns, rec["theorem_name"], rec["witness_name"], cold_src)
        assert rcpt.approved, f"Cold-boot Lean 4.36.0 failure on {base_ns}: {rcpt.rejection_reasons}"
        lean_verified += 1

    # 1. Re-execute promoted `regfile_2x2bit` (`D = 4`) on continuous RK4 physics
    rf_code = lib.load_component("regfile_2x2bit") or ""
    assert rf_code, "Missing promoted regfile_2x2bit in Coding Library"
    rf_res = execute_regfile_sequence_on_rk4(
        rf_code,
        [(1, 0, 1, 0, 0), (1, 1, 1, 1, 1), (0, 0, 0, 0, 0), (0, 1, 0, 0, 1)],
    )

    # 2. Re-execute promoted `load_store_soc_2bit` (`D = 5`) on continuous RK4 physics AND compare against SOL-WAVEGUIDE-RC2!
    soc_code = lib.load_component("load_store_soc_2bit") or ""
    assert soc_code, "Missing promoted load_store_soc_2bit in Coding Library"
    rk4_soc = execute_stored_rom_on_rk4_load_store_soc(
        soc_code, CANONICAL_LOAD_STORE_ROM, CANONICAL_LOAD_STORE_RUN_EN
    )
    wg_32 = execute_compiled_rom_on_waveguide(
        CANONICAL_LOAD_STORE_ROM, CANONICAL_LOAD_STORE_RUN_EN, width=32, autotune=True
    )
    wg_64 = execute_compiled_rom_on_waveguide(
        CANONICAL_LOAD_STORE_ROM, CANONICAL_LOAD_STORE_RUN_EN, width=64, autotune=True
    )
    assert rk4_soc["trace"] == wg_32["trace"] == wg_64["trace"]
    assert wg_32["ram0_ram1_alias"] == "NO_ALIAS" and wg_64["ram0_ram1_alias"] == "NO_ALIAS"

    assert guard.calls_attempted == 0
    assert bool(verify_sacred_hashes(_SOL_ROOT))

    summary = {
        "cold_boot_verified": True,
        "llm_calls_made": guard.calls_attempted,
        "lean_theorems_reverified": lean_verified,
        "regfile_rk4_cycles": rf_res["cycles_passed"],
        "depth5_soc_rk4_cycles": rk4_soc["cycles_passed"],
        "depth5_soc_rk4_steps": rk4_soc["total_rk4_steps"],
        "cross_target_rk4_eq_waveguide_32_64": True,
        "word_strided_alias_status": wg_32["ram0_ram1_alias"],
        "sacred_hashes_verified": True,
        "elapsed_sec": round(time.time() - t0, 3),
    }
    print(f"[COLD-BOOT v0.61.0] 100% PASS (0 LLM calls): {json.dumps(summary, indent=2)}")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run v0.61.0 Depth-5 Load/Store RAM SoC & Lumina->Waveguide Bridge")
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

    synth = Depth5SoCAndWaveguideBridgeSynthesizer(
        backend=backend,
        verifier=verifier,
        output_path=args.rsi_dir / "amb_depth5_soc_waveguide_bridge_pcc.json",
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
    print(f"\n[v0.61.0 COMPLETE] {json.dumps(report, indent=2)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
