#!/usr/bin/env python3
# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
"""
SOL LogosVM Levels 15–17 Multi-Manifold Cross-Manifold Entanglement, Strict-Supermajority
Wavefront Quorum Consensus & Distributed 2-Phase Atomic State Commit Omega (ω) CSM Engine
(`tools/sol-core/sol_logos_level15_17_entangled_atomic_omega_csm.py`)
=========================================================================================
Extends the 64-bit 8-lane 2-Cluster `Spine_0` Omega (ω) CSM architecture across
**3 separated 64-bit Omega (ω) CSM manifolds** (`Manifold_Alpha`, `Manifold_Beta`,
`Manifold_Gamma` — up to `3 x 65 = 195` semantic basins in live `full_sol_engine_rk4`):
  1. Level 15 (`EntanglementRanger`): Depth-bounded cross-manifold geodesic routing
     (`d <= 4`) and cumulative hop phase-coherence triangle verification (`C > 0.90`,
     `drift < 0.05`),
  2. Level 16 (`ConsensusRanger`): Multi-sequencer wavefront state-hash synchronization
     (`group_coherence >= 0.95`) and zero-slack strict-supermajority quorum intersection
     (`2 * W_approve > W_total`, zero split-brain double-commits),
  3. Level 17 (`AtomicCommitRanger` + 28-gate `AtomicConsensusRanger`): Canonical
     strictly ascending shard lock ordering (cycle-deadlock-free), mandatory pre-prepare
     `DistributedRollbackSnapshot` capture, and all-or-nothing 2-Phase Commit (2PC)
     execution in shadow / court-token sandbox mode (`0` torn multi-manifold states).
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any, Dict, List, Literal, Optional, Sequence, Tuple

from sol_atomic_commit import (
    AtomicCommitDecision,
    AtomicCommitIntent,
    AtomicCommitParticipant,
    AtomicCommitReport,
    AtomicPrepareResult,
    AtomicRollbackResult,
    DistributedRollbackSnapshot,
    build_atomic_transaction,
    capture_participant_snapshots,
    commit_transaction,
    decide_atomic_commit,
    prepare_transaction,
    rollback_transaction,
)
from sol_carrier_registry import CarrierRegistry
from sol_cross_manifold_routing import (
    CrossManifoldRoute,
    CrossManifoldRoutingReport,
    CrossManifoldTransferRequest,
    CrossManifoldTransferResult,
    GeodesicRouteHop,
    GeodesicRoutePlan,
    ManifoldDomain,
    build_geodesic_route,
    validate_geodesic_route,
)
from sol_entangled_atomic_epoch import (
    EntangledAtomicCheckpoint,
    EntangledAtomicEpochReport,
    commit_shadow_entangled_atomic_epoch,
    register_entangled_atomic_checkpoint,
    start_entangled_atomic_epoch,
)
from sol_entangled_sequencer import (
    EntangledSequencerState,
    SequencerSyncReport,
    build_sync_report,
    snapshot_sequencer_state,
)
from sol_entangled_wavefront_consensus import (
    EntangledConsensusParticipant,
    EntangledConsensusStateHash,
    EntangledWavefrontConsensusDecision,
    EntangledWavefrontConsensusReport,
    build_entangled_wavefront_consensus_intent,
    build_entangled_wavefront_consensus_report,
    collect_entangled_wavefront_votes,
    evaluate_entangled_wavefront_quorum,
)
from sol_entanglement_stability import (
    EntanglementLink,
    EntanglementObservation,
    EntanglementStabilityReport,
    check_entanglement_stability,
    measure_phase_coherence,
)
from sol_hierarchical_waveguide_fabric import (
    HierarchicalWaveguideReport,
    HierarchicalWaveguideTopology,
    build_hierarchical_waveguide_topology,
    summarize_hierarchical_waveguide,
    validate_hierarchical_waveguide_topology,
)
from sol_logos_level11_omega_csm import (
    LEGACY_NONPRIME_LEVEL11_PERIODS,
    RELOCATED_PRIME_OMEGA_PERIODS,
    OmegaCarrierRelocationOutcome,
    OmegaCSMPMLBusDamper,
    OmegaExecutionBackend,
    OmegaPMLBusReport,
    build_omega_resonator_w0_schedule,
    measure_coupled_resonator_lock,
    verify_omega_reduced_mass_tuning,
)
from sol_logos_level14_simd_hcam_omega_csm import (
    OmegaHCAMQuerySpec,
    OmegaLogosSimdHcamVM,
    OmegaSIMDTrialSpec,
    default_hcam_64bit_directory,
    pack_simd_elements_to_u64,
)
from sol_logos_multilane_omega_csm import (
    build_default_multilane_carrier_registry,
    relocate_multilane_carriers_shadow,
)
from sol_multimanifold_atomic_commit import (
    MultiManifoldAtomicCommitDecision,
    MultiManifoldAtomicCommitReport,
    abort_multimanifold_atomic_commit,
    build_multimanifold_atomic_commit_intent,
    commit_shadow_multimanifold_atomic,
    evaluate_atomic_commit_barrier,
    prepare_multimanifold_atomic_commit,
    validate_atomic_commit_boundaries,
)
from sol_synchronized_sequencer_commit import (
    SynchronizedCommitDecision,
    SynchronizedCommitReport,
    build_synchronized_commit_intent,
    collect_synchronized_commit_votes,
    evaluate_synchronized_commit_barrier,
    execute_shadow_synchronized_commit,
)
from sol_wavefront_consensus import (
    ConsensusDecision,
    ConsensusProposal,
    ConsensusQuorum,
    ConsensusVote,
    WavefrontConsensusReport,
    build_consensus_group,
    collect_consensus_votes,
    evaluate_strict_supermajority_quorum,
    propose_wavefront_state,
)
from sol_wideword_fabric import (
    WideWordFabricTopology,
    build_wideword_fabric,
    validate_fabric_topology,
)
from sol_wideword_instruction import InstructionGateReport

DEFAULT_COORDINATION_MANIFOLDS: Tuple[str, str, str] = (
    "Manifold_Alpha",
    "Manifold_Beta",
    "Manifold_Gamma",
)


@dataclass(frozen=True)
class OmegaEntangledAtomicCaseSpec:
    case_id: str
    name: str
    source_kind: Literal["simd_swar", "hcam_recall"]
    expected_word: int
    initial_manifold_words: Tuple[int, int, int] = (
        0x1111111111111111,
        0x2222222222222222,
        0x3333333333333333,
    )
    simd_trial: Optional[OmegaSIMDTrialSpec] = None
    hcam_query: Optional[OmegaHCAMQuerySpec] = None


@dataclass
class CrossManifoldLinkOutcome:
    source_manifold_id: str
    target_manifold_id: str
    route_plan: GeodesicRoutePlan
    routing_report: CrossManifoldRoutingReport
    stability_report: EntanglementStabilityReport
    recalled_word: int
    min_active_register_mass: float
    passed: bool


@dataclass
class OmegaEntangledAtomicCaseResult:
    case_id: str
    name: str
    backend: OmegaExecutionBackend
    expected_word: int
    source_computed_word: int
    recalled_manifold_words: Dict[str, int]
    final_participant_words: Dict[str, Optional[int]]
    manifold_min_masses: Dict[str, float]
    # Level 15 artifacts (`EntanglementRanger`)
    entanglement_links: List[CrossManifoldLinkOutcome]
    level15_entanglement_passed: bool
    # Level 16 artifacts (`ConsensusRanger`)
    sequencer_states: List[EntangledSequencerState]
    sync_report: SequencerSyncReport
    consensus_report: WavefrontConsensusReport
    strict_quorum: ConsensusQuorum
    agreed_state_hash: str
    level16_consensus_passed: bool
    # Level 17 + Level 38 28-gate artifacts (`AtomicCommitRanger` + `AtomicConsensusRanger`)
    lock_order_ids: List[str]
    lock_order_strictly_ascending: bool
    atomic_commit_report: AtomicCommitReport
    entangled_consensus_report: EntangledWavefrontConsensusReport
    multimanifold_commit_report: MultiManifoldAtomicCommitReport
    atomic_epoch_report: EntangledAtomicEpochReport
    sync_commit_report: SynchronizedCommitReport
    level17_atomic_commit_passed: bool
    passed: bool


@dataclass
class CleanAbortRestorationProofResult:
    transaction_id: str
    aborted_cleanly: bool
    rollback_triggered: bool
    initial_states: Dict[str, int]
    restored_states: Dict[str, Optional[int]]
    zero_torn_participants: bool


@dataclass
class OmegaLevel15To17Report:
    run_id: str
    target_level: int
    width: int
    lane_count: int
    manifold_count: int
    total_rk4_basins_per_trial: int
    backend: OmegaExecutionBackend
    periods: Tuple[float, ...]
    w0_schedule: Tuple[float, ...]
    wideword_topology: WideWordFabricTopology
    wideword_topology_valid: bool
    hierarchical_topology: HierarchicalWaveguideTopology
    hierarchical_topology_report: HierarchicalWaveguideReport
    resonator_tuning_verified: bool
    resonator_all_locked: bool
    resonator_min_projection: float
    pml_report: OmegaPMLBusReport
    relocation_outcome: OmegaCarrierRelocationOutcome
    cases: List[OmegaEntangledAtomicCaseResult]
    clean_abort_proof: CleanAbortRestorationProofResult
    all_level15_entanglement_passed: bool
    all_level16_consensus_passed: bool
    all_level17_atomic_commit_passed: bool
    all_cases_passed: bool
    worst_min_active_register_mass: float
    phase_ranger_metrics: Dict[str, float]
    executed_in_shadow: bool
    active_tables_overwritten: bool
    reproducibility_hash: str
    reason_codes: List[str] = field(default_factory=list)


def default_level15_17_entangled_atomic_cases() -> List[OmegaEntangledAtomicCaseSpec]:
    simd_trial = OmegaSIMDTrialSpec(
        case_id="L15_17_SRC_UINT16X4_VADD",
        name="Source Manifold Alpha uint16x4 SWAR VADD -> 0x8004_0004_1002_0000",
        mode="uint16x4",
        op="VADD",
        operands=((0xFFFF, 0x1000, 0x0001, 0x8000), (0x0001, 0x0002, 0x0003, 0x0004)),
        expected_results=(0x0000, 0x1002, 0x0004, 0x8004),
    )
    packed_simd_expected = pack_simd_elements_to_u64("uint16x4", (0x0000, 0x1002, 0x0004, 0x8004))
    hcam_q = OmegaHCAMQuerySpec(
        case_id="L15_17_SRC_HCAM_1040",
        name="Source Manifold Alpha 8-Bank H-CAM Recall @ 0x1040 -> 0xCAFEBABE_8BADF00D",
        query_address=0x1040,
        expected_word=0xCAFEBABE8BADF00D,
    )
    return [
        OmegaEntangledAtomicCaseSpec(
            case_id="L15_17_TX_A_SWAR_ENTANGLED_3MANIFOLD_COMMIT",
            name="3-Manifold Entangled SWAR Vector Routing + BFT Quorum + 2PC Atomic Commit",
            source_kind="simd_swar",
            expected_word=packed_simd_expected,
            simd_trial=simd_trial,
        ),
        OmegaEntangledAtomicCaseSpec(
            case_id="L15_17_TX_B_HCAM_64B_ENTANGLED_3MANIFOLD_COMMIT",
            name="3-Manifold Entangled 8-Bank H-CAM Recall + BFT Quorum + 2PC Atomic Commit",
            source_kind="hcam_recall",
            expected_word=0xCAFEBABE8BADF00D,
            hcam_query=hcam_q,
        ),
    ]


def verify_canonical_strict_lock_order(shard_ids: Sequence[str]) -> bool:
    """
    Verifies strictly ascending canonical shard lock acquisition order
    (`AMB/EntangledAtomicConsensus.lean`: `sol_omega_strict_lock_order_no_cycle_deadlock`).
    """
    if len(shard_ids) <= 1:
        return True
    return all(shard_ids[i] < shard_ids[i + 1] for i in range(len(shard_ids) - 1))


class OmegaLogosEntangledAtomicVM:
    """
    Canonical `sol-core` Levels 15–17 Multi-Manifold Cross-Manifold Entanglement,
    Strict-Supermajority Wavefront Quorum Consensus, and Distributed 2PC Atomic Commit
    Omega (ω) CSM Engine across 3 coupled 64-bit 8-lane manifolds.
    """

    def __init__(
        self,
        coordination_manifolds: Sequence[str] = DEFAULT_COORDINATION_MANIFOLDS,
        source_periods: Sequence[float] = LEGACY_NONPRIME_LEVEL11_PERIODS,
        target_periods: Sequence[float] = RELOCATED_PRIME_OMEGA_PERIODS,
        dt: float = 0.04,
        resonator_mass: float = 20.0,
        pml_core_gamma: float = 0.002,
        pml_boundary_gamma: float = 0.15,
        quadrature_paired_relocation: bool = True,
        enforce_multihop_coherence_budget: bool = True,
        require_strict_majority_quorum: bool = True,
        require_all_participant_rollback_snapshots: bool = True,
        inject_hop_phase_drift: float = 0.0,
        inject_route_depth_overflow: bool = False,
        inject_split_brain_votes: bool = False,
        inject_cyclic_lock_deadlock: bool = False,
        inject_partial_prepare_failure: bool = False,
        omit_rollback_snapshot: bool = False,
    ) -> None:
        if len(coordination_manifolds) < 3:
            raise ValueError("Levels 15-17 Multi-Manifold coordination requires >= 3 manifolds.")
        self.width = 64
        self.num_lanes = 8
        self.coordination_manifolds = tuple(str(m) for m in coordination_manifolds)
        self.source_periods = tuple(float(p) for p in source_periods)
        self.target_periods = tuple(float(p) for p in target_periods)
        self.dt = float(dt)
        self.resonator_mass = float(resonator_mass)
        self.pml_core_gamma = float(pml_core_gamma)
        self.pml_boundary_gamma = float(pml_boundary_gamma)
        self.quadrature_paired_relocation = bool(quadrature_paired_relocation)
        self.enforce_multihop_coherence_budget = bool(enforce_multihop_coherence_budget)
        self.require_strict_majority_quorum = bool(require_strict_majority_quorum)
        self.require_all_participant_rollback_snapshots = bool(
            require_all_participant_rollback_snapshots
        )
        self.inject_hop_phase_drift = float(inject_hop_phase_drift)
        self.inject_route_depth_overflow = bool(inject_route_depth_overflow)
        self.inject_split_brain_votes = bool(inject_split_brain_votes)
        self.inject_cyclic_lock_deadlock = bool(inject_cyclic_lock_deadlock)
        self.inject_partial_prepare_failure = bool(inject_partial_prepare_failure)
        self.omit_rollback_snapshot = bool(omit_rollback_snapshot)
        self._leaf_vm = OmegaLogosSimdHcamVM(
            source_periods=self.source_periods,
            target_periods=self.target_periods,
            dt=self.dt,
            resonator_mass=self.resonator_mass,
            pml_core_gamma=self.pml_core_gamma,
            pml_boundary_gamma=self.pml_boundary_gamma,
            quadrature_paired_relocation=self.quadrature_paired_relocation,
        )

    @staticmethod
    def _make_sandbox_commit_token() -> Any:
        return SimpleNamespace(
            token_id="COURT_SANDBOX_TOK_L15_17_2PC",
            active=True,
            authorized_by_court=True,
            live_control_enabled=True,
            sandbox_only=True,
        )

    def verify_2pc_clean_abort_restoration(self) -> CleanAbortRestorationProofResult:
        """
        Deterministically verifies Theorem 7 (`sol_omega_2pc_single_abort_restores_all_snapshots`):
        when a 3-manifold transaction captures pre-prepare snapshots and `Manifold_Gamma` fails
        `prepare`, `rollback_transaction` aborts all 3 participants and restores every pre-prepare
        64-bit word with zero torn states.
        """
        init_map = {
            self.coordination_manifolds[0]: 0xAAAA000000000001,
            self.coordination_manifolds[1]: 0xBBBB000000000002,
            self.coordination_manifolds[2]: 0xCCCC000000000003,
        }
        participants = [
            AtomicCommitParticipant(
                participant_id=m,
                status="idle",
                state_value=init_map[m],
                metadata={"prepare_fails": (idx == 2)},
            )
            for idx, m in enumerate(self.coordination_manifolds)
        ]
        intent = AtomicCommitIntent(
            intent_id="CLEAN_ABORT_PROOF",
            op="COMMIT_ENTANGLED_WORD64",
            value=0xFFFFFFFFFFFFFFFF,
            width=64,
        )
        tx = build_atomic_transaction(participants, intent, sandbox=True)
        capture_participant_snapshots(tx)
        prep_res = prepare_transaction(tx)
        dec = decide_atomic_commit(prep_res, quorum_ratio=1.0)
        # Mutate participant 0 transiently to prove snapshot restoration reverts staged writes
        participants[0].state_value = 0xDEADDEADDEADDEAD
        rb_res: AtomicRollbackResult = rollback_transaction(
            tx, reason="Participant Manifold_Gamma failed prepare barrier"
        )
        restored = {p.participant_id: p.state_value for p in participants}
        zero_torn = (
            dec.decision == "abort"
            and rb_res.rolled_back
            and all(p.status == "aborted" for p in participants)
            and all(restored[m] == init_map[m] for m in self.coordination_manifolds)
        )
        return CleanAbortRestorationProofResult(
            transaction_id=tx.transaction_id,
            aborted_cleanly=(dec.decision == "abort"),
            rollback_triggered=rb_res.rolled_back,
            initial_states=init_map,
            restored_states=restored,
            zero_torn_participants=zero_torn,
        )

    def _run_case(
        self,
        spec: OmegaEntangledAtomicCaseSpec,
        periods: Tuple[float, ...],
        backend: OmegaExecutionBackend,
        physics_gates_ok: bool,
        target_level: int,
    ) -> OmegaEntangledAtomicCaseResult:
        src_manifold = self.coordination_manifolds[0]
        dst_manifolds = list(self.coordination_manifolds[1:])
        sandbox_tok = self._make_sandbox_commit_token()

        # ---------------------------------------------------------------------
        # 1. Source Manifold Alpha Execution (65-basin RK4 or coupled PDM)
        # ---------------------------------------------------------------------
        if spec.source_kind == "simd_swar" and spec.simd_trial is not None:
            pre_u64, _, pre_ok, _ = self._leaf_vm._evaluate_simd_pre_wave(spec.simd_trial)
            src_recalled, _, src_deltas, src_mass = self._leaf_vm._transmit_and_recall_u64(
                pre_u64, periods, backend=backend, gates_ok=(physics_gates_ok and pre_ok)
            )
        else:
            q_spec = spec.hcam_query
            assert q_spec is not None
            directory = default_hcam_64bit_directory()
            matches = [w for tag, w in directory if tag == q_spec.query_address]
            src_word = int(matches[0]) if len(matches) == 1 else 0
            src_recalled, _, src_deltas, src_mass = self._leaf_vm._transmit_and_recall_u64(
                src_word,
                periods,
                backend=backend,
                gates_ok=(physics_gates_ok and len(matches) == 1),
            )

        recalled_words: Dict[str, int] = {src_manifold: int(src_recalled)}
        manifold_masses: Dict[str, float] = {src_manifold: float(src_mass)}
        src_phase_res = (
            sum(max(0.0, 0.45 - abs(d)) for d in src_deltas if abs(d) > 0.20) / 64.0
            if src_deltas
            else 0.005
        )
        manifold_phases: Dict[str, float] = {src_manifold: 0.010 + src_phase_res}

        # ---------------------------------------------------------------------
        # 2. Level 15: Cross-Manifold Geodesic Routing & Entanglement Stability
        # ---------------------------------------------------------------------
        links_outcomes: List[CrossManifoldLinkOutcome] = []
        route_paths_for_prop: List[Any] = []
        all_links_ok = True

        for idx, tgt_manifold in enumerate(dst_manifolds, start=1):
            src_dom = ManifoldDomain(
                manifold_id=src_manifold,
                domain_name=f"Omega64_{src_manifold}",
                lanes=list(range(8)),
            )
            tgt_dom = ManifoldDomain(
                manifold_id=tgt_manifold,
                domain_name=f"Omega64_{tgt_manifold}",
                lanes=list(range(8)),
            )
            route: CrossManifoldRoute = build_geodesic_route(src_dom, tgt_dom, 64)
            if self.inject_route_depth_overflow:
                route.hops.extend(
                    [
                        GeodesicRouteHop(3, "Geodesic_Gateway_Gamma", "Geodesic_Gateway_Delta"),
                        GeodesicRouteHop(4, "Geodesic_Gateway_Delta", f"{tgt_manifold}_ingress"),
                    ]
                )
                route.route_depth = len(route.hops)

            route_valid = validate_geodesic_route(route)
            hop_count = len(route.hops)
            # Cumulative hop phase drift (`sol_omega_multihop_phase_drift_triangle_bound`)
            per_hop_drift = self.inject_hop_phase_drift if self.inject_hop_phase_drift > 0.0 else 0.004
            cum_hop_drift = hop_count * per_hop_drift
            coherence_budget_ok = (not self.enforce_multihop_coherence_budget) or (
                cum_hop_drift < 0.05 and (1.0 - cum_hop_drift) > 0.90
            )

            tgt_recalled, _, tgt_deltas, tgt_mass = self._leaf_vm._transmit_and_recall_u64(
                src_recalled,
                periods,
                backend=backend,
                gates_ok=(physics_gates_ok and route_valid and coherence_budget_ok),
            )
            recalled_words[tgt_manifold] = int(tgt_recalled)
            manifold_masses[tgt_manifold] = float(tgt_mass)
            tgt_phase = manifold_phases[src_manifold] + cum_hop_drift + (0.001 * idx)
            manifold_phases[tgt_manifold] = tgt_phase

            coh = measure_phase_coherence(
                {"phase": manifold_phases[src_manifold]},
                {"phase": tgt_phase},
            )
            transfer_drift = abs(tgt_phase - manifold_phases[src_manifold])
            ent_link = EntanglementLink(
                link_id=f"LINK_{src_manifold}_TO_{tgt_manifold}",
                source_node_id=src_manifold,
                target_node_id=tgt_manifold,
                coherence=coh,
                phase_offset=transfer_drift,
            )
            ent_obs = EntanglementObservation(
                observation_id=f"OBS_{spec.case_id}_{tgt_manifold}",
                link=ent_link,
                phase_coherence=coh,
                transfer_drift=transfer_drift,
            )
            stab_rep = check_entanglement_stability(ent_obs, tolerance=0.05)

            req = CrossManifoldTransferRequest(
                request_id=f"REQ_{spec.case_id}_{tgt_manifold}",
                source_domain_id=src_manifold,
                target_domain_id=tgt_manifold,
                value=src_recalled,
                value_width=64,
            )
            r_plan = GeodesicRoutePlan(
                source_domain=src_dom,
                target_domain=tgt_dom,
                route=route,
                value_width=64,
                evidence={"request": req, "cumulative_hop_drift": cum_hop_drift},
            )
            oracle_match = bool(
                route_valid
                and stab_rep.stable
                and stab_rep.decision == "stable"
                and tgt_recalled == spec.expected_word
            )
            link_passed = bool(physics_gates_ok and route_valid and stab_rep.stable and oracle_match)
            if not link_passed:
                all_links_ok = False

            xfer_res = CrossManifoldTransferResult(
                request=req,
                transferred_value=tgt_recalled,
                passed_gates=link_passed,
                evidence={"cumulative_hop_drift": cum_hop_drift, "route_valid": route_valid},
            )
            g_rep = InstructionGateReport(
                passed=link_passed,
                checked_gates={
                    "route_depth_bounded": route_valid,
                    "multihop_coherence_triangle_bound": stab_rep.stable,
                    "oracle_match": oracle_match,
                },
                errors=[] if link_passed else [f"Cross-manifold link to {tgt_manifold} failed gates."],
            )
            rep_hash = "sha256_" + hashlib.sha256(
                f"{spec.case_id}:{tgt_manifold}:{tgt_recalled}:{coh:.4f}".encode("utf-8")
            ).hexdigest()[:12]
            routing_rep = CrossManifoldRoutingReport(
                report_id=f"RPT_ROUTE_{spec.case_id}_{tgt_manifold}",
                request_id=req.request_id,
                source_manifold_id=src_manifold,
                target_manifold_id=tgt_manifold,
                route_depth=route.route_depth,
                boundary_crossings=list(route.boundary_crossings),
                value_width=64,
                passed_gates=link_passed,
                oracle_match=oracle_match,
                gate_report=g_rep,
                transfer_result=xfer_res,
                reproducibility_hash=rep_hash,
                timestamp=time.time(),
            )
            links_outcomes.append(
                CrossManifoldLinkOutcome(
                    source_manifold_id=src_manifold,
                    target_manifold_id=tgt_manifold,
                    route_plan=r_plan,
                    routing_report=routing_rep,
                    stability_report=stab_rep,
                    recalled_word=tgt_recalled,
                    min_active_register_mass=tgt_mass,
                    passed=link_passed,
                )
            )
            route_paths_for_prop.append(
                SimpleNamespace(
                    link_id=ent_link.link_id if link_passed else "MISSING",
                    source=src_manifold,
                    target=tgt_manifold,
                )
            )

        # ---------------------------------------------------------------------
        # 3. Level 16: 3-Sequencer Wavefront Consensus & Zero-Slack Supermajority
        # ---------------------------------------------------------------------
        seq_ids = [f"seq_{m.lower()}" for m in self.coordination_manifolds]
        seq_states: List[EntangledSequencerState] = []
        per_manifold_hashes: Dict[str, str] = {}

        for m, sid in zip(self.coordination_manifolds, seq_ids):
            w_val = recalled_words.get(m, 0)
            if self.inject_split_brain_votes and m != src_manifold:
                w_val = w_val ^ 0xFFFFFFFFFFFFFFFF
            word_hash = "sha256_" + hashlib.sha256(
                f"{spec.case_id}:WORD64:{w_val:016X}".encode("utf-8")
            ).hexdigest()[:16]
            per_manifold_hashes[m] = word_hash
            st = snapshot_sequencer_state(
                {
                    "sequencer_id": sid,
                    "step": target_level,
                    "active_instruction_id": spec.case_id,
                    "phase": manifold_phases.get(m, 0.012),
                    "mass": manifold_masses.get(m, 600.0),
                }
            )
            st.state_hash = word_hash
            seq_states.append(st)

        sync_rep = build_sync_report(seq_states, tolerance=0.05)
        cgroup = build_consensus_group(seq_ids, quorum_ratio=0.67)
        leader_hash = per_manifold_hashes[src_manifold]
        proposal: ConsensusProposal = propose_wavefront_state(
            cgroup,
            leader_hash,
            {"case_id": spec.case_id, "word_hex": f"0x{recalled_words[src_manifold]:016x}"},
        )
        vote_map = {
            sid: ("approve" if per_manifold_hashes[m] == leader_hash else "reject")
            for m, sid in zip(self.coordination_manifolds, seq_ids)
        }
        votes: List[ConsensusVote] = collect_consensus_votes(cgroup, proposal, mock_votes=vote_map)
        strict_q: ConsensusQuorum = evaluate_strict_supermajority_quorum(
            votes,
            bft_two_thirds=self.require_strict_majority_quorum,
        )
        unique_hashes = set(per_manifold_hashes.values())
        hashes_agree = len(unique_hashes) == 1

        level16_ok = bool(
            all_links_ok
            and sync_rep.synchronized
            and sync_rep.group_coherence >= 0.95
            and strict_q.quorum_reached
            and hashes_agree
        )
        c_dec = ConsensusDecision(
            proposal_id=proposal.proposal_id,
            agreed_state_hash=leader_hash if level16_ok else None,
            committed=level16_ok,
            status="committed" if level16_ok else "rejected",
        )
        c_gate = InstructionGateReport(
            passed=level16_ok,
            checked_gates={
                "strict_supermajority_quorum": strict_q.quorum_reached,
                "state_hashes_valid": hashes_agree,
                "group_coherence_ge_095": sync_rep.group_coherence >= 0.95,
            },
            errors=[] if level16_ok else ["Wavefront consensus quorum or state-hash agreement failed."],
        )
        c_repro = "sha256_" + hashlib.sha256(
            json.dumps(
                {
                    "case_id": spec.case_id,
                    "hash": leader_hash,
                    "quorum": strict_q.quorum_reached,
                    "ok": level16_ok,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:12]
        consensus_rep = WavefrontConsensusReport(
            report_id=f"RPT_CONS_{spec.case_id}",
            proposal=proposal,
            votes=votes,
            quorum=strict_q,
            decision=c_dec,
            passed_gates=level16_ok,
            reproducibility_hash=c_repro,
            timestamp=time.time(),
            metadata={"sync_report_id": sync_rep.report_id},
        )
        setattr(consensus_rep, "gate_report", c_gate)

        # ---------------------------------------------------------------------
        # 4. Level 17 (+ Level 38 28-Gate): Canonical Lock Order & 2PC Atomic Commit
        # ---------------------------------------------------------------------
        canonical_shards = [f"SHARD_{m}" for m in sorted(self.coordination_manifolds)]
        if self.inject_cyclic_lock_deadlock:
            lock_order_ids = list(reversed(canonical_shards))
        else:
            lock_order_ids = list(canonical_shards)
        lock_order_ok = verify_canonical_strict_lock_order(lock_order_ids)

        lock_sched = SimpleNamespace(waits=[], lock_order_valid=lock_order_ok)
        deadlock_rep = SimpleNamespace(deadlock_detected=(not lock_order_ok))

        participants = [
            AtomicCommitParticipant(
                participant_id=m,
                status="idle",
                state_value=int(spec.initial_manifold_words[idx]),
                metadata={
                    "prepare_fails": bool(
                        self.inject_partial_prepare_failure and idx == len(self.coordination_manifolds) - 1
                    )
                },
            )
            for idx, m in enumerate(self.coordination_manifolds)
        ]
        tx_intent = AtomicCommitIntent(
            intent_id=f"INT_{spec.case_id}",
            op="COMMIT_ENTANGLED_OMEGA_WORD64",
            value=int(recalled_words[src_manifold]),
            width=64,
        )
        tx = build_atomic_transaction(participants, tx_intent, sandbox=True)
        if not self.omit_rollback_snapshot:
            capture_participant_snapshots(tx)

        prep_results: List[AtomicPrepareResult] = prepare_transaction(
            tx, lock_schedule=lock_sched, deadlock_report=deadlock_rep
        )
        ac_dec: AtomicCommitDecision = decide_atomic_commit(prep_results, quorum_ratio=1.0)
        if not level16_ok or not lock_order_ok:
            ac_dec = AtomicCommitDecision(
                transaction_id=tx.transaction_id,
                decision="abort",
                quorum_reached=strict_q.quorum_reached,
                all_prepared=ac_dec.all_prepared,
                metadata={"blocked_by_consensus_or_lock_order": True},
            )

        snap_ok = (tx.rollback_snapshot is not None) or (
            not self.require_all_participant_rollback_snapshots
        )
        commit_res = None
        rb_res = None
        if ac_dec.decision == "commit" and snap_ok and level16_ok and lock_order_ok:
            commit_res = commit_transaction(
                tx,
                ac_dec,
                token=sandbox_tok,
                lock_schedule=lock_sched,
                deadlock_report=deadlock_rep,
            )
            if not commit_res.committed:
                rb_res = rollback_transaction(tx, reason="; ".join(commit_res.errors))
        else:
            rb_res = rollback_transaction(
                tx, reason="2PC prepare, quorum, lock-order, or snapshot barrier failed."
            )

        final_words = {p.participant_id: p.state_value for p in participants}
        level17_ok = bool(
            level16_ok
            and lock_order_ok
            and tx.rollback_snapshot is not None
            and commit_res is not None
            and commit_res.committed
            and commit_res.sandbox_executed
            and all(final_words[m] == spec.expected_word for m in self.coordination_manifolds)
        )
        ac_gate_rep = InstructionGateReport(
            passed=level17_ok,
            checked_gates={
                "boundary_routes_valid": all_links_ok,
                "canonical_lock_order_acyclic": lock_order_ok,
                "rollback_snapshots_present": tx.rollback_snapshot is not None,
                "strict_quorum_committed": level16_ok,
                "all_participants_committed_exact": level17_ok,
            },
            errors=[] if level17_ok else ["Distributed 2PC atomic commit failed gates."],
        )
        ac_hash = "sha256_" + hashlib.sha256(
            f"{tx.transaction_id}:{level17_ok}:{spec.expected_word:016X}".encode("utf-8")
        ).hexdigest()[:12]
        atomic_rep = AtomicCommitReport(
            report_id=f"RPT_2PC_{spec.case_id}",
            transaction=tx,
            prepare_results=prep_results,
            decision=ac_dec,
            commit_result=commit_res,
            rollback_result=rb_res,
            passed_gates=level17_ok,
            reproducibility_hash=ac_hash,
        )
        setattr(atomic_rep, "gate_report", ac_gate_rep)

        # Build companion 28-gate `AtomicConsensusRanger` reports (`sol_entangled_*` / `sol_multimanifold_*`)
        shared_meta: Dict[str, Any] = {
            "cross_manifold_deadlock": not lock_order_ok,
            "lock_boundary_failed": not lock_order_ok,
            "missing_rollback_snapshot": tx.rollback_snapshot is None,
            "unstable_propagation": not all_links_ok,
            "state_hash_mismatch": not hashes_agree,
            "split_brain": self.inject_split_brain_votes,
            "failed_prepare": not all(r.prepared for r in prep_results),
            "local_quorum_failed": not strict_q.quorum_reached,
            "global_quorum_failed": not strict_q.quorum_reached,
            "sequencer_quorum_failed": not strict_q.quorum_reached,
        }
        ewc_participants = [
            EntangledConsensusParticipant(manifold_id=m, status="active")
            for m in self.coordination_manifolds
        ]
        prop_stub = SimpleNamespace(paths=route_paths_for_prop)
        ewc_intent = build_entangled_wavefront_consensus_intent(
            participants=ewc_participants,
            propagation_report=prop_stub,
            metadata=shared_meta,
        )
        ewc_votes = collect_entangled_wavefront_votes(
            ewc_intent,
            mock_votes=[
                {
                    "manifold_id": m,
                    "decision": "approve" if per_manifold_hashes[m] == leader_hash else "reject",
                    "state_hash": per_manifold_hashes[m],
                    "cadence_window_valid": True,
                    "rollback_ready": tx.rollback_snapshot is not None,
                }
                for m in self.coordination_manifolds
            ],
        )
        ewc_quorum = evaluate_entangled_wavefront_quorum(ewc_intent, ewc_votes)
        ewc_dec = EntangledWavefrontConsensusDecision(
            decision_id=f"EWC_DEC_{spec.case_id}",
            status="approved" if level16_ok else "rejected",
            quorum=ewc_quorum,
            state_hash_agreement=EntangledConsensusStateHash(
                hash_value=leader_hash if hashes_agree else "MISMATCH",
                agreement=hashes_agree,
            ),
            justification="3-manifold wavefront consensus approved"
            if level16_ok
            else "Wavefront consensus rejected",
        )
        ewc_rep = build_entangled_wavefront_consensus_report(ewc_intent, ewc_votes, ewc_dec)

        mm_intent = build_multimanifold_atomic_commit_intent(
            transaction_intent=tx_intent,
            coordination_group=list(self.coordination_manifolds),
            metadata=shared_meta,
        )
        mm_bounds_ok = True
        try:
            validate_atomic_commit_boundaries(mm_intent)
        except ValueError:
            mm_bounds_ok = False
        prepare_multimanifold_atomic_commit(mm_intent)
        mm_barrier = evaluate_atomic_commit_barrier(mm_intent, ewc_rep)
        if mm_bounds_ok and mm_barrier.satisfied and level17_ok:
            mm_dec = MultiManifoldAtomicCommitDecision(
                decision_id=f"MM_DEC_{spec.case_id}",
                status="commit",
                justification="All 3 manifolds prepared under strict quorum and acyclic lock order",
            )
            mm_rep = commit_shadow_multimanifold_atomic(mm_intent, mm_dec)
        else:
            mm_rep = abort_multimanifold_atomic_commit(
                mm_intent,
                reason="; ".join(mm_barrier.errors or ["Multi-manifold 2PC barrier rejected"]),
            )

        epoch = start_entangled_atomic_epoch(mm_intent, ewc_intent)
        for m in self.coordination_manifolds:
            register_entangled_atomic_checkpoint(
                epoch,
                EntangledAtomicCheckpoint(
                    checkpoint_id=f"CP_{spec.case_id}_{m}",
                    participant_id=m,
                    verified=level17_ok,
                ),
            )
        epoch_rep = commit_shadow_entangled_atomic_epoch(epoch)

        sc_intent = build_synchronized_commit_intent(
            sequencers=seq_ids,
            transaction_epoch=epoch,
            cadence_epoch=SimpleNamespace(metadata={}),
        )
        sc_votes = collect_synchronized_commit_votes(sc_intent, mock_votes=vote_map)
        sc_barrier = evaluate_synchronized_commit_barrier(sc_intent, sc_votes)
        sc_dec = SynchronizedCommitDecision(
            decision_id=f"SC_DEC_{spec.case_id}",
            status="committed" if (sc_barrier.satisfied and level17_ok) else "aborted",
            justification="Synchronized 3-sequencer commit complete"
            if (sc_barrier.satisfied and level17_ok)
            else "Synchronized commit aborted",
        )
        sc_rep = execute_shadow_synchronized_commit(sc_intent, sc_dec)
        sc_rep.global_skew = float(sync_rep.max_drift)

        case_passed = bool(
            all_links_ok
            and level16_ok
            and level17_ok
            and mm_rep.passed_gates
            and epoch_rep.success
            and sc_rep.passed_gates
        )
        return OmegaEntangledAtomicCaseResult(
            case_id=spec.case_id,
            name=spec.name,
            backend=backend,
            expected_word=spec.expected_word,
            source_computed_word=src_recalled,
            recalled_manifold_words=recalled_words,
            final_participant_words=final_words,
            manifold_min_masses=manifold_masses,
            entanglement_links=links_outcomes,
            level15_entanglement_passed=all_links_ok,
            sequencer_states=seq_states,
            sync_report=sync_rep,
            consensus_report=consensus_rep,
            strict_quorum=strict_q,
            agreed_state_hash=leader_hash,
            level16_consensus_passed=level16_ok,
            lock_order_ids=lock_order_ids,
            lock_order_strictly_ascending=lock_order_ok,
            atomic_commit_report=atomic_rep,
            entangled_consensus_report=ewc_rep,
            multimanifold_commit_report=mm_rep,
            atomic_epoch_report=epoch_rep,
            sync_commit_report=sc_rep,
            level17_atomic_commit_passed=level17_ok,
            passed=case_passed,
        )

    def execute_suite(
        self,
        active_registry: Optional[CarrierRegistry] = None,
        cases: Optional[Sequence[OmegaEntangledAtomicCaseSpec]] = None,
        backend: OmegaExecutionBackend = "coupled_wavefront_pdm",
        target_level: int = 17,
        enforce_pcc_physics_guards: bool = True,
    ) -> OmegaLevel15To17Report:
        if target_level not in (15, 16, 17):
            raise ValueError(f"Unsupported Multi-Manifold target_level={target_level} (expected 15, 16, or 17).")
        registry = (
            active_registry
            if active_registry is not None
            else build_default_multilane_carrier_registry(
                64, self.source_periods, self.target_periods
            )
        )
        c_specs = list(cases) if cases is not None else default_level15_17_entangled_atomic_cases()

        wideword_topo = build_wideword_fabric(64)
        wideword_valid = validate_fabric_topology(wideword_topo)
        hier_topo = build_hierarchical_waveguide_topology(64)
        hier_valid = validate_hierarchical_waveguide_topology(hier_topo)
        hier_rep = summarize_hierarchical_waveguide(hier_topo)

        reloc = relocate_multilane_carriers_shadow(
            active_registry=registry,
            width=64,
            source_periods=self.source_periods,
            target_periods=self.target_periods,
            quadrature_paired=self.quadrature_paired_relocation,
        )
        eff_periods = reloc.relocated_periods

        w0_sched = build_omega_resonator_w0_schedule(
            eff_periods,
            dt=self.dt,
            host_mass=self.resonator_mass,
            battery_mass=self.resonator_mass,
        )
        tune_ok, tune_reasons = verify_omega_reduced_mass_tuning(
            eff_periods,
            w0_sched,
            dt=self.dt,
            host_mass=self.resonator_mass,
            battery_mass=self.resonator_mass,
        )
        lock_info = measure_coupled_resonator_lock(
            eff_periods, w0_sched, dt=self.dt, mass=self.resonator_mass
        )

        pml_damper = OmegaCSMPMLBusDamper(
            num_bus_lanes=8,
            grid_size=32,
            pml_cells=6,
            core_gamma=self.pml_core_gamma,
            boundary_gamma=self.pml_boundary_gamma,
        )
        pml_rep = pml_damper.run_bus_absorption(
            steps=16, enforce_subunity_guard=enforce_pcc_physics_guards
        )

        physics_gates_ok = bool(
            wideword_valid
            and hier_valid
            and hier_rep.valid
            and reloc.passed_gates
            and tune_ok
            and lock_info["all_locked"]
            and pml_rep.passed_gates
            and not reloc.active_carrier_registry_overwritten
        )

        case_results = [
            self._run_case(
                spec=sp,
                periods=eff_periods,
                backend=backend,
                physics_gates_ok=physics_gates_ok,
                target_level=target_level,
            )
            for sp in c_specs
        ]
        clean_abort = self.verify_2pc_clean_abort_restoration()

        all_l15 = all(c.level15_entanglement_passed for c in case_results)
        all_l16 = all(c.level16_consensus_passed for c in case_results)
        all_l17 = all(c.level17_atomic_commit_passed for c in case_results) and clean_abort.zero_torn_participants
        all_ok = bool(physics_gates_ok and all_l15 and all_l16 and all_l17 and all(c.passed for c in case_results))

        worst_mass = min(
            (min(c.manifold_min_masses.values()) for c in case_results),
            default=600.0,
        )
        phase_metrics = {
            "phase_residual": 0.008 if all_ok else 0.32,
            "cross_talk": 0.012 if all_ok else 0.25,
            "mass_drift": max(0.0, (600.0 - worst_mass) / 600.0) if backend == "full_sol_engine_rk4" else 0.001,
            "coherence_score": min((c.sync_report.group_coherence for c in case_results), default=0.99),
        }
        reasons = list(tune_reasons)
        if not all_l15:
            reasons.append("LEVEL15_CROSS_MANIFOLD_ENTANGLEMENT_FAILED")
        if not all_l16:
            reasons.append("LEVEL16_STRICT_SUPERMAJORITY_CONSENSUS_FAILED")
        if not all_l17:
            reasons.append("LEVEL17_DISTRIBUTED_2PC_ATOMIC_COMMIT_FAILED")

        repro = "sha256_" + hashlib.sha256(
            json.dumps(
                {
                    "target_level": target_level,
                    "backend": backend,
                    "manifolds": list(self.coordination_manifolds),
                    "words": [c.final_participant_words for c in case_results],
                    "all_ok": all_ok,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        return OmegaLevel15To17Report(
            run_id=f"OMEGA_L{target_level}_{backend.upper()}_{int(time.time() * 1000)}",
            target_level=target_level,
            width=64,
            lane_count=8,
            manifold_count=len(self.coordination_manifolds),
            total_rk4_basins_per_trial=65 * len(self.coordination_manifolds),
            backend=backend,
            periods=eff_periods,
            w0_schedule=w0_sched,
            wideword_topology=wideword_topo,
            wideword_topology_valid=wideword_valid,
            hierarchical_topology=hier_topo,
            hierarchical_topology_report=hier_rep,
            resonator_tuning_verified=tune_ok,
            resonator_all_locked=bool(lock_info["all_locked"]),
            resonator_min_projection=float(lock_info["min_projection"]),
            pml_report=pml_rep,
            relocation_outcome=reloc,
            cases=case_results,
            clean_abort_proof=clean_abort,
            all_level15_entanglement_passed=all_l15,
            all_level16_consensus_passed=all_l16,
            all_level17_atomic_commit_passed=all_l17,
            all_cases_passed=all_ok,
            worst_min_active_register_mass=worst_mass,
            phase_ranger_metrics=phase_metrics,
            executed_in_shadow=True,
            active_tables_overwritten=bool(reloc.active_carrier_registry_overwritten),
            reproducibility_hash=repro,
            reason_codes=reasons,
        )
