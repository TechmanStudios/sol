#!/usr/bin/env python3
"""
CLI Runner: End-to-End 3-Domain 24-Theorem Live Gemini 4 (`Carbon` / `Neon`) + Lean 4.36.0
Consolidation & Cold-Boot Zero-LLM Hydration (`tools/sol-amb/sol_amb/demo_live_3domain_consolidation.py`)
=========================================================================================================
Executes `run_amb_consolidation_cycle` across ALL THREE SOL substrates:
  1. Discrete Circuit Domain (`3` theorems: 2 Channel Ia AST supercompilations + 1 Phase 3 ΔL Post-clone barrier)
  2. Continuous `SOLEngine` Physics Domain (`3` theorems: isobaric fast-forward, causal lightcone, 3-bucket cone)
  3. Waveguide & Omega CSM `SOL-WAVEGUIDE-RC2` Domain (`18` theorem families, Levels 11 -> 50)

Modes:
  - `--mode live`:              100% live Gemini 4 (`gemini-4-carbon` / `gemini-4-neon`) API calls via `SolLLMBackend`,
                                persisting all 24/24 K_0-verified theorems to `data/rsi/amb_promoted_theorems.json`.
  - `--mode cold-boot-zero-llm`: Hydrates all 24/24 theorems from disk under `ZeroLLMGuardBackend` (`0` LLM calls!),
                                re-verifying every theorem in Lean 4.36.0 and asserting identical physical speedups.
  - `--mode replay`:            Offline deterministic replay validation.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
for _p in (_PKG_ROOT, _SOL_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_amb.demo_llm_conjecture_loop import build_default_replay_backend
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import (
    ALLOWED_GEMINI4_MODELS,
    SolLLMBackend,
    ZeroLLMGuardBackend,
)
from sol_amb.persistent_store import (
    DEFAULT_THEOREM_LEDGER_PATH,
    AMBPersistentTheoremStore,
)
from sol_amb.rsi_bridge import run_amb_consolidation_cycle
from tools.cloud.job_entrypoint import verify_sacred_hashes


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Run 3-Domain 24-Theorem Live Gemini 4 + Lean 4.36.0 Consolidation or Zero-LLM Cold-Boot"
    )
    ap.add_argument(
        "--mode",
        choices=("live", "cold-boot-zero-llm", "replay"),
        default="live",
        help="Execution mode: 'live' (Gemini 4 Carbon/Neon), 'cold-boot-zero-llm' (0 LLM calls), or 'replay'.",
    )
    ap.add_argument(
        "--clean-ledger",
        action="store_true",
        help="Remove existing persistent ledger before running (for clean Stage 2 live discovery).",
    )
    ap.add_argument(
        "--ledger-path",
        type=str,
        default=str(DEFAULT_THEOREM_LEDGER_PATH),
        help="Path to amb_promoted_theorems.json persistent ledger.",
    )
    ap.add_argument(
        "--telemetry-out",
        type=str,
        default=str(_SOL_ROOT / "data" / "rsi" / "amb_live_synthesis_telemetry.json"),
        help="Path to write structured telemetry JSON for live benchmark audit.",
    )
    ap.add_argument(
        "--max-repair-rounds",
        type=int,
        default=4,
        help="Max Lakatos + Lean 4.36.0 compiler repair rounds per theorem.",
    )
    args = ap.parse_args()

    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    ledger_path = Path(args.ledger_path).resolve()

    if args.clean_ledger and args.mode == "live":
        if ledger_path.exists():
            ledger_path.unlink()
            print(f"[PRE-CLEAN] Removed existing ledger at {ledger_path} for clean 24-theorem live discovery.")

    if args.mode == "live":
        backend: Any = SolLLMBackend(verbose=True)
    elif args.mode == "cold-boot-zero-llm":
        backend = ZeroLLMGuardBackend()
    else:
        backend = build_default_replay_backend(include_continuous=True, include_waveguide=True)

    session_tag = f"AMB-3DOM-{args.mode.upper()}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    print("=" * 104)
    print(f"SOL-AMB 3-DOMAIN 24-THEOREM CONSOLIDATION ({session_tag})")
    print(f"  Mode         : {args.mode}")
    print(f"  Lean Version : {LeanKernelRanger().get_lean_version()}")
    print(f"  Ledger Path  : {ledger_path}")
    print("=" * 104)

    t0 = time.perf_counter()
    disc_report, summary = run_amb_consolidation_cycle(
        session_id=session_tag,
        ledger_path=ledger_path,
        backend=backend,
        verify_persisted_in_lean=True,
        include_continuous=True,
        include_waveguide=True,
        max_repair_rounds=args.max_repair_rounds,
    )
    wall_sec = round(time.perf_counter() - t0, 3)
    sacred_after = verify_sacred_hashes(_SOL_ROOT)

    cont_s = summary["continuous_physics"]
    wg_s = summary["waveguide_pcc"]

    print("\n" + "=" * 104)
    print(f"CONSOLIDATION SUMMARY (wall_time={wall_sec:.2f}s)")
    print("=" * 104)
    print(f"  Hydrated From Disk   : {summary['hydrated_from_disk']} passes")
    print(f"  Newly Promoted       : {summary['newly_promoted_count']} theorems")
    print(f"  Newly Persisted      : {summary['persisted_new_count']} entries")
    print(
        f"  [1] Discrete Circuit : RK4 {summary['raw_rk4_steps']:,} -> {disc_report.v0_saturated_rk4_steps:,} (v0) -> "
        f"{summary['post_amb_rk4_steps']:,} | Xi {summary['xi_before_genesis']:.2f} -> {summary['xi_after_genesis']:.2f} | "
        f"verdict_eq={summary['verdict_equivalence_100pct']}"
    )
    print(
        f"  [2] Continuous SOL   : steps {cont_s['raw_engine_steps']:,} -> {cont_s['post_amb_engine_steps']:,} "
        f"(ops {cont_s['raw_work_ops']:,} -> {cont_s['post_amb_work_ops']:,}) | "
        f"Xi {cont_s['xi_before_genesis']:.2f} -> {cont_s['xi_after_genesis']:.2f} | "
        f"verdict_eq={cont_s['verdict_equivalence_100pct']} (max_err={cont_s['max_metric_abs_error']:.2e})"
    )
    print(
        f"  [3] Waveguide & CSM  : phys_ops {wg_s['raw_physical_ops']:,} -> {wg_s['post_pcc_physical_ops']:,} | "
        f"Xi {wg_s['xi_before_genesis']:.2f} -> {wg_s['xi_mid_after_pdm_genesis']:.2f} -> {wg_s['xi_after_genesis']:.2f} | "
        f"verdict_eq={wg_s['verdict_equivalence_100pct']} | val_eq={wg_s['value_equivalence_100pct']} | "
        f"rc2_session={wg_s['rc2_session_verified']} | rc2_replay={wg_s['rc2_replay_verified']}"
    )

    llm_session_info: Dict[str, Any] = {}
    if isinstance(backend, SolLLMBackend):
        llm_session_info = backend.llm.session_summary()
        print(
            f"  [LLM] Gemini 4 Usage : calls={llm_session_info['calls']}, "
            f"tokens_in={llm_session_info['tokens_in']:,}, tokens_out={llm_session_info['tokens_out']:,}, "
            f"cost=${llm_session_info['cost_usd']:.4f}"
        )
    elif isinstance(backend, ZeroLLMGuardBackend):
        llm_session_info = {"calls": backend.call_count}
        print(f"  [ZeroLLMGuard] Calls : {backend.call_count} (strictly 0 permitted)")

    for idx, thm in enumerate(summary.get("newly_promoted_theorems", []), 1):
        print(
            f"  [{idx:02d}] ({thm['domain']}) {thm['theorem_name']} -> {thm['pass_id']} | "
            f"models={thm['models_used']} | rounds={thm['repair_rounds']} | "
            f"k0_lat={thm['verification_latency_sec']:.3f}s | axioms={thm['axioms_used']} | score={thm['score']}"
        )
    print("=" * 104)

    store_entries = AMBPersistentTheoremStore(ledger_path).list_entries()

    if args.mode in ("live", "replay"):
        assert len(store_entries) == 24, f"Expected 24 persisted theorems in ledger, got {len(store_entries)}"
        if args.clean_ledger:
            assert summary["newly_promoted_count"] == 24, (
                f"Expected 24/24 newly promoted theorems on clean ledger, got {summary['newly_promoted_count']}"
            )
            assert summary["persisted_new_count"] == 24, (
                f"Expected 24/24 persisted theorems, got {summary['persisted_new_count']}"
            )
        if args.mode == "live":
            for e in store_entries:
                used_models = e.get("models_used", [])
                assert used_models, f"Entry {e.get('capsule_id')} missing models_used!"
                for m in used_models:
                    assert any(g in m for g in ALLOWED_GEMINI4_MODELS), (
                        f"Model governance violation in persisted entry {e.get('capsule_id')}: {m}"
                    )
                    assert "replay" not in m.lower(), f"Replay label detected in live run: {m}"

    elif args.mode == "cold-boot-zero-llm":
        assert isinstance(backend, ZeroLLMGuardBackend) and backend.call_count == 0, (
            f"Expected 0 LLM calls on cold-boot, got {backend.call_count}"
        )
        assert summary["hydrated_from_disk"] == 24, (
            f"Expected 24/24 hydrated passes, got {summary['hydrated_from_disk']}"
        )
        assert summary["discrete_hydrated_from_disk"] == 3
        assert cont_s["hydrated_from_disk"] == 3
        assert wg_s["hydrated_from_disk"] == 18
        assert summary["newly_promoted_count"] == 0

    assert summary["verdict_equivalence_100pct"] is True
    assert summary["xi_after_genesis"] == 0.0
    assert cont_s["verdict_equivalence_100pct"] is True
    assert cont_s["xi_after_genesis"] == 0.0
    assert wg_s["verdict_equivalence_100pct"] is True
    assert wg_s["value_equivalence_100pct"] is True
    assert wg_s["rc2_all_decisions_valid"] is True
    assert wg_s["rc2_session_verified"] is True
    assert wg_s["rc2_replay_verified"] is True
    assert wg_s["xi_after_genesis"] == 0.0
    assert sacred_before == sacred_after

    if args.mode in ("live", "cold-boot-zero-llm") and args.telemetry_out:
        out_path = Path(args.telemetry_out).resolve()
        if args.mode == "cold-boot-zero-llm":
            out_path = out_path.with_name(out_path.stem + "_coldboot.json")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "session_id": session_tag,
            "mode": args.mode,
            "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "wall_time_sec": wall_sec,
            "lean_version": LeanKernelRanger().get_lean_version(),
            "sacred_hashes_before": sacred_before,
            "sacred_hashes_after": sacred_after,
            "llm_session_summary": llm_session_info,
            "discrete_v0_saturated_rk4_steps": disc_report.v0_saturated_rk4_steps,
            "discrete_valid_rk4_before": disc_report.valid_circuits_rk4_before_llm,
            "discrete_valid_rk4_after": disc_report.valid_circuits_rk4_after_llm,
            "discrete_doomed_rk4_before": disc_report.doomed_mutations_rk4_before_llm,
            "discrete_doomed_rk4_after": disc_report.doomed_mutations_rk4_after_llm,
            "consolidation_summary": summary,
            "ledger_entry_count": len(store_entries),
        }
        out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"[TELEMETRY] Wrote structured audit payload to {out_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
