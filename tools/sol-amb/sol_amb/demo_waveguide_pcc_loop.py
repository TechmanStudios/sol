#!/usr/bin/env python3
"""
Demo CLI: Proof-Carrying Waveguide Compiler & Wideword/PDM Discovery Loop
(`tools/sol-amb/sol_amb/demo_waveguide_pcc_loop.py`)
=========================================================================
Runs end-to-end Waveguide / Wideword / PDM theorem synthesis, Lakatosian
counterexample falsification, `Lean 4.36.0` (`LeanKernelRanger`) verification,
`AMBPromotionCourt` adjudication, and `SOL-WAVEGUIDE-RC2` Proof-Carrying Code
(`evaluate_pcc_waveguide_pass_admission` + `execute_pcc_waveguide_governed_pass`)
execution:
  - `--mode live`  : Live Gemini 4 (`gemini-4-carbon` / `gemini-4-neon`) API calls.
  - `--mode replay`: Deterministic replay exercising Lakatosian counterexamples
                     (stale `carry` flag clobber & colliding PDM carriers) + Lean 4.36.0.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
if str(_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(_PKG_ROOT))

from sol_amb.llm_synthesizer import ScriptedReplayLLMBackend, SolLLMBackend
from sol_amb.waveguide_inventor import AMBWaveguideRSISession


def build_waveguide_replay_script(
    include_omega_deep_stack: bool = True,
    include_multilane_scaling: bool = False,
    include_simd_hcam: bool = False,
    include_entangled_atomic: bool = False,
    include_sharded_tx_gc: bool = False,
    include_wavefront_tensor_pipeline: bool = False,
    include_rebalance_reloc_sync: bool = False,
    include_court_cal_synth_reshape: bool = False,
    include_cadence_entangled_feedback_gov: bool = False,
    include_arith_atomic_reloc_fault_rebalance: bool = False,
    include_route_fault_topo_resonant_core_asm: bool = False,
    include_pipeline_wavefront_burnin_release_finalization: bool = False,
) -> List[Dict[str, Any]]:
    """
    Deterministic replay sequence exercising all 7 Waveguide & Omega CSM theorem families
    (or the 3 foundational leaf families when `include_omega_deep_stack=False`) with
    live Lakatosian counterexample refutations & Core Lean 4.36.0 proofs.
    """
    compact_tactics = "\n".join(
        [
            "have h_xor : ∀ (u v : List Bool), v.length = u.length → wvXor (wvXor u v) v = u := by",
            "  intro u",
            "  induction u with",
            "  | nil =>",
            "    intro v hv",
            "    cases v with",
            "    | nil => rfl",
            "    | cons _ _ => simp at hv",
            "  | cons a as ih =>",
            "    intro v hv",
            "    cases v with",
            "    | nil => simp at hv",
            "    | cons b bs =>",
            "      simp only [List.length_cons, Nat.add_right_cancel_iff] at hv",
            "      have hb : xor (xor a b) b = a := by cases a <;> cases b <;> rfl",
            "      simp only [wvXor, hb]",
            "      exact congrArg (List.cons a) (ih bs hv)",
            "dsimp only [execXorPair, execFlagSafeId]",
            "rw [h_xor x y h_len]",
        ]
    )
    prefix_assoc_tactics = "\n".join(
        [
            "cases hi with | mk gh ph =>",
            "cases mid with | mk gm pm =>",
            "cases lo with | mk gl pl =>",
            "cases gh <;> cases ph <;> cases gm <;> cases pm <;> cases gl <;> cases pl <;> rfl",
        ]
    )
    prefix_hom_tactics = "\n".join(
        [
            "cases hi with | mk gh ph =>",
            "cases lo with | mk gl pl =>",
            "cases gh <;> cases ph <;> cases gl <;> cases pl <;> cases cIn <;> rfl",
        ]
    )
    pdm_orth_tactics = "\n".join(
        [
            "have hs : (p.modeA == p.modeA) = true := by simp",
            "simp only [spec2, hs, h_orth, Bool.false_eq_true, ite_true, ite_false, Int.add_zero]",
        ]
    )
    pdm_barrier_tactics = "\n".join(
        [
            "intro h_all",
            "have h1 := h_all true false",
            "have h2 := h_all false true",
            "have h_eq : spec2 p true false amp = spec2 p false true amp := by",
            "  funext m",
            "  simp only [spec2, h_coll]",
            "  cases (m == p.modeB) <;> simp",
            "rw [h_eq, h2] at h1",
            "injection h1 with h_tf",
            "cases h_tf",
        ]
    )

    base_items: List[Dict[str, Any]] = [
        # 1a. Flawed Wideword Compaction (forgets ALU carry-flag preservation -> caught by JC probe!)
        {
            "law_id": "wideword_naive_mov",
            "description": "Naive MOV replacement omitting carry-flag clear",
            "law_family": "wideword_algebraic_compaction",
            "preserve_alu_flags": False,
            "right_to_left_msb_first": True,
            "require_distinct_period_quadrature": True,
            "min_amplitude_threshold": 0.5,
            "lean_proof_tactics": compact_tactics,
            "lean_bridge_tactics": "",
        },
        # 1b. Repaired Flag-Safe Wideword Compaction
        {
            "law_id": "wideword_flag_safe_xor_compaction",
            "description": "Flag-safe W-bit wideword XOR self-inverse & idempotent microcode compaction",
            "law_family": "wideword_algebraic_compaction",
            "preserve_alu_flags": True,
            "right_to_left_msb_first": True,
            "require_distinct_period_quadrature": True,
            "min_amplitude_threshold": 0.5,
            "lean_proof_tactics": compact_tactics,
            "lean_bridge_tactics": "",
        },
        # 2. Kogge-Stone Parallel-Prefix Carry Semigroup
        {
            "law_id": "kogge_stone_carry_semigroup",
            "description": "Associative Generate-Propagate monoid enabling O(log2 L) inter-lane prefix carry",
            "law_family": "prefix_carry_tree_associativity",
            "preserve_alu_flags": True,
            "right_to_left_msb_first": True,
            "require_distinct_period_quadrature": True,
            "min_amplitude_threshold": 0.5,
            "lean_proof_tactics": prefix_assoc_tactics,
            "lean_bridge_tactics": prefix_hom_tactics,
        },
    ]

    if include_omega_deep_stack:
        pred_tactics = "cases cond <;> rfl"
        sched_tactics = "\n".join(
            [
                "dsimp only [execLoad, execStore, execParallelStoreLoad, updS]",
                "simp only [h_disj, Bool.false_eq_true, ite_false]",
            ]
        )
        chan_tactics = "simp [cSend, cRoute, cRecvKeep, fusedSendRouteRecv, updC, h_mask]"
        omega_res_tactics = "\n".join(
            [
                "dsimp only [diffForce]",
                "have hd : psiB - psiH = -(psiH - psiB) := by omega",
                "rw [hd, Int.mul_neg, Int.sub_eq_add_neg, Int.neg_neg, ← Int.add_mul]",
                "have hw : -s.w0 + -s.w0 = -(2 * s.w0) := by omega",
                "rw [hw, Int.neg_mul, h_tune]",
            ]
        )
        omega_pml_tactics = "\n".join(
            [
                "dsimp only [absorbedFactor]",
                "have h2s : 0 ≤ 2 * s.scale - s.gamma := by omega",
                "exact Int.mul_nonneg (Int.mul_nonneg h_m h_v) (Int.mul_nonneg h_glo h2s)",
            ]
        )
        base_items.extend(
            [
                # 3a. Flawed Branch-Diamond Predication (allows PSTORE_WO -> caught by control-memory bridge!)
                {
                    "law_id": "pred_naive_store",
                    "description": "Flawed predication allowing untaken arm memory stores",
                    "law_family": "branch_diamond_predication_lowering",
                    "forbid_predicated_memory_stores": False,
                    "require_dead_arm_flags": True,
                    "lean_proof_tactics": pred_tactics,
                    "lean_bridge_tactics": "",
                },
                # 3b. Repaired Store-Free, Dead-Flag Branch-Diamond Predication
                {
                    "law_id": "branch_diamond_select_predication",
                    "description": "Store-free dead-flag branch-diamond SELECT lowering equivalence",
                    "law_family": "branch_diamond_predication_lowering",
                    "forbid_predicated_memory_stores": True,
                    "require_dead_arm_flags": True,
                    "lean_proof_tactics": pred_tactics,
                    "lean_bridge_tactics": "",
                },
                # 4. Superblock Wavefront Hazard & Memory-Shard Commutativity
                {
                    "law_id": "superblock_disjoint_shard_wavefront",
                    "description": "Disjoint register & static memory-shard wavefront scheduling commutativity",
                    "law_family": "superblock_wavefront_hazard_commutativity",
                    "enforce_raw_war_waw_and_shard_disjointness": True,
                    "lean_proof_tactics": sched_tactics,
                    "lean_bridge_tactics": "",
                },
                # 5a. Flawed v1 Channel Kernel Fusion (allows duplicate clear_on_recv -> caught by channel_state!)
                {
                    "law_id": "v1_chan_naive_dup_recv",
                    "description": "Flawed channel fusion allowing duplicate destructive receives",
                    "law_family": "v1_channel_kernel_fusion",
                    "forbid_duplicate_clear_on_recv_channel": False,
                    "require_nonzero_route_mask": True,
                    "lean_proof_tactics": chan_tactics,
                    "lean_bridge_tactics": "",
                },
                # 5b. Repaired Micro-ISA v1 Waveguide Channel Kernel Fusion
                {
                    "law_id": "v1_channel_fanout_parallel_load_fusion",
                    "description": "Micro-ISA v1 non-destructive channel fanout & parallel-load kernel fusion",
                    "law_family": "v1_channel_kernel_fusion",
                    "forbid_duplicate_clear_on_recv_channel": True,
                    "require_nonzero_route_mask": True,
                    "lean_proof_tactics": chan_tactics,
                    "lean_bridge_tactics": "",
                },
            ]
        )
        if include_multilane_scaling:
            multilane_tactics = (
                "cases c <;> dsimp only [selLane256, gpStep256, bitV] <;> "
                "by_cases h1 : a + b ≥ 256 <;> by_cases h2 : a + b = 255 <;> simp [h1, h2] <;> omega"
            )
            base_items.extend(
                [
                    # 5c-a. Flawed Multi-Lane Carry-Select (allows naive any(generate) -> caught by 0x000000FF + 1 probe!)
                    {
                        "law_id": "multilane_naive_any_gen",
                        "description": "Flawed multi-lane carry summary ignoring blocking propagate=false lanes",
                        "law_family": "multilane_carry_select_wideword_scaling",
                        "forbid_naive_any_generate_carry": False,
                        "preserve_cluster_spine_carry": True,
                        "lean_proof_tactics": multilane_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5c-b. Repaired 32/64-Bit Multi-Lane Carry-Select & Hierarchical Spine Kogge-Stone Scaling
                    {
                        "law_id": "multilane_carry_select_kogge_stone_spine",
                        "description": "32/64-bit 4/8-lane Carry-Select & Spine_0 Kogge-Stone WideWord arithmetic scaling",
                        "law_family": "multilane_carry_select_wideword_scaling",
                        "forbid_naive_any_generate_carry": True,
                        "preserve_cluster_spine_carry": True,
                        "lean_proof_tactics": multilane_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )
        if include_simd_hcam:
            simd_hcam_tactics = (
                "dsimp only [maskSubwordGP, evalGP, modAdd256]\n"
                "constructor\n"
                "· rfl\n"
                "· omega"
            )
            base_items.extend(
                [
                    # 5d-a. Flawed Level 14 SIMD SWAR (omits subword MSB carry-kill -> leaks carry across halfwords!)
                    {
                        "law_id": "simd_unmasked_swar_bleed",
                        "description": "Flawed SWAR vector addition without MSB boundary carry-kill",
                        "law_family": "simd_swar_geodesic_hcam_scaling",
                        "enforce_simd_subword_carry_kill": False,
                        "forbid_nonassociative_geodesic_reduction": True,
                        "require_unique_hcam_tag_match": True,
                        "lean_proof_tactics": simd_hcam_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5d-b. Repaired Level 14 Partitioned SWAR SIMD, Associative Geodesic Tree & 8-Bank H-CAM Recall
                    {
                        "law_id": "simd_swar_geodesic_hcam_partitioned",
                        "description": "Level 14 Partitioned SWAR Kogge-Stone SIMD, Associative Geodesic Tree Reduction & 8-Bank H-CAM Recall",
                        "law_family": "simd_swar_geodesic_hcam_scaling",
                        "enforce_simd_subword_carry_kill": True,
                        "forbid_nonassociative_geodesic_reduction": True,
                        "require_unique_hcam_tag_match": True,
                        "lean_proof_tactics": simd_hcam_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )
        if include_entangled_atomic:
            entangled_2pc_tactics = (
                "cases a1 <;> cases b1 <;> cases c1 <;> "
                "cases a2 <;> cases b2 <;> cases c2 <;> "
                "cases p0 <;> cases p1 <;> simp_all [maj3, exec2PC2]"
            )
            base_items.extend(
                [
                    # 5e-a. Flawed Levels 15-17 Entangled Consensus (non-strict 50% quorum -> caught by 4-node split-brain!)
                    {
                        "law_id": "entangled_split_brain_submajority",
                        "description": "Flawed multi-sequencer quorum allowing 50% disjoint split-brain commits",
                        "law_family": "entangled_quorum_atomic_commit_scaling",
                        "enforce_multihop_coherence_budget": True,
                        "require_strict_majority_quorum": False,
                        "require_all_participant_rollback_snapshots": True,
                        "lean_proof_tactics": entangled_2pc_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5e-b. Repaired Levels 15-17 Multi-Manifold Entanglement, Strict Quorum & 2PC Atomic Commit
                    {
                        "law_id": "entangled_supermajority_2pc_atomic_commit",
                        "description": "Levels 15-17 Multi-Hop Coherence Triangle, Strict-Supermajority Quorum Intersection & All-or-Nothing 2PC",
                        "law_family": "entangled_quorum_atomic_commit_scaling",
                        "enforce_multihop_coherence_budget": True,
                        "require_strict_majority_quorum": True,
                        "require_all_participant_rollback_snapshots": True,
                        "lean_proof_tactics": entangled_2pc_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )
        if include_sharded_tx_gc:
            sharded_gc_tactics = (
                "simp only [asc2, decide_eq_true_eq] at h_ord\n"
                "constructor\n"
                "· simp [asc2]\n"
                "  omega\n"
                "· decide"
            )
            base_items.extend(
                [
                    # 5f-a. Flawed Levels 18-20 Compaction (1-step remap -> caught by 2-hop dangling-edge probe!)
                    {
                        "law_id": "sharded_onestep_dangling_compaction",
                        "description": "Flawed 1-step linear-chain compaction leaving dangling edges on multi-hop relays",
                        "law_family": "sharded_s2pl_transitive_gc_scaling",
                        "require_hierarchical_strict_quorum": True,
                        "enforce_alphabetical_s2pl_lock_order": True,
                        "require_transitive_compaction_remap": False,
                        "lean_proof_tactics": sharded_gc_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5f-b. Repaired Levels 18-20 Multi-Shard Partitioning, S2PL Deadlock-Free Transactions & Transitive GC
                    {
                        "law_id": "sharded_s2pl_transitive_compaction",
                        "description": "Levels 18-20 2-Tier Hierarchical Strict Quorum, Alphabetical S2PL Deadlock Exclusion & Transitive Path-Compressed Compaction",
                        "law_family": "sharded_s2pl_transitive_gc_scaling",
                        "require_hierarchical_strict_quorum": True,
                        "enforce_alphabetical_s2pl_lock_order": True,
                        "require_transitive_compaction_remap": True,
                        "lean_proof_tactics": sharded_gc_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )
        if include_wavefront_tensor_pipeline:
            wavefront_tensor_pipe_tactics = "\n".join(
                [
                    "refine ⟨?_, ?_⟩",
                    "· dsimp only [shardEnd4]",
                    "  have h_mod : n % 4 < 4 := Nat.mod_lt n (by decide)",
                    "  have h_min : Nat.min 4 (n % 4) = n % 4 := Nat.min_eq_right (Nat.le_of_lt h_mod)",
                    "  rw [h_min]",
                    "  exact Nat.div_add_mod n 4",
                    "· cases b1 <;> cases b2 <;> decide",
                ]
            )
            base_items.extend(
                [
                    # 5g-a. Flawed Levels 21-24 Tensor Sharding (naive floor division -> drops 2 tail elements on TensorShape([10])!)
                    {
                        "law_id": "wavefront_tensor_naive_floor_tail_drop",
                        "description": "Flawed floor-division 4-core tensor sharding dropping tail elements on non-divisible shapes",
                        "law_family": "wavefront_tensor_pipeline_bypass_scaling",
                        "enforce_cfl_wavefront_stability": True,
                        "require_balanced_remainder_tensor_sharding": False,
                        "forbid_consensus_and_exclusive_lock_bypass": True,
                        "lean_proof_tactics": wavefront_tensor_pipe_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5g-b. Repaired Levels 21-24 CFL-Stable Wavefront PML, Remainder-Balanced Tensor Sharding & Causal Lock-Free Bypass
                    {
                        "law_id": "wavefront_pml_balanced_tensor_causal_bypass",
                        "description": "Levels 21-24 CFL-Stable CSR Wavefront PML, 4-Core Remainder-Balanced Tensor Sharding & Causal Consensus/Exclusive-Lock Bypass Safety",
                        "law_family": "wavefront_tensor_pipeline_bypass_scaling",
                        "enforce_cfl_wavefront_stability": True,
                        "require_balanced_remainder_tensor_sharding": True,
                        "forbid_consensus_and_exclusive_lock_bypass": True,
                        "lean_proof_tactics": wavefront_tensor_pipe_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )
        if include_rebalance_reloc_sync:
            rebalance_reloc_sync_tactics = "\n".join(
                [
                    "refine ⟨by decide, rfl, ?_⟩",
                    "intro h_u",
                    "dsimp only [uniformHash2] at h_u",
                    "simp only [Bool.and_eq_true, decide_eq_true_eq] at h_u",
                    "omega",
                ]
            )
            base_items.extend(
                [
                    # 5h-a. Flawed Levels 25-28 Multi-Manifold Lock Coordination (omits cross-manifold wait-for cycle check!)
                    {
                        "law_id": "rebalance_reloc_cross_manifold_2cycle_blind",
                        "description": "Flawed multi-manifold lock checker missing 2-manifold single-shard wait-for cycles",
                        "law_family": "rebalance_relocation_multimanifold_sync_scaling",
                        "require_sandbox_token_and_pdm_relocation_guard": True,
                        "enforce_cross_manifold_wait_for_acyclic_locks": False,
                        "require_two_tier_quorum_and_uniform_checkpoint_hash": True,
                        "lean_proof_tactics": rebalance_reloc_sync_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5h-b. Repaired Levels 25-28 Congestion Rebalancing, Sandbox PDM Relocation, Acyclic Global Locks & Uniform-Hash 2-Tier Sync
                    {
                        "law_id": "rebalance_sandbox_reloc_acyclic_uniform_sync",
                        "description": "Levels 25-28 Congestion-Variance Rebalancing, Token-Scoped Sandbox PDM Rollback, Acyclic Wait-For Global Locks & Uniform-Hash 2-Tier Geodesic Commit",
                        "law_family": "rebalance_relocation_multimanifold_sync_scaling",
                        "require_sandbox_token_and_pdm_relocation_guard": True,
                        "enforce_cross_manifold_wait_for_acyclic_locks": True,
                        "require_two_tier_quorum_and_uniform_checkpoint_hash": True,
                        "lean_proof_tactics": rebalance_reloc_sync_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )
        if include_court_cal_synth_reshape:
            court_cal_synth_reshape_tactics = "\n".join(
                [
                    "refine ⟨by decide, ?_, ?_⟩",
                    "· dsimp only [candIsolated] at h_iso",
                    "  simp only [Bool.and_eq_true, decide_eq_true_eq] at h_iso",
                    "  omega",
                    "· dsimp only [flat2D, unflat2D]",
                    "  rw [Nat.mul_comm (k / 8) 8]",
                    "  exact Nat.div_add_mod k 8",
                ]
            )
            base_items.extend(
                [
                    # 5i-a. Flawed Levels 29-32 Court Manifest Review (omits cross-level verdict alignment check -> caught by Seam 29 probe!)
                    {
                        "law_id": "court_manifest_cross_level_forgery_blind",
                        "description": "Flawed manifest gate allowing forged cross-level promotion verdicts",
                        "law_family": "court_calibration_fabric_reshape_scaling",
                        "require_manifest_level_verdict_alignment": False,
                        "require_candidate_phase_table_isolation": True,
                        "require_lossless_bijective_reshape_and_quadrature_leases": True,
                        "lean_proof_tactics": court_cal_synth_reshape_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5i-b. Repaired Levels 29-32 Level-Aligned Manifests, Candidate Phase Isolation, Partitioned SIMD Synthesis & Bijective Reshape
                    {
                        "law_id": "court_cal_isolated_fabric_bijective_reshape",
                        "description": "Levels 29-32 Level-Aligned Court Manifests, Lane -30 Candidate Phase Isolation, 4-Mode Partitioned SIMD Fabric Synthesis & Lossless Bijective Manifold Reshape",
                        "law_family": "court_calibration_fabric_reshape_scaling",
                        "require_manifest_level_verdict_alignment": True,
                        "require_candidate_phase_table_isolation": True,
                        "require_lossless_bijective_reshape_and_quadrature_leases": True,
                        "lean_proof_tactics": court_cal_synth_reshape_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )
        if include_cadence_entangled_feedback_gov:
            cadence_entangled_feedback_gov_tactics = "\n".join(
                [
                    "dsimp only [tickAligned2] at h_t",
                    "dsimp only [passivePML] at h_p",
                    "simp only [decide_eq_true_eq] at h_t",
                    "simp only [Bool.and_eq_true, decide_eq_true_eq] at h_p",
                    "exact ⟨h_t, h_p, by decide⟩",
                ]
            )
            base_items.extend(
                [
                    # 5j-a. Flawed Levels 33-36 Cadence & Sequencer Gate (allows cross-tick skew & `hold` votes -> caught by Seams 33 & 34 probe!)
                    {
                        "law_id": "cadence_cross_tick_skew_and_hold_vote_blind",
                        "description": "Flawed cadence/sequencer barrier allowing cross-tick checkpoint skew and hold votes",
                        "law_family": "cadence_entangled_feedback_governance_scaling",
                        "require_tick_aligned_cadence_and_unanimous_sequencers": False,
                        "require_multiaxis_feedback_and_passive_pml_bounds": True,
                        "require_acyclic_levelup_dag_and_scoped_sandbox_tokens": True,
                        "lean_proof_tactics": cadence_entangled_feedback_gov_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5j-b. Repaired Levels 33-36 Tick-Aligned Cadence, Unanimous Sequencer Commits, 3-Axis Feedback & 16-Gate Runtime Governance
                    {
                        "law_id": "cadence_unanimous_entangled_feedback_scoped_gov",
                        "description": "Levels 33-36 Tick-Aligned Temporal Cadence, Unanimous Sequencer Commits, 3-Axis Entangled Feedback & Passive PML Bounds, and Acyclic 16-Gate Scoped-Token Runtime Governance",
                        "law_family": "cadence_entangled_feedback_governance_scaling",
                        "require_tick_aligned_cadence_and_unanimous_sequencers": True,
                        "require_multiaxis_feedback_and_passive_pml_bounds": True,
                        "require_acyclic_levelup_dag_and_scoped_sandbox_tokens": True,
                        "lean_proof_tactics": cadence_entangled_feedback_gov_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )
        if include_arith_atomic_reloc_fault_rebalance:
            arith_atomic_reloc_fault_rebal_tactics = "\n".join(
                [
                    "dsimp only [totalHashEq] at h_tot",
                    "simp [decide_eq_true_eq] at h_tot",
                    "exact ⟨h_tot, by decide, by decide, by decide, by decide⟩",
                ]
            )
            base_items.extend(
                [
                    # 5k-a. Flawed Levels 37-41 Brent-Kung & Atomic 2PC Gate (allows unprepared 2PC commit -> caught by Seams 37 & 38 probe!)
                    {
                        "law_id": "unprepared_2pc_and_placeholder_brent_kung_blind",
                        "description": "Flawed Brent-Kung & atomic 2PC rule allowing unprepared idle participants to commit",
                        "law_family": "arithmetic_atomic_relocation_fault_rebalance_scaling",
                        "require_brent_kung_prefix_and_prepared_atomic_2pc": False,
                        "require_total_state_hash_guard_and_fail_closed_oracle": True,
                        "require_scored_geodesic_routes_and_verified_rebalance_commit": True,
                        "lean_proof_tactics": arith_atomic_reloc_fault_rebal_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5k-b. Repaired Levels 37-41 Brent-Kung Arithmetic, Prepared 2PC, Total StateHash Relocation, Fail-Closed 35-Fault Oracle & Geodesic Rebalancing
                    {
                        "law_id": "brent_kung_prepared_2pc_fail_closed_geodesic_rebalance",
                        "description": "Levels 37-41 5-Stage Brent-Kung Prefix Arithmetic, Prepared-Only 2PC Atomic Commits, Total Non-Null StateHashGuard Relocation, Fail-Closed 35-Fault Safety Oracle & Geodesic Route/Waveguide Rebalancing",
                        "law_family": "arithmetic_atomic_relocation_fault_rebalance_scaling",
                        "require_brent_kung_prefix_and_prepared_atomic_2pc": True,
                        "require_total_state_hash_guard_and_fail_closed_oracle": True,
                        "require_scored_geodesic_routes_and_verified_rebalance_commit": True,
                        "lean_proof_tactics": arith_atomic_reloc_fault_rebal_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )
        if include_route_fault_topo_resonant_core_asm:
            route_fault_topo_res_core_tactics = "\n".join(
                [
                    "dsimp only [losslessTopoReady] at h_topo",
                    "simp [decide_eq_true_eq] at h_topo",
                    "exact ⟨h_topo, by decide, by decide, by decide, by decide, by decide⟩",
                ]
            )
            base_items.extend(
                [
                    # 5l-a. Flawed Levels 42-45 Topology Shape Guard (ignores edge_count_preserved -> caught by 28->0 edge-severing probe!)
                    {
                        "law_id": "edge_blind_topology_and_or_masked_resonant_sync",
                        "description": "Flawed topology relocation rule ignoring severed waveguide/entanglement edges",
                        "law_family": "route_fault_topology_resonant_core_assembly_scaling",
                        "require_nonempty_route_fault_matrices_and_7map_rollback": True,
                        "require_edge_preserving_topology_guard_and_abort_monotonic_migration": False,
                        "require_none_safe_resonant_sync_and_disjoint_multicore_binding": True,
                        "lean_proof_tactics": route_fault_topo_res_core_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5l-b. Repaired Levels 42-45 42-Case Route/Opt Fault Matrices, Node+Edge Topology Relocation, None-Safe Resonant Sync & 2/4/8-Core Disjoint Assembly
                    {
                        "law_id": "nonempty_route_fault_edge_topo_none_safe_resonant_disjoint_multicore",
                        "description": "Levels 42-45 Non-Empty 33+9 Route/Opt Fault Matrices & 7-Map Rollback, Node+Edge Lossless Topology Relocation & Abort-Monotonic Migration, None-Safe Resonant Cadence Sync & 2/4/8-Core Disjoint 16-Lane Multi-Core Assembly",
                        "law_family": "route_fault_topology_resonant_core_assembly_scaling",
                        "require_nonempty_route_fault_matrices_and_7map_rollback": True,
                        "require_edge_preserving_topology_guard_and_abort_monotonic_migration": True,
                        "require_none_safe_resonant_sync_and_disjoint_multicore_binding": True,
                        "lean_proof_tactics": route_fault_topo_res_core_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )
        if include_pipeline_wavefront_burnin_release_finalization:
            pipeline_wf_burnin_rc_final_tactics = "\n".join(
                [
                    "dsimp only [enclosedInterval] at h_enc",
                    "simp only [Bool.and_eq_true, decide_eq_true_eq] at h_enc",
                    "exact ⟨⟨by omega, by omega⟩, by decide, by decide, by decide, by decide, by decide, by decide⟩",
                ]
            )
            base_items.extend(
                [
                    # 5m-a. Flawed Levels 46-50 Burn-In Ledger & API Contract Gate (allows backwards cycle chain & swapped parameter order -> caught by Seams 48 & 49 probe!)
                    {
                        "law_id": "backwards_burnin_ledger_and_unordered_api_set_blind",
                        "description": "Flawed burn-in ledger & API contract rule allowing backwards cycle chains and swapped parameter sets",
                        "law_family": "pipeline_wavefront_burnin_release_finalization_scaling",
                        "require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback": True,
                        "require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze": False,
                        "require_default_deny_gateway_12inv_lockdown_and_payload_finalization": True,
                        "lean_proof_tactics": pipeline_wf_burnin_rc_final_tactics,
                        "lean_bridge_tactics": "",
                    },
                    # 5m-b. Repaired Levels 46-50 All-Packet Wavefront Interval Enclosure, 45-Case Fail-Closed Wavefront Fault Oracle, Monotonic Hash-Chained Burn-In, RC-49 Ordered API Freeze & Level-50 Default-Deny Finalization
                    {
                        "law_id": "apex_wavefront_enclosure_fail_closed_burnin_ordered_rc_default_deny_finalization",
                        "description": "Levels 46-50 All-Packet Wavefront Interval Enclosure & Geodesic Pipeline Balancing, 45-Case Fail-Closed Wavefront Fault Oracle & 6-Map Rollback, Monotonic Hash-Chained Burn-In & 9-Component Rollback, RC-49 Ordered API Freeze & Level-50 Default-Deny 11-Gate/12-Lockdown Finalization",
                        "law_family": "pipeline_wavefront_burnin_release_finalization_scaling",
                        "require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback": True,
                        "require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze": True,
                        "require_default_deny_gateway_12inv_lockdown_and_payload_finalization": True,
                        "lean_proof_tactics": pipeline_wf_burnin_rc_final_tactics,
                        "lean_bridge_tactics": "",
                    },
                ]
            )

    base_items.extend(
        [
            # 6a. Flawed Phase 3 PDM Carrier Closure (omits distinct period-quadrature guard -> caught by PDM probe!)
            {
                "law_id": "pdm_aliased_carrier",
                "description": "Flawed PDM carrier rule allowing colliding period-quadrature pairs",
                "law_family": "pdm_orthogonal_carrier_closure",
                "preserve_alu_flags": True,
                "right_to_left_msb_first": True,
                "require_distinct_period_quadrature": False,
                "min_amplitude_threshold": 0.5,
                "lean_proof_tactics": pdm_orth_tactics,
                "lean_bridge_tactics": pdm_barrier_tactics,
            },
            # 6b. Repaired Phase 3 PDM Orthogonal Carrier Closure
            {
                "law_id": "pdm_kronecker_orthogonal_closure",
                "description": "Phase 3 ΔL PDM quadrature carrier collision barrier & Kronecker-orthogonal demodulation",
                "law_family": "pdm_orthogonal_carrier_closure",
                "preserve_alu_flags": True,
                "right_to_left_msb_first": True,
                "require_distinct_period_quadrature": True,
                "min_amplitude_threshold": 0.5,
                "lean_proof_tactics": pdm_orth_tactics,
                "lean_bridge_tactics": pdm_barrier_tactics,
            },
        ]
    )

    if include_omega_deep_stack:
        base_items.extend(
            [
                # 7a. Flawed Phase 3 Omega CSM Genesis (unreduced w0 = M*omega^2 -> caught by live SOLEngine RK4 probe!)
                {
                    "law_id": "omega_csm_unreduced_detuned",
                    "description": "Flawed unreduced w0=M*omega^2 resonator stiffness",
                    "law_family": "omega_csm_pml_carrier_relocation_genesis",
                    "use_reduced_mass_resonator_tuning": False,
                    "preserve_quadrature_pair_relocation": True,
                    "enforce_subunity_pml_damping": True,
                    "lean_proof_tactics": omega_res_tactics,
                    "lean_bridge_tactics": omega_pml_tactics,
                },
                # 7b. Repaired Phase 3 Omega CSM Reduced-Mass Resonator, PML Contraction & Shadow Carrier Relocation
                {
                    "law_id": "omega_csm_reduced_mass_pml_relocation",
                    "description": "Phase 3 ΔL Omega CSM reduced-mass resonator (2*w0=M*omega^2), PML Lyapunov contraction & shadow relocation",
                    "law_family": "omega_csm_pml_carrier_relocation_genesis",
                    "use_reduced_mass_resonator_tuning": True,
                    "preserve_quadrature_pair_relocation": True,
                    "enforce_subunity_pml_damping": True,
                    "lean_proof_tactics": omega_res_tactics,
                    "lean_bridge_tactics": omega_pml_tactics,
                },
            ]
        )

    return base_items


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Proof-Carrying Waveguide RC2 Discovery Loop")
    parser.add_argument(
        "--mode",
        choices=("live", "replay"),
        default="replay",
        help="Use 'live' for Gemini 4 (Carbon/Neon) API calls or 'replay' for deterministic Lakatos+Lean4 test.",
    )
    parser.add_argument(
        "--persist",
        type=str,
        default="",
        help="Optional JSON ledger path to persist and hydrate promoted Waveguide PCC theorems.",
    )
    args = parser.parse_args()

    if args.mode == "live":
        backend = SolLLMBackend()
    else:
        backend = ScriptedReplayLLMBackend(
            build_waveguide_replay_script(), model_label="gemini-4-carbon (replay)"
        )

    ledger_path = Path(args.persist) if args.persist else None
    session = AMBWaveguideRSISession(
        backend=backend,
        max_repair_rounds=3,
        persist_ledger_path=ledger_path,
        enable_persistence=bool(args.persist),
    )
    report = session.run()

    print("=" * 96)
    print(f"SOL-AMB PROOF-CARRYING WAVEGUIDE RC2 DISCOVERY LOOP (mode={args.mode})")
    print("=" * 96)
    print(f"Hydrated from disk          : {report.hydrated_from_disk} ({report.hydrated_pass_ids})")
    print(f"Raw Physical PDM/Stage Ops  : {report.raw_physical_ops:,}")
    print(f"Post-PCC Physical Ops       : {report.post_pcc_physical_ops:,}")
    phys_ratio = report.raw_physical_ops / max(1, report.post_pcc_physical_ops)
    work_ratio = report.raw_total_work_ops / max(1, report.post_pcc_total_work_ops)
    print(f"Physical Op Reduction       : {phys_ratio:.2f}x ({report.raw_total_work_ops:,} -> {report.post_pcc_total_work_ops:,} total ops = {work_ratio:.2f}x)")
    print(f"Ontological Tension Ξ_t     : {report.xi_before_genesis:.2f} -> {report.xi_after_genesis:.2f} (Ξ_crit = 2.00)")
    print(f"100% Verdict Equivalence    : {report.verdict_equivalence_100pct}")
    print(f"100% Register/Flag/Demod Eq : {report.value_equivalence_100pct}")
    print(f"RC2 PCC Decisions Valid     : {report.rc2_all_decisions_valid} ({len(report.rc2_certificates)} certificates minted)")
    print("-" * 96)

    for adm, cert in zip(report.admissions, report.rc2_certificates):
        score_str = f"{adm.utility_receipt.total_score:+.4f}" if adm.utility_receipt else "N/A"
        tag = "Phase-3 ΔL Genesis" if adm.is_genesis else "Phase-1 Channel"
        print(
            f"[{'ADMITTED TO RC2' if adm.promoted else 'BLOCKED'}] {adm.capsule_id} ({tag})\n"
            f"  Theorem : {adm.theorem_name} (axioms={list(adm.kernel_receipt.axioms_used)})\n"
            f"  Pass ID : {adm.pass_id} | Score={score_str} | Rounds={adm.repair_rounds} | Models={list(adm.models_used)}\n"
            f"  PCC Cert: {cert.certificate_id} (digest={cert.certificate_digest[:16]}...)"
        )

    print("-" * 96)
    for qid, t_raw in report.per_query_raw.items():
        t_pcc = report.per_query_after[qid]
        print(
            f"  {qid:44s} | ok={str(t_raw.passed):5s}->{str(t_pcc.passed):5s} | "
            f"ops={t_raw.total_work_ops:9,d}->{t_pcc.total_work_ops:7,d} | "
            f"via {t_pcc.accelerated_by} (rc2_exec={t_pcc.rc2_execution_digest[:10] or 'baseline'})"
        )
    print("=" * 96)

    if (
        not report.verdict_equivalence_100pct
        or not report.value_equivalence_100pct
        or not report.rc2_all_decisions_valid
        or report.post_pcc_physical_ops >= report.raw_physical_ops
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
