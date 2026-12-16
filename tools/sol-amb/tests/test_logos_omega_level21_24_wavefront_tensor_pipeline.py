#!/usr/bin/env python3
"""
End-to-End Verification Suite: Levels 21–24 Vectorized CSR Wavefront PML,
4-Core Multi-Sequencer Tensor Flow, 8-Stage Execution Pipeline DAG &
Causal Lock-Free Optimization Omega (ω) CSM Architecture
(`tools/sol-amb/tests/test_logos_omega_level21_24_wavefront_tensor_pipeline.py`)
===============================================================================
Verifies:
  1. Lean 4.36.0 `AMB.SOL.WavefrontTensorPipeline` zero-custom-axiom theorems (10
     theorems & Lakatosian refutations for Graph-Laplacian zero-momentum conservation,
     parabolic PML energy contraction, CFL Courant step-size blowup refutation,
     remainder-balanced contiguous multi-core tensor sharding, map/sum homomorphism,
     pipeline DAG topological acyclicity, cross-core commit consensus factorization,
     and causal lock-free bypass & exclusive lock-boundary preservation) + live
     `lakatos_check_waveguide_physics` probes,
  2. Formal seam verifiers (`verify_laplacian_internal_force_conservation`,
     `verify_wavefront_cfl_courant_bound`, `verify_balanced_contiguous_tensor_sharding`,
     `verify_cross_core_commit_has_consensus_barrier`, and
     `verify_causal_lockfree_bypass_safety`),
  3. Incremental `Level 10 -> 11 -> ... -> 20 -> 21 -> 22 -> 23 -> 24` Sovereign
     Runtime ladder, sextuple Lean 4.36.0 PCC gating, ALL 20 Sovereign Rangers
     (`48/48` composite gates + 17 specialized `PromotionCourt` reviews) ->
     `PromotionCourt`, multi-cycle shadow burn-in, and 6-way adversarial fault
     injection + automatic rollback audit,
  4. Live `4 x 65 = 260`-basin 4-Core `SOLEngine` RK4 wavefront PML, sharded tensor
     flow, 8-stage consensus pipeline, and causal lock-free optimization + sacred
     SHA-256 immutability verification.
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
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaLevel21To24Bridge
from sol_amb.realizer_dsl import WaveguidePhysicsSpec, lakatos_check_waveguide_physics
from sol_graph_kernel import snapshot_graph_arrays
from sol_lockfree_bypass import BypassRoute, identify_bypassable_dependencies
from sol_logos_level21_24_wavefront_tensor_pipeline_omega_csm import (
    OmegaLogosWavefrontTensorPipelineVM,
    verify_balanced_contiguous_tensor_sharding,
    verify_causal_lockfree_bypass_safety,
    verify_cross_core_commit_has_consensus_barrier,
    verify_laplacian_internal_force_conservation,
    verify_wavefront_cfl_courant_bound,
)
from sol_multicore_pipeline import PipelineDependency, PipelineTask, build_pipeline
from sol_multisequencer_core import build_sequencer_core_group
from sol_tensor_flow import TensorShape, plan_tensor_layout
from sol_wavefront_propagator import WavefrontPropagationConfig, initialize_wavefront_state
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_lean4_wavefront_tensor_pipeline_theorems_and_lakatos_probes() -> None:
    ranger = LeanKernelRanger()
    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for thm in (
        "AMB.SOL.WavefrontTensorPipeline.sol_omega_laplacian_internal_force_sum_zero",
        "AMB.SOL.WavefrontTensorPipeline.sol_omega_wavefront_pml_energy_contraction",
        "AMB.SOL.WavefrontTensorPipeline.sol_omega_cfl_courant_violation_energy_blowup_witness",
        "AMB.SOL.WavefrontTensorPipeline.sol_omega_tensor_shard_contiguous_complete_and_balanced",
        "AMB.SOL.WavefrontTensorPipeline.sol_omega_naive_floor_sharding_drops_tail_witness",
        "AMB.SOL.WavefrontTensorPipeline.sol_omega_tensor_chunked_map_and_sum_homomorphism",
        "AMB.SOL.WavefrontTensorPipeline.sol_omega_pipeline_dag_topological_no_cycle",
        "AMB.SOL.WavefrontTensorPipeline.sol_omega_cross_core_commit_requires_consensus_witness",
        "AMB.SOL.WavefrontTensorPipeline.sol_omega_lockfree_bypass_and_lock_boundary_safety",
        "AMB.SOL.WavefrontTensorPipeline.sol_omega_premature_raw_bypass_stale_read_witness",
    ):
        ranger.register_theorem_binding(thm, "audit_wavefront_tensor_pipe", "sha_wtp")
        cap = SymbolicConjectureCapsule(
            capsule_id=f"AUDIT_{thm.split('.')[-1].upper()}",
            claim_pattern="LEVEL21_24_WAVEFRONT_TENSOR_PIPELINE_OMEGA_CSM",
            source_claim_text=thm,
            channel="Ia_exact_fast_forward",
            guard=ComputableGuardContract(
                "g_l24", "Levels 21-24 Wavefront Tensor Pipeline audit", 1, "l24_v1"
            ),
            lean_theorem_full_name=thm,
            target_pass_id="audit_wavefront_tensor_pipe",
            target_transform_sha256="sha_wtp",
            ast_interface_bits=24,
        )
        rec, _ = ranger.verify_capsule(cap)
        assert rec.approved is True, f"Lean 4 verification failed for {thm}: {rec.rejection_reason}"
        assert set(rec.axioms_used).issubset(allowed_axioms)

    # All 3 Lakatosian probes catch CFL blowup, floor-sharding tail drop, and exclusive-lock bypass
    err_cfl = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_cfl",
            description="Courant-violating wavefront propagation",
            law_family="wavefront_tensor_pipeline_bypass_scaling",
            lean_proof_tactics="rfl",
            enforce_cfl_wavefront_stability=False,
        )
    )
    assert err_cfl is not None and "stable=False" in err_cfl["reason"]

    err_shard = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_shard",
            description="Naive floor-division tensor sharding",
            law_family="wavefront_tensor_pipeline_bypass_scaling",
            lean_proof_tactics="rfl",
            require_balanced_remainder_tensor_sharding=False,
        )
    )
    assert err_shard is not None and "8/10" in err_shard["reason"]

    err_byp = lakatos_check_waveguide_physics(
        WaveguidePhysicsSpec(
            law_id="bad_byp",
            description="Unsafe exclusive lock / consensus bypass",
            law_family="wavefront_tensor_pipeline_bypass_scaling",
            lean_proof_tactics="rfl",
            forbid_consensus_and_exclusive_lock_bypass=False,
        )
    )
    assert err_byp is not None and "exclusive" in err_byp["reason"]


def test_formal_seam_verifiers_laplacian_cfl_tensor_consensus_and_causal_raw_bypass() -> None:
    # 1. Laplacian internal force conservation & CFL Courant bound check
    nodes = [
        {"id": f"n{i}", "rho": (-1.0) ** i * (0.2 + 0.05 * i), "psi": 0.1, "p": 0.0, "semanticMass": 1.0}
        for i in range(6)
    ]
    edges = [
        {"from": f"n{i}", "to": f"n{(i + 1) % 6}", "w0": 0.8, "conductance": 0.8, "flux": 0.0}
        for i in range(6)
    ]
    arrays = snapshot_graph_arrays(nodes, edges)
    wf_state = initialize_wavefront_state(arrays)
    lap_ok, net_f = verify_laplacian_internal_force_conservation(wf_state)
    assert lap_ok is True and net_f <= 1e-12

    cfl_safe_ok, _ = verify_wavefront_cfl_courant_bound(
        arrays, WavefrontPropagationConfig(c_speed=1.0, dt=0.05, damping=0.01)
    )
    cfl_bad_ok, _ = verify_wavefront_cfl_courant_bound(
        arrays, WavefrontPropagationConfig(c_speed=4.0, dt=0.85, damping=0.01)
    )
    assert cfl_safe_ok is True
    assert cfl_bad_ok is False

    # 2. Remainder-balanced contiguous tensor sharding `[3, 3, 2, 2]` on `TensorShape([10])` across 4 cores
    cg4 = build_sequencer_core_group(4, width=64)
    plan10 = plan_tensor_layout(TensorShape([10]), cg4)
    bal_ok, bal_info = verify_balanced_contiguous_tensor_sharding(plan10)
    assert bal_ok is True
    assert bal_info["shard_lengths"] == [3, 3, 2, 2]
    assert bal_info["max_imbalance"] == 1

    # 3. Cross-core commit consensus barrier factorization seam check (`sol_multicore_pipeline.py:380`)
    unguarded_sched = build_pipeline(
        [
            PipelineTask("e0", "execute", core_id="core_0", outputs=["o0"]),
            PipelineTask("e1", "execute", core_id="core_1", outputs=["o1"]),
            PipelineTask("cm", "commit_shadow", core_id="core_0", inputs=["o0", "o1"]),
        ],
        cg4,
        [
            PipelineDependency("e0", "cm", "data"),
            PipelineDependency("e1", "cm", "data"),
        ],
    )
    con_bad, bad_audit = verify_cross_core_commit_has_consensus_barrier(unguarded_sched)
    assert con_bad is False and len(bad_audit["bypassed_paths"]) == 2

    guarded_sched = build_pipeline(
        [
            PipelineTask("e0", "execute", core_id="core_0", outputs=["o0"]),
            PipelineTask("e1", "execute", core_id="core_1", outputs=["o1"]),
            PipelineTask("con", "consensus", core_id="core_0", inputs=["o0", "o1"], outputs=["cok"]),
            PipelineTask("cm", "commit_shadow", core_id="core_0", inputs=["cok"]),
        ],
        cg4,
        [
            PipelineDependency("e0", "con", "consensus"),
            PipelineDependency("e1", "con", "consensus"),
            PipelineDependency("con", "cm", "data"),
        ],
    )
    con_good, _ = verify_cross_core_commit_has_consensus_barrier(guarded_sched)
    assert con_good is True

    # 4. Premature RAW lock-free bypass stale-read seam check (`sol_lockfree_bypass.py:83-107`)
    raw_sched = build_pipeline(
        [
            PipelineTask("p_pre", "decode", core_id="core_0", outputs=["d0"]),
            PipelineTask("p_prod", "execute", core_id="core_0", inputs=["d0"], outputs=["val_x"]),
            PipelineTask("p_cons", "execute", core_id="core_1", inputs=["val_x"], outputs=["val_y"]),
            PipelineTask("p_adv", "dispatch", core_id="core_2", inputs=[], outputs=["adv_z"]),
        ],
        cg4,
        [
            PipelineDependency("p_pre", "p_prod", "data"),
            PipelineDependency("p_prod", "p_cons", "data"),
            PipelineDependency("p_pre", "p_adv", "data"),
        ],
    )
    routes = {
        (r.source_task_id, r.target_task_id): r
        for r in identify_bypassable_dependencies(raw_sched)
    }
    # Base `identify_bypassable_dependencies` marks `(p_prod -> p_cons)` `is_safe=True`,
    # whereas `verify_causal_lockfree_bypass_safety` catches the premature RAW stale read!
    assert routes[("p_prod", "p_cons")].is_safe is True
    ok_raw, reasons_raw = verify_causal_lockfree_bypass_safety(
        raw_sched, routes[("p_prod", "p_cons")]
    )
    assert ok_raw is False and "premature_raw_stale_read_hazard" in reasons_raw

    ok_adv, reasons_adv = verify_causal_lockfree_bypass_safety(
        raw_sched, routes[("p_pre", "p_adv")]
    )
    assert ok_adv is True and reasons_adv == []


def test_sovereign_ladder_level10_to_24_all_20_rangers_court_reviews_burnin_and_6_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaLevel21To24Bridge(synthesis_mode="auto")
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
    ] == [11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]
    assert rep.final_sovereign_level == 24

    # ALL 20 Sovereign Rangers patrolled and approved by PromotionCourt + 17 specialized Court reviews!
    assert len(rep.ranger_actors) == 20
    assert set(rep.ranger_actors) == {
        "Atomic Commit Ranger",
        "Atomic Consensus Ranger",
        "Boundary Ranger",
        "Carry Ranger",
        "Consensus Ranger",
        "Entanglement Ranger",
        "Fabric Ranger",
        "GC Ranger",
        "HCAM Ranger",
        "Optimization Ranger",
        "PDM Ranger",
        "Phase Ranger",
        "Pipeline Ranger",
        "SIMD Ranger",
        "Shard Ranger",
        "Sovereign Runtime Ranger",
        "Tensor Ranger",
        "Transaction Ranger",
        "Wavefront Ranger",
        "Waveguide Arithmetic Ranger",
    }
    assert rep.waveguide_arithmetic_20_gates_all_passed is True
    assert rep.atomic_consensus_28_gates_all_passed is True
    assert rep.hcam_all_packets_ready is True
    assert rep.simd_all_packets_ready is True
    assert rep.entanglement_all_packets_ready is True
    assert rep.consensus_all_packets_ready is True
    assert rep.atomic_commit_all_packets_ready is True
    assert rep.shard_all_packets_ready is True
    assert rep.transaction_all_packets_ready is True
    assert rep.gc_all_packets_ready is True
    assert rep.wavefront_all_packets_ready is True
    assert rep.tensor_all_packets_ready is True
    assert rep.pipeline_all_packets_ready is True
    assert rep.optimization_all_packets_ready is True
    assert rep.court_specialized_reviews_all_passed is True
    assert rep.promotion_court_approved is True
    assert rep.runtime_ledger_report.passed_validation is True

    entry_types = {e.entry_type for e in rep.runtime_ledger_report.entries}
    assert "omega_csm_level21_24_wavefront_tensor_pipeline_execution" in entry_types

    assert rep.burnin_report is not None and rep.burnin_report.passed_audit is True
    assert rep.burnin_carrier_registry_stable is True
    assert rep.burnin_active_tables_untouched is True

    assert len(rep.fault_audit_cases) == 6
    assert rep.all_fault_audits_passed is True
    for fc in rep.fault_audit_cases:
        assert fc.blocked_or_quarantined is True, fc.fault_id
        assert fc.rollback_verified is True, fc.fault_id
        assert fc.active_registry_untouched is True, fc.fault_id


def test_live_260_basin_4_core_full_sol_engine_rk4_wavefront_tensor_pipeline_and_bypass() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)
    vm = OmegaLogosWavefrontTensorPipelineVM(backend="full_sol_engine_rk4", core_count=4)

    rep_rk4 = vm.execute_wavefront_tensor_pipeline_suite()
    assert rep_rk4.all_assertions_passed is True
    assert rep_rk4.total_semantic_basins == 260
    assert rep_rk4.laplacian_momentum_conserved is True
    assert rep_rk4.cfl_courant_ok is True
    assert rep_rk4.wavefront_report.stable is True
    assert rep_rk4.pml_report.reflection_score <= 0.15
    assert rep_rk4.all_tensor_sharding_balanced is True
    assert rep_rk4.tensor_reduce_sum_report.result.assembled_values == [120.0]
    assert rep_rk4.cross_core_consensus_factorized is True
    assert len(rep_rk4.pipeline_stall_report.stalled_tasks) == 0
    assert rep_rk4.optimization_report.performance_comparison["speedup"] > 0.0
    assert len(rep_rk4.bypass_report.bypass_routes_applied) >= 1

    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    assert sacred_before == sacred_after
