#!/usr/bin/env python3
"""
CLI Runner for Open-Ended Gemini 4 Conjecture & Lean 4.36.0 Proof Synthesis on Live `SOL`
(`tools/sol-amb/sol_amb/demo_llm_conjecture_loop.py`)
=========================================================================================
Supports:
  - `--mode live`:   Real Gemini 4 (`gemini-4-carbon` / `gemini-4-neon`) API calls via `SolLLM`
                     authoring Lean 4.36.0 theorems verified by `LeanKernelRanger` and compiled
                     live into `AMBAcceleratedInventor` on `SOLEngine` RK4 physics!
  - `--mode replay`: Offline deterministic replay exercising Lakatosian refutation and Lean 4
                     compiler-guided proof repair against the real `Lean 4.36.0` kernel.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
if str(_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PKG_ROOT))

from sol_amb.llm_synthesizer import ScriptedReplayLLMBackend, SolLLMBackend
from sol_amb.rsi_bridge import AMBRSISession, AMBRSISessionReport


def build_default_replay_backend(
    include_continuous: bool = True,
    include_waveguide: bool = True,
) -> ScriptedReplayLLMBackend:
    """
    Deterministic replay sequence exercising:
      - Turn 0 (Refuted): False rewrite `(a ^ b) ^ b => b` caught by Lakatosian counterexample!
      - Turn 1 (Repaired): Valid XOR self-inverse cancellation `(a ^ b) ^ b => a` + Lean 4.36.0 proof!
      - Turn 2: Valid OR idempotence collapse `a | a => a` + Lean 4.36.0 proof!
      - Turn 3: Phase 3 `ΔL` Post Monotone Clone `M` (`{AND, OR}`, `u1 <= u2`) + Lean 4.36.0 proofs!
      - Turns 4..8 (when `include_continuous=True`): Full continuous `SOLEngine` replay sequence
        (including Lakatosian Lighthouse & sleeping `spirit-spirit` refutations + Lean 4.36.0 proofs).
    """
    script: List[Dict[str, Any]] = [
        {
            "rule_id": "false_xor_cancel_attempt",
            "description": "Faulty first guess caught by Lakatosian boolean truth-cube check",
            "lhs_pattern": "(a ^ b) ^ b",
            "rhs_pattern": "b",
            "lean_proof_tactics": "intro a b c\ncases a <;> cases b <;> rfl",
        },
        {
            "rule_id": "xor_self_inverse_cancel",
            "description": "XOR self-inverse right cancellation (a ^ b) ^ b = a",
            "lhs_pattern": "(a ^ b) ^ b",
            "rhs_pattern": "a",
            "lean_proof_tactics": "intro a b c\ncases a <;> cases b <;> rfl",
        },
        {
            "rule_id": "or_idempotence_collapse",
            "description": "Boolean OR idempotence a | a = a eliminating duplicate fanout gates",
            "lhs_pattern": "a | a",
            "rhs_pattern": "a",
            "lean_proof_tactics": "intro a b c\ncases a <;> rfl",
        },
        {
            "clone_id": "post_monotone_m",
            "description": "Post Monotone Clone M ({AND, OR}) preserving componentwise order u1 <= u2",
            "allowed_ops": ["AND", "OR"],
            "relation_arity": 2,
            "preserved_tuples": [[False, False], [False, True], [True, True]],
            "lean_preservation_tactics": (
                "induction e with\n"
                "| varE v => exact h_vars v\n"
                "| andE e1 e2 ih1 ih2 =>\n"
                "  unfold relClone at ih1 ih2 ⊢\n"
                "  simp only [evalClone]\n"
                "  revert ih1 ih2\n"
                "  cases evalClone e1 env1 <;> cases evalClone e1 env2 <;>\n"
                "    cases evalClone e2 env1 <;> cases evalClone e2 env2 <;> decide\n"
                "| orE e1 e2 ih1 ih2 =>\n"
                "  unfold relClone at ih1 ih2 ⊢\n"
                "  simp only [evalClone]\n"
                "  revert ih1 ih2\n"
                "  cases evalClone e1 env1 <;> cases evalClone e1 env2 <;>\n"
                "    cases evalClone e2 env1 <;> cases evalClone e2 env2 <;> decide"
            ),
            "lean_bridge_tactics": (
                "intro h_eq\n"
                "have h_p := clone_preserves_rel e env1 env2 h_in\n"
                "rw [h_eq env1, h_eq env2, h_viol] at h_p\n"
                "contradiction"
            ),
        },
    ]
    if include_continuous:
        from sol_amb.demo_continuous_physics_loop import build_continuous_replay_script

        script.extend(build_continuous_replay_script())
    if include_waveguide:
        from sol_amb.demo_waveguide_pcc_loop import build_waveguide_replay_script

        script.extend(
            build_waveguide_replay_script(
                include_omega_deep_stack=True,
                include_multilane_scaling=True,
                include_simd_hcam=True,
                include_entangled_atomic=True,
                include_sharded_tx_gc=True,
                include_wavefront_tensor_pipeline=True,
                include_rebalance_reloc_sync=True,
                include_court_cal_synth_reshape=True,
                include_cadence_entangled_feedback_gov=True,
                include_arith_atomic_reloc_fault_rebalance=True,
                include_route_fault_topo_resonant_core_asm=True,
                include_pipeline_wavefront_burnin_release_finalization=True,
            )
        )
    return ScriptedReplayLLMBackend(script)


def print_session_report(report: AMBRSISessionReport, mode: str) -> None:
    print("=" * 96)
    print(f"SOL-AMB OPEN-ENDED GEMINI 4 + LEAN 4.36.0 CONJECTURE SYNTHESIS REPORT (mode={mode})")
    print("=" * 96)

    for idx, adm in enumerate(report.admissions, 1):
        kind_tag = "PHASE 3 ΔL GENESIS" if adm.is_genesis else "CHANNEL Ia SUPERCOMPILATION"
        score_str = f"{adm.utility_receipt.total_score:+.3f}" if adm.utility_receipt else "N/A"
        thresh_str = f"{adm.utility_receipt.threshold:.2f}" if adm.utility_receipt else "N/A"
        print(
            f"\n[{idx}] {kind_tag}: {adm.capsule_id}\n"
            f"    Models Used    : {list(adm.models_used)} (repair_rounds={adm.repair_rounds})\n"
            f"    Lean 4 Theorem : {adm.theorem_name}\n"
            f"    Axioms Used    : {list(adm.kernel_receipt.axioms_used)} (K_0={adm.kernel_receipt.approved})\n"
            f"    Court Score    : {score_str} (threshold={thresh_str}) -> PROMOTED={adm.promoted}\n"
            f"    Compiled Pass  : {adm.pass_id}"
        )
        print("    --- Certified Lean 4.36.0 Code ---")
        for ln in adm.lean_snippet.splitlines():
            print(f"      {ln}")

    print("\n" + "-" * 96)
    print(f"{'Case ID':<32} | {'Verdict':<7} | {'v0 RK4 Steps':>12} | {'Post-LLM RK4':>12} | {'Mechanism'}")
    print("-" * 96)
    for cid, t_before in report.per_case_before.items():
        t_after = report.per_case_after[cid]
        mech = ",".join(t_after.rewritten_by) if t_after.rewritten_by else t_after.pruned_or_quotiented_by
        print(
            f"{cid:<32} | {str(t_after.passed):<7} | {t_before.pde_rk4_steps:>12,d} | "
            f"{t_after.pde_rk4_steps:>12,d} | {mech}"
        )
    print("-" * 96)

    overall_ratio = report.v0_saturated_rk4_steps / max(1, report.post_llm_discovery_rk4_steps)
    valid_ratio = report.valid_circuits_rk4_before_llm / max(1, report.valid_circuits_rk4_after_llm)
    print(f"Raw Unaccelerated SOLEngine RK4 Steps : {report.raw_unaccelerated_rk4_steps:,d}")
    print(f"Saturated v0 Baseline RK4 Steps       : {report.v0_saturated_rk4_steps:,d}")
    print(f"Post-Gemini-4 Discovery RK4 Steps     : {report.post_llm_discovery_rk4_steps:,d} ({overall_ratio:.2f}x beyond v0!)")
    print(
        f"Valid Working Circuits RK4 Steps      : {report.valid_circuits_rk4_before_llm:,d} -> "
        f"{report.valid_circuits_rk4_after_llm:,d} ({valid_ratio:.2f}x supercompilation speedup)"
    )
    print(
        f"Unpruned Doomed Mutations RK4 Steps   : {report.doomed_mutations_rk4_before_llm:,d} -> "
        f"{report.doomed_mutations_rk4_after_llm:,d}"
    )
    print(
        f"Ontological Tension Ξ_t               : {report.xi_before_genesis:.2f} -> "
        f"{report.xi_after_genesis:.2f} (Ξ_crit = 2.00)"
    )
    print(f"100% Physical Verdict Equivalence     : {report.verdict_equivalence_100pct}")
    print("=" * 96)


def main() -> int:
    ap = argparse.ArgumentParser(description="Open-Ended Gemini 4 + Lean 4.36.0 Discovery Loop on SOL")
    ap.add_argument("--mode", choices=["live", "replay"], default="live")
    ap.add_argument("--max-repair-rounds", type=int, default=3)
    ap.add_argument("--rewrites", type=int, default=2)
    args = ap.parse_args()

    backend = SolLLMBackend(verbose=True) if args.mode == "live" else build_default_replay_backend()
    session = AMBRSISession(
        backend=backend,
        max_repair_rounds=args.max_repair_rounds,
        num_rewrite_discoveries=args.rewrites,
    )
    report = session.run()
    print_session_report(report, mode=args.mode)

    assert report.verdict_equivalence_100pct, "Soundness violation: verdict differed from raw SOLEngine!"
    assert report.valid_circuits_rk4_after_llm < report.valid_circuits_rk4_before_llm, (
        "Expected Channel Ia supercompilation to strictly reduce RK4 steps on valid working circuits!"
    )
    assert report.doomed_mutations_rk4_after_llm == 0, (
        "Expected Phase 3 ΔL Post-clone Genesis barrier to eliminate 100% of unpruned doomed RK4 steps!"
    )
    assert report.xi_before_genesis > 2.0 and report.xi_after_genesis < 2.0, (
        f"Expected Ξ_t collapse across Genesis, got {report.xi_before_genesis} -> {report.xi_after_genesis}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
