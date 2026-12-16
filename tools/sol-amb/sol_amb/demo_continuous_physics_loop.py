#!/usr/bin/env python3
"""
Demo CLI: Continuous `SOLEngine` Manifold Physics Conjecture & Lean 4.36.0 Proof Loop
(`tools/sol-amb/sol_amb/demo_continuous_physics_loop.py`)
=====================================================================================
Runs end-to-end continuous `SOLEngine` theorem synthesis, Lakatosian 140-node / 845-edge
counterexample falsification, `Lean 4.36.0` (`LeanKernelRanger`) proof verification,
`AMBPromotionCourt` adjudication, and physical manifold benchmark validation:
  - `--mode live`  : Calls live Gemini 4 (`gemini-4-carbon` / `gemini-4-neon`).
  - `--mode replay`: Uses deterministic replay exercising Lakatosian `SOLEngine` boundary
                     refutations (Lighthouse `c_press > 0` drift & sleeping `spirit-spirit`
                     flux wakeup) followed by live `Lean 4.36.0` kernel verification.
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

from sol_amb.continuous_inventor import AMBContinuousRSISession
from sol_amb.llm_synthesizer import ScriptedReplayLLMBackend, SolLLMBackend


def build_continuous_replay_script() -> List[Dict[str, Any]]:
    """
    Deterministic replay sequence exercising:
      1. Isobaric Round 1: Flawed `requires_zero_c_press=False` refuted by live `SOLEngine`
         Lighthouse phase-gating probe -> Round 2: Repaired + Core Lean 4.36.0 proof!
      2. Causal Light-Cone Round 1: Core Lean 4.36.0 induction over shortest-path hops!
      3. Phase 3 Cone Genesis Round 1: Flawed `include_sleeping_spirit_bucket=False` refuted
         by live `SOLEngine` sleeping `spirit-spirit` edge probe -> Round 2: Repaired 3-bucket
         `ConeBox` + Core Lean 4.36.0 monotone domination proof!
    """
    iso_tactics = "\n".join(
        [
            "induction N with",
            "| zero => simp [iterIso, powIso]",
            "| succ n ih =>",
            "  simp only [iterIso, stepIso, powIso]",
            "  rw [ih, Int.mul_assoc]",
        ]
    )
    lc_tactics = "\n".join(
        [
            "intro N",
            "induction N with",
            "| zero =>",
            "  intro v h_lt",
            "  exact h_seed v h_lt",
            "| succ n ih =>",
            "  intro v h_lt",
            "  simp only [iterRho]",
            "  apply h_loc",
            "  · apply ih v",
            "    omega",
            "  · intro u h_adj",
            "    have h_lip_uv := h_lip u v h_adj",
            "    apply ih u",
            "    omega",
        ]
    )
    lc_bridge = "\n".join(
        [
            "intro h_ge",
            "have hz := lightcone_zero adj dist stepFn rho0 h_seed h_lip h_loc N targetNode h_outside",
            "rw [hz] at h_ge",
            "omega",
        ]
    )
    cone_tactics = "\n".join(
        [
            "intro N",
            "induction N with",
            "| zero => exact h_init",
            "| succ n ih =>",
            "  simp only [iterCone]",
            "  have h1 := h_mono n (iterCone stepOp n u0) (realTraj n) ih",
            "  have h2 := h_step n",
            "  exact ⟨Nat.le_trans h2.1 h1.1, Nat.le_trans h2.2.1 h1.2.1, Nat.le_trans h2.2.2 h1.2.2⟩",
        ]
    )
    cone_bridge = "\n".join(
        [
            "intro h_ge",
            "have h_dom := cone_enclosure stepOp realTraj u0 h_mono h_init h_step N",
            "have h_m := h_dom.1",
            "omega",
        ]
    )

    return [
        # 1a. Flawed Isobaric Proposal (forgets c_press == 0 guard -> caught by Lakatos SOLEngine probe!)
        {
            "law_id": "isobaric_naive",
            "description": "Naive exponential decay ignoring pressure coupling",
            "law_family": "isobaric_exponential_fast_forward",
            "requires_zero_c_press": False,
            "requires_zero_initial_flux": True,
            "max_hops_per_step": 1,
            "include_sleeping_spirit_bucket": True,
            "use_stellar_damping_floor": True,
            "lean_proof_tactics": iso_tactics,
            "lean_bridge_tactics": "",
        },
        # 1b. Repaired Isobaric Proposal
        {
            "law_id": "isobaric_semigroup",
            "description": "Exact N-step exponential fast-forward on c_press=0, zero-flux SOLEngine manifold",
            "law_family": "isobaric_exponential_fast_forward",
            "requires_zero_c_press": True,
            "requires_zero_initial_flux": True,
            "max_hops_per_step": 1,
            "include_sleeping_spirit_bucket": True,
            "use_stellar_damping_floor": True,
            "lean_proof_tactics": iso_tactics,
            "lean_bridge_tactics": "",
        },
        # 2. Causal Light-Cone Proposal
        {
            "law_id": "graph_geodesic_lightcone",
            "description": "Finite-speed 1-hop graph-geodesic light-cone barrier on zero-flux SOLEngine manifold",
            "law_family": "causal_lightcone_barrier",
            "requires_zero_c_press": False,
            "requires_zero_initial_flux": True,
            "max_hops_per_step": 1,
            "include_sleeping_spirit_bucket": True,
            "use_stellar_damping_floor": True,
            "lean_proof_tactics": lc_tactics,
            "lean_bridge_tactics": lc_bridge,
        },
        # 3a. Flawed Phase 3 Cone Genesis (omits sleeping spirit-spirit bucket -> caught by SOLEngine probe!)
        {
            "law_id": "awake_only_cone",
            "description": "Flawed 2-bucket cone omitting sleeping spirit-spirit frozen flux",
            "law_family": "contractive_mass_flux_enclosure",
            "requires_zero_c_press": False,
            "requires_zero_initial_flux": False,
            "max_hops_per_step": 1,
            "include_sleeping_spirit_bucket": False,
            "use_stellar_damping_floor": True,
            "lean_proof_tactics": cone_tactics,
            "lean_bridge_tactics": cone_bridge,
        },
        # 3b. Repaired Phase 3 3-Bucket Cone Genesis
        {
            "law_id": "perron_frobenius_3bucket_cone",
            "description": "Phase 3 ΔL 3-bucket Mass + Awake/Sleeping-Spirit Flux Perron-Frobenius cone barrier",
            "law_family": "contractive_mass_flux_enclosure",
            "requires_zero_c_press": False,
            "requires_zero_initial_flux": False,
            "max_hops_per_step": 1,
            "include_sleeping_spirit_bucket": True,
            "use_stellar_damping_floor": True,
            "lean_proof_tactics": cone_tactics,
            "lean_bridge_tactics": cone_bridge,
        },
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Continuous SOLEngine AMB Conjecture & Proof Loop")
    parser.add_argument(
        "--mode",
        choices=("live", "replay"),
        default="replay",
        help="Use 'live' for Gemini 4 (Carbon/Neon) API calls or 'replay' for deterministic Lakatos+Lean4 test.",
    )
    parser.add_argument(
        "--persist",
        type=str,
        default="",
        help="Optional JSON ledger path to persist and hydrate promoted continuous theorems.",
    )
    args = parser.parse_args()

    if args.mode == "live":
        backend = SolLLMBackend()
    else:
        backend = ScriptedReplayLLMBackend(
            build_continuous_replay_script(), model_label="gemini-4-carbon (replay)"
        )

    ledger_path = Path(args.persist) if args.persist else None
    session = AMBContinuousRSISession(
        backend=backend,
        max_repair_rounds=3,
        persist_ledger_path=ledger_path,
        enable_persistence=bool(args.persist),
    )
    report = session.run()

    print("=" * 88)
    print(f"SOL-AMB CONTINUOUS `SOLEngine` MANIFOLD DISCOVERY LOOP (mode={args.mode})")
    print("=" * 88)
    print(f"Hydrated from disk         : {report.hydrated_from_disk} ({report.hydrated_pass_ids})")
    print(f"Raw `SOLEngine` steps      : {report.raw_engine_steps:,}")
    print(f"Post-AMB `SOLEngine` steps : {report.post_amb_engine_steps:,}")
    step_ratio = report.raw_engine_steps / max(1, report.post_amb_engine_steps)
    op_ratio = report.raw_work_ops / max(1, report.post_amb_work_ops)
    print(f"Step Reduction Factor      : {step_ratio:.2f}x ({report.raw_work_ops:,} -> {report.post_amb_work_ops:,} ops = {op_ratio:.2f}x)")
    print(f"Ontological Tension Ξ_t    : {report.xi_before_genesis:.2f} -> {report.xi_after_genesis:.2f} (Ξ_crit = 2.00)")
    print(f"100% Verdict Equivalence   : {report.verdict_equivalence_100pct}")
    print(f"Max Continuous Metric Err  : {report.max_metric_abs_error:.3e}")
    print("-" * 88)

    for adm in report.admissions:
        score_str = f"{adm.utility_receipt.total_score:+.4f}" if adm.utility_receipt else "N/A"
        tag = "Phase-3 ΔL Genesis" if adm.is_genesis else "Phase-1 Channel"
        print(
            f"[{'PROMOTED' if adm.promoted else 'REJECTED'}] {adm.capsule_id} ({tag})\n"
            f"  Theorem : {adm.theorem_name} (Lean {adm.kernel_receipt.lean_version}, axioms={list(adm.kernel_receipt.axioms_used)})\n"
            f"  Pass ID : {adm.pass_id} | Score={score_str} | Rounds={adm.repair_rounds} | Models={list(adm.models_used)}"
        )

    print("-" * 88)
    for qid, t_raw in report.per_query_raw.items():
        t_amb = report.per_query_after[qid]
        print(
            f"  {qid:40s} | verdict={str(t_raw.passed):5s}->{str(t_amb.passed):5s} | "
            f"steps={t_raw.continuous_engine_steps:3d}->{t_amb.continuous_engine_steps:3d} | "
            f"ops={t_raw.total_work_ops:7,d}->{t_amb.total_work_ops:5,d} | via {t_amb.accelerated_by}"
        )
    print("=" * 88)

    if not report.verdict_equivalence_100pct or report.max_metric_abs_error > 1e-9:
        return 1
    if report.post_amb_engine_steps >= report.raw_engine_steps:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
