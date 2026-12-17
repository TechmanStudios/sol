#!/usr/bin/env python3
"""
Offline Unit & Zero-LLM Cold-Boot Tests (`test_closed_loop_autopoietic_brain.py`)
=================================================================================
Executes with `0` live LLM API calls in isolated `tmp_path` directories:
  1. Verifies Hippocampal hallucination quarantine (`rhoMax >= 1000`), duplicate
     parallel edge deduplication, and `memory -> core (1..140)` edge preservation.
  2. Verifies H1 homeostasis, H2 `d = 20.0` purely additive Dead-Zone OR-Relay,
     H3 `d = 25.0` phase-locked CA3 `4/4` pattern-completion engrams, core
     immutability in RAM & disk, and `ZeroLLMGuardBackend` cold-boot coexistence.
  3. Verifies idempotent compilation of `amb_neuro_symbolic.md` (`C135`–`C146`)
     and `LEDGER.md` (`Q13`–`Q15` resolution).
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

_TESTS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _TESTS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_HIPPOCAMPUS = _SOL_ROOT / "tools" / "sol-hippocampus"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_HIPPOCAMPUS, _SOL_RSI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import memory_store
from memory_overlay import MemoryOverlay
from memory_store import MemoryEdge, MemoryNode, write_trace
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from sol_amb.hippocampal_dream_architect import (
    ZeroLLMGuardBackend,
    audit_memory_graph_pathology,
    consolidate_and_verify_cold_boot,
    evaluate_h1_homeostasis_candidate,
    evaluate_h2_deadzone_relay_candidate,
    evaluate_h3_pattern_completion_candidate,
)


def test_memory_store_hallucination_quarantine_and_edge_dedup(tmp_path: Path) -> None:
    traces_dir = tmp_path / "traces"
    mg_path = tmp_path / "memory_graph.json"

    # 1. Legitimate core-anchored basin node (`rhoMax = 1`) with 4 duplicate parallel edges to core node 1
    legit_node = MemoryNode(
        id=1001,
        label="basin:1:1,22,13:0.8",
        confidence=0.85,
        tags=["basin:1:1,22,13:0.8", "rhoMax:1"],
    )
    dup_edges = [
        MemoryEdge(from_id=1001, to_id=1, w0=0.20 + 0.02 * i, kind="memory", source_session="s1")
        for i in range(4)
    ]
    write_trace("s1", "add", legit_node, dup_edges, traces_dir=traces_dir)

    # 2. Self-referential hallucination cascade node (`rhoMax = 1126 >= 1000`)
    halluc_node = MemoryNode(
        id=1129,
        label="basin:1126:1126,1122,1123:0.9",
        confidence=0.90,
        tags=["basin:1126:1126,1122,1123:0.9", "rhoMax:1126"],
    )
    halluc_edges = [MemoryEdge(from_id=1129, to_id=1126, w0=0.30, kind="memory", source_session="s2")]
    write_trace("s2", "add", halluc_node, halluc_edges, traces_dir=traces_dir)

    compacted = memory_store.compact(
        quarantine_hallucinations=True,
        traces_dir=traces_dir,
        memory_graph_path=mg_path,
    )
    assert compacted["meta"]["quarantined_hallucinations"] == 1
    pathology = audit_memory_graph_pathology(compacted)
    assert pathology["hallucinated_node_count"] == 0
    assert pathology["duplicate_parallel_edges"] == 0

    kept_ids = [n["id"] for n in compacted["nodes"]]
    assert kept_ids == [1001]
    assert len(compacted["edges"]) == 1
    assert compacted["edges"][0]["from_id"] == 1001
    assert compacted["edges"][0]["to_id"] == 1


def test_core_immutability_guard_rejects_core_to_core_edges(tmp_path: Path) -> None:
    ov = MemoryOverlay(
        memory_graph_path=tmp_path / "mg.json",
        traces_dir=tmp_path / "traces",
    )
    with pytest.raises(ValueError, match="Core-immutability violation"):
        ov.add_certified_ensemble(
            ensemble_id="IllegalCoreEdit",
            session_id="test",
            lean_theorem="AMB.Fake.thm",
            lean_witness="AMB.Fake.wit",
            nodes_spec=[{"slot": "m0", "custom_mass": 0.1}],
            edges_spec=[{"u": 33, "v": 23, "w0": 5.0}],
        )


def test_zero_llm_guard_raises_on_any_call() -> None:
    guard = ZeroLLMGuardBackend()
    with pytest.raises(RuntimeError, match="ZeroLLMGuardBackend violation"):
        guard.complete_json("forbidden prompt")
    assert guard.calls_attempted == 1


def test_h1_h2_h3_physics_and_unified_zero_llm_cold_boot(tmp_path: Path) -> None:
    h1_params = {"mass_base": 0.15, "mass_conf_span": 0.25, "max_heuristic_w0": 0.28}
    h2_params = {
        "k_fibers": 8,
        "neuron_group": "tech",
        "custom_mass": 1e-6,
        "W_r": 35.0,
        "b_r": -2.6,
        "w_in": 12.0,
        "w_out": 12.0,
    }
    h3_params = {
        "k_broadband_hub": 4,
        "k_spirit_deep": 6,
        "custom_mass": 1e-6,
        "W_r_hub": 30.0,
        "b_r_hub": -4.5,
        "W_r_deep": 30.0,
        "b_r_deep": -3.6,
        "w_hub": 12.0,
        "w_deep_spirit": 12.0,
        "w_deep_bridge": 6.0,
    }

    ev1 = evaluate_h1_homeostasis_candidate(h1_params)
    assert ev1["passed"] is True
    assert ev1["cured_hijacks"] == 0
    assert ev1["legacy_hijacks"] > 0

    ev2 = evaluate_h2_deadzone_relay_candidate(h2_params)
    assert ev2["passed"] is True
    assert ev2["truth_table_correct"] == 4
    assert ev2["memory_hijacks"] == 0

    ev3 = evaluate_h3_pattern_completion_candidate(h3_params)
    assert ev3["passed"] is True
    assert ev3["exact_4of4_recalls"] == 8
    assert ev3["cross_engram_leaks"] == 0

    cold = consolidate_and_verify_cold_boot(
        h1_params=h1_params,
        h2_params=h2_params,
        h2_theorem="AMB.Hippocampus.CorticalDeadZoneRelay.hippocampal_deadzone_relay_sound",
        h2_witness="AMB.Hippocampus.CorticalDeadZoneRelay.hippocampal_deadzone_relay_witness",
        h3_params=h3_params,
        h3_theorem="AMB.Hippocampus.AssociativePatternCompletion.ca3_pattern_completion_engram_sound",
        h3_witness="AMB.Hippocampus.AssociativePatternCompletion.ca3_pattern_completion_engram_witness",
        memory_graph_path=tmp_path / "cold_memory_graph.json",
        traces_dir=tmp_path / "cold_traces",
        dream_session_id="DS-TEST-COLDBOOT",
    )
    assert cold["cold_boot_passed"] is True
    assert cold["llm_calls_during_cold_boot"] == 0
    assert cold["core_immutability"]["verified"] is True
    assert cold["unified_h2_deadzone_relay"]["correct"] == 4
    assert cold["unified_h3_ca3_pattern_completion"]["exact_4of4_recalls"] == 8


def test_proof_carrying_ledger_compiler_idempotency(tmp_path: Path) -> None:
    src_packets = _SOL_ROOT / "solKnowledge" / "proof_packets"
    dst_packets = tmp_path / "proof_packets"
    dst_domains = dst_packets / "domains"
    dst_domains.mkdir(parents=True, exist_ok=True)

    # Seed a pre-AMB fixture LEDGER.md (without C135..C146 and with Q13..Q15 OPEN) so Pass 1 always tests fresh compilation
    raw_ledger = (src_packets / "LEDGER.md").read_text(encoding="utf-8")
    seed_lines = []
    for ln in raw_ledger.splitlines():
        if "amb_neuro_symbolic" in ln:
            continue
        if ln.strip().startswith(("| Q13 |", "| Q14 |", "| Q15 |")):
            parts = ln.split("|")
            parts[-2] = " OPEN "
            ln = "|".join(parts)
        seed_lines.append(ln)
    (dst_packets / "LEDGER.md").write_text("\n".join(seed_lines) + "\n", encoding="utf-8")

    for md in (src_packets / "domains").glob("*.md"):
        if md.name != "amb_neuro_symbolic.md":
            shutil.copy2(md, dst_domains / md.name)

    res1 = compile_neuro_symbolic_ledger(
        packets_dir=dst_packets,
        rsi_dir=_SOL_ROOT / "data" / "rsi",
        date_override="2026-12-17",
    )
    assert res1["packet_changed"] is True
    assert res1["ledger_changed"] is True
    assert set(f"C{i}" for i in range(135, 147)).issubset(set(res1["claims_compiled"]))
    assert res1["global_open_questions"] == 0

    ledger_txt = (dst_packets / "LEDGER.md").read_text(encoding="utf-8")
    assert "| amb_neuro_symbolic | [amb_neuro_symbolic.md](domains/amb_neuro_symbolic.md) |" in ledger_txt
    assert "| C146 | amb_neuro_symbolic |" in ledger_txt
    assert "| Q13 | jeans_telekinetic |" in ledger_txt and "~~RESOLVED~~" in ledger_txt
    assert "| 0 open questions |" in ledger_txt

    # Pass 2 MUST produce zero modifications
    res2 = compile_neuro_symbolic_ledger(
        packets_dir=dst_packets,
        rsi_dir=_SOL_ROOT / "data" / "rsi",
        date_override="2026-12-17",
    )
    assert res2["packet_changed"] is False
    assert res2["ledger_changed"] is False
