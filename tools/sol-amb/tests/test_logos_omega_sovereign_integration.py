#!/usr/bin/env python3
"""
End-to-End Verification Suite: Live `LogosVM` Level 11 & `sol_sovereign_runtime`
Omega (ω) CSM Integration (`tools/sol-amb/tests/test_logos_omega_sovereign_integration.py`)
==========================================================================================
Verifies:
  1. Reduced-mass coupled resonator tuning (`2 * w0 = M * omega_k^2`) & unreduced detuning guard,
  2. Parabolic PML bus boundary Lyapunov kinetic-energy contraction & over-unity blowup guard,
  3. Quadrature-paired shadow carrier relocation & active `CarrierRegistry` immutability,
  4. PCC-gated `sol_sovereign_runtime` execution (`shadow` & court-token `sandbox`),
     4-Ranger `PromotionCourt` approval, tamper-evident `RuntimeLedger`, multi-cycle
     shadow `BurnInRuntime`, and 5-way adversarial fault-injection + automatic rollback,
  5. Full 17-basin `SOLEngine` RK4 Level 11 `LOAD_16`/`QUERY_16` recall parity across Cases A–D
     and sacred `sol_engine.py` / `default_graph.json` SHA-256 immutability.
"""

from __future__ import annotations

import copy
import math
import sys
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

from coding_library.sovereign_domain import BoundaryRanger
from sol_amb.omega_sovereign_bridge import AMBLogosOmegaSovereignBridge
from sol_carrier_registry import snapshot_carrier_registry
from sol_lane_fabric import LaneFabric
from sol_logos_level11_omega_csm import (
    LEGACY_NONPRIME_LEVEL11_PERIODS,
    RELOCATED_PRIME_OMEGA_PERIODS,
    OmegaCSMPMLBusDamper,
    OmegaLogosLevel11VM,
    build_default_level11_carrier_registry,
    build_omega_resonator_w0_schedule,
    compute_omega_reduced_mass_w0,
    measure_coupled_resonator_lock,
    relocate_level11_carriers_shadow,
    verify_omega_reduced_mass_tuning,
)
from sol_pdm_executor import capture_rollback_snapshot
from sol_sovereign_runtime import (
    SovereignRuntimeCommand,
    SovereignRuntimePolicy,
    build_sovereign_runtime,
    execute_shadow_omega_csm_level11_command,
)
from tools.cloud.job_entrypoint import verify_sacred_hashes


def test_reduced_mass_resonator_tuning_and_detuned_rejection() -> None:
    dt = 0.04
    mass = 20.0
    periods = RELOCATED_PRIME_OMEGA_PERIODS

    w0_sched = build_omega_resonator_w0_schedule(
        periods, dt=dt, host_mass=mass, battery_mass=mass
    )
    for p_k, w0_k in zip(periods, w0_sched):
        omega_k = (2.0 * math.pi) / (p_k * dt)
        # Lean Theorem OW4a: 2 * w0 = M * omega_k^2
        assert math.isclose(2.0 * w0_k, mass * (omega_k ** 2), rel_tol=1e-12)
        assert math.isclose(w0_k, compute_omega_reduced_mass_w0(p_k, dt, mass, mass), rel_tol=1e-12)

    ok_tuned, reasons_tuned = verify_omega_reduced_mass_tuning(
        periods, w0_sched, dt=dt, host_mass=mass, battery_mass=mass
    )
    assert ok_tuned is True
    assert "OMEGA_RESONATOR_ALL_REDUCED_MASS_LOCKED" in reasons_tuned

    lock_tuned = measure_coupled_resonator_lock(periods, w0_sched, dt=dt, mass=mass)
    assert lock_tuned["all_locked"] is True
    assert lock_tuned["min_projection"] >= 1.35

    # Lean Witness OW4b: unreduced w0 = M * omega_k^2 detunes to sqrt(2)*omega_k
    detuned_w0 = tuple(mass * (((2.0 * math.pi) / (p_k * dt)) ** 2) for p_k in periods)
    ok_detuned, reasons_detuned = verify_omega_reduced_mass_tuning(
        periods, detuned_w0, dt=dt, host_mass=mass, battery_mass=mass
    )
    assert ok_detuned is False
    assert any("UNREDUCED_OR_DETUNED_W0" in r for r in reasons_detuned)

    lock_detuned = measure_coupled_resonator_lock(periods, detuned_w0, dt=dt, mass=mass)
    assert lock_detuned["all_locked"] is False


def test_parabolic_pml_bus_damper_lyapunov_contraction_and_overunity_rejection() -> None:
    damper = OmegaCSMPMLBusDamper(
        num_bus_lanes=2, grid_size=32, pml_cells=6, core_gamma=0.002, boundary_gamma=0.15
    )
    guard_ok, _ = damper.verify_guard()
    assert guard_ok is True

    rep = damper.run_bus_absorption(steps=16, enforce_subunity_guard=True)
    assert rep.passed_gates is True
    assert rep.lyapunov_monotone is True
    assert rep.absorbed_energy > 0.0
    assert 0.0 <= rep.final_kinetic_energy < rep.initial_kinetic_energy
    assert rep.reflection_score <= 0.05

    boundary_ranger = BoundaryRanger(lib_agent=_SOL_RSI / "coding_library")
    pkt = boundary_ranger.observe_pml_profile(rep.lane_profiles[0], mission_id="TEST_PML")
    assert pkt.recommendation == "observe"
    assert pkt.evidence["boundaries_configured"] is True

    # Lean Witness OW4d: over-unity boundary_gamma = 2.2 > 2.0 causes energy blowup
    bad_damper = OmegaCSMPMLBusDamper(
        num_bus_lanes=2, grid_size=32, pml_cells=6, core_gamma=0.002, boundary_gamma=2.2
    )
    bad_guard, bad_reasons = bad_damper.verify_guard()
    assert bad_guard is False
    assert "OMEGA_PML_OVERUNITY_AMPLIFICATION_RISK" in bad_reasons

    blocked_rep = bad_damper.run_bus_absorption(steps=8, enforce_subunity_guard=True)
    assert blocked_rep.passed_gates is False

    blowup_rep = bad_damper.run_bus_absorption(steps=4, enforce_subunity_guard=False)
    assert blowup_rep.lyapunov_monotone is False
    assert blowup_rep.absorbed_energy < 0.0


def test_quadrature_paired_shadow_carrier_relocation_and_registry_immutability() -> None:
    active_reg = build_default_level11_carrier_registry()
    before_leases = copy.deepcopy(active_reg.leases)

    outcome = relocate_level11_carriers_shadow(
        active_registry=active_reg,
        source_periods=LEGACY_NONPRIME_LEVEL11_PERIODS,
        target_periods=RELOCATED_PRIME_OMEGA_PERIODS,
        quadrature_paired=True,
    )
    assert outcome.passed_gates is True
    assert outcome.quadrature_pairing_preserved is True
    assert outcome.carrier_schedule_injective is True
    assert outcome.active_carrier_registry_overwritten is False
    assert outcome.relocated_periods == RELOCATED_PRIME_OMEGA_PERIODS
    assert active_reg.leases == before_leases

    # Split quadrature relocation fails gate while leaving active registry untouched
    broken = relocate_level11_carriers_shadow(
        active_registry=active_reg,
        source_periods=LEGACY_NONPRIME_LEVEL11_PERIODS,
        target_periods=RELOCATED_PRIME_OMEGA_PERIODS,
        quadrature_paired=False,
    )
    assert broken.passed_gates is False
    assert broken.quadrature_pairing_preserved is False
    assert broken.active_carrier_registry_overwritten is False
    assert active_reg.leases == before_leases


def test_sovereign_runtime_pcc_gating_4_ranger_court_and_5_fault_rollbacks() -> None:
    bridge = AMBLogosOmegaSovereignBridge(synthesis_mode="auto")
    report = bridge.run(
        runtime_mode="sandbox",
        include_full_sol_engine=False,
        burnin_cycles=4,
        run_fault_audit=True,
    )

    assert report.rc2_capability_valid is True
    assert report.rc2_capability_resolution.capability_status == "capability_resolved"
    assert report.rc2_capability_resolution.production_mutation_allowed is False
    assert report.rc2_admission_decision.admission_status == "pass_admitted"
    assert report.pcc_certificate.kernel_approved is True

    assert report.sovereign_runtime_result.success is True
    assert report.sovereign_runtime_result.final_level == 11
    assert report.fast_execution_report.all_cases_passed is True
    assert report.fast_execution_report.active_tables_overwritten is False
    assert [c.recalled_word for c in report.fast_execution_report.cases] == [
        0xACF1,
        0xFFFF,
        0xAAAA,
        0xACF0,
    ]

    assert len(report.ranger_packets) == 7
    assert report.promotion_court_approved is True
    assert report.runtime_ledger_report.passed_validation is True
    entry_types = {e.entry_type for e in report.runtime_ledger_report.entries}
    assert "pcc_pass_certificate" in entry_types
    assert "omega_csm_level11_execution" in entry_types
    assert "ranger_packet" in entry_types

    assert report.burnin_report is not None
    assert report.burnin_report.passed_audit is True
    assert report.burnin_report.result.cycles_completed == 4
    assert report.burnin_carrier_registry_stable is True
    assert report.burnin_active_tables_untouched is True

    assert len(report.fault_audit_cases) == 5
    assert report.all_fault_audits_passed is True

    # Sandbox mode without court_token MUST raise ValueError
    rt_sbx = build_sovereign_runtime(SovereignRuntimePolicy(allow_production_execution=False))
    rt_sbx.mode = "sandbox"
    rt_sbx.active_level = 10
    reg = build_default_level11_carrier_registry()
    fab = LaneFabric.for_width(16)
    bad_sbx_cmd = SovereignRuntimeCommand(
        command_id="CMD_MISSING_SANDBOX_TOKEN",
        target_level=11,
        operation="omega_csm_level11_relocate_and_execute",
        mode="sandbox",
        payload={
            "court_token": None,
            "ranger_observer": "Phase Ranger",
            "rollback_snapshot": capture_rollback_snapshot(fab),
            "carrier_registry_snapshot": snapshot_carrier_registry(reg),
            "pcc_certificate": report.pcc_certificate,
            "rc2_admission_decision": report.rc2_admission_decision,
        },
    )
    with pytest.raises(ValueError, match="Court token is required"):
        execute_shadow_omega_csm_level11_command(rt_sbx, bad_sbx_cmd)


def test_full_sol_engine_rk4_level11_recall_and_sacred_sha256_immutability() -> None:
    sacred_before = verify_sacred_hashes(_SOL_ROOT)

    bridge = AMBLogosOmegaSovereignBridge(synthesis_mode="auto")
    report = bridge.run(
        runtime_mode="shadow",
        include_full_sol_engine=True,
        burnin_cycles=0,
        run_fault_audit=False,
    )

    assert report.full_engine_runtime_result is not None
    assert report.full_engine_runtime_result.success is True
    assert report.full_engine_execution_report is not None
    full_rep = report.full_engine_execution_report
    assert full_rep.all_cases_passed is True
    assert full_rep.worst_min_active_register_mass >= 14.0
    assert full_rep.active_tables_overwritten is False
    assert [c.recalled_word for c in full_rep.cases] == [0xACF1, 0xFFFF, 0xAAAA, 0xACF0]

    sacred_after = verify_sacred_hashes(_SOL_ROOT)
    assert sacred_before == sacred_after
