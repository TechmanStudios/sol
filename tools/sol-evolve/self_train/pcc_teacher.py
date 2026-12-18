#!/usr/bin/env python3
"""
Neuro-Symbolic Policy Teacher (`tools/sol-evolve/self_train/pcc_teacher.py`)
============================================================================
Replaces blind `random.Random` knob jitter with Gemini 4 (`Carbon` / `Neon`,
`effort="low"`) physics-guided policy optimization conditioned on baseline
`ScoreCard` diagnostics and `[LEAN-PCC]` SOL equation-of-state invariants.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .models import Policy, Proposal, ScoreCard

_HERE = Path(__file__).resolve()
_SOL_ROOT = _HERE.parents[3]
_SOL_AMB = _SOL_ROOT / "tools" / "sol-amb"
if str(_SOL_AMB) not in sys.path:
    sys.path.insert(0, str(_SOL_AMB))

from sol_amb.llm_synthesizer import SolLLMBackend

_PROPOSAL_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "damping": {"type": "number"},
        "c_press": {"type": "number"},
        "rationale": {"type": "string"},
    },
    "required": ["damping", "c_press", "rationale"],
}


class NeuroSymbolicTeacher:
    """Physics-guided Gemini 4 Self-Train Policy Teacher."""

    def __init__(
        self,
        knob_bounds: dict[str, tuple[float, float]],
        *,
        backend: Any = None,
        verbose: bool = True,
    ) -> None:
        self.knob_bounds = knob_bounds
        self.backend = backend or SolLLMBackend(verbose=verbose)

    def propose(
        self,
        baseline: Policy,
        generation: int,
        *,
        baseline_full: ScoreCard | None = None,
        baseline_anchor: ScoreCard | None = None,
    ) -> Proposal:
        d_lo, d_hi = self.knob_bounds.get("damping", (0.5, 2.0))
        c_lo, c_hi = self.knob_bounds.get("c_press", (0.05, 0.2))

        prompt = (
            f"Propose a strict Pareto-improving SOL Self-Train policy `policy-g{generation:03d}` within bounds:\n"
            f"- `damping` in `[{d_lo}, {d_hi}]` (current baseline: `{baseline.knobs.get('damping', 1.0)}`)\n"
            f"- `c_press` in `[{c_lo}, {c_hi}]` (current baseline: `{baseline.knobs.get('c_press', 0.1)}`)\n"
            f"- Current baseline scores: anchor=`{getattr(baseline_anchor, 'aggregate', 'N/A')}`, "
            f"full=`{getattr(baseline_full, 'aggregate', 'N/A')}`.\n\n"
            f"Exact `SOLEngine` Judge physics (`Judge` weights: stability=0.35, usefulness=0.30, reproducibility=0.30, novelty=0.15, -cost=0.20):\n"
            f"- Lowering `damping` toward `[0.50, 0.65]` increases `mass_retention = final_mass / injected_total`.\n"
            f"- Lowering `c_press` toward `[0.05, 0.07]` raises `1/c_press` into `[14.3, 20.0]` near `J_crit = 18.0` (`C135` Jeans phase wall), "
            f"simultaneously compressing `entropy_range` and `entropy_stdev` (maximizing `stability` + `reproducibility` + stellar `mass_retention`!).\n"
            f"Choose `(damping, c_press)` inside `[{d_lo}, {d_hi}] x [{c_lo}, {c_hi}]` maximizing anchor & full score."
        )

        payload, err, model_used = self.backend.complete_json_proposal(
            prompt=prompt,
            system="You are a neuro-symbolic SOL control-policy optimizer. Output valid JSON only.",
            schema=_PROPOSAL_SCHEMA,
            task="physics_morphism_search",
            slot="reasoning",
            temperature=0.15,
            reasoning_effort="high",
            max_tokens=16384,
        )
        if not isinstance(payload, dict):
            raise RuntimeError(f"NeuroSymbolicTeacher failed to parse proposal: {err}")

        cand_knobs = dict(baseline.knobs)
        for k, (lo, hi) in self.knob_bounds.items():
            if k in payload:
                val = max(float(lo), min(float(hi), float(payload[k])))
                cand_knobs[k] = round(val, 6)

        candidate = Policy(
            policy_id=f"policy-g{generation:03d}",
            generation=generation,
            knobs=cand_knobs,
        )
        rationale = f"[{model_used}] {str(payload.get('rationale', '')).strip()[:280]}"
        return Proposal(
            proposal_id=f"proposal-g{generation:03d}",
            parent_policy_id=baseline.policy_id,
            candidate=candidate,
            rationale=rationale,
            pcc_metadata={"teacher_model": model_used},
        )
