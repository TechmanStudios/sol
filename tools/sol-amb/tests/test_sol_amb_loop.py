#!/usr/bin/env python3
"""
Pytest Suite for Opt-In `tools/sol-amb/sol_amb` Live `SOL` Closed-Loop Prototype (Phase 2).
"""

from __future__ import annotations

import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_SOL_SCRATCH = _SOL_ROOT / "scratch"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_RSI, _SOL_SCRATCH):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import sol_amb
from sol_amb import demo_live_loop
from sol_amb.realizer_inventor import get_transform_hashes


def test_lean_kernel_ranger_rejects_sorry_custom_axiom_and_spoofed_binding() -> None:
    t_hashes = get_transform_hashes()
    ranger = sol_amb.LeanKernelRanger()
    ranger.register_theorem_binding(
        "AMB.SOL.sol_thm_causal_cone_barrier",
        "pass_causal_cone_barrier",
        t_hashes["pass_causal_cone_barrier"],
    )

    guard = sol_amb.ComputableGuardContract("g_test", "test", 1, "v1")

    # 1. Valid Lean theorem + exact SHA-256 binding -> APPROVED (`[]` zero axioms!)
    valid_cap = sol_amb.SymbolicConjectureCapsule(
        capsule_id="TEST_VALID",
        claim_pattern="CASCADE_FIDELITY",
        source_claim_text="valid",
        channel="II_barrier_prune",
        guard=guard,
        lean_theorem_full_name="AMB.SOL.sol_thm_causal_cone_barrier",
        target_pass_id="pass_causal_cone_barrier",
        target_transform_sha256=t_hashes["pass_causal_cone_barrier"],
        ast_interface_bits=24,
    )
    rec_ok, pkt_ok = ranger.verify_capsule(valid_cap)
    assert rec_ok.approved is True
    assert rec_ok.axioms_used == ()
    assert pkt_ok.recommendation == "promote"

    # 2. Spoofed transform digest -> REJECTED
    spoof_cap = sol_amb.SymbolicConjectureCapsule(
        capsule_id="TEST_SPOOF",
        claim_pattern="CASCADE_FIDELITY",
        source_claim_text="spoofed",
        channel="II_barrier_prune",
        guard=guard,
        lean_theorem_full_name="AMB.SOL.sol_thm_causal_cone_barrier",
        target_pass_id="pass_causal_cone_barrier",
        target_transform_sha256="deadbeef" * 8,
        ast_interface_bits=24,
    )
    rec_spoof, pkt_spoof = ranger.verify_capsule(spoof_cap)
    assert rec_spoof.approved is False
    assert "BINDS_TRANSFORM_DIGEST_MISMATCH" in rec_spoof.rejection_reason
    assert pkt_spoof.recommendation == "reject"

    # 3. Bogus proof using `sorry` -> REJECTED by real `lean.exe` `#print axioms` (`sorryAx`)
    ranger.register_theorem_binding(
        "bogus_sorry_thm", "pass_causal_cone_barrier", t_hashes["pass_causal_cone_barrier"]
    )
    sorry_cap = sol_amb.SymbolicConjectureCapsule(
        capsule_id="TEST_SORRY",
        claim_pattern="CASCADE_FIDELITY",
        source_claim_text="sorry",
        channel="II_barrier_prune",
        guard=guard,
        lean_theorem_full_name="bogus_sorry_thm",
        target_pass_id="pass_causal_cone_barrier",
        target_transform_sha256=t_hashes["pass_causal_cone_barrier"],
        ast_interface_bits=24,
        inline_lean_snippet="theorem bogus_sorry_thm : 1 = 2 := by sorry",
    )
    rec_sorry, pkt_sorry = ranger.verify_capsule(sorry_cap)
    assert rec_sorry.approved is False
    assert rec_sorry.no_sorry_or_custom_axioms is False
    assert pkt_sorry.recommendation == "reject"

    # 4. Custom unratified `axiom` cheat -> REJECTED by real `lean.exe` `#print axioms`
    ranger.register_theorem_binding(
        "custom_ax_thm", "pass_causal_cone_barrier", t_hashes["pass_causal_cone_barrier"]
    )
    ax_cap = sol_amb.SymbolicConjectureCapsule(
        capsule_id="TEST_CUSTOM_AXIOM",
        claim_pattern="CASCADE_FIDELITY",
        source_claim_text="custom axiom",
        channel="II_barrier_prune",
        guard=guard,
        lean_theorem_full_name="custom_ax_thm",
        target_pass_id="pass_causal_cone_barrier",
        target_transform_sha256=t_hashes["pass_causal_cone_barrier"],
        ast_interface_bits=24,
        inline_lean_snippet="axiom magic_oracle : 1 = 2\ntheorem custom_ax_thm : 1 = 2 := magic_oracle",
    )
    rec_ax, _ = ranger.verify_capsule(ax_cap)
    assert rec_ax.approved is False
    assert rec_ax.no_sorry_or_custom_axioms is False


def test_live_sol_amb_closed_loop_verdict_equivalence_and_speedup() -> None:
    summary = demo_live_loop.run_live_amb_loop()

    assert summary["lakatos_counterexamples_caught"] >= 2

    decisions = {cid: (prom, k_st, u_val) for cid, prom, k_st, u_val in summary["phase1_decisions"]}
    taut_prom, taut_k0, taut_u = decisions["CAP_TAUTOLOGY_ADD_ZERO"]
    assert taut_k0 == "APPROVED"
    assert taut_u < 0.0 and taut_prom is False

    for cap_id in (
        "CAP_CH2_INPUT_INSULATION",
        "CAP_CH2_CAUSAL_CONE",
        "CAP_CH2_MASS_DEFICIT",
        "CAP_CH3_SYMMETRIC_ORBIT_QUOTIENT",
    ):
        assert decisions[cap_id][0] is True

    # Phase 3 Genesis fires on Xi_t > 2.0, clears V > tau_genesis, and collapses Xi_{t+1} == 0.0 < 2.0!
    assert summary["xi_before_genesis"] > 2.0
    assert summary["genesis_promoted"] is True
    assert summary["xi_after_genesis"] == 0.0

    # 100% verdict equivalence, 100% invalid-mutation RK4 elimination, and >2.3x total RK4 reduction!
    assert summary["verdict_agreement_rate"] == 1.0
    assert summary["final_invalid_pde_steps"] == 0
    assert summary["pde_reduction_ratio"] > 2.3
    assert summary["final_total_pde_steps"] < summary["p1_total_pde_steps"] < summary["base_total_pde_steps"]
