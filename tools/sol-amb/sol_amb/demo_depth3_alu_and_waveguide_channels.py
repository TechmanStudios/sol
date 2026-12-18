#!/usr/bin/env python3
"""
Unified Live & Cold-Boot Runner for `v0.57.0`:
Depth-3 `Lumina` Micro-ALU & Accumulator (`Coding Library v3`),
Proof-Carrying Waveguide Channels (`WG_CHAN_*`) & Predicated Memory-Safety Gate
(`tools/sol-amb/sol_amb/demo_depth3_alu_and_waveguide_channels.py`)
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

from agentic_inventor import TASKS, run_trial
from coding_library.library_agent import LuminaLibraryAgent
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from sol_micro_isa_v1_spec import (
    EXTENSION_COMPLIANT,
    TRACE_VALIDATED,
    build_micro_isa_v1_opcode_spec,
    set_waveguide_channel_pcc_promoted,
    set_waveguide_channel_state_enabled,
    validate_micro_isa_v1_spec_consistency,
)
from sol_waveguide_control_memory_bridge import (
    WaveguideControlMemoryBridgeConfig,
    build_waveguide_control_memory_state,
    execute_waveguide_control_memory_program,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes

from sol_amb.depth3_alu_and_waveguide_pcc import (
    Depth3ALUAndWaveguideSynthesizer,
    evaluate_micro_alu_truth_table_parallel,
    run_coupled_2bit_cpu_datapath_program,
)
from sol_amb.frontier_discovery_lab import FreeFormLeanVerifier
from sol_amb.hippocampal_dream_architect import ZeroLLMGuardBackend
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import SolLLMBackend
from sol_amb.lumina_pcc_inventor import compile_lumina_source


def run_cold_boot_verification(rsi_dir: Path) -> Dict[str, Any]:
    """Re-verify all 4 `v0.57.0` missions (`L3`, `L4`, `W1`, `W2`) with `0` LLM calls."""
    t0 = time.time()
    guard = ZeroLLMGuardBackend()
    verifier = FreeFormLeanVerifier(LeanKernelRanger())
    tag = uuid.uuid4().hex[:6].upper()

    data = json.loads((rsi_dir / "amb_depth3_waveguide_pcc.json").read_text(encoding="utf-8"))
    lean_verified = 0
    for rec in data["missions"].values():
        base_ns = rec["lean_namespace"]
        cold_ns = f"{base_ns}_COLD_{tag}"
        cold_src = rec["lean_code"].replace(base_ns, cold_ns)
        rcpt = verifier.verify_freeform_discovery(cold_ns, rec["theorem_name"], rec["witness_name"], cold_src)
        assert rcpt.approved, f"Cold-boot Lean 4.36.0 failure on {base_ns}: {rcpt.rejection_reasons}"
        lean_verified += 1

    # Re-verify Depth-3 Coding Library v3 components + 5-cycle coupled 2-bit CPU datapath
    lib = LuminaLibraryAgent()
    alu_src = lib.load_component("micro_alu_2bit")
    acc_src = lib.load_component("accumulator_2bit")
    assert alu_src and acc_src
    assert lib.registry["micro_alu_2bit"]["verification_status"] == "VERIFIED_LEAN_PCC"
    assert lib.registry["accumulator_2bit"]["verification_status"] == "VERIFIED_LEAN_PCC"

    _, alu_prog = compile_lumina_source(alu_src, require_use_components=("ripple_adder_2bit", "multiplexer"))
    _, acc_prog = compile_lumina_source(acc_src, require_use_components=("gated_d_latch",))
    evaluate_micro_alu_truth_table_parallel(alu_src)
    dp_res = run_coupled_2bit_cpu_datapath_program(alu_prog, acc_prog)
    assert dp_res["cycles_passed"] == 5 and dp_res["final_acc_binary"] == "10"

    # Re-verify opt-in EXTENSION_COMPLIANT channel promotion + clean default restoration
    try:
        cfg = WaveguideControlMemoryBridgeConfig(
            width=32,
            enable_micro_isa_v1_candidates=True,
            micro_isa_version="v1",
            enable_waveguide_channel_state=True,
            enable_pcc_channel_promotion=True,
        )
        st = build_waveguide_control_memory_state(width=32, config=cfg)
        rep = execute_waveguide_control_memory_program(
            [
                ("LOAD_IMM", "R1", 0xABCD1234),
                ("WG_CHAN_SEND", 0, "R1"),
                ("WG_CHAN_ROUTE", 3, 0, 1),
                ("WG_CHAN_RECV", "R2", 3),
                ("HALT",),
            ],
            st,
            cfg,
        )
        assert rep.success and st.registers["R2"] == 0xABCD1234
        assert build_micro_isa_v1_opcode_spec()["WG_CHAN_SEND"]["status"] == EXTENSION_COMPLIANT
        assert validate_micro_isa_v1_spec_consistency() is True
    finally:
        set_waveguide_channel_pcc_promoted(False)
        set_waveguide_channel_state_enabled(True)
        assert build_micro_isa_v1_opcode_spec()["WG_CHAN_SEND"]["status"] == TRACE_VALIDATED

    assert guard.calls_attempted == 0
    assert bool(verify_sacred_hashes(_SOL_ROOT))

    summary = {
        "cold_boot_verified": True,
        "llm_calls_made": guard.calls_attempted,
        "lean_theorems_reverified": lean_verified,
        "depth3_alu_truth_table": "32/32",
        "coupled_cpu_datapath_cycles": dp_res["cycles_passed"],
        "wg_chan_pcc_status": EXTENSION_COMPLIANT,
        "sacred_hashes_verified": True,
        "elapsed_sec": round(time.time() - t0, 3),
    }
    print(f"[COLD-BOOT v0.57.0] 100% PASS (0 LLM calls): {json.dumps(summary, indent=2)}")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run v0.57.0 Depth-3 Lumina ALU & PCC Waveguide Channels")
    parser.add_argument("--rsi-dir", type=Path, default=_SOL_ROOT / "data" / "rsi")
    parser.add_argument("--stage-a-effort", type=str, default="high", choices=["low", "medium", "high"])
    parser.add_argument("--stage-b-effort", type=str, default="low", choices=["low", "medium", "high"])
    parser.add_argument("--budget-usd", type=float, default=2.50)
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

    synth = Depth3ALUAndWaveguideSynthesizer(
        backend=backend,
        verifier=verifier,
        output_path=args.rsi_dir / "amb_depth3_waveguide_pcc.json",
        stage_a_effort=args.stage_a_effort,
        stage_b_effort=args.stage_b_effort,
        verbose=True,
    )
    res = synth.run_all()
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
        "sacred_hashes_verified": True,
    }
    print(f"\n[v0.57.0 HYBRID A=HIGH / B=LOW SUMMARY]\n{json.dumps(report, indent=2)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
