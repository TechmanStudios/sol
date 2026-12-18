#!/usr/bin/env python3
"""
Offline ($0.00, 0 LLM calls) Unit Verification Suite for `v0.61.0`:
- `L7` (`C172`): `simulate_regfile_2x2bit_reference` & `TASKS["regfile_2x2bit"]` consistency
- `L8` (`C173`): `simulate_load_store_soc_2bit_reference` & `TASKS["load_store_soc_2bit"]` consistency
- `B1` (`C174`): `sol_lumina_waveguide_bridge.py` 32/64-bit `STRICT_ONLY` & `LOWEST_SIMULATED_CYCLES` parity + combinational ALU parity
- `B2` (`C175`): Word-strided `NO_ALIAS` parallel wavefront compression vs unstrided `MAY_ALIAS` + `209`-claim ledger sync
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_ORCH = _SOL_ROOT / "tools" / "sol-orchestrator"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_SCRATCH = _SOL_ROOT / "scratch"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_ORCH, _SOL_RSI, _SCRATCH):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from agentic_inventor import TASKS
from coding_library.library_agent import LuminaLibraryAgent
from orchestrator import PipelineConfig, stage_smoke
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from sol_lumina_waveguide_bridge import (
    execute_combinational_logos_on_waveguide,
    execute_compiled_rom_on_waveguide,
    simulate_load_store_soc_2bit_reference,
    simulate_regfile_2x2bit_reference,
    word_slot_to_waveguide_address,
)
from sol_waveguide_autotuning_policy import LOWEST_SIMULATED_CYCLES
from sol_waveguide_control_memory_bridge import (
    WaveguideControlMemoryBridgeConfig,
    build_waveguide_control_memory_state,
    execute_waveguide_control_memory_program,
)
from sol_waveguide_memory_alias import (
    build_waveguide_memory_access,
    classify_waveguide_memory_alias,
    validate_waveguide_memory_reorder_safety,
)
from sol_wideword_computation_validation import WideWordProgramInstruction

from sol_amb.depth5_soc_and_waveguide_bridge_pcc import (
    CANONICAL_LOAD_STORE_ROM,
    CANONICAL_LOAD_STORE_RUN_EN,
)
from sol_amb.lumina_pcc_inventor import compile_lumina_source


def test_regfile_and_depth5_soc_reference_match_tasks() -> None:
    rf_task = TASKS["regfile_2x2bit"]
    rf_inputs = [step[0] for step in rf_task["sequence"]]
    rf_expected = [step[1] for step in rf_task["sequence"]]
    assert simulate_regfile_2x2bit_reference(rf_inputs) == rf_expected

    soc_task = TASKS["load_store_soc_2bit"]
    soc_expected = [step[1] for step in soc_task["sequence"]]
    assert simulate_load_store_soc_2bit_reference(CANONICAL_LOAD_STORE_ROM, CANONICAL_LOAD_STORE_RUN_EN) == soc_expected


def test_cross_target_load_store_rom_and_combinational_waveguide_parity() -> None:
    ref_trace = simulate_load_store_soc_2bit_reference(CANONICAL_LOAD_STORE_ROM, CANONICAL_LOAD_STORE_RUN_EN)
    for w in (32, 64):
        for autotune in (False, True):
            res = execute_compiled_rom_on_waveguide(CANONICAL_LOAD_STORE_ROM, CANONICAL_LOAD_STORE_RUN_EN, width=w, autotune=autotune)
            assert res["oracle_match"] is True
            assert res["ram0_ram1_alias"] == "NO_ALIAS"
            assert res["ram0_ram1_reorder_safe"] is True
            assert res["trace"] == ref_trace

    # Combinational 2-bit Micro-ALU lowered through Waveguide bridge across all 32 input vectors
    lib = LuminaLibraryAgent()
    alu_code = lib.load_component("micro_alu_2bit") or ""
    _, alu_prog = compile_lumina_source(alu_code)
    alu_task = TASKS["micro_alu_2bit"]
    for op_b, a0_b, b0_b, a1_b, b1_b in alu_task["input_space"]:
        out = execute_combinational_logos_on_waveguide(
            alu_prog,
            {"Basin_OP": op_b, "Basin_A0": a0_b, "Basin_B0": b0_b, "Basin_A1": a1_b, "Basin_B1": b1_b},
            ("Basin_Y0", "Basin_Y1", "Basin_Cout"),
            width=32,
        )
        assert (out["Basin_Y0"], out["Basin_Y1"], out["Basin_Cout"]) == alu_task["expected_fn"](op_b, a0_b, b0_b, a1_b, b1_b)


def test_word_strided_no_alias_wavefront_compression() -> None:
    un0 = build_waveguide_memory_access(WideWordProgramInstruction("STORE", "R1", 0), 0, 32)
    un1 = build_waveguide_memory_access(WideWordProgramInstruction("STORE", "R2", 1), 1, 32)
    assert classify_waveguide_memory_alias(un0, un1) == "MAY_ALIAS"
    assert validate_waveguide_memory_reorder_safety(un0, un1) is False

    st0 = build_waveguide_memory_access(WideWordProgramInstruction("STORE", "R1", word_slot_to_waveguide_address(0, 32)), 0, 32)
    st1 = build_waveguide_memory_access(WideWordProgramInstruction("STORE", "R2", word_slot_to_waveguide_address(1, 32)), 1, 32)
    assert classify_waveguide_memory_alias(st0, st1) == "NO_ALIAS"
    assert validate_waveguide_memory_reorder_safety(st0, st1) is True

    def _sched_cycles(strided: bool) -> int:
        addrs = [word_slot_to_waveguide_address(i, 32) if strided else i for i in range(4)]
        prog = [WideWordProgramInstruction("LOAD_IMM", f"R{i + 1}", 10 + i) for i in range(4)]
        prog += [WideWordProgramInstruction("STORE", f"R{i + 1}", addrs[i]) for i in range(4)]
        prog.append(WideWordProgramInstruction("HALT"))
        cfg = WaveguideControlMemoryBridgeConfig(
            width=32,
            enable_scoreboard_scheduling=True,
            enable_memory_alias_analysis=True,
            enable_cost_model=True,
            enable_deterministic_autotuning=True,
            autotuning_policy=LOWEST_SIMULATED_CYCLES,
        )
        st = build_waveguide_control_memory_state(width=32, config=cfg)
        rep = execute_waveguide_control_memory_program(prog, st, cfg)
        assert rep.success and rep.oracle_match
        return int((rep.scoreboard_scheduler_report or {}).get("scheduled_cycle_estimate", len(prog)))

    assert _sched_cycles(True) < _sched_cycles(False)


def test_smoke_bridge_guard_and_209_claim_ledger_sync(tmp_path: Path) -> None:
    smoke = stage_smoke(PipelineConfig(neuro_symbolic=True, sandbox_dir=tmp_path / "sb_smoke"))
    assert smoke.get("pcc_lumina_waveguide_bridge_ok") is True

    tmp_packets = tmp_path / "proof_packets"
    shutil.copytree(_SOL_ROOT / "solKnowledge" / "proof_packets", tmp_packets)
    tmp_rsi = tmp_path / "rsi"
    shutil.copytree(_SOL_ROOT / "data" / "rsi", tmp_rsi)

    stub_missions = {
        k: {
            "full_theorem_name": f"AMB.Test.{k}.thm",
            "full_witness_name": f"AMB.Test.{k}.wit",
            "metrics": {},
        }
        for k in (
            "L7_scratchpad_regfile_2x2bit",
            "L8_depth5_load_store_soc_2bit",
            "B1_lumina_to_waveguide_compiler",
            "B2_waveguide_memory_alias_disambiguation",
        )
    }
    (tmp_rsi / "amb_depth5_soc_waveguide_bridge_pcc.json").write_text(
        json.dumps({"missions": stub_missions}),
        encoding="utf-8",
    )
    comp = compile_neuro_symbolic_ledger(packets_dir=tmp_packets, rsi_dir=tmp_rsi)
    assert comp["global_claims"] >= 209
    assert {"C172", "C173", "C174", "C175"}.issubset(set(comp["claims_compiled"]))
