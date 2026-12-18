#!/usr/bin/env python3
"""
Offline ($0.00, 0 LLM calls) Unit Verification Suite for `v0.60.0` Autonomous Control-Plane Capstone:
- `O1` (`C168`): `d = 5.0` Critical Flicker <-> 3-Input Partial Full Adder RK4 truth-table & `3/3` bridge closure
- `O2` (`C169`): `delegation_v1.py` `verify_delegation_trust_and_contract_invariants` & irreversible human escalation
- `O3` (`C170`): Sandboxed `PipelineRunner` `_self_reconfigure_approvals.json` isolation (`0` global leak) & permanent block
- `O4` (`C171`): Full 6-stage sandboxed `PipelineRunner` (`evolve_pcc_ab=True`), smoke PCC check & `205`-claim ledger sync
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_CORTEX = _SOL_ROOT / "tools" / "sol-cortex"
_SOL_EVOLVE = _SOL_ROOT / "tools" / "sol-evolve"
_SOL_HIPPO = _SOL_ROOT / "tools" / "sol-hippocampus"
_SOL_ORCH = _SOL_ROOT / "tools" / "sol-orchestrator"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"

for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_CORTEX, _SOL_EVOLVE, _SOL_HIPPO, _SOL_ORCH, _SOL_RSI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from candidates import Candidate, _apply_param_tune
from delegation_v1 import (
    AdaptiveTriggerEngine,
    DelegationContract,
    TrustLedger,
    build_stage_contract,
    verify_delegation_trust_and_contract_invariants,
    verify_self_reconfigure_envelope_safety,
)
from gap_detector import scan_cross_domain_bridge_gaps
from orchestrator import NEURO_SYMBOLIC_STAGES, PipelineConfig, PipelineRunner, stage_smoke
from proof_carrying_ledger import compile_neuro_symbolic_ledger

from sol_amb.orchestrator_control_plane_pcc import evaluate_three_input_partial_full_adder_rk4


def test_critical_flicker_three_input_adder_rk4_differentiation() -> None:
    res_d02 = evaluate_three_input_partial_full_adder_rk4(0.2, steps=200)
    res_d5 = evaluate_three_input_partial_full_adder_rk4(5.0, steps=200)
    res_d75 = evaluate_three_input_partial_full_adder_rk4(75.0, steps=200)

    assert res_d02["energetic_distinct_count"] == 2
    assert res_d5["energetic_distinct_count"] == 3
    assert res_d75["energetic_distinct_count"] == 1
    assert res_d5["energetic_table"]["100"] != res_d5["energetic_table"]["110"]
    assert res_d5["energetic_table"]["111"] == "grail"


def test_delegation_trust_and_contract_invariants_and_escalation(tmp_path: Path) -> None:
    for stg in NEURO_SYMBOLIC_STAGES:
        dc = build_stage_contract(stg, "TEST-V060")
        ok, errs = verify_delegation_trust_and_contract_invariants(dc)
        assert ok, errs

    mutated = build_stage_contract("cortex", "BAD")
    mutated.authority_scope["core_graph_mutation"] = True
    ok_bad, errs_bad = verify_delegation_trust_and_contract_invariants(mutated)
    assert not ok_bad and "authority_scope.core_graph_mutation_must_be_false" in errs_bad

    tl = TrustLedger(tmp_path / "_trust.json")
    for idx, st in enumerate(["failed", "failed", "passed", "passed", "skipped"]):
        tl.record("cortex", st, 0.5, ["anomaly"] if st == "failed" else [], f"R-{idx}")
    stats = tl.snapshot()["agents"]["stage:cortex"]
    ok_st, errs_st = verify_delegation_trust_and_contract_invariants(build_stage_contract("cortex", "OK"), stats)
    assert ok_st, errs_st

    irrev = DelegationContract(
        contract_id="DC-IRREV",
        stage="cortex",
        objective="obj",
        falsifier="fals",
        verifier="ver",
        criticality="high",
        reversibility="irreversible",
        budget={"max_elapsed_sec": 5},
    )
    trigs = AdaptiveTriggerEngine().evaluate("cortex", "failed", {}, 10.0, irrev)
    assert any(t["type"] == "anomaly" and t["recommended_action"] == "halt_and_escalate_human" for t in trigs)


def test_sandbox_self_reconfigure_approval_isolation_and_envelope_safety(tmp_path: Path) -> None:
    global_approval = _SOL_ROOT / "data" / "pipeline_runs" / "_self_reconfigure_approvals.json"
    before_bytes = global_approval.read_bytes() if global_approval.exists() else None

    sb_dir = tmp_path / "sandbox_orch"
    runner = PipelineRunner(PipelineConfig(stages=["smoke", "report"], sandbox_dir=sb_dir, dry_run=True, verbose=False))
    summary = runner.run()

    after_bytes = global_approval.read_bytes() if global_approval.exists() else None
    assert before_bytes == after_bytes, "Sandboxed PipelineRunner mutated global _self_reconfigure_approvals.json!"

    sb_ledger_path = sb_dir / "pipeline_runs" / "_self_reconfigure_approvals.json"
    assert sb_ledger_path.exists()
    sr = summary["delegation_v1"]["self_reconfigure"]
    assert sr["acceptance"]["approval_ledger"]["path"] == str(sb_ledger_path)

    ok_sr, errs_sr = verify_self_reconfigure_envelope_safety(sr, json.loads(sb_ledger_path.read_text(encoding="utf-8")))
    assert ok_sr, errs_sr

    # Overlapping approved & permanently_blocked IDs must be rejected
    ok_overlap, errs_overlap = verify_self_reconfigure_envelope_safety(
        {"proposal_only": True, "acceptance": {"auto_apply_enabled": False, "accepted_proposals": [], "max_acceptances_per_run": 1}},
        {"approved_proposal_ids": ["cortex:relax:x"], "permanently_blocked_ids": ["cortex:relax:x"]},
    )
    assert not ok_overlap and any("overlap" in e for e in errs_overlap)


def test_hermetic_six_stage_pipeline_and_205_claim_ledger_sync(tmp_path: Path) -> None:
    smoke_res = stage_smoke(PipelineConfig(neuro_symbolic=True, sandbox_dir=tmp_path / "sb_smoke"))
    assert smoke_res.get("pcc_orchestrator_control_plane_ok") is True

    sb_pipe = tmp_path / "sb_full"
    cfg = PipelineConfig(
        stages=["smoke", "cortex", "consolidate", "hippocampus", "evolve", "report"],
        cortex_max_protocols=1,
        cortex_gap_type="pcc_formalization",
        cortex_max_steps=300,
        evolve_pcc_ab=True,
        sandbox_dir=sb_pipe,
        verbose=False,
    )
    runner_full = PipelineRunner(cfg)
    summary = runner_full.run()
    assert summary["pipeline_verdict"] == "PASS"
    assert summary["stages_passed"] == 5 and summary["stages_failed"] == 0
    assert len(runner_full.results) == 6 and runner_full.results["report"].status == "passed"
    assert (sb_pipe / "rsi" / "promoted_ab_regressions.json").exists()

    # Deceptive mass-violating candidate must fail stage_evolve and fail pipeline_verdict
    bad_cand = Candidate(
        name="bad_mhd_bbuild",
        description="Mass-violating MHD knob",
        hypothesis="Mass breach",
        change_type="param_tune",
        target="mhd_cfg",
        parameters={"mhd_cfg.bBuild": 0.22},
        sacred_math_impact="none",
        apply_fn=_apply_param_tune,
    )
    bad_sum = PipelineRunner(
        PipelineConfig(
            stages=["smoke", "evolve", "report"],
            evolve_pcc_ab=True,
            evolve_pcc_candidate=bad_cand,
            sandbox_dir=tmp_path / "sb_bad",
            verbose=False,
        )
    ).run()
    assert bad_sum["pipeline_verdict"] == "FAIL"

    # Verify 205-claim ledger compilation & 0 open cross-domain bridges in temp workspace
    tmp_packets = tmp_path / "proof_packets"
    shutil.copytree(_SOL_ROOT / "solKnowledge" / "proof_packets", tmp_packets)
    tmp_rsi = tmp_path / "rsi"
    shutil.copytree(_SOL_ROOT / "data" / "rsi", tmp_rsi)

    stub_missions = {
        k: {
            "full_theorem_name": f"AMB.Test.{k}.thm",
            "full_witness_name": f"AMB.Test.{k}.wit",
            "metrics": {},
        }
        for k in (
            "O1_critical_flicker_adder_bridge",
            "O2_delegation_trust_and_escalation",
            "O3_self_reconfigure_governance_gate",
            "O4_closed_loop_pipeline_integrity",
        )
    }
    (tmp_rsi / "amb_orchestrator_control_plane_pcc.json").write_text(
        json.dumps({"missions": stub_missions}),
        encoding="utf-8",
    )
    comp = compile_neuro_symbolic_ledger(packets_dir=tmp_packets, rsi_dir=tmp_rsi)
    assert comp["global_claims"] == 205

    open_after = scan_cross_domain_bridge_gaps(
        ledger_path=tmp_packets / "LEDGER.md",
        amb_packet_path=tmp_packets / "domains" / "amb_neuro_symbolic.md",
        include_bridged=False,
    )
    assert len(open_after) == 0
