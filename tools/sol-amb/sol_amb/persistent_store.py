#!/usr/bin/env python3
"""
Persistent `K_0`-Verified Theorem Ledger (`tools/sol-amb/sol_amb/persistent_store.py`)
======================================================================================
Persists promoted Channel Ia (`EquationalRewriteSpec`) and Phase 3 `ΔL` / Channel II
(`GateCloneBarrierSpec`) discoveries to disk (`data/rsi/amb_promoted_theorems.json`),
and hydrates them back into `AMBRealizerRegistry` across process restarts and overnight
`sol-hippocampus` / `rsi_engine` cycles.

Zero-Trust Disk Invariant (Preserving Theorem 1 Across Persistence):
  On cold-boot hydration, every persisted entry is:
    1. Re-checked for `entry_integrity_sha256` and `bindsTransform` SHA-256 digest match,
    2. Re-compiled from its declarative `RealizerDSLSpec` (never `pickle` or raw `exec`!),
    3. Re-verified through `LeanKernelRanger` (`lake env lean` + `#print axioms`) when
       `verify_with_lean_kernel=True` (default), so even tampered JSON on disk can NEVER
       admit an unproved or unsound pass!
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from .contracts import (
    AutopoieticUtilityReceipt,
    KernelVerificationReceipt,
    sha256_text,
)
from .lean_kernel_ranger import LeanKernelRanger
from .realizer_dsl import (
    CompiledContinuousPhysicsPass,
    CompiledWaveguidePass,
    ContinuousPhysicsSpec,
    EquationalRewriteSpec,
    GateCloneBarrierSpec,
    WaveguidePhysicsSpec,
    compile_continuous_physics_spec,
    compile_equational_rewrite,
    compile_gate_clone_barrier,
    compile_waveguide_physics_spec,
    lakatos_check_continuous_physics,
    lakatos_check_equational_rewrite,
    lakatos_check_gate_clone_barrier,
    lakatos_check_waveguide_physics,
)
from .realizer_inventor import AMBRealizerRegistry

_THIS_DIR = Path(__file__).resolve().parent
_SOL_ROOT = _THIS_DIR.parent.parent.parent
DEFAULT_THEOREM_LEDGER_PATH = _SOL_ROOT / "data" / "rsi" / "amb_promoted_theorems.json"


def _compute_entry_integrity_hash(
    kind: str,
    spec_dict: Dict[str, Any],
    theorem_full_name: str,
    pass_id: str,
    transform_sha256: str,
) -> str:
    canonical = json.dumps(
        {
            "store_version": "amb_store_v1",
            "kind": kind,
            "spec": spec_dict,
            "theorem_full_name": theorem_full_name,
            "pass_id": pass_id,
            "transform_sha256": transform_sha256,
        },
        sort_keys=True,
    )
    return sha256_text(canonical)


def _spec_to_dict(
    spec: Union[
        EquationalRewriteSpec,
        GateCloneBarrierSpec,
        ContinuousPhysicsSpec,
        WaveguidePhysicsSpec,
    ]
) -> Dict[str, Any]:
    if isinstance(spec, EquationalRewriteSpec):
        return {
            "rule_id": spec.rule_id,
            "description": spec.description,
            "lhs_pattern": spec.lhs_pattern,
            "rhs_pattern": spec.rhs_pattern,
            "lean_proof_tactics": spec.lean_proof_tactics,
            "claim_pattern": spec.claim_pattern,
            "entailed_claim_ids": list(spec.entailed_claim_ids),
        }
    if isinstance(spec, ContinuousPhysicsSpec):
        return {
            "law_id": spec.law_id,
            "description": spec.description,
            "law_family": spec.law_family,
            "lean_proof_tactics": spec.lean_proof_tactics,
            "lean_bridge_tactics": spec.lean_bridge_tactics,
            "requires_zero_c_press": bool(spec.requires_zero_c_press),
            "requires_zero_initial_flux": bool(spec.requires_zero_initial_flux),
            "max_hops_per_step": int(spec.max_hops_per_step),
            "include_sleeping_spirit_bucket": bool(spec.include_sleeping_spirit_bucket),
            "use_stellar_damping_floor": bool(spec.use_stellar_damping_floor),
            "xi_trigger_value": float(spec.xi_trigger_value),
            "entailed_claim_ids": list(spec.entailed_claim_ids),
            "precondition_collapse_bits": int(spec.precondition_collapse_bits),
        }
    if isinstance(spec, WaveguidePhysicsSpec):
        return {
            "law_id": spec.law_id,
            "description": spec.description,
            "law_family": spec.law_family,
            "lean_proof_tactics": spec.lean_proof_tactics,
            "lean_bridge_tactics": spec.lean_bridge_tactics,
            "preserve_alu_flags": bool(spec.preserve_alu_flags),
            "right_to_left_msb_first": bool(spec.right_to_left_msb_first),
            "require_distinct_period_quadrature": bool(spec.require_distinct_period_quadrature),
            "min_amplitude_threshold": float(spec.min_amplitude_threshold),
            "forbid_predicated_memory_stores": bool(spec.forbid_predicated_memory_stores),
            "require_dead_arm_flags": bool(spec.require_dead_arm_flags),
            "enforce_raw_war_waw_and_shard_disjointness": bool(
                spec.enforce_raw_war_waw_and_shard_disjointness
            ),
            "forbid_duplicate_clear_on_recv_channel": bool(
                spec.forbid_duplicate_clear_on_recv_channel
            ),
            "require_nonzero_route_mask": bool(spec.require_nonzero_route_mask),
            "use_reduced_mass_resonator_tuning": bool(spec.use_reduced_mass_resonator_tuning),
            "preserve_quadrature_pair_relocation": bool(spec.preserve_quadrature_pair_relocation),
            "enforce_subunity_pml_damping": bool(spec.enforce_subunity_pml_damping),
            "forbid_naive_any_generate_carry": bool(spec.forbid_naive_any_generate_carry),
            "preserve_cluster_spine_carry": bool(spec.preserve_cluster_spine_carry),
            "enforce_simd_subword_carry_kill": bool(spec.enforce_simd_subword_carry_kill),
            "forbid_nonassociative_geodesic_reduction": bool(
                spec.forbid_nonassociative_geodesic_reduction
            ),
            "require_unique_hcam_tag_match": bool(spec.require_unique_hcam_tag_match),
            "enforce_multihop_coherence_budget": bool(spec.enforce_multihop_coherence_budget),
            "require_strict_majority_quorum": bool(spec.require_strict_majority_quorum),
            "require_all_participant_rollback_snapshots": bool(
                spec.require_all_participant_rollback_snapshots
            ),
            "require_hierarchical_strict_quorum": bool(spec.require_hierarchical_strict_quorum),
            "enforce_alphabetical_s2pl_lock_order": bool(
                spec.enforce_alphabetical_s2pl_lock_order
            ),
            "require_transitive_compaction_remap": bool(
                spec.require_transitive_compaction_remap
            ),
            "enforce_cfl_wavefront_stability": bool(
                spec.enforce_cfl_wavefront_stability
            ),
            "require_balanced_remainder_tensor_sharding": bool(
                spec.require_balanced_remainder_tensor_sharding
            ),
            "forbid_consensus_and_exclusive_lock_bypass": bool(
                spec.forbid_consensus_and_exclusive_lock_bypass
            ),
            "require_sandbox_token_and_pdm_relocation_guard": bool(
                spec.require_sandbox_token_and_pdm_relocation_guard
            ),
            "enforce_cross_manifold_wait_for_acyclic_locks": bool(
                spec.enforce_cross_manifold_wait_for_acyclic_locks
            ),
            "require_two_tier_quorum_and_uniform_checkpoint_hash": bool(
                spec.require_two_tier_quorum_and_uniform_checkpoint_hash
            ),
            "require_manifest_level_verdict_alignment": bool(
                spec.require_manifest_level_verdict_alignment
            ),
            "require_candidate_phase_table_isolation": bool(
                spec.require_candidate_phase_table_isolation
            ),
            "require_lossless_bijective_reshape_and_quadrature_leases": bool(
                spec.require_lossless_bijective_reshape_and_quadrature_leases
            ),
            "require_tick_aligned_cadence_and_unanimous_sequencers": bool(
                spec.require_tick_aligned_cadence_and_unanimous_sequencers
            ),
            "require_multiaxis_feedback_and_passive_pml_bounds": bool(
                spec.require_multiaxis_feedback_and_passive_pml_bounds
            ),
            "require_acyclic_levelup_dag_and_scoped_sandbox_tokens": bool(
                spec.require_acyclic_levelup_dag_and_scoped_sandbox_tokens
            ),
            "require_brent_kung_prefix_and_prepared_atomic_2pc": bool(
                spec.require_brent_kung_prefix_and_prepared_atomic_2pc
            ),
            "require_total_state_hash_guard_and_fail_closed_oracle": bool(
                spec.require_total_state_hash_guard_and_fail_closed_oracle
            ),
            "require_scored_geodesic_routes_and_verified_rebalance_commit": bool(
                spec.require_scored_geodesic_routes_and_verified_rebalance_commit
            ),
            "require_nonempty_route_fault_matrices_and_7map_rollback": bool(
                spec.require_nonempty_route_fault_matrices_and_7map_rollback
            ),
            "require_edge_preserving_topology_guard_and_abort_monotonic_migration": bool(
                spec.require_edge_preserving_topology_guard_and_abort_monotonic_migration
            ),
            "require_none_safe_resonant_sync_and_disjoint_multicore_binding": bool(
                spec.require_none_safe_resonant_sync_and_disjoint_multicore_binding
            ),
            "require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback": bool(
                spec.require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback
            ),
            "require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze": bool(
                spec.require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze
            ),
            "require_default_deny_gateway_12inv_lockdown_and_payload_finalization": bool(
                spec.require_default_deny_gateway_12inv_lockdown_and_payload_finalization
            ),
            "xi_trigger_value": float(spec.xi_trigger_value),
            "entailed_claim_ids": list(spec.entailed_claim_ids),
            "precondition_collapse_bits": int(spec.precondition_collapse_bits),
        }
    return {
        "clone_id": spec.clone_id,
        "description": spec.description,
        "allowed_ops": list(spec.allowed_ops),
        "relation_arity": int(spec.relation_arity),
        "preserved_tuples": [[bool(v) for v in row] for row in spec.preserved_tuples],
        "lean_preservation_tactics": spec.lean_preservation_tactics,
        "lean_bridge_tactics": spec.lean_bridge_tactics,
        "functor_kind": spec.functor_kind,
        "xi_trigger_value": float(spec.xi_trigger_value),
        "entailed_claim_ids": list(spec.entailed_claim_ids),
        "precondition_collapse_bits": int(spec.precondition_collapse_bits),
    }


def _dict_to_rewrite_spec(d: Dict[str, Any]) -> EquationalRewriteSpec:
    return EquationalRewriteSpec(
        rule_id=str(d["rule_id"]),
        description=str(d.get("description", "")),
        lhs_pattern=str(d["lhs_pattern"]),
        rhs_pattern=str(d["rhs_pattern"]),
        lean_proof_tactics=str(d["lean_proof_tactics"]),
        claim_pattern=str(d.get("claim_pattern", "AST_GATE_SUPERCOMPILATION")),
        entailed_claim_ids=tuple(str(x) for x in d.get("entailed_claim_ids", [])),
    )


def _dict_to_clone_spec(d: Dict[str, Any]) -> GateCloneBarrierSpec:
    return GateCloneBarrierSpec(
        clone_id=str(d["clone_id"]),
        description=str(d.get("description", "")),
        allowed_ops=tuple(str(x) for x in d["allowed_ops"]),
        relation_arity=int(d["relation_arity"]),
        preserved_tuples=tuple(tuple(bool(v) for v in row) for row in d["preserved_tuples"]),
        lean_preservation_tactics=str(d["lean_preservation_tactics"]),
        lean_bridge_tactics=str(d["lean_bridge_tactics"]),
        functor_kind=d.get("functor_kind", "G_inv"),
        xi_trigger_value=float(d.get("xi_trigger_value", 2.5)),
        entailed_claim_ids=tuple(str(x) for x in d.get("entailed_claim_ids", [])),
        precondition_collapse_bits=int(d.get("precondition_collapse_bits", 36)),
    )


def _dict_to_continuous_spec(d: Dict[str, Any]) -> ContinuousPhysicsSpec:
    return ContinuousPhysicsSpec(
        law_id=str(d["law_id"]),
        description=str(d.get("description", "")),
        law_family=d["law_family"],
        lean_proof_tactics=str(d["lean_proof_tactics"]),
        lean_bridge_tactics=str(d.get("lean_bridge_tactics", "")),
        requires_zero_c_press=bool(d.get("requires_zero_c_press", True)),
        requires_zero_initial_flux=bool(d.get("requires_zero_initial_flux", True)),
        max_hops_per_step=int(d.get("max_hops_per_step", 1)),
        include_sleeping_spirit_bucket=bool(d.get("include_sleeping_spirit_bucket", True)),
        use_stellar_damping_floor=bool(d.get("use_stellar_damping_floor", True)),
        xi_trigger_value=float(d.get("xi_trigger_value", 2.5)),
        entailed_claim_ids=tuple(str(x) for x in d.get("entailed_claim_ids", [])),
        precondition_collapse_bits=int(d.get("precondition_collapse_bits", 38)),
    )


def _dict_to_waveguide_spec(d: Dict[str, Any]) -> WaveguidePhysicsSpec:
    return WaveguidePhysicsSpec(
        law_id=str(d["law_id"]),
        description=str(d.get("description", "")),
        law_family=d["law_family"],
        lean_proof_tactics=str(d["lean_proof_tactics"]),
        lean_bridge_tactics=str(d.get("lean_bridge_tactics", "")),
        preserve_alu_flags=bool(d.get("preserve_alu_flags", True)),
        right_to_left_msb_first=bool(d.get("right_to_left_msb_first", True)),
        require_distinct_period_quadrature=bool(d.get("require_distinct_period_quadrature", True)),
        min_amplitude_threshold=float(d.get("min_amplitude_threshold", 0.5)),
        forbid_predicated_memory_stores=bool(d.get("forbid_predicated_memory_stores", True)),
        require_dead_arm_flags=bool(d.get("require_dead_arm_flags", True)),
        enforce_raw_war_waw_and_shard_disjointness=bool(
            d.get("enforce_raw_war_waw_and_shard_disjointness", True)
        ),
        forbid_duplicate_clear_on_recv_channel=bool(
            d.get("forbid_duplicate_clear_on_recv_channel", True)
        ),
        require_nonzero_route_mask=bool(d.get("require_nonzero_route_mask", True)),
        use_reduced_mass_resonator_tuning=bool(d.get("use_reduced_mass_resonator_tuning", True)),
        preserve_quadrature_pair_relocation=bool(
            d.get("preserve_quadrature_pair_relocation", True)
        ),
        enforce_subunity_pml_damping=bool(d.get("enforce_subunity_pml_damping", True)),
        forbid_naive_any_generate_carry=bool(d.get("forbid_naive_any_generate_carry", True)),
        preserve_cluster_spine_carry=bool(d.get("preserve_cluster_spine_carry", True)),
        enforce_simd_subword_carry_kill=bool(d.get("enforce_simd_subword_carry_kill", True)),
        forbid_nonassociative_geodesic_reduction=bool(
            d.get("forbid_nonassociative_geodesic_reduction", True)
        ),
        require_unique_hcam_tag_match=bool(d.get("require_unique_hcam_tag_match", True)),
        enforce_multihop_coherence_budget=bool(d.get("enforce_multihop_coherence_budget", True)),
        require_strict_majority_quorum=bool(d.get("require_strict_majority_quorum", True)),
        require_all_participant_rollback_snapshots=bool(
            d.get("require_all_participant_rollback_snapshots", True)
        ),
        require_hierarchical_strict_quorum=bool(
            d.get("require_hierarchical_strict_quorum", True)
        ),
        enforce_alphabetical_s2pl_lock_order=bool(
            d.get("enforce_alphabetical_s2pl_lock_order", True)
        ),
        require_transitive_compaction_remap=bool(
            d.get("require_transitive_compaction_remap", True)
        ),
        enforce_cfl_wavefront_stability=bool(
            d.get("enforce_cfl_wavefront_stability", True)
        ),
        require_balanced_remainder_tensor_sharding=bool(
            d.get("require_balanced_remainder_tensor_sharding", True)
        ),
        forbid_consensus_and_exclusive_lock_bypass=bool(
            d.get("forbid_consensus_and_exclusive_lock_bypass", True)
        ),
        require_sandbox_token_and_pdm_relocation_guard=bool(
            d.get("require_sandbox_token_and_pdm_relocation_guard", True)
        ),
        enforce_cross_manifold_wait_for_acyclic_locks=bool(
            d.get("enforce_cross_manifold_wait_for_acyclic_locks", True)
        ),
        require_two_tier_quorum_and_uniform_checkpoint_hash=bool(
            d.get("require_two_tier_quorum_and_uniform_checkpoint_hash", True)
        ),
        require_manifest_level_verdict_alignment=bool(
            d.get("require_manifest_level_verdict_alignment", True)
        ),
        require_candidate_phase_table_isolation=bool(
            d.get("require_candidate_phase_table_isolation", True)
        ),
        require_lossless_bijective_reshape_and_quadrature_leases=bool(
            d.get("require_lossless_bijective_reshape_and_quadrature_leases", True)
        ),
        require_tick_aligned_cadence_and_unanimous_sequencers=bool(
            d.get("require_tick_aligned_cadence_and_unanimous_sequencers", True)
        ),
        require_multiaxis_feedback_and_passive_pml_bounds=bool(
            d.get("require_multiaxis_feedback_and_passive_pml_bounds", True)
        ),
        require_acyclic_levelup_dag_and_scoped_sandbox_tokens=bool(
            d.get("require_acyclic_levelup_dag_and_scoped_sandbox_tokens", True)
        ),
        require_brent_kung_prefix_and_prepared_atomic_2pc=bool(
            d.get("require_brent_kung_prefix_and_prepared_atomic_2pc", True)
        ),
        require_total_state_hash_guard_and_fail_closed_oracle=bool(
            d.get("require_total_state_hash_guard_and_fail_closed_oracle", True)
        ),
        require_scored_geodesic_routes_and_verified_rebalance_commit=bool(
            d.get("require_scored_geodesic_routes_and_verified_rebalance_commit", True)
        ),
        require_nonempty_route_fault_matrices_and_7map_rollback=bool(
            d.get("require_nonempty_route_fault_matrices_and_7map_rollback", True)
        ),
        require_edge_preserving_topology_guard_and_abort_monotonic_migration=bool(
            d.get("require_edge_preserving_topology_guard_and_abort_monotonic_migration", True)
        ),
        require_none_safe_resonant_sync_and_disjoint_multicore_binding=bool(
            d.get("require_none_safe_resonant_sync_and_disjoint_multicore_binding", True)
        ),
        require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback=bool(
            d.get("require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback", True)
        ),
        require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze=bool(
            d.get("require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze", True)
        ),
        require_default_deny_gateway_12inv_lockdown_and_payload_finalization=bool(
            d.get("require_default_deny_gateway_12inv_lockdown_and_payload_finalization", True)
        ),
        xi_trigger_value=float(d.get("xi_trigger_value", 2.5)),
        entailed_claim_ids=tuple(str(x) for x in d.get("entailed_claim_ids", [])),
        precondition_collapse_bits=int(d.get("precondition_collapse_bits", 40)),
    )


@dataclass
class HydrationReport:
    loaded_count: int = 0
    rejected_count: int = 0
    loaded_pass_ids: List[str] = field(default_factory=list)
    loaded_lhs_patterns: List[str] = field(default_factory=list)
    loaded_continuous_families: List[str] = field(default_factory=list)
    loaded_waveguide_families: List[str] = field(default_factory=list)
    rejected_entries: List[Dict[str, str]] = field(default_factory=list)


class AMBPersistentTheoremStore:
    """
    Manages JSON persistence and `K_0`-gated cold-boot hydration of promoted AMB theorems.
    """

    def __init__(self, ledger_path: Optional[Path] = None) -> None:
        self.ledger_path: Path = Path(ledger_path) if ledger_path is not None else DEFAULT_THEOREM_LEDGER_PATH

    def load_raw(self) -> Dict[str, Any]:
        if not self.ledger_path.exists():
            return {"version": "amb_store_v1", "updated_at": None, "entries": []}
        try:
            data = json.loads(self.ledger_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("entries"), list):
                return data
        except (OSError, json.JSONDecodeError):
            pass
        return {"version": "amb_store_v1", "updated_at": None, "entries": []}

    def list_entries(self) -> List[Dict[str, Any]]:
        return list(self.load_raw().get("entries", []))

    def record_promoted_discovery(
        self,
        spec: Union[
            EquationalRewriteSpec,
            GateCloneBarrierSpec,
            ContinuousPhysicsSpec,
            WaveguidePhysicsSpec,
        ],
        capsule_id: str,
        pass_id: str,
        transform_sha256: str,
        kernel_receipt: KernelVerificationReceipt,
        utility_receipt: Optional[AutopoieticUtilityReceipt],
        models_used: Sequence[str] = (),
        repair_rounds: int = 1,
        source_session_id: str = "manual",
    ) -> bool:
        """
        Appends a newly promoted theorem to the persistent ledger (deduplicating by
        `transform_sha256` / `pass_id`). Refuses to persist any unapproved `K_0` receipt!
        """
        if not kernel_receipt.approved:
            raise ValueError(f"Refusing to persist unapproved K_0 capsule '{capsule_id}'.")
        if utility_receipt is not None and not utility_receipt.promoted:
            raise ValueError(f"Refusing to persist unpromoted utility capsule '{capsule_id}'.")

        data = self.load_raw()
        entries: List[Dict[str, Any]] = data.setdefault("entries", [])
        if any(
            e.get("transform_sha256") == transform_sha256 or e.get("pass_id") == pass_id
            for e in entries
        ):
            return False

        if isinstance(spec, EquationalRewriteSpec):
            kind = "equational_rewrite"
        elif isinstance(spec, ContinuousPhysicsSpec):
            kind = "continuous_physics"
        elif isinstance(spec, WaveguidePhysicsSpec):
            kind = "waveguide_pcc"
        else:
            kind = "gate_clone_barrier"
        spec_dict = _spec_to_dict(spec)
        integrity = _compute_entry_integrity_hash(
            kind=kind,
            spec_dict=spec_dict,
            theorem_full_name=kernel_receipt.theorem_full_name,
            pass_id=pass_id,
            transform_sha256=transform_sha256,
        )

        entry = {
            "capsule_id": capsule_id,
            "kind": kind,
            "pass_id": pass_id,
            "theorem_full_name": kernel_receipt.theorem_full_name,
            "transform_sha256": transform_sha256,
            "entry_integrity_sha256": integrity,
            "discovered_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_session_id": source_session_id,
            "models_used": list(models_used),
            "repair_rounds": int(repair_rounds),
            "spec": spec_dict,
            "kernel_receipt": {
                "lean_version": kernel_receipt.lean_version,
                "axioms_used": list(kernel_receipt.axioms_used),
                "approved": kernel_receipt.approved,
            },
            "utility_receipt": asdict(utility_receipt) if utility_receipt is not None else None,
        }
        entries.append(entry)
        data["updated_at"] = datetime.now(timezone.utc).isoformat()

        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self.ledger_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return True

    def hydrate_into_registry(
        self,
        kernel_ranger: LeanKernelRanger,
        registry: AMBRealizerRegistry,
        verify_with_lean_kernel: bool = True,
    ) -> HydrationReport:
        """
        Loads persisted theorems into `registry` after validating integrity hashes,
        Lakatosian pre-conditions, TCB dual-compilation `transform_sha256` bindings,
        and (by default) live `Lean 4.36.0` kernel re-verification!
        """
        report = HydrationReport()
        already_admitted_passes = (
            {pid for pid, _, _ in registry.admitted_ast_rewrites}
            | {pid for pid, _, _ in registry.admitted_barrier_passes}
        )

        for entry in self.list_entries():
            cid = str(entry.get("capsule_id", "unknown"))
            kind = str(entry.get("kind", ""))
            spec_dict = entry.get("spec")
            stored_thm = str(entry.get("theorem_full_name", ""))
            stored_pid = str(entry.get("pass_id", ""))
            stored_sha = str(entry.get("transform_sha256", ""))
            stored_integrity = str(entry.get("entry_integrity_sha256", ""))

            if not isinstance(spec_dict, dict):
                report.rejected_count += 1
                report.rejected_entries.append({"capsule_id": cid, "reason": "MALFORMED_SPEC_DICT"})
                continue

            if stored_pid in already_admitted_passes:
                continue

            expected_integrity = _compute_entry_integrity_hash(
                kind=kind,
                spec_dict=spec_dict,
                theorem_full_name=stored_thm,
                pass_id=stored_pid,
                transform_sha256=stored_sha,
            )
            if stored_integrity != expected_integrity:
                report.rejected_count += 1
                report.rejected_entries.append({"capsule_id": cid, "reason": "ENTRY_INTEGRITY_HASH_MISMATCH"})
                continue

            try:
                if kind == "equational_rewrite":
                    rw_spec = _dict_to_rewrite_spec(spec_dict)
                    if lakatos_check_equational_rewrite(rw_spec) is not None:
                        raise ValueError("LAKATOS_FALSIFIED_ON_HYDRATION")
                    cap, rw_pass = compile_equational_rewrite(rw_spec)
                    if rw_pass.pass_id != stored_pid or rw_pass.transform_sha256 != stored_sha:
                        raise ValueError("TCB_TRANSFORM_SHA256_MISMATCH")
                    if cap.lean_theorem_full_name != stored_thm:
                        raise ValueError("TCB_THEOREM_NAME_MISMATCH")

                    kernel_ranger.register_theorem_binding(
                        cap.lean_theorem_full_name, rw_pass.pass_id, rw_pass.transform_sha256
                    )
                    if verify_with_lean_kernel:
                        k_rec, _ = kernel_ranger.verify_capsule(cap, mission_id="AMB_STORE_HYDRATION")
                        if not k_rec.approved:
                            kernel_ranger.registered_transform_hashes.pop(cap.lean_theorem_full_name, None)
                            raise ValueError(f"LEAN_K0_REJECTED:{k_rec.rejection_reason}")

                    registry.compile_and_admit(cap, dynamic_ast_rewrite=rw_pass.rewrite_fn)
                    already_admitted_passes.add(rw_pass.pass_id)
                    report.loaded_count += 1
                    report.loaded_pass_ids.append(rw_pass.pass_id)
                    report.loaded_lhs_patterns.append(rw_spec.lhs_pattern)

                elif kind == "gate_clone_barrier":
                    cl_spec = _dict_to_clone_spec(spec_dict)
                    if lakatos_check_gate_clone_barrier(cl_spec) is not None:
                        raise ValueError("LAKATOS_FALSIFIED_ON_HYDRATION")
                    g_cap, cl_pass = compile_gate_clone_barrier(cl_spec)
                    if cl_pass.pass_id != stored_pid or cl_pass.transform_sha256 != stored_sha:
                        raise ValueError("TCB_TRANSFORM_SHA256_MISMATCH")
                    if g_cap.lean_bridge_theorem_name != stored_thm:
                        raise ValueError("TCB_THEOREM_NAME_MISMATCH")

                    kernel_ranger.register_theorem_binding(
                        g_cap.lean_bridge_theorem_name, cl_pass.pass_id, cl_pass.transform_sha256
                    )
                    if verify_with_lean_kernel:
                        k_rec, _ = kernel_ranger.verify_capsule(g_cap, mission_id="AMB_STORE_HYDRATION")
                        if not k_rec.approved:
                            kernel_ranger.registered_transform_hashes.pop(g_cap.lean_bridge_theorem_name, None)
                            raise ValueError(f"LEAN_K0_REJECTED:{k_rec.rejection_reason}")

                    registry.compile_and_admit(g_cap, dynamic_barrier_fn=cl_pass.barrier_fn)
                    already_admitted_passes.add(cl_pass.pass_id)
                    report.loaded_count += 1
                    report.loaded_pass_ids.append(cl_pass.pass_id)
                elif kind in ("continuous_physics", "waveguide_pcc"):
                    # Continuous & Waveguide PCC passes hydrate via their domain registries; skip cleanly here
                    continue
                else:
                    raise ValueError(f"UNKNOWN_ENTRY_KIND:{kind}")
            except Exception as exc:
                report.rejected_count += 1
                report.rejected_entries.append({"capsule_id": cid, "reason": str(exc)})

        return report

    def hydrate_continuous_passes(
        self,
        kernel_ranger: LeanKernelRanger,
        existing_pass_ids: Sequence[str] = (),
        verify_with_lean_kernel: bool = True,
    ) -> Tuple[List[Tuple[Any, CompiledContinuousPhysicsPass]], HydrationReport]:
        """
        Hydrates persisted `kind == "continuous_physics"` entries with full SHA-256
        integrity checking, live `SOLEngine` Lakatos re-validation, and `Lean 4.36.0` K_0 check.
        """
        from .contracts import GenesisConjectureCapsule

        report = HydrationReport()
        admitted_set = set(existing_pass_ids)
        loaded_pairs: List[Tuple[Any, CompiledContinuousPhysicsPass]] = []

        for entry in self.list_entries():
            if entry.get("kind") != "continuous_physics":
                continue
            cid = str(entry.get("capsule_id", "unknown"))
            spec_dict = entry.get("spec")
            stored_thm = str(entry.get("theorem_full_name", ""))
            stored_pid = str(entry.get("pass_id", ""))
            stored_sha = str(entry.get("transform_sha256", ""))
            stored_integrity = str(entry.get("entry_integrity_sha256", ""))

            if not isinstance(spec_dict, dict):
                report.rejected_count += 1
                report.rejected_entries.append({"capsule_id": cid, "reason": "MALFORMED_SPEC_DICT"})
                continue
            if stored_pid in admitted_set:
                continue

            expected_integrity = _compute_entry_integrity_hash(
                kind="continuous_physics",
                spec_dict=spec_dict,
                theorem_full_name=stored_thm,
                pass_id=stored_pid,
                transform_sha256=stored_sha,
            )
            if stored_integrity != expected_integrity:
                report.rejected_count += 1
                report.rejected_entries.append({"capsule_id": cid, "reason": "ENTRY_INTEGRITY_HASH_MISMATCH"})
                continue

            try:
                c_spec = _dict_to_continuous_spec(spec_dict)
                if lakatos_check_continuous_physics(c_spec) is not None:
                    raise ValueError("LAKATOS_FALSIFIED_ON_HYDRATION")
                cap, c_pass = compile_continuous_physics_spec(c_spec)
                thm_name = (
                    cap.lean_bridge_theorem_name
                    if isinstance(cap, GenesisConjectureCapsule)
                    else cap.lean_theorem_full_name
                )
                if c_pass.pass_id != stored_pid or c_pass.transform_sha256 != stored_sha:
                    raise ValueError("TCB_TRANSFORM_SHA256_MISMATCH")
                if thm_name != stored_thm:
                    raise ValueError("TCB_THEOREM_NAME_MISMATCH")

                kernel_ranger.register_theorem_binding(thm_name, c_pass.pass_id, c_pass.transform_sha256)
                if verify_with_lean_kernel:
                    k_rec, _ = kernel_ranger.verify_capsule(cap, mission_id="AMB_CONT_STORE_HYDRATION")
                    if not k_rec.approved:
                        kernel_ranger.registered_transform_hashes.pop(thm_name, None)
                        raise ValueError(f"LEAN_K0_REJECTED:{k_rec.rejection_reason}")

                loaded_pairs.append((cap, c_pass))
                admitted_set.add(c_pass.pass_id)
                report.loaded_count += 1
                report.loaded_pass_ids.append(c_pass.pass_id)
                report.loaded_continuous_families.append(c_spec.law_family)
            except Exception as exc:
                report.rejected_count += 1
                report.rejected_entries.append({"capsule_id": cid, "reason": str(exc)})

        return loaded_pairs, report

    def hydrate_waveguide_passes(
        self,
        kernel_ranger: LeanKernelRanger,
        existing_pass_ids: Sequence[str] = (),
        verify_with_lean_kernel: bool = True,
    ) -> Tuple[List[Tuple[Any, CompiledWaveguidePass, Dict[str, Any]]], HydrationReport]:
        """
        Hydrates persisted `kind == "waveguide_pcc"` entries with full SHA-256 integrity
        checking, live Wideword/PrefixCarry/PDM Lakatos re-validation, and `Lean 4.36.0` K_0 check.
        Returns `(list of (capsule, compiled_pass, raw_entry_meta), HydrationReport)`.
        """
        from .contracts import GenesisConjectureCapsule

        report = HydrationReport()
        admitted_set = set(existing_pass_ids)
        loaded_triples: List[Tuple[Any, CompiledWaveguidePass, Dict[str, Any]]] = []

        for entry in self.list_entries():
            if entry.get("kind") != "waveguide_pcc":
                continue
            cid = str(entry.get("capsule_id", "unknown"))
            spec_dict = entry.get("spec")
            stored_thm = str(entry.get("theorem_full_name", ""))
            stored_pid = str(entry.get("pass_id", ""))
            stored_sha = str(entry.get("transform_sha256", ""))
            stored_integrity = str(entry.get("entry_integrity_sha256", ""))

            if not isinstance(spec_dict, dict):
                report.rejected_count += 1
                report.rejected_entries.append({"capsule_id": cid, "reason": "MALFORMED_SPEC_DICT"})
                continue
            if stored_pid in admitted_set:
                continue

            expected_integrity = _compute_entry_integrity_hash(
                kind="waveguide_pcc",
                spec_dict=spec_dict,
                theorem_full_name=stored_thm,
                pass_id=stored_pid,
                transform_sha256=stored_sha,
            )
            if stored_integrity != expected_integrity:
                report.rejected_count += 1
                report.rejected_entries.append({"capsule_id": cid, "reason": "ENTRY_INTEGRITY_HASH_MISMATCH"})
                continue

            try:
                w_spec = _dict_to_waveguide_spec(spec_dict)
                if lakatos_check_waveguide_physics(w_spec) is not None:
                    raise ValueError("LAKATOS_FALSIFIED_ON_HYDRATION")
                cap, w_pass = compile_waveguide_physics_spec(w_spec)
                thm_name = (
                    cap.lean_bridge_theorem_name
                    if isinstance(cap, GenesisConjectureCapsule)
                    else cap.lean_theorem_full_name
                )
                if w_pass.pass_id != stored_pid or w_pass.transform_sha256 != stored_sha:
                    raise ValueError("TCB_TRANSFORM_SHA256_MISMATCH")
                if thm_name != stored_thm:
                    raise ValueError("TCB_THEOREM_NAME_MISMATCH")

                kernel_ranger.register_theorem_binding(thm_name, w_pass.pass_id, w_pass.transform_sha256)
                if verify_with_lean_kernel:
                    k_rec, _ = kernel_ranger.verify_capsule(cap, mission_id="AMB_WG_STORE_HYDRATION")
                    if not k_rec.approved:
                        kernel_ranger.registered_transform_hashes.pop(thm_name, None)
                        raise ValueError(f"LEAN_K0_REJECTED:{k_rec.rejection_reason}")

                loaded_triples.append((cap, w_pass, entry))
                admitted_set.add(w_pass.pass_id)
                report.loaded_count += 1
                report.loaded_pass_ids.append(w_pass.pass_id)
                report.loaded_waveguide_families.append(w_spec.law_family)
            except Exception as exc:
                report.rejected_count += 1
                report.rejected_entries.append({"capsule_id": cid, "reason": str(exc)})

        return loaded_triples, report
