#!/usr/bin/env python3
"""
End-to-End Verification Suite: Levels 29–32 Court-Supervised Multi-Manifold Orchestration,
Distributed Calibration Loops & Candidate Phase-Table Isolation, Waveguide Fabric Synthesis &
4-Mode Partitioned SIMD Layout Optimization, and Lossless 1D/2D/3D Manifold Reshape &
Lease-Validated Quadrature-Paired PDM Carrier Relocation Omega (ω) CSM Architecture
(`tools/sol-amb/tests/test_logos_omega_level29_32_court_calibration_synthesis_reshape.py`)
=============================================================================================
Verifies:
  1. Lean 4.36.0 `AMB.SOL.CourtCalibrationSynthesisReshape` zero-custom-axiom theorems
     (9 theorems & Lakatosian refutations across Level 29 11-stage orchestration &
     level-aligned PromotionManifests, Level 30 clamped Lyapunov calibration & negative-lane
     candidate phase-table isolation, Level 31 4-mode SIMD partition conservation &
     crossing-elimination cost reduction, and Level 32 mixed-radix 3D <-> 1D bijective
     coordinate remapping & leased quadrature-paired co-channel-isolated PDM carrier
     relocation) + live `lakatos_check_waveguide_physics` probes,
  2. All 4 hardened `sol-core` / `PromotionCourt` formal seams (`PromotionCourt.review_promotion_manifest`
     & `verify_promotion_manifest_level_consistency`, `simulate_closed_loop_lyapunov_calibration`
     & `verify_candidate_phase_table_isolation`, `verify_simd_lane_partition_completeness` /
     `verify_fabric_candidate_topology_bounds` / `compute_bounded_waveguide_routing_cost`, and
     co-channel carrier collision detection in `validate_carrier_relocation_plan` +
     `verify_positive_manifold_dimensions` / `verify_bijective_reshape_roundtrip`),
  3. Incremental `Level 10 -> 11 -> ... -> 28 -> 29 -> 30 -> 31 -> 32` Sovereign Runtime ladder,
     octuple Lean 4.36.0 PCC gating, ALL 28 Sovereign Rangers (`48/48` composite gates + 58
     specialized `PromotionCourt` reviews/verdicts) -> `PromotionCourt`, multi-cycle shadow
     burn-in, and 6-way adversarial fault injection + automatic rollback audit,
  4. Live `4 x 65 = 260`-basin 4-Manifold `SOLEngine` RK4 execution across Levels 29–32 with
     bit-exact state-hash parity + sacred SHA-256 immutability verification.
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

from coding_library.sovereign_domain import PromotionCourt
from sol_amb.contracts import ComputableGuardContract, SymbolicConjectureCapsule
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel29To32Bridge
from sol_amb.realizer_dsl import WaveguidePhysicsSpec, lakatos_check_waveguide_physics
from sol_distributed_calibration_loop import (
    CalibrationLoopPolicy,
    simulate_closed_loop_lyapunov_calibration,
)
from sol_logos_level29_32_court_calibration_synthesis_reshape_omega_csm import (
    OmegaLogosCourtCalibrationSynthesisReshapeVM,
)
from sol_manifold_reshape import (
    ManifoldShape,
    build_manifold_reshape_intent,
    build_reshape_mapping,
    verify_bijective_reshape_roundtrip,
    verify_positive_manifold_dimensions,
)
from sol_pdm_carrier_relocation import (
    PDMCarrierBinding,
    PDMCarrierId,
    PDMCarrierRelocationIntent,
    build_carrier_relocation_plan,
    execute_shadow_carrier_relocation,
    verify_carrier_relocation_bijection_and_isolation,
)
from sol_phase_alignment import (
    build_default_phase_table,
    build_distributed_phase_alignment_table,
    verify_candidate_phase_table_isolation,
)
from sol_promotion_docket import (
    PromotionManifest,
    PromotionVerdict,
    verify_promotion_manifest_level_consistency,
)
from sol_reshape_policy import CarrierRelocationPolicy, ManifoldReshapePolicy
from sol_simd_core_integration import (
    SIMDCoreBinding,
    SIMDCoreFabricMap,
    verify_simd_lane_partition_completeness,
)
from sol_waveguide_fabric_synthesis import (
    WaveguideJunction,
    build_waveguide_fabric_spec,
    synthesize_waveguide_fabric_candidate,
    verify_fabric_candidate_topology_bounds,
)
from sol_waveguide_layout_optimizer import compute_bounded_waveguide_routing_cost
from sol_waveguide_synthesis_policy import WaveguideSynthesisPolicy
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_court_calibration_synthesis_reshape_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for thm in (
        "AMB.SOL.CourtCalibrationSynthesisReshape.sol_omega_orchestration_short_circuit_and_manifest_level_soundness",
        "AMB.SOL.CourtCalibrationSynthesisReshape.sol_omega_forged_cross_level_manifest_rejected_witness",
        "AMB.SOL.CourtCalibrationSynthesisReshape.sol_omega_clamped_calibration_lyapunov_contraction",
        "AMB.SOL.CourtCalibrationSynthesisReshape.sol_omega_candidate_phase_table_non_interference",
        "AMB.SOL.CourtCalibrationSynthesisReshape.sol_omega_fabric_synthesis_lane_pml_and_simd_partition_conservation",
        "AMB.SOL.CourtCalibrationSynthesisReshape.sol_omega_layout_crossing_elimination_cost_drop",
        "AMB.SOL.CourtCalibrationSynthesisReshape.sol_omega_multidim_reshape_row_major_bijection",
        "AMB.SOL.CourtCalibrationSynthesisReshape.sol_omega_lossy_reshape_pigeonhole_collision_witness",
        "AMB.SOL.CourtCalibrationSynthesisReshape.sol_omega_quadrature_paired_carrier_relocation_soundness",
    ):
        ranger.register_theorem_binding(thm, "audit_court_cal_synth_reshape", "sha_ccsr")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="LEVEL29_32_COURT_CALIBRATION_SYNTHESIS_RESHAPE_OMEGA_CSM",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract(
                "g_l32", "Levels 29-32 Court Calibration Synthesis Reshape audit", 1, "l32_v1"
            ),
            lean_theorem_full_name=thm,
            target_pass_id="audit_court_cal_synth_reshape",
            target_transform_sha256="sha_ccsr",
            ast_interface_bits=24,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed for {thm}: {rec.rejection_reason}"
        assert set(rec.axioms_used).issubset(allowed_axioms)

    # All 3 Lakatosian probes catch forged cross-level manifest, active-lane phase alias, and co-channel carrier collision
    err_man = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_manifest_forgery",
            description="Forged cross-level PromotionManifest",
            law_family="court_calibration_fabric_reshape_scaling",
            lean_proof_tactics="rfl",
            require_manifest_level_verdict_alignment=False,
        )
    )
    assert err_man is not None and "Seam 29" in err_man["reason"]

    err_iso = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_phase_alias",
            description="Candidate phase table overwriting active lane_id=0",
            law_family="court_calibration_fabric_reshape_scaling",
            lean_proof_tactics="rfl",
            require_candidate_phase_table_isolation=False,
        )
    )
    assert err_iso is not None and "Seam 30" in err_iso["reason"]

    err_coll = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_cochannel_collision",
            description="Distinct PDM carriers colliding on target lane 1",
            law_family="court_calibration_fabric_reshape_scaling",
            lean_proof_tactics="rfl",
            require_lossless_bijective_reshape_and_quadrature_leases=False,
        )
    )
    assert err_coll is not None and "Seam 32" in err_coll["reason"]


def test_four_hardened_seams_level29_to_32() -> None:
    # Seam 29: Level-aligned PromotionManifest review across Levels 29-32 & cross-level forgery rejection
    court = PromotionCourt()
    for lvl in (29, 30, 31, 32):
        valid_man = PromotionManifest(
            manifest_id=f"MAN_OK_{lvl}",
            docket_id=f"DOC_{lvl}",
            candidate_id=f"CAND_{lvl}",
            level=lvl,
            verdict=PromotionVerdict(f"V_{lvl}", f"promote_level{lvl}_candidate", "Verified"),
        )
        assert verify_promotion_manifest_level_consistency(valid_man) is True
        gate_ok = court.review_promotion_manifest(valid_man)
        assert gate_ok.passed is True
        assert gate_ok.decision == f"promote_level{lvl}_candidate"

    forged_man = PromotionManifest(
        manifest_id="MAN_FORGED_32_WITH_29",
        docket_id="DOC_32",
        candidate_id="CAND_32",
        level=32,
        verdict=PromotionVerdict("V_29", "promote_level29_candidate", "Forged"),
    )
    assert verify_promotion_manifest_level_consistency(forged_man) is False
    gate_forged = court.review_promotion_manifest(forged_man)
    assert gate_forged.passed is False
    assert gate_forged.decision == "reject_promotion"

    # Seam 30: Closed-loop Lyapunov drift contraction & negative-lane candidate phase-table isolation
    pol30 = CalibrationLoopPolicy(
        max_steps=5,
        max_adjustment_magnitude=0.10,
        max_phase_correction=0.02,
        max_damping_adjustment=0.01,
        max_boundary_absorption_adjustment=0.05,
        abort_thresholds={"phase_drift": 0.10},
    )
    lyap = simulate_closed_loop_lyapunov_calibration(initial_drift=0.08, policy=pol30, steps=4, gain=0.5)
    assert lyap["monotone_non_increasing"] is True
    assert lyap["strictly_contracted"] is True
    assert lyap["final_drift"] < 0.02

    act_tbl = build_default_phase_table(lane_id=0, periods=[11.0, 13.0, 19.0, 23.0])
    cand_tbl = build_distributed_phase_alignment_table([])
    aliased_tbl = build_default_phase_table(lane_id=0, periods=[11.0, 13.0, 19.0, 23.0])
    assert verify_candidate_phase_table_isolation(act_tbl, cand_tbl) is True
    assert verify_candidate_phase_table_isolation(act_tbl, aliased_tbl) is False

    # Seam 31: Complete disjoint SIMD lane partition, max junction degree & normalized PML coverage
    pol31 = WaveguideSynthesisPolicy(max_junction_degree=4, max_crossings_per_lane=2)
    cand = synthesize_waveguide_fabric_candidate(
        build_waveguide_fabric_spec({"width": 64, "lane_groups": []}, None), pol31
    )
    assert verify_fabric_candidate_topology_bounds(cand, pol31) is True
    bounded_cost = compute_bounded_waveguide_routing_cost(cand)
    assert bounded_cost["pml_coverage_ratio"] == 1.0

    cand.junctions.append(WaveguideJunction("J_BAD_DEG", (1.0, 1.0), degree=9))
    assert verify_fabric_candidate_topology_bounds(cand, pol31) is False

    good_simd = SIMDCoreFabricMap(
        map_id="MAP_OK",
        candidate_id="C_OK",
        bindings=[
            SIMDCoreBinding("core_0", "uint8x8", [0, 1, 2, 3]),
            SIMDCoreBinding("core_1", "uint8x8", [4, 5, 6, 7]),
        ],
    )
    dup_simd = SIMDCoreFabricMap(
        map_id="MAP_DUP",
        candidate_id="C_DUP",
        bindings=[
            SIMDCoreBinding("core_0", "uint8x8", [0, 1, 2, 3]),
            SIMDCoreBinding("core_1", "uint8x8", [2, 3, 4, 5]),
        ],
    )
    assert verify_simd_lane_partition_completeness(good_simd, 8) is True
    assert verify_simd_lane_partition_completeness(dup_simd, 8) is False

    # Seam 32: Positive manifold dimensions, bijective roundtrip & real co-channel carrier collision check
    assert verify_positive_manifold_dimensions(ManifoldShape(dims=[4, 4, 4])) is True
    assert verify_positive_manifold_dimensions(ManifoldShape(dims=[-8, -8])) is False

    m_ok = build_reshape_mapping(
        build_manifold_reshape_intent(
            ManifoldShape(dims=[8, 8]), ManifoldShape(dims=[4, 4, 4]), ManifoldReshapePolicy()
        )
    )
    assert verify_bijective_reshape_roundtrip(m_ok) is True

    c0 = PDMCarrierId(11.0, 0)
    c1 = PDMCarrierId(11.0, 1)
    coll_intent = PDMCarrierRelocationIntent(
        source_bindings=[
            PDMCarrierBinding(c0, 0, "sin"),
            PDMCarrierBinding(c0, 0, "cos"),
            PDMCarrierBinding(c1, 2, "sin"),
            PDMCarrierBinding(c1, 2, "cos"),
        ],
        target_bindings=[
            PDMCarrierBinding(c0, 1, "sin"),
            PDMCarrierBinding(c0, 1, "cos"),
            PDMCarrierBinding(c1, 1, "sin"),
            PDMCarrierBinding(c1, 1, "cos"),
        ],
        policy=CarrierRelocationPolicy(max_carrier_moves_per_plan=6),
    )
    coll_plan = build_carrier_relocation_plan(coll_intent, coll_intent.source_bindings)
    coll_rep = execute_shadow_carrier_relocation(coll_plan)
    assert coll_rep.validation_passed is False
    assert coll_rep.lane_isolation_preserved is False
    assert verify_carrier_relocation_bijection_and_isolation(coll_plan) is False


def test_sovereign_ladder_level10_to_32_all_28_rangers_58_court_reviews_burnin_and_6_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaLevel29To32Bridge(synthesis_mode="auto")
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
    assert rep.entangled_atomic_pcc_certificate.kernel_approved is True
    assert rep.sharded_tx_gc_pcc_certificate.kernel_approved is True
    assert rep.wavefront_tensor_pipeline_pcc_certificate.kernel_approved is True
    assert rep.rebalance_reloc_sync_pcc_certificate.kernel_approved is True
    assert rep.court_cal_synth_reshape_pcc_certificate.kernel_approved is True

    assert [
        rep.level11_runtime_result.final_level,
        rep.level12_runtime_result.final_level,
        rep.level13_runtime_result.final_level,
        rep.level14_runtime_result.final_level,
        rep.level15_runtime_result.final_level,
        rep.level16_runtime_result.final_level,
        rep.level17_runtime_result.final_level,
        rep.level18_runtime_result.final_level,
        rep.level19_runtime_result.final_level,
        rep.level20_runtime_result.final_level,
        rep.level21_runtime_result.final_level,
        rep.level22_runtime_result.final_level,
        rep.level23_runtime_result.final_level,
        rep.level24_runtime_result.final_level,
        rep.level25_runtime_result.final_level,
        rep.level26_runtime_result.final_level,
        rep.level27_runtime_result.final_level,
        rep.level28_runtime_result.final_level,
        rep.level29_runtime_result.final_level,
        rep.level30_runtime_result.final_level,
        rep.level31_runtime_result.final_level,
        rep.level32_runtime_result.final_level,
    ] == list(range(11, 33))
    assert rep.final_sovereign_level == 32

    assert len(rep.ranger_actors) == 28
    assert set(rep.ranger_actors) == {
        "Atomic Commit Ranger",
        "Atomic Consensus Ranger",
        "Boundary Ranger",
        "Calibration Ranger",
        "Carry Ranger",
        "Consensus Ranger",
        "Court Ranger",
        "Entanglement Ranger",
        "Fabric Ranger",
        "Fabric Synthesis Ranger",
        "GC Ranger",
        "HCAM Ranger",
        "Manifold Sync Ranger",
        "Optimization Ranger",
        "PDM Ranger",
        "Phase Ranger",
        "Pipeline Ranger",
        "Rebalancer Ranger",
        "Relocation Ranger",
        "Reshape Ranger",
        "SIMD Ranger",
        "Shard Ranger",
        "Sovereign Runtime Ranger",
        "Tensor Ranger",
        "Transaction Propagation Ranger",
        "Transaction Ranger",
        "Wavefront Ranger",
        "Waveguide Arithmetic Ranger",
    }
    assert rep.waveguide_arithmetic_20_gates_all_passed is True
    assert rep.atomic_consensus_28_gates_all_passed is True
    assert rep.court_ranger_all_packets_ready is True
    assert rep.calibration_ranger_all_packets_ready is True
    assert rep.fabric_synthesis_ranger_all_packets_ready is True
    assert rep.reshape_ranger_all_packets_ready is True
    assert rep.court_specialized_reviews_count == 58
    assert rep.court_specialized_reviews_all_passed is True
    assert rep.promotion_court_approved is True
    assert rep.runtime_ledger_report.passed_validation is True

    entry_types = {e.entry_type for e in rep.runtime_ledger_report.entries}
    assert "omega_csm_level29_32_court_calibration_synthesis_reshape_execution" in entry_types

    assert rep.burnin_report is not None and rep.burnin_report.passed_audit is True
    assert rep.burnin_carrier_registry_stable is True
    assert rep.burnin_active_tables_untouched is True

    assert len(rep.fault_audit_cases) == 6
    assert rep.all_fault_audits_passed is True
    for fc in rep.fault_audit_cases:
        assert fc.blocked_or_quarantined is True, fc.fault_id
        assert fc.rollback_verified is True, fc.fault_id
        assert fc.active_registry_untouched is True, fc.fault_id


def test_live_260_basin_4_manifold_full_sol_engine_rk4_court_calibration_synthesis_reshape_parity() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    vm = OmegaLogosCourtCalibrationSynthesisReshapeVM(manifold_count=4, core_count=4)

    rep_fast = vm.run_level29_32_suite(backend="coupled_wavefront_pdm")
    rep_rk4 = vm.run_level29_32_suite(backend="full_sol_engine_rk4")

    assert rep_fast.all_assertions_passed is True
    assert rep_rk4.all_assertions_passed is True
    assert rep_rk4.total_semantic_basins == 260
    assert rep_rk4.reproducibility_hash == rep_fast.reproducibility_hash
    assert rep_rk4.manifold_state_digest == rep_fast.manifold_state_digest
    assert rep_rk4.level29_manifest_level_consistent is True
    assert rep_rk4.forged_cross_level_manifest_rejected is True
    assert rep_rk4.candidate_phase_table_isolated is True
    assert rep_rk4.simd_partition_complete_ok is True
    assert rep_rk4.simd_all_oracles_matched is True
    assert rep_rk4.bijective_roundtrip_all_ok is True
    assert rep_rk4.cochannel_collision_probe_rejected is True

    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    assert sacred_before == sacred_after
