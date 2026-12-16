#!/usr/bin/env python3
"""
End-to-End Verification Suite: Level 14 Partitioned SWAR Vector SIMD, Geodesic Tree
Reductions & 8-Bank 64-Bit H-CAM Associative Recall Omega (ω) CSM Scaling
(`tools/sol-amb/tests/test_logos_omega_level14_simd_hcam.py`)
====================================================================================
Verifies:
  1. Lean 4.36.0 `AMB.SOL.SimdHcam` zero-custom-axiom theorems (13 theorems & Lakatosian
     refutations for SWAR carry-blocking, Geodesic monoid tree reductions, and 8-bank H-CAM
     unique-tag associative recall) + live `lakatos_check_waveguide_physics` probes,
  2. Partitioned SWAR `execute_partitioned_simd_kogge_stone` isolation across `uint8x8`,
     `uint16x4`, `uint32x2`, and `uint64x1` on unmodified 3-stage `koggeStone8`,
  3. 8-Bank 64-Bit H-CAM associative recall & 3-stage binary `HCAMReductionTree` assembly
     + duplicate-tag wave-superposition barrier,
  4. Incremental `Level 10 -> 11 -> 12 -> 13 -> 14` Sovereign Runtime ladder, triple PCC
     gating, ALL 9 Sovereign Rangers (`Phase`, `Boundary`, `PDM`, `Carry`, `Fabric`, 20-gate
     `WaveguideArithmetic`, `HCAM`, `SIMD`, `SovereignRuntime`) -> `PromotionCourt`,
     multi-cycle Level 14 shadow burn-in, and 6-way adversarial fault-injection + rollback,
  5. Live 65-basin 2-Cluster `Spine_0` `SOLEngine` RK4 recall parity across Level 14
     8-bank H-CAM, Partitioned SWAR SIMD, and Geodesic Tree Reductions + sacred SHA-256 checks.
"""

from __future__ import annotations

import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_RSI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_amb.contracts import ComputableGuardContract, SymbolicConjectureCapsule
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel14Bridge
from sol_amb.realizer_dsl import WaveguidePhysicsSpec, lakatos_check_waveguide_physics
from sol_geodesic_reduction import (
    build_reduction_tree as build_geodesic_reduction_tree,
    execute_reduction_tree,
    validate_reduction_tree,
)
from sol_interlane_prefix_carry import (
    LaneCarryGeneratePropagate,
    execute_partitioned_simd_kogge_stone,
    simd_boundary_kill_mask,
)
from sol_logos_level14_simd_hcam_omega_csm import (
    OmegaLogosSimdHcamVM,
    assemble_hcam_64bit_reduction_tree,
    default_level13_14_hcam_cases,
    default_level14_simd_geodesic_cases,
    pack_simd_elements_to_u64,
    unpack_u64_to_simd_elements,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_simd_hcam_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for thm in (
        "AMB.SOL.SimdHcam.sol_omega_simd_uint8x8_kogge_stone_isolated",
        "AMB.SOL.SimdHcam.sol_omega_simd_uint16x4_kogge_stone_partitioned",
        "AMB.SOL.SimdHcam.sol_omega_simd_uint16x4_element_add_mod_exact",
        "AMB.SOL.SimdHcam.sol_omega_simd_uint32x2_splits_into_dual_ks4",
        "AMB.SOL.SimdHcam.sol_omega_unmasked_simd_carry_bleed_witness",
        "AMB.SOL.SimdHcam.geodesic_monoid_tree_eq_foldl",
        "AMB.SOL.SimdHcam.sol_omega_geodesic_vreduce_or_tree_eq_fold",
        "AMB.SOL.SimdHcam.sol_omega_geodesic_vreduce_xor_tree_eq_fold",
        "AMB.SOL.SimdHcam.sol_omega_geodesic_vreduce_sum_tree_eq_fold",
        "AMB.SOL.SimdHcam.sol_omega_geodesic_vreduce_sub_unsound_witness",
        "AMB.SOL.SimdHcam.sol_omega_hcam_unique_tag_bank_recall_exact",
        "AMB.SOL.SimdHcam.sol_omega_hcam_8bank_reduction_tree_exact",
        "AMB.SOL.SimdHcam.sol_omega_hcam_duplicate_tag_collision_witness",
    ):
        ranger.register_theorem_binding(thm, "audit_simd_hcam", "sha_simd_hcam")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="LEVEL14_SIMD_HCAM_OMEGA_CSM",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract("g_l14", "Level 14 SIMD + H-CAM audit", 1, "l14_v1"),
            lean_theorem_full_name=thm,
            target_pass_id="audit_simd_hcam",
            target_transform_sha256="sha_simd_hcam",
            ast_interface_bits=22,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed for {thm}: {rec.rejection_reason}"
        assert set(rec.axioms_used).issubset(allowed_axioms)

    # All 3 Lakatosian probes catch SWAR carry bleed, non-associative VREDUCE_SUB, and duplicate H-CAM tags
    err_swar = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_swar",
            description="Unmasked SWAR",
            law_family="simd_swar_geodesic_hcam_scaling",
            lean_proof_tactics="rfl",
            enforce_simd_subword_carry_kill=False,
        )
    )
    assert err_swar is not None and "leaked carry" in err_swar["reason"]

    err_geo = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_geo",
            description="Non-associative VREDUCE_SUB",
            law_family="simd_swar_geodesic_hcam_scaling",
            lean_proof_tactics="rfl",
            forbid_nonassociative_geodesic_reduction=False,
        )
    )
    assert err_geo is not None and "VREDUCE_SUB" in err_geo["reason"]

    err_hcam = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_hcam",
            description="Duplicate H-CAM tag",
            law_family="simd_swar_geodesic_hcam_scaling",
            lean_proof_tactics="rfl",
            require_unique_hcam_tag_match=False,
        )
    )
    assert err_hcam is not None and "H-CAM tag collision" in err_hcam["reason"]


def test_partitioned_swar_kogge_stone_geodesic_and_hcam_tree_parity() -> None:
    assert simd_boundary_kill_mask("uint8x8") == (True,) * 8
    assert simd_boundary_kill_mask("uint16x4") == (False, True, False, True, False, True, False, True)
    assert simd_boundary_kill_mask("uint32x2") == (False, False, False, True, False, False, False, True)
    assert simd_boundary_kill_mask("uint64x1") == (False,) * 8

    # All-generating domino input: verify boundary carries are strictly killed per SIMD mode!
    domino_gp = [LaneCarryGeneratePropagate(i, True, True) for i in range(8)]
    ks_u8 = execute_partitioned_simd_kogge_stone(domino_gp, mode="uint8x8", carry_in=True)
    assert ks_u8.carries == [False] * 8 and ks_u8.carry_out is False

    ks_u16 = execute_partitioned_simd_kogge_stone(domino_gp, mode="uint16x4", carry_in=True)
    assert ks_u16.carries == [False, True, False, True, False, True, False, True]
    assert ks_u16.carry_out is False

    ks_u32 = execute_partitioned_simd_kogge_stone(domino_gp, mode="uint32x2", carry_in=True)
    assert ks_u32.carries == [False, True, True, True, False, True, True, True]
    assert ks_u32.carry_out is False

    ks_u64 = execute_partitioned_simd_kogge_stone(domino_gp, mode="uint64x1", carry_in=False)
    assert ks_u64.carries == [False, True, True, True, True, True, True, True]
    assert ks_u64.carry_out is True

    # Geodesic tree reductions match left-fold across uint8x8 and uint16x4
    for mode, op, vals, expected in (
        ("uint8x8", "VREDUCE_SUM", [30, 40, 50, 60, 10, 20, 15, 25], 250),
        ("uint16x4", "VREDUCE_XOR", [0xCAFE, 0xBABE, 0x8BAD, 0xF00D], 0xCAFE ^ 0xBABE ^ 0x8BAD ^ 0xF00D),
        ("uint32x2", "VREDUCE_OR", [0xF000000F, 0x01234560], 0xF123456F),
    ):
        tree = build_geodesic_reduction_tree(mode, op)
        assert validate_reduction_tree(tree) is True
        assert tree.depth <= 3
        assert execute_reduction_tree(vals, tree) == expected
        packed = pack_simd_elements_to_u64(mode, vals)
        assert unpack_u64_to_simd_elements(mode, packed) == vals

    # 8-Bank H-CAM reduction tree reconstructs full 64-bit word
    target_word = 0xCAFEBABE8BADF00D
    bank_map = {i: (target_word >> (8 * i)) & 0xFF for i in range(8)}
    assembled, depth = assemble_hcam_64bit_reduction_tree(0x1040, bank_map)
    assert assembled == target_word
    assert depth == 4


def test_sovereign_ladder_level11_to_14_all_9_rangers_burnin_and_6_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaLevel14Bridge(synthesis_mode="auto")
    rep = bridge.run(
        runtime_mode="sandbox",
        include_full_sol_engine=False,
        burnin_cycles=3,
        run_fault_audit=True,
    )

    assert rep.rc2_capability_valid is True
    assert rep.omega_pcc_certificate.kernel_approved is True
    assert rep.multilane_pcc_certificate.kernel_approved is True
    assert rep.simd_hcam_pcc_certificate.kernel_approved is True

    assert rep.level11_runtime_result.success is True and rep.level11_runtime_result.final_level == 11
    assert rep.level12_runtime_result.success is True and rep.level12_runtime_result.final_level == 12
    assert rep.level13_runtime_result.success is True and rep.level13_runtime_result.final_level == 13
    assert rep.level14_runtime_result.success is True and rep.level14_runtime_result.final_level == 14
    assert rep.final_sovereign_level == 14

    assert [hc.assembled_word for hc in rep.level14_simd_hcam_fast_report.hcam_cases] == [
        0xCAFEBABE8BADF00D,
        0x0123456789ABCDEF,
    ]
    assert [sc.final_results for sc in rep.level14_simd_hcam_fast_report.simd_cases] == [
        [0, 0, 0, 4, 4, 44, 254, 0],
        [0xFFFF, 0x0FFF, 0xFFFF, 0x7FFF],
        [0x00000000, 0x01000002],
        [250],
        [0x0BE0],
    ]

    # ALL 9 Sovereign Rangers patrolled and approved by PromotionCourt!
    assert len(rep.ranger_actors) == 9
    assert set(rep.ranger_actors) == {
        "Boundary Ranger",
        "Carry Ranger",
        "Fabric Ranger",
        "HCAM Ranger",
        "PDM Ranger",
        "Phase Ranger",
        "SIMD Ranger",
        "Sovereign Runtime Ranger",
        "Waveguide Arithmetic Ranger",
    }
    assert rep.waveguide_arithmetic_20_gates_all_passed is True
    assert rep.hcam_all_packets_ready is True
    assert rep.simd_all_packets_ready is True
    assert rep.promotion_court_approved is True
    assert rep.runtime_ledger_report.passed_validation is True

    entry_types = {e.entry_type for e in rep.runtime_ledger_report.entries}
    assert "omega_csm_level11_execution" in entry_types
    assert "omega_csm_multilane_execution" in entry_types
    assert "omega_csm_level14_simd_hcam_execution" in entry_types

    assert rep.burnin_report is not None
    assert rep.burnin_report.passed_audit is True
    assert rep.burnin_carrier_registry_stable is True
    assert rep.burnin_active_tables_untouched is True

    assert len(rep.fault_audit_cases) == 6
    assert rep.all_fault_audits_passed is True
    for fc in rep.fault_audit_cases:
        assert fc.blocked_or_quarantined is True, fc.fault_id
        assert fc.rollback_verified is True, fc.fault_id
        assert fc.active_registry_untouched is True, fc.fault_id


def test_live_65_basin_full_sol_engine_rk4_level14_simd_geodesic_and_hcam_parity() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    vm14 = OmegaLogosSimdHcamVM()

    # Representative 65-basin 2-Cluster `Spine_0` SOLEngine RK4 trials covering:
    #   - 8-bank 64-bit H-CAM recall (`0xCAFEBABE_8BADF00D`),
    #   - `uint8x8` partitioned SWAR `VADD`,
    #   - `uint32x2` `Spine_0` carry-killed SWAR `VADD`,
    #   - `uint8x8` depth-3 geodesic `VREDUCE_SUM`,
    #   - `uint16x4` depth-2 geodesic `VREDUCE_XOR`.
    hcam_sub = default_level13_14_hcam_cases()[:1]
    simd_all = default_level14_simd_geodesic_cases()
    simd_sub = [simd_all[0], simd_all[2], simd_all[3], simd_all[4]]

    rep_rk4 = vm14.execute_suite(
        hcam_cases=hcam_sub,
        simd_cases=simd_sub,
        backend="full_sol_engine_rk4",
    )
    assert rep_rk4.all_hcam_passed is True
    assert rep_rk4.all_simd_passed is True
    assert rep_rk4.all_cases_passed is True
    assert rep_rk4.active_tables_overwritten is False
    assert rep_rk4.worst_min_active_register_mass > 100.0
    assert rep_rk4.hcam_cases[0].assembled_word == 0xCAFEBABE8BADF00D
    assert [sc.final_results for sc in rep_rk4.simd_cases] == [
        [0, 0, 0, 4, 4, 44, 254, 0],
        [0x00000000, 0x01000002],
        [250],
        [0x0BE0],
    ]

    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    assert sacred_before == sacred_after
