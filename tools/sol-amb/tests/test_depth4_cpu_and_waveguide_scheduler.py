#!/usr/bin/env python3
"""
Offline ($0.00, 0 LLM calls) Unit Verification Suite for `v0.58.0`:
- `LuminaCompiler` Depth-4 Automatic Port Encapsulation & Spill-Basin Safety
- Depth-3 `ProgramCounter2BitAgent` (`L5`) & Depth-4 Self-Sequencing Stored-Program
  `MicroCPU2BitAgent` (`L6`) executing a 7-cycle `JNZ` Countdown Loop + Freeze on continuous RK4 physics
- Waveguide Scoreboard & 8-Channel `WG_CHAN_*` Parallel Wavefront Scheduler (`W3`)
- Waveguide Branch-Diamond Predication & Flag-Visibility Gate (`W4`)
- Master `LEDGER.md` Compilation (`C160`–`C163`)
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from unittest.mock import patch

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
from sol_waveguide_channel_dependency import classify_waveguide_channel_hazard
from sol_waveguide_control_memory_bridge import (
    WaveguideControlMemoryBridgeConfig,
    WaveguideControlMemoryProgramTrace,
    build_waveguide_control_memory_state,
    execute_waveguide_control_memory_program,
)
from sol_waveguide_predication import detect_waveguide_branch_diamonds
from sol_waveguide_scoreboard_scheduler import validate_waveguide_schedule_equivalence
from sol_wideword_computation_validation import WideWordProgramInstruction

from sol_amb.depth4_cpu_and_waveguide_scheduler_pcc import (
    CANONICAL_COUNTDOWN_ROM,
    CANONICAL_COUNTDOWN_RUN_EN,
    Depth4CPUAndWaveguideSchedulerSynthesizer,
    execute_stored_rom_on_rk4_cpu,
)
from sol_amb.hippocampal_dream_architect import ZeroLLMGuardBackend
from sol_amb.lumina_pcc_inventor import compile_lumina_source


_REF_PC_CODE = """from lumina_compiler import LuminaAgent


class ProgramCounter2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {
            "en": "Basin_EN",
            "load_branch": "Basin_LoadBranch",
            "target0": "Basin_T0",
            "target1": "Basin_T1",
        }
        self.outputs = {
            "pc0": "Basin_PC0",
            "pc1": "Basin_PC1",
        }
        self.ha0 = self.use_component(
            "half_adder",
            inputs={"x": "pc0", "y": "one"},
            outputs={"sum": "inc0", "cout": "c0"},
        )
        self.mux0 = self.use_component(
            "multiplexer",
            inputs={"a": "inc0", "b": "target0", "sel": "load_branch"},
            outputs={"out": "next0"},
        )
        self.mux1 = self.use_component(
            "multiplexer",
            inputs={"a": "inc1", "b": "target1", "sel": "load_branch"},
            outputs={"out": "next1"},
        )
        self.reg = self.use_component(
            "accumulator_2bit",
            inputs={"d0": "next0", "d1": "next1", "en": "en"},
            outputs={"q0": "pc0", "q1": "pc1"},
        )

    def flow(self):
        self.one = self.pc0 | (~self.pc0)
        self.ha0.run()
        self.inc1 = self.pc1 ^ self.c0
        self.mux0.run()
        self.mux1.run()
        self.reg.run()
"""

_REF_CPU_CODE = """from lumina_compiler import LuminaAgent


class MicroCPU2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {
            "run_en": "Basin_RunEN",
            "i0_op": "Basin_I0_OP", "i0_b0": "Basin_I0_B0", "i0_b1": "Basin_I0_B1", "i0_jnz": "Basin_I0_JNZ",
            "i1_op": "Basin_I1_OP", "i1_b0": "Basin_I1_B0", "i1_b1": "Basin_I1_B1", "i1_jnz": "Basin_I1_JNZ",
            "i2_op": "Basin_I2_OP", "i2_b0": "Basin_I2_B0", "i2_b1": "Basin_I2_B1", "i2_jnz": "Basin_I2_JNZ",
            "i3_op": "Basin_I3_OP", "i3_b0": "Basin_I3_B0", "i3_b1": "Basin_I3_B1", "i3_jnz": "Basin_I3_JNZ",
        }
        self.outputs = {
            "pc0": "Basin_PC0",
            "pc1": "Basin_PC1",
            "acc0": "Basin_ACC0",
            "acc1": "Basin_ACC1",
        }
        # 4-to-1 ROM Fetch Multiplexer Tree indexed by (pc1, pc0)
        self.m_op_lo = self.use_component("multiplexer", inputs={"a": "i0_op", "b": "i1_op", "sel": "pc0"}, outputs={"out": "op_lo"})
        self.m_op_hi = self.use_component("multiplexer", inputs={"a": "i2_op", "b": "i3_op", "sel": "pc0"}, outputs={"out": "op_hi"})
        self.m_op = self.use_component("multiplexer", inputs={"a": "op_lo", "b": "op_hi", "sel": "pc1"}, outputs={"out": "dec_op"})

        self.m_b0_lo = self.use_component("multiplexer", inputs={"a": "i0_b0", "b": "i1_b0", "sel": "pc0"}, outputs={"out": "b0_lo"})
        self.m_b0_hi = self.use_component("multiplexer", inputs={"a": "i2_b0", "b": "i3_b0", "sel": "pc0"}, outputs={"out": "b0_hi"})
        self.m_b0 = self.use_component("multiplexer", inputs={"a": "b0_lo", "b": "b0_hi", "sel": "pc1"}, outputs={"out": "dec_b0"})

        self.m_b1_lo = self.use_component("multiplexer", inputs={"a": "i0_b1", "b": "i1_b1", "sel": "pc0"}, outputs={"out": "b1_lo"})
        self.m_b1_hi = self.use_component("multiplexer", inputs={"a": "i2_b1", "b": "i3_b1", "sel": "pc0"}, outputs={"out": "b1_hi"})
        self.m_b1 = self.use_component("multiplexer", inputs={"a": "b1_lo", "b": "b1_hi", "sel": "pc1"}, outputs={"out": "dec_b1"})

        self.m_j_lo = self.use_component("multiplexer", inputs={"a": "i0_jnz", "b": "i1_jnz", "sel": "pc0"}, outputs={"out": "j_lo"})
        self.m_j_hi = self.use_component("multiplexer", inputs={"a": "i2_jnz", "b": "i3_jnz", "sel": "pc0"}, outputs={"out": "j_hi"})
        self.m_j = self.use_component("multiplexer", inputs={"a": "j_lo", "b": "j_hi", "sel": "pc1"}, outputs={"out": "dec_jnz"})

        self.alu = self.use_component(
            "micro_alu_2bit",
            inputs={"op": "dec_op", "a0": "acc0", "b0": "dec_b0", "a1": "acc1", "b1": "dec_b1"},
            outputs={"y0": "alu_y0", "y1": "alu_y1", "cout": "alu_cout"},
        )
        self.acc = self.use_component(
            "accumulator_2bit",
            inputs={"d0": "alu_y0", "d1": "alu_y1", "en": "acc_we"},
            outputs={"q0": "acc0", "q1": "acc1"},
        )
        self.pc = self.use_component(
            "program_counter_2bit",
            inputs={"en": "run_en", "load_branch": "take_br", "target0": "dec_b0", "target1": "dec_b1"},
            outputs={"pc0": "pc0", "pc1": "pc1"},
        )

    def flow(self):
        self.m_op_lo.run()
        self.m_op_hi.run()
        self.m_op.run()
        self.m_b0_lo.run()
        self.m_b0_hi.run()
        self.m_b0.run()
        self.m_b1_lo.run()
        self.m_b1_hi.run()
        self.m_b1.run()
        self.m_j_lo.run()
        self.m_j_hi.run()
        self.m_j.run()
        self.take_br = self.dec_jnz & (self.acc0 | self.acc1)
        self.acc_we = self.run_en & (~self.dec_jnz)
        self.alu.run()
        self.acc.run()
        self.pc.run()
"""


def test_depth3_program_counter_and_depth4_stored_program_cpu_on_rk4() -> None:
    # 1. Verify ProgramCounter2BitAgent with encapsulated q0bar/q1bar child ports
    _, pc_prog = compile_lumina_source(_REF_PC_CODE, require_use_components=("accumulator_2bit", "multiplexer"))
    hist_pc, ok_pc, msg_pc = run_trial("program_counter_2bit", None, pc_prog)
    assert ok_pc, msg_pc
    assert len(hist_pc) > 0

    # 2. Verify Depth-4 MicroCPU2BitAgent executing autonomous 7-cycle JNZ countdown loop + freeze!
    orig_load = LuminaLibraryAgent.load_component

    def _patched_load(self_lib: LuminaLibraryAgent, name: str):
        if name == "program_counter_2bit":
            return _REF_PC_CODE
        return orig_load(self_lib, name)

    with patch.object(LuminaLibraryAgent, "load_component", _patched_load):
        res = execute_stored_rom_on_rk4_cpu(_REF_CPU_CODE, CANONICAL_COUNTDOWN_ROM, CANONICAL_COUNTDOWN_RUN_EN)
        assert res["cycles_passed"] == 7
        assert res["final_pc_binary"] == "00"
        assert res["final_acc_binary"] == "11"
        assert res["encapsulated_extra_basins"] > 0
        # Verify JNZ loop back to PC=01 at cycle 3 and JNZ loop exit to PC=11 at cycle 5
        assert res["trace"][2]["pc_binary"] == "01" and res["trace"][2]["acc_binary"] == "01"
        assert res["trace"][4]["pc_binary"] == "11" and res["trace"][4]["acc_binary"] == "00"


def test_waveguide_scoreboard_channel_wavefront_compression_and_hazards() -> None:
    try:
        prog = [
            ("LOAD_IMM", "R1", 0x11112222),
            ("LOAD_IMM", "R2", 0x33334444),
            ("WG_CHAN_SEND", 0, "R1"),
            ("WG_CHAN_SEND", 2, "R2"),
            ("WG_CHAN_ROUTE", 1, 0, 1),
            ("WG_CHAN_ROUTE", 3, 2, 1),
            ("WG_CHAN_RECV", "R5", 1),
            ("WG_CHAN_RECV", "R6", 3),
            ("HALT",),
        ]
        cfg_ser = WaveguideControlMemoryBridgeConfig(
            width=32,
            enable_micro_isa_v1_candidates=True,
            micro_isa_version="v1",
            enable_waveguide_channel_state=True,
            enable_pcc_channel_promotion=True,
            enable_scoreboard_scheduling=False,
        )
        cfg_sch = WaveguideControlMemoryBridgeConfig(
            width=32,
            enable_micro_isa_v1_candidates=True,
            micro_isa_version="v1",
            enable_waveguide_channel_state=True,
            enable_pcc_channel_promotion=True,
            enable_channel_independence_analysis=True,
            enable_scoreboard_scheduling=True,
        )
        s1 = build_waveguide_control_memory_state(width=32, config=cfg_ser)
        r1 = execute_waveguide_control_memory_program(prog, s1, cfg_ser)
        s2 = build_waveguide_control_memory_state(width=32, config=cfg_sch)
        r2 = execute_waveguide_control_memory_program(prog, s2, cfg_sch)
        assert r1.success and r2.success and r2.oracle_match
        assert s2.registers["R5"] == 0x11112222 and s2.registers["R6"] == 0x33334444
        assert int((r2.scoreboard_scheduler_report or {}).get("cycle_savings", 0)) >= 3
        assert validate_waveguide_schedule_equivalence(
            WaveguideControlMemoryProgramTrace(steps=r1.trace_steps),
            WaveguideControlMemoryProgramTrace(steps=r2.trace_steps),
        )
        assert (
            classify_waveguide_channel_hazard(
                {"reads_channels": [0], "writes_channels": [1], "reads_registers": [], "writes_registers": []},
                {"reads_channels": [0], "writes_channels": [], "reads_registers": [], "writes_registers": ["R4"]},
            )
            == "CHANNEL_ROUTE_CONFLICT"
        )
    finally:
        set_waveguide_channel_pcc_promoted(False)
        set_waveguide_channel_state_enabled(True)
        assert build_micro_isa_v1_opcode_spec()["WG_CHAN_SEND"]["status"] == TRACE_VALIDATED


def test_branch_diamond_predication_safety_and_equivalence() -> None:
    dias_bad, sk_bad = detect_waveguide_branch_diamonds(
        [
            WideWordProgramInstruction("CMP", "R0", "R1"),
            WideWordProgramInstruction("JZ", "L_MERGE"),
            WideWordProgramInstruction("ADD", "R2", "R2", 9),
            WideWordProgramInstruction("JZ", "L_EXIT"),
            WideWordProgramInstruction("HALT"),
            WideWordProgramInstruction("HALT"),
        ],
        {"L_MERGE": 3, "L_EXIT": 5},
    )
    assert len(dias_bad) == 0 and any(
        s["cond_pc"] == 1 and "externally visible" in s["reason"] for s in sk_bad
    )

    prog = [
        ("LOAD_IMM", "R0", 0),
        ("LOAD_IMM", "R1", 0),
        ("LOAD_IMM", "R2", 100),
        ("CMP", "R0", "R1"),
        ("JZ", "L_ELSE"),
        ("ADD", "R5", "R2", 10),
        ("JMP", "L_END"),
        "L_ELSE:",
        ("SUB", "R5", "R2", 25),
        "L_END:",
        ("XOR", "R6", "R5", 0xFF),
        ("HALT",),
    ]
    c_br = WaveguideControlMemoryBridgeConfig(width=32, enable_branch_predication=False)
    c_pr = WaveguideControlMemoryBridgeConfig(width=32, enable_branch_predication=True)
    s_br = build_waveguide_control_memory_state(width=32, config=c_br)
    r_br = execute_waveguide_control_memory_program(prog, s_br, c_br)
    s_pr = build_waveguide_control_memory_state(width=32, config=c_pr)
    r_pr = execute_waveguide_control_memory_program(prog, s_pr, c_pr)
    assert r_br.success and r_pr.success and r_pr.oracle_match
    assert s_pr.registers["R5"] == 75 and s_pr.registers == s_br.registers and s_pr.flags == s_br.flags


def test_synthesizer_defaults_and_ledger_c160_through_c163(tmp_path: Path) -> None:
    synth = Depth4CPUAndWaveguideSchedulerSynthesizer(
        backend=ZeroLLMGuardBackend(), persist_to_library=False, verbose=False
    )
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
    for dom_fn in ("phonon_faraday.md", "jeans_telekinetic.md"):
        shutil.copyfile(
            _SOL_ROOT / "solKnowledge" / "proof_packets" / "domains" / dom_fn,
            packets_dir / "domains" / dom_fn,
        )
    for fn in (
        "amb_autonomous_discoveries.json",
        "pcc_promoted_policies.json",
        "amb_supercompiler_pcc.json",
        "amb_lumina_library_pcc.json",
        "amb_intuition_pcc.json",
        "amb_depth3_waveguide_pcc.json",
    ):
        src = _SOL_ROOT / "data" / "rsi" / fn
        if src.exists():
            shutil.copyfile(src, rsi_dir / fn)

    mock_d4 = {
        "missions": {
            "L5_program_counter_2bit": {
                "full_theorem_name": "AMB.Lumina.ProgramCounterBranch2Bit.program_counter_branch_2bit_sound",
                "full_witness_name": "AMB.Lumina.ProgramCounterBranch2Bit.program_counter_branch_2bit_witness",
                "metrics": {"logos_vm_instructions": 72, "neon_steps_verified": 8, "total_rk4_steps": 52000},
            },
            "L6_depth4_stored_program_micro_cpu_2bit": {
                "full_theorem_name": "AMB.Lumina.Depth4StoredProgramMicroCPU2Bit.depth4_stored_program_micro_cpu_2bit_sound",
                "full_witness_name": "AMB.Lumina.Depth4StoredProgramMicroCPU2Bit.depth4_stored_program_micro_cpu_2bit_witness",
                "metrics": {
                    "logos_vm_instructions": 280,
                    "encapsulated_extra_basins": 26,
                    "countdown_final_acc": "11",
                    "countdown_final_pc": "00",
                    "neon_rom_cycles_verified": 5,
                    "total_rk4_steps": 140000,
                },
            },
            "W3_scoreboard_channel_wavefront_scheduler": {
                "full_theorem_name": "AMB.WaveguideScheduler.ScoreboardChannelWavefrontSoundness.scoreboard_channel_wavefront_sound",
                "full_witness_name": "AMB.WaveguideScheduler.ScoreboardChannelWavefrontSoundness.scoreboard_channel_wavefront_witness",
                "metrics": {"serial_cycle_estimate": 11, "scheduled_wavefront_batches": 5, "compression_ratio": 2.2},
            },
            "W4_branch_diamond_predication": {
                "full_theorem_name": "AMB.WaveguideScheduler.BranchDiamondPredicationSoundness.branch_diamond_predication_sound",
                "full_witness_name": "AMB.WaveguideScheduler.BranchDiamondPredicationSoundness.branch_diamond_predication_witness",
                "metrics": {"diamonds_predicated_per_run": 2, "unsafe_hazards_rejected": 4},
            },
        }
    }
    (rsi_dir / "amb_depth4_cpu_scheduler_pcc.json").write_text(json.dumps(mock_d4), encoding="utf-8")
    res = compile_neuro_symbolic_ledger(packets_dir=packets_dir, rsi_dir=rsi_dir)
    assert res["global_claims"] == 197
    for cid in ("C160", "C161", "C162", "C163"):
        assert cid in res["claims_compiled"]
