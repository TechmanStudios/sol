#!/usr/bin/env python3
"""
End-to-End Verification Suite: Levels 42–45 42-Case Route/Optimization Fault Matrices,
Multi-Manifold Sovereign Topology Relocation & Concurrent Reshaping, Entangled Resonant
Wavefront Feedback & Autonomous Cadence Sync, and 2/4/8-Core Sovereign Multi-Core
Assembly & Pipeline Calibration Omega (ω) CSM Architecture
(`tools/sol-amb/tests/test_logos_omega_level42_45_route_fault_topology_resonant_core_assembly.py`)
==================================================================================================
Verifies:
  1. Lean 4.36.0 `AMB.SOL.RouteFaultsTopologyResonantCoreAssembly` zero-custom-axiom theorems
     (10 theorems & Lakatosian refutations across Level 42 non-empty 33+9 matrices, cost/waveguide
     report conjunction & 7-component baseline rollback restoration; Level 43 lossless node-AND-edge
     `TopologyShapeGuard`, abort-monotonic 4-stage `TopologyMigrationProtocol` & 2D coordinate
     reshape bijection; Level 44 closed-loop resonant feedback contraction + all-step trajectory
     abort & `Option Bool` `None`-safe extraction refuting `False || True = True`; and Level 45
     `2/4/8`-core 2-core-cluster partition, disjoint core-waveguide lane binding & threshold-gated
     `CoreAssemblyRanger` readiness) + live `lakatos_check_waveguide_physics` probes,
  2. All 4 hardened `sol-core` / Sovereign Ranger formal seams + Level 42–45 `PromotionDocket` &
     `PromotionManifest` level-consistency checks:
     - Seam 42: Vacuous `0`-case fault/regression matrix rejection, baseline-parametric 7-map
       `verify_snapshot_restoration_against_baseline`, and `RouteFaultRanger` blocking failed
       cost/waveguide/oracle reports,
     - Seam 43: `edge_count_preserved` enforcement in `validate_topology_shape_preservation`,
       0-participant `validate_topology_relocation_intent` rejection, post-abort commit blocking
       in `commit_topology_migration_shadow`, and `intent.source.participants` extraction in
       `TopologyRelocationRanger`,
     - Seam 44: `None`-safe boolean & float extraction in `ResonantCadenceRanger` (blocking failed
       `AutonomousCadenceSyncReport`s and `0.0` coherence), all-observation abort checks +
       `simulate_closed_loop_resonant_feedback`, and `compute_post_sync_candidate_skew`,
     - Seam 45: Latency/backpressure/stall/skew `<= 0.10` budget enforcement in `CoreAssemblyRanger`
       activating `PromotionCourt` stage/assembly holds, `verify_disjoint_core_waveguide_bindings`,
       `verify_complete_multicore_pipeline_assembly`, and Level 42–45 docket/manifest forgery rejection,
  3. Incremental `Level 10 -> 11 -> ... -> 41 -> 42 -> 43 -> 44 -> 45` Sovereign Runtime ladder
     in both `"sandbox"` and `"shadow"` modes, undecuple (`11/11`) Lean 4.36.0 PCC gating, ALL 38
     Sovereign Rangers (`158` specialized `PromotionCourt` reviews/verdicts) -> `PromotionCourt`,
     4-cycle `[42, 43, 44, 45]` shadow burn-in, and 6-way adversarial fault injection + automatic
     rollback audit,
  4. Live `4 x 65 = 260`-basin 4-Manifold `SOLEngine` RK4 execution across Levels 42–45 with
     bit-exact `reproducibility_hash` parity + sacred SHA-256 immutability verification.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import pytest

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_RSI):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from coding_library.sovereign_domain.promotion_court import PromotionCourt
from coding_library.sovereign_domain.rangers.core_assembly_ranger import CoreAssemblyRanger
from coding_library.sovereign_domain.rangers.resonant_cadence_ranger import ResonantCadenceRanger
from coding_library.sovereign_domain.rangers.route_fault_ranger import RouteFaultRanger
from coding_library.sovereign_domain.rangers.topology_relocation_ranger import (
    TopologyRelocationRanger,
)
from sol_amb.contracts import ComputableGuardContract, SymbolicConjectureCapsule
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel42To45Bridge
from sol_amb.realizer_dsl import WaveguidePhysicsSpec, lakatos_check_waveguide_physics
from sol_autonomous_cadence_sync import (
    AutonomousCadenceSyncPolicy,
    build_autonomous_cadence_sync_intent,
    compute_post_sync_candidate_skew,
    execute_shadow_autonomous_cadence_sync,
)
from sol_core_waveguide_binding import (
    bind_cores_to_waveguide_fabric,
    verify_disjoint_core_waveguide_bindings,
)
from sol_entangled_resonant_feedback import (
    ResonantFeedbackObservation,
    ResonantFeedbackParticipant,
    ResonantFeedbackPolicy,
    build_resonant_feedback_loop,
    execute_shadow_resonant_feedback,
    simulate_closed_loop_resonant_feedback,
)
from sol_logos_level42_45_route_fault_topology_resonant_core_assembly_omega_csm import (
    OmegaLogosRouteFaultTopologyResonantCoreAssemblyVM,
)
from sol_optimization_regression_matrix import (
    OptimizationRegressionMatrix,
    build_optimization_regression_matrix,
    run_shadow_optimization_regression_matrix,
)
from sol_pipeline_calibration import (
    PipelineCalibrationBaseline,
    PipelineCalibrationObservation,
    PipelineCalibrationReport,
    PipelineCalibrationResult,
)
from sol_promotion_docket import (
    PromotionManifest,
    PromotionVerdict,
    attach_evidence_item,
    build_promotion_manifest,
    open_promotion_docket,
    validate_promotion_docket,
    verify_promotion_manifest_level_consistency,
)
from sol_route_cost_faults import RouteCostRegressionReport
from sol_route_rebalance_fault_matrix import (
    RouteRebalanceFaultMatrix,
    build_route_rebalance_fault_matrix,
    run_shadow_route_rebalance_fault_matrix,
)
from sol_route_rebalance_rollback_proof import (
    RouteRebalanceRollbackCase,
    capture_route_rebalance_rollback_snapshot,
    inject_fault_then_rollback_route_rebalance,
    verify_snapshot_restoration_against_baseline,
)
from sol_sovereign_multicore_assembly import (
    SovereignCoreAssemblyPolicy,
    build_sovereign_core_assembly,
    execute_shadow_core_assembly,
)
from sol_sovereign_topology_policy import SovereignTopologyPolicy
from sol_sovereign_topology_relocation import (
    SovereignTopologyParticipant,
    TopologyRelocationSource,
    TopologyRelocationTarget,
    build_topology_relocation_intent,
    build_topology_relocation_plan,
    validate_topology_relocation_intent,
)
from sol_topology_migration_protocol import (
    TopologyMigrationProtocol,
    abort_topology_migration,
    commit_topology_migration_shadow,
    prepare_topology_migration,
    transfer_topology_shadow,
    verify_topology_migration,
)
from sol_topology_shape_guard import (
    capture_topology_shape_snapshot,
    compare_topology_shape_snapshots,
    validate_topology_shape_preservation,
)
from sol_waveguide_rebalance_faults import WaveguideFaultAuditReport
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_route_fault_topology_resonant_core_assembly_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    allowed_axioms = {"propext", "Quot.sound"}
    for thm in (
        "AMB.SOL.RouteFaultsTopologyResonantCoreAssembly.sol_omega_nonempty_route_fault_and_regression_matrix_soundness",
        "AMB.SOL.RouteFaultsTopologyResonantCoreAssembly.sol_omega_route_rebalance_7_component_rollback_exact_restoration",
        "AMB.SOL.RouteFaultsTopologyResonantCoreAssembly.sol_omega_lossless_topology_shape_node_and_edge_conservation",
        "AMB.SOL.RouteFaultsTopologyResonantCoreAssembly.sol_omega_abort_monotonic_4_stage_topology_migration_soundness",
        "AMB.SOL.RouteFaultsTopologyResonantCoreAssembly.sol_omega_multimanifold_coordinate_reshape_bijection_composition",
        "AMB.SOL.RouteFaultsTopologyResonantCoreAssembly.sol_omega_closed_loop_resonant_feedback_contraction_and_all_step_abort",
        "AMB.SOL.RouteFaultsTopologyResonantCoreAssembly.sol_omega_none_safe_cadence_sync_and_autonomy_guard_soundness",
        "AMB.SOL.RouteFaultsTopologyResonantCoreAssembly.sol_omega_2_4_8_core_cluster_partition_and_8_stage_pipeline_completeness",
        "AMB.SOL.RouteFaultsTopologyResonantCoreAssembly.sol_omega_disjoint_core_waveguide_lane_binding_soundness",
        "AMB.SOL.RouteFaultsTopologyResonantCoreAssembly.sol_omega_threshold_gated_core_assembly_promotion_soundness",
    ):
        ranger.register_theorem_binding(thm, "audit_route_fault_topo_resonant_core_asm", "sha_l45")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="LEVEL42_45_ROUTE_FAULT_TOPOLOGY_RESONANT_CORE_ASSEMBLY_OMEGA_CSM",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract(
                "g_l45",
                "Levels 42-45 Route Fault Topology Resonant Core Assembly audit",
                1,
                "l45_v1",
            ),
            lean_theorem_full_name=thm,
            target_pass_id="audit_route_fault_topo_resonant_core_asm",
            target_transform_sha256="sha_l45",
            ast_interface_bits=24,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed on {thm}: {rec.rejection_reason}"
        assert set(rec.axioms_used).issubset(allowed_axioms)

    tac = (
        "dsimp only [losslessTopoReady] at h_topo\n"
        "simp [decide_eq_true_eq] at h_topo\n"
        "exact ⟨h_topo, by decide, by decide, by decide, by decide, by decide⟩"
    )
    err_42 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_l42",
            description="Vacuous 0-case matrix allowed",
            law_family="route_fault_topology_resonant_core_assembly_scaling",
            lean_proof_tactics=tac,
            require_nonempty_route_fault_matrices_and_7map_rollback=False,
        )
    )
    assert err_42 is not None and "Seam 42" in err_42["reason"]

    err_43 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_l43",
            description="Edge-severed topology allowed",
            law_family="route_fault_topology_resonant_core_assembly_scaling",
            lean_proof_tactics=tac,
            require_edge_preserving_topology_guard_and_abort_monotonic_migration=False,
        )
    )
    assert err_43 is not None and "Seam 43" in err_43["reason"]

    err_44_45 = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_l44_45",
            description="False or True sync bug & co-lane collision allowed",
            law_family="route_fault_topology_resonant_core_assembly_scaling",
            lean_proof_tactics=tac,
            require_none_safe_resonant_sync_and_disjoint_multicore_binding=False,
        )
    )
    assert err_44_45 is not None and "Seam 44" in err_44_45["reason"] and "Seam 45" in err_44_45["reason"]

    ok_check = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="good_l42_45",
            description="All Seams 42-45 guarded",
            law_family="route_fault_topology_resonant_core_assembly_scaling",
            lean_proof_tactics=tac,
        )
    )
    assert ok_check is None


def test_seams_42_to_45_and_level42_45_docket_manifest_guards() -> None:
    # --- Seam 42: Empty matrices rejected, 7-map baseline rollback verified, failed cost/wg reports block RouteFaultRanger ---
    base_fm = build_route_rebalance_fault_matrix()
    empty_fm_rep = run_shadow_route_rebalance_fault_matrix(
        RouteRebalanceFaultMatrix(matrix_id="EMPTY_FM", policy=base_fm.policy, scenarios=[])
    )
    assert empty_fm_rep.success is False

    base_rm = build_optimization_regression_matrix()
    empty_rm_rep = run_shadow_optimization_regression_matrix(
        OptimizationRegressionMatrix(matrix_id="EMPTY_RM", policy=base_rm.policy, cases=[])
    )
    assert empty_rm_rep.success is False

    snap = capture_route_rebalance_rollback_snapshot(
        route_plan={"route": "shortcut_1hop"}, rebalance_plan={"lanes": [0, 1, 2, 3]}
    )
    snap.carrier_registry = {"custom_carrier_p19": "lane_7"}
    _, after_rb = inject_fault_then_rollback_route_rebalance(
        RouteRebalanceRollbackCase("C_BASE", "custom", "custom baseline check"), snap
    )
    ok_base, errs_base = verify_snapshot_restoration_against_baseline(snap, after_rb)
    assert ok_base is True and errs_base == []

    full_fm_rep = run_shadow_route_rebalance_fault_matrix(base_fm)
    full_rm_rep = run_shadow_optimization_regression_matrix(base_rm)
    rf_ranger = RouteFaultRanger()
    bad_wg_pkt = rf_ranger.observe_reports(
        fault_report=full_fm_rep,
        regression_report=full_rm_rep,
        cost_report=RouteCostRegressionReport("C_OK", True, True),
        waveguide_report=WaveguideFaultAuditReport("WG_FAIL", success=False, quarantine_recommended=True),
        rollback_report={"success": True},
        oracle_report=None,
    )
    assert bad_wg_pkt.recommendation == "quarantine"
    assert bad_wg_pkt.evidence["promotion_readiness"] == "hold"

    bad_cost_pkt = rf_ranger.observe_reports(
        fault_report=full_fm_rep,
        regression_report=full_rm_rep,
        cost_report=RouteCostRegressionReport("C_FAIL", success=False, rejected=False),
        waveguide_report=WaveguideFaultAuditReport("WG_OK", success=True, quarantine_recommended=False),
        rollback_report={"success": True},
        oracle_report=None,
    )
    assert bad_cost_pkt.recommendation == "quarantine"

    # --- Seam 43: Edge-severing TopologyShapeGuard rejected, 0-participant intent rejected, post-abort commit blocked, 4-manifold Ranger count ---
    topo_pol = SovereignTopologyPolicy()
    s_before = capture_topology_shape_snapshot({"node_count": 64, "edge_count": 28})
    s_severed = capture_topology_shape_snapshot({"node_count": 64, "edge_count": 0})
    comp_sev = compare_topology_shape_snapshots(s_before, s_severed)
    assert comp_sev.is_lossless is False
    guard_sev = validate_topology_shape_preservation(comp_sev, topo_pol)
    assert guard_sev.passed is False

    parts_4 = [
        SovereignTopologyParticipant(participant_id=f"p{i}", manifold_id=f"m{i}") for i in range(4)
    ]
    valid_tgt = TopologyRelocationTarget("tgt4", parts_4, "hash_after_4m")
    with pytest.raises(ValueError, match="Invalid source topology"):
        validate_topology_relocation_intent(
            build_topology_relocation_intent(
                TopologyRelocationSource("src0", [], "nonempty_hash_1234"),
                valid_tgt,
                {"court_token": "SANDBOX_TOKEN"},
                topo_pol,
            )
        )

    valid_src = TopologyRelocationSource("src4", parts_4, "hash_before_4m")
    t_intent = build_topology_relocation_intent(
        valid_src,
        valid_tgt,
        {
            "court_token": "SANDBOX_TOKEN",
            "rollback_snapshot": "snap",
            "carrier_snapshot": "carr",
            "cadence_snapshot": "cad",
        },
        topo_pol,
    )
    t_plan = build_topology_relocation_plan(t_intent, None)
    mig_proto = TopologyMigrationProtocol(
        protocol_id="MIG_ABORT_TEST",
        runtime=None,
        plan=t_plan,
        policy=topo_pol,
        court_token="SANDBOX_TOKEN",
        metadata={"rollback_snapshot": "snap", "carrier_snapshot": "carr", "cadence_snapshot": "cad"},
    )
    prepare_topology_migration(mig_proto)
    transfer_topology_shadow(mig_proto)
    verify_topology_migration(mig_proto)
    abort_topology_migration(mig_proto, "Explicit abort test")
    post_abort_rep = commit_topology_migration_shadow(mig_proto)
    assert post_abort_rep.success is False

    tr_pkt = TopologyRelocationRanger().observe_relocation(
        relocation_plan=t_plan,
        relocation_report={"result": {"success": True}},
        reshape_report={"result": {"success": True}},
        shape_guard_report={"passed": True},
        protocol_report={"success": True},
        manifest={"before_hash": "b", "after_hash": "a", "rollback_refs": ["rb"]},
    )
    assert tr_pkt.evidence["manifold_count"] == 4

    # --- Seam 44: None-safe ResonantCadenceRanger blocks failed AutonomousCadenceSyncReport & step-1 trajectory decoherence ---
    sync_pol = AutonomousCadenceSyncPolicy(
        max_sync_steps=5,
        max_cadence_adjustment=0.05,
        max_phase_offset_adjustment=0.05,
        max_carrier_offset_adjustment=0.05,
        max_boundary_absorption_adjustment=0.05,
        max_feedback_gain=0.25,
    )
    bad_sync_intent = build_autonomous_cadence_sync_intent({"group_id": "G44"}, sync_pol)
    bad_sync_intent.metadata["telemetry"] = {"global_skew": 0.12, "split_brain": True}
    bad_sync_report = execute_shadow_autonomous_cadence_sync(bad_sync_intent)
    assert bad_sync_report.result.success is False

    rc_pkt = ResonantCadenceRanger().observe_resonant_cadence(
        feedback_report={"result": {"success": True}},
        sync_report=bad_sync_report,
        control_report={},
        guard_report={"decision": {"passed": True}},
        stability_report={},
        commit_report={},
    )
    assert rc_pkt.evidence["promotion_readiness"] is False
    assert rc_pkt.recommendation == "quarantine"

    fb_pol = ResonantFeedbackPolicy(
        max_feedback_gain=0.25,
        max_steps=5,
        abort_thresholds={"min_resonance_coherence": 0.85},
    )
    fb_loop = build_resonant_feedback_loop(
        [ResonantFeedbackParticipant("m0", "c0"), ResonantFeedbackParticipant("m1", "c1")],
        fb_pol,
    )
    o0 = ResonantFeedbackObservation("o0", time.time(), 0.96, 0.96, 0.04, 0.03, 0.01, 0.96, 0.01, 0.01, 0.98, 1.0, 0.99)
    o1_spike = ResonantFeedbackObservation("o1", time.time(), 0.30, 0.96, 0.03, 0.02, 0.01, 0.96, 0.01, 0.01, 0.98, 1.0, 0.99)
    spike_rep = execute_shadow_resonant_feedback(fb_loop, [o0, o1_spike])
    assert spike_rep.result.success is False and spike_rep.result.rolled_back is True

    cl_rep = simulate_closed_loop_resonant_feedback(fb_loop, o0, steps=4)
    assert cl_rep.result.success is True
    assert cl_rep.result.final_observation.cadence_drift < o0.cadence_drift
    post_skews = compute_post_sync_candidate_skew({"m0": 0.03}, [])
    assert post_skews["m0"] == 0.03

    # --- Seam 45: High-latency CoreAssemblyRanger packet activates Court stage quarantine + co-lane collision + Level 42-45 dockets ---
    p8 = build_sovereign_core_assembly(
        {
            "cores": {f"core_{i}": {} for i in range(8)},
            "rollback_snapshot": "snap",
            "cadence_profile": "cad",
            "tensor_shards": ["s0"],
        },
        {},
        SovereignCoreAssemblyPolicy(),
    )
    r8 = execute_shadow_core_assembly(p8)
    breach_obs = PipelineCalibrationObservation(
        "obs_lat_breach",
        stage_latency=0.25,
        core_queue_depth=3,
        cross_core_stall_time=0.02,
        backpressure=0.02,
        reduction_wait=0.01,
        consensus_wait=0.01,
        shard_lock_wait=0.01,
        cadence_drift=0.01,
        wavefront_timing_drift=0.01,
        carrier_timing_drift=0.01,
        oracle_match=True,
    )
    breach_cal = PipelineCalibrationReport(
        "cal_breach",
        baseline=PipelineCalibrationBaseline("b", []),
        result=PipelineCalibrationResult(success=True),
        history=[breach_obs],
    )
    ca_breach_pkt = CoreAssemblyRanger().observe_core_assembly(
        assembly_report=r8, calibration_report=breach_cal
    )
    assert ca_breach_pkt.evidence["promotion_readiness"] is False
    court = PromotionCourt()
    dec_ca = court.review_core_assembly_ranger_packet(ca_breach_pkt)
    assert dec_ca.passed is False
    assert dec_ca.decision == "quarantine_pipeline_stage"

    narrow_bind = bind_cores_to_waveguide_fabric(
        p8, {"lane_bindings": [{"lane_id": j} for j in range(4)]}
    )
    assert verify_disjoint_core_waveguide_bindings(narrow_bind)["disjoint"] is False
    wide_bind = bind_cores_to_waveguide_fabric(
        p8, {"lane_bindings": [{"lane_id": j} for j in range(16)]}
    )
    assert verify_disjoint_core_waveguide_bindings(wide_bind)["disjoint"] is True

    for lvl in (42, 43, 44, 45):
        inc_doc = open_promotion_docket(f"INC_L{lvl}", lvl)
        attach_evidence_item(inc_doc, {"evidence_type": "ranger_packet", "payload": {"ok": True}})
        assert validate_promotion_docket(inc_doc) is False
        with pytest.raises(ValueError):
            build_promotion_manifest(
                inc_doc,
                PromotionVerdict(f"V_INC_{lvl}", f"promote_level{lvl}_candidate", "incomplete"),
            )

        forged_man = PromotionManifest(
            manifest_id=f"MAN_FORGE_{lvl}",
            docket_id=inc_doc.docket_id,
            candidate_id=f"CAND_FORGE_{lvl}",
            level=lvl,
            verdict=PromotionVerdict(
                f"V_FORGE_{lvl}",
                f"promote_level{lvl - 1}_candidate",
                "Cross-level forged verdict",
            ),
        )
        assert verify_promotion_manifest_level_consistency(forged_man) is False


def test_level10_to_45_sovereign_ladder_38_rangers_158_court_reviews_and_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaLevel42To45Bridge(synthesis_mode="auto")

    rep_sb = bridge.run(
        runtime_mode="sandbox",
        include_full_sol_engine=False,
        burnin_cycles=4,
        run_fault_audit=True,
    )
    assert rep_sb.rc2_capability_valid is True
    assert rep_sb.final_sovereign_level == 45
    assert rep_sb.level42_runtime_result.final_level == 42
    assert rep_sb.level43_runtime_result.final_level == 43
    assert rep_sb.level44_runtime_result.final_level == 44
    assert rep_sb.level45_runtime_result.final_level == 45
    assert len(rep_sb.ranger_actors) == 38
    assert rep_sb.route_fault_ranger_all_packets_ready is True
    assert rep_sb.topology_relocation_ranger_all_packets_ready is True
    assert rep_sb.resonant_cadence_ranger_all_packets_ready is True
    assert rep_sb.core_assembly_ranger_all_packets_ready is True
    assert rep_sb.court_specialized_reviews_count == 158
    assert rep_sb.court_specialized_reviews_all_passed is True
    assert rep_sb.promotion_court_approved is True
    assert rep_sb.runtime_ledger_report.passed_validation is True
    assert rep_sb.burnin_report is not None and rep_sb.burnin_report.passed_audit is True
    assert rep_sb.burnin_carrier_registry_stable is True
    assert rep_sb.burnin_active_tables_untouched is True
    assert len(rep_sb.fault_audit_cases) == 6
    assert rep_sb.all_fault_audits_passed is True

    rep_sh = bridge.run(
        runtime_mode="shadow",
        include_full_sol_engine=False,
        burnin_cycles=2,
        run_fault_audit=False,
    )
    assert rep_sh.final_sovereign_level == 45
    assert rep_sh.promotion_court_approved is True
    assert rep_sh.court_specialized_reviews_count == 158
    assert rep_sh.court_specialized_reviews_all_passed is True


def test_level42_45_260basin_full_sol_engine_rk4_parity_and_sacred_immutability() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    vm = OmegaLogosRouteFaultTopologyResonantCoreAssemblyVM(manifold_count=4, core_count=4)
    rep_fast = vm.run_level42_45_suite(backend="coupled_wavefront_pdm")
    rep_rk4 = vm.run_level42_45_suite(backend="full_sol_engine_rk4")
    sacred_after = verify_sacred_hashes(_SOL_ROOT)

    assert rep_fast.all_assertions_passed is True
    assert rep_rk4.all_assertions_passed is True
    assert rep_rk4.total_semantic_basins == 260
    assert rep_rk4.reproducibility_hash == rep_fast.reproducibility_hash
    assert sacred_before == sacred_after
