#!/usr/bin/env python3
"""
Verification Suite for:
  1. Lean-4-Verified `LuminaCompiler` / `LogosCompiler` Pinned Register Allocator Patch
     (`AMB.SOL.sol_thm_pinned_unary_not_sound` & `sol_thm_pinned_binary_aliased_op_sound`), and
  2. Persistent `K_0`-Verified Theorem Ledger (`AMBPersistentTheoremStore`) + `sol-hippocampus`
     `DreamCycle` & `rsi_engine.py` Multi-Run Consolidation Hooks.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any, Dict, List
from unittest.mock import MagicMock, patch

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_LLM = _SOL_ROOT / "tools" / "sol-llm"
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_SOL_HIPPO = _SOL_ROOT / "tools" / "sol-hippocampus"
_SOL_SCRATCH = _SOL_ROOT / "scratch"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_LLM, _SOL_CORE, _SOL_RSI, _SOL_HIPPO, _SOL_SCRATCH):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_amb.contracts import ComputableGuardContract, SymbolicConjectureCapsule
from sol_amb.demo_llm_conjecture_loop import build_default_replay_backend
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import ScriptedReplayLLMBackend
from sol_amb.persistent_store import (
    AMBPersistentTheoremStore,
    _compute_entry_integrity_hash,
)
from sol_amb.realizer_inventor import AMBAcceleratedInventor, AMBRealizerRegistry
from sol_amb.rsi_bridge import build_saturated_v0_environment, run_amb_consolidation_cycle


def test_lumina_compiler_pinned_not_and_aliased_op_rk4_verification() -> None:
    """
    Verifies both the Lean 4.36.0 zero-axiom allocator proofs in `AMB.SOLSubstrate`
    and physical `SOLEngine` RK4 execution of nested `NOT` / De Morgan / aliased circuits.
    """
    ranger = LeanKernelRanger()
    for thm in (
        "AMB.SOL.sol_thm_pinned_unary_not_sound",
        "AMB.SOL.sol_thm_pinned_binary_aliased_op_sound",
    ):
        ranger.register_theorem_binding(thm, "noop_alloc_audit", "sha_alloc")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="REGISTER_ALLOCATOR_SOUNDNESS",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract("g_alloc", "Pinned register invariant", 1, "alloc_v1"),
            lean_theorem_full_name=thm,
            target_pass_id="noop_alloc_audit",
            target_transform_sha256="sha_alloc",
            ast_interface_bits=16,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True
        assert rec.axioms_used == ()

    # Previously failing nested-NOT + De Morgan half_adder (`y` live in B while inverting `x ^ y` in C)
    demorgan_half_adder = """
from lumina_compiler import LuminaAgent
class FixedDeMorganHalfAdder(LuminaAgent):
    def configure(self):
        self.inputs = {"x": "Basin_A", "y": "Basin_B"}
        self.outputs = {"sum": "Basin_SUM", "cout": "Basin_Cout"}
    def flow(self):
        self.sum = ~(~(self.x ^ self.y))
        self.cout = ~((~self.x) | (~self.y))
"""
    _, reg_v0 = build_saturated_v0_environment()
    inv = AMBAcceleratedInventor(reg_v0)

    t_raw = inv.evaluate_candidate("half_adder", demorgan_half_adder, use_amb_passes=False)
    t_v0 = inv.evaluate_candidate("half_adder", demorgan_half_adder, use_amb_passes=True)
    assert t_raw.passed is True, f"Raw RK4 failed after compiler fix: {t_raw.message}"
    assert t_v0.passed is True, f"v0-accelerated failed after compiler fix: {t_v0.message}"
    assert t_v0.pde_rk4_steps > 0


def test_persistent_store_multi_run_hydration_zero_llm_calls_and_tamper_rejection(
    tmp_path: Path,
) -> None:
    """
    Verifies:
      1. Night 1 discovers, proves in Lean 4.36.0, promotes, and persists 3 passes to disk.
      2. Night 2 cold-boots from disk, re-verifies all 3 passes in Lean 4.36.0, makes ZERO
         redundant LLM calls, and achieves full RK4 speedup (`5,725` steps, `Xi = 0.0`).
      3. Adversarial tampering on disk (both naive edits and forged integrity hashes with
         `sorry` proofs) is strictly blocked by `AMBPersistentTheoremStore.hydrate_into_registry`.
    """
    ledger_file = tmp_path / "amb_promoted_theorems.json"

    # Night 1: Discover and persist
    rep1, sum1 = run_amb_consolidation_cycle(
        session_id="DS-night-1",
        ledger_path=ledger_file,
        backend=build_default_replay_backend(),
    )
    assert ledger_file.exists()
    assert sum1["include_continuous"] is True
    assert sum1["include_waveguide"] is True
    assert sum1["hydrated_from_disk"] == 0
    assert sum1["newly_promoted_count"] == 24
    assert sum1["discrete_newly_promoted_count"] == 3
    assert sum1["continuous_physics"]["newly_promoted_count"] == 3
    assert sum1["waveguide_pcc"]["newly_promoted_count"] == 18
    assert sum1["persisted_new_count"] == 24
    assert rep1.verdict_equivalence_100pct is True

    # Night 2: Cold-boot with an EMPTY LLM script (any LLM call would fail!)
    zero_call_backend = ScriptedReplayLLMBackend([])
    rep2, sum2 = run_amb_consolidation_cycle(
        session_id="DS-night-2",
        ledger_path=ledger_file,
        backend=zero_call_backend,
    )
    assert sum2["hydrated_from_disk"] == 24
    assert sum2["discrete_hydrated_from_disk"] == 3
    assert sum2["continuous_physics"]["hydrated_from_disk"] == 3
    assert sum2["waveguide_pcc"]["hydrated_from_disk"] == 18
    assert sum2["newly_promoted_count"] == 0
    assert len(zero_call_backend.calls) == 0, "Hydrated passes should require 0 redundant LLM calls!"
    assert rep2.post_llm_discovery_rk4_steps == rep1.post_llm_discovery_rk4_steps
    assert rep2.xi_after_genesis == 0.0
    assert rep2.verdict_equivalence_100pct is True

    # Tamper Test A: Modify `rhs_pattern` on disk without updating `entry_integrity_sha256`
    tampered_a_path = tmp_path / "tampered_a.json"
    raw_data = json.loads(ledger_file.read_text(encoding="utf-8"))
    data_a = copy.deepcopy(raw_data)
    data_a["entries"][0]["spec"]["rhs_pattern"] = "b"
    tampered_a_path.write_text(json.dumps(data_a), encoding="utf-8")

    ranger_a, reg_a = build_saturated_v0_environment()
    hyd_a = AMBPersistentTheoremStore(tampered_a_path).hydrate_into_registry(ranger_a, reg_a)
    assert hyd_a.rejected_count == 1
    assert hyd_a.rejected_entries[0]["reason"] == "ENTRY_INTEGRITY_HASH_MISMATCH"
    assert hyd_a.loaded_count == 2

    # Tamper Test B: Forged `entry_integrity_sha256` with `sorry` proof -> caught by Lean 4.36.0 K_0!
    tampered_b_path = tmp_path / "tampered_b.json"
    data_b = copy.deepcopy(raw_data)
    e0 = data_b["entries"][0]
    e0["spec"]["lean_proof_tactics"] = "intro a b c\nsorry"
    e0["entry_integrity_sha256"] = _compute_entry_integrity_hash(
        kind=e0["kind"],
        spec_dict=e0["spec"],
        theorem_full_name=e0["theorem_full_name"],
        pass_id=e0["pass_id"],
        transform_sha256=e0["transform_sha256"],
    )
    tampered_b_path.write_text(json.dumps(data_b), encoding="utf-8")

    ranger_b, reg_b = build_saturated_v0_environment()
    hyd_b = AMBPersistentTheoremStore(tampered_b_path).hydrate_into_registry(
        ranger_b, reg_b, verify_with_lean_kernel=True
    )
    assert hyd_b.rejected_count == 1
    assert "LEAN_K0_REJECTED" in hyd_b.rejected_entries[0]["reason"]
    assert hyd_b.loaded_count == 2


def test_hippocampus_dream_cycle_and_rsi_engine_amb_hooks(tmp_path: Path) -> None:
    """
    Tests `DreamCycle(enable_amb=True)` recording promoted Lean 4 theorems into Hippocampal
    `MemoryOverlay` + `summary.json`, followed by `rsi_engine._try_amb_theorem_consolidation`
    hydrating those persisted theorems on the subsequent RSI cycle!
    """
    import dream_cycle
    import rsi_engine

    ledger_file = tmp_path / "hippo_rsi_amb_ledger.json"
    empty_sessions_dir = tmp_path / "cortex_sessions"
    empty_sessions_dir.mkdir()
    dream_out_dir = tmp_path / "dream_sessions"

    added_findings: List[Dict[str, Any]] = []
    fake_overlay = MagicMock()
    fake_overlay.memory_nodes = []
    fake_overlay.add_finding.side_effect = lambda **kw: added_findings.append(kw)

    dc = dream_cycle.DreamCycle(
        max_sessions=1,
        dry_run=False,
        enable_amb=True,
        amb_ledger_path=ledger_file,
        amb_backend=build_default_replay_backend(),
    )
    dc._sessions_dir = empty_sessions_dir
    dc._dream_dir = dream_out_dir
    dc._overlay = fake_overlay

    with patch.object(dream_cycle, "compact_memory", return_value={}), patch.object(
        dream_cycle, "memory_stats", return_value={"node_count": 3, "edge_count": 0}
    ):
        dream_summary = dc.run()

    assert "amb_consolidation" in dream_summary
    amb_info = dream_summary["amb_consolidation"]
    assert amb_info["newly_promoted_count"] == 24
    assert "continuous_physics" in amb_info
    assert amb_info["continuous_physics"]["post_amb_engine_steps"] == 5
    assert "waveguide_pcc" in amb_info
    assert amb_info["waveguide_pcc"]["rc2_all_decisions_valid"] is True
    assert amb_info["waveguide_pcc"]["rc2_session_verified"] is True
    assert amb_info["waveguide_pcc"]["rc2_replay_verified"] is True
    assert amb_info["waveguide_pcc"]["autotuner_selected_form"] == "channel_kernelized"
    assert len(added_findings) == 24
    assert all("amb_theorem" in f["tags"] for f in added_findings)
    assert sum("amb_domain:discrete_circuit" in f["tags"] for f in added_findings) == 3
    assert sum("amb_domain:continuous_physics" in f["tags"] for f in added_findings) == 3
    assert sum("amb_domain:waveguide_pcc" in f["tags"] for f in added_findings) == 18

    # Next RSI cycle hydrates all 24 theorems (3 discrete + 3 continuous + 18 Omega CSM waveguide) with 0 LLM calls!
    zero_backend = ScriptedReplayLLMBackend([])
    rsi_summary = rsi_engine._try_amb_theorem_consolidation(
        cycle_id=42,
        ledger_path=ledger_file,
        backend=zero_backend,
    )
    assert rsi_summary is not None
    assert rsi_summary["hydrated_from_disk"] == 24
    assert rsi_summary["newly_promoted_count"] == 0
    assert len(zero_backend.calls) == 0
