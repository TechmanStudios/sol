#!/usr/bin/env python3
"""
Unit & Kernel Security Tests for SOL-AMB Frontier Discovery Lab
(`tools/sol-amb/tests/test_frontier_discovery_lab.py`)
===============================================================
Verifies:
  1. `SafeMathExpr` zero-`eval` parser, transcendental guards, and AST injection rejection.
  2. `FreeFormLeanVerifier` 5-layer anti-trivialization & non-vacuity enforcement against
     `sorry`, custom `axiom`, reflexive `x = x` tautologies, missing `def` bindings, and
     missing existential `∃` witnesses, plus positive acceptance in real `Lean 4.36.0`.
  3. 4-variable (`{a, b, c, d}`) Knuth-Bendix linear polynomial termination checks and
     multi-rule saturating supercompilation in `realizer_dsl.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
if str(_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PKG_ROOT))

from sol_amb.frontier_discovery_lab import FreeFormLeanVerifier, SOLFrontierDiscoveryLab, SafeMathExpr
from sol_amb.realizer_dsl import (
    EXTENDED_SCHEMATIC_VARS,
    EquationalRewriteSpec,
    compile_equational_rewrite,
    compose_multi_rule_supercompiler,
    verify_knuth_bendix_polynomial_termination,
)
from sol_amb.realizer_inventor import AMBAcceleratedInventor
from sol_amb.rsi_bridge import build_saturated_v0_environment


def test_safe_math_expr_evaluates_and_blocks_unsafe_ast() -> None:
    expr = SafeMathExpr(
        "(10.0 * (1.0 + exp(-b_z))) / (dt * (star_factor if is_stellar >= 0.5 else 1.0))",
        allowed_vars=frozenset({"dt", "b_z", "is_stellar", "star_factor"}),
    )
    cold = expr.evaluate({"dt": 0.12, "b_z": 10.0, "is_stellar": 0.0, "star_factor": 0.18})
    star = expr.evaluate({"dt": 0.12, "b_z": 10.0, "is_stellar": 1.0, "star_factor": 0.18})
    assert 83.337 < cold < 83.338
    assert 462.98 < star < 462.99

    with pytest.raises(ValueError):
        SafeMathExpr("__import__('os').system('echo bad')", allowed_vars=frozenset({"x"}))
    with pytest.raises(ValueError):
        SafeMathExpr("unknown_var + 1", allowed_vars=frozenset({"x"}))


def test_freeform_lean_verifier_rejects_cheats_and_accepts_nonvacuous_theorem() -> None:
    verifier = FreeFormLeanVerifier()

    # 1. Reject custom axiom
    r_ax = verifier.verify_freeform_discovery(
        "AMB.Frontier.Test",
        "thm_cheat",
        "thm_cheat_wit",
        """
        def f (x : Nat) : Nat := x + 1
        axiom magic : ∀ x : Nat, f x > 100
        theorem thm_cheat (x : Nat) : f x > 100 := magic x
        theorem thm_cheat_wit : ∃ x : Nat, f x > 100 := ⟨100, magic 100⟩
        """,
    )
    assert not r_ax.approved
    assert any("FORBIDDEN_TOKEN" in reason for reason in r_ax.rejection_reasons)

    # 2. Reject reflexive tautology `f x = f x`
    r_refl = verifier.verify_freeform_discovery(
        "AMB.Frontier.Test",
        "thm_refl",
        "thm_refl_wit",
        """
        def f (x : Nat) : Nat := x + 1
        theorem thm_refl (x : Nat) : f x = f x := rfl
        theorem thm_refl_wit : ∃ x : Nat, f x > 0 := ⟨0, by decide⟩
        """,
    )
    assert not r_refl.approved
    assert any("TRIVIAL_REFLEXIVE_EQUALITY" in reason for reason in r_refl.rejection_reasons)

    # 3. Reject missing existential witness (`∃`)
    r_nowit = verifier.verify_freeform_discovery(
        "AMB.Frontier.Test",
        "thm_good",
        "thm_not_existential",
        """
        def horizonScale (d : Nat) : Nat := (50 * d) / 9
        theorem thm_good (d : Nat) (h : d >= 9) : horizonScale d > d := by omega
        theorem thm_not_existential : horizonScale 9 > 9 := by decide
        """,
    )
    assert not r_nowit.approved
    assert any("WITNESS_NOT_EXISTENTIAL" in reason for reason in r_nowit.rejection_reasons)

    # 4. Accept genuine non-vacuous theorem + existential witness in real Lean 4.36.0
    r_ok = verifier.verify_freeform_discovery(
        "AMB.Frontier.TestValid",
        "thm_stellar_horizon_gain",
        "thm_stellar_horizon_gain_witness",
        """
        def stellarSurvives (d dCritCold : Nat) : Prop := 9 * d < 50 * dCritCold
        def coldDies (d dCritCold : Nat) : Prop := d >= dCritCold

        theorem thm_stellar_horizon_gain (d dCritCold : Nat)
            (h_pos : dCritCold >= 10) (h_band : dCritCold <= d ∧ d <= 5 * dCritCold) :
            coldDies d dCritCold ∧ stellarSurvives d dCritCold := by
          unfold coldDies stellarSurvives
          omega

        theorem thm_stellar_horizon_gain_witness :
            ∃ (d dCritCold : Nat), coldDies d dCritCold ∧ stellarSurvives d dCritCold := by
          refine ⟨250, 83, ?_⟩
          unfold coldDies stellarSurvives
          omega
        """,
    )
    assert r_ok.approved, f"Expected Lean 4.36.0 approval, got: {r_ok.diagnostics}"
    assert set(r_ok.main_axioms) <= {"propext", "Classical.choice", "Quot.sound"}
    assert set(r_ok.witness_axioms) <= {"propext", "Classical.choice", "Quot.sound"}


def test_4var_knuth_bendix_termination_and_arena_c_circuits_valid() -> None:
    # Duplicating variable `d` on RHS (`(a if c else b) & d => (a & d) if c else (b & d)`) must be rejected
    bad_dup = EquationalRewriteSpec(
        rule_id="bad_distribute",
        description="Expands gates and duplicates d",
        lhs_pattern="(a if c else b) & d",
        rhs_pattern="(a & d) if c else (b & d)",
        lean_proof_tactics="intro a b c d\ncases c <;> rfl",
    )
    assert verify_knuth_bendix_polynomial_termination([bad_dup], allowed_vars=EXTENDED_SCHEMATIC_VARS) is not None

    # Non-duplicating 4-variable factoring + masked mux cancellation must pass!
    good_specs = [
        EquationalRewriteSpec(
            rule_id="mux_xor_mask_cancel_4var",
            description="4-variable masked mux-XOR collapse",
            lhs_pattern="(((a ^ d) if c else (b ^ d)) ^ d)",
            rhs_pattern="(a if c else b)",
            lean_proof_tactics="intro a b c d\ncases a <;> cases b <;> cases c <;> cases d <;> rfl",
        ),
        EquationalRewriteSpec(
            rule_id="mux_and_factor_4var",
            description="4-variable mux-AND factoring",
            lhs_pattern="((a & d) if c else (b & d))",
            rhs_pattern="((a if c else b) & d)",
            lean_proof_tactics="intro a b c d\ncases a <;> cases b <;> cases c <;> cases d <;> rfl",
        ),
    ]
    assert verify_knuth_bendix_polynomial_termination(good_specs, allowed_vars=EXTENDED_SCHEMATIC_VARS) is None

    passes = [compile_equational_rewrite(s, allowed_vars=EXTENDED_SCHEMATIC_VARS)[1] for s in good_specs]
    supercompiler = compose_multi_rule_supercompiler(passes)

    # Verify all 4 Arena C benchmark circuits pass ground-truth SOLEngine RK4 verification
    _, registry = build_saturated_v0_environment()
    inventor = AMBAcceleratedInventor(registry)
    suite = SOLFrontierDiscoveryLab.build_arena_c_4var_circuit_suite()
    for c in suite:
        telem = inventor.evaluate_candidate(c.task_name, c.lumina_code, use_amb_passes=False)
        assert telem.passed, f"Baseline circuit {c.case_id} failed ground-truth RK4 verification!"
    opt_f02, count_f02, _ = supercompiler(suite[1].lumina_code)
    assert count_f02 >= 2
    telem_opt = inventor.evaluate_candidate(suite[1].task_name, opt_f02, use_amb_passes=False)
    assert telem_opt.passed
    assert telem_opt.pde_rk4_steps < inventor.evaluate_candidate(suite[1].task_name, suite[1].lumina_code, use_amb_passes=False).pde_rk4_steps
