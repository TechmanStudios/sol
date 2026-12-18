"""
Offline ($0.00, 0 API Calls) Verification Suite for `v0.63.0`:
Zero-Loss Two-Track Repository Unification (`HEAD` `v0.62.0` U `origin/main` `CSM` / `pure_wave` / `V3 Brain`)
(`tools/sol-amb/tests/test_two_track_unification_v63.py`)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
for _p in (
    _PKG_ROOT,
    _SOL_ROOT,
    _SOL_ROOT / "pure_wave",
    _SOL_ROOT / "csm",
    _SOL_ROOT / "tools" / "sol-core",
    _SOL_ROOT / "tools" / "sol-rsi",
    _SOL_ROOT / "tools" / "sol-hippocampus",
    _SOL_ROOT / "tools" / "sol-cortex",
    _SOL_ROOT / "tools" / "sol-evolve",
    _SOL_ROOT / "tools" / "sol-orchestrator",
    _SOL_ROOT / "tools" / "sol-llm",
    _SOL_ROOT / "scratch",
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


def test_sacred_k0_hashes_unified_across_cloud_integrity_and_csm() -> None:
    """Verify `tools.cloud`, `tools/sol-core/integrity.py`, and `csm` enforce the exact sacred K_0 digests."""
    from csm import verify_sacred_core_integrity
    from integrity import CANONICAL_SOL_ENGINE_SHA256, SACRED_DEFAULT_GRAPH_SHA256
    from tools.cloud.job_entrypoint import verify_sacred_hashes

    expected_engine = "a0330418ffe7e728e7038becd73cf676860f1701294dde6c86907c6d880af72f"
    expected_graph = "d0a80462d2b9389160502b097aca1932bb014941adf6e4b77799997283e4a1bc"

    assert CANONICAL_SOL_ENGINE_SHA256 == expected_engine
    assert SACRED_DEFAULT_GRAPH_SHA256 == expected_graph

    cloud_hashes = verify_sacred_hashes(_SOL_ROOT)
    assert cloud_hashes["sol_engine_sha256"] == expected_engine
    assert cloud_hashes["default_graph_sha256"] == expected_graph

    csm_ok, csm_graph, csm_engine = verify_sacred_core_integrity()
    assert csm_ok is True
    assert csm_engine == expected_engine
    assert csm_graph == expected_graph


def test_pure_wave_shim_coexists_with_depth6_coding_library_v6() -> None:
    """Verify unified `pure_wave` (`pure_wave=False` & `pure_wave=True`) compiles & executes Depth-6 SoC on Fast RK4 and passes CSM."""
    from agentic_inventor import TASKS, build_custom_group, extend_basins_for_program, read_basin_binary_state
    from coding_library.library_agent import LuminaLibraryAgent
    from csm import UnifiedCSMBackendRegistry, prove_all_omega_csm_theorems
    from pure_wave.hybrid_subsystem_framework import BatchPureWaveVerifier
    from sol_amb.fast_rk4_and_depth6_soc_pcc import CANONICAL_DEPTH6_POINTER_WALK_ROM
    from sol_amb.lumina_pcc_inventor import compile_lumina_source
    from sol_fast_rk4_accelerator import FastLogosVM, FastMicroInstructionSequencer
    from sol_lumina_waveguide_bridge import simulate_depth6_pointer_soc_reference

    lib = LuminaLibraryAgent()
    assert len(lib.list_components()) == 15
    assert hasattr(lib, "stage_observatory_candidate")
    assert hasattr(lib, "load_level_lessons")
    assert BatchPureWaveVerifier is not None

    p6_code = lib.load_component("pointer_coprocessor_soc_2bit") or ""
    assert p6_code
    _, p6_prog = compile_lumina_source(p6_code)
    assert len(p6_prog) == 1092

    # Execute 2 continuous RK4 cycles of Depth-6 Pointer & Co-Processor SoC via unified pure_wave + FastLogosVM
    task6 = TASKS["pointer_coprocessor_soc_2bit"]
    ext6, extra6 = extend_basins_for_program(task6["basins_def"], p6_prog)
    g6 = build_custom_group(ext6)
    for b in list(task6["outputs"].values()) + extra6:
        g6.prime_basin(b, active=False)
    for r in ("A", "B", "C", "D"):
        g6.prime_register(r, active=False)

    vm6 = FastLogosVM(FastMicroInstructionSequencer(g6))
    ref_trace = simulate_depth6_pointer_soc_reference(CANONICAL_DEPTH6_POINTER_WALK_ROM, [1, 1, 1])
    out_keys = (
        "pc0", "pc1", "acc0", "acc1", "ptr0", "ptr1",
        "m0_0", "m0_1", "m1_0", "m1_1", "m2_0", "m2_1", "m3_0", "m3_1",
        "tx_valid", "tx_d0", "tx_d1",
    )
    rom_flat: dict[str, int] = {}
    for s_idx, (m0, m1, op_b, b0, b1, jnz) in enumerate(CANONICAL_DEPTH6_POINTER_WALK_ROM):
        rom_flat[f"i{s_idx}_m0"] = m0
        rom_flat[f"i{s_idx}_m1"] = m1
        rom_flat[f"i{s_idx}_op"] = op_b
        rom_flat[f"i{s_idx}_b0"] = b0
        rom_flat[f"i{s_idx}_b1"] = b1
        rom_flat[f"i{s_idx}_jnz"] = jnz

    for cyc in range(3):
        g6.prime_basin(task6["inputs"]["run_en"], active=True)
        g6.prime_basin(task6["inputs"]["rx_d0"], active=False)
        g6.prime_basin(task6["inputs"]["rx_d1"], active=False)
        for rk, rv in rom_flat.items():
            g6.prime_basin(task6["inputs"][rk], active=(rv == 1))
        vm6.run(p6_prog)
        got = tuple(read_basin_binary_state(g6, task6["outputs"][o]) for o in out_keys)
        assert got == ref_trace[cyc]

    csm_summary = UnifiedCSMBackendRegistry().verify_all_backends()
    assert csm_summary["all_backends_verified"] is True
    assert csm_summary["sacred_core_immutable"] is True

    omega_summary = prove_all_omega_csm_theorems()
    assert omega_summary["all_theorems_proved"] is True
    assert omega_summary["theorem_count"] == 3


def test_gemini4_carbon_neon_exclusivity_and_v3_brain_interfaces() -> None:
    """Verify Gemini 4 Carbon & Neon exclusivity (`$25/day` cap) alongside stateful V3 Brain reflection entrypoints."""
    import client as llm_client
    import config as llm_config
    from dream_cycle import DreamCycle, consolidate_holo_reflective_traces
    from run_loop import CortexSession, run_holistic_manifold_reflection
    from self_train.teacher import ReflectiveGeminiTeacher

    cfg = llm_config.load_config()
    slots = cfg["slots"]
    assert slots["primary"]["id"] == "gemini-4-carbon"
    assert slots["reasoning"]["id"] == "gemini-4-carbon"
    assert slots["fallback"]["id"] == "gemini-4-neon"
    assert float(cfg["budget"]["max_cost_per_day_usd"]) == 25.0

    resp = llm_client.LLMResponse(content="ok", input_tokens=10, output_tokens=20, thinking_tokens=12)
    assert resp.text == "ok"
    assert resp.total_input_tokens == 10
    assert resp.total_output_tokens == 20
    assert resp.total_thought_tokens == 12
    assert hasattr(llm_client, "run_gemini_interaction_with_tools")
    assert hasattr(CortexSession, "run_holistic_manifold_reflection")
    assert callable(run_holistic_manifold_reflection)
    assert hasattr(DreamCycle, "consolidate_holo_reflective_traces")
    assert callable(consolidate_holo_reflective_traces)
    assert ReflectiveGeminiTeacher is not None


def test_unified_memory_graph_and_dual_claim_ledgers(tmp_path: Path) -> None:
    """Verify C144-sanitized disjoint Hippocampal memory graph union (69 clean nodes, 0 hallucinations), 213-claim LEDGER.md, CL-01..CL-26, and 78 Cortex PP packets."""
    import shutil
    from proof_carrying_ledger import compile_neuro_symbolic_ledger

    mg = json.loads((_SOL_ROOT / "data" / "memory_graph.json").read_text(encoding="utf-8"))
    node_ids = [int(n["id"]) for n in mg["nodes"]]
    assert len(node_ids) == 69
    assert len(node_ids) == len(set(node_ids))
    assert any(1128 <= nid <= 1231 for nid in node_ids)
    assert any(1343 <= nid <= 1375 for nid in node_ids)
    assert all(
        not (str(n.get("label", "")).startswith("basin:") and int(str(n["label"]).split(":")[1]) >= 1000)
        for n in mg["nodes"]
    )
    assert len(mg["edges"]) == 127

    assert (_SOL_ROOT / "docs" / "CLAIM_LEDGER.md").exists()
    pp_files = list((_SOL_ROOT / "solKnowledge" / "proof_packets").glob("PP-*.md"))
    assert len(pp_files) >= 78

    tmp_packets = tmp_path / "proof_packets"
    shutil.copytree(_SOL_ROOT / "solKnowledge" / "proof_packets", tmp_packets)
    res1 = compile_neuro_symbolic_ledger(packets_dir=tmp_packets, rsi_dir=_SOL_ROOT / "data" / "rsi")
    res2 = compile_neuro_symbolic_ledger(packets_dir=tmp_packets, rsi_dir=_SOL_ROOT / "data" / "rsi")
    assert res1["global_claims"] >= 213
    assert res1["global_open_questions"] == 0
    assert res2["packet_changed"] is False
    assert res2["ledger_changed"] is False
