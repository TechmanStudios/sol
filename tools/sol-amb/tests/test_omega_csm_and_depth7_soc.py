"""
Offline ($0.00, 0 API Calls) Verification Suite for `v0.64.0`:
`[LEAN-PCC]` Mechanization of `Omega_CSM` (`Theorems 1–3`) &
`Depth-7` Autonomous On-Manifold Co-Processor SoC (`Coding Library v7`, Claims `C180`–`C183`)
(`tools/sol-amb/tests/test_omega_csm_and_depth7_soc.py`)
"""

from __future__ import annotations

import shutil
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
    _SOL_ROOT / "tools" / "sol-orchestrator",
    _SOL_ROOT / "scratch",
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


def test_sacred_k0_and_sovereign_level50_default_deny() -> None:
    """Verify sacred K_0 digests and Level-50 `default_deny` runtime lockdown."""
    from csm import verify_sacred_core_integrity
    from sol_sovereign_runtime import SovereignRuntimePolicy
    from tools.cloud.job_entrypoint import verify_sacred_hashes

    h = verify_sacred_hashes(_SOL_ROOT)
    ok, graph_sha, engine_sha = verify_sacred_core_integrity()
    assert ok is True
    assert h["sol_engine_sha256"] == engine_sha == "a0330418ffe7e728e7038becd73cf676860f1701294dde6c86907c6d880af72f"
    assert h["default_graph_sha256"] == graph_sha == "d0a80462d2b9389160502b097aca1932bb014941adf6e4b77799997283e4a1bc"
    assert SovereignRuntimePolicy().allow_production_execution is False


def test_omega_csm_theorems_and_adversarial_audits() -> None:
    """Verify Omega_CSM Theorems 1-3 certificates and multi-regime deterministic audits (`$0.00`)."""
    from csm import prove_all_omega_csm_theorems
    from sol_amb.omega_csm_and_depth7_soc_pcc import (
        audit_csm_lyapunov_and_wave_backends,
        audit_orthogonal_epistemic_reciprocity,
        audit_sheaf_fluid_isomorphism_regimes,
    )

    corpus = prove_all_omega_csm_theorems()
    assert corpus["all_theorems_proved"] is True
    assert corpus["theorem_count"] == 3
    assert corpus["sacred_core_immutable"] is True

    r1 = audit_sheaf_fluid_isomorphism_regimes(
        [
            {
                "t_sec": 0.92,
                "rho_min": 1.0,
                "rho_max": 95.0,
                "psi_scale": 0.98,
                "flux_scale": 10.0,
                "c_press": 0.75,
                "damping": 0.9,
                "flip_batteries": True,
            }
        ],
        tolerance=1e-12,
    )
    assert r1["max_linf_residual"] < 1e-12
    assert r1["max_divergence_conservation_err"] < 1e-10

    r2 = audit_orthogonal_epistemic_reciprocity(
        [
            {
                "loop_demand": 4.5,
                "exact_offset_a": 12.0,
                "exact_offset_b": -19.0,
                "k_soft_criteria": 1000000000000,
            }
        ]
    )
    assert r2["firewall_flip_count"] == 0
    assert r2["sheaf_dilution_ratio"] == 1.0

    r3 = audit_csm_lyapunov_and_wave_backends(
        [
            {
                "steps": 60,
                "damping": 1.05,
                "quench_steps": 30,
                "contender_init_mass": 10.0,
                "counterfactual_init_mass": 35.0,
            }
        ]
    )
    assert r3["min_minimax_margin"] > 0.0
    assert r3["allow_production_execution"] is False
    assert r3["authorized_claimed"] is False


def test_csm_4th_neuro_symbolic_lean_pcc_backend_and_backward_compat() -> None:
    """Verify backward-compatible 3-backend default and opt-in 4th `NeuroSymbolicLeanPCCBackend`."""
    from csm import NeuroSymbolicLeanPCCBackend, UnifiedCSMBackendRegistry

    reg_default = UnifiedCSMBackendRegistry()
    assert reg_default.list_backends() == [
        "discrete_wave_rk4",
        "riemannian_sheaf_kernel",
        "wideword_waveguide_shadow",
    ]

    reg_full = UnifiedCSMBackendRegistry.with_neuro_symbolic_pcc()
    assert reg_full.list_backends() == [
        "discrete_wave_rk4",
        "riemannian_sheaf_kernel",
        "wideword_waveguide_shadow",
        "neuro_symbolic_lean_pcc",
    ]
    summary = reg_full.verify_all_backends()
    assert summary["all_backends_verified"] is True
    assert summary["backend_count"] == 4
    pcc_pkt = summary["backends"][NeuroSymbolicLeanPCCBackend.backend_id]
    assert pcc_pkt["verified"] is True
    assert pcc_pkt["allow_production_execution"] is False
    assert pcc_pkt["authorized_claimed"] is False
    assert pcc_pkt["metrics"]["component_name"] == "autonomous_coprocessor_soc_2bit"
    assert pcc_pkt["metrics"]["coding_library_component_count"] >= 16


def test_depth7_autonomous_soc_rk4_and_waveguide_cross_target_parity() -> None:
    """Verify Coding Library v7 `autonomous_coprocessor_soc_2bit` on FastLogosVM RK4 and 32/64-bit SOL-WAVEGUIDE-RC2."""
    from coding_library.library_agent import LuminaLibraryAgent
    from sol_amb.omega_csm_and_depth7_soc_pcc import (
        CANONICAL_DEPTH7_AUTONOMOUS_PIPELINE_ROM,
        CANONICAL_DEPTH7_BRANCH_HOLD_ROM,
        CANONICAL_DEPTH7_PTR_CHAIN_ROM,
        execute_depth7_autonomous_soc_on_fast_rk4,
    )
    from sol_lumina_waveguide_bridge import (
        execute_depth7_autonomous_soc_on_waveguide,
        simulate_depth7_autonomous_coprocessor_soc_reference,
    )

    lib = LuminaLibraryAgent()
    assert len(lib.list_components()) >= 16
    d7_code = lib.load_component("autonomous_coprocessor_soc_2bit") or ""
    assert d7_code
    meta = lib.registry["autonomous_coprocessor_soc_2bit"]
    assert meta["verification_status"] == "VERIFIED_LEAN_PCC"
    assert meta["uses_components"] == [
        "pointer_coprocessor_soc_2bit",
        "half_adder",
        "accumulator_2bit",
    ]

    # Continuous RK4 closed-loop verification on FastLogosVM (zero external rx feedback!)
    rk4_res = execute_depth7_autonomous_soc_on_fast_rk4(
        d7_code,
        CANONICAL_DEPTH7_AUTONOMOUS_PIPELINE_ROM,
        [1, 1, 1, 1, 0],
    )
    assert rk4_res["cycles_passed"] == 5
    assert rk4_res["logos_vm_instructions"] >= 1100

    for rom_prog, seq, i_acc in (
        (CANONICAL_DEPTH7_AUTONOMOUS_PIPELINE_ROM, [1, 1, 1, 1, 0], 0),
        (CANONICAL_DEPTH7_PTR_CHAIN_ROM, [1, 1, 1, 1, 0], 2),
        (CANONICAL_DEPTH7_BRANCH_HOLD_ROM, [1, 1, 1, 1], 0),
    ):
        ref_trace = simulate_depth7_autonomous_coprocessor_soc_reference(rom_prog, seq, init_acc=i_acc)
        if rom_prog == CANONICAL_DEPTH7_AUTONOMOUS_PIPELINE_ROM:
            assert rk4_res["trace"] == ref_trace
        for width in (32, 64):
            for autotune in (False, True):
                wg = execute_depth7_autonomous_soc_on_waveguide(
                    rom_prog, seq, width=width, autotune=autotune, init_acc=i_acc
                )
                assert wg["oracle_match"] is True
                assert wg["ram0_ram1_alias"] == "NO_ALIAS"
                assert wg["trace"] == ref_trace


def test_stage_smoke_and_217_claim_idempotent_ledger(tmp_path: Path) -> None:
    """Verify `stage_smoke` v0.64.0 guard and 217-claim idempotent `LEDGER.md` compilation."""
    from orchestrator import PipelineConfig, stage_smoke
    from proof_carrying_ledger import compile_neuro_symbolic_ledger

    smoke = stage_smoke(PipelineConfig(neuro_symbolic=True, sandbox_dir=tmp_path / "sb_smoke_v64"))
    assert smoke.get("pcc_omega_csm_and_depth7_soc_ok") is True

    tmp_packets = tmp_path / "proof_packets"
    shutil.copytree(_SOL_ROOT / "solKnowledge" / "proof_packets", tmp_packets)
    res1 = compile_neuro_symbolic_ledger(packets_dir=tmp_packets, rsi_dir=_SOL_ROOT / "data" / "rsi")
    res2 = compile_neuro_symbolic_ledger(packets_dir=tmp_packets, rsi_dir=_SOL_ROOT / "data" / "rsi")
    assert res1["global_claims"] >= 217
    assert res1["global_open_questions"] == 0
    assert {"C180", "C181", "C182", "C183"}.issubset(set(res1["claims_compiled"]))
    assert res2["packet_changed"] is False
    assert res2["ledger_changed"] is False
