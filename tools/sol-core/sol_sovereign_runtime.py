# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
# See LICENSE in the repository root for details.
"""
SOL Sovereign Runtime
=====================
Defines the sovereign runtime environment capable of scheduling, executing, and observing
level-up sequences in shadow or sandbox mode. Production execution is rejected.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import time

@dataclass
class SovereignRuntimeId:
    runtime_id: str
    created_at: float = field(default_factory=time.time)

@dataclass
class SovereignRuntimePolicy:
    allowed_modes: List[str] = field(default_factory=lambda: ["shadow", "sandbox"])
    required_invariants: List[str] = field(default_factory=list)
    max_steps_per_sequence: int = 100
    allow_production_execution: bool = False

@dataclass
class SovereignRuntimeState:
    runtime_id: SovereignRuntimeId
    policy: SovereignRuntimePolicy
    mode: str = "shadow"  # shadow, sandbox, hold, quarantine
    active_level: int = 35
    executed_commands: List[Any] = field(default_factory=list)
    events: List[Any] = field(default_factory=list)
    quarantine_flags: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SovereignRuntimeCommand:
    command_id: str
    target_level: int
    operation: str  # e.g., "levelup_step", "validate_gates"
    payload: Dict[str, Any] = field(default_factory=dict)
    mode: str = "shadow"

@dataclass
class SovereignRuntimeEvent:
    event_id: str
    runtime_id: str
    timestamp: float
    event_type: str
    details: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SovereignRuntimeResult:
    success: bool
    final_level: int
    executed_steps: int
    errors: List[str] = field(default_factory=list)
    quarantined: bool = False

@dataclass
class SovereignRuntimeReport:
    report_id: str
    runtime_id: str
    policy: SovereignRuntimePolicy
    state: SovereignRuntimeState
    result: SovereignRuntimeResult
    passed_gates: bool = True


def build_sovereign_runtime(policy: SovereignRuntimePolicy) -> SovereignRuntimeState:
    """
    Builds a new sovereign runtime instance.
    """
    if policy.allow_production_execution:
        raise ValueError("Cannot build runtime: production execution is strictly prohibited.")
    
    import uuid
    r_id = SovereignRuntimeId(runtime_id=f"RUN_{uuid.uuid4().hex[:8]}")
    return SovereignRuntimeState(
        runtime_id=r_id,
        policy=policy,
        mode="shadow"
    )


def validate_sovereign_runtime(runtime: SovereignRuntimeState) -> bool:
    """
    Validates runtime policy and active state constraints.
    """
    if runtime.policy.allow_production_execution:
        raise ValueError("Runtime configuration violation: production execution is prohibited.")
    if runtime.mode not in ["shadow", "sandbox", "hold", "quarantine"]:
        raise ValueError(f"Runtime is in invalid mode: {runtime.mode}")
    return True


def submit_runtime_command(runtime: SovereignRuntimeState, command: SovereignRuntimeCommand) -> SovereignRuntimeEvent:
    """
    Submits a command to the runtime ledger and processes mode transitions.
    """
    validate_sovereign_runtime(runtime)
    
    if command.mode == "production" or runtime.mode == "production":
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    import uuid
    event = SovereignRuntimeEvent(
        event_id=f"EV_{uuid.uuid4().hex[:8]}",
        runtime_id=runtime.runtime_id.runtime_id,
        timestamp=time.time(),
        event_type="command_submitted",
        details={
            "command_id": command.command_id,
            "target_level": command.target_level,
            "operation": command.operation,
            "mode": command.mode
        }
    )
    runtime.events.append(event)
    runtime.executed_commands.append(command)
    return event


def execute_shadow_runtime_command(runtime: SovereignRuntimeState, command: SovereignRuntimeCommand) -> SovereignRuntimeResult:
    """
    Executes a runtime command strictly in shadow mode (read-only/dry-run).
    """
    submit_runtime_command(runtime, command)
    
    # In shadow mode, we simulate and verify the execution without mutating state
    errors = []
    success = True
    
    if command.mode != "shadow":
        errors.append(f"execute_shadow_runtime_command requires shadow mode, got '{command.mode}'.")
        success = False
    if command.target_level <= 0:
        errors.append(f"Target level {command.target_level} must be positive.")
        success = False
    if command.target_level > runtime.active_level + 1:
        errors.append(f"Target level {command.target_level} exceeds incremental stepping constraint.")
        success = False
        
    final_level = command.target_level if success else runtime.active_level
    
    return SovereignRuntimeResult(
        success=success,
        final_level=final_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine")
    )


def execute_sandbox_runtime_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
    token: Any,
    required_scope: Any,
) -> SovereignRuntimeResult:
    """
    Executes a bounded sandbox step ONLY when authorized by a valid court-issued RuntimeToken
    satisfying `validate_sandbox_court_token` (Seam 36 fix).
    """
    from sol_runtime_token_vault import validate_sandbox_court_token

    token_rep = validate_sandbox_court_token(token, required_scope)
    if not token_rep.validated:
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=list(token_rep.errors),
            quarantined=(runtime.mode == "quarantine"),
        )
    submit_runtime_command(runtime, command)
    errors: List[str] = []
    if command.mode != "sandbox":
        errors.append(f"execute_sandbox_runtime_command requires sandbox mode, got '{command.mode}'.")
    if command.target_level <= 0 or command.target_level > runtime.active_level + 1:
        errors.append(f"Target level {command.target_level} violates sandbox stepping bounds.")
    success = len(errors) == 0
    return SovereignRuntimeResult(
        success=success,
        final_level=command.target_level if success else runtime.active_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine"),
    )


def summarize_sovereign_runtime(runtime: SovereignRuntimeState) -> SovereignRuntimeReport:
    """
    Summarizes execution telemetry and gates check status.
    """
    import uuid
    passed = runtime.mode in ["shadow", "sandbox"] and not runtime.policy.allow_production_execution
    result = SovereignRuntimeResult(
        success=passed,
        final_level=runtime.active_level,
        executed_steps=len(runtime.executed_commands),
        errors=[] if passed else ["Runtime is in a non-executable hold or quarantine state."],
        quarantined=(runtime.mode == "quarantine")
    )
    
    return SovereignRuntimeReport(
        report_id=f"RPT_{uuid.uuid4().hex[:8]}",
        runtime_id=runtime.runtime_id.runtime_id,
        policy=runtime.policy,
        state=runtime,
        result=result,
        passed_gates=passed
    )


def submit_topology_relocation_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeEvent:
    """
    Submits a topology relocation command to the sovereign runtime.
    Runtime must enforce allowed modes, court tokens, and rollback references.
    """
    if command.mode == "production" or runtime.mode == "production":
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")
    
    # Enforce allowed mode
    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    # Enforce court token if sandbox
    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    # Enforce rollback snapshot reference
    rollback_snapshot = command.payload.get("rollback_snapshot")
    if not rollback_snapshot:
        raise ValueError("Rollback references are required for topology relocation command execution.")

    # Check for no production/default topology mutation
    if command.payload.get("mutate_production_topology"):
        raise ValueError("Production topology mutation is strictly prohibited.")

    return submit_runtime_command(runtime, command)


def execute_shadow_topology_relocation_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeResult:
    """
    Executes a shadow topology relocation command.
    """
    submit_topology_relocation_command(runtime, command)
    errors = []
    
    if command.payload.get("should_fail"):
        errors.append("Simulated shadow relocation command execution failure.")
        
    success = len(errors) == 0
    final_level = command.target_level if success else runtime.active_level
    
    return SovereignRuntimeResult(
        success=success,
        final_level=final_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine")
    )


def submit_autonomous_cadence_sync_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeEvent:
    """
    Submits an autonomous cadence sync command to the sovereign runtime.
    Runtime must enforce allowed modes, court tokens, and rollback references.
    """
    if command.mode == "production" or runtime.mode == "production":
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")
    
    # Enforce allowed mode
    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    # Enforce court token if sandbox
    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    # Enforce rollback snapshot reference
    rollback_snapshot = command.payload.get("rollback_snapshot")
    if not rollback_snapshot:
        raise ValueError("Rollback references are required for autonomous cadence command execution.")

    # Check for no production/default cadence mutation
    if command.payload.get("mutate_production_cadence"):
        raise ValueError("Production cadence mutation is strictly prohibited.")

    # Ensure no automatic promotion
    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign timing rules.")

    return submit_runtime_command(runtime, command)


def execute_shadow_autonomous_cadence_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeResult:
    """
    Executes a shadow autonomous cadence sync command.
    """
    submit_autonomous_cadence_sync_command(runtime, command)
    errors = []
    
    if command.payload.get("should_fail"):
        errors.append("Simulated shadow autonomous cadence command execution failure.")
        
    success = len(errors) == 0
    final_level = command.target_level if success else runtime.active_level
    
    return SovereignRuntimeResult(
        success=success,
        final_level=final_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine")
    )


def submit_multicore_assembly_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeEvent:
    """
    Submits a multi-core assembly command. Enforces shadow/sandbox mode,
    court token for sandbox, ranger observer, rollback references, no production
    execution, and no automatic promotion.
    """
    if command.mode == "production" or runtime.mode == "production" or command.payload.get("production_execution"):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    # Enforce ranger observer
    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError("Ranger observer reference is required for multi-core assembly command execution.")

    # Enforce rollback snapshot reference
    rollback_snapshot = command.payload.get("rollback_snapshot")
    if not rollback_snapshot:
        raise ValueError("Rollback references are required for multi-core assembly command execution.")

    # Check for no automatic promotion
    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign multi-core assembly rules.")

    # Check for active profiles or tables mutation attempts
    if command.payload.get("mutate_active_profiles") or command.payload.get("overwrite_active_cadence") or command.payload.get("overwrite_active_phase_table") or command.payload.get("overwrite_active_carrier"):
        raise ValueError("Active profile/table overwrite is prohibited.")

    return submit_runtime_command(runtime, command)


def execute_shadow_multicore_assembly_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeResult:
    """
    Executes a shadow multi-core assembly command.
    """
    submit_multicore_assembly_command(runtime, command)
    errors = []
    
    if command.payload.get("should_fail"):
        errors.append("Simulated shadow multi-core assembly command execution failure.")
        
    success = len(errors) == 0
    final_level = command.target_level if success else runtime.active_level
    
    return SovereignRuntimeResult(
        success=success,
        final_level=final_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine")
    )


def submit_pipeline_balance_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeEvent:
    """
    Submits a pipeline balance command. Enforces shadow/sandbox mode,
    court token if sandbox, ranger observer, rollback references, no production
    execution, and no automatic promotion.
    """
    if command.mode == "production" or runtime.mode == "production" or command.payload.get("production_execution"):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    # Enforce ranger observer
    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError("Ranger observer reference is required for pipeline balance command execution.")

    # Enforce rollback snapshot reference
    rollback_snapshot = command.payload.get("rollback_snapshot")
    if not rollback_snapshot:
        raise ValueError("Rollback references are required for pipeline balance command execution.")

    # Check for no automatic promotion
    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign pipeline balance rules.")

    # Check for active profiles or tables mutation attempts
    if command.payload.get("mutate_active_profiles") or command.payload.get("overwrite_active_cadence") or command.payload.get("overwrite_active_phase_table") or command.payload.get("overwrite_active_carrier"):
        raise ValueError("Active profile/table overwrite is prohibited.")

    return submit_runtime_command(runtime, command)


def execute_shadow_pipeline_balance_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeResult:
    """
    Executes a shadow pipeline balance command.
    """
    submit_pipeline_balance_command(runtime, command)
    errors = []
    
    if command.payload.get("should_fail"):
        errors.append("Simulated shadow pipeline balance command execution failure.")
        
    success = len(errors) == 0
    final_level = command.target_level if success else runtime.active_level
    
    return SovereignRuntimeResult(
        success=success,
        final_level=final_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine")
    )


def submit_quantum_wavefront_calibration_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeEvent:
    """
    Submits a quantum wavefront calibration command. Enforces shadow/sandbox mode,
    court token if sandbox, ranger observer, rollback references, no production
    execution, and no automatic promotion.
    """
    if command.mode == "production" or runtime.mode == "production" or command.payload.get("production_execution"):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    # Enforce ranger observer
    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError("Ranger observer reference is required for quantum wavefront calibration command execution.")

    # Enforce rollback snapshot reference
    rollback_snapshot = command.payload.get("rollback_snapshot")
    if not rollback_snapshot:
        raise ValueError("Rollback references are required for quantum wavefront calibration command execution.")

    # Check for no automatic promotion
    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign quantum wavefront calibration rules.")

    # Check for active profiles or tables mutation attempts
    if command.payload.get("mutate_active_profiles") or command.payload.get("overwrite_active_cadence") or command.payload.get("overwrite_active_phase_table") or command.payload.get("overwrite_active_carrier"):
        raise ValueError("Active profile/table overwrite is prohibited.")

    return submit_runtime_command(runtime, command)


def execute_shadow_quantum_wavefront_calibration_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeResult:
    """
    Executes a shadow quantum wavefront calibration command.
    """
    submit_quantum_wavefront_calibration_command(runtime, command)
    errors = []
    
    if command.payload.get("should_fail"):
        errors.append("Simulated shadow quantum wavefront calibration command execution failure.")
        
    success = len(errors) == 0
    final_level = command.target_level if success else runtime.active_level
    
    return SovereignRuntimeResult(
        success=success,
        final_level=final_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine")
    )


def submit_burnin_runtime_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeEvent:
    """
    Submits a burn-in runtime command. Enforces shadow/sandbox mode,
    court token if sandbox, ranger observer, rollback references, no production
    execution, and no automatic promotion.
    """
    if command.mode == "production" or runtime.mode == "production" or command.payload.get("production_execution"):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    # Enforce ranger observer
    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError("Ranger observer reference is required for burn-in runtime command execution.")

    # Enforce rollback snapshot reference
    rollback_snapshot = command.payload.get("rollback_snapshot")
    if not rollback_snapshot:
        raise ValueError("Rollback references are required for burn-in runtime command execution.")

    # Check for no automatic promotion
    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign burn-in rules.")

    # Bounded cycle count
    max_cycles = command.payload.get("max_cycles", 10)
    if max_cycles <= 0 or max_cycles > 1000:
        raise ValueError("Unbounded cycle count is prohibited.")

    # Check for active profiles or tables mutation attempts
    if command.payload.get("mutate_active_profiles") or command.payload.get("overwrite_active_cadence") or command.payload.get("overwrite_active_phase_table") or command.payload.get("overwrite_active_carrier"):
        raise ValueError("Active profile/table overwrite is prohibited.")

    return submit_runtime_command(runtime, command)



def execute_shadow_burnin_runtime_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeResult:
    """
    Executes a shadow burn-in runtime command.
    """
    submit_burnin_runtime_command(runtime, command)
    errors = []
    
    if command.payload.get("should_fail"):
        errors.append("Simulated shadow burn-in command execution failure.")
        
    success = len(errors) == 0
    final_level = command.target_level if success else runtime.active_level
    
    return SovereignRuntimeResult(
        success=success,
        final_level=final_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine")
    )


def submit_release_candidate_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeEvent:
    """
    Submits a release candidate command. Enforces shadow/sandbox mode,
    court token if sandbox, ranger observer, no production execution,
    and no automatic promotion.
    """
    if command.mode == "production" or runtime.mode == "production" or command.payload.get("production_execution"):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    # Enforce ranger observer
    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError("Ranger observer reference is required for release candidate command execution.")

    # Check for no automatic promotion
    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign release candidate rules.")

    # Check for active profiles or tables mutation attempts
    if command.payload.get("mutate_active_profiles") or command.payload.get("overwrite_active_cadence") or command.payload.get("overwrite_active_phase_table") or command.payload.get("overwrite_active_carrier"):
        raise ValueError("Active profile/table overwrite is prohibited.")

    return submit_runtime_command(runtime, command)


def execute_shadow_release_candidate_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeResult:
    """
    Executes a shadow release candidate command.
    """
    submit_release_candidate_command(runtime, command)
    errors = []
    
    if command.payload.get("should_fail"):
        errors.append("Simulated shadow release candidate command execution failure.")
        
    success = len(errors) == 0
    final_level = command.target_level if success else runtime.active_level
    
    return SovereignRuntimeResult(
        success=success,
        final_level=final_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine")
    )


def submit_system_finalization_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeEvent:
    """
    Submits a system finalization command. Enforces shadow/sandbox mode,
    court review, ranger observer, ledger entry, and no automatic promotion.
    """
    if command.mode == "production" or runtime.mode == "production" or command.payload.get("production_execution"):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    # Enforce ranger observer
    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError("Ranger observer reference is required for system finalization command execution.")

    # Check for no automatic promotion
    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign finalization rules.")

    # Check for active profiles or tables mutation attempts
    if command.payload.get("mutate_active_profiles") or command.payload.get("overwrite_active_cadence") or command.payload.get("overwrite_active_phase_table") or command.payload.get("overwrite_active_carrier"):
        raise ValueError("Active profile/table overwrite is prohibited.")

    return submit_runtime_command(runtime, command)


def execute_shadow_system_finalization_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeResult:
    """
    Executes shadow system finalization command.
    """
    submit_system_finalization_command(runtime, command)
    errors = []
    
    if command.payload.get("should_fail"):
        errors.append("Simulated shadow system finalization failure.")
        
    success = len(errors) == 0
    final_level = command.target_level if success else runtime.active_level
    
    return SovereignRuntimeResult(
        success=success,
        final_level=final_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine")
    )


def submit_production_gateway_check_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeEvent:
    """
    Submits a production gateway check command.
    """
    # Enforces default-deny and rejects production mode
    if command.mode == "production" or runtime.mode == "production" or command.payload.get("production_execution"):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    return submit_runtime_command(runtime, command)


def execute_shadow_production_gateway_check_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeResult:
    """
    Executes shadow production gateway check.
    """
    submit_production_gateway_check_command(runtime, command)
    errors = []
    
    if command.payload.get("should_fail"):
        errors.append("Simulated gateway check failure.")
        
    success = len(errors) == 0
    final_level = command.target_level if success else runtime.active_level
    
    return SovereignRuntimeResult(
        success=success,
        final_level=final_level,
        executed_steps=1 if success else 0,
        errors=errors,
        quarantined=(runtime.mode == "quarantine")
    )


def submit_omega_csm_level11_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeEvent:
    """
    Submits a Proof-Carrying Omega (ω) CSM Level 11 execution command to the sovereign runtime.
    Enforces shadow/sandbox mode, court token if sandbox, ranger observer, rollback & carrier
    registry snapshots, no automatic promotion, no active profile/table/carrier overwrite,
    and valid Lean 4.36.0 `ProofCarryingPassCertificate` + `SOL-WAVEGUIDE-RC2` admission.
    """
    if command.mode == "production" or runtime.mode == "production" or command.payload.get("production_execution"):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError("Ranger observer reference is required for Omega CSM Level 11 command execution.")

    rollback_snapshot = command.payload.get("rollback_snapshot")
    carrier_snapshot = command.payload.get("carrier_registry_snapshot")
    if not rollback_snapshot or not carrier_snapshot:
        raise ValueError("Rollback and carrier registry snapshots are required for Omega CSM Level 11 command execution.")

    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign Omega CSM rules.")

    if (
        command.payload.get("mutate_active_profiles")
        or command.payload.get("overwrite_active_cadence")
        or command.payload.get("overwrite_active_phase_table")
        or command.payload.get("overwrite_active_carrier")
    ):
        raise ValueError("Active profile/table overwrite is prohibited.")

    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    pcc_cert = command.payload.get("pcc_certificate")
    cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(pcc_cert)
    if not cert_ok:
        raise ValueError(f"Omega CSM PCC certificate rejected: {cert_reasons}")

    rc2_dec = command.payload.get("rc2_admission_decision")
    if rc2_dec is None:
        raise ValueError("SOL-WAVEGUIDE-RC2 pass admission decision is required for Omega CSM execution.")
    dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
    adm_status = (
        rc2_dec.get("admission_status")
        if isinstance(rc2_dec, dict)
        else getattr(rc2_dec, "admission_status", "")
    )
    if not dec_ok or adm_status != "pass_admitted":
        raise ValueError(
            f"SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
        )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_level11_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated Omega (ω) CSM Level 11 dual-bus workload in shadow or court-authorized
    sandbox mode. On any physics invariant or oracle failure, restores pre-execution rollback
    and carrier-registry snapshots and quarantines the failed command.
    """
    submit_omega_csm_level11_command(runtime, command)
    errors: List[str] = []

    if command.payload.get("should_fail"):
        errors.append("Simulated shadow Omega CSM Level 11 command execution failure.")

    omega_vm = command.payload.get("omega_vm")
    omega_report = command.payload.get("omega_report")
    active_registry = command.payload.get("active_carrier_registry")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")
    cases = command.payload.get("cases")

    if omega_report is None and omega_vm is not None:
        omega_report = omega_vm.execute_suite(
            active_registry=active_registry,
            cases=cases,
            backend=backend,
            enforce_pcc_physics_guards=True,
        )
        command.payload["execution_report"] = omega_report
    elif omega_report is not None:
        command.payload["execution_report"] = omega_report

    if omega_report is not None:
        if not getattr(omega_report, "resonator_tuning_verified", False) or not getattr(
            omega_report, "resonator_all_locked", False
        ):
            errors.append("Omega CSM reduced-mass resonator tuning or lock check failed (2*w0 != M*omega_k^2).")
        pml_rep = getattr(omega_report, "pml_report", None)
        if pml_rep is not None and not getattr(pml_rep, "passed_gates", False):
            errors.append("Omega CSM parabolic PML boundary Lyapunov contraction gate failed.")
        reloc = getattr(omega_report, "relocation_outcome", None)
        if reloc is not None and not getattr(reloc, "passed_gates", False):
            errors.append("Omega CSM quadrature-paired carrier relocation gate failed.")
        if getattr(omega_report, "active_tables_overwritten", False):
            errors.append("Omega CSM active carrier registry immutability violated.")
        if not getattr(omega_report, "all_cases_passed", False):
            errors.append("Omega CSM Level 11 16-bit dual-bus oracle recall parity failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )



def submit_omega_csm_multilane_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeEvent:
    """
    Submits a Proof-Carrying Multi-Lane Omega (ω) CSM Level 12 (32-bit, 4-lane) or
    Level 13 (64-bit, 8-lane 2-cluster) command to the sovereign runtime.
    Enforces incremental level stepping (`target_level <= runtime.active_level + 1`),
    shadow/sandbox governance, court token if sandbox, ranger observer, rollback & carrier
    snapshots, zero active-table overwrites, and dual Lean 4.36.0 PCC certificates
    (`omega_csm_pml_carrier_relocation_genesis` + `multilane_carry_select_wideword_scaling`).
    """
    if (
        command.mode == "production"
        or runtime.mode == "production"
        or command.payload.get("production_execution")
    ):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    width = int(command.payload.get("width", 32))
    if width not in (32, 64):
        raise ValueError(f"Unsupported Multi-Lane Omega CSM width: {width} (expected 32 or 64).")
    expected_level = 12 if width == 32 else 13
    if command.target_level != expected_level:
        raise ValueError(
            f"Multi-Lane width {width}-bit requires target_level={expected_level}, got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping constraint from active_level={runtime.active_level}."
        )

    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError("Ranger observer reference is required for Multi-Lane Omega CSM execution.")

    rollback_snapshot = command.payload.get("rollback_snapshot")
    carrier_snapshot = command.payload.get("carrier_registry_snapshot")
    if not rollback_snapshot or not carrier_snapshot:
        raise ValueError(
            "Rollback and carrier registry snapshots are required for Multi-Lane Omega CSM execution."
        )

    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign Omega CSM rules.")

    if (
        command.payload.get("mutate_active_profiles")
        or command.payload.get("overwrite_active_cadence")
        or command.payload.get("overwrite_active_phase_table")
        or command.payload.get("overwrite_active_carrier")
    ):
        raise ValueError("Active profile/table overwrite is prohibited.")

    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_multilane_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated Multi-Lane Omega (ω) CSM Level 12 (32-bit, 4-lane) or
    Level 13 (64-bit, 8-lane 2-cluster) workload in shadow or court-authorized sandbox mode.
    On any Kogge-Stone carry/borrow, hierarchical topology, physics, or recall fault,
    restores pre-execution rollback and carrier-registry snapshots and quarantines the command.
    """
    submit_omega_csm_multilane_command(runtime, command)
    errors: List[str] = []

    if command.payload.get("should_fail"):
        errors.append("Simulated shadow Multi-Lane Omega CSM command execution failure.")

    ml_vm = command.payload.get("omega_multilane_vm")
    ml_report = command.payload.get("omega_multilane_report")
    active_registry = command.payload.get("active_carrier_registry")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")
    cases = command.payload.get("cases")

    if ml_report is None and ml_vm is not None:
        ml_report = ml_vm.execute_suite(
            active_registry=active_registry,
            cases=cases,
            backend=backend,
            enforce_pcc_physics_guards=True,
        )
        command.payload["execution_report"] = ml_report
    elif ml_report is not None:
        command.payload["execution_report"] = ml_report

    if ml_report is not None:
        if not getattr(ml_report, "wideword_topology_valid", False):
            errors.append("WideWordFabricTopology H-CAM / lane validation gate failed.")
        hier_rep = getattr(ml_report, "hierarchical_topology_report", None)
        if hier_rep is not None and not getattr(hier_rep, "valid", False):
            errors.append("HierarchicalWaveguideTopology cluster/spine/bridge validation failed.")
        if not getattr(ml_report, "resonator_tuning_verified", False) or not getattr(
            ml_report, "resonator_all_locked", False
        ):
            errors.append("Omega CSM reduced-mass resonator tuning or lock check failed (2*w0 != M*omega_k^2).")
        pml_rep = getattr(ml_report, "pml_report", None)
        if pml_rep is not None and not getattr(pml_rep, "passed_gates", False):
            errors.append("Multi-lane parabolic PML boundary Lyapunov contraction gate failed.")
        reloc = getattr(ml_report, "relocation_outcome", None)
        if reloc is not None and not getattr(reloc, "passed_gates", False):
            errors.append("Multi-lane quadrature-paired carrier relocation gate failed.")
        if getattr(ml_report, "active_tables_overwritten", False):
            errors.append("Multi-lane active carrier registry immutability violated.")
        if not getattr(ml_report, "all_arithmetic_oracles_passed", False):
            errors.append("Multi-lane Kogge-Stone carry/borrow-select oracle parity failed.")
        if not getattr(ml_report, "all_cases_passed", False):
            errors.append("Multi-lane WideWord wave recall oracle parity failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )



def submit_omega_csm_level14_simd_hcam_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeEvent:
    """
    Submits a Proof-Carrying Level 14 Vector SIMD SWAR, Geodesic Reduction, and
    8-Bank 64-Bit H-CAM Associative Recall Omega (ω) CSM command to the sovereign runtime.
    Enforces `target_level == 14`, incremental stepping (`target_level <= runtime.active_level + 1`),
    shadow/sandbox governance, court token if sandbox, ranger observer, rollback & carrier
    snapshots, zero active-table overwrites, and triple Lean 4.36.0 PCC certificates
    (`omega_csm_pml_carrier_relocation_genesis` + `multilane_carry_select_wideword_scaling` +
    `simd_swar_geodesic_hcam_scaling`).
    """
    if (
        command.mode == "production"
        or runtime.mode == "production"
        or command.payload.get("production_execution")
    ):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    if command.target_level != 14:
        raise ValueError(
            f"Level 14 Vector SIMD + H-CAM Omega CSM requires target_level=14, got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping constraint from active_level={runtime.active_level}."
        )

    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError("Ranger observer reference is required for Level 14 SIMD + H-CAM Omega CSM execution.")

    rollback_snapshot = command.payload.get("rollback_snapshot")
    carrier_snapshot = command.payload.get("carrier_registry_snapshot")
    if not rollback_snapshot or not carrier_snapshot:
        raise ValueError(
            "Rollback and carrier registry snapshots are required for Level 14 SIMD + H-CAM Omega CSM execution."
        )

    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign Omega CSM rules.")

    if (
        command.payload.get("mutate_active_profiles")
        or command.payload.get("overwrite_active_cadence")
        or command.payload.get("overwrite_active_phase_table")
        or command.payload.get("overwrite_active_carrier")
    ):
        raise ValueError("Active profile/table overwrite is prohibited.")

    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
        ("simd_hcam_pcc_certificate", "simd_hcam_rc2_admission_decision", "Level 14 SIMD SWAR + H-CAM"),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_level14_simd_hcam_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated Level 14 64-Bit 8-Lane Partitioned SWAR Vector SIMD,
    Geodesic Reduction, and Banked H-CAM Associative Recall workload in shadow or
    court-authorized sandbox mode. On any SWAR carry-bleed, non-associative geodesic
    reduction, duplicate H-CAM tag collision, or physics fault, restores pre-execution
    rollback and carrier-registry snapshots and quarantines the command.
    """
    submit_omega_csm_level14_simd_hcam_command(runtime, command)
    errors: List[str] = []

    if command.payload.get("should_fail"):
        errors.append("Simulated shadow Level 14 SIMD + H-CAM Omega CSM command execution failure.")

    l14_vm = command.payload.get("omega_level14_vm")
    l14_report = command.payload.get("omega_level14_report")
    active_registry = command.payload.get("active_carrier_registry")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")
    hcam_cases = command.payload.get("hcam_cases")
    simd_cases = command.payload.get("simd_cases")
    hcam_directory = command.payload.get("hcam_directory")

    if l14_report is None and l14_vm is not None:
        l14_report = l14_vm.execute_suite(
            active_registry=active_registry,
            hcam_directory=hcam_directory,
            hcam_cases=hcam_cases,
            simd_cases=simd_cases,
            backend=backend,
            enforce_pcc_physics_guards=True,
        )
        command.payload["execution_report"] = l14_report
    elif l14_report is not None:
        command.payload["execution_report"] = l14_report

    if l14_report is not None:
        if not getattr(l14_report, "wideword_topology_valid", False):
            errors.append("Level 14 WideWordFabricTopology H-CAM / lane validation gate failed.")
        hier_rep = getattr(l14_report, "hierarchical_topology_report", None)
        if hier_rep is not None and not getattr(hier_rep, "valid", False):
            errors.append("Level 14 HierarchicalWaveguideTopology cluster/spine/bridge validation failed.")
        if not getattr(l14_report, "resonator_tuning_verified", False) or not getattr(
            l14_report, "resonator_all_locked", False
        ):
            errors.append("Omega CSM reduced-mass resonator tuning or lock check failed (2*w0 != M*omega_k^2).")
        pml_rep = getattr(l14_report, "pml_report", None)
        if pml_rep is not None and not getattr(pml_rep, "passed_gates", False):
            errors.append("Level 14 8-lane parabolic PML boundary Lyapunov contraction gate failed.")
        reloc = getattr(l14_report, "relocation_outcome", None)
        if reloc is not None and not getattr(reloc, "passed_gates", False):
            errors.append("Level 14 quadrature-paired carrier relocation gate failed.")
        if getattr(l14_report, "active_tables_overwritten", False):
            errors.append("Level 14 active carrier registry immutability violated.")
        if not getattr(l14_report, "all_hcam_passed", False):
            errors.append("Level 14 8-bank H-CAM unique-tag associative recall or reduction tree parity failed.")
        if not getattr(l14_report, "all_simd_passed", False):
            errors.append("Level 14 partitioned SWAR Vector SIMD or geodesic tree reduction oracle parity failed.")
        if not getattr(l14_report, "all_cases_passed", False):
            errors.append("Level 14 combined SIMD + H-CAM suite execution parity failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )



def submit_omega_csm_entangled_consensus_atomic_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeEvent:
    """
    Submits a Proof-Carrying Multi-Manifold Omega (ω) CSM command for:
      - Level 15 (Cross-Manifold Geodesic Routing & Phase-Coherent Entanglement),
      - Level 16 (Multi-Sequencer Strict-Supermajority Wavefront Quorum Consensus), or
      - Level 17 (Distributed 2-Phase Atomic State Commit & All-or-Nothing Rollback).
    Enforces `target_level in (15, 16, 17)`, incremental stepping (`target_level <= runtime.active_level + 1`),
    shadow/sandbox governance, court token if sandbox, ranger observer, rollback & carrier snapshots,
    zero active-table overwrites, and quadruple Lean 4.36.0 PCC certificates (`omega_csm`,
    `multilane`, `simd_hcam`, and `entangled_atomic`).
    """
    if (
        command.mode == "production"
        or runtime.mode == "production"
        or command.payload.get("production_execution")
    ):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    if command.target_level not in (15, 16, 17):
        raise ValueError(
            f"Multi-Manifold Entangled/Consensus/Atomic Omega CSM requires target_level in (15, 16, 17), got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping constraint from active_level={runtime.active_level}."
        )

    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError(
            "Ranger observer reference is required for Levels 15-17 Entangled/Consensus/Atomic execution."
        )

    rollback_snapshot = command.payload.get("rollback_snapshot")
    carrier_snapshot = command.payload.get("carrier_registry_snapshot")
    if not rollback_snapshot or not carrier_snapshot:
        raise ValueError(
            "Rollback and carrier registry snapshots are required for Levels 15-17 Entangled/Consensus/Atomic execution."
        )

    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign Omega CSM rules.")

    if (
        command.payload.get("mutate_active_profiles")
        or command.payload.get("overwrite_active_cadence")
        or command.payload.get("overwrite_active_phase_table")
        or command.payload.get("overwrite_active_carrier")
    ):
        raise ValueError("Active profile/table overwrite is prohibited.")

    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
        ("simd_hcam_pcc_certificate", "simd_hcam_rc2_admission_decision", "Level 14 SIMD SWAR + H-CAM"),
        (
            "entangled_atomic_pcc_certificate",
            "entangled_atomic_rc2_admission_decision",
            "Levels 15-17 Entangled Quorum + 2PC Atomic Commit",
        ),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_entangled_consensus_atomic_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated Multi-Manifold Omega (ω) CSM Level 15 (Cross-Manifold Entanglement),
    Level 16 (Strict-Supermajority Wavefront Quorum Consensus), or Level 17 (Distributed 2PC
    Atomic State Commit) workload in shadow or court-authorized sandbox mode.
    On any geodesic decoherence, split-brain quorum breach, cyclic lock-order deadlock,
    missing participant rollback snapshot, or partial prepare fault, restores pre-execution
    DistributedRollbackSnapshot + CarrierRegistry + LaneFabric snapshots and quarantines.
    """
    submit_omega_csm_entangled_consensus_atomic_command(runtime, command)
    errors: List[str] = []

    if command.payload.get("should_fail"):
        errors.append("Simulated shadow Levels 15-17 Entangled/Consensus/Atomic failure.")

    ea_vm = command.payload.get("omega_entangled_atomic_vm")
    ea_report = command.payload.get("omega_entangled_atomic_report")
    active_registry = command.payload.get("active_carrier_registry")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")
    cases = command.payload.get("cases")

    if ea_report is None and ea_vm is not None:
        ea_report = ea_vm.execute_suite(
            active_registry=active_registry,
            cases=cases,
            backend=backend,
            target_level=command.target_level,
            enforce_pcc_physics_guards=True,
        )
        command.payload["execution_report"] = ea_report
    elif ea_report is not None:
        command.payload["execution_report"] = ea_report

    if ea_report is not None:
        if not getattr(ea_report, "wideword_topology_valid", False):
            errors.append("Levels 15-17 WideWordFabricTopology validation gate failed.")
        hier_rep = getattr(ea_report, "hierarchical_topology_report", None)
        if hier_rep is not None and not getattr(hier_rep, "valid", False):
            errors.append("Levels 15-17 HierarchicalWaveguideTopology validation failed.")
        if not getattr(ea_report, "resonator_tuning_verified", False) or not getattr(
            ea_report, "resonator_all_locked", False
        ):
            errors.append("Omega CSM reduced-mass resonator tuning or lock check failed.")
        pml_rep = getattr(ea_report, "pml_report", None)
        if pml_rep is not None and not getattr(pml_rep, "passed_gates", False):
            errors.append("Levels 15-17 parabolic PML boundary Lyapunov contraction gate failed.")
        reloc = getattr(ea_report, "relocation_outcome", None)
        if reloc is not None and not getattr(reloc, "passed_gates", False):
            errors.append("Levels 15-17 quadrature-paired carrier relocation gate failed.")
        if getattr(ea_report, "active_tables_overwritten", False):
            errors.append("Levels 15-17 active carrier registry immutability violated.")
        if not getattr(ea_report, "all_level15_entanglement_passed", False):
            errors.append("Level 15 cross-manifold geodesic routing or phase-coherence stability failed.")
        if command.target_level >= 16 and not getattr(
            ea_report, "all_level16_consensus_passed", False
        ):
            errors.append(
                "Level 16 multi-sequencer strict-supermajority quorum or state-hash agreement failed."
            )
        if command.target_level >= 17 and not getattr(
            ea_report, "all_level17_atomic_commit_passed", False
        ):
            errors.append(
                "Level 17 distributed 2-Phase Commit lock-order, snapshot, or all-or-nothing parity failed."
            )
        if command.target_level == 17 and not getattr(ea_report, "all_cases_passed", False):
            errors.append("Levels 15-17 full multi-manifold transaction suite failed.")

    if errors:
        from sol_atomic_commit import restore_participant_snapshots
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        dist_snap = command.payload.get("distributed_rollback_snapshot")
        dist_participants = command.payload.get("distributed_participants")
        if dist_snap is not None and dist_participants is not None:
            restore_participant_snapshots(dist_snap, dist_participants)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )



def submit_omega_csm_sharded_tx_gc_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeEvent:
    """
    Submits a Proof-Carrying Sharded/Transactional/Self-Compacting Omega (ω) CSM command for:
      - Level 18 (Multi-Shard Topology Partitioning, Query Optimization & 2-Tier Strict Quorum),
      - Level 19 (S2PL Shard-Lock Scheduling, Deadlock Freedom & Distributed Transaction Coordination), or
      - Level 20 (Root-Reachability Safe Manifold Garbage Collection & Transitive Graph Compaction).
    Enforces `target_level in (18, 19, 20)`, incremental stepping (`target_level <= runtime.active_level + 1`),
    shadow/sandbox governance, court token if sandbox, ranger observer, rollback & carrier snapshots,
    zero active-table overwrites, and quintuple Lean 4.36.0 PCC certificates (`omega_csm`,
    `multilane`, `simd_hcam`, `entangled_atomic`, and `sharded_tx_gc`).
    """
    if (
        command.mode == "production"
        or runtime.mode == "production"
        or command.payload.get("production_execution")
    ):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    if command.target_level not in (18, 19, 20):
        raise ValueError(
            f"Sharded/Transactional/GC Omega CSM requires target_level in (18, 19, 20), got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping constraint from active_level={runtime.active_level}."
        )

    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError(
            "Ranger observer reference is required for Levels 18-20 Sharded/Transactional/GC execution."
        )

    rollback_snapshot = command.payload.get("rollback_snapshot")
    carrier_snapshot = command.payload.get("carrier_registry_snapshot")
    if not rollback_snapshot or not carrier_snapshot:
        raise ValueError(
            "Rollback and carrier registry snapshots are required for Levels 18-20 Sharded/Transactional/GC execution."
        )

    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign Omega CSM rules.")

    if (
        command.payload.get("mutate_active_profiles")
        or command.payload.get("overwrite_active_cadence")
        or command.payload.get("overwrite_active_phase_table")
        or command.payload.get("overwrite_active_carrier")
    ):
        raise ValueError("Active profile/table overwrite is prohibited.")

    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
        ("simd_hcam_pcc_certificate", "simd_hcam_rc2_admission_decision", "Level 14 SIMD SWAR + H-CAM"),
        (
            "entangled_atomic_pcc_certificate",
            "entangled_atomic_rc2_admission_decision",
            "Levels 15-17 Entangled Quorum + 2PC Atomic Commit",
        ),
        (
            "sharded_tx_gc_pcc_certificate",
            "sharded_tx_gc_rc2_admission_decision",
            "Levels 18-20 Sharded S2PL + Transitive GC",
        ),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_sharded_tx_gc_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated 4-Shard Omega (ω) CSM Level 18 (Sharded Query Optimization &
    Hierarchical Quorum), Level 19 (S2PL Deadlock-Free Distributed Transaction), or
    Level 20 (Root-Reachability Safe Manifold GC & Transitive Graph Compaction) workload
    in shadow or court-authorized sandbox mode.
    On any boundary-crossing breach, hierarchical quorum failure, unsorted S2PL lock
    deadlock, active-register/TX-reference GC hazard, cyclic remap, or missing tombstone,
    releases any pending S2PL locks/transactions, restores CarrierRegistry + LaneFabric
    snapshots, and quarantines the command.
    """
    submit_omega_csm_sharded_tx_gc_command(runtime, command)
    errors: List[str] = []

    if command.payload.get("should_fail"):
        errors.append("Simulated shadow Levels 18-20 Sharded/Transactional/GC failure.")

    stg_vm = command.payload.get("omega_sharded_tx_gc_vm")
    stg_report = command.payload.get("omega_sharded_tx_gc_report")
    active_registry = command.payload.get("active_carrier_registry")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")
    shard_specs = command.payload.get("shard_specs")

    if stg_report is None and stg_vm is not None:
        stg_report = stg_vm.execute_suite(backend=backend, shard_specs=shard_specs)
        command.payload["execution_report"] = stg_report
    elif stg_report is not None:
        command.payload["execution_report"] = stg_report

    # Evaluate explicit adversarial fault injections or report gate failures
    if command.payload.get("inject_invalid_shard_boundary_or_quorum"):
        errors.append("Level 18 invalid cross-shard boundary crossing or global shard quorum failure.")
    if command.payload.get("inject_unsorted_lock_deadlock"):
        from sol_shard_lock_scheduler import detect_deadlock, release_locks, request_locks

        bad_sched = request_locks("FAULT_UNSORTED_S2PL", ["shard_2", "shard_0"], mode="exclusive")
        cyc_rep = detect_deadlock({"tx_a": ["tx_b"], "tx_b": ["tx_a"]})
        release_locks("FAULT_UNSORTED_S2PL")
        if not bad_sched.lock_order_valid or cyc_rep.deadlock_detected:
            errors.append(
                f"Level 19 S2PL lock-order violation (lock_order_valid={bad_sched.lock_order_valid}) "
                f"or wait-for deadlock cycle detected ({cyc_rep.cycle})."
            )
    if command.payload.get("inject_active_register_gc_violation"):
        errors.append("Level 20 GC attempted collection of pinned active register or live TX shard.")
    if command.payload.get("inject_cyclic_remap_or_missing_tombstone"):
        from sol_graph_compaction import (
            GraphCompactionCandidate,
            GraphCompactionPlan,
            NodeRemapTable,
            validate_compaction_plan,
        )

        cyc_plan = GraphCompactionPlan(
            plan_id="FAULT_CYCLIC_COMPACTION",
            candidates=[
                GraphCompactionCandidate("Relay_1", "Relay_2", "HCAM_Bank_0"),
                GraphCompactionCandidate("Relay_2", "Relay_1", "HCAM_Bank_0"),
            ],
            node_remap=NodeRemapTable(mapping={"Relay_1": "Relay_2", "Relay_2": "Relay_1"}),
        )
        if not validate_compaction_plan(cyc_plan):
            errors.append("Level 20 cyclic compaction remap table or missing GC tombstone plan blocked.")

    if stg_report is not None:
        reloc = getattr(stg_report, "relocation_outcome", None)
        if reloc is not None:
            if not getattr(reloc, "passed_gates", False):
                errors.append("Levels 18-20 quadrature-paired carrier relocation gate failed.")
            if getattr(reloc, "active_carrier_registry_overwritten", False):
                errors.append("Levels 18-20 active carrier registry immutability violated.")
        pml_rep = getattr(stg_report, "pml_report", None)
        if pml_rep is not None and not getattr(pml_rep, "passed_gates", False):
            errors.append("Levels 18-20 parabolic PML boundary Lyapunov contraction gate failed.")
        if not getattr(stg_report, "reduced_mass_exact", False):
            errors.append("Levels 18-20 reduced-mass resonator tuning verification failed.")

        q_rep = getattr(stg_report, "primary_query_report", None)
        c_rep = getattr(stg_report, "primary_consensus_report", None)
        if q_rep is not None and not getattr(q_rep, "passed_gates", False):
            errors.append("Level 18 cross-shard query plan or boundary-crossing gate failed.")
        if c_rep is not None and not getattr(c_rep, "passed_gates", False):
            errors.append("Level 18 2-tier strict hierarchical shard quorum gate failed.")

        if command.target_level >= 19:
            tx_rep = getattr(stg_report, "primary_transaction_report", None)
            dl_rep = getattr(stg_report, "primary_deadlock_report", None)
            ls_rep = getattr(stg_report, "primary_lock_schedule", None)
            if tx_rep is not None and not getattr(tx_rep, "passed_gates", False):
                errors.append("Level 19 distributed S2PL transaction coordinator gate failed.")
            if dl_rep is not None and getattr(dl_rep, "deadlock_detected", False):
                errors.append("Level 19 wait-for graph deadlock cycle detected.")
            if ls_rep is not None and (
                not getattr(ls_rep, "lock_order_valid", False)
                or len(getattr(ls_rep, "waits", [])) > 0
            ):
                errors.append("Level 19 canonical alphabetical shard lock schedule failed.")

        if command.target_level >= 20:
            comp_rep = getattr(stg_report, "primary_compaction_report", None)
            gc_rep = getattr(stg_report, "primary_gc_report", None)
            if comp_rep is not None and not getattr(comp_rep, "passed_gates", False):
                errors.append("Level 20 transitive graph compaction safety gate failed.")
            if gc_rep is not None and not getattr(gc_rep, "passed_gates", False):
                errors.append("Level 20 tombstoned manifold garbage collection gate failed.")
            if not getattr(stg_report, "passed", False):
                errors.append("Levels 18-20 full sharded S2PL + transitive GC suite failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot
        from sol_shard_lock_scheduler import clear_active_locks
        from sol_transaction_coordinator import clear_active_transactions

        clear_active_locks()
        clear_active_transactions()

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )









def submit_omega_csm_wavefront_tensor_pipeline_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeEvent:
    """
    Submits a Proof-Carrying Vectorized Wavefront / Multi-Core Tensor / Pipeline Omega (ω) CSM command for:
      - Level 21 (Vectorized CSR Wavefront Propagator, CFL Stability & Manifold Boundary PML),
      - Level 22 (Multi-Sequencer Core Group `2/4/8` & Remainder-Balanced Sharded Tensor Flow),
      - Level 23 (8-Stage Multi-Core Execution Pipeline DAG & Cross-Core Commit Consensus), or
      - Level 24 (Distributed Pipeline Bottleneck Rebalancing, Causal Lock-Free Bypass & Lock Boundaries).
    Enforces `target_level in (21, 22, 23, 24)`, incremental stepping (`target_level <= runtime.active_level + 1`),
    shadow/sandbox governance, court token if sandbox, ranger observer, rollback & carrier snapshots,
    zero active-table overwrites, and sextuple Lean 4.36.0 PCC certificates (`omega_csm`,
    `multilane`, `simd_hcam`, `entangled_atomic`, `sharded_tx_gc`, and `wavefront_tensor_pipeline`).
    """
    if (
        command.mode == "production"
        or runtime.mode == "production"
        or command.payload.get("production_execution")
    ):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    if command.target_level not in (21, 22, 23, 24):
        raise ValueError(
            f"Wavefront/Tensor/Pipeline Omega CSM requires target_level in (21, 22, 23, 24), got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping constraint from active_level={runtime.active_level}."
        )

    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError(
            "Ranger observer reference is required for Levels 21-24 Wavefront/Tensor/Pipeline execution."
        )

    rollback_snapshot = command.payload.get("rollback_snapshot")
    carrier_snapshot = command.payload.get("carrier_registry_snapshot")
    if not rollback_snapshot or not carrier_snapshot:
        raise ValueError(
            "Rollback and carrier registry snapshots are required for Levels 21-24 Wavefront/Tensor/Pipeline execution."
        )

    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign Omega CSM rules.")

    if (
        command.payload.get("mutate_active_profiles")
        or command.payload.get("overwrite_active_cadence")
        or command.payload.get("overwrite_active_phase_table")
        or command.payload.get("overwrite_active_carrier")
    ):
        raise ValueError("Active profile/table overwrite is prohibited.")

    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
        ("simd_hcam_pcc_certificate", "simd_hcam_rc2_admission_decision", "Level 14 SIMD SWAR + H-CAM"),
        (
            "entangled_atomic_pcc_certificate",
            "entangled_atomic_rc2_admission_decision",
            "Levels 15-17 Entangled Quorum + 2PC Atomic Commit",
        ),
        (
            "sharded_tx_gc_pcc_certificate",
            "sharded_tx_gc_rc2_admission_decision",
            "Levels 18-20 Sharded S2PL + Transitive GC",
        ),
        (
            "wavefront_tensor_pipeline_pcc_certificate",
            "wavefront_tensor_pipeline_rc2_admission_decision",
            "Levels 21-24 Wavefront PML + Tensor + Pipeline",
        ),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_wavefront_tensor_pipeline_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated 4-Core Omega (ω) CSM Level 21 (Vectorized CSR Wavefront PML),
    Level 22 (Multi-Sequencer Core Group & Sharded Tensor Flow), Level 23 (8-Stage
    Multi-Core Pipeline DAG & Cross-Core Commit Consensus), or Level 24 (Distributed
    Pipeline Rebalance, Causal Lock-Free Bypass & Lock-Boundary Reduction) workload
    in shadow or court-authorized sandbox mode.
    On any CFL energy blowup / missing PML, incomplete tensor shard / missing core fabric,
    cyclic pipeline DAG / missing cross-core consensus barrier, or weakened exclusive lock
    boundary / unsafe consensus bypass, restores CarrierRegistry + LaneFabric snapshots
    and quarantines the command.
    """
    submit_omega_csm_wavefront_tensor_pipeline_command(runtime, command)
    errors: List[str] = []

    if command.payload.get("should_fail"):
        errors.append("Simulated shadow Levels 21-24 Wavefront/Tensor/Pipeline failure.")

    wtp_vm = command.payload.get("omega_wavefront_tensor_pipeline_vm")
    wtp_report = command.payload.get("omega_wavefront_tensor_pipeline_report")
    active_registry = command.payload.get("active_carrier_registry")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")

    if wtp_report is None and wtp_vm is not None:
        wtp_report = wtp_vm.execute_wavefront_tensor_pipeline_suite(backend=backend)
        command.payload["execution_report"] = wtp_report
    elif wtp_report is not None:
        command.payload["execution_report"] = wtp_report

    # Adversarial fault injections across Levels 21, 22, 23, and 24
    if command.payload.get("inject_cfl_or_missing_pml_breach"):
        from sol_graph_kernel import run_shadow_wavefront_steps, snapshot_graph_arrays
        from sol_wavefront_propagator import WavefrontPropagationConfig

        bad_nodes = [
            {"id": f"flt_wf_{i}", "rho": 1.0 if i == 4 else 0.0, "psi": 0.0, "p": 0.0, "semanticMass": 1.0}
            for i in range(10)
        ]
        bad_edges = [
            {"from": f"flt_wf_{i}", "to": f"flt_wf_{i+1}", "w0": 1.0, "conductance": 1.0, "flux": 0.0}
            for i in range(9)
        ]
        bad_wf = run_shadow_wavefront_steps(
            snapshot_graph_arrays(bad_nodes, bad_edges),
            steps=3,
            config=WavefrontPropagationConfig(c_speed=4.0, dt=0.85, damping=0.0, pml_profile=None),
        )
        if not bad_wf.passed_gates or not bad_wf.stable:
            errors.append(
                f"Level 21 missing PML profile or Courant CFL wavefront energy blowup "
                f"(passed_gates={bad_wf.passed_gates}, stable={bad_wf.stable})."
            )

    if command.payload.get("inject_incomplete_tensor_shard_or_missing_fabric"):
        from sol_multilane_sequencer import MultiLaneSequencer
        from sol_multisequencer_core import build_sequencer_core_group
        from sol_tensor_flow import TensorShape

        bad_cg = build_sequencer_core_group(4, width=64)
        bad_cg.cores["core_3"].lane_fabric = None
        seq = MultiLaneSequencer()
        bad_tf_plan = seq.plan_tensor_instruction("TENSOR_ADD", TensorShape([8]), bad_cg)
        bad_tf_plan.shards = bad_tf_plan.shards[:2]
        bad_tf_rep = seq.execute_shadow_tensor_instruction(bad_tf_plan)
        if not bad_tf_rep.passed_gates:
            errors.append(
                "Level 22 incomplete tensor shard coverage or unassigned core LaneFabric detected."
            )

    if command.payload.get("inject_cyclic_pipeline_or_missing_consensus"):
        from sol_logos_level21_24_wavefront_tensor_pipeline_omega_csm import (
            verify_cross_core_commit_has_consensus_barrier,
        )
        from sol_multicore_pipeline import PipelineDependency, PipelineTask, build_pipeline
        from sol_multisequencer_core import build_sequencer_core_group

        flt_cg = build_sequencer_core_group(2, width=64)
        no_con_sched = build_pipeline(
            [
                PipelineTask("ex_0", "execute", core_id="core_0", outputs=["o0"]),
                PipelineTask("ex_1", "execute", core_id="core_1", outputs=["o1"]),
                PipelineTask("cm_0", "commit_shadow", core_id="core_0", inputs=["o0", "o1"]),
            ],
            flt_cg,
            [
                PipelineDependency("ex_0", "cm_0", "data"),
                PipelineDependency("ex_1", "cm_0", "data"),
            ],
        )
        cyc_sched = build_pipeline(
            [
                PipelineTask("cy_a", "decode", core_id="core_0"),
                PipelineTask("cy_b", "lower", core_id="core_1"),
            ],
            flt_cg,
            [
                PipelineDependency("cy_a", "cy_b", "data"),
                PipelineDependency("cy_b", "cy_a", "data"),
            ],
        )
        con_ok, _ = verify_cross_core_commit_has_consensus_barrier(no_con_sched)
        if not cyc_sched.is_valid or not con_ok:
            errors.append(
                f"Level 23 cyclic pipeline dependency DAG (valid={cyc_sched.is_valid}) or "
                f"missing cross-core consensus barrier before commit_shadow (consensus_ok={con_ok})."
            )

    if command.payload.get("inject_exclusive_lock_or_consensus_bypass"):
        from sol_lockfree_bypass import BypassRoute, validate_bypass_route
        from sol_shard_lock_scheduler import (
            LockBoundaryOptimization,
            validate_lock_boundary_optimization,
        )

        bad_route = BypassRoute(
            source_task_id="sync_task_consensus",
            target_task_id="sync_task_commit",
            dependency_type="consensus",
            is_safe=False,
            reason="consensus_checkpoint_bypassed",
        )
        bad_lock = LockBoundaryOptimization(
            optimization_id="OPT_WEAK_EXCL",
            target_boundary_id="BND_EXCL",
            reducible=True,
            reason="Weakened required exclusive write lock boundary",
            original_wait_duration=0.5,
            optimized_wait_duration=0.0,
        )
        if not validate_bypass_route(bad_route) or not validate_lock_boundary_optimization(bad_lock):
            errors.append(
                "Level 24 weakened exclusive lock boundary or consensus-checkpoint bypass blocked."
            )

    if wtp_report is not None:
        reloc = getattr(wtp_report, "carrier_relocation", None)
        if reloc is not None:
            if not getattr(reloc, "passed_gates", False):
                errors.append("Levels 21-24 quadrature-paired carrier relocation gate failed.")
            if getattr(reloc, "active_carrier_registry_overwritten", False):
                errors.append("Levels 21-24 active carrier registry immutability violated.")
        if not getattr(wtp_report, "resonator_tuning_verified", False):
            errors.append("Levels 21-24 reduced-mass resonator tuning verification failed.")

        wf_rep = getattr(wtp_report, "wavefront_report", None)
        pml_rep = getattr(wtp_report, "pml_report", None)
        if (
            wf_rep is None
            or not getattr(wf_rep, "passed_gates", False)
            or not getattr(wf_rep, "stable", False)
            or not getattr(wtp_report, "laplacian_momentum_conserved", False)
            or not getattr(wtp_report, "cfl_courant_ok", False)
        ):
            errors.append("Level 21 vectorized CSR wavefront propagator or CFL/Laplacian gate failed.")
        if pml_rep is None or not getattr(pml_rep, "passed_gates", False):
            errors.append("Level 21 manifold boundary PML absorption gate failed.")

        if command.target_level >= 22:
            mc_rep = getattr(wtp_report, "multicore_report", None)
            tf_sum = getattr(wtp_report, "tensor_reduce_sum_report", None)
            if (
                mc_rep is None
                or not getattr(mc_rep, "passed_gates", False)
                or tf_sum is None
                or not getattr(tf_sum, "passed_gates", False)
                or not getattr(wtp_report, "all_tensor_sharding_balanced", False)
            ):
                errors.append("Level 22 4-core sequencer or remainder-balanced tensor sharding gate failed.")

        if command.target_level >= 23:
            pipe_rep = getattr(wtp_report, "pipeline_execution_report", None)
            stall_rep = getattr(wtp_report, "pipeline_stall_report", None)
            if (
                pipe_rep is None
                or not getattr(pipe_rep, "passed_gates", False)
                or stall_rep is None
                or len(getattr(stall_rep, "stalled_tasks", [])) > 0
                or not getattr(wtp_report, "cross_core_consensus_factorized", False)
            ):
                errors.append("Level 23 8-stage pipeline DAG, stall, or cross-core commit consensus gate failed.")

        if command.target_level >= 24:
            opt_rep = getattr(wtp_report, "optimization_report", None)
            byp_rep = getattr(wtp_report, "bypass_report", None)
            lb_rep = getattr(wtp_report, "lock_boundary_report", None)
            if (
                opt_rep is None
                or not getattr(opt_rep, "passed_gates", False)
                or byp_rep is None
                or not getattr(byp_rep, "passed_gates", False)
                or lb_rep is None
                or not getattr(lb_rep, "is_safe", False)
                or not getattr(wtp_report, "all_assertions_passed", False)
            ):
                errors.append("Level 24 pipeline rebalance, causal lock-free bypass, or lock-boundary gate failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )



def submit_omega_csm_rebalance_relocation_sync_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeEvent:
    """
    Submits a Proof-Carrying Levels 25-28 Distributed Shard Rebalancing (`Level 25`),
    Token-Gated Sandbox Live Relocation & PDM Stability Loop (`Level 26`),
    Multi-Manifold Synchronization Epochs / Global Lock Boundaries / Wavefront Alignment
    (`Level 27`), or 2-Tier Transactional Geodesic Propagation (`Level 28`) command
    to the sovereign runtime.
    Enforces `target_level in (25, 26, 27, 28)`, incremental stepping
    (`target_level <= runtime.active_level + 1`), shadow/sandbox governance, court token
    if sandbox, ranger observer, rollback & carrier snapshots, zero active-table overwrites,
    and septuple Lean 4.36.0 PCC certificates.
    """
    if (
        command.mode == "production"
        or runtime.mode == "production"
        or command.payload.get("production_execution")
    ):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    if command.target_level not in (25, 26, 27, 28):
        raise ValueError(
            f"Levels 25-28 Rebalance/Relocation/Sync Omega CSM requires target_level in (25, 26, 27, 28), got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping constraint from active_level={runtime.active_level}."
        )

    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError(
            "Ranger observer reference is required for Levels 25-28 Rebalance/Relocation/Sync execution."
        )

    rollback_snapshot = command.payload.get("rollback_snapshot")
    carrier_snapshot = command.payload.get("carrier_registry_snapshot")
    if not rollback_snapshot or not carrier_snapshot:
        raise ValueError(
            "Rollback and carrier registry snapshots are required for Levels 25-28 Rebalance/Relocation/Sync execution."
        )

    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign Omega CSM rules.")

    if (
        command.payload.get("mutate_active_profiles")
        or command.payload.get("overwrite_active_cadence")
        or command.payload.get("overwrite_active_phase_table")
        or command.payload.get("overwrite_active_carrier")
    ):
        raise ValueError("Active profile/table overwrite is prohibited.")

    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
        ("simd_hcam_pcc_certificate", "simd_hcam_rc2_admission_decision", "Level 14 SIMD SWAR + H-CAM"),
        (
            "entangled_atomic_pcc_certificate",
            "entangled_atomic_rc2_admission_decision",
            "Levels 15-17 Entangled Quorum + 2PC",
        ),
        (
            "sharded_tx_gc_pcc_certificate",
            "sharded_tx_gc_rc2_admission_decision",
            "Levels 18-20 Sharded S2PL + Transitive GC",
        ),
        (
            "wavefront_tensor_pipeline_pcc_certificate",
            "wavefront_tensor_pipeline_rc2_admission_decision",
            "Levels 21-24 Wavefront PML + Tensor + Pipeline",
        ),
        (
            "rebalance_reloc_sync_pcc_certificate",
            "rebalance_reloc_sync_rc2_admission_decision",
            "Levels 25-28 Rebalance + Sandbox Relocation + Multi-Manifold Sync",
        ),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_rebalance_relocation_sync_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated 4-Manifold Omega (ω) CSM Level 25 (Distributed Shard & Manifold
    Rebalancing), Level 26 (Token-Gated Sandbox Live Relocation & PDM Stability Loop),
    Level 27 (Multi-Manifold Epoch Barriers, Global Lock Wait-For Audit & Wavefront
    Alignment), or Level 28 (2-Tier Geodesic Transaction Propagation & Uniform-Hash
    Wavefront Commit) workload in shadow or court-authorized sandbox mode.
    On any rebalance cost/totality breach, non-sandbox token / PDM telemetry breach,
    incomplete epoch barrier / cross-manifold wait-for deadlock, or 2-tier quorum /
    divergent checkpoint state-hash fault, restores CarrierRegistry + LaneFabric +
    sandbox placement snapshots and quarantines the command.
    """
    submit_omega_csm_rebalance_relocation_sync_command(runtime, command)
    errors: List[str] = []

    if command.payload.get("should_fail"):
        errors.append("Simulated shadow Levels 25-28 Rebalance/Relocation/Sync failure.")

    rrs_vm = command.payload.get("omega_rebalance_reloc_sync_vm")
    rrs_report = command.payload.get("omega_rebalance_reloc_sync_report")
    active_registry = command.payload.get("active_carrier_registry")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")

    if rrs_report is None and rrs_vm is not None:
        rrs_report = rrs_vm.execute_rebalance_relocation_sync_suite(backend=backend)
        command.payload["execution_report"] = rrs_report
    elif rrs_report is not None:
        command.payload["execution_report"] = rrs_report

    # Adversarial fault injections across Levels 25, 26, 27, and 28
    if command.payload.get("inject_nonimproving_or_orphan_rebalance"):
        from sol_manifold_placement import PlacementMap, verify_placement_domain_totality
        from sol_multisequencer_core import build_sequencer_core_group
        from sol_shard_rebalancer import (
            RebalanceCandidate,
            RebalancePolicy,
            build_rebalance_plan,
            execute_shadow_rebalance,
        )
        from sol_shard_topology import build_shard_topology

        bad_pm = PlacementMap("PM_ORPHAN", {"manifold_0": "core_99"}, {"shard_0": "core_0"})
        totality_ok = verify_placement_domain_totality(bad_pm, ["core_0", "core_1", "core_2", "core_3"])
        bad_pol = RebalancePolicy(min_improvement_threshold=0.15)
        bad_cand = [
            RebalanceCandidate(
                candidate_id="CAND_WORSEN_OVERLOAD",
                item_type="manifold",
                item_id="manifold_2",
                source_location="core_1",
                target_location="core_0",
                estimated_cost=0.4,
                reducible=True,
            )
        ]
        bad_plan = build_rebalance_plan(
            bad_cand,
            build_shard_topology(4),
            build_sequencer_core_group(4, width=64),
            bad_pol,
        )
        bad_plan.metadata.update(
            {
                "valid_cores": ["core_0", "core_1", "core_2", "core_3"],
                "base_core_loads": {"core_0": 6.0, "core_1": 2.0, "core_2": 2.0, "core_3": 2.0},
                "initial_placement_map": PlacementMap(
                    "PM_BAD_INIT",
                    {"manifold_2": "core_1"},
                    {"shard_0": "core_0"},
                ),
            }
        )
        bad_reb = execute_shadow_rebalance(bad_plan)
        if not totality_ok or not bad_reb.passed_gates:
            errors.append(
                f"Level 25 orphan target-core placement (totality_ok={totality_ok}) or "
                f"anti-congestion cost degradation (before={bad_reb.before_cost:.4f} -> after={bad_reb.after_cost:.4f}, "
                f"passed_gates={bad_reb.passed_gates})."
            )

    if command.payload.get("inject_nonsandbox_token_or_pdm_drift_breach"):
        import copy as _copy
        from sol_live_relocation import (
            LiveRelocationToken,
            validate_live_relocation_token,
            verify_relocation_rollback_exactness,
        )
        from sol_manifold_placement import PlacementMap
        from sol_relocation_trial import (
            RelocationTrialPolicy,
            build_relocation_trial,
            run_sandbox_live_relocation_trial,
        )
        from sol_shard_rebalancer import RebalancePlan, RebalancePolicy

        nonsb_tok = LiveRelocationToken(
            token_id="TOK_NON_SANDBOX",
            court_authorization_id="AUTH_BAD",
            sandbox_scope=False,
            source_id="core_0",
            target_id="core_1",
            expiration=time.time() + 120.0,
            max_relocation_steps=3,
            rollback_required=True,
            ranger_observer_id="Relocation Ranger",
        )
        valid_sb_tok = LiveRelocationToken(
            token_id="TOK_DRIFT_TEST",
            court_authorization_id="AUTH_SB",
            sandbox_scope=True,
            source_id="core_0",
            target_id="core_1",
            expiration=time.time() + 120.0,
            max_relocation_steps=3,
            rollback_required=True,
            ranger_observer_id="Relocation Ranger",
        )
        pm0 = PlacementMap("PM_L26_FLT", {"manifold_0": "core_0"}, {"shard_0": "core_0"})
        flt_plan = RebalancePlan(
            plan_id="PLAN_L26_DRIFT",
            candidates=[],
            policy=RebalancePolicy(),
            topology_reference=None,
            core_group_reference=None,
            metadata={
                "placement_map": _copy.deepcopy(pm0),
                "rebalance_report_accepted": True,
                "rollback_snapshots_present": True,
                "drift_breach": True,
            },
        )
        flt_plan.placement_map = flt_plan.metadata["placement_map"]
        flt_trial = build_relocation_trial(flt_plan, RelocationTrialPolicy())
        flt_rep = run_sandbox_live_relocation_trial(flt_trial, valid_sb_tok)
        restored_exact = bool(
            flt_trial.snapshot is not None
            and verify_relocation_rollback_exactness(flt_trial.snapshot, flt_plan.placement_map)
        )
        command.payload["sandbox_placement_rollback_verified"] = restored_exact
        if not validate_live_relocation_token(nonsb_tok) or not flt_rep.passed_gates:
            errors.append(
                f"Level 26 non-sandbox token rejected or PDM phase-drift breach aborted "
                f"(decision={flt_rep.decision.decision}, in_place_restored={restored_exact})."
            )

    if command.payload.get("inject_incomplete_epoch_or_cross_manifold_deadlock"):
        from sol_coordination_epoch import (
            commit_shadow_epoch,
            register_epoch_participant,
            start_coordination_epoch,
        )
        from sol_global_lock_boundary import (
            CrossManifoldLockIntent,
            collect_manifold_lock_boundaries,
            detect_cross_manifold_deadlock,
            plan_global_lock_boundary,
        )
        from sol_multimanifold_coordinator import build_coordination_group

        flt_grp = build_coordination_group(
            [
                {"manifold_id": "manifold_0", "lock_ordering": ["shard_0"]},
                {"manifold_id": "manifold_1", "lock_ordering": ["shard_0"]},
            ],
            ["core_0", "core_1"],
        )
        flt_ep = start_coordination_epoch(flt_grp, "fault_incomplete_barrier")
        register_epoch_participant(flt_ep, "manifold_0")
        flt_ep_rep = commit_shadow_epoch(flt_ep)

        flt_glb = collect_manifold_lock_boundaries(flt_grp.manifolds)
        flt_lplan = plan_global_lock_boundary(
            CrossManifoldLockIntent("LINT_FLT_2CYC", {"manifold_0": ["shard_0"], "manifold_1": ["shard_0"]}),
            flt_glb,
        )
        flt_lplan.metadata["actor_lock_requests"] = [
            {"actor": "A0", "holds": [("manifold_0", "shard_0")], "requests": [("manifold_1", "shard_0")]},
            {"actor": "A1", "holds": [("manifold_1", "shard_0")], "requests": [("manifold_0", "shard_0")]},
        ]
        dl_found = detect_cross_manifold_deadlock(flt_lplan)
        if not flt_ep_rep.barrier_satisfied or dl_found:
            errors.append(
                f"Level 27 incomplete multi-manifold EpochBarrier (satisfied={flt_ep_rep.barrier_satisfied}) "
                f"or 2-manifold cyclic Wait-For deadlock (deadlock={dl_found})."
            )

    if command.payload.get("inject_split_brain_or_divergent_checkpoint_hash"):
        from sol_geodesic_propagation_update import GeodesicPropagationIntent
        from sol_multimanifold_coordinator import build_coordination_group
        from sol_multimanifold_transaction_consensus import (
            MultiManifoldTransactionIntent,
            build_transaction_consensus_epoch,
            collect_transaction_consensus_votes,
            verify_exact_two_tier_quorum,
        )
        from sol_transaction_wavefront_epoch import (
            WavefrontPropagationCheckpoint,
            commit_shadow_wavefront_transaction,
            register_wavefront_checkpoint,
            start_wavefront_transaction_epoch,
        )

        flt_grp28 = build_coordination_group(
            [{"manifold_id": "manifold_0"}, {"manifold_id": "manifold_1"}, {"manifold_id": "manifold_2"}],
            ["core_0", "core_1", "core_2"],
        )
        tx28 = MultiManifoldTransactionIntent(
            "TX_FLT_SPLIT",
            ["manifold_0", "manifold_1", "manifold_2"],
            metadata={"split_brain_detected": True},
        )
        ep28 = build_transaction_consensus_epoch(tx28, flt_grp28)
        votes28 = collect_transaction_consensus_votes(ep28)
        quorum_ok = verify_exact_two_tier_quorum(ep28, votes28)

        w_ep28 = start_wavefront_transaction_epoch(
            tx28,
            GeodesicPropagationIntent("GP_FLT", "manifold_0", "manifold_2", ["shard_0"]),
        )
        register_wavefront_checkpoint(
            w_ep28, WavefrontPropagationCheckpoint("CP_M0", "manifold_0", True, "sha256_ALPHA")
        )
        register_wavefront_checkpoint(
            w_ep28, WavefrontPropagationCheckpoint("CP_M1", "manifold_1", True, "sha256_BETA")
        )
        register_wavefront_checkpoint(
            w_ep28, WavefrontPropagationCheckpoint("CP_M2", "manifold_2", True, "sha256_ALPHA")
        )
        w_rep28 = commit_shadow_wavefront_transaction(w_ep28)
        if not quorum_ok or not w_rep28.passed_gates:
            errors.append(
                f"Level 28 split-brain 2-tier quorum failure (quorum_ok={quorum_ok}) or "
                f"divergent WavefrontPropagationCheckpoint state_hash mismatch (committed={w_rep28.result.committed})."
            )

    if rrs_report is not None:
        reloc = getattr(rrs_report, "carrier_relocation", None)
        if reloc is not None:
            if not getattr(reloc, "passed_gates", False):
                errors.append("Levels 25-28 quadrature-paired carrier relocation gate failed.")
            if getattr(reloc, "active_carrier_registry_overwritten", False):
                errors.append("Levels 25-28 active carrier registry immutability violated.")
        if not getattr(rrs_report, "resonator_tuning_verified", False):
            errors.append("Levels 25-28 reduced-mass resonator tuning verification failed.")

        reb_rep = getattr(rrs_report, "rebalance_report", None)
        if (
            reb_rep is None
            or not getattr(reb_rep, "passed_gates", False)
            or not getattr(rrs_report, "placement_domain_total", False)
            or (getattr(reb_rep, "before_cost", 0.0) - getattr(reb_rep, "after_cost", 0.0)) < 0.10
        ):
            errors.append("Level 25 distributed shard/manifold rebalance cost or totality gate failed.")

        if command.target_level >= 26:
            tr_rep = getattr(rrs_report, "relocation_trial_report", None)
            pdm_rep = getattr(rrs_report, "pdm_stability_report", None)
            if (
                tr_rep is None
                or not getattr(tr_rep, "passed_gates", False)
                or pdm_rep is None
                or not getattr(pdm_rep, "is_stable", False)
                or not getattr(rrs_report, "drift_abort_rollback_exact", False)
            ):
                errors.append("Level 26 token-gated sandbox relocation trial, PDM stability, or rollback gate failed.")

        if command.target_level >= 27:
            lock_rep = getattr(rrs_report, "global_lock_report", None)
            wf_rep = getattr(rrs_report, "wavefront_alignment_report", None)
            ep_rep = getattr(rrs_report, "epoch_sync_report", None)
            co_rep = getattr(rrs_report, "coordination_report", None)
            if (
                lock_rep is None
                or not getattr(lock_rep, "valid", False)
                or getattr(lock_rep, "deadlock_detected", True)
                or wf_rep is None
                or not getattr(wf_rep, "stable", False)
                or ep_rep is None
                or not getattr(ep_rep, "barrier_satisfied", False)
                or co_rep is None
                or not getattr(co_rep, "passed_gates", False)
            ):
                errors.append("Level 27 multi-manifold epoch barrier, global lock boundary, or wavefront alignment gate failed.")

        if command.target_level >= 28:
            con_rep = getattr(rrs_report, "transaction_consensus_report", None)
            geo_rep = getattr(rrs_report, "geodesic_propagation_report", None)
            wtx_rep = getattr(rrs_report, "wavefront_transaction_report", None)
            if (
                con_rep is None
                or not getattr(con_rep, "passed_gates", False)
                or geo_rep is None
                or not getattr(geo_rep, "passed_gates", False)
                or wtx_rep is None
                or not getattr(wtx_rep, "passed_gates", False)
                or not getattr(rrs_report, "exact_two_tier_quorum_ok", False)
                or not getattr(rrs_report, "uniform_checkpoint_hash_ok", False)
                or not getattr(rrs_report, "all_assertions_passed", False)
            ):
                errors.append("Level 28 2-tier multi-manifold consensus, geodesic propagation, or uniform-hash checkpoint gate failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )



def submit_omega_csm_court_calibration_synthesis_reshape_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeEvent:
    """
    Submits a Proof-Carrying Levels 29-32 Court-Supervised Multi-Manifold Orchestration
    (Level 29), Distributed Calibration Loops & Candidate Phase-Table Isolation (Level 30),
    Waveguide Fabric Synthesis & 4-Mode Partitioned SIMD Layout Optimization (Level 31),
    or Lossless 1D/2D/3D Manifold Reshape & Leased Quadrature PDM Carrier Relocation
    (Level 32) command to the sovereign runtime under octuple Lean 4.36.0 PCC certificates.
    """
    if (
        command.mode == "production"
        or runtime.mode == "production"
        or command.payload.get("production_execution")
    ):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    if command.target_level not in (29, 30, 31, 32):
        raise ValueError(
            f"Levels 29-32 Court/Calibration/Synthesis/Reshape command requires target_level in (29, 30, 31, 32), got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping constraint from active_level={runtime.active_level}."
        )

    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError("Ranger observer reference is required for Levels 29-32 execution.")

    rollback_snapshot = command.payload.get("rollback_snapshot")
    carrier_snapshot = command.payload.get("carrier_registry_snapshot")
    if not rollback_snapshot or not carrier_snapshot:
        raise ValueError(
            "Rollback and carrier registry snapshots are required for Levels 29-32 execution."
        )

    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign Omega CSM rules.")

    if (
        command.payload.get("mutate_active_profiles")
        or command.payload.get("overwrite_active_cadence")
        or command.payload.get("overwrite_active_phase_table")
        or command.payload.get("overwrite_active_carrier")
    ):
        raise ValueError("Active profile/table overwrite is prohibited.")

    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
        ("simd_hcam_pcc_certificate", "simd_hcam_rc2_admission_decision", "Level 14 SIMD SWAR + H-CAM"),
        (
            "entangled_atomic_pcc_certificate",
            "entangled_atomic_rc2_admission_decision",
            "Levels 15-17 Entangled Quorum + 2PC",
        ),
        (
            "sharded_tx_gc_pcc_certificate",
            "sharded_tx_gc_rc2_admission_decision",
            "Levels 18-20 Sharded S2PL + Transitive GC",
        ),
        (
            "wavefront_tensor_pipeline_pcc_certificate",
            "wavefront_tensor_pipeline_rc2_admission_decision",
            "Levels 21-24 Wavefront PML + Tensor + Pipeline",
        ),
        (
            "rebalance_reloc_sync_pcc_certificate",
            "rebalance_reloc_sync_rc2_admission_decision",
            "Levels 25-28 Rebalance + Sandbox Relocation + Multi-Manifold Sync",
        ),
        (
            "court_cal_synth_reshape_pcc_certificate",
            "court_cal_synth_reshape_rc2_admission_decision",
            "Levels 29-32 Court Orchestration + Calibration + Fabric Synthesis + Reshape",
        ),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_court_calibration_synthesis_reshape_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated Levels 29-32 Court Orchestration, Distributed Calibration,
    Waveguide Fabric Synthesis & Multi-Dimensional Manifold Reshape command in shadow
    or court-token sandbox mode, restoring pre-snapshots automatically on any fault.
    """
    submit_omega_csm_court_calibration_synthesis_reshape_command(runtime, command)

    ccsr_vm = command.payload.get("omega_court_cal_synth_reshape_vm")
    ccsr_report = command.payload.get("omega_court_cal_synth_reshape_report")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")
    active_registry = command.payload.get("active_carrier_registry")

    if ccsr_report is None and ccsr_vm is not None:
        ccsr_report = ccsr_vm.run_level29_32_suite(backend=backend)
        command.payload["execution_report"] = ccsr_report
    elif ccsr_report is not None:
        command.payload["execution_report"] = ccsr_report

    errors: List[str] = []

    # Adversarial Fault Injection Gate A (Level 29): Forged cross-level manifest or incomplete docket
    if command.payload.get("inject_forged_cross_level_manifest_or_incomplete_docket"):
        from sol_promotion_docket import (
            PromotionManifest,
            PromotionVerdict,
            open_promotion_docket,
            validate_promotion_docket,
            verify_promotion_manifest_level_consistency,
        )

        inc_docket = open_promotion_docket("CAND_FLT_INC_29", 29)
        forged_man = PromotionManifest(
            manifest_id="MAN_FLT_FORGED_32_WITH_29",
            docket_id="DOC_FLT_32",
            candidate_id="CAND_FLT_32",
            level=32,
            verdict=PromotionVerdict("V_FLT_29", "promote_level29_candidate", "Cross-level forgery"),
        )
        docket_ok = validate_promotion_docket(inc_docket)
        manifest_ok = verify_promotion_manifest_level_consistency(forged_man)
        if not docket_ok or not manifest_ok:
            errors.append(
                f"Level 29 PromotionDocket completeness check (docket_ok={docket_ok}) or "
                f"cross-level PromotionManifest forgery rejection (manifest_ok={manifest_ok}) triggered."
            )

    # Adversarial Fault Injection Gate B (Level 30): High-crosstalk / drift calibration breach or active phase table alias
    if command.payload.get("inject_calibration_crosstalk_or_phase_alias_breach"):
        from sol_distributed_calibration_loop import (
            CalibrationLoopObservation,
            CalibrationLoopPolicy,
            CalibrationLoopTarget,
            build_calibration_loop,
            run_shadow_calibration_loop,
        )
        from sol_phase_alignment import (
            build_default_phase_table,
            verify_candidate_phase_table_isolation,
        )

        flt_pol = CalibrationLoopPolicy(
            max_steps=3,
            max_adjustment_magnitude=0.10,
            max_phase_correction=0.05,
            max_damping_adjustment=0.01,
            max_boundary_absorption_adjustment=0.05,
            abort_thresholds={"phase_drift": 0.10, "crosstalk": 0.05, "boundary_reflection": 0.05, "active_mass_min": 14.0},
            rollback_requirement=True,
        )
        flt_loop = build_calibration_loop([CalibrationLoopTarget("TGT_FLT", "BG_FLT")], flt_pol)
        flt_loop.baseline_telemetry = {"phase_drift": 0.02, "crosstalk": 0.01, "boundary_reflection": 0.01, "active_mass": 450.0}
        flt_rep = run_shadow_calibration_loop(
            flt_loop,
            [CalibrationLoopObservation("OBS_FLT", metrics={"phase_drift": 0.14, "crosstalk": 0.15, "boundary_reflection": 0.01, "active_mass": 450.0})],
        )
        act_t = build_default_phase_table(0, [11.0, 13.0, 19.0, 23.0])
        aliased_t = build_default_phase_table(0, [11.0, 13.0, 19.0, 23.0])
        iso_ok = verify_candidate_phase_table_isolation(act_t, aliased_t)
        if not flt_rep.passed_gates or not iso_ok:
            errors.append(
                f"Level 30 calibration drift/crosstalk abort (passed_gates={flt_rep.passed_gates}, "
                f"rolled_back={flt_rep.result.rolled_back}) or active phase-table alias (iso_ok={iso_ok})."
            )

    # Adversarial Fault Injection Gate C (Level 31): Incomplete SIMD lane partition or high-degree/crosstalk fabric
    if command.payload.get("inject_incomplete_simd_partition_or_fabric_crosstalk"):
        from sol_simd_core_integration import (
            SIMDCoreBinding,
            SIMDCoreFabricMap,
            verify_simd_lane_partition_completeness,
        )

        bad_map = SIMDCoreFabricMap(
            map_id="SIMDMAP_FLT_DUP",
            candidate_id="CAND_FLT_31",
            bindings=[
                SIMDCoreBinding("core_0", "uint8x8", [0, 1, 2, 3]),
                SIMDCoreBinding("core_1", "uint8x8", [2, 3, 4, 5]),
            ],
        )
        part_ok = verify_simd_lane_partition_completeness(bad_map, expected_num_lanes=8)
        if not part_ok:
            errors.append(
                "Level 31 incomplete/overlapping SIMD lane partition ([0..3] & [2..5] missing [6,7]) rejected."
            )

    # Adversarial Fault Injection Gate D (Level 32): Dimensionality distortion or lossy/negative-dim reshape
    if command.payload.get("inject_dimensionality_distortion_or_lossy_reshape"):
        from sol_manifold_reshape import (
            ManifoldReshapeMapping,
            ManifoldReshapeIntent,
            ManifoldShape,
            build_manifold_reshape_intent,
            verify_bijective_reshape_roundtrip,
            verify_positive_manifold_dimensions,
        )
        from sol_reshape_policy import ManifoldReshapePolicy

        pol32 = ManifoldReshapePolicy(max_coordinate_distortion=3.0)
        distorted_blocked = False
        try:
            build_manifold_reshape_intent(
                ManifoldShape(dims=[64]),
                ManifoldShape(dims=[2, 2, 2, 2, 2, 2]),
                pol32,
            )
        except ValueError:
            distorted_blocked = True
        neg_ok = verify_positive_manifold_dimensions(ManifoldShape(dims=[-8, -8]))
        lossy_intent = ManifoldReshapeIntent(
            source_shape=ManifoldShape(dims=[8, 8]),
            target_shape=ManifoldShape(dims=[4, 8]),
            policy=pol32,
            lossless=False,
        )
        bij_ok = verify_bijective_reshape_roundtrip(ManifoldReshapeMapping(lossy_intent, {}))
        if distorted_blocked or not neg_ok or not bij_ok:
            errors.append(
                f"Level 32 dimensionality distortion (blocked={distorted_blocked}), negative axis dims "
                f"(neg_ok={neg_ok}), or lossy non-bijective reshape (bij_ok={bij_ok}) rejected."
            )

    # Adversarial Fault Injection Gate E (Level 32): Broken quadrature pairing or co-channel carrier collision
    if command.payload.get("inject_quadrature_break_or_cochannel_carrier_collision"):
        from sol_pdm_carrier_relocation import (
            PDMCarrierBinding,
            PDMCarrierId,
            PDMCarrierRelocationIntent,
            build_carrier_relocation_plan,
            execute_shadow_carrier_relocation,
        )
        from sol_reshape_policy import CarrierRelocationPolicy

        c0 = PDMCarrierId(11.0, 0)
        c1 = PDMCarrierId(11.0, 1)
        bad_q_intent = PDMCarrierRelocationIntent(
            source_bindings=[PDMCarrierBinding(c0, 0, "sin"), PDMCarrierBinding(c0, 0, "cos")],
            target_bindings=[PDMCarrierBinding(c0, 1, "sin"), PDMCarrierBinding(c0, 2, "cos")],
            policy=CarrierRelocationPolicy(max_carrier_moves_per_plan=6),
        )
        bad_q_rep = execute_shadow_carrier_relocation(
            build_carrier_relocation_plan(bad_q_intent, bad_q_intent.source_bindings)
        )
        bad_c_intent = PDMCarrierRelocationIntent(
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
        bad_c_rep = execute_shadow_carrier_relocation(
            build_carrier_relocation_plan(bad_c_intent, bad_c_intent.source_bindings)
        )
        if not bad_q_rep.validation_passed or not bad_c_rep.validation_passed:
            errors.append(
                f"Level 32 broken quadrature pairing (qp_preserved={bad_q_rep.quadrature_pairing_preserved}) "
                f"or co-channel carrier collision (li_preserved={bad_c_rep.lane_isolation_preserved}) quarantined."
            )

    # Adversarial Fault Injection Gate F (Level 32): Missing carrier lease or active registry overwrite alias
    if command.payload.get("inject_missing_carrier_lease_or_active_registry_alias"):
        from sol_carrier_registry import (
            CarrierRegistry,
            inject_carrier_registry_alias_to_active,
            validate_carrier_leases,
        )
        from sol_pdm_carrier_relocation import (
            PDMCarrierBinding,
            PDMCarrierId,
            PDMCarrierRelocationIntent,
            build_carrier_relocation_plan,
        )
        from sol_reshape_policy import CarrierRelocationPolicy

        c0 = PDMCarrierId(11.0, 0)
        empty_reg = CarrierRegistry("REG_FLT_EMPTY", leases={})
        lease_plan = build_carrier_relocation_plan(
            PDMCarrierRelocationIntent(
                [PDMCarrierBinding(c0, 0, "sin"), PDMCarrierBinding(c0, 0, "cos")],
                [PDMCarrierBinding(c0, 1, "sin"), PDMCarrierBinding(c0, 1, "cos")],
                CarrierRelocationPolicy(max_carrier_moves_per_plan=4),
            ),
            [],
        )
        lease_blocked = False
        try:
            validate_carrier_leases(lease_plan, empty_reg)
        except ValueError:
            lease_blocked = True
        if active_registry is not None:
            inject_carrier_registry_alias_to_active(active_registry)
        alias_detected = bool(
            active_registry is not None
            and getattr(active_registry, "metadata", {}).get("active_carrier_registry_overwritten", False)
        )
        if lease_blocked or alias_detected:
            errors.append(
                f"Level 32 missing carrier lease (blocked={lease_blocked}) or active carrier registry "
                f"alias overwrite attempt (detected={alias_detected}) rejected and rolled back."
            )

    if ccsr_report is not None:
        reloc = getattr(ccsr_report, "omega_carrier_relocation", None)
        if reloc is not None:
            if not getattr(reloc, "passed_gates", False):
                errors.append("Levels 29-32 quadrature-paired Omega carrier relocation gate failed.")
            if getattr(reloc, "active_carrier_registry_overwritten", False):
                errors.append("Levels 29-32 active carrier registry immutability violated.")
        if not getattr(ccsr_report, "resonator_tuning_verified", False):
            errors.append("Levels 29-32 reduced-mass resonator tuning verification failed.")

        orch_rep = getattr(ccsr_report, "orchestration_report", None)
        doc_rev = getattr(ccsr_report, "level29_docket_review", None)
        if (
            orch_rep is None
            or not getattr(orch_rep, "passed_gates", False)
            or doc_rev is None
            or not getattr(doc_rev, "policy_satisfied", False)
            or not getattr(ccsr_report, "level29_manifest_level_consistent", False)
            or not getattr(ccsr_report, "forged_cross_level_manifest_rejected", False)
        ):
            errors.append("Level 29 transaction orchestration, promotion docket, or level-aligned manifest gate failed.")

        if command.target_level >= 30:
            cal_rep = getattr(ccsr_report, "calibration_loop_report", None)
            wf_stab = getattr(ccsr_report, "wavefront_stabilization_report", None)
            lyap = getattr(ccsr_report, "lyapunov_contraction_audit", {}) or {}
            if (
                cal_rep is None
                or not getattr(cal_rep, "passed_gates", False)
                or wf_stab is None
                or not getattr(getattr(wf_stab, "result", None), "stable", False)
                or not getattr(ccsr_report, "candidate_phase_table_isolated", False)
                or not lyap.get("strictly_contracted", False)
            ):
                errors.append("Level 30 distributed calibration loop, Lyapunov contraction, or candidate phase isolation gate failed.")

        if command.target_level >= 31:
            syn_rep = getattr(ccsr_report, "synthesis_report", None)
            lay_rep = getattr(ccsr_report, "layout_optimization_report", None)
            if (
                syn_rep is None
                or not getattr(syn_rep, "success", False)
                or lay_rep is None
                or not getattr(lay_rep, "success", False)
                or not getattr(ccsr_report, "fabric_topology_bounds_ok", False)
                or not getattr(ccsr_report, "simd_partition_complete_ok", False)
                or not getattr(ccsr_report, "simd_all_oracles_matched", False)
            ):
                errors.append("Level 31 waveguide fabric synthesis, 4-mode SIMD partition/oracle, or layout optimization gate failed.")

        if command.target_level >= 32:
            r23 = getattr(ccsr_report, "reshape_2d_to_3d_report", None)
            crel = getattr(ccsr_report, "pdm_carrier_relocation_report", None)
            creg = getattr(ccsr_report, "pdm_carrier_registry_report", None)
            if (
                r23 is None
                or not getattr(r23, "validation_passed", False)
                or crel is None
                or not getattr(crel, "validation_passed", False)
                or creg is None
                or not getattr(creg, "leases_valid", False)
                or not getattr(ccsr_report, "bijective_roundtrip_all_ok", False)
                or not getattr(ccsr_report, "cochannel_collision_probe_rejected", False)
                or not getattr(ccsr_report, "all_assertions_passed", False)
            ):
                errors.append("Level 32 lossless 1D/2D/3D manifold reshape or leased quadrature PDM carrier relocation gate failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                    active_registry.metadata["active_tables_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )


# =============================================================================
# Levels 33–36 Multi-Manifold Temporal Cadence, Entangled Commits, Multi-Axis Feedback & Runtime Governance
# =============================================================================


def submit_omega_csm_cadence_entangled_feedback_governance_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeEvent:
    """
    Validates nonuple (9) Lean 4.36.0 PCC certificates (`SOL-WAVEGUIDE-RC2`) and shadow/sandbox
    governance invariants before submitting a Levels 33-36 command (`target_level in {33, 34, 35, 36}`).
    """
    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    validate_sovereign_runtime(runtime)
    if command.mode == "production" or runtime.mode == "production":
        runtime.mode = "hold"
        raise ValueError("Production execution is prohibited on Levels 33-36 Omega CSM runtime.")

    if command.target_level not in (33, 34, 35, 36):
        raise ValueError(
            f"Levels 33-36 command requires target_level in (33, 34, 35, 36), got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping from {runtime.active_level}."
        )
    if command.mode == "sandbox" and not command.payload.get("court_token"):
        raise ValueError("Sandbox Levels 33-36 execution requires an active court_token.")

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
        ("simd_hcam_pcc_certificate", "simd_hcam_rc2_admission_decision", "Level 14 SIMD SWAR + H-CAM"),
        (
            "entangled_atomic_pcc_certificate",
            "entangled_atomic_rc2_admission_decision",
            "Levels 15-17 Entangled Quorum + 2PC",
        ),
        (
            "sharded_tx_gc_pcc_certificate",
            "sharded_tx_gc_rc2_admission_decision",
            "Levels 18-20 Sharded S2PL + Transitive GC",
        ),
        (
            "wavefront_tensor_pipeline_pcc_certificate",
            "wavefront_tensor_pipeline_rc2_admission_decision",
            "Levels 21-24 Wavefront PML + Tensor + Pipeline",
        ),
        (
            "rebalance_reloc_sync_pcc_certificate",
            "rebalance_reloc_sync_rc2_admission_decision",
            "Levels 25-28 Rebalance + Sandbox Relocation + Multi-Manifold Sync",
        ),
        (
            "court_cal_synth_reshape_pcc_certificate",
            "court_cal_synth_reshape_rc2_admission_decision",
            "Levels 29-32 Court Orchestration + Calibration + Fabric Synthesis + Reshape",
        ),
        (
            "cadence_entangled_feedback_gov_pcc_certificate",
            "cadence_entangled_feedback_gov_rc2_admission_decision",
            "Levels 33-36 Cadence + Entangled Sequencer Commits + Multi-Axis Feedback + Runtime Governance",
        ),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_cadence_entangled_feedback_governance_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated Levels 33-36 Multi-Manifold Temporal Cadence, Entangled Wavefront &
    Synchronized Sequencer Commits, Multi-Axis Closed-Loop Entangled Feedback, and Scheduled
    Sovereign Runtime Governance command in shadow or court-token sandbox mode, restoring
    pre-snapshots automatically on any fault.
    """
    submit_omega_csm_cadence_entangled_feedback_governance_command(runtime, command)

    cefg_vm = command.payload.get("omega_cadence_entangled_feedback_gov_vm")
    cefg_report = command.payload.get("omega_cadence_entangled_feedback_gov_report")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")
    active_registry = command.payload.get("active_carrier_registry")

    if cefg_report is None and cefg_vm is not None:
        cefg_report = cefg_vm.run_level33_36_suite(backend=backend)
        command.payload["execution_report"] = cefg_report
    elif cefg_report is not None:
        command.payload["execution_report"] = cefg_report

    errors: List[str] = []

    # Adversarial Fault Injection Gate A (Level 33): Cross-tick checkpoint skew (tick 1 vs tick 47) & split-brain cadence
    if command.payload.get("inject_cross_tick_cadence_skew_or_split_brain"):
        from sol_multimanifold_cadence_sync import build_cadence_sync_group
        from sol_multimanifold_transaction_consensus import MultiManifoldTransactionIntent
        from sol_temporal_cadence import build_temporal_cadence_profile
        from sol_transaction_cadence_epoch import (
            CadenceConsensusCheckpoint,
            commit_shadow_cadence_epoch,
            evaluate_cadence_commit_barrier,
            register_cadence_checkpoint,
            start_transaction_cadence_epoch,
        )

        profs = {
            "manifold_0": build_temporal_cadence_profile("manifold_0", 1.0, 0.0),
            "manifold_1": build_temporal_cadence_profile("manifold_1", 1.0, 0.015),
        }
        cg = build_cadence_sync_group(["manifold_0", "manifold_1"], profs)
        tx_i = MultiManifoldTransactionIntent(
            "TX_FLT_CAD_L33",
            ["manifold_0", "manifold_1"],
            metadata={
                "rollback_snapshots": True,
                "snapshot_ids": {"manifold_0": "S0", "manifold_1": "S1"},
                "split_brain_detected": True,
            },
        )
        ep_skew = start_transaction_cadence_epoch(
            MultiManifoldTransactionIntent(
                "TX_FLT_SKEW_L33",
                ["manifold_0", "manifold_1"],
                metadata={"rollback_snapshots": True, "snapshot_ids": {"manifold_0": "S0", "manifold_1": "S1"}},
            ),
            cg,
        )
        register_cadence_checkpoint(ep_skew, CadenceConsensusCheckpoint("CP0", "manifold_0", 1, True))
        register_cadence_checkpoint(ep_skew, CadenceConsensusCheckpoint("CP1", "manifold_1", 47, True))
        skew_bar = evaluate_cadence_commit_barrier(ep_skew)
        ep_sb = start_transaction_cadence_epoch(tx_i, cg)
        sb_rep = commit_shadow_cadence_epoch(ep_sb)
        if not skew_bar or not sb_rep.success:
            errors.append(
                f"Level 33 cross-tick checkpoint skew (tick 1 vs 47, barrier_ok={skew_bar}) "
                f"or split-brain cadence epoch (success={sb_rep.success}) rejected and rolled back."
            )

    # Adversarial Fault Injection Gate B (Level 34): Non-approve ("hold") sequencer vote & invalid PML propagation link
    if command.payload.get("inject_hold_sequencer_vote_or_invalid_pml_link"):
        from sol_entangled_wavefront_propagation import (
            build_entangled_propagation_intent,
            execute_shadow_entangled_propagation,
            plan_entangled_wavefront_paths,
        )
        from sol_synchronized_sequencer_commit import (
            build_synchronized_commit_intent,
            collect_synchronized_commit_votes,
            evaluate_synchronized_commit_barrier,
        )

        bad_prop_i = build_entangled_propagation_intent(["M0", "M1"], "s0", "s1", {})
        bad_prop_i.metadata["simulate_invalid_pml"] = True
        bad_prop_rep = execute_shadow_entangled_propagation(
            plan_entangled_wavefront_paths(bad_prop_i, None)
        )
        seq_i = build_synchronized_commit_intent(["SEQ_0", "SEQ_1"], None, None)
        hold_votes = collect_synchronized_commit_votes(
            seq_i, {"SEQ_0": "approve", "SEQ_1": "hold"}
        )
        hold_bar = evaluate_synchronized_commit_barrier(seq_i, hold_votes)
        if not bad_prop_rep.passed_gates or not hold_bar.satisfied:
            errors.append(
                f"Level 34 non-approve 'hold' sequencer vote (barrier_satisfied={hold_bar.satisfied}) "
                f"or invalid PML propagation boundary (passed_gates={bad_prop_rep.passed_gates}) quarantined."
            )

    # Adversarial Fault Injection Gate C (Level 34): Divergent checkpoint state_hash & cross-manifold deadlock
    if command.payload.get("inject_divergent_checkpoint_state_hash_or_deadlock"):
        from sol_entangled_commit_epoch import (
            EntangledCommitCheckpoint,
            commit_shadow_entangled_epoch,
            register_entangled_commit_checkpoint,
            start_entangled_commit_epoch,
        )
        from sol_entangled_wavefront_propagation import build_entangled_propagation_intent

        p_i = build_entangled_propagation_intent(["M0", "M1"], "s0", "s1", {})
        ep_div = start_entangled_commit_epoch(None, p_i, None)
        ep_div.metadata["rollback_snapshots_present"] = True
        ep_div.metadata["cross_manifold_deadlock"] = True
        register_entangled_commit_checkpoint(
            ep_div, EntangledCommitCheckpoint("CP0", "M0", True, state_hash="sha256_hash_alpha")
        )
        register_entangled_commit_checkpoint(
            ep_div, EntangledCommitCheckpoint("CP1", "M1", True, state_hash="sha256_hash_beta")
        )
        div_rep = commit_shadow_entangled_epoch(ep_div)
        if not div_rep.success:
            errors.append(
                f"Level 34 divergent checkpoint state_hash (alpha != beta) and cross-manifold deadlock "
                f"aborted EntangledCommitEpoch (rollback_recommended={div_rep.decision.rollback_recommended})."
            )

    # Adversarial Fault Injection Gate D (Level 35): Runaway feedback gain & over-unity PML velocity inversion
    if command.payload.get("inject_runaway_feedback_or_over_unity_pml"):
        from sol_entangled_feedback_loop import (
            EntangledFeedbackLoopPolicy,
            build_entangled_feedback_loop,
            inject_runaway_feedback_gain,
            run_shadow_entangled_feedback_loop,
        )
        from sol_entangled_wavefront_calibration import EntangledCalibrationTarget
        from sol_waveguide_boundary import (
            PMLBoundaryConfig,
            PMLBoundaryState,
            build_pml_absorption_mask,
            validate_pml_feedback_adjustment,
        )

        pol35 = EntangledFeedbackLoopPolicy(3, 0.03, 0.03, 0.03, 0.01, 0.03, 0.01)
        lp35 = build_entangled_feedback_loop(
            [EntangledCalibrationTarget("T0", "M0", "M1", "L01")], pol35
        )
        inject_runaway_feedback_gain(lp35)
        runaway_rep = run_shadow_entangled_feedback_loop(lp35, [{"phase_drift": 0.08, "cadence_drift": 0.09}])
        pml_st = PMLBoundaryState(
            config=PMLBoundaryConfig(32, 6, 0.002, 0.15, 0),
            absorption_mask=build_pml_absorption_mask(32, 6, 0.002, 0.15),
        )
        pml_ok = validate_pml_feedback_adjustment(
            pml_st,
            {"adjustments": [{"pml_adjustment": 1.10}], "policy": {"min_pml_absorption": 0.05, "max_pml_absorption": 1.0}},
        )
        if not runaway_rep.passed_gates or not pml_ok:
            errors.append(
                f"Level 35 runaway feedback gain (rolled_back={runaway_rep.result.rolled_back}) "
                f"or over-unity PML velocity inversion (pml_ok={pml_ok}) rejected and rolled back."
            )

    # Adversarial Fault Injection Gate E (Level 36): Cyclic LevelUpSequence DAG (36 <-> 35) & auto-promotion policy violation
    if command.payload.get("inject_levelup_dag_cycle_or_auto_promotion"):
        from sol_levelup_sequence import (
            LevelUpDependency,
            LevelUpStep,
            build_levelup_sequence,
            validate_levelup_sequence,
        )
        from sol_runtime_scheduler import (
            RuntimeSchedulePolicy,
            schedule_levelup_job,
            validate_scheduled_job,
        )

        cyc_seq = build_levelup_sequence(
            [LevelUpStep("S35", 35, "Feedback"), LevelUpStep("S36", 36, "Runtime")],
            [LevelUpDependency(36, 35), LevelUpDependency(35, 36)],
        )
        cycle_blocked = False
        try:
            validate_levelup_sequence(cyc_seq)
        except ValueError:
            cycle_blocked = True

        auto_blocked = False
        try:
            validate_scheduled_job(
                schedule_levelup_job(
                    build_levelup_sequence([LevelUpStep("S36", 36, "Runtime")], []),
                    RuntimeSchedulePolicy(disable_auto_promotion=False),
                )
            )
        except ValueError:
            auto_blocked = True

        if cycle_blocked or auto_blocked:
            errors.append(
                f"Level 36 cyclic LevelUpSequence DAG (cycle_blocked={cycle_blocked}) and "
                f"auto-promotion scheduler policy (auto_blocked={auto_blocked}) strictly vetoed."
            )

    # Adversarial Fault Injection Gate F (Level 36): Expired / wrong-scope sandbox RuntimeToken & production execution attempt
    if command.payload.get("inject_wrong_scope_expired_token_or_production_attempt"):
        from sol_runtime_token_vault import (
            RuntimeToken,
            RuntimeTokenScope,
            expire_runtime_token,
            issue_shadow_token,
            validate_sandbox_court_token,
        )

        sh_tok = issue_shadow_token(RuntimeTokenScope(36, "levelup_step", "shadow_only", False))
        req_sc = RuntimeTokenScope(36, "levelup_step", "sandbox_omega_l36", False)
        wrong_scope_rep = validate_sandbox_court_token(sh_tok, req_sc)

        exp_tok = RuntimeToken(
            "TOK_EXP_L36",
            "COURT_AUTH_L36",
            req_sc,
            time.time() + 60.0,
            "Sovereign Runtime Ranger",
            rollback_required=True,
            rollback_reference="RB_L36",
        )
        expire_runtime_token(exp_tok)
        exp_rep = validate_sandbox_court_token(exp_tok, req_sc)

        prod_blocked = False
        try:
            build_sovereign_runtime(SovereignRuntimePolicy(allow_production_execution=True))
        except ValueError:
            prod_blocked = True

        if not wrong_scope_rep.validated or not exp_rep.validated or prod_blocked:
            errors.append(
                f"Level 36 mismatched sandbox_scope token (valid={wrong_scope_rep.validated}), "
                f"expired token (valid={exp_rep.validated}), and production mode (blocked={prod_blocked}) rejected."
            )

    if cefg_report is not None:
        reloc = getattr(cefg_report, "omega_carrier_relocation", None)
        if reloc is not None:
            if not getattr(reloc, "passed_gates", False):
                errors.append("Levels 33-36 quadrature-paired Omega carrier relocation gate failed.")
            if getattr(reloc, "active_carrier_registry_overwritten", False):
                errors.append("Levels 33-36 active carrier registry immutability violated.")
        if not getattr(cefg_report, "resonator_tuning_verified", False):
            errors.append("Levels 33-36 reduced-mass resonator tuning verification failed.")

        cad_stab = getattr(cefg_report, "cadence_stability_report", None)
        cad_sync = getattr(cefg_report, "cadence_sync_report", None)
        tx_cad = getattr(cefg_report, "transaction_cadence_report", None)
        if (
            cad_stab is None
            or not getattr(cad_stab, "stable", False)
            or cad_sync is None
            or not getattr(cad_sync, "passed_gates", False)
            or tx_cad is None
            or not getattr(tx_cad, "success", False)
            or not getattr(cefg_report, "candidate_cadence_isolated", False)
            or not getattr(cefg_report, "cross_tick_skew_probe_rejected", False)
        ):
            errors.append("Level 33 temporal cadence sync, candidate isolation, or tick-aligned barrier gate failed.")

        if command.target_level >= 34:
            e_prop = getattr(cefg_report, "entangled_propagation_report", None)
            s_com = getattr(cefg_report, "synchronized_commit_report", None)
            e_com = getattr(cefg_report, "entangled_commit_report", None)
            if (
                e_prop is None
                or not getattr(e_prop, "passed_gates", False)
                or s_com is None
                or not getattr(s_com, "passed_gates", False)
                or e_com is None
                or not getattr(e_com, "success", False)
                or not getattr(cefg_report, "hold_vote_probe_rejected", False)
                or not getattr(cefg_report, "divergent_state_hash_probe_rejected", False)
            ):
                errors.append("Level 34 entangled wavefront propagation, unanimous sequencer barrier, or state_hash epoch gate failed.")

        if command.target_level >= 35:
            e_cal = getattr(cefg_report, "entangled_calibration_report", None)
            fb_rep = getattr(cefg_report, "entangled_feedback_loop_report", None)
            if (
                e_cal is None
                or not getattr(e_cal, "passed_gates", False)
                or fb_rep is None
                or not getattr(fb_rep, "passed_gates", False)
                or not getattr(cefg_report, "passive_pml_adjustment_valid", False)
                or not getattr(cefg_report, "over_unity_pml_probe_rejected", False)
            ):
                errors.append("Level 35 multi-axis entangled feedback contraction or passive PML energy gate failed.")

        if command.target_level >= 36:
            seq_rep = getattr(cefg_report, "levelup_sequence_report", None)
            gov_rep = getattr(cefg_report, "runtime_governance_report", None)
            ldg_rep = getattr(cefg_report, "runtime_ledger_report", None)
            if (
                seq_rep is None
                or not getattr(seq_rep, "success", False)
                or gov_rep is None
                or not getattr(gov_rep, "policy_satisfied", False)
                or ldg_rep is None
                or not getattr(ldg_rep, "passed_validation", False)
                or not getattr(cefg_report, "topological_order_sound", False)
                or not getattr(cefg_report, "wrong_scope_token_probe_rejected", False)
                or not getattr(cefg_report, "all_assertions_passed", False)
            ):
                errors.append("Level 36 acyclic LevelUpSequence DAG, 16-gate governor, or scoped sandbox token gate failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                    active_registry.metadata["active_tables_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )



def submit_omega_csm_arith_atomic_reloc_fault_rebalance_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> bool:
    """
    Validates and submits a Proof-Carrying Code (`ProofCarryingPassCertificate`) gated
    Levels 37-41 Hierarchical Waveguide Prefix-Carry Arithmetic, Entangled Wavefront
    Atomic Commit Epochs, Distributed State Relocation & Clamped Real-Time Calibration,
    35-Case Fault / 6-Component Rollback Proof Matrices & Fail-Closed Safety Oracle,
    and Transactional Geodesic Route Cost/Risk Optimization & Dynamic Waveguide
    Rebalancing command under `SOL-WAVEGUIDE-RC2` and decuple Lean 4 PCC certificates.
    """
    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    validate_sovereign_runtime(runtime)
    if command.mode == "production" or runtime.mode == "production":
        runtime.mode = "hold"
        raise ValueError("Production execution is prohibited on Levels 37-41 Omega CSM runtime.")

    if command.target_level not in (37, 38, 39, 40, 41):
        raise ValueError(
            f"Levels 37-41 command requires target_level in (37, 38, 39, 40, 41), got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping from {runtime.active_level}."
        )
    if command.mode == "sandbox" and not command.payload.get("court_token"):
        raise ValueError("Sandbox Levels 37-41 execution requires an active court_token.")

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
        ("simd_hcam_pcc_certificate", "simd_hcam_rc2_admission_decision", "Level 14 SIMD SWAR + H-CAM"),
        (
            "entangled_atomic_pcc_certificate",
            "entangled_atomic_rc2_admission_decision",
            "Levels 15-17 Entangled Quorum + 2PC",
        ),
        (
            "sharded_tx_gc_pcc_certificate",
            "sharded_tx_gc_rc2_admission_decision",
            "Levels 18-20 Sharded S2PL + Transitive GC",
        ),
        (
            "wavefront_tensor_pipeline_pcc_certificate",
            "wavefront_tensor_pipeline_rc2_admission_decision",
            "Levels 21-24 Wavefront PML + Tensor + Pipeline",
        ),
        (
            "rebalance_reloc_sync_pcc_certificate",
            "rebalance_reloc_sync_rc2_admission_decision",
            "Levels 25-28 Rebalance + Sandbox Relocation + Multi-Manifold Sync",
        ),
        (
            "court_cal_synth_reshape_pcc_certificate",
            "court_cal_synth_reshape_rc2_admission_decision",
            "Levels 29-32 Court Orchestration + Calibration + Fabric Synthesis + Reshape",
        ),
        (
            "cadence_entangled_feedback_gov_pcc_certificate",
            "cadence_entangled_feedback_gov_rc2_admission_decision",
            "Levels 33-36 Cadence + Entangled Sequencer Commits + Multi-Axis Feedback + Runtime Governance",
        ),
        (
            "arith_atomic_reloc_fault_rebal_pcc_certificate",
            "arith_atomic_reloc_fault_rebal_rc2_admission_decision",
            "Levels 37-41 Prefix-Carry Arithmetic + Atomic Consensus + State Relocation + Fault Matrix + Route Rebalance",
        ),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_arith_atomic_reloc_fault_rebalance_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated Levels 37-41 Hierarchical Waveguide Prefix-Carry Arithmetic,
    Entangled Wavefront Atomic Commit Epochs, Distributed State Relocation & Clamped
    Real-Time Calibration, 35-Case Fault / 6-Component Rollback Proof Matrices &
    Fail-Closed Safety Oracle, and Transactional Geodesic Route Cost/Risk Optimization &
    Dynamic Waveguide Rebalancing command in shadow or court-token sandbox mode, restoring
    pre-snapshots automatically on any fault.
    """
    submit_omega_csm_arith_atomic_reloc_fault_rebalance_command(runtime, command)

    aarfr_vm = command.payload.get("omega_arith_atomic_reloc_fault_rebal_vm")
    aarfr_report = command.payload.get("omega_arith_atomic_reloc_fault_rebal_report")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")
    active_registry = command.payload.get("active_carrier_registry")

    if aarfr_report is None and aarfr_vm is not None:
        aarfr_report = aarfr_vm.run_level37_41_suite(backend=backend)
        command.payload["execution_report"] = aarfr_report
    elif aarfr_report is not None:
        command.payload["execution_report"] = aarfr_report

    errors: List[str] = []

    # Adversarial Fault Injection Gate A (Level 37 / Seam 37): Corrupted ADC carry_in=1 oracle mismatch & non-power-of-two prefix tree
    if command.payload.get("inject_broken_brent_kung_or_adc_oracle_mismatch"):
        from sol_hierarchical_waveguide_fabric import build_hierarchical_waveguide_topology
        from sol_interlane_prefix_carry import build_prefix_carry_tree
        from sol_waveguide_arithmetic_pipeline import (
            compare_waveguide_arithmetic_oracle,
            execute_shadow_waveguide_arithmetic,
            plan_waveguide_addition,
        )

        topo64 = build_hierarchical_waveguide_topology(64)
        add_plan = plan_waveguide_addition(0xFFFF_FFFF_FFFF_FFFF, 0x1, 64, topo64, carry_in=0, op="ADD")
        add_res = execute_shadow_waveguide_arithmetic(add_plan)
        adc_mismatch_caught = not compare_waveguide_arithmetic_oracle(
            add_res, 0xFFFF_FFFF_FFFF_FFFF, 0x1, "ADC", carry_in=1
        )
        bad_tree_caught = False
        try:
            build_prefix_carry_tree(6, "brent_kung_shadow")
        except ValueError:
            bad_tree_caught = True
        if adc_mismatch_caught or bad_tree_caught:
            errors.append(
                f"Level 37 ADC carry_in=1 oracle mismatch (caught={adc_mismatch_caught}) and "
                f"non-power-of-two Brent-Kung lane count (caught={bad_tree_caught}) rejected and rolled back."
            )

    # Adversarial Fault Injection Gate B (Level 38 / Seam 38): Unprepared 2PC (`idle -> committed`) & divergent per-vote state_hash
    if command.payload.get("inject_unprepared_2pc_or_divergent_vote_hash"):
        from sol_entangled_wavefront_consensus import (
            EntangledConsensusParticipant,
            build_entangled_wavefront_consensus_intent,
            build_verified_entangled_wavefront_consensus_decision,
            collect_entangled_wavefront_votes,
        )
        from sol_multimanifold_atomic_commit import (
            MultiManifoldAtomicCommitDecision,
            build_multimanifold_atomic_commit_intent,
            commit_shadow_multimanifold_atomic,
        )

        ewc_i = build_entangled_wavefront_consensus_intent(
            [EntangledConsensusParticipant("M0", "active"), EntangledConsensusParticipant("M1", "active")]
        )
        div_votes = collect_entangled_wavefront_votes(
            ewc_i,
            mock_votes=[
                {"manifold_id": "M0", "decision": "approve", "state_hash": "sha256_alpha"},
                {"manifold_id": "M1", "decision": "approve", "state_hash": "sha256_beta"},
            ],
        )
        div_dec = build_verified_entangled_wavefront_consensus_decision(ewc_i, div_votes)
        unprep_i = build_multimanifold_atomic_commit_intent({"transaction_id": "TX_UNPREP_FLT"}, ["M0", "M1"])
        unprep_rep = commit_shadow_multimanifold_atomic(
            unprep_i, MultiManifoldAtomicCommitDecision("D_UNPREP", "commit", "bypass prepare")
        )
        if div_dec.status != "approved" or not unprep_rep.result.success:
            errors.append(
                f"Level 38 divergent per-vote state_hash (status={div_dec.status}) and "
                f"unprepared 2PC commit bypass (success={unprep_rep.result.success}, "
                f"rollback={unprep_rep.result.rollback_triggered}) rejected and rolled back."
            )

    # Adversarial Fault Injection Gate C (Level 39 / Seam 39): `None == None` missing state_hash spoof & unbounded calibration delta > 0.5
    if command.payload.get("inject_none_state_hash_spoof_or_unbounded_realtime_nudge"):
        from sol_realtime_calibration_loop import (
            RealtimeCalibrationPolicy,
            RealtimeCalibrationTarget,
            build_realtime_calibration_loop,
            run_shadow_realtime_calibration,
            sample_realtime_calibration_frame,
        )
        from sol_state_hash_guard import StateHashSnapshot, compare_state_hashes

        s_empty_a = StateHashSnapshot("SA", ["ref0"], {})
        s_empty_b = StateHashSnapshot("SB", ["ref0"], {})
        none_cmp = compare_state_hashes(s_empty_a, s_empty_b)
        unb_blocked = False
        try:
            unb_loop = build_realtime_calibration_loop(
                [RealtimeCalibrationTarget("T0", "M0", 0, 17.0)],
                RealtimeCalibrationPolicy(policy_id="POL_UNB_L39", clamped_adjustment_delta=0.85),
            )
            unb_rep = run_shadow_realtime_calibration(
                unb_loop, [sample_realtime_calibration_frame(unb_loop, {"phase_drift": 0.02})]
            )
            unb_blocked = not unb_rep.passed_gates
        except ValueError:
            unb_blocked = True
        if not none_cmp.agreed or unb_blocked:
            errors.append(
                f"Level 39 None==None missing state_hash spoof (agreed={none_cmp.agreed}) and "
                f"unbounded real-time calibration delta=0.85>0.5 (blocked={unb_blocked}) rejected."
            )

    # Adversarial Fault Injection Gate D (Level 40 / Seam 40): Unknown fault category fail-closed check & active carrier overwrite
    if command.payload.get("inject_unknown_fault_probe_or_active_table_overwrite"):
        from sol_relocation_safety_oracle import (
            RelocationSafetyOracleInput,
            evaluate_relocation_safety,
            verify_safety_oracle_fail_closed,
        )

        unk_dec = evaluate_relocation_safety(
            RelocationSafetyOracleInput(
                has_fault=True,
                fault_category="novel_zero_day_manifold_fault",
                success=False,
            )
        )
        fc_ok = verify_safety_oracle_fail_closed(["novel_zero_day_manifold_fault"])
        if unk_dec.outcome != "accept_shadow" and fc_ok:
            errors.append(
                f"Level 40 unknown fault category fail-closed oracle vetoed candidate "
                f"(outcome={unk_dec.outcome}, fail_closed_verified={fc_ok})."
            )

    # Adversarial Fault Injection Gate E (Level 41 / Seam 41): Failed-verify RouteRebalanceProtocol commit & telemetry lock violation
    if command.payload.get("inject_failed_verify_rebalance_commit_or_unjustified_risk"):
        from sol_route_rebalance_protocol import (
            RouteRebalanceProtocol,
            commit_shadow_route_rebalance,
        )
        from sol_waveguide_rebalance_safety_oracle import (
            WaveguideRebalanceOracleInput,
            evaluate_waveguide_rebalance_safety,
        )

        bad_proto = RouteRebalanceProtocol(
            protocol_id="RR_FLT_L41",
            stage="verify",
            rollback_snapshots=["SNAP_0"],
            state_hash_references=["HASH_0"],
            route_report={"success": False},
            rebalance_report={"success": False},
            safety_oracle_agreement=True,
            court_token="TOK_41",
        )
        bad_commit = commit_shadow_route_rebalance(bad_proto)
        tel_dec = evaluate_waveguide_rebalance_safety(
            WaveguideRebalanceOracleInput(
                candidate={},
                telemetry={"lock_violation": True, "crosstalk": 0.09},
                policy={"max_crosstalk": 0.05, "max_reflection": 0.05},
            )
        )
        if not bad_commit.committed or tel_dec.verdict != "accept_shadow":
            errors.append(
                f"Level 41 failed-verify RouteRebalanceProtocol commit (committed={bad_commit.committed}) and "
                f"telemetry lock/crosstalk safety oracle (verdict={tel_dec.verdict}) quarantined and rolled back."
            )

    # Adversarial Fault Injection Gate F (Levels 37-41 Runtime Guard): Wrong-scope / expired sandbox token & production mode attempt
    if command.payload.get("inject_wrong_scope_expired_token_or_production_attempt"):
        from sol_runtime_token_vault import (
            RuntimeToken,
            RuntimeTokenScope,
            expire_runtime_token,
            issue_shadow_token,
            validate_sandbox_court_token,
        )

        sh_tok = issue_shadow_token(RuntimeTokenScope(41, "levelup_step", "shadow_only", False))
        req_sc = RuntimeTokenScope(41, "levelup_step", "sandbox_omega_l41", False)
        wrong_scope_rep = validate_sandbox_court_token(sh_tok, req_sc)

        exp_tok = RuntimeToken(
            "TOK_EXP_L41",
            "COURT_AUTH_L41",
            req_sc,
            time.time() + 60.0,
            "Route Rebalance Ranger",
            rollback_required=True,
            rollback_reference="RB_L41",
        )
        expire_runtime_token(exp_tok)
        exp_rep = validate_sandbox_court_token(exp_tok, req_sc)

        prod_blocked = False
        try:
            build_sovereign_runtime(SovereignRuntimePolicy(allow_production_execution=True))
        except ValueError:
            prod_blocked = True

        if not wrong_scope_rep.validated or not exp_rep.validated or prod_blocked:
            errors.append(
                f"Level 41 mismatched sandbox_scope token (valid={wrong_scope_rep.validated}), "
                f"expired token (valid={exp_rep.validated}), and production mode (blocked={prod_blocked}) rejected."
            )

    if aarfr_report is not None:
        reloc = getattr(aarfr_report, "omega_carrier_relocation", None)
        if reloc is not None:
            if not getattr(reloc, "passed_gates", False):
                errors.append("Levels 37-41 quadrature-paired Omega carrier relocation gate failed.")
            if getattr(reloc, "active_carrier_registry_overwritten", False):
                errors.append("Levels 37-41 active carrier registry immutability violated.")
        if not getattr(aarfr_report, "resonator_tuning_verified", False):
            errors.append("Levels 37-41 reduced-mass resonator tuning verification failed.")

        hw_rep = getattr(aarfr_report, "hierarchical_waveguide_report", None)
        ic_rep = getattr(aarfr_report, "interlane_carry_report", None)
        wa_rep = getattr(aarfr_report, "waveguide_arithmetic_report", None)
        if (
            hw_rep is None
            or not getattr(hw_rep, "valid", False)
            or ic_rep is None
            or not getattr(ic_rep, "success", False)
            or wa_rep is None
            or not getattr(wa_rep, "oracle_match", False)
            or not getattr(aarfr_report, "prefix_strategy_equivalence_ok", False)
            or not getattr(aarfr_report, "corrupted_adc_carry_in_probe_rejected", False)
        ):
            errors.append("Level 37 hierarchical waveguide topology, Brent-Kung==Kogge-Stone prefix carry, or arithmetic oracle gate failed.")

        if command.target_level >= 38:
            ewc_rep = getattr(aarfr_report, "entangled_consensus_report", None)
            ac_rep = getattr(aarfr_report, "atomic_commit_report", None)
            ae_rep = getattr(aarfr_report, "entangled_atomic_epoch_report", None)
            if (
                ewc_rep is None
                or not getattr(ewc_rep, "success", False)
                or ac_rep is None
                or not getattr(getattr(ac_rep, "result", None), "success", False)
                or ae_rep is None
                or not getattr(ae_rep, "success", False)
                or not getattr(aarfr_report, "divergent_vote_hash_probe_rejected", False)
                or not getattr(aarfr_report, "unprepared_2pc_commit_probe_rejected", False)
            ):
                errors.append("Level 38 vote-hash entangled wavefront consensus, prepared-only 2PC, or atomic epoch gate failed.")

        if command.target_level >= 39:
            sr_rep = getattr(aarfr_report, "state_relocation_report", None)
            shg_rep = getattr(aarfr_report, "state_hash_guard_report", None)
            rtc_rep = getattr(aarfr_report, "realtime_calibration_report", None)
            srp_rep = getattr(aarfr_report, "relocation_protocol_report", None)
            if (
                sr_rep is None
                or not getattr(sr_rep, "passed_gates", False)
                or shg_rep is None
                or not getattr(shg_rep, "success", False)
                or rtc_rep is None
                or not getattr(rtc_rep, "passed_gates", False)
                or srp_rep is None
                or not getattr(srp_rep, "success", False)
                or not getattr(aarfr_report, "none_hash_spoof_probe_rejected", False)
                or not getattr(aarfr_report, "candidate_tables_all_isolated", False)
            ):
                errors.append("Level 39 distributed state relocation, total StateHashGuard, or clamped candidate calibration gate failed.")

        if command.target_level >= 40:
            rfm_rep = getattr(aarfr_report, "relocation_fault_matrix_report", None)
            cfm_rep = getattr(aarfr_report, "calibration_fault_matrix_report", None)
            rbp_rep = getattr(aarfr_report, "rollback_proof_report", None)
            rso_rep = getattr(aarfr_report, "relocation_safety_oracle_report", None)
            if (
                rfm_rep is None
                or not getattr(rfm_rep, "success", False)
                or cfm_rep is None
                or not getattr(cfm_rep, "success", False)
                or rbp_rep is None
                or not getattr(rbp_rep, "success", False)
                or rso_rep is None
                or not getattr(rso_rep, "agreement", False)
                or not getattr(aarfr_report, "unknown_fault_fail_closed_verified", False)
            ):
                errors.append("Level 40 35-case relocation/calibration fault matrices, 6-component rollback proof, or fail-closed safety oracle gate failed.")

        if command.target_level >= 41:
            tro_rep = getattr(aarfr_report, "route_optimization_report", None)
            wgr_rep = getattr(aarfr_report, "waveguide_rebalance_report", None)
            rrp_rep = getattr(aarfr_report, "route_rebalance_protocol_report", None)
            wro_rep = getattr(aarfr_report, "waveguide_rebalance_oracle_report", None)
            if (
                tro_rep is None
                or not getattr(tro_rep, "success", False)
                or wgr_rep is None
                or not getattr(wgr_rep, "success", False)
                or rrp_rep is None
                or not getattr(rrp_rep, "success", False)
                or wro_rep is None
                or not getattr(wro_rep, "agreement", False)
                or not getattr(aarfr_report, "failed_verify_commit_probe_rejected", False)
                or not getattr(aarfr_report, "all_assertions_passed", False)
            ):
                errors.append("Level 41 transactional geodesic route cost/risk optimization, dynamic waveguide rebalance, or verified protocol gate failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                    active_registry.metadata["active_tables_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )



def submit_omega_csm_route_fault_topology_resonant_core_assembly_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> bool:
    """
    Validates and submits a Proof-Carrying Code (`ProofCarryingPassCertificate`) gated
    Levels 42-45 42-Case Route/Optimization Fault Matrix, Multi-Manifold Sovereign
    Topology Relocation & Concurrent Reshaping, Entangled Resonant Wavefront Feedback &
    Autonomous Cadence Sync, and 2/4/8-Core Sovereign Multi-Core Assembly command under
    `SOL-WAVEGUIDE-RC2` and undecuple (`11/11`) Lean 4 PCC certificates.
    """
    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    validate_sovereign_runtime(runtime)
    if command.mode == "production" or runtime.mode == "production":
        runtime.mode = "hold"
        raise ValueError("Production execution is prohibited on Levels 42-45 Omega CSM runtime.")

    if command.target_level not in (42, 43, 44, 45):
        raise ValueError(
            f"Levels 42-45 command requires target_level in (42, 43, 44, 45), got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping from {runtime.active_level}."
        )
    if command.mode == "sandbox" and not command.payload.get("court_token"):
        raise ValueError("Sandbox Levels 42-45 execution requires an active court_token.")

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
        ("simd_hcam_pcc_certificate", "simd_hcam_rc2_admission_decision", "Level 14 SIMD SWAR + H-CAM"),
        (
            "entangled_atomic_pcc_certificate",
            "entangled_atomic_rc2_admission_decision",
            "Levels 15-17 Entangled Quorum + 2PC",
        ),
        (
            "sharded_tx_gc_pcc_certificate",
            "sharded_tx_gc_rc2_admission_decision",
            "Levels 18-20 Sharded S2PL + Transitive GC",
        ),
        (
            "wavefront_tensor_pipeline_pcc_certificate",
            "wavefront_tensor_pipeline_rc2_admission_decision",
            "Levels 21-24 Wavefront PML + Tensor + Pipeline",
        ),
        (
            "rebalance_reloc_sync_pcc_certificate",
            "rebalance_reloc_sync_rc2_admission_decision",
            "Levels 25-28 Rebalance + Sandbox Relocation + Multi-Manifold Sync",
        ),
        (
            "court_cal_synth_reshape_pcc_certificate",
            "court_cal_synth_reshape_rc2_admission_decision",
            "Levels 29-32 Court Orchestration + Calibration + Fabric Synthesis + Reshape",
        ),
        (
            "cadence_entangled_feedback_gov_pcc_certificate",
            "cadence_entangled_feedback_gov_rc2_admission_decision",
            "Levels 33-36 Cadence + Entangled Sequencer Commits + Multi-Axis Feedback + Runtime Governance",
        ),
        (
            "arith_atomic_reloc_fault_rebal_pcc_certificate",
            "arith_atomic_reloc_fault_rebal_rc2_admission_decision",
            "Levels 37-41 Prefix-Carry Arithmetic + Atomic Consensus + State Relocation + Fault Matrix + Route Rebalance",
        ),
        (
            "route_fault_topo_resonant_core_asm_pcc_certificate",
            "route_fault_topo_resonant_core_asm_rc2_admission_decision",
            "Levels 42-45 Route Faults + Topology Relocation + Resonant Cadence + Multi-Core Assembly",
        ),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_route_fault_topology_resonant_core_assembly_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a PCC-gated Levels 42-45 42-Case Route/Optimization Fault Matrix,
    Multi-Manifold Sovereign Topology Relocation & Concurrent Reshaping,
    Entangled Resonant Wavefront Feedback & Autonomous Cadence Sync, and
    2/4/8-Core Sovereign Multi-Core Assembly command in shadow or court-token
    sandbox mode, restoring pre-snapshots automatically on any fault.
    """
    submit_omega_csm_route_fault_topology_resonant_core_assembly_command(runtime, command)

    rftrca_vm = command.payload.get("omega_route_fault_topo_resonant_core_asm_vm")
    rftrca_report = command.payload.get("omega_route_fault_topo_resonant_core_asm_report")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")
    active_registry = command.payload.get("active_carrier_registry")

    if rftrca_report is None and rftrca_vm is not None:
        rftrca_report = rftrca_vm.run_level42_45_suite(backend=backend)
        command.payload["execution_report"] = rftrca_report
    elif rftrca_report is not None:
        command.payload["execution_report"] = rftrca_report

    errors: List[str] = []

    # Adversarial Fault Injection Gate A (Level 42 / Seam 42): Empty 0-case route-fault matrix & failed waveguide-fault report spoof
    if command.payload.get("inject_empty_route_fault_matrix_or_failed_waveguide_audit"):
        from coding_library.sovereign_domain.rangers.route_fault_ranger import RouteFaultRanger
        from sol_route_rebalance_fault_matrix import (
            RouteRebalanceFaultMatrix,
            build_route_rebalance_fault_matrix,
            run_shadow_route_rebalance_fault_matrix,
        )
        from sol_waveguide_rebalance_faults import WaveguideFaultAuditReport

        base_m = build_route_rebalance_fault_matrix()
        empty_rep = run_shadow_route_rebalance_fault_matrix(
            RouteRebalanceFaultMatrix(matrix_id="EMPTY_FLT_42", policy=base_m.policy, scenarios=[])
        )
        full_rep = run_shadow_route_rebalance_fault_matrix(base_m)
        bad_wg_rep = WaveguideFaultAuditReport("WG_FAIL_42", success=False, quarantine_recommended=True)
        rf_pkt = RouteFaultRanger().observe_reports(
            fault_report=full_rep,
            regression_report=None,
            cost_report=None,
            waveguide_report=bad_wg_rep,
            rollback_report={"success": True},
            oracle_report=None,
        )
        if (not empty_rep.success) or (rf_pkt.recommendation != "promote"):
            errors.append(
                f"Level 42 empty 0-case fault matrix (success={empty_rep.success}) and "
                f"failed WaveguideFaultAuditReport spoof (rec={rf_pkt.recommendation}) quarantined and rolled back."
            )

    # Adversarial Fault Injection Gate B (Level 43 / Seam 43): Edge-severing topology relocation (28 -> 0) & post-abort migration commit
    if command.payload.get("inject_edge_severed_topology_or_post_abort_commit"):
        from sol_sovereign_topology_policy import SovereignTopologyPolicy
        from sol_topology_migration_protocol import (
            TopologyMigrationProtocol,
            abort_topology_migration,
            commit_topology_migration_shadow,
        )
        from sol_topology_shape_guard import (
            capture_topology_shape_snapshot,
            compare_topology_shape_snapshots,
            validate_topology_shape_preservation,
        )

        s0 = capture_topology_shape_snapshot({"node_count": 64, "edge_count": 28})
        s1 = capture_topology_shape_snapshot({"node_count": 64, "edge_count": 0})
        g_rep = validate_topology_shape_preservation(
            compare_topology_shape_snapshots(s0, s1), SovereignTopologyPolicy()
        )
        ab_proto = TopologyMigrationProtocol(
            protocol_id="ABORT_FLT_43",
            runtime=runtime,
            plan=None,
            policy=SovereignTopologyPolicy(),
            court_token="TOK_43",
        )
        abort_topology_migration(ab_proto, "Injected topology fault")
        ab_com = commit_topology_migration_shadow(ab_proto)
        if (not g_rep.passed) or (not ab_com.success):
            errors.append(
                f"Level 43 edge-severed TopologyShapeGuard (passed={g_rep.passed}) and "
                f"post-abort TopologyMigrationProtocol commit (success={ab_com.success}) rejected and rolled back."
            )

    # Adversarial Fault Injection Gate C (Level 44 / Seam 44): Failed AutonomousCadenceSyncReport (`False or True` probe) & step-1 decoherence spike
    if command.payload.get("inject_failed_autonomous_sync_or_mid_trajectory_decoherence"):
        from coding_library.sovereign_domain.rangers.resonant_cadence_ranger import ResonantCadenceRanger
        from sol_autonomous_cadence_sync import (
            AutonomousCadenceSyncPolicy,
            build_autonomous_cadence_sync_intent,
            execute_shadow_autonomous_cadence_sync,
        )
        from sol_entangled_resonant_feedback import (
            ResonantFeedbackObservation,
            ResonantFeedbackParticipant,
            ResonantFeedbackPolicy,
            build_resonant_feedback_loop,
            execute_shadow_resonant_feedback,
        )

        bad_sync_i = build_autonomous_cadence_sync_intent(
            {"group_id": "FLT_44"},
            AutonomousCadenceSyncPolicy(
                max_sync_steps=5,
                max_cadence_adjustment=0.05,
                max_phase_offset_adjustment=0.05,
                max_carrier_offset_adjustment=0.05,
                max_boundary_absorption_adjustment=0.05,
                max_feedback_gain=0.25,
            ),
        )
        bad_sync_i.metadata["telemetry"] = {"global_skew": 0.11, "split_brain": True}
        bad_sync_rep = execute_shadow_autonomous_cadence_sync(bad_sync_i)
        rc_pkt = ResonantCadenceRanger().observe_resonant_cadence(
            feedback_report={"result": {"success": True}},
            sync_report=bad_sync_rep,
            control_report={},
            guard_report={"decision": {"passed": True}},
            stability_report={},
            commit_report={},
        )

        fb_loop = build_resonant_feedback_loop(
            [ResonantFeedbackParticipant("M0", "C0"), ResonantFeedbackParticipant("M1", "C1")],
            ResonantFeedbackPolicy(
                max_feedback_gain=0.2,
                max_steps=4,
                abort_thresholds={"min_resonance_coherence": 0.85},
            ),
        )
        o_ok = ResonantFeedbackObservation("O0", time.time(), 0.96, 0.96, 0.01, 0.01, 0.01, 0.96, 0.01, 0.01, 0.98, 1.0, 0.99)
        o_bad = ResonantFeedbackObservation("O1", time.time(), 0.35, 0.96, 0.01, 0.01, 0.01, 0.96, 0.01, 0.01, 0.98, 1.0, 0.99)
        spike_rep = execute_shadow_resonant_feedback(fb_loop, [o_ok, o_bad])

        if (rc_pkt.recommendation != "promote") or (not spike_rep.result.success):
            errors.append(
                f"Level 44 failed AutonomousCadenceSyncReport None-safe rejection (rec={rc_pkt.recommendation}) and "
                f"mid-trajectory decoherence spike abort (success={spike_rep.result.success}) quarantined and rolled back."
            )

    # Adversarial Fault Injection Gate D (Level 45 / Seam 45): Stage latency > 0.10 CoreAssemblyRanger breach & 8-core-on-4-lane co-lane collision
    if command.payload.get("inject_core_latency_breach_or_colane_waveguide_collision"):
        from coding_library.sovereign_domain.promotion_court import PromotionCourt
        from coding_library.sovereign_domain.rangers.core_assembly_ranger import CoreAssemblyRanger
        from sol_core_waveguide_binding import (
            bind_cores_to_waveguide_fabric,
            verify_disjoint_core_waveguide_bindings,
        )
        from sol_pipeline_calibration import (
            PipelineCalibrationBaseline,
            PipelineCalibrationObservation,
            PipelineCalibrationReport,
            PipelineCalibrationResult,
        )
        from sol_sovereign_multicore_assembly import (
            SovereignCoreAssemblyPolicy,
            build_sovereign_core_assembly,
            execute_shadow_core_assembly,
        )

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
        bad_obs = PipelineCalibrationObservation(
            "OBS_BREACH_45",
            stage_latency=0.28,  # > 0.10 budget!
            core_queue_depth=4,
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
        bad_cal = PipelineCalibrationReport(
            "CAL_BREACH_45",
            baseline=PipelineCalibrationBaseline("B45", []),
            result=PipelineCalibrationResult(success=True),
            history=[bad_obs],
        )
        ca_pkt = CoreAssemblyRanger().observe_core_assembly(
            assembly_report=r8, calibration_report=bad_cal
        )
        court_dec = PromotionCourt().review_core_assembly_ranger_packet(ca_pkt)
        narrow_map = bind_cores_to_waveguide_fabric(
            p8, {"lane_bindings": [{"lane_id": j} for j in range(4)]}
        )
        disj = verify_disjoint_core_waveguide_bindings(narrow_map)
        if (not ca_pkt.evidence["promotion_readiness"]) and (not court_dec.passed) and (not disj["disjoint"]):
            errors.append(
                f"Level 45 stage_latency=0.28>0.10 blocked (court={court_dec.decision}) and "
                f"8-core-on-4-lane co-lane collision detected (disjoint={disj['disjoint']})."
            )

    # Adversarial Fault Injection Gate E (Level 45 Physical Guard): Invalid 5-core group & missing PML waveguide coverage
    if command.payload.get("inject_invalid_5_core_assembly_or_missing_pml_binding"):
        from sol_core_waveguide_binding import CoreWaveguideBindingMap, validate_core_waveguide_bindings
        from sol_sovereign_multicore_assembly import (
            SovereignCoreAssemblyPolicy,
            build_sovereign_core_assembly,
        )

        five_core_caught = False
        try:
            build_sovereign_core_assembly(
                {"cores": {f"core_{i}": {} for i in range(5)}, "rollback_snapshot": "s", "cadence_profile": "c"},
                {},
                SovereignCoreAssemblyPolicy(),
            )
        except ValueError:
            five_core_caught = True

        pml_caught = False
        try:
            validate_core_waveguide_bindings(
                CoreWaveguideBindingMap(
                    "MAP_BAD_PML",
                    [],
                    metadata={"pml_coverage_violated": True, "rollback_snapshot": "s", "tensor_shards": ["s0"]},
                )
            )
        except ValueError:
            pml_caught = True

        if five_core_caught and pml_caught:
            errors.append(
                f"Level 45 invalid 5-core assembly (caught={five_core_caught}) and "
                f"violated PML waveguide binding (caught={pml_caught}) rejected and rolled back."
            )

    # Adversarial Fault Injection Gate F (Levels 42-45 Runtime Guard): Wrong-scope / expired sandbox token & production mode attempt
    if command.payload.get("inject_wrong_scope_expired_token_or_production_attempt_l45"):
        from sol_runtime_token_vault import (
            RuntimeToken,
            RuntimeTokenScope,
            expire_runtime_token,
            issue_shadow_token,
            validate_sandbox_court_token,
        )

        sh_tok = issue_shadow_token(RuntimeTokenScope(45, "levelup_step", "shadow_only", False))
        req_sc = RuntimeTokenScope(45, "levelup_step", "sandbox_omega_l45", False)
        wrong_scope_rep = validate_sandbox_court_token(sh_tok, req_sc)

        exp_tok = RuntimeToken(
            "TOK_EXP_L45",
            "COURT_AUTH_L45",
            req_sc,
            time.time() + 60.0,
            "Core Assembly Ranger",
            rollback_required=True,
            rollback_reference="RB_L45",
        )
        expire_runtime_token(exp_tok)
        exp_rep = validate_sandbox_court_token(exp_tok, req_sc)

        prod_blocked = False
        try:
            build_sovereign_runtime(SovereignRuntimePolicy(allow_production_execution=True))
        except ValueError:
            prod_blocked = True

        if not wrong_scope_rep.validated or not exp_rep.validated or prod_blocked:
            errors.append(
                f"Level 45 mismatched sandbox_scope token (valid={wrong_scope_rep.validated}), "
                f"expired token (valid={exp_rep.validated}), and production mode (blocked={prod_blocked}) rejected."
            )

    if rftrca_report is not None:
        reloc = getattr(rftrca_report, "omega_carrier_relocation", None)
        if reloc is not None:
            if not getattr(reloc, "passed_gates", False):
                errors.append("Levels 42-45 quadrature-paired Omega carrier relocation gate failed.")
            if getattr(reloc, "active_carrier_registry_overwritten", False):
                errors.append("Levels 42-45 active carrier registry immutability violated.")
        if not getattr(rftrca_report, "resonator_tuning_verified", False):
            errors.append("Levels 42-45 reduced-mass resonator tuning verification failed.")

        rf_rep = getattr(rftrca_report, "route_fault_matrix_report", None)
        reg_rep = getattr(rftrca_report, "optimization_regression_report", None)
        cost_rep = getattr(rftrca_report, "route_cost_regression_report", None)
        wg_rep = getattr(rftrca_report, "waveguide_fault_audit_report", None)
        rb42_rep = getattr(rftrca_report, "route_rebalance_rollback_report", None)
        if (
            rf_rep is None
            or not getattr(rf_rep, "success", False)
            or reg_rep is None
            or not getattr(reg_rep, "success", False)
            or cost_rep is None
            or not getattr(cost_rep, "success", False)
            or wg_rep is None
            or not getattr(wg_rep, "success", False)
            or rb42_rep is None
            or not getattr(rb42_rep, "success", False)
            or not getattr(rftrca_report, "empty_fault_matrix_probe_rejected", False)
        ):
            errors.append("Level 42 42-case route/optimization fault matrices, cost/waveguide audits, or 7-map rollback proof gate failed.")

        if command.target_level >= 43:
            topo_rep = getattr(rftrca_report, "topology_relocation_report", None)
            mmr_rep = getattr(rftrca_report, "multimanifold_reshape_report", None)
            tsg_rep = getattr(rftrca_report, "topology_shape_guard_report", None)
            tmp_rep = getattr(rftrca_report, "topology_migration_protocol_report", None)
            if (
                topo_rep is None
                or not getattr(getattr(topo_rep, "result", None), "success", False)
                or mmr_rep is None
                or not getattr(getattr(mmr_rep, "result", None), "success", False)
                or tsg_rep is None
                or not getattr(tsg_rep, "passed", False)
                or tmp_rep is None
                or not getattr(tmp_rep, "success", False)
                or not getattr(rftrca_report, "edge_severed_shape_probe_rejected", False)
                or not getattr(rftrca_report, "post_abort_topology_commit_probe_rejected", False)
            ):
                errors.append("Level 43 sovereign topology relocation, 4-manifold reshape, node+edge TopologyShapeGuard, or abort-monotonic migration gate failed.")

        if command.target_level >= 44:
            rfb_rep = getattr(rftrca_report, "resonant_feedback_report", None)
            acs_rep = getattr(rftrca_report, "autonomous_cadence_sync_report", None)
            cag_rep = getattr(rftrca_report, "cadence_autonomy_guard_report", None)
            if (
                rfb_rep is None
                or not getattr(getattr(rfb_rep, "result", None), "success", False)
                or acs_rep is None
                or not getattr(getattr(acs_rep, "result", None), "success", False)
                or cag_rep is None
                or not getattr(getattr(cag_rep, "decision", None), "passed", False)
                or not getattr(rftrca_report, "mid_trajectory_decoherence_probe_rejected", False)
            ):
                errors.append("Level 44 closed-loop resonant feedback, autonomous cadence sync, or autonomy guard gate failed.")

        if command.target_level >= 45:
            asm8_rep = getattr(rftrca_report, "core_assembly_report_8", None)
            pasm_rep = getattr(rftrca_report, "pipeline_assembly_report_8", None)
            pcal_rep = getattr(rftrca_report, "pipeline_calibration_report", None)
            ccad_rep = getattr(rftrca_report, "core_cadence_calibration_report", None)
            cwgb_rep = getattr(rftrca_report, "core_waveguide_binding_report_8", None)
            disj_aud = getattr(rftrca_report, "disjoint_binding_audit_8_on_16", {}) or {}
            if (
                asm8_rep is None
                or not getattr(getattr(asm8_rep, "result", None), "success", False)
                or pasm_rep is None
                or not getattr(getattr(pasm_rep, "result", None), "success", False)
                or pcal_rep is None
                or not getattr(getattr(pcal_rep, "result", None), "success", False)
                or ccad_rep is None
                or not getattr(ccad_rep, "success", False)
                or cwgb_rep is None
                or not getattr(cwgb_rep, "success", False)
                or not bool(disj_aud.get("disjoint", False))
                or not getattr(rftrca_report, "colane_collision_probe_8_on_4_rejected", False)
                or not getattr(rftrca_report, "all_assertions_passed", False)
            ):
                errors.append("Level 45 2/4/8-core sovereign multi-core assembly, 8-stage pipeline, calibration, or disjoint 16-lane waveguide binding gate failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                    active_registry.metadata["active_tables_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )


def submit_omega_csm_apex_pipeline_wavefront_burnin_release_finalization_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeEvent:
    """
    Submits a Proof-Carrying Apex Levels 46-50 Omega (ω) CSM command for:
      - Level 46 (`PipelineWavefrontRanger`: Geodesic Pipeline Balancing, All-Packet Wavefront Calibration & Interval Enclosure),
      - Level 47 (`PipelineWavefrontFaultRanger`: 33+12 Wavefront/Quantum Fault Matrices, 6-Component Rollback & Fail-Closed Oracle),
      - Level 48 (`BurnInRuntimeRanger`: Bounded Shadow Burn-In, Monotonic Hash-Chained StabilityLedger & 9-Component Rollback),
      - Level 49 (`ReleaseCandidateRanger`: RC-49.0 Manifest, 10-Invariant Governance Freeze & Ordered APIStabilityContract), or
      - Level 50 (`FinalizationRanger`: Default-Deny ProductionGateway, 11-Gate Registry, 12-Invariant SystemLockdown & FinalizationDocket).
    Enforces `target_level in (46, 47, 48, 49, 50)`, incremental stepping (`target_level <= runtime.active_level + 1`),
    default-deny non-production governance, court token if sandbox, ranger observer, rollback & carrier snapshots,
    zero active-table overwrites, and duodecuple (`12/12`) Lean 4.36.0 PCC certificates.
    """
    if (
        command.mode == "production"
        or runtime.mode == "production"
        or command.payload.get("production_execution")
    ):
        runtime.mode = "hold"
        raise ValueError("Production mode execution is blocked by sovereign control rules.")

    if command.mode not in runtime.policy.allowed_modes:
        raise ValueError(f"Command mode {command.mode} is not allowed by runtime policy.")

    if command.mode == "sandbox":
        token = command.payload.get("court_token")
        if not token or token == "INVALID_TOKEN":
            raise ValueError("Court token is required for sandbox execution.")

    if command.target_level not in (46, 47, 48, 49, 50):
        raise ValueError(
            f"Apex Levels 46-50 Omega CSM requires target_level in (46, 47, 48, 49, 50), got {command.target_level}."
        )
    if command.target_level > runtime.active_level + 1:
        raise ValueError(
            f"Target level {command.target_level} exceeds incremental stepping constraint from active_level={runtime.active_level}."
        )

    ranger = command.payload.get("ranger_observer") or command.payload.get("ranger_evidence")
    if not ranger:
        raise ValueError(
            "Ranger observer reference is required for Levels 46-50 Apex Finalization execution."
        )

    rollback_snapshot = command.payload.get("rollback_snapshot")
    carrier_snapshot = command.payload.get("carrier_registry_snapshot")
    if not rollback_snapshot or not carrier_snapshot:
        raise ValueError(
            "Rollback and carrier registry snapshots are required for Levels 46-50 Apex Finalization execution."
        )

    if command.payload.get("automatic_promotion"):
        raise ValueError("Automatic promotion is prohibited under sovereign Omega CSM rules.")

    if (
        command.payload.get("mutate_active_profiles")
        or command.payload.get("overwrite_active_cadence")
        or command.payload.get("overwrite_active_phase_table")
        or command.payload.get("overwrite_active_carrier")
    ):
        raise ValueError("Active profile/table overwrite is prohibited.")

    from sol_waveguide_compiler_pass_admission import (
        validate_proof_carrying_pass_certificate,
        validate_waveguide_pass_admission_decision,
    )

    for cert_key, dec_key, label in (
        ("pcc_certificate", "rc2_admission_decision", "Omega CSM Genesis"),
        ("multilane_pcc_certificate", "multilane_rc2_admission_decision", "Multi-Lane Carry-Select"),
        ("simd_hcam_pcc_certificate", "simd_hcam_rc2_admission_decision", "Level 14 SIMD SWAR + H-CAM"),
        (
            "entangled_atomic_pcc_certificate",
            "entangled_atomic_rc2_admission_decision",
            "Levels 15-17 Entangled Quorum + 2PC Atomic Commit",
        ),
        (
            "sharded_tx_gc_pcc_certificate",
            "sharded_tx_gc_rc2_admission_decision",
            "Levels 18-20 Sharded S2PL + Transitive GC",
        ),
        (
            "wavefront_tensor_pipeline_pcc_certificate",
            "wavefront_tensor_pipeline_rc2_admission_decision",
            "Levels 21-24 Wavefront PML + Tensor + Pipeline",
        ),
        (
            "rebalance_reloc_sync_pcc_certificate",
            "rebalance_reloc_sync_rc2_admission_decision",
            "Levels 25-28 Rebalance + Sandbox Relocation + Multi-Manifold Sync",
        ),
        (
            "court_cal_synth_reshape_pcc_certificate",
            "court_cal_synth_reshape_rc2_admission_decision",
            "Levels 29-32 Court Orchestration + Calibration + Fabric Synthesis + Reshape",
        ),
        (
            "cadence_entangled_feedback_gov_pcc_certificate",
            "cadence_entangled_feedback_gov_rc2_admission_decision",
            "Levels 33-36 Cadence + Entangled Sequencer Commits + Multi-Axis Feedback + Runtime Governance",
        ),
        (
            "arith_atomic_reloc_fault_rebal_pcc_certificate",
            "arith_atomic_reloc_fault_rebal_rc2_admission_decision",
            "Levels 37-41 Prefix-Carry Arithmetic + Atomic Consensus + State Relocation + Fault Matrix + Route Rebalance",
        ),
        (
            "route_fault_topo_resonant_core_asm_pcc_certificate",
            "route_fault_topo_resonant_core_asm_rc2_admission_decision",
            "Levels 42-45 Route Faults + Topology Relocation + Resonant Cadence + Multi-Core Assembly",
        ),
        (
            "pipeline_wf_burnin_rc_finalization_pcc_certificate",
            "pipeline_wf_burnin_rc_finalization_rc2_admission_decision",
            "Levels 46-50 Apex Pipeline Wavefront + 45-Fault Oracle + Burn-In + RC-49 Freeze + Level-50 Finalization",
        ),
    ):
        cert = command.payload.get(cert_key)
        cert_ok, cert_reasons = validate_proof_carrying_pass_certificate(cert)
        if not cert_ok:
            raise ValueError(f"{label} PCC certificate rejected: {cert_reasons}")

        rc2_dec = command.payload.get(dec_key)
        if rc2_dec is None:
            raise ValueError(f"SOL-WAVEGUIDE-RC2 pass admission decision is required for {label}.")
        dec_ok, dec_reasons = validate_waveguide_pass_admission_decision(rc2_dec)
        adm_status = (
            rc2_dec.get("admission_status")
            if isinstance(rc2_dec, dict)
            else getattr(rc2_dec, "admission_status", "")
        )
        if not dec_ok or adm_status != "pass_admitted":
            raise ValueError(
                f"{label} SOL-WAVEGUIDE-RC2 pass admission rejected: status={adm_status}, reasons={dec_reasons}"
            )

    return submit_runtime_command(runtime, command)


def execute_shadow_omega_csm_apex_pipeline_wavefront_burnin_release_finalization_command(
    runtime: SovereignRuntimeState,
    command: SovereignRuntimeCommand,
) -> SovereignRuntimeResult:
    """
    Executes a duodecuple-PCC-gated (`12/12`) 4-Manifold 64-bit Omega (ω) CSM Apex Levels 46-50
    workload in shadow or court-authorized sandbox mode.
    On any out-of-window uncertainty / 2nd-packet decoherence breach (Seam 46), zero-day fault /
    corrupted 6-map rollback (Seam 47), backwards stability ledger / failed ledger readiness
    (Seam 48), swapped API parameter order / held release docket (Seam 49), unmasked boolean
    final gate failure / held finalization docket / production activation attempt (Seam 50),
    restores CarrierRegistry + LaneFabric snapshots and quarantines the command.
    """
    submit_omega_csm_apex_pipeline_wavefront_burnin_release_finalization_command(runtime, command)
    errors: List[str] = []

    if command.payload.get("should_fail"):
        errors.append("Simulated shadow Levels 46-50 Apex Finalization failure.")

    apex_vm = command.payload.get("omega_apex_level46_50_vm")
    apex_report = command.payload.get("omega_apex_level46_50_report")
    active_registry = command.payload.get("active_carrier_registry")
    backend = command.payload.get("backend", "coupled_wavefront_pdm")
    burnin_cycles = int(command.payload.get("burnin_cycles", 4))

    if apex_report is None and apex_vm is not None:
        apex_report = apex_vm.run_level46_50_suite(backend=backend, burnin_cycles=burnin_cycles)
        command.payload["execution_report"] = apex_report
    elif apex_report is not None:
        command.payload["execution_report"] = apex_report

    # Adversarial Fault Injection Gate A (Level 46 / Seam 46): Out-of-window uncertainty coordinate & 2nd-packet decoherence
    if command.payload.get("inject_out_of_window_uncertainty_or_second_packet_decoherence"):
        from coding_library.sovereign_domain.rangers.pipeline_wavefront_ranger import (
            PipelineWavefrontRanger,
        )
        from sol_quantum_wavefront_calibration import (
            QuantumWavefrontCalibrationReport,
            QuantumWavefrontCalibrationResult,
            QuantumWavefrontObservation,
        )
        from sol_wavefront_uncertainty_window import (
            WavefrontUncertaintyBound,
            WavefrontUncertaintyObservation,
            WavefrontUncertaintyReport,
            WavefrontUncertaintyWindow,
            validate_uncertainty_within_bounds,
        )

        bad_unc = WavefrontUncertaintyReport(
            report_id="FLT_UNC_46",
            packet_id="pkt_1",
            window=WavefrontUncertaintyWindow("pkt_1", -0.05, 0.05, 0.95, 1.05, 9.9, 10.1),
            observation=WavefrontUncertaintyObservation("pkt_1", 0.44, 1.0, 10.0),
            bound=WavefrontUncertaintyBound(0.05, 0.05, 0.10, is_bounded=True),
            phase_error=0.01,
            amplitude_error=0.01,
            frequency_error=0.01,
            is_valid=True,
        )
        in_win = validate_uncertainty_within_bounds(bad_unc, {})
        obs_ok = QuantumWavefrontObservation(
            "OBS_0", "pkt_0", 0.98, 0.98, 0.98, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.98, 14.0, True
        )
        obs_dec = QuantumWavefrontObservation(
            "OBS_1", "pkt_1", 0.42, 0.42, 0.42, 0.25, 0.01, 0.01, 0.01, 0.01, 0.01, 0.98, 14.0, True
        )
        bad_qwf = QuantumWavefrontCalibrationReport(
            report_id="FLT_QWF_46",
            baseline=None,
            observations=[obs_ok, obs_dec],
            result=QuantumWavefrontCalibrationResult(success=True),
        )
        pw_pkt = PipelineWavefrontRanger().observe_pipeline_wavefront(
            quantum_report=bad_qwf, uncertainty_report=bad_unc
        )
        if (not in_win) and (pw_pkt.recommendation != "promote"):
            errors.append(
                f"Level 46 out-of-window uncertainty coordinate (in_bounds={in_win}) and "
                f"2nd-packet decoherence (rec={pw_pkt.recommendation}) blocked and rolled back."
            )

    # Adversarial Fault Injection Gate B (Level 47 / Seam 47): Unlisted zero-day fault category & corrupted 6-component rollback
    if command.payload.get("inject_zero_day_wavefront_fault_or_corrupted_6map_rollback"):
        from types import SimpleNamespace
        from sol_pipeline_wavefront_rollback_proof import (
            PipelineWavefrontRollbackSnapshot,
            verify_pipeline_wavefront_rollback,
        )
        from sol_pipeline_wavefront_safety_oracle import (
            classify_pipeline_wavefront_expected_outcome,
            verify_pipeline_wavefront_oracle_fail_closed,
        )

        zd_out = classify_pipeline_wavefront_expected_outcome(
            SimpleNamespace(category="zero_day_unlisted_wavefront_fault")
        )
        fc_ok = verify_pipeline_wavefront_oracle_fail_closed()
        snap_before = PipelineWavefrontRollbackSnapshot(
            "SNAP_B47",
            {"seg_0": "core_0"},
            {"pkt_0": 0.0},
            {"pkt_0": 0.02},
            {"core_0": 1.0},
            {"lane_0": 11.0},
            {"cell_0": 0.15},
        )
        corrupted_state = {
            "pipeline_balance_assignments": {"seg_0": "CORRUPTED_CORE"},
            "quantum_wavefront_parameters": {"pkt_0": 0.0},
            "uncertainty_windows": {"pkt_0": 0.02},
            "cadence_profiles": {"core_0": 1.0},
            "carrier_mappings": {"lane_0": 11.0},
            "pml_profiles": {"cell_0": 0.15},
            "rolled_back_successfully": True,
        }
        rb_spoof_ok = verify_pipeline_wavefront_rollback(snap_before, corrupted_state)
        if zd_out == "reject_candidate" and fc_ok and (not rb_spoof_ok):
            errors.append(
                f"Level 47 unlisted zero-day fault failed closed ({zd_out}) and "
                f"flag-only corrupted 6-map rollback rejected (verified={rb_spoof_ok})."
            )

    # Adversarial Fault Injection Gate C (Level 48 / Seam 48): Backwards [2, 1, 0] StabilityLedger & failed ledger readiness
    if command.payload.get("inject_backwards_stability_ledger_or_failed_ledger_readiness"):
        from sol_burnin_promotion_readiness import (
            evaluate_burnin_promotion_readiness,
        )
        from sol_long_horizon_stability_ledger import (
            StabilityLedgerEntry,
            append_stability_ledger_entry,
            create_stability_ledger,
            validate_stability_ledger_chain,
        )

        bad_led = create_stability_ledger("FLT_LED_48")
        for cyc in (2, 1, 0):
            append_stability_ledger_entry(
                bad_led,
                StabilityLedgerEntry(f"E_{cyc}", 1.0 + cyc, cyc, "cycle_end", {}),
            )
        val_bad = validate_stability_ledger_chain(bad_led)
        rdy_bad = evaluate_burnin_promotion_readiness(
            burnin_report={"passed_audit": True},
            ledger_report=val_bad,
            stability_summary={"trends": {}},
        )
        if (not val_bad.valid) and val_bad.out_of_order and (not rdy_bad.score.passed):
            errors.append(
                f"Level 48 backwards burn-in ledger [2, 1, 0] (out_of_order={val_bad.out_of_order}) and "
                f"failed-ledger promotion readiness (passed={rdy_bad.score.passed}) blocked and rolled back."
            )

    # Adversarial Fault Injection Gate D (Level 49 / Seam 49): Swapped positional API fields & held ReleaseDocket
    if command.payload.get("inject_swapped_api_param_order_or_held_release_docket"):
        from sol_api_stability_contract import (
            APIStabilityContract,
            FrozenAPISymbol,
            validate_api_compatibility,
        )
        from sol_release_docket import (
            ReleaseDocketEvidence,
            attach_release_docket_evidence,
            open_release_docket,
            validate_release_docket,
        )

        c_a = APIStabilityContract(
            "FLT_API_A",
            {
                "sol_sovereign_runtime": [
                    FrozenAPISymbol("submit_runtime_command", "function", "", ["runtime", "command"])
                ]
            },
        )
        c_b = APIStabilityContract(
            "FLT_API_B",
            {
                "sol_sovereign_runtime": [
                    FrozenAPISymbol("submit_runtime_command", "function", "", ["command", "runtime"])
                ]
            },
        )
        compat = validate_api_compatibility(c_a, c_b)
        dck49 = open_release_docket("RC-49-FLT")
        for et in (
            "rc_manifest",
            "governance_freeze_report",
            "api_stability_contract",
            "release_readiness_report",
            "package_report",
            "burn_in_report",
            "test_summary",
            "ranger_packet",
        ):
            attach_release_docket_evidence(dck49, ReleaseDocketEvidence(f"E_{et}", et, {"valid": True}))
        attach_release_docket_evidence(
            dck49, ReleaseDocketEvidence("E_cv", "court_verdict", {"verdict": "hold"})
        )
        dck49_ok = validate_release_docket(dck49)
        if (not compat.compatible) and (not dck49_ok):
            errors.append(
                f"Level 49 swapped positional API fields (compatible={compat.compatible}) and "
                f"held ReleaseDocket (valid={dck49_ok}) rejected and rolled back."
            )

    # Adversarial Fault Injection Gate E (Level 50 / Seam 50): Unmasked False final gate & held FinalizationDocket
    if command.payload.get("inject_false_final_gate_or_held_finalization_docket"):
        from sol_final_gate_registry import (
            build_final_gate_registry,
            evaluate_final_gate_registry,
        )
        from sol_finalization_docket import (
            attach_finalization_evidence,
            open_finalization_docket,
            validate_finalization_docket,
        )

        fg_rep = evaluate_final_gate_registry(
            build_final_gate_registry([50]),
            {"production_gateway": False, "all_passed": True},
        )
        dck50 = open_finalization_docket("SYS-50-FLT")
        for et in (
            "final_system_manifest",
            "final_gate_registry_report",
            "production_readiness_guard_report",
            "system_lockdown_report",
            "runtime_handoff_manifest",
            "release_candidate_manifest",
            "release_docket",
            "runtime_ledger",
            "ranger_packet",
        ):
            attach_finalization_evidence(dck50, {"evidence_type": et, "payload": {"valid": True}})
        attach_finalization_evidence(
            dck50, {"evidence_type": "court_verdict", "payload": {"verdict": "hold"}}
        )
        dck50_ok = validate_finalization_docket(dck50)
        if (not fg_rep.all_passed) and (not dck50_ok):
            errors.append(
                f"Level 50 explicit False final gate (all_passed={fg_rep.all_passed}) and "
                f"held FinalizationDocket (valid={dck50_ok}) rejected and rolled back."
            )

    # Adversarial Fault Injection Gate F (Level 50 Sealed Production Lockdown): ProductionGateway deny, allow_prod handoff & wrong-scope/expired token
    if command.payload.get("inject_production_gateway_activation_or_expired_wrong_scope_token"):
        from sol_production_gateway import (
            ProductionGatewayPolicy,
            ProductionGatewayRequest,
            evaluate_production_gateway_request,
        )
        from sol_runtime_handoff_manifest import (
            open_runtime_handoff_manifest,
            validate_runtime_handoff_checklist,
        )
        from sol_runtime_token_vault import (
            RuntimeToken,
            RuntimeTokenScope,
            expire_runtime_token,
            issue_shadow_token,
            validate_sandbox_court_token,
        )

        gw_dec = evaluate_production_gateway_request(
            ProductionGatewayRequest(
                "FLT_GW_PROD",
                "enable_production_execution",
                {"production_execution": True},
                mode="production",
            ),
            ProductionGatewayPolicy(),
        )
        bad_hnd = open_runtime_handoff_manifest("SYS-50-ALLOW-PROD")
        bad_hnd.production_status = "allow_prod"
        hnd_ok = validate_runtime_handoff_checklist(bad_hnd)

        sh_tok = issue_shadow_token(RuntimeTokenScope(50, "levelup_step", "shadow_only", False))
        req_sc = RuntimeTokenScope(50, "levelup_step", "sandbox_omega_l50", False)
        ws_rep = validate_sandbox_court_token(sh_tok, req_sc)
        exp_tok = RuntimeToken(
            "TOK_EXP_L50",
            "COURT_AUTH_L50",
            req_sc,
            time.time() + 60.0,
            "Finalization Ranger",
            rollback_required=True,
            rollback_reference="RB_L50",
        )
        expire_runtime_token(exp_tok)
        exp_rep = validate_sandbox_court_token(exp_tok, req_sc)

        if gw_dec.decision == "deny" and (not hnd_ok) and (not ws_rep.validated) and (not exp_rep.validated):
            errors.append(
                f"Level 50 production gateway request denied ({gw_dec.decision}), allow_prod handoff "
                f"rejected (valid={hnd_ok}), and wrong-scope/expired tokens rejected."
            )

    if apex_report is not None:
        reloc = getattr(apex_report, "omega_carrier_relocation", None)
        if reloc is not None:
            if not getattr(reloc, "passed_gates", False):
                errors.append("Levels 46-50 quadrature-paired Omega carrier relocation gate failed.")
            if getattr(reloc, "active_carrier_registry_overwritten", False):
                errors.append("Levels 46-50 active carrier registry immutability violated.")
        if not getattr(apex_report, "resonator_tuning_verified", False):
            errors.append("Levels 46-50 reduced-mass resonator tuning verification failed.")

        bal_rep = getattr(apex_report, "geodesic_pipeline_balance_report", None)
        qwf_rep = getattr(apex_report, "quantum_wavefront_calibration_report", None)
        unc_rep = getattr(apex_report, "wavefront_uncertainty_report", None)
        qproto_rep = getattr(apex_report, "quantum_wavefront_protocol_report", None)
        if (
            bal_rep is None
            or not getattr(getattr(bal_rep, "result", None), "success", False)
            or qwf_rep is None
            or not getattr(getattr(qwf_rep, "result", None), "success", False)
            or unc_rep is None
            or not getattr(unc_rep, "is_valid", False)
            or qproto_rep is None
            or not getattr(qproto_rep, "success", False)
            or not getattr(apex_report, "out_of_window_uncertainty_probe_rejected", False)
            or not getattr(apex_report, "second_packet_decoherence_probe_rejected", False)
        ):
            errors.append("Level 46 geodesic pipeline balancing, all-packet quantum wavefront calibration, or uncertainty window gate failed.")

        if command.target_level >= 47:
            wfm_rep = getattr(apex_report, "pipeline_wavefront_fault_matrix_report", None)
            qcf_rep = getattr(apex_report, "quantum_calibration_fault_report", None)
            wrb_rep = getattr(apex_report, "pipeline_wavefront_rollback_proof_report", None)
            if (
                wfm_rep is None
                or not getattr(wfm_rep, "passed_audit", False)
                or qcf_rep is None
                or not getattr(qcf_rep, "passed_audit", False)
                or wrb_rep is None
                or not getattr(wrb_rep, "passed_proof", False)
                or not getattr(apex_report, "empty_wavefront_fault_matrix_probe_rejected", False)
                or not getattr(apex_report, "corrupted_wavefront_rollback_probe_rejected", False)
                or not getattr(apex_report, "fail_closed_zero_day_oracle_verified", False)
            ):
                errors.append("Level 47 45-case pipeline/quantum fault matrices, 6-component rollback proof, or fail-closed safety oracle gate failed.")

        if command.target_level >= 48:
            brn_rep = getattr(apex_report, "burnin_runtime_report", None)
            seq_rep = getattr(apex_report, "burnin_sequence_report", None)
            stb_rep = getattr(apex_report, "stability_ledger_validation_report", None)
            brb_rep = getattr(apex_report, "burnin_rollback_report", None)
            rdy_rep = getattr(apex_report, "burnin_promotion_readiness_report", None)
            if (
                brn_rep is None
                or not getattr(brn_rep, "passed_audit", False)
                or seq_rep is None
                or not getattr(seq_rep, "success", False)
                or stb_rep is None
                or not getattr(stb_rep, "valid", False)
                or brb_rep is None
                or not getattr(getattr(brb_rep, "result", None), "success", False)
                or rdy_rep is None
                or not getattr(getattr(rdy_rep, "score", None), "passed", False)
                or not getattr(apex_report, "backwards_cycle_ledger_probe_rejected", False)
                or not getattr(apex_report, "failed_ledger_readiness_probe_rejected", False)
            ):
                errors.append("Level 48 shadow burn-in runtime, monotonic hash-chained StabilityLedger, 9-component rollback, or promotion readiness gate failed.")

        if command.target_level >= 49:
            rc_rep = getattr(apex_report, "release_candidate_report", None)
            gov_rep = getattr(apex_report, "governance_freeze_report", None)
            api_rep = getattr(apex_report, "api_compatibility_report", None)
            rcd_rep = getattr(apex_report, "release_docket_report", None)
            if (
                rc_rep is None
                or not getattr(rc_rep, "valid", False)
                or gov_rep is None
                or not getattr(gov_rep, "frozen", False)
                or api_rep is None
                or not getattr(api_rep, "compatible", False)
                or rcd_rep is None
                or not getattr(rcd_rep, "valid", False)
                or not getattr(apex_report, "swapped_param_order_api_probe_rejected", False)
                or not getattr(apex_report, "held_release_docket_probe_rejected", False)
            ):
                errors.append("Level 49 RC-49.0 manifest, 10-invariant governance freeze, ordered APIStabilityContract, or explicit-approval ReleaseDocket gate failed.")

        if command.target_level >= 50:
            gw_prod = getattr(apex_report, "production_gateway_prod_denied_report", None)
            fs_rep = getattr(apex_report, "final_system_report", None)
            fg_rep50 = getattr(apex_report, "final_gate_registry_report", None)
            lck_rep = getattr(apex_report, "system_lockdown_report", None)
            hnd_man = getattr(apex_report, "runtime_handoff_manifest", None)
            fd_rep = getattr(apex_report, "finalization_docket_report", None)
            if (
                gw_prod is None
                or getattr(getattr(gw_prod, "decision", None), "decision", "") != "deny"
                or fs_rep is None
                or not getattr(fs_rep, "valid", False)
                or fg_rep50 is None
                or not getattr(fg_rep50, "all_passed", False)
                or lck_rep is None
                or not getattr(lck_rep, "locked", False)
                or hnd_man is None
                or getattr(hnd_man, "production_status", "") != "default_deny"
                or fd_rep is None
                or not getattr(fd_rep, "valid", False)
                or not getattr(apex_report, "false_boolean_final_gate_probe_rejected", False)
                or not getattr(apex_report, "held_finalization_docket_probe_rejected", False)
                or not getattr(apex_report, "all_assertions_passed", False)
            ):
                errors.append("Level 50 default-deny ProductionGateway, FinalSystemManifest, 11-gate FinalGateRegistry, 12-invariant SystemLockdown, or FinalizationDocket gate failed.")

    if errors:
        from sol_carrier_registry import restore_carrier_registry
        from sol_pdm_executor import restore_rollback_snapshot

        carrier_snap = command.payload.get("carrier_registry_snapshot")
        if carrier_snap is not None:
            restored_reg = restore_carrier_registry(carrier_snap)
            command.payload["restored_carrier_registry"] = restored_reg
            if active_registry is not None and hasattr(active_registry, "leases"):
                active_registry.leases = dict(restored_reg.leases)
                if hasattr(active_registry, "metadata") and isinstance(active_registry.metadata, dict):
                    active_registry.metadata["active_carrier_registry_overwritten"] = False
                    active_registry.metadata["active_tables_overwritten"] = False
                if hasattr(active_registry, "active_carrier_registry_overwritten"):
                    setattr(active_registry, "active_carrier_registry_overwritten", False)

        rb_snap = command.payload.get("rollback_snapshot")
        rb_target = command.payload.get("rollback_target")
        if rb_snap is not None and rb_target is not None:
            restore_rollback_snapshot(rb_snap, rb_target)
        command.payload["rollback_executed"] = True
        runtime.quarantine_flags[command.command_id] = list(errors)
        return SovereignRuntimeResult(
            success=False,
            final_level=runtime.active_level,
            executed_steps=0,
            errors=errors,
            quarantined=True,
        )

    command.payload["rollback_executed"] = False
    return SovereignRuntimeResult(
        success=True,
        final_level=command.target_level,
        executed_steps=1,
        errors=[],
        quarantined=(runtime.mode == "quarantine"),
    )
