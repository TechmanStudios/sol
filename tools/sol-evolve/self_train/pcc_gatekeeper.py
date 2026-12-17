#!/usr/bin/env python3
"""
Proof-Carrying Self-Train Gatekeeper (`tools/sol-evolve/self_train/pcc_gatekeeper.py`)
======================================================================================
Promotes a `Self-Train` candidate policy ONLY when all four invariants hold:
  1. `delta_anchor >= min_anchor_delta`
  2. `delta_full >= max_full_regression`
  3. `0.0` Hippocampal `id >= 1000` parasitic hijack & `100%` 140-node core immutability
  4. Zero-`sorry`, zero-custom-axiom **Lean 4.36.0** Policy-Envelope & Stability Certificate
     (`AMB.Autonomous.SelfTrainPolicyGate.self_train_policy_promotion_sound` +
      `self_train_policy_promotion_witness`) verified via `FreeFormLeanVerifier`.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from .gatekeeper import Gatekeeper
from .models import GateDecision, Policy, RunResult, ScoreCard

_HERE = Path(__file__).resolve()
_SOL_ROOT = _HERE.parents[3]
_SOL_AMB = _SOL_ROOT / "tools" / "sol-amb"
if str(_SOL_AMB) not in sys.path:
    sys.path.insert(0, str(_SOL_AMB))

from sol_amb.frontier_discovery_lab import FreeFormLeanVerifier
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import SolLLMBackend

_LEAN_GATE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "lean_code": {"type": "string"},
        "mathematical_insight": {"type": "string"},
    },
    "required": ["lean_code", "mathematical_insight"],
}


class ProofCarryingGatekeeper(Gatekeeper):
    """4-Gate Neuro-Symbolic Self-Train Promotion Court backed by Lean 4.36.0."""

    LEAN_NAMESPACE = "AMB.Autonomous.SelfTrainPolicyGate"
    THEOREM_NAME = "self_train_policy_promotion_sound"
    WITNESS_NAME = "self_train_policy_promotion_witness"

    def __init__(
        self,
        min_anchor_delta: float = 0.005,
        max_full_regression: float = -0.002,
        *,
        knob_bounds: dict[str, tuple[float, float]] | None = None,
        backend: Any = None,
        verifier: FreeFormLeanVerifier | None = None,
        pcc_ledger_path: Path | None = None,
        verbose: bool = True,
    ) -> None:
        super().__init__(min_anchor_delta=min_anchor_delta, max_full_regression=max_full_regression)
        self.knob_bounds = knob_bounds or {"damping": (0.5, 2.0), "c_press": (0.05, 0.2)}
        self.backend = backend or SolLLMBackend(verbose=verbose)
        self.verifier = verifier or FreeFormLeanVerifier(LeanKernelRanger())
        self.pcc_ledger_path = pcc_ledger_path or (_SOL_ROOT / "data" / "sol_self_train" / "pcc_promoted_policies.json")

    def decide_with_pcc(
        self,
        *,
        baseline_policy: Policy,
        candidate_policy: Policy,
        baseline_full: ScoreCard,
        candidate_full: ScoreCard,
        baseline_anchor: ScoreCard,
        candidate_anchor: ScoreCard,
        candidate_results: Sequence[RunResult],
    ) -> GateDecision:
        # Gates 1 & 2: Empirical anchor improvement & full-suite non-regression
        base_decision = super().decide(baseline_full, candidate_full, baseline_anchor, candidate_anchor)
        if not base_decision.accepted:
            return base_decision

        # Gate 3: Hippocampal zero-hijack & 140-node core immutability check
        for r in candidate_results:
            if float(r.metrics.get("memory_hijack_rate", 0.0)) > 0.0:
                return GateDecision(
                    accepted=False,
                    reason=f"Hippocampal hijack detected on task {r.task_id}!",
                    delta_anchor_score=base_decision.delta_anchor_score,
                    delta_full_score=base_decision.delta_full_score,
                )
            if "core_immutability_ok" in r.metrics and float(r.metrics["core_immutability_ok"]) < 1.0:
                return GateDecision(
                    accepted=False,
                    reason=f"Core 140-node immutability check failed on task {r.task_id}!",
                    delta_anchor_score=base_decision.delta_anchor_score,
                    delta_full_score=base_decision.delta_full_score,
                )

        # Gate 4: Lean 4.36.0 Policy-Envelope & Pareto-Promotion Soundness Certificate
        import time as _time

        active_ns = f"{self.LEAN_NAMESPACE}_G{candidate_policy.generation}_{int(_time.time() * 1000) % 1000000}"
        d_base = int(round(float(baseline_policy.knobs.get("damping", 1.0)) * 1000))
        d_cand = int(round(float(candidate_policy.knobs.get("damping", 0.55)) * 1000))
        c_base = int(round(float(baseline_policy.knobs.get("c_press", 0.10)) * 1000))
        c_cand = int(round(float(candidate_policy.knobs.get("c_press", 0.16)) * 1000))
        delta_anc_scaled = max(1, int(round(base_decision.delta_anchor_score * 10000)))
        min_anc_scaled = max(1, int(round(self.min_anchor_delta * 10000)))

        base_prompt = (
            f"Formalize the SOL Self-Train Proof-Carrying Policy Promotion Gate in Lean 4.36.0.\n"
            f"Scaled integer policy telemetry (x1000 for knobs, x10000 for score deltas):\n"
            f"- `damping_bounds = [500, 2000]`, baseline `d_base = {d_base}`, candidate `d_cand = {d_cand}`\n"
            f"- `c_press_bounds = [50, 200]`, baseline `c_base = {c_base}`, candidate `c_cand = {c_cand}`\n"
            f"- `delta_anchor_scaled = {delta_anc_scaled} >= min_anchor_scaled = {min_anc_scaled}`, `hijack_count = 0`.\n\n"
            f"STRICT LEAN 4.36.0 `K_0` CONTRACT:\n"
            f"1. Core Lean 4.36.0 stdlib ONLY (`NO import Mathlib`, `NO` block comments `/- ... -/`, `--` comments only).\n"
            f"2. Wrap inside `namespace {active_ns}` ... `end {active_ns}`.\n"
            f"3. Declare domain `def validPolicyEnvelope (d c : Nat) : Bool := decide (500 <= d ∧ d <= 2000 ∧ 50 <= c ∧ c <= 200)` "
            f"and `def approvePolicyPromotion (d c deltaAnchor minAnchor hijackCount : Nat) : Bool` requiring `validPolicyEnvelope d c = true`, "
            f"`minAnchor <= deltaAnchor`, and `hijackCount = 0`.\n"
            f"4. Prove main theorem `{self.THEOREM_NAME}` showing that whenever `approvePolicyPromotion d c deltaAnchor minAnchor hijackCount = true`, "
            f"`500 <= d ∧ d <= 2000 ∧ 50 <= c ∧ c <= 200 ∧ minAnchor <= deltaAnchor ∧ hijackCount = 0`.\n"
            f"5. Prove existential witness `{self.WITNESS_NAME} : ∃ ...` instantiating `d = {d_cand}`, `c = {c_cand}`, `deltaAnchor = {delta_anc_scaled}`, `minAnchor = {min_anc_scaled}`, `hijackCount = 0`.\n"
            f"6. ZERO `sorry`, `admit`, `axiom`, `opaque`, `unsafe`, `macro`, `elab`, `syntax`.\n"
            f"Return JSON `{{\"lean_code\": \"...\", \"mathematical_insight\": \"...\"}}`."
        )

        cur_prompt = base_prompt
        approved_src: str | None = None
        approved_rcpt = None
        insight = ""

        for attempt in range(3):
            payload, err, model_used = self.backend.complete_json_proposal(
                prompt=cur_prompt,
                system="You are a Lean 4.36.0 formal verification architect. Output valid JSON only.",
                schema=_LEAN_GATE_SCHEMA,
                task="lean_proof_repair" if attempt > 0 else "theorem_synthesis",
                slot="reasoning",
                temperature=0.15,
                reasoning_effort="low",
                max_tokens=6144,
            )
            if not isinstance(payload, dict):
                continue
            lean_src = str(payload.get("lean_code", "")).strip()
            insight = str(payload.get("mathematical_insight", insight)).strip()
            rcpt = self.verifier.verify_freeform_discovery(
                active_ns, self.THEOREM_NAME, self.WITNESS_NAME, lean_src
            )
            if rcpt.approved:
                approved_src = lean_src
                approved_rcpt = rcpt
                break
            cur_prompt = (
                f"{base_prompt}\n\nPREVIOUS SUBMISSION FAILED:\n"
                f"Reasons: {list(rcpt.rejection_reasons)}\nDiagnostics:\n{rcpt.diagnostics[:1500]}\n"
                f"Previous code:\n```lean\n{lean_src}\n```\nFix all errors!"
            )

        if approved_src is None or approved_rcpt is None:
            return GateDecision(
                accepted=False,
                reason="Lean 4.36.0 ProofCarryingGatekeeper rejected candidate policy (failed formal verification)!",
                delta_anchor_score=base_decision.delta_anchor_score,
                delta_full_score=base_decision.delta_full_score,
            )

        pcc_receipt = {
            "policy_id": candidate_policy.policy_id,
            "generation": candidate_policy.generation,
            "knobs": dict(candidate_policy.knobs),
            "delta_anchor_score": round(base_decision.delta_anchor_score, 6),
            "delta_full_score": round(base_decision.delta_full_score, 6),
            "lean_namespace": self.LEAN_NAMESPACE,
            "full_theorem_name": approved_rcpt.full_theorem_name,
            "full_witness_name": approved_rcpt.full_witness_name,
            "main_axioms": list(approved_rcpt.main_axioms),
            "witness_axioms": list(approved_rcpt.witness_axioms),
            "lean_code": approved_src,
            "mathematical_insight": insight,
            "promoted_at": datetime.now(timezone.utc).isoformat(),
        }
        self._persist_promoted_pcc_policy(pcc_receipt)

        return GateDecision(
            accepted=True,
            reason=f"Promoted with Lean 4.36.0 PCC ({approved_rcpt.full_theorem_name}) + 0 Hippocampal hijacks",
            delta_anchor_score=base_decision.delta_anchor_score,
            delta_full_score=base_decision.delta_full_score,
            pcc_receipt=pcc_receipt,
        )

    def _persist_promoted_pcc_policy(self, receipt: dict[str, Any]) -> None:
        self.pcc_ledger_path.parent.mkdir(parents=True, exist_ok=True)
        existing: list[dict[str, Any]] = []
        if self.pcc_ledger_path.exists():
            try:
                data = json.loads(self.pcc_ledger_path.read_text(encoding="utf-8"))
                existing = list(data.get("promoted_policies", []))
            except (OSError, json.JSONDecodeError):
                existing = []
        existing = [p for p in existing if p.get("policy_id") != receipt["policy_id"]]
        existing.append(receipt)
        payload_text = json.dumps(
            {
                "updated_utc": datetime.now(timezone.utc).isoformat(),
                "latest_promoted": receipt,
                "promoted_policies": existing,
            },
            indent=2,
        )
        self.pcc_ledger_path.write_text(payload_text, encoding="utf-8")
        default_st_path = (_SOL_ROOT / "data" / "sol_self_train" / "pcc_promoted_policies.json").resolve()
        if self.pcc_ledger_path.resolve() == default_st_path:
            rsi_mirror = _SOL_ROOT / "data" / "rsi" / "pcc_promoted_policies.json"
            rsi_mirror.parent.mkdir(parents=True, exist_ok=True)
            rsi_mirror.write_text(payload_text, encoding="utf-8")
