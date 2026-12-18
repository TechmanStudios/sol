#!/usr/bin/env python3
"""
Verification Suite: Default-Enabled AMB & Continuous `SOLEngine` Physics Synthesis
(`tools/sol-amb/tests/test_continuous_physics_synthesis.py`)
==================================================================================
Tests:
  1. Default-on `enable_amb=True` across `DreamCycle`, `rsi_engine`, and `tools.cloud.DOMAIN_SPECS`
     (including `SOL_ENABLE_AMB=0` opt-out).
  2. Live 140-node / 845-edge `SOLEngine` Lakatosian counterexample falsifiers:
     - Lighthouse asymmetric phase-gating drift (`c_press > 0`),
     - Jeans `J >= 18.0` stellar damping floor (`starDampingFactor = 0.18`),
     - Sleeping `spirit-spirit` frozen edge flux re-awakening,
     - 1-hop propagation speed bound (`max_hops_per_step = 1`),
     - TCB confinement blocking `AMB.SOL.Continuous` tactic shortcuts.
  3. End-to-end `AMBContinuousRSISession` replay + multi-run `AMBPersistentTheoremStore`
     cold-boot hydration (`0` redundant LLM calls on Run 2) + tamper rejection.
  4. Live Gemini 4 (`gemini-4-carbon` / `gemini-4-neon`) continuous `SOLEngine` theorem
     & Lean 4.36.0 proof synthesis smoke test.
"""

from __future__ import annotations

import inspect
import json
import os
import sys
from pathlib import Path

import pytest

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_HIPPOCAMPUS = _SOL_ROOT / "tools" / "sol-hippocampus"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_HIPPOCAMPUS, _SOL_RSI, _SOL_CORE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_engine import SOLEngine

from sol_amb.continuous_inventor import (
    AMBContinuousPhysicsRunner,
    AMBContinuousRSISession,
    build_continuous_manifold_frontier_suite,
)
from sol_amb.demo_continuous_physics_loop import build_continuous_replay_script
from sol_amb.lean_kernel_ranger import ALLOWED_FOUNDATIONAL_AXIOMS, LeanKernelRanger
from sol_amb.llm_synthesizer import (
    LLMConjectureSynthesizer,
    ScriptedReplayLLMBackend,
    SolLLMBackend,
)
from sol_amb.persistent_store import AMBPersistentTheoremStore
from sol_amb.realizer_dsl import (
    ContinuousPhysicsSpec,
    compile_continuous_physics_spec,
    lakatos_check_continuous_physics,
    sanitize_confined_tactics,
)


def test_enable_amb_on_by_default_and_env_opt_out(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Verifies `enable_amb` is enabled by default in `DreamCycle`, `rsi_engine`,
    and `tools.cloud.DOMAIN_SPECS`, while respecting `SOL_ENABLE_AMB=0` opt-out.
    """
    import dream_cycle
    import rsi_engine
    from tools.cloud import DOMAIN_SPECS

    monkeypatch.delenv("SOL_ENABLE_AMB", raising=False)
    dc_default = dream_cycle.DreamCycle(dry_run=True)
    assert dc_default._enable_amb is True

    monkeypatch.setenv("SOL_ENABLE_AMB", "0")
    dc_opt_out = dream_cycle.DreamCycle(dry_run=True)
    assert dc_opt_out._enable_amb is False
    monkeypatch.delenv("SOL_ENABLE_AMB", raising=False)

    assert inspect.signature(rsi_engine.rsi_cycle).parameters["enable_amb"].default is True
    assert inspect.signature(rsi_engine.run_rsi).parameters["enable_amb"].default is True

    assert "data/rsi/amb_promoted_theorems.json" in DOMAIN_SPECS["core"].state_paths
    assert "data/rsi/amb_promoted_theorems.json" in DOMAIN_SPECS["rsi"].state_paths
    assert LeanKernelRanger.is_available() is True


def test_continuous_lakatos_counterexamples_and_tcb_confinement() -> None:
    """
    Verifies every continuous `SOLEngine` physical boundary trap is caught empirically
    by `lakatos_check_continuous_physics`, and tactic shortcut imports are blocked.
    """
    # 1. Isobaric without `c_press == 0` -> refuted by Lighthouse phase-gating mass drift
    err_cpress = lakatos_check_continuous_physics(
        ContinuousPhysicsSpec(
            law_id="bad_iso_cpress",
            description="Flawed c_press > 0 fast-forward",
            law_family="isobaric_exponential_fast_forward",
            lean_proof_tactics="rfl",
            requires_zero_c_press=False,
        )
    )
    assert err_cpress is not None and err_cpress["kind"] == "counterexample"
    assert "Lighthouse" in err_cpress["reason"]

    # 2. Isobaric ignoring Jeans `J >= 18.0` stellar damping floor (`0.18`)
    err_jeans = lakatos_check_continuous_physics(
        ContinuousPhysicsSpec(
            law_id="bad_iso_jeans",
            description="Flawed non-stellar damping assumption",
            law_family="isobaric_exponential_fast_forward",
            lean_proof_tactics="rfl",
            use_stellar_damping_floor=False,
        )
    )
    assert err_jeans is not None and err_jeans["kind"] == "counterexample"
    assert "isStellar" in err_jeans["reason"]

    # 3. Light-cone claiming 0 hops/step -> refuted by 1-step neighbor activation
    err_lc = lakatos_check_continuous_physics(
        ContinuousPhysicsSpec(
            law_id="bad_lc_zero",
            description="Flawed 0-hop speed bound",
            law_family="causal_lightcone_barrier",
            lean_proof_tactics="rfl",
            max_hops_per_step=0,
        )
    )
    assert err_lc is not None and err_lc["kind"] == "counterexample"

    # 4. Cone enclosure omitting sleeping `spirit-spirit` flux bucket -> refuted on wakeup!
    err_ss = lakatos_check_continuous_physics(
        ContinuousPhysicsSpec(
            law_id="bad_cone_ss",
            description="Flawed awake-only flux cone",
            law_family="contractive_mass_flux_enclosure",
            lean_proof_tactics="rfl",
            lean_bridge_tactics="rfl",
            include_sleeping_spirit_bucket=False,
        )
    )
    assert err_ss is not None and err_ss["kind"] == "counterexample"
    assert "spirit-spirit" in err_ss["reason"]

    # 5. TCB confinement rejects referencing pre-proved `AMB.SOL.Continuous` theorems
    with pytest.raises(ValueError, match="Forbidden declaration/escape token"):
        sanitize_confined_tactics("exact AMB.SOL.Continuous.sol_cont_isobaric_pow_homomorphism factor N rho0")


def test_continuous_session_end_to_end_and_cold_boot_hydration(tmp_path: Path) -> None:
    """
    Runs a full continuous `SOLEngine` discovery session (with Lakatos repairs + live
    `Lean 4.36.0` verification), persists all 3 theorems, cold-boots a 2nd session
    making ZERO LLM calls, and verifies tamper rejection.
    """
    ledger_file = tmp_path / "amb_continuous_theorems.json"

    # --- RUN 1: Cold-start discovery, Lakatos repair, Lean 4.36.0 proof & persistence ---
    replay_backend_1 = ScriptedReplayLLMBackend(
        build_continuous_replay_script(), model_label="gemini-4-carbon (replay)"
    )
    session_1 = AMBContinuousRSISession(
        backend=replay_backend_1,
        max_repair_rounds=3,
        persist_ledger_path=ledger_file,
        enable_persistence=True,
        session_id="TEST-CONT-RUN1",
    )
    rep_1 = session_1.run()

    assert rep_1.hydrated_from_disk == 0
    assert rep_1.persisted_new_count == 3
    assert len(rep_1.admissions) == 3
    assert all(a.promoted for a in rep_1.admissions)
    assert all(
        a.kernel_receipt.approved
        and set(a.kernel_receipt.axioms_used).issubset(ALLOWED_FOUNDATIONAL_AXIOMS)
        for a in rep_1.admissions
    )
    # Isobaric & Cone both triggered Round-1 Lakatos refutations and succeeded on Round 2!
    assert rep_1.admissions[0].repair_rounds == 2
    assert rep_1.admissions[1].repair_rounds == 1
    assert rep_1.admissions[2].repair_rounds == 2
    assert rep_1.verdict_equivalence_100pct is True
    assert rep_1.max_metric_abs_error < 1e-12
    assert rep_1.xi_before_genesis > 2.0
    assert rep_1.xi_after_genesis == 0.0
    # 300 + 250 + 4 + 3 + 180 + 220 = 957 raw steps -> 1 + 1 + 0 + 3 + 0 + 0 = 5 steps!
    assert rep_1.raw_engine_steps == 957
    assert rep_1.post_amb_engine_steps == 5
    # Positive reachable control (`cp04`) must remain `passed=True`!
    assert rep_1.per_query_after["cp04_lightcone_1hop_reachable_control"].passed is True

    # --- RUN 2: Cold-boot hydration with ZERO LLM proposals allowed! ---
    empty_backend_2 = ScriptedReplayLLMBackend([], model_label="gemini-4-carbon (must-not-call)")
    session_2 = AMBContinuousRSISession(
        backend=empty_backend_2,
        persist_ledger_path=ledger_file,
        enable_persistence=True,
        verify_persisted_in_lean=True,
        session_id="TEST-CONT-RUN2",
    )
    assert session_2.hydration_report.loaded_count == 3
    assert session_2.hydration_report.rejected_count == 0
    rep_2 = session_2.run()
    assert len(empty_backend_2.calls) == 0, "Cold-boot hydrated continuous session made unexpected LLM calls!"
    assert rep_2.post_amb_engine_steps == 5
    assert rep_2.verdict_equivalence_100pct is True
    assert rep_2.max_metric_abs_error < 1e-12

    # --- RUN 3: Disk Tamper Rejection ---
    raw_json = json.loads(ledger_file.read_text(encoding="utf-8"))
    raw_json["entries"][0]["spec"]["requires_zero_c_press"] = False
    ledger_file.write_text(json.dumps(raw_json, indent=2), encoding="utf-8")

    ranger_3 = LeanKernelRanger()
    store_3 = AMBPersistentTheoremStore(ledger_file)
    loaded_3, hyd_3 = store_3.hydrate_continuous_passes(ranger_3, verify_with_lean_kernel=True)
    assert len(loaded_3) == 2
    assert hyd_3.rejected_count == 1
    assert hyd_3.rejected_entries[0]["reason"] == "ENTRY_INTEGRITY_HASH_MISMATCH"


def test_live_gemini4_continuous_physics_synthesis_smoke() -> None:
    """
    Live end-to-end smoke test: calls `gemini-4-carbon` / `gemini-4-neon` (`SolLLMBackend`)
    to synthesize and prove a continuous `SOLEngine` theorem in `Lean 4.36.0` (`0` axioms).
    """
    env_file = _SOL_ROOT / ".env"
    has_key = bool(os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY"))
    if not has_key and env_file.exists():
        has_key = "GOOGLE_API_KEY=" in env_file.read_text(encoding="utf-8", errors="ignore")
    if not has_key:
        pytest.skip("No Gemini API key configured for live continuous synthesis test.")

    ranger = LeanKernelRanger()
    synthesizer = LLMConjectureSynthesizer(
        kernel_ranger=ranger,
        backend=SolLLMBackend(),
        max_repair_rounds=3,
    )
    iso_trace = [
        {
            "query_id": "cp01_isobaric_grail_decay_300",
            "query_kind": "simulate_metrics",
            "dt": 0.12,
            "c_press": 0.0,
            "damping": 12.0,
            "injections": [["grail", 50.0]],
            "steps": 300,
            "initial_total_flux": 0.0,
            "observed_final_flux": 0.0,
            "observed_stellar_count": 1,
            "diagnostic_signature": (
                "c_press == 0.0 and initial edge flux == 0.0: zero pressure transport across all 300 steps, "
                "with Jeans J >= 18.0 stellar damping factor 0.18 active on 'grail'."
            ),
        }
    ]
    res = synthesizer.synthesize_continuous_physics_law(
        continuous_traces=iso_trace,
        already_admitted_families=(),
        xi_t=0.5,
        entailed_claim_ids=("C-cont-iso-live",),
    )
    assert res.succeeded is True, f"Live Gemini 4 synthesis failed: {[as_str for as_str in res.history]}"
    assert res.spec is not None and res.spec.law_family == "isobaric_exponential_fast_forward"
    assert res.kernel_receipt is not None and res.kernel_receipt.approved is True
    assert set(res.kernel_receipt.axioms_used).issubset(ALLOWED_FOUNDATIONAL_AXIOMS)
    for turn in res.history:
        assert turn.model_used in ("gemini-4-carbon", "gemini-4-neon")

    # Verify compiled continuous pass matches 300-step raw SOLEngine to machine precision!
    assert res.compiled_pass is not None
    eng_raw = SOLEngine.from_default_graph(dt=0.12, c_press=0.0, damping=12.0)
    eng_raw.inject("grail", 50.0)
    for _ in range(300):
        eng_raw.step()

    eng_ff = SOLEngine.from_default_graph(dt=0.12, c_press=0.0, damping=12.0)
    eng_ff.inject("grail", 50.0)
    out_ff = res.compiled_pass.execute_fn(
        eng_ff,
        {"query_kind": "simulate_metrics", "dt": 0.12, "c_press": 0.0, "damping": 12.0, "steps": 300},
    )
    assert out_ff is not None and out_ff["steps_executed"] == 1
    assert abs(eng_raw.compute_metrics()["mass"] - out_ff["metrics"]["mass"]) < 1e-12


def test_rsi_and_auto_run_parameter_sweep_acceleration(tmp_path: Path) -> None:
    """
    Verifies live parameter sweep acceleration across `rsi_engine.execute_amb_parameter_sweep`,
    `auto_run.execute_protocol`, and `DreamCycle._replay`:
      1. Checkpoint-exact multi-sample (`metrics_every=20`, `steps=200`, `reps=3`, `4` conditions =
         `2,400` logical steps) isobaric sweep executes in `12` actual `SOLEngine` steps (`200x`
         reduction, `2,388` steps saved) with `< 1e-13` metric & analysis fidelity and `Sanity: PASS`.
      2. Mixed 2D `(c_press, damping)` RSI threshold parameter sweep (`9` grid cells x `180` steps =
         `1,620` logical steps) fast-forwards `c_press=0` cells in `1` step, Phase-3 cone-prunes
         high-damping `c_press=0.003` cells in `0` steps, simulates surviving coupled cells exactly,
         and matches 100% of raw unaccelerated verdicts (`1,620 -> 723` steps).
      3. `DreamCycle._replay` accelerates isobaric replay sweeps (`720 -> 6` steps, `714` saved)
         with bit-identical `_basin_signature` extraction.
    """
    import dream_cycle
    import rsi_engine

    ledger_file = tmp_path / "amb_sweep_ledger.json"
    seed_session = AMBContinuousRSISession(
        backend=ScriptedReplayLLMBackend(
            build_continuous_replay_script(), model_label="gemini-4-carbon (replay)"
        ),
        persist_ledger_path=ledger_file,
        enable_persistence=True,
        session_id="SWEEP-SEED",
    )
    seed_rep = seed_session.run()
    assert seed_rep.persisted_new_count == 3

    # --- A. Checkpoint-Exact Multi-Sample Isobaric Sweep (`2,400 -> 12` steps = `200.0x`!) ---
    iso_sweep_protocol = {
        "seriesName": "iso_damping_sweep",
        "question": "How does damping govern multi-tick density decay in the zero-pressure manifold?",
        "baseline": "fresh",
        "invariants": {"dt": 0.12, "c_press": 0.0, "rng_seed": 42},
        "knobs": {"damping": [0.0, 5.0, 25.0, 65.0]},
        "injections": [{"label": "grail", "amount": 50.0, "at_step": 0}],
        "steps": 200,
        "reps": 3,
        "metrics_every": 20,
    }
    raw_iso = rsi_engine.execute_amb_parameter_sweep(
        iso_sweep_protocol,
        enable_amb=False,
        amb_ledger_path=ledger_file,
    )
    amb_iso = rsi_engine.execute_amb_parameter_sweep(
        iso_sweep_protocol,
        enable_amb=True,
        amb_ledger_path=ledger_file,
    )
    assert raw_iso["sanity"]["all_passed"] is True
    assert amb_iso["sanity"]["all_passed"] is True
    assert amb_iso["summary"]["total_steps"] == 2400
    assert amb_iso["summary"]["actual_engine_steps"] == 12
    assert amb_iso["summary"]["amb_steps_saved"] == 2388
    assert amb_iso["summary"]["amb_acceleration"]["fast_forwarded_reps"] == 12
    for cond_label, raw_cond in raw_iso["conditions"].items():
        amb_cond = amb_iso["conditions"][cond_label]
        for k_m in ("mass", "entropy", "totalFlux", "maxRho"):
            assert abs(raw_cond["final_metrics"][k_m] - amb_cond["final_metrics"][k_m]) < 1e-13
        assert abs(raw_cond["analysis"]["mass"]["mean"] - amb_cond["analysis"]["mass"]["mean"]) < 1e-13
        assert abs(raw_cond["analysis"]["entropy"]["mean"] - amb_cond["analysis"]["entropy"]["mean"]) < 1e-13

    # --- B. 2D `(c_press, damping)` RSI Threshold Grid Sweep (`1,620 -> 723` steps!) ---
    grid_2d_protocol = {
        "seriesName": "coupled_survival_grid_2d",
        "question": "Which (c_press, damping) cells retain mass >= 1.0 after 180 steps?",
        "baseline": "fresh",
        "invariants": {"dt": 0.12, "rng_seed": 42},
        "knobs": {
            "c_press": [0.0, 0.003, 0.10],
            "damping": [0.2, 60.0, 75.0],
        },
        "injections": [{"label": "grail", "amount": 50.0, "at_step": 0}],
        "steps": 180,
        "reps": 1,
        "metrics_every": 180,
        "amb_query": {
            "query_kind": "mass_retention_threshold",
            "threshold": 1.0,
        },
    }
    raw_grid = rsi_engine.execute_amb_parameter_sweep(
        grid_2d_protocol,
        enable_amb=False,
        amb_ledger_path=ledger_file,
    )
    amb_grid = rsi_engine.execute_amb_parameter_sweep(
        grid_2d_protocol,
        enable_amb=True,
        amb_ledger_path=ledger_file,
    )
    assert amb_grid["sanity"]["all_passed"] is True
    assert amb_grid["summary"]["total_steps"] == 1620
    assert amb_grid["summary"]["actual_engine_steps"] == 723
    assert amb_grid["summary"]["amb_steps_saved"] == 897
    assert amb_grid["summary"]["amb_acceleration"]["fast_forwarded_reps"] == 3
    assert amb_grid["summary"]["amb_acceleration"]["pruned_reps"] == 2
    for cond_label, raw_cond in raw_grid["conditions"].items():
        amb_cond = amb_grid["conditions"][cond_label]
        assert amb_cond["amb_verdict"]["passed"] == raw_cond["amb_verdict"]["passed"], (
            f"Verdict mismatch on {cond_label}: {amb_cond['amb_verdict']} vs {raw_cond['amb_verdict']}"
        )

    # --- C. Hippocampus `DreamCycle._replay` Sweep Acceleration (`720 -> 6` steps!) ---
    dream_proto = {
        "meta": {"name": "dream_H_iso", "type": "dream_replay", "source_hypothesis": "H-ISO"},
        "invariants": {"dt": 0.12, "c_press": 0.0, "damping": 5.0, "rng_seed": 42},
        "knobs": {"damping": [5.0, 50.0]},
        "injections": [{"label": "grail", "amount": 50.0, "at_step": 0}],
        "run": {"steps": 120, "reps": 3, "metrics_every": 12, "baseline": "fresh"},
    }
    hyp_stub = {"id": "H-ISO"}
    iso_mg = tmp_path / "iso_memory_graph.json"
    dc_raw = dream_cycle.DreamCycle(dry_run=False, enable_amb=False, amb_ledger_path=ledger_file, memory_graph_path=iso_mg)
    dc_amb = dream_cycle.DreamCycle(dry_run=False, enable_amb=True, amb_ledger_path=ledger_file, memory_graph_path=iso_mg)
    basins_raw = dc_raw._replay(dream_proto, hyp_stub, "DS-RAW")
    basins_amb = dc_amb._replay(dream_proto, hyp_stub, "DS-AMB")
    assert dc_amb._amb_replay_steps_saved == 714
    assert len(basins_raw) == len(basins_amb) == 6
    for b_r, b_a in zip(basins_raw, basins_amb):
        assert b_r["rhoMaxId"] == b_a["rhoMaxId"]
        assert b_r["top_nodes"] == b_a["top_nodes"]
        assert b_r["entropy_band"] == b_a["entropy_band"]
        assert b_r["mass_hash"] == b_a["mass_hash"]
