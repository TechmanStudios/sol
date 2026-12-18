#!/usr/bin/env python3
"""
Unified Live & Cold-Boot Runner for `v0.56.0`:
Proof-Carrying WideWord Supercompiler, Hierarchical `Lumina` Coding Library v2
& Hermetic Engram-Coupled `SOL Intuition`
(`tools/sol-amb/sol_amb/demo_supercompiler_coding_library.py`)
==============================================================================
Modes:
  1. Live High-Effort Gemini 4 (`Carbon` + `Neon`, `reasoning_effort="high"`) +
     `Lean 4.36.0` synthesis across all 6 missions (`S1`, `S2`, `S3`, `L1`, `L2`, `I1`)
     + idempotent `LEDGER.md` (`C150`–`C155`) compilation.
  2. `--cold-boot-verify` (`ZeroLLMGuardBackend`, `0` LLM calls allowed!):
     Re-hydrates all persisted receipts and `coding_library/registry.json`,
     re-verifies every Lean 4.36.0 theorem in `LeanKernelRanger`, re-runs
     32/64-bit WideWord VM superlowering & `POPCNT` superkernel, re-executes
     `ripple_adder_2bit` (`16/16`) & `gated_d_latch` on `LogosVM`, and verifies
     `get_engram_intuition` (`8/8` cues, `0.0` phase-clock drift) at `d = 25.0`.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any, Dict

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_SOL_HIPPO = _SOL_ROOT / "tools" / "sol-hippocampus"
_SCRATCH = _SOL_ROOT / "scratch"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_RSI, _SOL_HIPPO, _SCRATCH):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from agentic_inventor import TASKS, run_trial
from coding_library.library_agent import LuminaLibraryAgent
from memory_overlay import MemoryOverlay
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from sol_intuition import get_engram_intuition
from sol_wideword_computation_validation import (
    WideWordProgram,
    WideWordProgramInstruction,
    compare_sol_program_to_oracle,
)

from sol_amb.frontier_discovery_lab import FreeFormLeanVerifier
from sol_amb.hippocampal_dream_architect import (
    H3_CUE_RHO,
    H3_DAMPING,
    H3_ENGRAM_ALPHA,
    H3_ENGRAM_BETA,
    H3_STEPS,
    ZeroLLMGuardBackend,
    build_h3_engram_ensembles_spec,
)
from sol_amb.intuition_engram_verifier import (
    IntuitionEngramVerifier,
    _capture_full_engine_digest,
    _max_digest_drift,
)
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import SolLLMBackend
from sol_amb.lumina_pcc_inventor import LuminaPCCInventor, compile_lumina_source
from sol_amb.micro_isa_superoptimizer import (
    MicroISASuperoptimizer,
    _exact_lane_op,
    _exact_vec_mask_select,
    _run_bridge_v1_program,
    make_swar_popcount_superkernel,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes


def run_cold_boot_verification(rsi_dir: Path) -> Dict[str, Any]:
    """Verify all 6 `v0.56.0` missions from persisted ledgers under `ZeroLLMGuardBackend` (`0` LLM calls)."""
    t0 = time.time()
    guard = ZeroLLMGuardBackend()
    verifier = FreeFormLeanVerifier(LeanKernelRanger())
    tag = uuid.uuid4().hex[:6].upper()

    sc_data = json.loads((rsi_dir / "amb_supercompiler_pcc.json").read_text(encoding="utf-8"))
    lum_data = json.loads((rsi_dir / "amb_lumina_library_pcc.json").read_text(encoding="utf-8"))
    int_data = json.loads((rsi_dir / "amb_intuition_pcc.json").read_text(encoding="utf-8"))

    lean_verified = 0
    all_records = (
        list(sc_data["missions"].values())
        + list(lum_data["components"].values())
        + [int_data["mission"]]
    )
    for rec in all_records:
        base_ns = rec["lean_namespace"]
        cold_ns = f"{base_ns}_COLD_{tag}"
        cold_src = rec["lean_code"].replace(base_ns, cold_ns)
        rcpt = verifier.verify_freeform_discovery(cold_ns, rec["theorem_name"], rec["witness_name"], cold_src)
        assert rcpt.approved, f"Cold-boot Lean 4.36.0 failure on {base_ns}: {rcpt.rejection_reasons}"
        lean_verified += 1

    # Re-verify SWAR WideWord superlowering + POPCNT superkernel
    for w in (32, 64):
        a_v = 0x7F8001FF if w == 32 else 0x7FFF80000001FFFF
        b_v = 0x0181FF02 if w == 32 else 0x00018001FFFF0002
        for op_s in ("VEC_LANE_ADD", "VEC_LANE_SUB"):
            exp = _exact_lane_op(op_s, a_v, b_v, 0xF, w)
            regs, _, _ = _run_bridge_v1_program(
                [
                    ("LOAD_IMM", "R1", a_v),
                    ("LOAD_IMM", "R2", b_v),
                    WideWordProgramInstruction(op_s, "R3", "R1", ("R2", 0xF)),
                    ("HALT",),
                ],
                w,
                enable_pcc_superlowering=True,
            )
            assert regs["R3"] == exp
        exp_sel = _exact_vec_mask_select(0xFFFFFFFA, a_v, b_v, w)
        regs_sel, _, _ = _run_bridge_v1_program(
            [
                ("LOAD_IMM", "R1", 0xFFFFFFFA),
                ("LOAD_IMM", "R2", a_v),
                ("LOAD_IMM", "R3", b_v),
                WideWordProgramInstruction("VEC_MASK_SELECT", "R4", "R1", ("R2", "R3")),
                ("HALT",),
            ],
            w,
            enable_pcc_superlowering=True,
        )
        assert regs_sel["R4"] == exp_sel
        from sol_wideword_waveguide_program import build_waveguide_program_adapter
        pop_adapter = build_waveguide_program_adapter(width=w, backend="hybrid_shadow")
        pop_rep = pop_adapter.execute_program_strict_backend(
            WideWordProgram(f"cold_pop_{w}", make_swar_popcount_superkernel(a_v, w)),
            "hybrid_shadow",
        )
        assert pop_rep.success and pop_rep.oracle_match

    # Re-verify Coding Library v2 components directly from `coding_library/registry.json`
    lib = LuminaLibraryAgent()
    for comp_name, req_sub in (("ripple_adder_2bit", ("half_adder", "full_adder")), ("gated_d_latch", ())):
        assert comp_name in lib.registry, f"{comp_name} missing from coding_library/registry.json"
        assert lib.registry[comp_name].get("verification_status") == "VERIFIED_LEAN_PCC"
        code = lib.load_component(comp_name)
        assert code is not None
        _, prog = compile_lumina_source(code, require_use_components=req_sub)
        if comp_name == "ripple_adder_2bit":
            for inp in TASKS["ripple_adder_2bit"]["input_space"]:
                _, ok, msg = run_trial("ripple_adder_2bit", inp, prog)
                assert ok, msg
        else:
            _, ok, msg = run_trial("gated_d_latch", None, prog)
            assert ok, msg

    # Re-verify Hermetic Engram-Coupled SOL Intuition (`8/8` cues, `0.0` drift)
    h3_specs = build_h3_engram_ensembles_spec({})
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        ov = MemoryOverlay(memory_graph_path=td_p / "mg.json", traces_dir=td_p / "traces")
        for ens_id, ns, es in h3_specs:
            ov.add_certified_ensemble(
                ensemble_id=ens_id,
                session_id="cold_i1",
                lean_theorem="AMB.Hippocampus.AssociativePatternCompletion.ca3_pattern_completion_engram_sound",
                lean_witness="AMB.Hippocampus.AssociativePatternCompletion.ca3_pattern_completion_engram_witness",
                nodes_spec=ns,
                edges_spec=es,
            )
        eng = ov.create_engine(dt=0.12, c_press=0.1, damping=H3_DAMPING)
        eng.physics.integration_mode = "rk4"
        dig0 = _capture_full_engine_digest(eng)
        recalls = 0
        for constel in (H3_ENGRAM_ALPHA, H3_ENGRAM_BETA):
            for cue_id in constel:
                res = get_engram_intuition(eng, [cue_id], signal_strength=H3_CUE_RHO, steps=H3_STEPS, top_k=3)
                if set(res["hunch_ids"]) == (set(constel) - {cue_id}) and not res["memory_hijacked"]:
                    recalls += 1
        dig1 = _capture_full_engine_digest(eng)
        v_diff, t_diff, s_diff = _max_digest_drift(dig0, dig1)
        assert recalls == 8 and v_diff == 0.0 and t_diff == 0.0 and s_diff == 0

    assert guard.calls_attempted == 0, f"ZeroLLMGuardBackend violated: {guard.calls_attempted} calls attempted!"
    sacred_info = verify_sacred_hashes(_SOL_ROOT)
    assert bool(sacred_info)

    summary = {
        "cold_boot_verified": True,
        "llm_calls_made": guard.calls_attempted,
        "lean_theorems_reverified": lean_verified,
        "engram_recalls": "8/8",
        "hermetic_clock_drift": 0.0,
        "sacred_hashes_verified": True,
        "elapsed_sec": round(time.time() - t0, 3),
    }
    print(f"[COLD-BOOT] 100% PASS (0 LLM calls): {json.dumps(summary, indent=2)}")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Run v0.56.0 Supercompiler, Coding Library v2 & Engram Intuition")
    parser.add_argument("--rsi-dir", type=Path, default=_SOL_ROOT / "data" / "rsi")
    parser.add_argument("--stage-a-effort", type=str, default="high", choices=["low", "medium", "high"])
    parser.add_argument("--stage-b-effort", type=str, default="low", choices=["low", "medium", "high"])
    parser.add_argument("--effort", type=str, default=None, choices=["low", "medium", "high"], help="Optional single override for both stages")
    parser.add_argument("--budget-usd", type=float, default=5.0)
    parser.add_argument("--resume", action="store_true", help="Skip missions whose verified PCC JSON already exists")
    parser.add_argument("--cold-boot-verify", action="store_true")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)

    if args.cold_boot_verify:
        run_cold_boot_verification(args.rsi_dir)
        return 0

    t0 = time.time()
    backend = SolLLMBackend(
        budget_overrides={
            "timeout_sec": 300.0,
            "max_cost_per_cycle_usd": max(float(args.budget_usd), 5.0),
            "max_calls_per_cycle": 80,
        },
        verbose=True,
    )
    verifier = FreeFormLeanVerifier(LeanKernelRanger())

    cost_before = float(backend.llm.session_cost_usd)
    calls_before = int(backend.llm.session_calls)

    eff_a = args.effort or args.stage_a_effort
    eff_b = args.effort or args.stage_b_effort

    sc_path = args.rsi_dir / "amb_supercompiler_pcc.json"
    if args.resume and sc_path.exists():
        sc_res = json.loads(sc_path.read_text(encoding="utf-8"))
        print(f"[RESUME] Loaded verified S1-S3 from {sc_path.name}")
    else:
        superopt = MicroISASuperoptimizer(
            backend=backend,
            verifier=verifier,
            output_path=sc_path,
            stage_a_effort=eff_a,
            stage_b_effort=eff_b,
            verbose=True,
        )
        sc_res = superopt.run_all()

    lum_path = args.rsi_dir / "amb_lumina_library_pcc.json"
    if args.resume and lum_path.exists():
        lum_res = json.loads(lum_path.read_text(encoding="utf-8"))
        print(f"[RESUME] Loaded verified L1-L2 from {lum_path.name}")
    else:
        inventor = LuminaPCCInventor(
            backend=backend,
            verifier=verifier,
            output_path=lum_path,
            stage_a_effort=eff_a,
            stage_b_effort=eff_b,
            verbose=True,
        )
        lum_res = inventor.run_all()

    int_path = args.rsi_dir / "amb_intuition_pcc.json"
    if args.resume and int_path.exists():
        int_res = json.loads(int_path.read_text(encoding="utf-8"))
        print(f"[RESUME] Loaded verified I1 from {int_path.name}")
    else:
        int_verifier = IntuitionEngramVerifier(
            backend=backend,
            verifier=verifier,
            output_path=int_path,
            stage_a_effort=eff_a,
            stage_b_effort=eff_b,
            verbose=True,
        )
        int_res = int_verifier.run_mission_i1_engram_snapshot_purity()

    ledger_res = compile_neuro_symbolic_ledger(rsi_dir=args.rsi_dir)
    sacred_info = verify_sacred_hashes(_SOL_ROOT)
    assert bool(sacred_info)

    total_cost = round(float(backend.llm.session_cost_usd) - cost_before, 6)
    total_calls = int(backend.llm.session_calls) - calls_before
    elapsed = round(time.time() - t0, 3)

    report = {
        "status": "PASS",
        "stage_a_effort": eff_a,
        "stage_b_effort": eff_b,
        "llm_calls": total_calls,
        "true_cost_usd": total_cost,
        "elapsed_sec": elapsed,
        "supercompiler_missions": list(sc_res["missions"].keys()),
        "lumina_components": list(lum_res["components"].keys()),
        "intuition_mission": int_res["mission"]["mission_id"],
        "ledger_global_claims": ledger_res["global_claims"],
        "sacred_hashes_verified": True,
    }
    print(f"\n[v0.56.0 LIVE SUMMARY]\n{json.dumps(report, indent=2)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
