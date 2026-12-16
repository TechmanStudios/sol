#!/usr/bin/env python3
"""
End-to-End Verification Suite: 32-Bit (Level 12, 4-Lane) & 64-Bit (Level 13, 8-Lane 2-Cluster)
Multi-Lane Omega (ω) CSM Scaling (`tools/sol-amb/tests/test_logos_omega_multilane_scaling.py`)
=============================================================================================
Verifies:
  1. Lean 4.36.0 `AMB.SOL.MultiLane` zero-custom-axiom theorems (`sol_omega_kogge_stone_4lane_exact`,
     `sol_omega_kogge_stone_8lane_exact`, `sol_omega_carry_select_wideword_add_exact`,
     `sol_omega_borrow_select_wideword_sub_exact`, `sol_omega_multilane_fabric_pml_lyapunov`) +
     Lakatosian refutations of `any(generate)` phantom carries and 64-bit `Spine_0` carry cuts,
  2. Logarithmic 4-lane (depth-2) and 8-lane (depth-3) `execute_kogge_stone_prefix_carry` exactness
     against `PrefixCarry` and integer arithmetic across domino, blocking-lane, and cross-cluster cases,
  3. 32-channel (32-bit) and 64-channel (64-bit) shadow carrier relocation & registry immutability,
  4. Incremental `Level 11 -> Level 12 -> Level 13` Sovereign Runtime ladder, dual PCC gating,
     all 7 Sovereign Rangers (`Phase`, `Boundary`, `PDM`, `Carry`, `Fabric`, 20-gate
     `WaveguideArithmetic`, `SovereignRuntime`) -> `PromotionCourt`, multi-cycle 32/64-bit shadow
     burn-in, and 6-way adversarial fault-injection + automatic rollback,
  5. Full 33-basin (32-bit, 4-bus) and 65-basin (64-bit, 8-bus 2-Cluster `Spine_0`) live
     `SOLEngine` RK4 recall parity across all 8 32/64-bit cases + sacred SHA-256 immutability.
"""

from __future__ import annotations

import copy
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
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaMultiLaneBridge
from sol_amb.realizer_dsl import WaveguidePhysicsSpec, lakatos_check_waveguide_physics
from sol_hierarchical_waveguide_fabric import build_hierarchical_waveguide_topology
from sol_interlane_prefix_carry import (
    InterLaneCarryPlan,
    build_prefix_carry_tree,
    compute_lane_generate_propagate,
    execute_kogge_stone_prefix_carry,
)
from sol_logos_level11_omega_csm import (
    LEGACY_NONPRIME_LEVEL11_PERIODS,
    RELOCATED_PRIME_OMEGA_PERIODS,
)
from sol_logos_multilane_omega_csm import (
    build_default_multilane_carrier_registry,
    relocate_multilane_carriers_shadow,
)
from sol_prefix_carry import validate_interlane_prefix_against_existing_carry
from sol_waveguide_arithmetic_pipeline import (
    compare_waveguide_arithmetic_oracle,
    execute_shadow_waveguide_arithmetic,
    plan_waveguide_addition,
    plan_waveguide_subtraction,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_multilane_carry_select_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for thm in (
        "AMB.SOL.MultiLane.sol_omega_kogge_stone_4lane_exact",
        "AMB.SOL.MultiLane.sol_omega_kogge_stone_8lane_exact",
        "AMB.SOL.MultiLane.sol_omega_carry_select_wideword_add_exact",
        "AMB.SOL.MultiLane.sol_omega_borrow_select_wideword_sub_exact",
        "AMB.SOL.MultiLane.sol_omega_naive_any_generate_carry_bug_witness",
        "AMB.SOL.MultiLane.sol_omega_split_cluster_spine_cut_witness",
        "AMB.SOL.MultiLane.sol_omega_multilane_fabric_pml_lyapunov",
    ):
        ranger.register_theorem_binding(thm, "audit_multilane", "sha_multilane")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="MULTILANE_OMEGA_CSM",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract("g_ml", "Multi-lane carry-select audit", 1, "ml_v1"),
            lean_theorem_full_name=thm,
            target_pass_id="audit_multilane",
            target_transform_sha256="sha_multilane",
            ast_interface_bits=20,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed for {thm}: {rec.rejection_reason}"
        assert set(rec.axioms_used).issubset(allowed_axioms)

    # Lakatos refutations catch naive any(generate) and 64-bit Spine_0 carry cuts
    bad_any = WaveguidePhysicsSpec(
        law_id="bad_any",
        description="Flawed any(generate)",
        law_family="multilane_carry_select_wideword_scaling",
        lean_proof_tactics="rfl",
        forbid_naive_any_generate_carry=False,
        preserve_cluster_spine_carry=True,
    )
    err_any = lakatos_check_waveguide_physics(bad_any)
    assert err_any is not None and "phantom carry" in err_any["reason"]

    bad_spine = WaveguidePhysicsSpec(
        law_id="bad_spine",
        description="Flawed split-cluster spine cut",
        law_family="multilane_carry_select_wideword_scaling",
        lean_proof_tactics="rfl",
        forbid_naive_any_generate_carry=True,
        preserve_cluster_spine_carry=False,
    )
    err_spine = lakatos_check_waveguide_physics(bad_spine)
    assert err_spine is not None and "Spine_0" in err_spine["reason"]


def test_logarithmic_kogge_stone_dag_parity_and_phantom_carry_immunity() -> None:
    # 4-lane blocking case: Lane 0 generates (255 + 1), Lane 1 blocks (0 + 0)
    tree4 = build_prefix_carry_tree(4, strategy="kogge_stone_shadow")
    gp4 = compute_lane_generate_propagate([(255, 1), (0, 0), (0, 0), (0, 0)])
    plan4 = InterLaneCarryPlan(plan_id="KS4_BLOCK", carry_tree=tree4, lane_inputs=gp4, carry_in=False)
    res4 = execute_kogge_stone_prefix_carry(plan4)
    assert res4.carries == [False, True, False, False]
    assert res4.carry_out is False
    assert res4.node_evaluations["N_L1_Idx1"] == {"g": False, "p": False}
    assert validate_interlane_prefix_against_existing_carry(plan4) is True

    # 8-lane cross-cluster domino + arithmetic pipeline checks
    topo32 = build_hierarchical_waveguide_topology(32)
    topo64 = build_hierarchical_waveguide_topology(64)
    for width, topo, pairs in (
        (32, topo32, [(0x000000FF, 1), (0x00FFFFFF, 1), (0xFFFFFFFF, 1), (0x80000000, 0x7FFFFFFF)]),
        (
            64,
            topo64,
            [
                (0x00000000FFFFFFFF, 1),
                (0xFFFFFFFFFFFFFFFF, 1),
                (0x0123456789ABCDEF, 0xFEDCBA9876543211),
                (0xCAFEBABE8BADF00D, 0x1111111122222222),
            ],
        ),
    ):
        for lhs, rhs in pairs:
            p_add = plan_waveguide_addition(lhs, rhs, width, topo, strategy="kogge_stone_shadow")
            r_add = execute_shadow_waveguide_arithmetic(p_add)
            assert compare_waveguide_arithmetic_oracle(r_add, lhs, rhs, "ADD") is True

            p_sub = plan_waveguide_subtraction(lhs, rhs, width, topo, strategy="kogge_stone_shadow")
            r_sub = execute_shadow_waveguide_arithmetic(p_sub)
            assert compare_waveguide_arithmetic_oracle(r_sub, lhs, rhs, "SUB") is True


def test_multilane_32_and_64_channel_shadow_carrier_relocation() -> None:
    for width in (32, 64):
        reg = build_default_multilane_carrier_registry(width)
        before = copy.deepcopy(reg.leases)
        out_ok = relocate_multilane_carriers_shadow(
            active_registry=reg,
            width=width,
            source_periods=LEGACY_NONPRIME_LEVEL11_PERIODS,
            target_periods=RELOCATED_PRIME_OMEGA_PERIODS,
            quadrature_paired=True,
        )
        assert out_ok.passed_gates is True
        assert out_ok.quadrature_pairing_preserved is True
        assert out_ok.carrier_schedule_injective is True
        assert out_ok.active_carrier_registry_overwritten is False
        assert out_ok.relocated_periods == RELOCATED_PRIME_OMEGA_PERIODS
        assert reg.leases == before

        out_bad = relocate_multilane_carriers_shadow(
            active_registry=reg,
            width=width,
            source_periods=LEGACY_NONPRIME_LEVEL11_PERIODS,
            target_periods=RELOCATED_PRIME_OMEGA_PERIODS,
            quadrature_paired=False,
        )
        assert out_bad.passed_gates is False
        assert out_bad.active_carrier_registry_overwritten is False
        assert reg.leases == before


def test_sovereign_ladder_level11_to_13_7_rangers_burnin_and_6_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaMultiLaneBridge(synthesis_mode="auto")
    rep = bridge.run(
        runtime_mode="sandbox",
        include_full_sol_engine=False,
        burnin_cycles=3,
        run_fault_audit=True,
    )

    assert rep.rc2_capability_valid is True
    assert rep.omega_pcc_certificate.kernel_approved is True
    assert rep.multilane_pcc_certificate.kernel_approved is True
    assert rep.level11_runtime_result.success is True and rep.level11_runtime_result.final_level == 11
    assert rep.level12_runtime_result.success is True and rep.level12_runtime_result.final_level == 12
    assert rep.level13_runtime_result.success is True and rep.level13_runtime_result.final_level == 13
    assert rep.final_sovereign_level == 13

    assert [c.recalled_word for c in rep.level12_32bit_fast_report.cases] == [
        0x01000000,
        0x00000100,
        0x7FFFFFFF,
        0xDCADBEEE,
    ]
    assert [c.recalled_word for c in rep.level13_64bit_fast_report.cases] == [
        0x0000000100000000,
        0x0000000000000000,
        0x00000000FFFFFFFF,
        0xC8FEBABE8BADF00C,
    ]
    assert [c.carry_out for c in rep.level13_64bit_fast_report.cases] == [0, 1, 0, 0]

    assert len(rep.ranger_actors) == 7
    assert rep.waveguide_arithmetic_20_gates_all_passed is True
    assert rep.promotion_court_approved is True
    assert rep.runtime_ledger_report.passed_validation is True
    entry_types = {e.entry_type for e in rep.runtime_ledger_report.entries}
    assert "omega_csm_multilane_execution" in entry_types
    assert "pcc_pass_certificate" in entry_types

    assert rep.burnin_report is not None
    assert rep.burnin_report.passed_audit is True
    assert rep.burnin_report.result.cycles_completed == 3
    assert rep.burnin_carrier_registry_stable is True
    assert rep.burnin_active_tables_untouched is True

    assert len(rep.fault_audit_cases) == 6
    assert rep.all_fault_audits_passed is True


def test_full_33_and_65_basin_sol_engine_rk4_multilane_recall_and_sacred_hashes() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)

    bridge = AMBLogosOmegaMultiLaneBridge(synthesis_mode="auto")
    rep = bridge.run(
        runtime_mode="shadow",
        include_full_sol_engine=True,
        burnin_cycles=0,
        run_fault_audit=False,
    )

    assert rep.level12_32bit_full_rk4_report is not None
    assert rep.level13_64bit_full_rk4_report is not None
    r32 = rep.level12_32bit_full_rk4_report
    r64 = rep.level13_64bit_full_rk4_report

    assert r32.all_cases_passed is True
    assert r32.worst_min_active_register_mass >= 14.0
    assert r32.active_tables_overwritten is False
    assert [c.recalled_word for c in r32.cases] == [
        0x01000000,
        0x00000100,
        0x7FFFFFFF,
        0xDCADBEEE,
    ]

    assert r64.all_cases_passed is True
    assert r64.worst_min_active_register_mass >= 14.0
    assert r64.active_tables_overwritten is False
    assert [c.recalled_word for c in r64.cases] == [
        0x0000000100000000,
        0x0000000000000000,
        0x00000000FFFFFFFF,
        0xC8FEBABE8BADF00C,
    ]
    assert [c.carry_out for c in r64.cases] == [0, 1, 0, 0]

    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    assert sacred_before == sacred_after
