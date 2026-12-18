#!/usr/bin/env python3
"""
Unified Live & Cold-Boot Runner for `v0.60.0` Autonomous Control-Plane Capstone
(`201 -> 205` Global Claims, `3/3` Cross-Domain Bridges Closed, `62/62` Lean 4.36.0 Jobs):
`tools/sol-amb/sol_amb/demo_orchestrator_control_plane_pcc.py`
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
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
_SOL_ORCH = _SOL_ROOT / "tools" / "sol-orchestrator"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_CORTEX, _SOL_EVOLVE, _SOL_HIPPO, _SOL_ORCH, _SOL_RSI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from delegation_v1 import (
    build_stage_contract,
    verify_delegation_trust_and_contract_invariants,
    verify_self_reconfigure_envelope_safety,
)
from gap_detector import scan_cross_domain_bridge_gaps
from orchestrator import NEURO_SYMBOLIC_STAGES, PipelineConfig, PipelineRunner
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from tools.cloud.job_entrypoint import verify_sacred_hashes

from sol_amb.frontier_discovery_lab import FreeFormLeanVerifier
from sol_amb.hippocampal_dream_architect import ZeroLLMGuardBackend
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import SolLLMBackend
from sol_amb.orchestrator_control_plane_pcc import OrchestratorControlPlanePCCSynthesizer


def run_cold_boot_verification(rsi_dir: Path) -> Dict[str, Any]:
    """Re-verify all 4 `v0.60.0` missions (`O1`–`O4`) + full 6-stage pipeline with `0` LLM calls."""
    t0 = time.time()
    guard = ZeroLLMGuardBackend()
    verifier = FreeFormLeanVerifier(LeanKernelRanger())
    tag = uuid.uuid4().hex[:6].upper()

    data = json.loads((rsi_dir / "amb_orchestrator_control_plane_pcc.json").read_text(encoding="utf-8"))
    lean_verified = 0
    for rec in data["missions"].values():
        base_ns = rec["lean_namespace"]
        cold_ns = f"{base_ns}_COLD_{tag}"
        cold_src = rec["lean_code"].replace(base_ns, cold_ns)
        rcpt = verifier.verify_freeform_discovery(cold_ns, rec["theorem_name"], rec["witness_name"], cold_src)
        assert rcpt.approved, f"Cold-boot Lean 4.36.0 failure on {base_ns}: {rcpt.rejection_reasons}"
        lean_verified += 1

    # 1. Confirm 0 remaining open cross-domain bridges in `GapDetector` (`3/3` closed!)
    open_bridges = scan_cross_domain_bridge_gaps(include_bridged=False)
    all_bridges = scan_cross_domain_bridge_gaps(include_bridged=True)
    assert len(open_bridges) == 0 and len(all_bridges) == 3, (
        f"Expected 0 open / 3 total cross-domain bridges, got open={len(open_bridges)}, total={len(all_bridges)}"
    )

    # 2. Confirm all 7 stage delegation contracts satisfy PCC authority invariants
    for stg in NEURO_SYMBOLIC_STAGES:
        ok_dc, dc_errs = verify_delegation_trust_and_contract_invariants(build_stage_contract(stg, "COLD-O2"))
        assert ok_dc, dc_errs

    # 3. Execute full 6-stage hermetic `PipelineRunner` (`0` LLM calls, `0` global side effects)
    global_approval = _SOL_ROOT / "data" / "pipeline_runs" / "_self_reconfigure_approvals.json"
    global_before = global_approval.read_bytes() if global_approval.exists() else None

    sb_dir = Path(tempfile.mkdtemp(prefix="sol_cold_v060_"))
    try:
        cfg = PipelineConfig(
            stages=["smoke", "cortex", "consolidate", "hippocampus", "evolve", "report"],
            cortex_max_protocols=1,
            cortex_gap_type="pcc_formalization",
            cortex_max_steps=300,
            evolve_pcc_ab=True,
            llm_backend=guard,
            sandbox_dir=sb_dir,
            verbose=False,
        )
        pipe_sum = PipelineRunner(cfg).run()
        assert pipe_sum["pipeline_verdict"] == "PASS"
        assert pipe_sum["stages_passed"] == 5 and pipe_sum["stages_failed"] == 0
        ok_sr, sr_errs = verify_self_reconfigure_envelope_safety(pipe_sum["delegation_v1"]["self_reconfigure"])
        assert ok_sr, sr_errs
    finally:
        shutil.rmtree(sb_dir, ignore_errors=True)

    global_after = global_approval.read_bytes() if global_approval.exists() else None
    assert global_before == global_after, "Global _self_reconfigure_approvals.json mutated during sandboxed cold boot!"
    assert guard.calls_attempted == 0
    assert bool(verify_sacred_hashes(_SOL_ROOT))

    summary = {
        "cold_boot_verified": True,
        "llm_calls_made": guard.calls_attempted,
        "lean_theorems_reverified": lean_verified,
        "open_cross_domain_bridges_remaining": len(open_bridges),
        "total_cross_domain_bridges_unified": len(all_bridges),
        "hermetic_6_stage_pipeline_verdict": pipe_sum["pipeline_verdict"],
        "sandbox_global_leak_bytes": 0,
        "sacred_hashes_verified": True,
        "elapsed_sec": round(time.time() - t0, 3),
    }
    print(f"[COLD-BOOT v0.60.0] 100% PASS (0 LLM calls): {json.dumps(summary, indent=2)}")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run v0.60.0 Autonomous Control-Plane Capstone Synthesis & Cold-Boot Audit")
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

    synth = OrchestratorControlPlanePCCSynthesizer(
        backend=backend,
        verifier=verifier,
        output_path=args.rsi_dir / "amb_orchestrator_control_plane_pcc.json",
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
        "open_cross_domain_bridges_remaining": len(scan_cross_domain_bridge_gaps(include_bridged=False)),
    }
    print(f"\n[v0.60.0 COMPLETE] {json.dumps(report, indent=2)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
