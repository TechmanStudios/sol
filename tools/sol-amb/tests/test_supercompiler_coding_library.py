#!/usr/bin/env python3
"""
Offline Unit & Integration Suite for `v0.56.0` (`0` Live LLM Calls):
  1. 32/64-bit SWAR Micro-ISA v1 Superlowering (`VEC_LANE_ADD`, `VEC_LANE_SUB`,
     `VEC_MASK_SELECT`) vs Default Legacy Lowering & Exact Lane Oracle.
  2. Constant-Time Tree-SWAR `POPCNT` Waveguide Superkernel (`>=11x` 32b / `>=19x` 64b).
  3. Hierarchical `Lumina` `ripple_adder_2bit` (`16/16` continuous RK4 `LogosVM`)
     and Stateful `gated_d_latch` (`run_d_latch_moore_sequence`).
  4. Hermetic `get_engram_intuition` (`8/8` cues at `d=25.0`, `0.0` phase-clock drift).
  5. Idempotent `proof_carrying_ledger.py` compilation of `C150`–`C155`.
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
    _SOL_ROOT / "tools" / "sol-hippocampus",
    _SOL_ROOT / "tools" / "sol-orchestrator",
    _SOL_ROOT / "scratch",
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from agentic_inventor import TASKS, run_trial
from memory_overlay import MemoryOverlay
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from sol_engine import SOLEngine
from sol_intuition import get_engram_intuition, get_intuition
from sol_micro_isa_v1_lowering import lower_v1_candidate_to_v0
from sol_wideword_computation_validation import WideWordProgram, WideWordProgramInstruction
from sol_wideword_waveguide_program import build_waveguide_program_adapter

from sol_amb.hippocampal_dream_architect import (
    H3_CUE_RHO,
    H3_DAMPING,
    H3_ENGRAM_ALPHA,
    H3_ENGRAM_BETA,
    H3_STEPS,
    build_h3_engram_ensembles_spec,
)
from sol_amb.intuition_engram_verifier import _capture_full_engine_digest, _max_digest_drift
from sol_amb.lumina_pcc_inventor import compile_lumina_source, run_d_latch_moore_sequence
from sol_amb.micro_isa_superoptimizer import (
    _exact_lane_op,
    _exact_vec_mask_select,
    _run_bridge_v1_program,
    make_loop_popcount_program,
    make_swar_popcount_superkernel,
)


def test_swar_vec_lane_arith_32_and_64_bit_parity_and_compression() -> None:
    inst_add = WideWordProgramInstruction("VEC_LANE_ADD", "R3", "R1", ("R2", 0xF))
    leg_ops, _, _ = lower_v1_candidate_to_v0(inst_add, 0, width=32, enable_pcc_superlowering=False)
    sup_ops, _, _ = lower_v1_candidate_to_v0(inst_add, 0, width=32, enable_pcc_superlowering=True)
    assert len(leg_ops) >= 24
    assert len(sup_ops) == 6

    vectors = [
        (32, 0x7F7F7F7F, 0x01010101, 0xF),
        (32, 0x8000FF7F, 0x81010101, 0xA),
        (32, 0xDEADBEEF, 0xCAFEBABE, 0x0),
        (64, 0x7FFF7FFF7FFF7FFF, 0x0001000100010001, 0xF),
        (64, 0x00008000FFFF7FFF, 0x0001800100020001, 0x5),
    ]
    for w, a_v, b_v, mask in vectors:
        for op_s in ("VEC_LANE_ADD", "VEC_LANE_SUB", "VEC_LANE_XOR"):
            exp = _exact_lane_op(op_s, a_v, b_v, mask, w)
            for dst in ("R3", "R1"):
                prog = [
                    ("LOAD_IMM", "R1", a_v),
                    ("LOAD_IMM", "R2", b_v),
                    WideWordProgramInstruction(op_s, dst, "R1", ("R2", mask)),
                    ("HALT",),
                ]
                regs_leg, _, _ = _run_bridge_v1_program(prog, w, enable_pcc_superlowering=False)
                regs_sup, _, _ = _run_bridge_v1_program(prog, w, enable_pcc_superlowering=True)
                assert regs_leg[dst] == exp
                assert regs_sup[dst] == exp


def test_branchless_vec_mask_select_eliminates_all_branches_and_Dirty_high_bits() -> None:
    inst_sel = WideWordProgramInstruction("VEC_MASK_SELECT", "R4", "R1", ("R2", "R3"))
    leg_raw, _, _ = lower_v1_candidate_to_v0(inst_sel, 0, width=32, enable_pcc_superlowering=False)
    sup_raw, _, _ = lower_v1_candidate_to_v0(inst_sel, 0, width=32, enable_pcc_superlowering=True)
    leg_insts = [x for x in leg_raw if not isinstance(x, str)]
    sup_insts = [x for x in sup_raw if not isinstance(x, str)]
    assert len(leg_insts) >= 40
    assert len(sup_insts) <= 13
    assert sum(1 for x in sup_insts if x.op in ("JMP", "JZ", "JNZ", "CMP")) == 0

    for w, t_v, f_v in ((32, 0x12345678, 0xFEDCBA98), (64, 0x1122334455667788, 0xFFEEDDCCBBAA9900)):
        for m in (0x0, 0x5, 0xA, 0xF):
            dirty_mask = m | (0xDEADBEEF00000000 if w == 64 else 0xCAFE0000)
            exp = _exact_vec_mask_select(dirty_mask, t_v, f_v, w)
            prog = [
                ("LOAD_IMM", "R1", dirty_mask),
                ("LOAD_IMM", "R2", t_v),
                ("LOAD_IMM", "R3", f_v),
                WideWordProgramInstruction("VEC_MASK_SELECT", "R4", "R1", ("R2", "R3")),
                ("HALT",),
            ]
            regs_sup, _, _ = _run_bridge_v1_program(prog, w, enable_pcc_superlowering=True)
            assert regs_sup["R4"] == exp


def test_waveguide_swar_popcnt_superkernel_speedup_and_oracle_parity() -> None:
    for w, val, min_speedup in ((32, 0xFFFFFFFF, 11.0), (64, 0xFFFFFFFFFFFFFFFF, 19.0)):
        adapter = build_waveguide_program_adapter(width=w, backend="hybrid_shadow")
        rep_loop = adapter.execute_program_strict_backend(
            WideWordProgram("loop", make_loop_popcount_program(val, w)), "hybrid_shadow"
        )
        rep_swar = adapter.execute_program_strict_backend(
            WideWordProgram("swar", make_swar_popcount_superkernel(val, w)), "hybrid_shadow"
        )
        assert rep_loop.success and rep_loop.oracle_match
        assert rep_swar.success and rep_swar.oracle_match
        assert rep_loop.trace_steps[-1].registers_after["R2"] == w
        assert rep_swar.trace_steps[-1].registers_after["R2"] == w
        assert (len(rep_loop.trace_steps) / len(rep_swar.trace_steps)) >= min_speedup


def test_hierarchical_lumina_ripple_adder_and_stateful_d_latch_on_logos_vm() -> None:
    ripple_src = """
from lumina_compiler import LuminaAgent

class RippleAdder2BitAgent(LuminaAgent):
    def configure(self):
        self.inputs = {"a0": "Basin_A0", "b0": "Basin_B0", "a1": "Basin_A1", "b1": "Basin_B1"}
        self.outputs = {"s0": "Basin_S0", "c0": "Basin_C0", "s1": "Basin_S1", "cout": "Basin_Cout"}
        self.ha = self.use_component("half_adder", inputs={"x": "a0", "y": "b0"}, outputs={"sum": "s0", "cout": "c0"})
        self.fa = self.use_component("full_adder", inputs={"x": "a1", "y": "b1", "cin": "c0"}, outputs={"sum": "s1", "cout": "cout"})

    def flow(self):
        self.ha.run()
        self.fa.run()
"""
    _, p_ripple = compile_lumina_source(ripple_src, require_use_components=("half_adder", "full_adder"))
    for inp in TASKS["ripple_adder_2bit"]["input_space"]:
        _, ok, msg = run_trial("ripple_adder_2bit", inp, p_ripple)
        assert ok, f"Failed on {inp}: {msg}"

    dlatch_src = """
from lumina_compiler import LuminaAgent

class GatedDLatchAgent(LuminaAgent):
    def configure(self):
        self.inputs = {"d": "Basin_D", "en": "Basin_EN"}
        self.outputs = {"q": "Basin_Q", "qbar": "Basin_Qbar"}

    def flow(self):
        self.q = (self.en & self.d) | (~self.en & self.q)
        self.qbar = ~self.q
"""
    _, p_dlatch = compile_lumina_source(dlatch_src)
    ok_seq, msg_seq, _ = run_d_latch_moore_sequence(
        p_dlatch,
        [(1, 1), (0, 0), (1, 0), (0, 0), (0, 1), (1, 0), (1, 1), (0, 0)],
    )
    assert ok_seq, msg_seq


def test_hermetic_engram_intuition_zero_clock_drift_and_d25_recall(tmp_path: Path) -> None:
    bare = SOLEngine.from_default_graph(dt=0.12, c_press=0.1, damping=H3_DAMPING)
    bare.physics.integration_mode = "rk4"
    t0_bare = float(bare.physics._t)
    get_intuition(bare, ["4"], signal_strength=H3_CUE_RHO, max_steps=H3_STEPS, entropy_threshold=0.01)
    assert abs(float(bare.physics._t) - t0_bare) > 0.05  # Confirms legacy _t phase-clock leak (0.12s/step)

    ov = MemoryOverlay(memory_graph_path=tmp_path / "mg.json", traces_dir=tmp_path / "tr")
    for eid, ns, es in build_h3_engram_ensembles_spec({}):
        ov.add_certified_ensemble(
            ensemble_id=eid,
            session_id="test",
            lean_theorem="thm",
            lean_witness="wit",
            nodes_spec=ns,
            edges_spec=es,
        )
    eng = ov.create_engine(dt=0.12, c_press=0.1, damping=H3_DAMPING)
    eng.physics.integration_mode = "rk4"
    dig0 = _capture_full_engine_digest(eng)

    for constel in (H3_ENGRAM_ALPHA, H3_ENGRAM_BETA):
        for cid in constel:
            res = get_engram_intuition(eng, [cid], signal_strength=H3_CUE_RHO, steps=H3_STEPS, top_k=3)
            assert set(res["hunch_ids"]) == (set(constel) - {cid})
            assert not res["memory_hijacked"]

    dig1 = _capture_full_engine_digest(eng)
    v_diff, t_diff, s_diff = _max_digest_drift(dig0, dig1)
    assert v_diff == 0.0 and t_diff == 0.0 and s_diff == 0


def test_proof_carrying_ledger_compiles_c150_through_c155_idempotently(tmp_path: Path) -> None:
    packets_dir = tmp_path / "proof_packets"
    domains_dir = packets_dir / "domains"
    domains_dir.mkdir(parents=True)
    rsi_dir = tmp_path / "rsi"
    rsi_dir.mkdir(parents=True)

    # Seed minimal LEDGER.md copy
    orig_ledger = (_SOL_ROOT / "solKnowledge" / "proof_packets" / "LEDGER.md").read_text(encoding="utf-8")
    (packets_dir / "LEDGER.md").write_text(orig_ledger, encoding="utf-8")

    (rsi_dir / "amb_autonomous_discoveries.json").write_text(
        json.dumps(
            {
                "discoveries": {
                    "C83": {"solved": True, "full_theorem_name": "T.c83", "full_witness_name": "T.c83_w"},
                    "C110": {"solved": True, "full_theorem_name": "T.c110", "full_witness_name": "T.c110_w"},
                }
            }
        ),
        encoding="utf-8",
    )
    (rsi_dir / "pcc_promoted_policies.json").write_text(
        json.dumps({"latest_promoted": {"policy_id": "p1", "full_theorem_name": "T.p1", "full_witness_name": "T.p1_w"}}),
        encoding="utf-8",
    )
    (rsi_dir / "amb_supercompiler_pcc.json").write_text(
        json.dumps(
            {
                "missions": {
                    "S1_swar_vec_lane_arith": {"full_theorem_name": "T.s1", "full_witness_name": "T.s1_w"},
                    "S2_branchless_vec_mask_select": {"full_theorem_name": "T.s2", "full_witness_name": "T.s2_w"},
                    "S3_waveguide_swar_popcnt": {"full_theorem_name": "T.s3", "full_witness_name": "T.s3_w"},
                }
            }
        ),
        encoding="utf-8",
    )
    (rsi_dir / "amb_lumina_library_pcc.json").write_text(
        json.dumps(
            {
                "components": {
                    "ripple_adder_2bit": {"full_theorem_name": "T.l1", "full_witness_name": "T.l1_w"},
                    "gated_d_latch": {"full_theorem_name": "T.l2", "full_witness_name": "T.l2_w"},
                }
            }
        ),
        encoding="utf-8",
    )
    (rsi_dir / "amb_intuition_pcc.json").write_text(
        json.dumps({"mission": {"full_theorem_name": "T.i1", "full_witness_name": "T.i1_w"}}),
        encoding="utf-8",
    )

    r1 = compile_neuro_symbolic_ledger(packets_dir=packets_dir, rsi_dir=rsi_dir)
    assert {"C150", "C151", "C152", "C153", "C154", "C155"}.issubset(set(r1["claims_compiled"]))
    r2 = compile_neuro_symbolic_ledger(packets_dir=packets_dir, rsi_dir=rsi_dir)
    assert not r2["packet_changed"] and not r2["ledger_changed"]


def test_stage_a_high_stage_b_low_hybrid_reasoning_defaults() -> None:
    sys.path.insert(0, str(_SOL_ROOT / "tools" / "sol-llm"))
    import config as llm_cfg
    from sol_amb.hippocampal_dream_architect import ZeroLLMGuardBackend
    from sol_amb.intuition_engram_verifier import IntuitionEngramVerifier
    from sol_amb.lumina_pcc_inventor import LuminaPCCInventor
    from sol_amb.micro_isa_superoptimizer import MicroISASuperoptimizer

    assert llm_cfg.DEFAULT_BUDGET["timeout_sec"] >= 300
    assert llm_cfg.TASK_REASONING_EFFORTS["morphism_proposal"] == "high"
    assert llm_cfg.TASK_REASONING_EFFORTS["physics_morphism_search"] == "high"
    assert llm_cfg.TASK_REASONING_EFFORTS["code_generation"] == "high"
    assert llm_cfg.TASK_REASONING_EFFORTS["counterexample_search"] == "high"
    assert llm_cfg.TASK_REASONING_EFFORTS["lakatos_adversarial_audit"] == "high"
    assert llm_cfg.TASK_REASONING_EFFORTS["theorem_synthesis"] == "low"
    assert llm_cfg.TASK_REASONING_EFFORTS["lean_proof_repair"] == "low"

    guard = ZeroLLMGuardBackend()
    for engine_obj in (
        MicroISASuperoptimizer(backend=guard, verbose=False),
        LuminaPCCInventor(backend=guard, persist_to_library=False, verbose=False),
        IntuitionEngramVerifier(backend=guard, verbose=False),
    ):
        assert engine_obj.stage_a_effort == "high"
        assert engine_obj.stage_b_effort == "low"
        assert engine_obj.stage_a_max_tokens >= 16384
        assert engine_obj.stage_b_max_tokens == 8192
