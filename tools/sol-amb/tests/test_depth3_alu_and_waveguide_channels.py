#!/usr/bin/env python3
"""
Offline Unit & Integration Suite for `v0.57.0` (`0` Live LLM Calls):
  1. Arbitrary-Depth ($D=3$) & Multi-Instance `LuminaCompiler` Inlining (`micro_alu_2bit`
     composing `ripple_adder_2bit` [`half_adder` + `full_adder`] + `2 x multiplexer`
     across all `32/32` continuous RK4 `LogosVM` trajectories).
  2. Multi-Instance `accumulator_2bit` (`2 x gated_d_latch`) + Live 5-Cycle Coupled
     2-Bit CPU Datapath Execution (`CLR -> ADD 01 -> HOLD under 11 glitch -> ADD 10 -> XOR 01`).
  3. Opt-In `enable_pcc_channel_promotion` `EXTENSION_COMPLIANT` Waveguide Channel
     Promotion (`WG_CHAN_SEND`, `WG_CHAN_RECV`, `WG_CHAN_ROUTE`), `channel_fanout`
     kernel recognition, trace replay, and clean `TRACE_VALIDATED` default invariance.
  4. `PLOAD_RO` static-immediate read-only memory invariance (`M' = M`) and compile-time
     `PSTORE_WO` / dynamic-register alias rejection.
  5. Idempotent `proof_carrying_ledger.py` compilation of `C156`–`C159`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
for _p in (
    _PKG_ROOT,
    _SOL_ROOT,
    _SOL_ROOT / "tools" / "sol-core",
    _SOL_ROOT / "tools" / "sol-rsi",
    _SOL_ROOT / "scratch",
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from agentic_inventor import TASKS, run_trial
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from sol_micro_isa_v1_lowering import validate_v1_candidate_lowering_safety
from sol_micro_isa_v1_spec import (
    EXTENSION_COMPLIANT,
    TRACE_VALIDATED,
    UNSUPPORTED,
    build_micro_isa_v1_opcode_spec,
    set_waveguide_channel_pcc_promoted,
    set_waveguide_channel_state_enabled,
    validate_micro_isa_v1_spec_consistency,
)
from sol_waveguide_channel_kernel_recognizer import detect_waveguide_channel_kernels
from sol_waveguide_control_memory_bridge import (
    WaveguideControlMemoryBridgeConfig,
    build_waveguide_control_memory_state,
    execute_waveguide_control_memory_program,
)
from sol_waveguide_trace_replay import replay_waveguide_execution_trace
from sol_wideword_computation_validation import WideWordProgramInstruction

from sol_amb.depth3_alu_and_waveguide_pcc import (
    Depth3ALUAndWaveguideSynthesizer,
    evaluate_micro_alu_truth_table_parallel,
    run_accumulator_2bit_moore_sequence,
    run_coupled_2bit_cpu_datapath_program,
)
from sol_amb.hippocampal_dream_architect import ZeroLLMGuardBackend
from sol_amb.lumina_pcc_inventor import compile_lumina_source

_DEPTH3_ALU_SRC = """
from lumina_compiler import LuminaAgent

class MicroALU2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {"op": "Basin_OP", "a0": "Basin_A0", "b0": "Basin_B0", "a1": "Basin_A1", "b1": "Basin_B1"}
        self.outputs = {
            "xor0": "Basin_XOR0",
            "xor1": "Basin_XOR1",
            "add_s0": "Basin_AddS0",
            "add_c0": "Basin_AddC0",
            "add_s1": "Basin_AddS1",
            "add_cout": "Basin_AddCout",
            "y0": "Basin_Y0",
            "y1": "Basin_Y1",
            "cout": "Basin_Cout",
        }
        self.adder = self.use_component(
            "ripple_adder_2bit",
            inputs={"a0": "a0", "b0": "b0", "a1": "a1", "b1": "b1"},
            outputs={"s0": "add_s0", "c0": "add_c0", "s1": "add_s1", "cout": "add_cout"},
        )
        self.mux0 = self.use_component("multiplexer", inputs={"a": "xor0", "b": "add_s0", "sel": "op"}, outputs={"out": "y0"})
        self.mux1 = self.use_component("multiplexer", inputs={"a": "xor1", "b": "add_s1", "sel": "op"}, outputs={"out": "y1"})

    def flow(self):
        self.xor0 = self.a0 ^ self.b0
        self.xor1 = self.a1 ^ self.b1
        self.adder.run()
        self.mux0.run()
        self.mux1.run()
        self.cout = self.op & self.add_cout
"""

_ACC2_SRC = """
from lumina_compiler import LuminaAgent

class Accumulator2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {"d0": "Basin_D0", "d1": "Basin_D1", "en": "Basin_EN"}
        self.outputs = {"q0": "Basin_Q0", "q0bar": "Basin_Q0bar", "q1": "Basin_Q1", "q1bar": "Basin_Q1bar"}
        self.latch0 = self.use_component("gated_d_latch", inputs={"d": "d0", "en": "en"}, outputs={"q": "q0", "qbar": "q0bar"})
        self.latch1 = self.use_component("gated_d_latch", inputs={"d": "d1", "en": "en"}, outputs={"q": "q1", "qbar": "q1bar"})

    def flow(self):
        self.latch0.run()
        self.latch1.run()
"""


def test_depth3_micro_alu_and_coupled_5cycle_2bit_cpu_datapath() -> None:
    _, alu_prog = compile_lumina_source(_DEPTH3_ALU_SRC, require_use_components=("ripple_adder_2bit", "multiplexer"))
    tot_rk4 = evaluate_micro_alu_truth_table_parallel(_DEPTH3_ALU_SRC)
    assert tot_rk4 > 10000

    _, acc_prog = compile_lumina_source(_ACC2_SRC, require_use_components=("gated_d_latch",))
    ok_seq, msg_seq, _ = run_accumulator_2bit_moore_sequence(
        acc_prog, [(1, 0, 1), (0, 1, 0), (1, 1, 1), (0, 0, 0), (0, 1, 1), (1, 0, 0)]
    )
    assert ok_seq, msg_seq

    dp_res = run_coupled_2bit_cpu_datapath_program(alu_prog, acc_prog)
    assert dp_res["cycles_passed"] == 5
    assert dp_res["final_acc_binary"] == "10"


def test_opt_in_waveguide_channel_pcc_promotion_and_default_invariance() -> None:
    try:
        set_waveguide_channel_state_enabled(False)
        assert build_micro_isa_v1_opcode_spec()["WG_CHAN_SEND"]["status"] == UNSUPPORTED

        set_waveguide_channel_state_enabled(True)
        assert build_micro_isa_v1_opcode_spec()["WG_CHAN_SEND"]["status"] == TRACE_VALIDATED

        cfg = WaveguideControlMemoryBridgeConfig(
            width=32,
            enable_micro_isa_v1_candidates=True,
            micro_isa_version="v1",
            enable_waveguide_channel_state=True,
            enable_pcc_channel_promotion=True,
            enable_channel_independence_analysis=True,
            enable_channel_kernel_recognition=True,
        )
        st = build_waveguide_control_memory_state(width=32, config=cfg)
        prog = [
            ("LOAD_IMM", "R1", 0xCAFEBABE),
            ("WG_CHAN_SEND", 0, "R1"),
            ("WG_CHAN_ROUTE", 1, 0, 1),
            ("WG_CHAN_ROUTE", 2, 0, 1),
            ("WG_CHAN_RECV", "R3", 1),
            ("WG_CHAN_RECV", "R4", 2),
            ("WG_CHAN_RECV", "R5", 7),
            ("HALT",),
        ]
        rep = execute_waveguide_control_memory_program(prog, st, cfg)
        assert rep.success
        assert st.registers["R3"] == 0xCAFEBABE and st.registers["R4"] == 0xCAFEBABE
        assert st.registers["R5"] == 0 and st.channel_state["empty_flag_triggered"] is True
        assert build_micro_isa_v1_opcode_spec()["WG_CHAN_SEND"]["status"] == EXTENSION_COMPLIANT
        assert validate_micro_isa_v1_spec_consistency() is True

        ok_rp, err_rp, _ = replay_waveguide_execution_trace(
            32, rep.trace_steps, enable_channel_independence_analysis=True
        )
        assert ok_rp, err_rp
        v1_meta = (rep.pass_manager_report or {}).get("v1_lowering_metadata", [])
        rec_k, _ = detect_waveguide_channel_kernels(v1_meta[:6], enabled=True)
        assert any(k["kernel_id"] == "channel_fanout" for k in rec_k)
    finally:
        set_waveguide_channel_pcc_promoted(False)
        set_waveguide_channel_state_enabled(True)
        assert build_micro_isa_v1_opcode_spec()["WG_CHAN_SEND"]["status"] == TRACE_VALIDATED


def test_predicated_memory_safety_gate_rejects_pstore_and_dynamic_aliases() -> None:
    ok_ps, _ = validate_v1_candidate_lowering_safety(WideWordProgramInstruction("PSTORE_WO", "R1", 64, "R2"))
    assert not ok_ps

    for bad in (("R2", 128), (64, "R3"), ("R2", "R3")):
        ok_dy, r_dy = validate_v1_candidate_lowering_safety(
            WideWordProgramInstruction("PLOAD_RO", "R4", "R1", bad)
        )
        assert not ok_dy and r_dy == "dynamic_address_unknown_alias"

    cfg = WaveguideControlMemoryBridgeConfig(width=32, enable_micro_isa_v1_candidates=True, micro_isa_version="v1")
    st = build_waveguide_control_memory_state(width=32, config=cfg)
    rep = execute_waveguide_control_memory_program(
        [
            ("LOAD_IMM", "R0", 64),
            ("LOAD_IMM", "R2", 0x11112222),
            ("STORE", "R2", "R0"),
            ("LOAD_IMM", "R0", 128),
            ("LOAD_IMM", "R2", 0x33334444),
            ("STORE", "R2", "R0"),
            ("LOAD_IMM", "R1", 1),
            WideWordProgramInstruction("PLOAD_RO", "R5", "R1", (64, 128)),
            ("HALT",),
        ],
        st,
        cfg,
    )
    assert rep.success and rep.oracle_match and st.registers["R5"] == 0x11112222
    assert st.memory.cells[64] == 0x11112222 and st.memory.cells[128] == 0x33334444
    assert sum(1 for s in rep.trace_steps if type(s.memory_trace).__name__ == "WaveguideMemoryWrite") == 2


def test_synthesizer_hybrid_defaults_and_ledger_c156_through_c159(tmp_path: Path) -> None:
    synth = Depth3ALUAndWaveguideSynthesizer(backend=ZeroLLMGuardBackend(), persist_to_library=False, verbose=False)
    assert synth.stage_a_effort == "high"
    assert synth.stage_b_effort == "low"
    assert synth.stage_a_max_tokens == 24576
    assert synth.stage_b_max_tokens == 8192

    packets_dir = tmp_path / "proof_packets"
    (packets_dir / "domains").mkdir(parents=True)
    rsi_dir = tmp_path / "rsi"
    rsi_dir.mkdir(parents=True)
    (packets_dir / "LEDGER.md").write_text(
        (_SOL_ROOT / "solKnowledge" / "proof_packets" / "LEDGER.md").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    for fn in (
        "amb_autonomous_discoveries.json",
        "pcc_promoted_policies.json",
        "amb_supercompiler_pcc.json",
        "amb_lumina_library_pcc.json",
        "amb_intuition_pcc.json",
    ):
        src = _SOL_ROOT / "data" / "rsi" / fn
        if src.exists():
            (rsi_dir / fn).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

    (rsi_dir / "amb_depth3_waveguide_pcc.json").write_text(
        json.dumps(
            {
                "missions": {
                    "L3_depth3_micro_alu_2bit": {"full_theorem_name": "T.l3", "full_witness_name": "T.l3_w"},
                    "L4_stateful_accumulator_2bit": {"full_theorem_name": "T.l4", "full_witness_name": "T.l4_w"},
                    "W1_multi_channel_isolation_and_fanout": {"full_theorem_name": "T.w1", "full_witness_name": "T.w1_w"},
                    "W2_predicated_memory_safety_gate": {"full_theorem_name": "T.w2", "full_witness_name": "T.w2_w"},
                }
            }
        ),
        encoding="utf-8",
    )
    r1 = compile_neuro_symbolic_ledger(packets_dir=packets_dir, rsi_dir=rsi_dir)
    assert {"C156", "C157", "C158", "C159"}.issubset(set(r1["claims_compiled"]))
    r2 = compile_neuro_symbolic_ledger(packets_dir=packets_dir, rsi_dir=rsi_dir)
    assert not r2["packet_changed"] and not r2["ledger_changed"]
