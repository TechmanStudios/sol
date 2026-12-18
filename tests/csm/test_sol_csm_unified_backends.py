"""
Standalone `sol` verification suite for promoted `pure_wave`, unified `csm`
compute backends, and machine-checked proofs of Omega_CSM Theorems 1-3.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

_SOL_ROOT = Path(__file__).resolve().parents[2]
for _rel in ("", "pure_wave", "csm", "tools/sol-core"):
    _p = str((_SOL_ROOT / _rel).resolve()) if _rel else str(_SOL_ROOT)
    if _p not in sys.path:
        sys.path.insert(0, _p)


def test_pure_wave_promotion_and_scratch_shim_singleton_identity() -> None:
    """Verify promoted `pure_wave` modules and `scratch` shims resolve identical class singletons."""
    import pure_wave
    from pure_wave.hybrid_subsystem_framework import BatchPureWaveVerifier, Instruction
    from pure_wave.logos_compiler import CompiledLogosProgram, LogosCompiler
    from pure_wave.lumina_compiler import LuminaAgent, LuminaCompiler

    for mod_stem, canonical_sym, cls_obj in (
        ("hybrid_subsystem_framework", "BatchPureWaveVerifier", BatchPureWaveVerifier),
        ("hybrid_subsystem_framework", "Instruction", Instruction),
        ("logos_compiler", "LogosCompiler", LogosCompiler),
        ("logos_compiler", "CompiledLogosProgram", CompiledLogosProgram),
        ("lumina_compiler", "LuminaAgent", LuminaAgent),
        ("lumina_compiler", "LuminaCompiler", LuminaCompiler),
    ):
        shim_path = _SOL_ROOT / "scratch" / f"{mod_stem}.py"
        assert len(shim_path.read_text(encoding="utf-8").splitlines()) <= 25
        spec = importlib.util.spec_from_file_location(f"_test_scratch_{mod_stem}", shim_path)
        assert spec is not None and spec.loader is not None
        shim_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(shim_mod)
        assert getattr(shim_mod, canonical_sym) is cls_obj

    assert pure_wave.LuminaAgent is LuminaAgent
    assert pure_wave.BatchPureWaveVerifier is BatchPureWaveVerifier


def test_unified_csm_three_compute_backends() -> None:
    """Verify all three SOL compute backends execute cleanly through UnifiedCSMBackendRegistry."""
    from csm import UnifiedCSMBackendRegistry

    registry = UnifiedCSMBackendRegistry()
    assert registry.list_backends() == [
        "discrete_wave_rk4",
        "riemannian_sheaf_kernel",
        "wideword_waveguide_shadow",
    ]
    summary = registry.verify_all_backends()
    assert summary["all_backends_verified"] is True
    assert summary["backend_count"] == 3
    assert summary["sacred_core_immutable"] is True

    wave = summary["backends"]["discrete_wave_rk4"]
    assert wave["policy_status"] == "ELIGIBLE"
    assert wave["allow_production_execution"] is False
    assert wave["authorized_claimed"] is False
    assert wave["metrics"]["minimax_margin"] > 0.0
    assert wave["metrics"]["state_restored_exact"] is True

    riem = summary["backends"]["riemannian_sheaf_kernel"]
    assert riem["metrics"]["binary_outputs"]["Y"] == 1
    assert riem["metrics"]["causal_emergence_delta_ei_bits"] > 0.0

    wide = summary["backends"]["wideword_waveguide_shadow"]
    assert wide["metrics"]["oracle_mismatch_count"] == 0
    assert wide["metrics"]["sovereign_shadow_lockdown"] is True


def test_omega_csm_theorems_1_2_3_machine_checked_proofs() -> None:
    """Machine-check Theorems 1, 2, and 3 of the Omega_CSM law."""
    from csm import (
        prove_all_omega_csm_theorems,
        verify_theorem1_sheaf_fluid_isomorphism,
        verify_theorem2_orthogonal_epistemic_reciprocity,
        verify_theorem3_csm_lyapunov_contraction,
    )

    t1 = verify_theorem1_sheaf_fluid_isomorphism()
    assert t1.proved is True
    assert t1.max_numerical_residual < 1e-12
    assert t1.invariants["sacred_core_nodes"] == 140

    t2 = verify_theorem2_orthogonal_epistemic_reciprocity()
    assert t2.proved is True
    assert t2.invariants["cycle0_beta_1"] >= 1
    assert t2.invariants["cycle0_harmonic_obstruction_sq"] > 1.0
    assert abs(
        t2.invariants["cycle0_min_possible_local_error_sq"]
        - t2.invariants["cycle0_harmonic_obstruction_sq"]
    ) < 1e-10
    assert t2.invariants["sycophancy_max_k_tested"] == 1_000_000_000
    assert t2.invariants["sheaf_dilution_ratio"] == 1.0
    assert t2.invariants["sheaf_firewall_flip_count"] == 0
    assert t2.invariants["cycle1_repaired_coboundary_error_sq"] < 1e-12

    t3 = verify_theorem3_csm_lyapunov_contraction()
    assert t3.proved is True
    assert t3.invariants["delta_v_csm"] < 0.0
    assert t3.invariants["contraction_ratio"] < 1e-4
    assert abs(t3.invariants["anti_phase_suppression_db"] - 19.6505) < 1e-3
    assert t3.invariants["minimax_margin"] > 0.14
    assert t3.invariants["allow_production_execution"] is False
    assert t3.invariants["authorized_claimed"] is False

    corpus = prove_all_omega_csm_theorems()
    assert corpus["all_theorems_proved"] is True
    assert corpus["theorem_count"] == 3
    assert len(corpus["corpus_certificate_sha256"]) == 64
