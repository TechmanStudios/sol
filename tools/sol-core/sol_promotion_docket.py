# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
# See LICENSE in the repository root for details.
"""
SOL Promotion Docket
====================
Manages the promotion dockets, hearings, verdicts, and manifests for court reviews.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import time

@dataclass
class PromotionEvidenceItem:
    evidence_id: str
    evidence_type: str  # "ranger_packet" | "consensus_report" | "transaction_report" | "geodesic_propagation_report" | "telemetry_report" | "test_summary" | "rollback_snapshot"
    payload: Any
    timestamp: float = field(default_factory=time.time)

@dataclass
class PromotionGateSnapshot:
    snapshot_id: str
    gates: Dict[str, bool]
    passed: bool
    timestamp: float = field(default_factory=time.time)

@dataclass
class PromotionHearing:
    hearing_id: str
    justification: str
    participants: List[str]
    timestamp: float = field(default_factory=time.time)

@dataclass
class PromotionVerdict:
    verdict_id: str
    decision: str  # "accept_shadow_candidate" | "reject_promotion" | "promote_level29_candidate"
    justification: str
    judge_signatures: List[str] = field(default_factory=list)
    timestamp: float = field(default_factory=time.time)

@dataclass
class PromotionDocket:
    docket_id: str
    candidate_id: str
    level: int
    evidence: List[PromotionEvidenceItem] = field(default_factory=list)
    gate_snapshots: List[PromotionGateSnapshot] = field(default_factory=list)
    hearings: List[PromotionHearing] = field(default_factory=list)
    quarantine_status: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class PromotionManifest:
    manifest_id: str
    docket_id: str
    candidate_id: str
    level: int
    verdict: PromotionVerdict
    promoted_components: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


def open_promotion_docket(candidate_id: str, level: int) -> PromotionDocket:
    """
    Opens a new docket for tracking level promotion candidates.
    """
    docket_id = f"DOCKET_{candidate_id}_{int(time.time())}"
    return PromotionDocket(docket_id=docket_id, candidate_id=candidate_id, level=level)


def attach_evidence_item(docket: PromotionDocket, evidence: Any) -> None:
    """
    Attaches an evidence item or dictionary payload to the docket.
    """
    if isinstance(evidence, PromotionEvidenceItem):
        docket.evidence.append(evidence)
    else:
        # Construct from dictionary or generic object
        evidence_type = "unknown"
        evidence_id = f"EV_{int(time.time())}_{len(docket.evidence)}"
        if isinstance(evidence, dict):
            evidence_type = evidence.get("evidence_type", "unknown")
            payload = evidence.get("payload")
        else:
            payload = evidence
            obj_class = evidence.__class__.__name__
            if "SovereignPacket" in obj_class:
                evidence_type = "ranger_packet"
            elif "ConsensusReport" in obj_class:
                evidence_type = "consensus_report"
            elif "TransactionReport" in obj_class:
                evidence_type = "transaction_report"
            elif "PropagationReport" in obj_class:
                evidence_type = "geodesic_propagation_report"
            elif "AlignmentReport" in obj_class:
                evidence_type = "telemetry_report"
            elif "CalibrationReport" in obj_class:
                evidence_type = "entangled_calibration_report"
            elif "FeedbackLoopReport" in obj_class:
                evidence_type = "entangled_feedback_loop_report"
            elif "StabilityControlReport" in obj_class:
                evidence_type = "entangled_stability_control_report"
            elif "SovereignRuntimeReport" in obj_class:
                evidence_type = "sovereign_runtime_report"
            elif "LevelUpSequenceReport" in obj_class:
                evidence_type = "levelup_sequence_report"
            elif "RuntimeGovernanceReport" in obj_class:
                evidence_type = "runtime_governance_report"

        item = PromotionEvidenceItem(
            evidence_id=evidence_id,
            evidence_type=evidence_type,
            payload=payload
        )
        docket.evidence.append(item)


def attach_gate_snapshot(docket: PromotionDocket, gate_snapshot: PromotionGateSnapshot) -> None:
    """
    Attaches a checklist snapshot of gate checks to the docket.
    """
    docket.gate_snapshots.append(gate_snapshot)


def validate_promotion_docket(docket: PromotionDocket) -> bool:
    """
    Enforces completeness constraints on the docket.
    Requires ranger packets, gate results, rollback snapshot references, consensus reports,
    transaction reports, geodesic propagation reports, telemetry reports, and test summaries.
    For Level 30, also requires calibration reports.
    For Level 31, requires synthesis, SIMD integration, and layout optimization reports.
    For Level 32, requires reshape, carrier relocation, and registry reports.
    """
    if getattr(docket, "level", 0) == 50:
        required_types = {
            "ranger_packet",
            "production_gateway_report",
            "final_system_manifest",
            "final_gate_registry_report",
            "production_readiness_guard_report",
            "system_lockdown_report",
            "runtime_handoff_manifest",
            "finalization_docket",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 49:
        required_types = {
            "ranger_packet",
            "release_candidate_manifest",
            "governance_freeze_report",
            "api_stability_contract",
            "release_readiness_report",
            "release_package_report",
            "release_docket",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 48:
        required_types = {
            "ranger_packet",
            "burnin_runtime_report",
            "burnin_sequence_report",
            "stability_ledger_report",
            "burnin_regression_report",
            "burnin_rollback_report",
            "burnin_promotion_readiness_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 47:
        required_types = {
            "ranger_packet",
            "pipeline_wavefront_fault_matrix_report",
            "quantum_calibration_fault_report",
            "pipeline_balance_fault_report",
            "uncertainty_fault_audit_report",
            "pipeline_wavefront_rollback_proof_report",
            "pipeline_wavefront_safety_oracle_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 46:
        required_types = {
            "ranger_packet",
            "geodesic_pipeline_balance_report",
            "quantum_wavefront_calibration_report",
            "wavefront_uncertainty_report",
            "pipeline_balance_oracle_report",
            "quantum_wavefront_protocol_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 45:
        required_types = {
            "ranger_packet",
            "sovereign_core_assembly_report",
            "pipeline_calibration_report",
            "pipeline_assembly_report",
            "core_cadence_calibration_report",
            "core_waveguide_binding_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 44:
        required_types = {
            "ranger_packet",
            "resonant_feedback_report",
            "autonomous_cadence_sync_report",
            "resonant_cadence_control_report",
            "cadence_autonomy_guard_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 43:
        required_types = {
            "ranger_packet",
            "topology_relocation_report",
            "multimanifold_reshape_report",
            "topology_shape_guard_report",
            "topology_migration_protocol_report",
            "topology_relocation_manifest",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 42:
        required_types = {
            "ranger_packet",
            "route_rebalance_fault_matrix_report",
            "optimization_regression_report",
            "route_cost_regression_report",
            "waveguide_fault_audit_report",
            "route_rebalance_rollback_proof_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 41:
        required_types = {
            "ranger_packet",
            "transactional_route_optimization_report",
            "waveguide_rebalance_report",
            "route_rebalance_protocol_report",
            "waveguide_rebalance_oracle_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 40:
        required_types = {
            "ranger_packet",
            "relocation_fault_matrix_report",
            "calibration_fault_matrix_report",
            "rollback_proof_report",
            "safety_oracle_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 39:
        required_types = {
            "ranger_packet",
            "state_relocation_report",
            "realtime_calibration_report",
            "relocation_protocol_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 38:
        required_types = {
            "ranger_packet",
            "entangled_wavefront_consensus_report",
            "multimanifold_atomic_commit_report",
            "entangled_atomic_epoch_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 37:
        required_types = {
            "ranger_packet",
            "hierarchical_waveguide_report",
            "interlane_prefix_carry_report",
            "waveguide_arithmetic_report",
            "rollback_snapshot",
            "test_summary",
        }
    elif getattr(docket, "level", 0) == 36:
        required_types = {
            "ranger_packet",
            "sovereign_runtime_report",
            "levelup_sequence_report",
            "runtime_governance_report",
            "rollback_snapshot",
            "test_summary"
        }
    elif getattr(docket, "level", 0) == 35:
        required_types = {
            "ranger_packet",
            "entangled_calibration_report",
            "entangled_feedback_loop_report",
            "entangled_stability_control_report",
            "rollback_snapshot",
            "test_summary"
        }
    elif getattr(docket, "level", 0) == 34:
        required_types = {
            "ranger_packet",
            "entangled_propagation_report",
            "synchronized_commit_report",
            "entangled_commit_report",
            "rollback_snapshot",
            "test_summary"
        }
    elif getattr(docket, "level", 0) == 33:
        required_types = {
            "ranger_packet",
            "cadence_stability_report",
            "cadence_sync_report",
            "transaction_cadence_report",
            "rollback_snapshot",
            "test_summary"
        }
    elif getattr(docket, "level", 0) == 32:
        required_types = {
            "ranger_packet",
            "manifold_reshape_report",
            "pdm_carrier_relocation_report",
            "carrier_registry_report",
            "rollback_snapshot",
            "test_summary"
        }
    elif getattr(docket, "level", 0) == 31:
        required_types = {
            "ranger_packet",
            "waveguide_synthesis_report",
            "simd_core_integration_report",
            "waveguide_layout_optimization_report",
            "rollback_snapshot",
            "test_summary"
        }
    else:
        required_types = {
            "ranger_packet",
            "consensus_report",
            "transaction_report",
            "geodesic_propagation_report",
            "telemetry_report",
            "test_summary",
            "rollback_snapshot"
        }
        if getattr(docket, "level", 0) == 30:
            required_types.update({
                "calibration_loop_report",
                "boundary_calibration_report",
                "wavefront_stabilization_report",
                "calibration_control_report"
            })
            
    present_types = {item.evidence_type for item in docket.evidence}
    return required_types.issubset(present_types)


def build_promotion_manifest(docket: PromotionDocket, verdict: PromotionVerdict) -> PromotionManifest:
    """
    Generates a PromotionManifest detailing components to promote if docket validation passes.
    """
    if not validate_promotion_docket(docket):
        raise ValueError("Cannot build manifest: Promotion docket is incomplete.")
    allowed_verdicts = {f"promote_level{lvl}_candidate" for lvl in range(28, 51)}
    if verdict.decision not in allowed_verdicts:
        raise ValueError(f"Cannot build manifest: Invalid verdict decision for promotion: {verdict.decision}")
    expected = f"promote_level{docket.level}_candidate"
    legacy_l29 = (docket.level == 29 and verdict.decision == "promote_level28_candidate")
    if verdict.decision != expected and not legacy_l29:
        raise ValueError(
            f"Cannot build manifest: Verdict {verdict.decision} does not match docket level {docket.level}."
        )

    manifest_id = f"MANIFEST_{docket.docket_id}_{int(time.time())}"
    return PromotionManifest(
        manifest_id=manifest_id,
        docket_id=docket.docket_id,
        candidate_id=docket.candidate_id,
        level=docket.level,
        verdict=verdict,
        promoted_components=[f"level_{docket.level}_scaffold_firmware"],
        metadata=dict(docket.metadata)
    )



def verify_promotion_manifest_level_consistency(manifest: PromotionManifest) -> bool:
    """
    Verifies strict level-alignment between a PromotionManifest's target level
    and its embedded PromotionVerdict decision (`promote_level{N}_candidate`),
    blocking cross-level manifest forgery across Levels 28-50 (Seam 29).
    """
    if manifest is None or getattr(manifest, "verdict", None) is None:
        return False
    level = getattr(manifest, "level", 0)
    if not isinstance(level, int) or level < 28 or level > 50:
        return False
    expected = f"promote_level{level}_candidate"
    return getattr(manifest.verdict, "decision", "") == expected
