#!/usr/bin/env python3
"""
Offline Unit & End-to-End Integration Suite (`test_autonomous_neuro_symbolic_rsi.py`)
=====================================================================================
Verifies with `0` live LLM API calls (using real `SOLEngine` RK4 + real `Lean 4.36.0`
`FreeFormLeanVerifier` + isolated `tmp_path` sandboxes):
  1. `sol-cortex` `scan_unproved_ledger_claims` detects `C83` and `C110` while
     excluding already-formalized/superseded claims (`C3`, `C15`, `C92`, `C135`–`C146`).
  2. `C83` Heartbeat Knockout & `C110` Cluster-Spray RK4 physics evaluators pass offline.
  3. `ProofCarryingGatekeeper` rejects Hippocampal hijacks / invalid proofs and promotes
     Lean-4.36.0-certified Self-Train policies.
  4. Full 7-stage `PipelineRunner(PipelineConfig(neuro_symbolic=True, ...))` executes
     end-to-end and dynamically compiles `C147`–`C149` idempotently into `LEDGER.md`.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

_TESTS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _TESTS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORTEX = _SOL_ROOT / "tools" / "sol-cortex"
_SOL_EVOLVE = _SOL_ROOT / "tools" / "sol-evolve"
_SOL_ORCH = _SOL_ROOT / "tools" / "sol-orchestrator"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORTEX, _SOL_EVOLVE, _SOL_ORCH, _SOL_RSI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from gap_detector import scan_unproved_ledger_claims
from orchestrator import PipelineConfig, PipelineRunner
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from self_train.models import Policy, RunResult, ScoreCard
from self_train.pcc_gatekeeper import ProofCarryingGatekeeper
from sol_amb.autonomous_pcc_synthesizer import (
    evaluate_c83_heartbeat_knockout_candidate,
    evaluate_c110_cluster_spray_candidate,
)


class DeterministicOfflineNeuroSymbolicBackend:
    """Offline mock backend (`0` network calls) returning clean proposals verified against real Lean 4.36.0."""

    def complete_json_proposal(
        self,
        prompt: str,
        system: str = "",
        schema: Optional[Dict[str, Any]] = None,
        task: str = "theorem_synthesis",
        slot: str = "reasoning",
        temperature: Optional[float] = 0.15,
        reasoning_effort: Optional[str] = "low",
        max_tokens: Optional[int] = 2048,
    ) -> Tuple[Optional[Dict[str, Any]], str, str]:
        props = (schema or {}).get("properties", {})
        if "probes" in props:
            return (
                {
                    "probes": [
                        {"name": "p1", "amp_scale": 0.95, "damping": 5.0, "c_press": 0.10},
                        {"name": "p2", "amp_scale": 1.05, "damping": 6.0, "c_press": 0.10},
                        {"name": "p3", "amp_scale": 1.00, "damping": 7.0, "c_press": 0.095},
                    ]
                },
                "{}",
                "offline-mock-neon",
            )
        if "omega_knockout" in props:
            return (
                {
                    "omega_knockout": 0.0,
                    "omega_nominal": 0.8,
                    "probe_rho": 55.0,
                    "rk4_steps": 65,
                    "physical_rationale": "omega=0 freezes cos(0)=1>=0.2",
                },
                "{}",
                "offline-mock-carbon",
            )
        if "k_stars" in props:
            return (
                {
                    "k_stars": 5,
                    "total_energy": 300.0,
                    "rk4_steps": 95,
                    "physical_rationale": "5x60 ignites 5 0.18x-damped stars simultaneously",
                },
                "{}",
                "offline-mock-carbon",
            )
        if "damping" in props and "c_press" in props:
            return (
                {
                    "damping": 0.52,
                    "c_press": 0.055,
                    "rationale": "Lower damping + Jeans-containment c_press~0.055 maximizes stability, reproducibility & mass_retention",
                },
                "{}",
                "offline-mock-carbon",
            )
        import re as _re

        m_ns = _re.search(r"namespace\s+(AMB\.Autonomous\.[A-Za-z0-9_]+)", prompt)
        ns_use = m_ns.group(1) if m_ns else ""
        if "AMB.Autonomous.HeartbeatPhaseKnockout" in prompt:
            ns = ns_use or "AMB.Autonomous.HeartbeatPhaseKnockout"
            lean_code = "\n".join(
                [
                    f"namespace {ns}",
                    "def isDeepActive (phaseScaled : Nat) : Bool := decide (phaseScaled < 20)",
                    "def spiritTransportInflow (phaseScaled flux : Nat) : Nat := if isDeepActive phaseScaled then flux else 0",
                    "theorem heartbeat_knockout_phase_sink_sound (phaseScaled flux : Nat) (h : 20 <= phaseScaled) :",
                    "    spiritTransportInflow phaseScaled flux = 0 := by",
                    "  unfold spiritTransportInflow isDeepActive",
                    "  have hnot : ¬ (phaseScaled < 20) := by omega",
                    "  simp [hnot]",
                    "theorem heartbeat_knockout_phase_sink_witness :",
                    "    ∃ (phaseScaled flux : Nat), spiritTransportInflow 100 flux = 0 ∧ spiritTransportInflow phaseScaled flux > 0 := by",
                    "  exact ⟨0, 10, by decide⟩",
                    f"end {ns}",
                ]
            )
            return {"lean_code": lean_code, "mathematical_insight": "Heartbeat knockout isolates spirit inflow."}, "{}", "offline-mock-carbon"
        if "AMB.Autonomous.ClusterSprayRetention" in prompt:
            ns = ns_use or "AMB.Autonomous.ClusterSprayRetention"
            lean_code = "\n".join(
                [
                    f"namespace {ns}",
                    "def singleHubRetained (totalE hubBleed : Nat) : Nat := totalE - hubBleed",
                    "def clusterSprayRetained (k eStar starBleed : Nat) : Nat := k * eStar - k * starBleed",
                    "theorem cluster_spray_mass_retention_sound (k eStar starBleed hubBleed : Nat)",
                    "    (h1 : k * starBleed < hubBleed) (h2 : hubBleed <= k * eStar) :",
                    "    singleHubRetained (k * eStar) hubBleed < clusterSprayRetained k eStar starBleed := by",
                    "  unfold singleHubRetained clusterSprayRetained",
                    "  omega",
                    "theorem cluster_spray_mass_retention_witness :",
                    "    ∃ (k eStar starBleed hubBleed : Nat), k = 5 ∧ singleHubRetained (k * eStar) hubBleed < clusterSprayRetained k eStar starBleed := by",
                    "  exact ⟨5, 60, 20, 140, rfl, by decide⟩",
                    f"end {ns}",
                ]
            )
            return {"lean_code": lean_code, "mathematical_insight": "5-star cluster spray reduces non-stellar bleed."}, "{}", "offline-mock-carbon"
        if "AMB.Autonomous.SelfTrainPolicyGate" in prompt:
            ns = ns_use or "AMB.Autonomous.SelfTrainPolicyGate"
            lean_code = "\n".join(
                [
                    f"namespace {ns}",
                    "def validPolicyEnvelope (d c : Nat) : Bool := decide (500 <= d ∧ d <= 2000 ∧ 50 <= c ∧ c <= 200)",
                    "def approvePolicyPromotion (d c deltaAnchor minAnchor hijackCount : Nat) : Bool :=",
                    "  validPolicyEnvelope d c && decide (minAnchor <= deltaAnchor ∧ hijackCount = 0)",
                    "theorem self_train_policy_promotion_sound (d c deltaAnchor minAnchor hijackCount : Nat)",
                    "    (h : approvePolicyPromotion d c deltaAnchor minAnchor hijackCount = true) :",
                    "    500 <= d ∧ d <= 2000 ∧ 50 <= c ∧ c <= 200 ∧ minAnchor <= deltaAnchor ∧ hijackCount = 0 := by",
                    "  unfold approvePolicyPromotion validPolicyEnvelope at h",
                    "  simp [Bool.and_eq_true, decide_eq_true_eq] at h",
                    "  omega",
                    "theorem self_train_policy_promotion_witness :",
                    "    ∃ (d c deltaAnchor minAnchor hijackCount : Nat), approvePolicyPromotion d c deltaAnchor minAnchor hijackCount = true := by",
                    "  exact ⟨520, 55, 450, 50, 0, by decide⟩",
                    f"end {ns}",
                ]
            )
            return {"lean_code": lean_code, "mathematical_insight": "Policy gate sound."}, "{}", "offline-mock-carbon"
        raise RuntimeError(f"Unexpected offline mock prompt: {prompt[:160]}")


def test_cortex_scans_unproved_ledger_claims_and_skips_formalized(tmp_path: Path) -> None:
    # Test against a baseline v0.54.0 LEDGER/amb_neuro_symbolic fixture (C135..C146 only)
    src_packets = _SOL_ROOT / "solKnowledge" / "proof_packets"
    l_copy = tmp_path / "LEDGER.md"
    a_copy = tmp_path / "amb_neuro_symbolic.md"

    l_lines = [
        ln
        for ln in (src_packets / "LEDGER.md").read_text(encoding="utf-8").splitlines()
        if not ln.strip().startswith(("| C147 |", "| C148 |", "| C149 |"))
    ]
    a_lines = [
        ln
        for ln in (src_packets / "domains" / "amb_neuro_symbolic.md").read_text(encoding="utf-8").splitlines()
        if not ln.strip().startswith(("| C147 |", "| C148 |", "| C149 |"))
    ]
    l_copy.write_text("\n".join(l_lines) + "\n", encoding="utf-8")
    a_copy.write_text("\n".join(a_lines) + "\n", encoding="utf-8")

    gaps = scan_unproved_ledger_claims(ledger_path=l_copy, amb_packet_path=a_copy)
    ids = [g.claim_id for g in gaps]
    assert ids[0] == "C83"
    assert ids[1] == "C110"
    for already_covered in ("C3", "C15", "C30", "C92", "C105", "C113", "C115", "C130", "C131", "C135", "C146"):
        assert already_covered not in ids


def test_autonomous_c83_and_c110_physics_evaluators_offline() -> None:
    ev83 = evaluate_c83_heartbeat_knockout_candidate(
        {"omega_knockout": 0.0, "omega_nominal": 0.8, "probe_rho": 55.0, "rk4_steps": 65}
    )
    assert ev83["passed"] is True
    assert ev83["ko_exact_zero_spirit_inflow"] == "4/4"

    ev110 = evaluate_c110_cluster_spray_candidate(
        {"k_stars": 5, "total_energy": 300.0, "rk4_steps": 95}
    )
    assert ev110["passed"] is True
    assert ev110["d5_retention_gain_ratio"] >= 1.20


def test_proof_carrying_gatekeeper_hijack_rejection_and_lean_promotion(tmp_path: Path) -> None:
    mock_backend = DeterministicOfflineNeuroSymbolicBackend()
    gk = ProofCarryingGatekeeper(
        min_anchor_delta=0.005,
        max_full_regression=-0.002,
        backend=mock_backend,
        pcc_ledger_path=tmp_path / "pcc_promoted_policies.json",
    )
    base_pol = Policy(policy_id="policy-g000", generation=0, knobs={"damping": 1.0, "c_press": 0.10})
    cand_pol = Policy(policy_id="policy-g001", generation=1, knobs={"damping": 0.55, "c_press": 0.16})
    s_base = ScoreCard(policy_id="policy-g000", aggregate=0.10, per_task={"t1": 0.10})
    s_cand = ScoreCard(policy_id="policy-g001", aggregate=0.45, per_task={"t1": 0.45})

    # 1. Must reject if memory_hijack_rate > 0
    hijacked_run = [RunResult(policy_id="policy-g001", task_id="t1", metrics={"memory_hijack_rate": 1.0, "core_immutability_ok": 1.0}, elapsed_sec=0.1)]
    dec_bad = gk.decide_with_pcc(
        baseline_policy=base_pol,
        candidate_policy=cand_pol,
        baseline_full=s_base,
        candidate_full=s_cand,
        baseline_anchor=s_base,
        candidate_anchor=s_cand,
        candidate_results=hijacked_run,
    )
    assert dec_bad.accepted is False
    assert "hijack" in dec_bad.reason.lower()

    # 2. Must promote with real Lean 4.36.0 kernel verification when clean
    clean_run = [RunResult(policy_id="policy-g001", task_id="t1", metrics={"memory_hijack_rate": 0.0, "core_immutability_ok": 1.0}, elapsed_sec=0.1)]
    dec_ok = gk.decide_with_pcc(
        baseline_policy=base_pol,
        candidate_policy=cand_pol,
        baseline_full=s_base,
        candidate_full=s_cand,
        baseline_anchor=s_base,
        candidate_anchor=s_cand,
        candidate_results=clean_run,
    )
    assert dec_ok.accepted is True
    assert dec_ok.pcc_receipt is not None
    assert dec_ok.pcc_receipt["full_theorem_name"].endswith(".self_train_policy_promotion_sound")


def test_end_to_end_neuro_symbolic_orchestrator_and_dynamic_ledger_sandbox(tmp_path: Path) -> None:
    mock_backend = DeterministicOfflineNeuroSymbolicBackend()
    cfg = PipelineConfig(
        neuro_symbolic=True,
        cortex_max_protocols=2,
        self_train_generations=1,
        llm_backend=mock_backend,
        sandbox_dir=tmp_path,
        verbose=False,
    )
    runner = PipelineRunner(cfg)
    summary = runner.run()
    assert summary["pipeline_verdict"] == "PASS"
    assert summary["core_immutability"] == "PASS"
    assert "amb" in summary["stages"]
    assert summary["stages"]["amb"]["status"] == "passed"
    assert summary["stages"]["evolve"]["output"]["promoted_with_lean_pcc"] is True

    # Copy proof_packets into tmp_path and verify dynamic compilation of C147..C149 + Pass-2 idempotency
    src_packets = _SOL_ROOT / "solKnowledge" / "proof_packets"
    dst_packets = tmp_path / "proof_packets"
    (dst_packets / "domains").mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_packets / "LEDGER.md", dst_packets / "LEDGER.md")
    for md in (src_packets / "domains").glob("*.md"):
        shutil.copy2(md, dst_packets / "domains" / md.name)

    # Copy existing rsi JSONs into sandbox rsi dir alongside amb_autonomous_discoveries.json
    for fn in ("amb_frontier_discoveries.json", "amb_manifold_morphisms.json", "amb_hippocampal_dreams.json"):
        src_f = _SOL_ROOT / "data" / "rsi" / fn
        if src_f.exists():
            shutil.copy2(src_f, tmp_path / "rsi" / fn)

    res1 = compile_neuro_symbolic_ledger(
        packets_dir=dst_packets,
        rsi_dir=tmp_path / "rsi",
        self_train_dir=tmp_path / "sol_self_train",
        date_override="2026-12-17",
    )
    assert "C147" in res1["claims_compiled"]
    assert "C148" in res1["claims_compiled"]
    assert "C149" in res1["claims_compiled"]
    assert res1["global_claims"] == 183

    res2 = compile_neuro_symbolic_ledger(
        packets_dir=dst_packets,
        rsi_dir=tmp_path / "rsi",
        self_train_dir=tmp_path / "sol_self_train",
        date_override="2026-12-17",
    )
    assert res2["packet_changed"] is False
    assert res2["ledger_changed"] is False
