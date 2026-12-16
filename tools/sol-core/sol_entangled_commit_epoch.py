# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
# See LICENSE in the repository root for details.
"""
SOL Entangled Commit Epoch
==========================
Coordinates transaction commit barriers under entangled wavefront propagation.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import time

@dataclass
class EntangledCommitEpoch:
    epoch_id: str
    transaction_intent: Any
    propagation_intent: Any
    cadence_group: Any
    checkpoints: List[Any] = field(default_factory=list)
    state: str = "active"  # "active" | "committed" | "aborted"
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class EntangledCommitCheckpoint:
    checkpoint_id: str
    participant_id: str
    verified: bool
    timestamp: float = field(default_factory=time.time)
    state_hash: Optional[str] = None

@dataclass
class EntangledCommitBarrier:
    epoch_id: str
    satisfied: bool
    errors: List[str] = field(default_factory=list)

@dataclass
class EntangledCommitState:
    status: str
    rollback_recommended: bool = False

@dataclass
class EntangledCommitReport:
    success: bool
    epoch: EntangledCommitEpoch
    decision: Any
    errors: List[str] = field(default_factory=list)


def start_entangled_commit_epoch(
    transaction_intent: Any,
    propagation_intent: Any,
    cadence_group: Any
) -> EntangledCommitEpoch:
    """
    Starts an entangled commit epoch.
    """
    import uuid
    epoch_id = f"ENT_EPOCH_{uuid.uuid4().hex[:8]}"
    
    # Inherit metadata from intents
    meta = {}
    if transaction_intent and hasattr(transaction_intent, "metadata") and transaction_intent.metadata:
        meta.update(transaction_intent.metadata)
    if propagation_intent and hasattr(propagation_intent, "metadata") and propagation_intent.metadata:
        meta.update(propagation_intent.metadata)
        
    return EntangledCommitEpoch(
        epoch_id=epoch_id,
        transaction_intent=transaction_intent,
        propagation_intent=propagation_intent,
        cadence_group=cadence_group,
        metadata=meta
    )


def register_entangled_commit_checkpoint(
    epoch: EntangledCommitEpoch,
    checkpoint: EntangledCommitCheckpoint
) -> None:
    """
    Registers a participant verification checkpoint.
    """
    epoch.checkpoints.append(checkpoint)


def evaluate_entangled_commit_barrier(epoch: EntangledCommitEpoch) -> EntangledCommitBarrier:
    """
    Checks completeness of participant checkpoints.
    """
    errors = []
    
    # 1. Enforce that checkpoints exist
    if not epoch.checkpoints:
        errors.append("No verification checkpoints registered.")
    else:
        # Enforce that all registered checkpoints are verified
        for cp in epoch.checkpoints:
            if not cp.verified:
                errors.append(f"Checkpoint {cp.checkpoint_id} for participant {cp.participant_id} is not verified.")
                
        # Verify checkpoints exist for all participating manifolds (Seam 34 fix: safe getattr fallback to propagation_intent.manifolds)
        p_ids = set()
        cg = getattr(epoch, "cadence_group", None)
        prop_intent = getattr(epoch, "propagation_intent", None)
        if cg and hasattr(cg, "participants"):
            p_ids = {p.manifold_id for p in cg.participants}
        elif cg and hasattr(cg, "profiles"):
            p_ids = set(cg.profiles.keys())
        elif prop_intent and isinstance(getattr(prop_intent, "manifolds", None), list):
            p_ids = set(prop_intent.manifolds)
        if p_ids:
            cp_ids = {cp.participant_id for cp in epoch.checkpoints}
            missing = p_ids - cp_ids
            if missing:
                errors.append(f"Missing participant checkpoints: {', '.join(sorted(missing))}")
        if not verify_entangled_epoch_checkpoint_hashes(epoch):
            errors.append("State hash mismatch across entangled commit checkpoints.")
                
    satisfied = len(errors) == 0
    return EntangledCommitBarrier(
        epoch_id=epoch.epoch_id,
        satisfied=satisfied,
        errors=errors
    )


def verify_entangled_epoch_checkpoint_hashes(epoch: EntangledCommitEpoch) -> bool:
    """
    Verifies cryptographic state_hash parity across all checkpoints carrying a state_hash
    and against `expected_state_hash` if declared on `epoch.metadata` or `propagation_intent`.
    """
    if epoch.metadata.get("state_hash_mismatch"):
        return False
    expected_hash = epoch.metadata.get("expected_state_hash")
    prop_intent = getattr(epoch, "propagation_intent", None)
    if not expected_hash and prop_intent and hasattr(prop_intent, "metadata"):
        expected_hash = (prop_intent.metadata or {}).get("expected_state_hash")
    observed_hashes = [
        getattr(cp, "state_hash", None)
        for cp in epoch.checkpoints
        if getattr(cp, "state_hash", None) is not None
    ]
    if observed_hashes:
        if len(set(observed_hashes)) > 1:
            return False
        if expected_hash is not None and observed_hashes[0] != expected_hash:
            return False
    elif expected_hash is not None and epoch.metadata.get("require_checkpoint_state_hashes", False):
        return False
    return True


def commit_shadow_entangled_epoch(epoch: EntangledCommitEpoch) -> EntangledCommitReport:
    """
    Commits the epoch in shadow mode, validating lock, snapshot, and telemetry gates.
    """
    errors = []
    
    # 1. Verify commit barrier is satisfied
    barrier = evaluate_entangled_commit_barrier(epoch)
    if not barrier.satisfied:
        errors.extend(barrier.errors)
        
    # 2. Check lock boundaries
    if epoch.metadata.get("lock_boundary_failed"):
        errors.append("Lock boundary failure blocks commit.")
    if epoch.metadata.get("cross_manifold_deadlock"):
        errors.append("Cross-manifold deadlock detected; aborting commit.")
        
    # 3. Check rollback snapshots
    if not epoch.metadata.get("rollback_snapshots") and not epoch.metadata.get("rollback_snapshots_present"):
        errors.append("Missing rollback snapshots blocks commit.")
        
    # 4. Check wavefront propagation stability
    if epoch.metadata.get("unstable_propagation"):
        errors.append("Unstable entangled propagation blocks commit.")
        
    # 5. Check phase drift, crosstalk, boundary reflection, state hash, split-brain
    if epoch.metadata.get("high_phase_drift"):
        errors.append("High entanglement phase drift blocks commit.")
    if epoch.metadata.get("high_crosstalk"):
        errors.append("High crosstalk blocks commit.")
    if epoch.metadata.get("boundary_reflection_breach"):
        errors.append("Boundary reflection breach blocks commit.")
    if not verify_entangled_epoch_checkpoint_hashes(epoch):
        epoch.metadata["state_hash_mismatch"] = True
        errors.append("State hash mismatch blocks commit.")
    if epoch.metadata.get("split_brain"):
        errors.append("Split-brain sequencer state blocks commit.")
        
    if errors:
        epoch.state = "aborted"
        dec = EntangledCommitState(status="aborted", rollback_recommended=True)
        return EntangledCommitReport(success=False, epoch=epoch, decision=dec, errors=errors)
        
    epoch.state = "committed"
    dec = EntangledCommitState(status="committed", rollback_recommended=False)
    return EntangledCommitReport(success=True, epoch=epoch, decision=dec)


def abort_entangled_epoch(epoch: EntangledCommitEpoch, reason: str) -> EntangledCommitReport:
    """
    Aborts the epoch and triggers a rollback recommendation.
    """
    epoch.state = "aborted"
    dec = EntangledCommitState(status="aborted", rollback_recommended=True)
    return EntangledCommitReport(
        success=False,
        epoch=epoch,
        decision=dec,
        errors=[reason]
    )


def register_entangled_calibration_checkpoint(
    epoch: EntangledCommitEpoch,
    calibration_report: Any
) -> None:
    """
    Registers a calibration checkpoint to the epoch.
    """
    if "calibration_checkpoints" not in epoch.metadata:
        epoch.metadata["calibration_checkpoints"] = []
    epoch.metadata["calibration_checkpoints"].append(calibration_report)
    epoch.metadata["calibration_report_present"] = True


def evaluate_entangled_calibration_barrier(epoch: EntangledCommitEpoch) -> EntangledCommitBarrier:
    """
    Evaluates gates required for the calibration barrier.
    """
    errors = []
    meta = epoch.metadata or {}
    
    # 1. Calibration baseline exists
    if not meta.get("calibration_baseline_present") and not meta.get("calibration_baseline"):
        errors.append("Calibration baseline is missing.")
        
    # 2. Feedback loop has completed or held safely
    loop_status = meta.get("feedback_loop_status", "incomplete")
    if not meta.get("feedback_loop_completed") and loop_status not in ["completed", "held"]:
        errors.append("Feedback loop is incomplete or unstable.")
        
    # 3. Stability report is attached
    if not meta.get("stability_report_attached") and not meta.get("stability_report"):
        errors.append("Stability report is not attached.")
        
    # 4. Rollback path is available
    if not meta.get("rollback_path_available") and not meta.get("rollback_ready") and not meta.get("rollback_snapshots_present"):
        errors.append("Rollback path is unavailable.")
        
    # 5. Ranger evidence exists
    if not meta.get("ranger_evidence_complete") and not meta.get("ranger_evidence"):
        errors.append("Ranger evidence is missing.")
        
    satisfied = len(errors) == 0
    return EntangledCommitBarrier(
        epoch_id=epoch.epoch_id,
        satisfied=satisfied,
        errors=errors
    )


def register_atomic_prepare_checkpoint(epoch: EntangledCommitEpoch, prepare_report: Any) -> None:
    """
    Registers an atomic prepare checkpoint to the commit epoch.
    """
    if "atomic_prepare_checkpoints" not in epoch.metadata:
        epoch.metadata["atomic_prepare_checkpoints"] = []
    epoch.metadata["atomic_prepare_checkpoints"].append(prepare_report)
    epoch.metadata["atomic_prepare_present"] = True


def register_atomic_consensus_checkpoint(epoch: EntangledCommitEpoch, consensus_report: Any) -> None:
    """
    Registers an atomic consensus checkpoint to the commit epoch.
    """
    if "atomic_consensus_checkpoints" not in epoch.metadata:
        epoch.metadata["atomic_consensus_checkpoints"] = []
    epoch.metadata["atomic_consensus_checkpoints"].append(consensus_report)
    epoch.metadata["atomic_consensus_present"] = True


def register_atomic_rollback_checkpoint(epoch: EntangledCommitEpoch, rollback_report: Any) -> None:
    """
    Registers an atomic rollback checkpoint to the commit epoch.
    """
    if "atomic_rollback_checkpoints" not in epoch.metadata:
        epoch.metadata["atomic_rollback_checkpoints"] = []
    epoch.metadata["atomic_rollback_checkpoints"].append(rollback_report)
    epoch.metadata["atomic_rollback_present"] = True
