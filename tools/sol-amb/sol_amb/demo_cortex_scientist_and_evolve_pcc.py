#!/usr/bin/env python3
"""
Unified Live & Cold-Boot Runner for `v0.59.0` (Crossing 200 Global Claims: `197 -> 201`):
Closed-Loop `sol-cortex` + `sol-evolve` Autonomous Cross-Domain Scientist &
Proof-Carrying A/B Evolution (`tools/sol-amb/sol_amb/demo_cortex_scientist_and_evolve_pcc.py`)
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
_SOL_CORTEX = _SOL_ROOT / "tools" / "sol-cortex"
_SOL_EVOLVE = _SOL_ROOT / "tools" / "sol-evolve"
_SOL_HIPPO = _SOL_ROOT / "tools" / "sol-hippocampus"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_CORTEX, _SOL_EVOLVE, _SOL_HIPPO, _SOL_RSI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from gap_detector import rank_gaps, scan_knowledge
from memory_overlay import MemoryOverlay
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from regression_builder import verify_promoted_ab_regression_contract
from run_loop import select_gap
from sol_waveguide_autotuning_policy import (
    LOWEST_SIMULATED_CYCLES,
    select_waveguide_execution_form,
    validate_waveguide_policy_decision,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes

from sol_amb.cortex_scientist_and_evolve_pcc import CortexScientistAndEvolvePCCSynthesizer
from sol_amb.frontier_discovery_lab import FreeFormLeanVerifier
from sol_amb.hippocampal_dream_architect import ZeroLLMGuardBackend
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import SolLLMBackend


def run_cold_boot_verification(rsi_dir: Path) -> Dict[str, Any]:
    """Re-verify all 4 `v0.59.0` missions (`X1`, `X2`, `E1`, `E2`) with `0` LLM calls."""
    t0 = time.time()
    guard = ZeroLLMGuardBackend()
    verifier = FreeFormLeanVerifier(LeanKernelRanger())
    tag = uuid.uuid4().hex[:6].upper()

    data = json.loads((rsi_dir / "amb_cortex_evolve_pcc.json").read_text(encoding="utf-8"))
    lean_verified = 0
    for rec in data["missions"].values():
        base_ns = rec["lean_namespace"]
        cold_ns = f"{base_ns}_COLD_{tag}"
        cold_src = rec["lean_code"].replace(base_ns, cold_ns)
        rcpt = verifier.verify_freeform_discovery(cold_ns, rec["theorem_name"], rec["witness_name"], cold_src)
        assert rcpt.approved, f"Cold-boot Lean 4.36.0 failure on {base_ns}: {rcpt.rejection_reasons}"
        lean_verified += 1

    # 1. Re-verify Hermetic `select_gap` zero phase-clock drift
    ov = MemoryOverlay()
    eng = ov.create_engine(dt=0.12, c_press=0.1, damping=25.0)
    eng.physics.integration_mode = "rk4"
    t_pre = float(eng.physics._t)
    ranked = rank_gaps(scan_knowledge())
    g_pick = select_gap(ranked[:5], set(), engine=eng, use_hermetic_engram=True)
    assert g_pick is not None and abs(float(eng.physics._t) - t_pre) == 0.0

    # 2. Re-verify auto-emitted Proof-Carrying A/B regression contract (`promoted_ab_regressions.json`)
    contract = json.loads((rsi_dir / "promoted_ab_regressions.json").read_text(encoding="utf-8"))
    reg_check = verify_promoted_ab_regression_contract(contract)
    assert reg_check["verified"], f"Cold-boot regression contract mismatch: {reg_check}"

    # 3. Re-verify Waveguide Autotuner safety filtering & fallback
    cands = [
        {"form_id": "raw_strict", "safe": True, "semantic_equivalence": True, "cost": {"simulated_cycles": 10, "trace_steps": 10, "trace_metadata_weight": 1, "barrier_count": 1, "unsupported_penalty": 0, "total_weighted_cost": 10}},
        {"form_id": "poison", "safe": False, "semantic_equivalence": True, "cost": {"simulated_cycles": 1, "trace_steps": 1, "trace_metadata_weight": 1, "barrier_count": 0, "unsupported_penalty": 0, "total_weighted_cost": 500001}},
        {"form_id": "full_safe_optimized", "safe": True, "semantic_equivalence": True, "cost": {"simulated_cycles": 4, "trace_steps": 4, "trace_metadata_weight": 4, "barrier_count": 1, "unsupported_penalty": 0, "total_weighted_cost": 4}},
    ]
    dec = select_waveguide_execution_form([], cands, LOWEST_SIMULATED_CYCLES)
    assert validate_waveguide_policy_decision(dec, cands, LOWEST_SIMULATED_CYCLES) and dec["selected_form_id"] == "full_safe_optimized"

    assert guard.calls_attempted == 0
    assert bool(verify_sacred_hashes(_SOL_ROOT))

    summary = {
        "cold_boot_verified": True,
        "llm_calls_made": guard.calls_attempted,
        "lean_theorems_reverified": lean_verified,
        "hermetic_select_gap_clock_drift_sec": 0.0,
        "promoted_ab_regression_protocols_verified": reg_check["protocols_checked"],
        "autotuner_selected_form": dec["selected_form_id"],
        "sacred_hashes_verified": True,
        "elapsed_sec": round(time.time() - t0, 3),
    }
    print(f"[COLD-BOOT v0.59.0] 100% PASS (0 LLM calls): {json.dumps(summary, indent=2)}")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run v0.59.0 Closed-Loop Cortex Scientist & PCC A/B Evolution")
    parser.add_argument("--rsi-dir", type=Path, default=_SOL_ROOT / "data" / "rsi")
    parser.add_argument("--stage-a-effort", type=str, default="high", choices=["low", "medium", "high"])
    parser.add_argument("--stage-b-effort", type=str, default="low", choices=["low", "medium", "high"])
    parser.add_argument("--budget-usd", type=float, default=2.50)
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

    synth = CortexScientistAndEvolvePCCSynthesizer(
        backend=backend,
        verifier=verifier,
        output_path=args.rsi_dir / "amb_cortex_evolve_pcc.json",
        regression_contract_path=args.rsi_dir / "promoted_ab_regressions.json",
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
        "crossed_200_claim_landmark": ledger_res["global_claims"] >= 200,
        "sacred_hashes_verified": True,
    }
    print(f"\n[v0.59.0 HYBRID A=HIGH / B=LOW SUMMARY — 200+ CLAIMS!]\n{json.dumps(report, indent=2)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
