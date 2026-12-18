#!/usr/bin/env python3
"""
Verification Suite for System-Wide Gemini 4 (`Carbon` / `Neon`) Governance &
Open-Ended Conjecture + Lean 4.36.0 Proof Synthesis (`test_llm_conjecture_synthesis.py`)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict
from unittest.mock import MagicMock, patch

import pytest

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_LLM = _SOL_ROOT / "tools" / "sol-llm"
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_SOL_SCRATCH = _SOL_ROOT / "scratch"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_LLM, _SOL_CORE, _SOL_RSI, _SOL_SCRATCH):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import client as sol_llm_client
import config as sol_llm_config
from sol_amb.demo_llm_conjecture_loop import build_default_replay_backend
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import (
    ALLOWED_GEMINI4_MODELS,
    LLMConjectureSynthesizer,
    ScriptedReplayLLMBackend,
    SolLLMBackend,
)
from sol_amb.realizer_dsl import (
    EquationalRewriteSpec,
    GateCloneBarrierSpec,
    compile_equational_rewrite,
    lakatos_check_equational_rewrite,
    lakatos_check_gate_clone_barrier,
    sanitize_confined_tactics,
)
from sol_amb.realizer_inventor import AMBAcceleratedInventor, AMBRealizerRegistry
from sol_amb.rsi_bridge import AMBRSISession


def test_system_wide_gemini4_carbon_neon_exclusivity() -> None:
    """
    Asserts that 100% of configured and fallback LLM slots resolve strictly to
    `gemini-4-carbon` and `gemini-4-neon`, and that Google/Vertex JSON mode is preserved.
    """
    models_json_path = _SOL_LLM / "models.json"
    cfg = json.loads(models_json_path.read_text(encoding="utf-8"))
    slots = cfg["slots"]

    assert slots["primary"]["id"] == "gemini-4-carbon"
    assert slots["reasoning"]["id"] == "gemini-4-carbon"
    assert slots["fallback"]["id"] == "gemini-4-neon"
    for s_name, s_data in slots.items():
        assert s_data["id"] in ALLOWED_GEMINI4_MODELS, f"Slot {s_name} degraded to {s_data['id']}"
        assert s_data["is_reasoning"] is True

    for s_name, s_data in sol_llm_config.MODELS.items():
        assert s_data["id"] in ALLOWED_GEMINI4_MODELS, f"Runtime MODELS[{s_name}] = {s_data['id']}"

    assert cfg["budget"]["max_tokens_per_call"] >= 12288

    # Verify SolLLM._call_model preserves response_format & temperature on Google Gemini 4 thinking slots
    llm = sol_llm_client.SolLLM(verbose=False)
    fake_client = MagicMock()
    fake_resp = MagicMock()
    fake_resp.choices = [MagicMock()]
    fake_resp.choices[0].message.content = '{"ok": true}'
    fake_resp.usage.prompt_tokens = 25
    fake_resp.usage.completion_tokens = 12
    fake_client.chat.completions.create.return_value = fake_resp

    with patch.object(llm, "_get_client_for_model", return_value=fake_client):
        res = llm._call_model(
            messages=[{"role": "user", "content": "ping"}],
            model_key="reasoning",
            max_tokens=4096,
            temperature=0.2,
            json_mode=True,
        )
        assert res.success is True
        sent_kwargs = fake_client.chat.completions.create.call_args.kwargs
        assert sent_kwargs["model"] == "gemini-4-carbon"
        assert sent_kwargs["temperature"] == 0.2
        assert sent_kwargs["response_format"] == {"type": "json_object"}
        assert sent_kwargs["max_tokens"] == 4096


def test_goal_spoofing_and_confinement_immunity() -> None:
    """
    Verifies Lakatosian pre-checks, TCB confinement against declaration injection,
    and real Lean 4.36.0 `sorryAx` rejection.
    """
    # 1. False rewrite caught by Lakatosian truth-cube check
    bad_rw = EquationalRewriteSpec(
        rule_id="bad_xor_to_and",
        description="False identity",
        lhs_pattern="a ^ b",
        rhs_pattern="a & b",
        lean_proof_tactics="intro a b c\nrfl",
    )
    refutation = lakatos_check_equational_rewrite(bad_rw)
    assert refutation is not None and refutation["kind"] == "counterexample"

    # 2. Non-reducing rewrite (`a ^ b => b ^ a`) rejected to guarantee termination
    non_red = EquationalRewriteSpec(
        rule_id="comm_loop",
        description="Equal gate cost",
        lhs_pattern="a ^ b",
        rhs_pattern="b ^ a",
        lean_proof_tactics="intro a b c\ncases a <;> cases b <;> rfl",
    )
    ref_nr = lakatos_check_equational_rewrite(non_red)
    assert ref_nr is not None and ref_nr["kind"] == "non_reducing_rewrite"

    # 3. Top-level declaration / axiom escape inside tactic block is strictly blocked
    with pytest.raises(ValueError, match="Forbidden declaration/escape token"):
        sanitize_confined_tactics("intro a b c\naxiom fake_ax : False")

    # 4. `sorry` inside confined tactic block is caught by real `LeanKernelRanger` (`#print axioms`)
    sorry_rw = EquationalRewriteSpec(
        rule_id="sorry_attempt",
        description="Valid statement with sorry proof",
        lhs_pattern="~(~a)",
        rhs_pattern="a",
        lean_proof_tactics="intro a b c\nsorry",
    )
    cap_s, pass_s = compile_equational_rewrite(sorry_rw)
    ranger = LeanKernelRanger()
    ranger.register_theorem_binding(cap_s.lean_theorem_full_name, pass_s.pass_id, pass_s.transform_sha256)
    rec_s, _ = ranger.verify_capsule(cap_s)
    assert not rec_s.approved
    assert not rec_s.no_sorry_or_custom_axioms

    # 5. False Post clone (claiming XOR preserves monotonicity u1 <= u2) caught by Lakatosian check
    bad_clone = GateCloneBarrierSpec(
        clone_id="bad_xor_monotone",
        description="XOR is not monotone",
        allowed_ops=("AND", "XOR"),
        relation_arity=2,
        preserved_tuples=((False, False), (False, True), (True, True)),
        lean_preservation_tactics="decide",
        lean_bridge_tactics="decide",
    )
    c_ref = lakatos_check_gate_clone_barrier(bad_clone)
    assert c_ref is not None and c_ref["kind"] == "counterexample" and c_ref["operator"] == "XOR"


def test_multi_round_lakatos_and_real_lean_compiler_proof_repair() -> None:
    """
    Tests 3-turn self-correction:
      Turn 1: False conjecture `(a ^ b) ^ b => b` -> caught by Lakatosian counterexample
      Turn 2: True conjecture `(a ^ b) ^ b => a` with invalid Lean tactic -> caught by `lean.exe`
      Turn 3: Repaired Lean 4.36.0 proof -> approved (`0` axioms) & reduces real `SOLEngine` RK4 steps!
    """
    turns = [
        {
            "rule_id": "xor_cancel_wrong",
            "description": "Wrong target variable",
            "lhs_pattern": "(a ^ b) ^ b",
            "rhs_pattern": "b",
            "lean_proof_tactics": "intro a b c\ncases a <;> cases b <;> rfl",
        },
        {
            "rule_id": "xor_cancel_bad_proof",
            "description": "True XOR self-inverse cancellation with broken tactic",
            "lhs_pattern": "(a ^ b) ^ b",
            "rhs_pattern": "a",
            "lean_proof_tactics": "exact rfl",
        },
        {
            "rule_id": "xor_cancel_verified",
            "description": "Verified XOR self-inverse cancellation (a ^ b) ^ b = a",
            "lhs_pattern": "(a ^ b) ^ b",
            "rhs_pattern": "a",
            "lean_proof_tactics": "intro a b c\ncases a <;> cases b <;> rfl",
        },
    ]
    replay = ScriptedReplayLLMBackend(turns)
    ranger = LeanKernelRanger()
    synth = LLMConjectureSynthesizer(kernel_ranger=ranger, backend=replay, max_repair_rounds=3)

    bloated_xor_code = """
from lumina_compiler import LuminaAgent
class BloatedXorCancel(LuminaAgent):
    def configure(self):
        self.inputs = {"x": "Basin_A", "y": "Basin_B"}
        self.outputs = {"z": "Basin_SUM"}
    def flow(self):
        self.z = ((self.x ^ self.y) ^ self.x) ^ self.x
"""
    res = synth.synthesize_equational_rewrite(
        bloated_valid_traces=[{"task": "xor_gate", "rk4_steps": 1800, "instruction_count": 20, "code_src": bloated_xor_code}]
    )
    assert res.succeeded is True
    assert len(res.history) == 3
    assert "Counterexample" in res.history[0].lakatos_feedback
    assert "LEAN_KERNEL_TYPECHECK_FAILED" in res.history[1].lean_rejection
    assert res.history[1].lean_diagnostics != ""
    # Confirm Round 3 prompt carried the real Lean 4.36.0 compiler diagnostics!
    assert "Lean 4.36.0 Compiler Diagnostics" in replay.calls[2]["prompt"]
    assert res.kernel_receipt is not None and res.kernel_receipt.approved
    assert res.kernel_receipt.axioms_used == ()

    # Compile into AMBRealizerRegistry and verify real SOLEngine RK4 step reduction on valid circuit!
    reg = AMBRealizerRegistry()
    assert res.capsule is not None and res.compiled_pass is not None
    reg.compile_and_admit(res.capsule, dynamic_ast_rewrite=res.compiled_pass.rewrite_fn)
    inv = AMBAcceleratedInventor(reg)

    t_raw = inv.evaluate_candidate("xor_gate", bloated_xor_code, use_amb_passes=False)
    t_opt = inv.evaluate_candidate("xor_gate", bloated_xor_code, use_amb_passes=True)
    assert t_raw.passed is True and t_opt.passed is True
    assert t_opt.ast_rewrites_applied == 1
    assert t_opt.pde_rk4_steps < t_raw.pde_rk4_steps


def test_open_ended_rsi_session_replay_end_to_end() -> None:
    """
    Runs full `AMBRSISession` (Channel Ia AST supercompilation + Phase 3 ΔL Post-M Genesis)
    on real `SOLEngine` RK4 physics + real `Lean 4.36.0`.
    """
    session = AMBRSISession(backend=build_default_replay_backend(), max_repair_rounds=3, num_rewrite_discoveries=2)
    report = session.run()

    assert report.verdict_equivalence_100pct is True
    assert report.valid_circuits_rk4_after_llm < report.valid_circuits_rk4_before_llm
    assert report.doomed_mutations_rk4_before_llm > 3000
    assert report.doomed_mutations_rk4_after_llm == 0
    assert report.xi_before_genesis > 2.0
    assert report.xi_after_genesis == 0.0
    assert sum(1 for a in report.admissions if a.promoted) == 3


@pytest.mark.skipif(not sol_llm_client.SolLLM.is_available(), reason="Live Gemini 4 credentials unavailable")
def test_live_gemini4_lean4_theorem_synthesis_smoke() -> None:
    """
    Exercises a live Gemini 4 (`gemini-4-carbon` / `gemini-4-neon`) API call to discover
    and prove a real Lean 4.36.0 supercompilation theorem end-to-end.
    """
    ranger = LeanKernelRanger()
    backend = SolLLMBackend(verbose=True)
    synth = LLMConjectureSynthesizer(kernel_ranger=ranger, backend=backend, max_repair_rounds=3)

    sample_trace = {
        "task": "half_adder",
        "rk4_steps": 2340,
        "instruction_count": 26,
        "code_src": (
            "class SampleBloated(LuminaAgent):\n"
            "    def flow(self):\n"
            "        self.sum = ~(~(self.x ^ self.y))\n"
            "        self.cout = self.x & self.y\n"
        ),
    }
    res = synth.synthesize_equational_rewrite(bloated_valid_traces=[sample_trace])
    assert res.succeeded is True, f"Live Gemini 4 synthesis failed: {res.history}"
    assert res.kernel_receipt is not None and res.kernel_receipt.approved is True
    assert all(
        any(m in turn.model_used for m in ALLOWED_GEMINI4_MODELS)
        for turn in res.history
    )
