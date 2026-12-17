#!/usr/bin/env python3
"""
Pre-Flight Unit, Concurrency & Physical Oracle Feasibility Tests for
`SOLMorphogenicManifoldEngine` (`tools/sol-amb/tests/test_manifold_morph_engine.py`)
====================================================================================
"""

from __future__ import annotations

import concurrent.futures
import copy
import json
import sys
from pathlib import Path
from types import SimpleNamespace

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
for _p in (_PKG_ROOT, _SOL_CORE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_engine import DEFAULT_GRAPH_PATH

from sol_amb.llm_synthesizer import ScriptedReplayLLMBackend
from sol_amb.manifold_morph_engine import (
    AdaptiveBudgetGovernor,
    ManifoldMorphSpec,
    SOLMorphogenicManifoldEngine,
    apply_manifold_morphism_in_memory,
    build_doubled_280node_synth_manifold,
)


def test_adaptive_budget_governor_window_and_threadsafe_immutability() -> None:
    gov = AdaptiveBudgetGovernor(min_target_usd=0.50, max_target_usd=1.00, hard_cap_usd=1.08)
    mock_llm = SimpleNamespace(session_cost_usd=0.12)
    assert gov.can_launch_wave(mock_llm)
    assert gov.needs_pareto_deepening(mock_llm)

    mock_llm.session_cost_usd = 0.62
    assert gov.can_launch_wave(mock_llm)
    assert not gov.needs_pareto_deepening(mock_llm)

    mock_llm.session_cost_usd = 0.98
    assert not gov.can_launch_wave(mock_llm, force_if_unsolved=False)
    assert gov.can_launch_wave(mock_llm, force_if_unsolved=True)

    mock_llm.session_cost_usd = 1.09
    assert not gov.can_launch_wave(mock_llm, force_if_unsolved=True)

    raw = json.loads(DEFAULT_GRAPH_PATH.read_text(encoding="utf-8"))
    orig_nodes = copy.deepcopy(raw["rawNodes"])
    orig_edges = copy.deepcopy(raw["rawEdges"])

    spec = ManifoldMorphSpec(
        morph_id="test_imm",
        hypothesis="test",
        mass_expr="2.0 + 0.5 * wdeg",
        r_bias_expr="-5.0 if is_monopole else 1.0",
        z_bias_expr="0.0",
        psi_bias_shift_expr="-0.5 if is_monopole else 0.0",
        edge_scale_expr="0.4 if touches_monopole else 1.1",
        wormhole_edges=[{"u": 5, "v": 10, "w0": 4.5}],
    )

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [
            pool.submit(apply_manifold_morphism_in_memory, raw["rawNodes"], raw["rawEdges"], spec, 20.0)
            for _ in range(4)
        ]
        results = [f.result() for f in futs]

    assert all(len(p.edges) == len(orig_edges) + 1 for p, _ in results)
    assert raw["rawNodes"] == orig_nodes
    assert raw["rawEdges"] == orig_edges


def test_doubled_280node_synth_manifold_and_m1_m4_oracle_feasibility() -> None:
    dummy_back = ScriptedReplayLLMBackend([{}])
    engine = SOLMorphogenicManifoldEngine(
        carbon_backend=dummy_back,
        neon_backend=dummy_back,
        max_workers=2,
        verbose=False,
    )

    # 1. Verify 280-node grown manifold builds cleanly without KeyError: 'from_idx'
    gn, ge, gstats, _ = build_doubled_280node_synth_manifold(engine.raw_nodes, engine.raw_edges)
    assert len(gn) == 280
    assert gstats["synths_spawned"] == 140
    assert len(ge) >= 1400

    # 2. Verify M1 physical oracle admits a genuine Dead-Zone monopole-breaking + OR-transport morphism
    _, _, _, m1_oracle = engine._build_m1_context_and_oracle()
    m1_ok, _, m1_m, m1_cex = m1_oracle(
        {
            "mass_expr": "0.20 if (is_monopole or is_gate_input) else (45.0 if is_wormhole_dst else (22.0 + 0.6 * wdeg))",
            "r_bias_expr": "10.0 if is_gate_input else (-15.0 if (is_monopole or is_wormhole_dst) else 1.0)",
            "z_bias_expr": "0.0",
            "psi_bias_shift_expr": "1.0 if (is_gate_input or is_wormhole_dst) else (-1.5 if is_monopole else 0.0)",
            "edge_scale_expr": "0.10 if touches_monopole else 0.25",
            "wormhole_edges": [{"u": 5, "v": 23, "w0": 12.0}, {"u": 8, "v": 23, "w0": 12.0}],
            "gate_in_a": 5,
            "gate_in_b": 8,
            "gate_amp": 75.0,
        },
        [{"amp_scale_a": 0.94, "amp_scale_b": 1.06, "damping_shift": 1.0}],
    )
    assert m1_ok, f"M1 feasibility check failed: metrics={m1_m}, cex={m1_cex}"

    # 3. Verify M2 physical oracle admits a homeostatic synth-demotion morphism on 280 nodes
    _, _, _, m2_oracle = engine._build_m2_context_and_oracle()
    m2_ok, _, m2_m, m2_cex = m2_oracle(
        {
            "mass_expr": "0.20 if is_synth else 1.0",
            "r_bias_expr": "-15.0 if is_synth else 0.0",
            "z_bias_expr": "0.0",
            "psi_bias_shift_expr": "-1.0 if is_synth else 0.0",
            "edge_scale_expr": "0.08 if is_synth_edge else 1.0",
            "wormhole_edges": [],
        },
        [{"probe_node_id": 90, "damping": 5.0}],
    )
    assert m2_ok, f"M2 feasibility check failed: metrics={m2_m}, cex={m2_cex}"

    # 4. Verify M3 analog wormhole co-design oracle admits a faster jitter-safe schedule
    _, _, _, m3_oracle = engine._build_m3_context_and_oracle()
    m3_ok, _, m3_m, m3_cex = m3_oracle(
        {
            "wormhole_w0": 35.0,
            "alu_gate_w0": 15.0,
            "resonance_drive": 110.0,
            "psi_relax_base": 22.0,
            "load_open_steps": 19,
            "load_close_steps": 4,
            "store_open_steps": 14,
            "store_close_steps": 5,
            "alu_open_steps": 18,
            "alu_settle_steps": 5,
            "copy_open_steps": 18,
            "copy_close_steps": 4,
        },
        [{"dt_scale": 0.90, "rho_jitter": -0.12}],
    )
    assert m3_ok, f"M3 feasibility check failed: metrics={m3_m}, cex={m3_cex}"

    # 5. Verify M4 embodied 5-regime packet oracle admits an active-dynamics survival policy
    _, _, _, m4_oracle = engine._build_m4_context_and_oracle()
    m4_ok, _, m4_m, m4_cex = m4_oracle(
        {
            "carrier_nodes": [5, 8, 10, 11],
            "epoch_mass_expr": "35.0 if (is_carrier and rho > 2.0) else 0.30",
            "epoch_z_bias_expr": "-11.7 if (is_carrier and rho > 2.0) else 5.0",
            "epoch_r_bias_expr": "-18.0 if is_carrier else -18.0",
            "pre_ignite_carriers": True,
        },
        [{"e5_damping": 210.0, "crosstalk_amp": 35.0}],
    )
    assert m4_ok, f"M4 feasibility check failed: metrics={m4_m}, cex={m4_cex}"


def test_resume_preserves_unsolved_mission_wave_history(tmp_path: Path) -> None:
    prev_report = {
        "timestamp_utc": "2026-12-17T08:00:00+00:00",
        "wall_clock_sec": 12.5,
        "sacred_hashes_intact": True,
        "workers_parallelism": 1,
        "budget_target_window_usd": [0.50, 1.00],
        "total_missions": 4,
        "missions_solved": 0,
        "pareto_deepening_waves_run": 0,
        "llm_telemetry": {
            "session_calls": 2,
            "session_cost_usd": 1.10,
            "session_tokens_in": 1000,
            "session_tokens_out": 500,
            "carbon_calls": 1,
            "neon_calls": 1,
        },
        "missions": [
            {
                "mission_id": "M3_manifold_group_analog_wormhole_codesign",
                "title": "Self-Morphing ManifoldGroup Analog Wormhole & Memristive Latch Co-Design",
                "solved": False,
                "waves_executed": 1,
                "candidates_evaluated": 1,
                "baseline_metrics": {},
                "best_pareto_score": -999.0,
                "pareto_progression": [],
                "winning_persona": "gauge_gate_waveguide_theorist",
                "winning_hypothesis": "prior_wave_hypothesis",
                "winning_morphism": {"wormhole_w0": 26.0},
                "winning_metrics": {"morphed_analog_rk4_steps": 3456},
                "lean_namespace": "AMB.Morph.AnalogWormholeLatch",
                "lean_theorem_full_name": "AMB.Morph.AnalogWormholeLatch_W1_1.thm",
                "lean_witness_full_name": "AMB.Morph.AnalogWormholeLatch_W1_1.wit",
                "lean_axioms": ["propext", "Quot.sound"],
                "lean_witness_axioms": [],
                "lean_code": "-- preserved prior candidate",
                "wave_history": [
                    {
                        "wave_index": 1,
                        "worker_index": 0,
                        "persona": "gauge_gate_waveguide_theorist",
                        "proposer_model": "gemini-4-carbon",
                        "falsifier_model": "gemini-4-neon",
                        "hypothesis": "prior_wave_hypothesis",
                        "morphism_config": {"wormhole_w0": 26.0},
                        "empirical_passed": False,
                        "pareto_score": 56.446,
                        "empirical_metrics": {"morphed_analog_rk4_steps": 3456},
                        "counterexamples": [],
                        "lean_approved": True,
                        "lean_theorem_full_name": "AMB.Morph.AnalogWormholeLatch_W1_1.thm",
                        "lean_witness_full_name": "AMB.Morph.AnalogWormholeLatch_W1_1.wit",
                        "lean_axioms": ["propext", "Quot.sound"],
                        "lean_witness_axioms": [],
                        "lean_latency_sec": 0.4,
                        "lean_diagnostics_excerpt": "",
                        "lean_code": "-- preserved prior candidate",
                    }
                ],
            }
        ],
    }
    resume_file = tmp_path / "prev_morph_report.json"
    resume_file.write_text(json.dumps(prev_report), encoding="utf-8")

    # Set governor hard_cap_usd=0.0 so zero new waves run; prior partial history must remain intact.
    dummy_back = ScriptedReplayLLMBackend([])
    gov = AdaptiveBudgetGovernor(min_target_usd=0.0, max_target_usd=0.0, hard_cap_usd=0.0)
    engine = SOLMorphogenicManifoldEngine(
        carbon_backend=dummy_back,
        neon_backend=dummy_back,
        governor=gov,
        max_workers=1,
        max_waves_per_mission=1,
        verbose=False,
    )
    rep = engine.run_all_missions(resume_report_path=resume_file)
    m3_rep = next(m for m in rep.missions if m.mission_id == "M3_manifold_group_analog_wormhole_codesign")
    assert len(m3_rep.wave_history) == 1
    assert m3_rep.wave_history[0].pareto_score == 56.446
    assert m3_rep.winning_hypothesis == "prior_wave_hypothesis"
    assert m3_rep.winning_metrics["morphed_analog_rk4_steps"] == 3456


def test_two_stage_physics_first_funnel_skips_lean_on_failed_physics() -> None:
    # Worker 0 fails physics; Worker 1 passes physics -> Stage B Lean synthesis runs ONLY once (for Worker 1)!
    carbon_payloads = [
        # Stage A Worker 0 (failing physics)
        {"scientific_hypothesis": "bad_cand", "x": -5.0},
        # Stage A Worker 1 (passing physics)
        {"scientific_hypothesis": "good_cand", "x": 10.0},
        # Stage B Lean 4.36.0 formalization for Worker 1 ONLY
        {
            "lean_namespace": "AMB.Morph.FunnelTest_W1_1",
            "lean_theorem_name": "funnel_margin_pos",
            "lean_witness_name": "funnel_margin_witness",
            "lean_code": (
                "namespace AMB.Morph.FunnelTest_W1_1\n"
                "def marginScore (x : Nat) : Nat := x + 5\n"
                "theorem funnel_margin_pos (x : Nat) (hx : x >= 10) : marginScore x >= 15 := by\n"
                "  unfold marginScore; omega\n"
                "theorem funnel_margin_witness : ∃ x : Nat, marginScore x >= 15 := ⟨10, by decide⟩\n"
                "end AMB.Morph.FunnelTest_W1_1"
            ),
        },
    ]
    neon_payloads = [
        {"attack_summary": "wave_shared_jitter", "perturbations": [{"jitter": 0.1}]}
    ]

    c_back = ScriptedReplayLLMBackend(carbon_payloads)
    n_back = ScriptedReplayLLMBackend(neon_payloads, model_label="gemini-4-neon-replay")
    engine = SOLMorphogenicManifoldEngine(
        carbon_backend=c_back,
        neon_backend=n_back,
        max_workers=1,  # deterministic sequential submission across k_workers=2
        verbose=False,
    )
    engine.max_workers = 2

    dummy_schema = {
        "type": "object",
        "properties": {
            "scientific_hypothesis": {"type": "string"},
            "x": {"type": "number"},
            "lean_namespace": {"type": "string"},
            "lean_theorem_name": {"type": "string"},
            "lean_witness_name": {"type": "string"},
            "lean_code": {"type": "string"},
        },
        "required": [
            "scientific_hypothesis",
            "x",
            "lean_namespace",
            "lean_theorem_name",
            "lean_witness_name",
            "lean_code",
        ],
    }

    def _toy_oracle(cfg: dict, perturbs: list) -> tuple[bool, float, dict, list]:
        val = float(cfg.get("x", 0.0))
        ok = val >= 5.0 and len(perturbs) == 1
        return ok, val, {"x": val}, ([] if ok else [{"kind": "too_small"}])

    evals = engine._execute_parallel_wave(
        mission_id="M_test_funnel",
        wave_idx=1,
        base_prompt="Test prompt",
        schema=dummy_schema,
        default_ns="AMB.Morph.FunnelTest",
        neon_instructions="Emit 1 jitter dict",
        evaluate_fn=_toy_oracle,
        num_workers=2,
    )

    assert len(evals) == 2
    # Exactly 1 shared Neon call for the entire 2-worker wave (not 2!)
    assert len(n_back.calls) == 1
    assert n_back.calls[0]["reasoning_effort"] == "low"
    # Exactly 3 Carbon calls total: 2 Stage A morphism_proposal (effort="low") + 1 Stage B theorem_synthesis (effort="medium")
    assert len(c_back.calls) == 3
    assert [c["task"] for c in c_back.calls] == ["morphism_proposal", "morphism_proposal", "theorem_synthesis"]
    assert not evals[0].empirical_passed and evals[0].lean_diagnostics_excerpt == "SKIPPED_STAGE_B_PHYSICS_FILTER"
    assert evals[1].fully_verified and evals[1].lean_theorem_full_name.endswith("funnel_margin_pos")
