#!/usr/bin/env python3
"""
Unified Live & Cold-Boot Runner for `v0.58.0`:
Depth-4 Stored-Program 2-Bit `Lumina` Micro-CPU (`Coding Library v4`),
Proof-Carrying Waveguide Scoreboard Wavefront Scheduler & Branch-Diamond Predication
(`tools/sol-amb/sol_amb/demo_depth4_cpu_and_waveguide_scheduler.py`)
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

from agentic_inventor import run_trial
from coding_library.library_agent import LuminaLibraryAgent
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from sol_micro_isa_v1_spec import (
    TRACE_VALIDATED,
    build_micro_isa_v1_opcode_spec,
    set_waveguide_channel_pcc_promoted,
    set_waveguide_channel_state_enabled,
)
from sol_waveguide_control_memory_bridge import (
    WaveguideControlMemoryBridgeConfig,
    WaveguideControlMemoryProgramTrace,
    build_waveguide_control_memory_state,
    execute_waveguide_control_memory_program,
)
from sol_waveguide_scoreboard_scheduler import validate_waveguide_schedule_equivalence
from tools.cloud.job_entrypoint import verify_sacred_hashes

from sol_amb.depth4_cpu_and_waveguide_scheduler_pcc import (
    CANONICAL_COUNTDOWN_ROM,
    CANONICAL_COUNTDOWN_RUN_EN,
    Depth4CPUAndWaveguideSchedulerSynthesizer,
    execute_stored_rom_on_rk4_cpu,
)
from sol_amb.frontier_discovery_lab import FreeFormLeanVerifier
from sol_amb.hippocampal_dream_architect import ZeroLLMGuardBackend
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import SolLLMBackend
from sol_amb.lumina_pcc_inventor import compile_lumina_source


def run_cold_boot_verification(rsi_dir: Path) -> Dict[str, Any]:
    """Re-verify all 4 `v0.58.0` missions (`L5`, `L6`, `W3`, `W4`) with `0` LLM calls."""
    t0 = time.time()
    guard = ZeroLLMGuardBackend()
    verifier = FreeFormLeanVerifier(LeanKernelRanger())
    tag = uuid.uuid4().hex[:6].upper()

    data = json.loads((rsi_dir / "amb_depth4_cpu_scheduler_pcc.json").read_text(encoding="utf-8"))
    lean_verified = 0
    for rec in data["missions"].values():
        base_ns = rec["lean_namespace"]
        cold_ns = f"{base_ns}_COLD_{tag}"
        cold_src = rec["lean_code"].replace(base_ns, cold_ns)
        rcpt = verifier.verify_freeform_discovery(cold_ns, rec["theorem_name"], rec["witness_name"], cold_src)
        assert rcpt.approved, f"Cold-boot Lean 4.36.0 failure on {base_ns}: {rcpt.rejection_reasons}"
        lean_verified += 1

    # Re-verify Coding Library v4 (`program_counter_2bit` + Depth-4 `micro_cpu_2bit` 7-cycle countdown loop!)
    lib = LuminaLibraryAgent()
    pc_src = lib.load_component("program_counter_2bit")
    cpu_src = lib.load_component("micro_cpu_2bit")
    assert pc_src and cpu_src
    assert lib.registry["program_counter_2bit"]["verification_status"] == "VERIFIED_LEAN_PCC"
    assert lib.registry["micro_cpu_2bit"]["verification_status"] == "VERIFIED_LEAN_PCC"

    _, pc_prog = compile_lumina_source(pc_src, require_use_components=("accumulator_2bit", "multiplexer"))
    _, ok_pc, msg_pc = run_trial("program_counter_2bit", None, pc_prog)
    assert ok_pc, msg_pc

    cpu_res = execute_stored_rom_on_rk4_cpu(cpu_src, CANONICAL_COUNTDOWN_ROM, CANONICAL_COUNTDOWN_RUN_EN)
    assert cpu_res["cycles_passed"] == 7
    assert cpu_res["final_pc_binary"] == "00" and cpu_res["final_acc_binary"] == "11"

    # Re-verify Waveguide Scoreboard Wavefront Batching + Branch-Diamond Predication
    try:
        prog_wf = [
            ("LOAD_IMM", "R1", 0xCAFE1111),
            ("LOAD_IMM", "R2", 0xBEEF2222),
            ("WG_CHAN_SEND", 0, "R1"),
            ("WG_CHAN_SEND", 2, "R2"),
            ("WG_CHAN_RECV", "R3", 0),
            ("WG_CHAN_RECV", "R4", 2),
            ("CMP", "R1", "R2"),
            ("JZ", "L_ELSE"),
            ("ADD", "R5", "R3", 5),
            ("JMP", "L_END"),
            "L_ELSE:",
            ("SUB", "R5", "R4", 5),
            "L_END:",
            ("XOR", "R6", "R5", "R1"),
            ("HALT",),
        ]
        cfg_raw = WaveguideControlMemoryBridgeConfig(
            width=32,
            enable_micro_isa_v1_candidates=True,
            micro_isa_version="v1",
            enable_waveguide_channel_state=True,
            enable_pcc_channel_promotion=True,
        )
        cfg_opt = WaveguideControlMemoryBridgeConfig(
            width=32,
            enable_micro_isa_v1_candidates=True,
            micro_isa_version="v1",
            enable_waveguide_channel_state=True,
            enable_pcc_channel_promotion=True,
            enable_channel_independence_analysis=True,
            enable_scoreboard_scheduling=True,
            enable_branch_predication=True,
        )
        st_raw = build_waveguide_control_memory_state(width=32, config=cfg_raw)
        rep_raw = execute_waveguide_control_memory_program(prog_wf, st_raw, cfg_raw)
        st_opt = build_waveguide_control_memory_state(width=32, config=cfg_opt)
        rep_opt = execute_waveguide_control_memory_program(prog_wf, st_opt, cfg_opt)
        assert rep_raw.success and rep_opt.success and rep_opt.oracle_match
        assert st_opt.registers == st_raw.registers
        assert int((rep_opt.scoreboard_scheduler_report or {}).get("cycle_savings", 0)) >= 2
        assert int((rep_opt.branch_predication_report or {}).get("diamonds_predicated", 0)) == 1
        assert validate_waveguide_schedule_equivalence(
            WaveguideControlMemoryProgramTrace(steps=rep_raw.trace_steps),
            WaveguideControlMemoryProgramTrace(steps=rep_opt.trace_steps),
        )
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
        "pc_2bit_steps": 8,
        "depth4_cpu_countdown_cycles": cpu_res["cycles_passed"],
        "depth4_cpu_final_state": f"PC={cpu_res['final_pc_binary']}, ACC={cpu_res['final_acc_binary']}",
        "scoreboard_and_predication_verified": True,
        "sacred_hashes_verified": True,
        "elapsed_sec": round(time.time() - t0, 3),
    }
    print(f"[COLD-BOOT v0.58.0] 100% PASS (0 LLM calls): {json.dumps(summary, indent=2)}")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run v0.58.0 Depth-4 Lumina Micro-CPU & PCC Waveguide Scheduler")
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

    synth = Depth4CPUAndWaveguideSchedulerSynthesizer(
        backend=backend,
        verifier=verifier,
        output_path=args.rsi_dir / "amb_depth4_cpu_scheduler_pcc.json",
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
        "sacred_hashes_verified": True,
    }
    print(f"\n[v0.58.0 HYBRID A=HIGH / B=LOW SUMMARY]\n{json.dumps(report, indent=2)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
