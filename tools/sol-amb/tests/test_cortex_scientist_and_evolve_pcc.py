#!/usr/bin/env python3
"""
Offline ($0.00, 0 LLM calls) Unit Verification Suite for `v0.59.0` (Crossing 200 Claims!):
- Cross-Domain `GapDetector` (`scan_cross_domain_bridge_gaps`) & Hermetic `select_gap` (`0.0s` clock drift)
- Strict Guardrailed `ProtocolGen` (`validate_protocol_strict_budget` & `enforce_guardrail_envelope`)
- Proof-Carrying `sol-evolve` Pareto A/B Gate (`evaluate_pcc_ab_promotion`) & Auto-Regression Contract
- Waveguide Autotuner Safety Filtering, Cycle Dominance & `raw_strict` Fallback Completeness
- Master `LEDGER.md` Compilation (`C164`–`C167` -> `201` Global Claims!)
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
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_CORTEX, _SOL_EVOLVE, _SOL_HIPPO, _SOL_RSI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ab_test import ABTest, evaluate_pcc_ab_promotion
from candidates import CANDIDATES
from gap_detector import rank_gaps, scan_cross_domain_bridge_gaps, scan_knowledge
from memory_overlay import MemoryOverlay
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from protocol_gen import GUARD_RAILS, enforce_guardrail_envelope, validate_protocol_strict_budget
from regression_builder import (
    emit_promoted_ab_regression_contract,
    verify_promoted_ab_regression_contract,
)
from run_loop import select_gap
from sol_waveguide_autotuning_policy import (
    KERNEL_PREFERRED_SAFE,
    LOWEST_SIMULATED_CYCLES,
    SAFEST_OPTIMIZED,
    STRICT_ONLY,
    select_waveguide_execution_form,
    validate_waveguide_policy_decision,
)

from sol_amb.cortex_scientist_and_evolve_pcc import CortexScientistAndEvolvePCCSynthesizer
from sol_amb.hippocampal_dream_architect import ZeroLLMGuardBackend


def test_cross_domain_bridge_detector_and_hermetic_select_gap_zero_clock_drift(tmp_path: Path) -> None:
    unbridged_fresh = scan_cross_domain_bridge_gaps(amb_packet_path=tmp_path / "empty_amb.md")
    assert len(unbridged_fresh) == 3
    all_bridges = scan_cross_domain_bridge_gaps(include_bridged=True)
    assert len(all_bridges) == 3
    assert all(b.gap_type == "cross_domain_bridge" and b.priority == 1 for b in all_bridges)
    open_bridges = scan_cross_domain_bridge_gaps()
    assert 0 <= len(open_bridges) <= len(all_bridges)

    ranked = rank_gaps(scan_knowledge(include_pcc_gaps=True, include_cross_domain_bridges=True))
    ov = MemoryOverlay()
    eng = ov.create_engine(dt=0.12, c_press=0.1, damping=25.0)
    eng.physics.integration_mode = "rk4"
    t0 = float(eng.physics._t)
    s0 = int(getattr(eng, "_step_count", 0))

    picked = select_gap(ranked[:5], set(), engine=eng, use_hermetic_engram=True)
    assert picked is not None
    assert float(eng.physics._t) == t0 and int(getattr(eng, "_step_count", 0)) == s0


def test_strict_protocol_budget_guardrails_and_envelope_clamping() -> None:
    bad_zero, _ = validate_protocol_strict_budget(
        {"steps": 0, "reps": 1, "knobs": {"damping": [1.0]}, "baseline": "fresh", "question": "q", "falsifiers": ["f"]}
    )
    bad_mult, _ = validate_protocol_strict_budget(
        {
            "steps": 1600,
            "reps": 8,
            "knobs": {"damping": list(range(10))},
            "baseline": "fresh",
            "question": "q",
            "falsifiers": ["f"],
        }
    )
    assert not bad_zero and not bad_mult

    clamped = enforce_guardrail_envelope(
        {
            "seriesName": "overflow_test",
            "question": "",
            "steps": 5000,
            "reps": 20,
            "knobs": {"damping": list(range(30))},
            "baseline": "invalid",
            "falsifiers": [],
        },
        GUARD_RAILS,
    )
    ok_clamped, errs = validate_protocol_strict_budget(clamped, GUARD_RAILS)
    assert ok_clamped, errs


def test_proof_carrying_ab_pareto_gate_and_regression_contract(tmp_path: Path) -> None:
    # Winner: tune_conductance_gamma_up (IMPROVE, 10 improvements, 0 regressions)
    c_win = CANDIDATES["tune_conductance_gamma_up"]
    ab_win = ABTest(c_win)
    rep_win = ab_win.run()
    gate_win = evaluate_pcc_ab_promotion(
        rep_win, c_win, lean_approved=True, lean_theorem="AMB.Evolve.ProofCarryingABGate.pcc_ab_pareto_promotion_sound"
    )
    assert gate_win["promoted"] and gate_win["total_improvements"] >= 8 and gate_win["total_regressions"] == 0

    # Deceptive MIXED mass-violator: tune_mhd_build_rate (19 improvements, 3 mass violations!)
    c_mix = CANDIDATES["tune_mhd_build_rate"]
    rep_mix = ABTest(c_mix).run()
    gate_mix = evaluate_pcc_ab_promotion(rep_mix, c_mix, lean_approved=True)
    assert not gate_mix["promoted"] and gate_mix["mass_violations"] > 0

    contract_path = tmp_path / "promoted_ab_regressions.json"
    contract = emit_promoted_ab_regression_contract(
        c_win.to_dict(),
        ab_win.candidate_outputs,
        lean_theorem="AMB.Evolve.ProofCarryingABGate.pcc_ab_pareto_promotion_sound",
        lean_witness="AMB.Evolve.ProofCarryingABGate.pcc_ab_pareto_promotion_witness",
        ab_promotion_summary=gate_win,
        out_path=contract_path,
    )
    ver = verify_promoted_ab_regression_contract(contract)
    assert ver["verified"] and ver["protocols_checked"] == 3


def test_waveguide_autotuner_safety_and_ledger_crossing_200_claims(tmp_path: Path) -> None:
    cands = [
        {"form_id": "raw_strict", "safe": True, "semantic_equivalence": True, "cost": {"simulated_cycles": 12, "trace_steps": 12, "trace_metadata_weight": 1, "barrier_count": 1, "unsupported_penalty": 0, "total_weighted_cost": 12}},
        {"form_id": "safe_local", "safe": True, "semantic_equivalence": True, "cost": {"simulated_cycles": 7, "trace_steps": 7, "trace_metadata_weight": 2, "barrier_count": 1, "unsupported_penalty": 0, "total_weighted_cost": 7}},
        {"form_id": "full_safe_optimized", "safe": True, "semantic_equivalence": True, "cost": {"simulated_cycles": 4, "trace_steps": 4, "trace_metadata_weight": 6, "barrier_count": 1, "unsupported_penalty": 0, "total_weighted_cost": 4}},
        {"form_id": "channel_kernelized", "safe": True, "semantic_equivalence": True, "cost": {"simulated_cycles": 6, "trace_steps": 6, "trace_metadata_weight": 8, "barrier_count": 1, "unsupported_penalty": 0, "total_weighted_cost": 6}},
        {"form_id": "poison_fast", "safe": False, "semantic_equivalence": True, "cost": {"simulated_cycles": 1, "trace_steps": 1, "trace_metadata_weight": 1, "barrier_count": 0, "unsupported_penalty": 0, "total_weighted_cost": 500001}},
    ]
    for pol, exp in (
        (STRICT_ONLY, "raw_strict"),
        (SAFEST_OPTIMIZED, "safe_local"),
        (LOWEST_SIMULATED_CYCLES, "full_safe_optimized"),
        (KERNEL_PREFERRED_SAFE, "full_safe_optimized"),
    ):
        fc = [json.loads(json.dumps(x)) for x in cands]
        dec = select_waveguide_execution_form([], fc, pol)
        assert validate_waveguide_policy_decision(dec, fc, pol) and dec["selected_form_id"] == exp

    synth = CortexScientistAndEvolvePCCSynthesizer(backend=ZeroLLMGuardBackend(), verbose=False)
    assert synth.stage_a_effort == "high" and synth.stage_b_effort == "low"

    packets_dir = tmp_path / "proof_packets"
    (packets_dir / "domains").mkdir(parents=True)
    rsi_dir = tmp_path / "rsi"
    rsi_dir.mkdir(parents=True)
    (packets_dir / "LEDGER.md").write_text(
        (_SOL_ROOT / "solKnowledge" / "proof_packets" / "LEDGER.md").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    for dom_fn in ("phonon_faraday.md", "jeans_telekinetic.md"):
        shutil.copyfile(_SOL_ROOT / "solKnowledge" / "proof_packets" / "domains" / dom_fn, packets_dir / "domains" / dom_fn)
    for fn in (
        "amb_autonomous_discoveries.json",
        "pcc_promoted_policies.json",
        "amb_supercompiler_pcc.json",
        "amb_lumina_library_pcc.json",
        "amb_intuition_pcc.json",
        "amb_depth3_waveguide_pcc.json",
        "amb_depth4_cpu_scheduler_pcc.json",
    ):
        src = _SOL_ROOT / "data" / "rsi" / fn
        if src.exists():
            shutil.copyfile(src, rsi_dir / fn)

    mock_cx = {
        "missions": {
            "X1_cross_domain_bridge_and_hermetic_rank": {
                "full_theorem_name": "AMB.Cortex.CrossDomainBridgeSelection.cross_domain_frozen_invariance_and_hermetic_rank_sound",
                "full_witness_name": "AMB.Cortex.CrossDomainBridgeSelection.cross_domain_frozen_invariance_and_hermetic_rank_witness",
                "metrics": {"legacy_phase_clock_leak_cured_sec": 0.48, "energy_range_ratio": 200.0},
            },
            "X2_guardrailed_protocol_synthesis": {
                "full_theorem_name": "AMB.Cortex.GuardrailedProtocolSynthesis.guardrailed_protocol_admission_sound",
                "full_witness_name": "AMB.Cortex.GuardrailedProtocolSynthesis.guardrailed_protocol_admission_witness",
                "metrics": {"unsafe_protocols_rejected": 11, "conditions_executed": 4},
            },
            "E1_proof_carrying_ab_evolution": {
                "full_theorem_name": "AMB.Evolve.ProofCarryingABGate.pcc_ab_pareto_promotion_sound",
                "full_witness_name": "AMB.Evolve.ProofCarryingABGate.pcc_ab_pareto_promotion_witness",
                "metrics": {
                    "conductance_gamma": 1.0,
                    "total_improvements": 10,
                    "deceptive_mixed_improvements_rejected": 19,
                    "deceptive_mixed_mass_violations_caught": 3,
                },
            },
            "E2_waveguide_autotuner_dominance": {
                "full_theorem_name": "AMB.Evolve.WaveguideAutotunerDominance.waveguide_autotuner_safety_and_dominance_sound",
                "full_witness_name": "AMB.Evolve.WaveguideAutotunerDominance.waveguide_autotuner_safety_and_dominance_witness",
                "metrics": {"policies_verified": 6},
            },
        }
    }
    (rsi_dir / "amb_cortex_evolve_pcc.json").write_text(json.dumps(mock_cx), encoding="utf-8")
    res = compile_neuro_symbolic_ledger(packets_dir=packets_dir, rsi_dir=rsi_dir)
    assert res["global_claims"] == 201
    for cid in ("C164", "C165", "C166", "C167"):
        assert cid in res["claims_compiled"]
