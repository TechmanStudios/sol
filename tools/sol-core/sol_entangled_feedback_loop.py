# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
# See LICENSE in the repository root for details.
"""
SOL Entangled Feedback Loop
===========================
Executes closed-loop feedback correction for timing and phase synchronization in shadow/sandbox mode.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import time

@dataclass
class EntangledFeedbackLoopId:
    loop_id: str
    epoch_id: str

@dataclass
class EntangledFeedbackLoopPolicy:
    max_steps: int
    max_phase_adjustment: float
    max_cadence_adjustment: float
    max_carrier_adjustment: float
    max_damping_adjustment: float
    max_pml_absorption_adjustment: float
    max_route_damping_adjustment: float
    abort_thresholds: Dict[str, float] = field(default_factory=dict)
    rollback_requirement: bool = True

@dataclass
class EntangledFeedbackLoopState:
    state_id: str
    coherence: float
    drift: float
    crosstalk: float
    reflection: float
    carrier_error: float
    cadence_drift: float = 0.0

@dataclass
class EntangledFeedbackSignal:
    signal_id: str
    error_vector: Dict[str, float]

@dataclass
class EntangledFeedbackAction:
    action_id: str
    adjustments: List[Any] = field(default_factory=list)

@dataclass
class EntangledFeedbackStep:
    step_idx: int
    signal: EntangledFeedbackSignal
    action: EntangledFeedbackAction
    resulting_state: EntangledFeedbackLoopState

@dataclass
class EntangledFeedbackLoopResult:
    success: bool
    step_count: int
    final_state: EntangledFeedbackLoopState
    errors: List[str] = field(default_factory=list)
    rolled_back: bool = False

@dataclass
class EntangledFeedbackLoopReport:
    report_id: str
    policy: EntangledFeedbackLoopPolicy
    result: EntangledFeedbackLoopResult
    passed_gates: bool
    history: List[EntangledFeedbackStep] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


def build_entangled_feedback_loop(
    targets: List[Any],
    policy: EntangledFeedbackLoopPolicy
) -> Dict[str, Any]:
    """
    Builds a feedback loop structure.
    """
    if not targets:
        raise ValueError("Cannot build feedback loop: targets list is empty.")
    
    # Check for invalid unbounded feedback policy
    # Policy must have positive step limits and reasonable limits
    if policy.max_steps <= 0:
        raise ValueError("Feedback policy must specify max_steps > 0.")
    if policy.max_phase_adjustment <= 0.0 or policy.max_phase_adjustment > 0.5:
        raise ValueError("Invalid max phase adjustment bounds.")
    if policy.max_cadence_adjustment <= 0.0 or policy.max_cadence_adjustment > 0.5:
        raise ValueError("Invalid max cadence adjustment bounds.")
    if policy.max_carrier_adjustment <= 0.0 or policy.max_carrier_adjustment > 0.5:
        raise ValueError("Invalid max carrier adjustment bounds.")

    import uuid
    loop_id = f"LOOP_{uuid.uuid4().hex[:8]}"
    return {
        "loop_id": loop_id,
        "targets": targets,
        "policy": policy,
        "state": "initialized"
    }


def validate_entangled_feedback_loop(loop: Dict[str, Any]) -> bool:
    """
    Validates loop setup.
    """
    if not loop.get("loop_id"):
        raise ValueError("Feedback loop is missing loop_id.")
    if not loop.get("targets"):
        raise ValueError("Feedback loop is missing targets list.")
    policy = loop.get("policy")
    if not policy or not hasattr(policy, "max_steps"):
        raise ValueError("Feedback loop is missing policy configuration.")
    return True


def run_shadow_entangled_feedback_loop(
    loop: Dict[str, Any],
    observations: List[Any]
) -> EntangledFeedbackLoopReport:
    """
    Runs a shadow feedback loop without mutating active tables.
    Estimates phase correction and updates drift state.
    """
    validate_entangled_feedback_loop(loop)
    policy = loop["policy"]
    
    def extract(obj, name, default=None):
        if isinstance(obj, dict):
            return obj.get(name, default)
        return getattr(obj, name, default)

    history = []
    
    # Compile initial state from observations (Seam 35 fix: track all 3 active drift axes)
    drift = max([extract(obs, "phase_drift", 0.0) for obs in observations]) if observations else 0.02
    cadence_drift = max([extract(obs, "cadence_drift", 0.0) for obs in observations]) if observations else 0.0
    coherence = min([extract(obs, "phase_coherence", 1.0) for obs in observations]) if observations else 0.95
    crosstalk = max([extract(obs, "crosstalk", 0.0) for obs in observations]) if observations else 0.01
    reflection = max([extract(obs, "boundary_reflection", 0.0) for obs in observations]) if observations else 0.01
    carrier_error = max([extract(obs, "carrier_phase_error", 0.0) for obs in observations]) if observations else 0.01

    target_manifolds = []
    for tgt in loop.get("targets", []) or []:
        t_m = extract(tgt, "target_manifold_id") or extract(tgt, "manifold_id")
        if t_m and t_m not in target_manifolds:
            target_manifolds.append(str(t_m))
    if not target_manifolds:
        target_manifolds = ["M1"]

    # Simulate multi-axis box-clamped Lyapunov reduction
    current_drift = drift
    current_cadence_drift = cadence_drift
    current_carrier_error = carrier_error
    current_coherence = coherence
    step_count = min(3, policy.max_steps)
    
    errors = []
    
    for idx in range(step_count):
        gain = 0.5
        adj = -gain * current_drift
        if abs(adj) > policy.max_phase_adjustment:
            adj = policy.max_phase_adjustment if adj > 0 else -policy.max_phase_adjustment

        cad_adj = -gain * current_cadence_drift
        if abs(cad_adj) > policy.max_cadence_adjustment:
            cad_adj = policy.max_cadence_adjustment if cad_adj > 0 else -policy.max_cadence_adjustment

        car_adj = -gain * current_carrier_error
        if abs(car_adj) > policy.max_carrier_adjustment:
            car_adj = policy.max_carrier_adjustment if car_adj > 0 else -policy.max_carrier_adjustment
            
        current_drift += adj
        current_cadence_drift += cad_adj
        current_carrier_error += car_adj
        current_coherence = 1.0 - abs(current_drift)
        
        sig = EntangledFeedbackSignal(
            signal_id=f"SIG_{idx}",
            error_vector={
                "phase_drift": current_drift,
                "cadence_drift": current_cadence_drift,
                "carrier_phase_error": current_carrier_error,
            }
        )
        action = EntangledFeedbackAction(
            action_id=f"ACT_{idx}",
            adjustments=[
                {
                    "manifold_id": m_id,
                    "phase_adjustment": adj,
                    "cadence_adjustment": cad_adj,
                    "carrier_adjustment": car_adj,
                }
                for m_id in target_manifolds
            ]
        )
        state = EntangledFeedbackLoopState(
            state_id=f"STATE_{idx}",
            coherence=current_coherence,
            drift=current_drift,
            crosstalk=crosstalk,
            reflection=reflection,
            carrier_error=current_carrier_error,
            cadence_drift=current_cadence_drift,
        )
        history.append(EntangledFeedbackStep(
            step_idx=idx + 1,
            signal=sig,
            action=action,
            resulting_state=state
        ))

    # Check for abort/failure conditions across all 3 drift axes
    abort_thresh = policy.abort_thresholds.get("max_drift", 0.10)
    if abs(current_drift) > abort_thresh:
        errors.append(f"Feedback loop aborted: drift {current_drift} exceeds limit {abort_thresh}.")
    abort_cad_thresh = policy.abort_thresholds.get("max_cadence_drift", 0.10)
    if abs(current_cadence_drift) > abort_cad_thresh:
        errors.append(f"Feedback loop aborted: cadence drift {current_cadence_drift} exceeds limit {abort_cad_thresh}.")
    abort_car_thresh = policy.abort_thresholds.get("max_carrier_error", 0.10)
    if abs(current_carrier_error) > abort_car_thresh:
        errors.append(f"Feedback loop aborted: carrier phase error {current_carrier_error} exceeds limit {abort_car_thresh}.")

    success = len(errors) == 0
    
    # Check if simulated loop is unstable (for test cases)
    simulated_unstable = (
        any(extract(obs, "metadata", {}).get("unstable_feedback") or extract(obs, "unstable_feedback") for obs in observations) or
        loop.get("metadata", {}).get("unstable_feedback") or
        loop.get("state") == "unstable" or
        loop.get("state") == "non_converged" or
        loop.get("state") == "rollback_failed"
    )
    if simulated_unstable:
        success = False
        errors.append("Unstable feedback loop detected via telemetry.")
        
    final_state = history[-1].resulting_state if history else EntangledFeedbackLoopState("FINAL", coherence, drift, crosstalk, reflection, carrier_error)
    result = EntangledFeedbackLoopResult(
        success=success,
        step_count=len(history),
        final_state=final_state,
        errors=errors,
        rolled_back=not success and policy.rollback_requirement
    )
    
    import uuid
    report_id = f"FBL_REP_{uuid.uuid4().hex[:8]}"
    return EntangledFeedbackLoopReport(
        report_id=report_id,
        policy=policy,
        result=result,
        passed_gates=success,
        history=history
    )


def run_sandbox_entangled_feedback_loop(
    loop: Dict[str, Any],
    token: Any
) -> EntangledFeedbackLoopReport:
    """
    Executes loop in sandbox mode. Requires a valid court token.
    """
    if not token or not getattr(token, "active", False):
        raise ValueError("Invalid or expired court token; sandbox feedback execution rejected.")
    
    # Create mock observations to run under sandbox
    import uuid
    obs = [{
        "phase_drift": 0.03,
        "phase_coherence": 0.97,
        "crosstalk": 0.01,
        "boundary_reflection": 0.01,
        "carrier_phase_error": 0.02
    }]
    return run_shadow_entangled_feedback_loop(loop, obs)


def evaluate_feedback_loop_stability(report: EntangledFeedbackLoopReport) -> bool:
    """
    Verifies that drift metric has reduced or remained stable.
    """
    if not report.result.success:
        return False
    if not report.history:
        return True
    
    first_step = report.history[0]
    last_step = report.history[-1]
    
    # Drift must reduce or remain stable
    return abs(last_step.resulting_state.drift) <= abs(first_step.resulting_state.drift)


def validate_feedback_stability_for_atomic_commit(feedback_report: Any) -> bool:
    """
    Validates feedback stability specifically for multi-manifold atomic commits.
    Blocks if:
    - feedback loop is unstable
    - calibration baseline is missing
    - entanglement phase coherence remains below threshold (0.90)
    - feedback rollback readiness is missing
    """
    if not feedback_report:
        return False
        
    def extract(obj, name, default=None):
        if isinstance(obj, dict):
            return obj.get(name, default)
        return getattr(obj, name, default)
        
    res = extract(feedback_report, "result")
    if not res:
        return False
        
    success = extract(res, "success", True)
    if not success:
        return False
        
    final_state = extract(res, "final_state")
    if not final_state:
        return False
        
    coherence = extract(final_state, "coherence", 1.0)
    if coherence < 0.90:
        return False
        
    meta = extract(feedback_report, "metadata", {}) or {}
    if not isinstance(meta, dict):
        meta = {}
        
    # Check calibration baseline
    if not meta.get("calibration_baseline") and not meta.get("calibration_baseline_present"):
        return False
        
    # Check rollback readiness
    rollback_ready = (
        meta.get("rollback_snapshots") or 
        meta.get("rollback_snapshots_present") or 
        meta.get("rollback_ready")
    )
    if not rollback_ready:
        return False
        
    # Check stability
    if meta.get("unstable_feedback") or meta.get("unstable_propagation"):
        return False
        
    return True


def validate_feedback_for_state_relocation(feedback_report: Any, relocation_report: Any) -> bool:
    """
    Validates feedback stability during state relocation.
    """
    if not validate_feedback_stability_for_atomic_commit(feedback_report):
        return False
        
    def extract(obj, name, default=None):
        if isinstance(obj, dict):
            return obj.get(name, default)
        return getattr(obj, name, default)
        
    plan = extract(relocation_report, "plan")
    intent = extract(plan, "intent")
    meta = extract(intent, "metadata", {}) or {}
    if not isinstance(meta, dict):
        meta = {}
        
    if meta.get("unstable_feedback"):
        return False
    if meta.get("unbounded_adjustment"):
        return False
        
    return True


def block_relocation_on_unstable_feedback(feedback_report: Any) -> bool:
    """
    Helper to check if relocation must be blocked due to unstable feedback.
    """
    return not validate_feedback_stability_for_atomic_commit(feedback_report)


def inject_runaway_feedback_gain(loop: Dict[str, Any]) -> None:
    """
    Simulates a runaway feedback gain fault.
    """
    loop["state"] = "unstable"
    if "metadata" not in loop or loop["metadata"] is None:
        loop["metadata"] = {}
    loop["metadata"]["unstable_feedback"] = True
    loop["metadata"]["runaway_gain"] = True


def inject_feedback_nonconvergence(loop: Dict[str, Any]) -> None:
    """
    Simulates feedback nonconvergence fault.
    """
    loop["state"] = "non_converged"
    if "metadata" not in loop or loop["metadata"] is None:
        loop["metadata"] = {}
    loop["metadata"]["unstable_feedback"] = True
    loop["metadata"]["non_convergence"] = True


def inject_feedback_rollback_failure(loop: Dict[str, Any]) -> None:
    """
    Simulates feedback rollback failure.
    """
    loop["state"] = "rollback_failed"
    if "metadata" not in loop or loop["metadata"] is None:
        loop["metadata"] = {}
    loop["metadata"]["unstable_feedback"] = True
    loop["metadata"]["rollback_failure"] = True


def bridge_entangled_feedback_to_resonant_feedback(
    feedback_report: Any
) -> Dict[str, Any]:
    """
    Bridges standard entangled feedback report metrics to resonant feedback signals.
    """
    def extract(obj, name, default=None):
        if isinstance(obj, dict):
            return obj.get(name, default)
        return getattr(obj, name, default)

    res = extract(feedback_report, "result", {})
    final_state = extract(res, "final_state", {})
    
    # Extract timing metrics
    coh = extract(final_state, "coherence", 1.0)
    drift = extract(final_state, "drift", 0.0)
    crosstalk = extract(final_state, "crosstalk", 0.0)
    reflection = extract(final_state, "reflection", 0.0)
    carrier_err = extract(final_state, "carrier_error", 0.0)

    import uuid
    return {
        "observation_id": f"OBS_BRIDGE_{uuid.uuid4().hex[:8]}",
        "resonant_phase_coherence": coh,
        "entanglement_phase_coherence": coh,
        "cadence_drift": drift,
        "global_cadence_skew": drift * 1.2,
        "carrier_phase_error": carrier_err,
        "wavefront_coherence": coh,
        "crosstalk": crosstalk,
        "boundary_reflection": reflection,
        "pml_absorption_effectiveness": 1.0 - reflection,
        "active_mass_preservation": 1.0,
        "lane_timing_consistency": 1.0
    }


def validate_resonant_feedback_loop_stability(
    resonant_report: Any
) -> bool:
    """
    Ensures that the feedback loop remains stable and has not encountered errors.
    Do not weaken existing feedback stability gates.
    """
    def extract(obj, name, default=None):
        if isinstance(obj, dict):
            return obj.get(name, default)
        return getattr(obj, name, default)

    if not resonant_report:
        return False
        
    result = extract(resonant_report, "result", {})
    success = extract(result, "success", False)
    errors = extract(result, "errors", [])
    
    if not success or errors:
        return False

    # Check final observation coherence values
    obs = extract(result, "final_observation")
    if obs:
        coh = extract(obs, "resonant_phase_coherence", 1.0)
        if coh < 0.8:
            return False
            
    return True

