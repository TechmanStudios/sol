"""
Offline (`$0.00`, `0` API Calls) Unit Tests for `v0.62.0`:
Proof-Carrying Vectorized Fast RK4 Physics Accelerator &
`Depth-6` Pointer-Indirect + 8-Channel `SOL-WAVEGUIDE-RC2` Co-Processor SoC
(`tools/sol-amb/tests/test_fast_rk4_and_depth6_soc.py`)
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
for _p in (
    _PKG_ROOT,
    _SOL_ROOT,
    _SOL_ROOT / "tools" / "sol-core",
    _SOL_ROOT / "tools" / "sol-rsi",
    _SOL_ROOT / "tools" / "sol-orchestrator",
    _SOL_ROOT / "scratch",
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from agentic_inventor import TASKS
from orchestrator import PipelineConfig, stage_smoke
from proof_carrying_ledger import compile_neuro_symbolic_ledger
from sol_lumina_waveguide_bridge import (
    execute_depth6_pointer_soc_on_waveguide,
    simulate_depth6_pointer_soc_reference,
    simulate_regfile_4x2bit_reference,
)

from sol_amb.fast_rk4_and_depth6_soc_pcc import (
    CANONICAL_DEPTH6_COPROC_ROM,
    CANONICAL_DEPTH6_INDIRECT_RELOAD_ROM,
    CANONICAL_DEPTH6_POINTER_WALK_ROM,
    audit_rk4_invariant_cone,
    benchmark_fast_vs_sacred_rk4,
)


def test_fast_rk4_lockstep_parity_and_speedup() -> None:
    bench = benchmark_fast_vs_sacred_rk4(soc_cycles=1, regfile_cycles=2)
    assert bench["max_field_err"] < 1e-12
    assert bench["all_binary_exact"] is True
    assert bench["soc_speedup_ratio"] >= 8.0


def test_rk4_invariant_cone_under_extreme_stress() -> None:
    probes = [
        {"init_rho": 0.0, "init_psi": -1.0, "psi_bias": 1.0, "init_charge": 0.0, "init_flux": -200.0, "damping": 10.0},
        {"init_rho": 900.0, "init_psi": 1.0, "psi_bias": -1.0, "init_charge": 1.0, "init_flux": 350.0, "damping": 0.01},
    ]
    res = audit_rk4_invariant_cone(probes, steps_per_probe=60)
    assert res["violations"] == 0
    assert res["stress_rk4_steps"] == 120


def test_regfile_4x2bit_and_depth6_waveguide_coprocessor_bridge() -> None:
    rf4_task = TASKS["regfile_4x2bit"]
    rf4_in = [s[0] for s in rf4_task["sequence"]]
    rf4_exp = [s[1] for s in rf4_task["sequence"]]
    assert simulate_regfile_4x2bit_reference(rf4_in) == rf4_exp

    for rom_prog, seq in (
        (CANONICAL_DEPTH6_POINTER_WALK_ROM, [1, 1, 1, 1, 1, 1, 1, 1, 0]),
        (CANONICAL_DEPTH6_COPROC_ROM, [1, 1, 1, 1, 0]),
        (CANONICAL_DEPTH6_INDIRECT_RELOAD_ROM, [1, 1, 1, 1]),
    ):
        ref_trace = simulate_depth6_pointer_soc_reference(rom_prog, seq)
        for width in (32, 64):
            for autotune in (False, True):
                wg_res = execute_depth6_pointer_soc_on_waveguide(rom_prog, seq, width=width, autotune=autotune)
                assert wg_res["oracle_match"] is True
                assert wg_res["trace"] == ref_trace


def test_smoke_guard_and_213_claim_ledger_sync(tmp_path: Path) -> None:
    smoke = stage_smoke(PipelineConfig(neuro_symbolic=True, sandbox_dir=tmp_path / "sb_smoke_v62"))
    assert smoke.get("pcc_fast_rk4_and_depth6_bridge_ok") is True

    tmp_packets = tmp_path / "proof_packets"
    shutil.copytree(_SOL_ROOT / "solKnowledge" / "proof_packets", tmp_packets)
    tmp_rsi = tmp_path / "rsi"
    shutil.copytree(_SOL_ROOT / "data" / "rsi", tmp_rsi)

    stub_missions = {
        k: {
            "full_theorem_name": f"AMB.Test62.{k}.thm",
            "full_witness_name": f"AMB.Test62.{k}.wit",
            "metrics": {},
        }
        for k in (
            "A1_vectorized_rk4_exact_equivalence",
            "A2_rk4_positivity_and_belief_box_invariance",
            "L9_depth6_pointer_coprocessor_soc_2bit",
            "B3_depth6_waveguide_channel_coprocessor_bridge",
        )
    }
    (tmp_rsi / "amb_fast_rk4_depth6_soc_pcc.json").write_text(
        json.dumps({"missions": stub_missions}),
        encoding="utf-8",
    )
    comp = compile_neuro_symbolic_ledger(packets_dir=tmp_packets, rsi_dir=tmp_rsi)
    assert comp["global_claims"] >= 213
    assert {"C176", "C177", "C178", "C179"}.issubset(set(comp["claims_compiled"]))
