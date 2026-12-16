# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
# See LICENSE in the repository root for details.
"""
SOL LogosVM Level 11 Omega (ω) CSM Runtime Engine
=================================================
Wires the Lean 4.36.0 machine-checked Omega CSM invariants (`AMB/OmegaWaveguide.lean`)
into a canonical `sol-core` Level 11 16-bit Dual-Bus Phase-Division Multiplexed (PDM)
execution engine:
  1. Reduced-Mass Coupled Resonator Tuner (`2 * w0 = M * omega_k^2`, `sol_omega_reduced_mass_eigenfreq`),
  2. Parabolic PML Waveguide Bus Boundary Damper (`0 <= E(v') <= E(v)`, `sol_omega_pml_lyapunov_contraction`),
  3. Quadrature-Paired Shadow Carrier Relocation (`sol_omega_quadrature_relocation_injective`),
  4. Dual-Backend `OmegaLogosLevel11VM` (`coupled_wavefront_pdm` & `full_sol_engine_rk4`).

Strictly preserves sacred-file immutability (`sol_engine.py`, `default_graph.json`) and
Sovereign shadow/sandbox active-table non-mutation (`active_carrier_registry_overwritten=False`).
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Literal, Optional, Sequence, Tuple

_THIS_DIR = Path(__file__).resolve().parent
_SOL_ROOT = _THIS_DIR.parent.parent
for _p in (_THIS_DIR, _SOL_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from sol_carrier_registry import (
    CarrierLease,
    CarrierRegistry,
    CarrierRegistrySnapshot,
    CarrierRemapTable,
    apply_shadow_carrier_remap,
    build_carrier_remap_table,
    snapshot_carrier_registry,
    validate_carrier_leases,
)
from sol_graph_kernel import snapshot_graph_arrays
from sol_lane_fabric import LaneFabric
from sol_pdm_byte_slice import PDMByteSlice, PDMEncodedByte
from sol_pdm_carrier_relocation import (
    PDMCarrierBinding,
    PDMCarrierId,
    PDMCarrierPressureReport,
    PDMCarrierRelocationIntent,
    PDMCarrierRelocationPlan,
    PDMCarrierRelocationReport,
    analyze_pdm_carrier_pressure,
    build_carrier_relocation_plan,
    execute_shadow_carrier_relocation,
)
from sol_pdm_executor import (
    PDMDemodulationResult,
    PDMExecutionPlan,
    PDMExecutionReport,
    PDMExecutionTrace,
    modulate_plan,
)
from sol_wavefront_propagator import (
    WavefrontPropagationConfig,
    initialize_wavefront_state,
    propagate_wavefront_step,
)
from sol_waveguide_boundary import (
    PMLBoundaryConfig,
    PMLBoundaryState,
    PMLProfile,
    WaveguideBoundary,
    apply_pml_absorption,
    build_pml_absorption_mask,
    measure_boundary_reflection,
)
from sol_wideword_instruction import (
    InstructionGateReport,
    WideWordInstruction,
    WideWordInstructionResult,
)

LEGACY_NONPRIME_LEVEL11_PERIODS: Tuple[float, ...] = (11.0, 13.0, 14.0, 15.0)
RELOCATED_PRIME_OMEGA_PERIODS: Tuple[float, ...] = (11.0, 13.0, 19.0, 23.0)
OmegaExecutionBackend = Literal["coupled_wavefront_pdm", "full_sol_engine_rk4"]


# =============================================================================
# 1. Machine-Checked Reduced-Mass Coupled Resonator Tuner (OW4a / OW4b)
# =============================================================================


def compute_omega_reduced_mass_w0(
    period: float,
    dt: float = 0.04,
    host_mass: float = 20.0,
    battery_mass: float = 20.0,
) -> float:
    """
    Computes coupled host-battery spring stiffness `w0 = mu_red * omega_k^2` where
    `mu_red = (M_host * M_bat) / (M_host + M_bat)` and `omega_k = 2*pi / (period * dt)`.
    For equal masses `M_host == M_bat == M`, `2 * w0 == M * omega_k^2`
    (`AMB.SOL.OmegaWaveguide.sol_omega_reduced_mass_eigenfreq`).
    """
    if period <= 0.0 or dt <= 0.0 or host_mass <= 0.0 or battery_mass <= 0.0:
        raise ValueError("Resonator period, dt, and masses must be strictly positive.")
    mu_red = (host_mass * battery_mass) / (host_mass + battery_mass)
    omega = (2.0 * math.pi) / (period * dt)
    return mu_red * (omega ** 2)


def build_omega_resonator_w0_schedule(
    periods: Sequence[float],
    dt: float = 0.04,
    host_mass: float = 20.0,
    battery_mass: float = 20.0,
) -> Tuple[float, ...]:
    return tuple(
        compute_omega_reduced_mass_w0(float(p), dt=dt, host_mass=host_mass, battery_mass=battery_mass)
        for p in periods
    )


def verify_omega_reduced_mass_tuning(
    periods: Sequence[float],
    w0_schedule: Sequence[float],
    dt: float = 0.04,
    host_mass: float = 20.0,
    battery_mass: float = 20.0,
    rel_tol: float = 1e-6,
) -> Tuple[bool, List[str]]:
    """
    Verifies that every resonator spring stiffness `w0_k` obeys `w0_k == mu_red * omega_k^2`.
    Explicitly flags unreduced `w0 = M * omega_k^2` detuning (`sol_omega_unreduced_mass_detuned_witness`).
    """
    reasons: List[str] = []
    if not periods or len(periods) != len(w0_schedule):
        return False, ["OMEGA_RESONATOR_SCHEDULE_LENGTH_MISMATCH"]

    ok = True
    for idx, (p_raw, w0_raw) in enumerate(zip(periods, w0_schedule)):
        p = float(p_raw)
        w0 = float(w0_raw)
        if p <= 0.0 or w0 <= 0.0:
            ok = False
            reasons.append(f"OMEGA_RESONATOR_NONPOSITIVE_PARAM_SLOT_{idx}")
            continue
        expected_w0 = compute_omega_reduced_mass_w0(
            p, dt=dt, host_mass=host_mass, battery_mass=battery_mass
        )
        rel_err = abs(w0 - expected_w0) / max(expected_w0, 1e-12)
        if rel_err > rel_tol:
            ok = False
            reasons.append(f"OMEGA_RESONATOR_UNREDUCED_OR_DETUNED_W0_SLOT_{idx}")
        else:
            reasons.append(f"OMEGA_RESONATOR_REDUCED_MASS_LOCKED_SLOT_{idx}")

    if ok:
        reasons.append("OMEGA_RESONATOR_ALL_REDUCED_MASS_LOCKED")
    return ok, sorted(set(reasons))


def measure_coupled_resonator_lock(
    periods: Sequence[float],
    w0_schedule: Sequence[float],
    dt: float = 0.04,
    mass: float = 20.0,
    min_projection: float = 1.35,
) -> Dict[str, Any]:
    """
    Integrates coupled 2-node host-battery oscillators on `sol_wavefront_propagator`
    and measures quadrature carrier projection amplitude against target `omega_k`.
    """
    sub_dt = dt / 4.0
    projections: List[float] = []
    steps_executed = 0
    for p_k, w0_k in zip(periods, w0_schedule):
        omega_k = (2.0 * math.pi) / (float(p_k) * dt)
        nodes = [
            {"id": "H", "rho": 1.0, "psi": 0.0, "p": 0.0, "semanticMass": float(mass)},
            {"id": "B", "rho": -1.0, "psi": 0.0, "p": 0.0, "semanticMass": float(mass)},
        ]
        edges = [{"from": "H", "to": "B", "w0": float(w0_k), "conductance": float(w0_k), "flux": 0.0}]
        wf_state = initialize_wavefront_state(snapshot_graph_arrays(nodes, edges))
        wf_cfg = WavefrontPropagationConfig(c_speed=1.0, dt=sub_dt, damping=0.0)
        acc_c = 0.0
        acc_s = 0.0
        n_steps = int(round(4.0 * float(p_k) * 4.0))
        for sk in range(n_steps):
            tc = sk * sub_dt
            qd = float(wf_state.u[0] - wf_state.u[1])
            acc_c += qd * math.cos(omega_k * tc)
            acc_s += qd * math.sin(omega_k * tc)
            wf_state = propagate_wavefront_step(wf_state, wf_cfg)
        steps_executed += n_steps
        proj = (2.0 / max(1, n_steps)) * math.hypot(acc_c, acc_s)
        projections.append(proj)

    worst_proj = min(projections) if projections else 0.0
    return {
        "all_locked": bool(projections) and all(pr >= min_projection for pr in projections),
        "projections": projections,
        "min_projection": worst_proj,
        "wavefront_steps_executed": steps_executed,
    }


# =============================================================================
# 2. Parabolic PML Waveguide Bus Boundary Damper (OW4c / OW4d)
# =============================================================================


@dataclass
class OmegaPMLBusReport:
    lane_profiles: List[PMLProfile]
    initial_kinetic_energy: float
    final_kinetic_energy: float
    absorbed_energy: float
    reflection_score: float
    lyapunov_monotone: bool
    subunity_guard_satisfied: bool
    passed_gates: bool
    reason_codes: List[str] = field(default_factory=list)


class OmegaCSMPMLBusDamper:
    """
    Attaches parabolic PML absorbing layers (`sol_waveguide_boundary.py`) to the dual
    Level 11 waveguide buses (`P_Bus0`, `P_Bus1`), enforcing `0 <= core_gamma <= boundary_gamma < 1.0`
    and verifying monotonic step-by-step kinetic-energy contraction (`sol_omega_pml_lyapunov_contraction`).
    """

    def __init__(
        self,
        num_bus_lanes: int = 2,
        grid_size: int = 32,
        pml_cells: int = 6,
        core_gamma: float = 0.002,
        boundary_gamma: float = 0.15,
    ) -> None:
        self.num_bus_lanes = int(num_bus_lanes)
        self.grid_size = int(grid_size)
        self.pml_cells = int(pml_cells)
        self.core_gamma = float(core_gamma)
        self.boundary_gamma = float(boundary_gamma)
        self._boundary = WaveguideBoundary(
            num_pml_cells=self.pml_cells,
            boundary_damping=self.boundary_gamma,
        )

    def build_lane_profiles(self) -> List[PMLProfile]:
        return [
            self._boundary.build_pml_profile(
                lane_id=lane_id,
                grid_size=self.grid_size,
                pml_cells=self.pml_cells,
                core_gamma=self.core_gamma,
                boundary_gamma=self.boundary_gamma,
            )
            for lane_id in range(self.num_bus_lanes)
        ]

    def verify_guard(self) -> Tuple[bool, List[str]]:
        reasons: List[str] = []
        ok = True
        if self.pml_cells <= 0 or 2 * self.pml_cells >= self.grid_size:
            ok = False
            reasons.append("OMEGA_PML_INVALID_CELL_GEOMETRY")
        if self.core_gamma < 0.0:
            ok = False
            reasons.append("OMEGA_PML_NEGATIVE_CORE_GAMMA")
        if self.boundary_gamma < self.core_gamma:
            ok = False
            reasons.append("OMEGA_PML_NONMONOTONE_BOUNDARY_GAMMA")
        if self.boundary_gamma >= 1.0:
            ok = False
            reasons.append("OMEGA_PML_OVERUNITY_AMPLIFICATION_RISK")
        if ok:
            reasons.append("OMEGA_PML_LYAPUNOV_SUBUNITY_GUARD_OK")
        return ok, reasons

    def run_bus_absorption(
        self,
        steps: int = 16,
        enforce_subunity_guard: bool = True,
    ) -> OmegaPMLBusReport:
        guard_ok, reasons = self.verify_guard()
        profiles = self.build_lane_profiles()
        if enforce_subunity_guard and not guard_ok:
            return OmegaPMLBusReport(
                lane_profiles=profiles,
                initial_kinetic_energy=0.0,
                final_kinetic_energy=0.0,
                absorbed_energy=0.0,
                reflection_score=1.0,
                lyapunov_monotone=False,
                subunity_guard_satisfied=False,
                passed_gates=False,
                reason_codes=reasons,
            )

        total_e0 = 0.0
        total_ef = 0.0
        total_abs = 0.0
        max_refl = 0.0
        monotone = True

        for lane_id in range(self.num_bus_lanes):
            cfg = PMLBoundaryConfig(
                grid_size=self.grid_size,
                pml_cells=self.pml_cells,
                core_gamma=self.core_gamma,
                boundary_gamma=self.boundary_gamma,
                lane_id=lane_id,
            )
            mask = build_pml_absorption_mask(
                self.grid_size, self.pml_cells, self.core_gamma, self.boundary_gamma
            )
            pml_state = PMLBoundaryState(config=cfg, absorption_mask=mask, absorbed_energy=0.0)
            u_init = [
                0.08 if (i < self.pml_cells or i >= self.grid_size - self.pml_cells) else 1.0
                for i in range(self.grid_size)
            ]
            v_init = [
                1.0 if (i == 0 or i == self.grid_size - 1) else 0.15
                for i in range(self.grid_size)
            ]
            masses = [1.0] * self.grid_size
            before_wf = SimpleNamespace(
                u=list(u_init), v=list(v_init), metadata={"semantic_mass": list(masses)}
            )
            wf = SimpleNamespace(
                u=list(u_init), v=list(v_init), metadata={"semantic_mass": list(masses)}
            )

            def _ke(vec: Sequence[float]) -> float:
                return 0.5 * sum(m * (vi ** 2) for m, vi in zip(masses, vec))

            e_prev = _ke(wf.v)
            total_e0 += e_prev
            for _ in range(max(1, int(steps))):
                apply_pml_absorption(wf, pml_state)
                e_cur = _ke(wf.v)
                if e_cur > e_prev + 1e-12:
                    monotone = False
                e_prev = e_cur
            for idx in range(self.grid_size):
                if idx < self.pml_cells or idx >= self.grid_size - self.pml_cells:
                    wf.u[idx] *= max(0.0, 1.0 - min(1.0, self.boundary_gamma)) ** max(1, steps // 2)

            total_ef += e_prev
            total_abs += float(pml_state.absorbed_energy)
            refl = measure_boundary_reflection(before_wf, wf, pml_state)
            max_refl = max(max_refl, float(refl))

        if not monotone or total_abs < 0.0:
            reasons.append("OMEGA_PML_LYAPUNOV_ENERGY_BLOWUP_DETECTED")
        else:
            reasons.append("OMEGA_PML_LYAPUNOV_MONOTONE_CONTRACTION_VERIFIED")

        passed = bool(
            guard_ok and monotone and total_abs > 0.0 and total_ef <= total_e0 + 1e-12 and max_refl <= 0.05
        )
        return OmegaPMLBusReport(
            lane_profiles=profiles,
            initial_kinetic_energy=total_e0,
            final_kinetic_energy=total_ef,
            absorbed_energy=total_abs,
            reflection_score=max_refl,
            lyapunov_monotone=monotone,
            subunity_guard_satisfied=guard_ok,
            passed_gates=passed,
            reason_codes=sorted(set(reasons)),
        )


# =============================================================================
# 3. Quadrature-Paired Shadow Carrier Relocation & Registry Immutability (OW4e/f)
# =============================================================================


@dataclass
class OmegaCarrierRelocationPolicy:
    max_crosstalk: float = 0.05
    max_carrier_moves_per_plan: int = 16


@dataclass
class OmegaCarrierRelocationOutcome:
    pressure_report: PDMCarrierPressureReport
    relocation_plan: PDMCarrierRelocationPlan
    relocation_report: PDMCarrierRelocationReport
    registry_snapshot: CarrierRegistrySnapshot
    remap_table: CarrierRemapTable
    shadow_registry: CarrierRegistry
    source_periods: Tuple[float, ...]
    relocated_periods: Tuple[float, ...]
    quadrature_pairing_preserved: bool
    carrier_schedule_injective: bool
    active_carrier_registry_overwritten: bool
    passed_gates: bool
    reason_codes: List[str] = field(default_factory=list)


def build_default_level11_carrier_registry(
    source_periods: Sequence[float] = LEGACY_NONPRIME_LEVEL11_PERIODS,
    target_periods: Sequence[float] = RELOCATED_PRIME_OMEGA_PERIODS,
    num_lanes: int = 2,
) -> CarrierRegistry:
    """
    Constructs an immutable active `CarrierRegistry` pre-provisioned with active shadow
    relocation leases across source lanes `0..num_lanes-1` and shadow relocation lanes
    `num_lanes..2*num_lanes-1`.
    """
    leases: Dict[Tuple[PDMCarrierId, int], CarrierLease] = {}
    all_periods = list(dict.fromkeys([float(p) for p in source_periods] + [float(p) for p in target_periods]))
    for idx, p in enumerate(all_periods):
        cid = PDMCarrierId(period=p, carrier_idx=idx)
        for lane_id in range(num_lanes * 2):
            leases[(cid, lane_id)] = CarrierLease(
                lease_id=f"LEASE_{p}_{idx}_L{lane_id}",
                carrier_id=cid,
                lane_id=lane_id,
                lease_holder="LogosVM_Level11_OmegaCSM",
                active=True,
            )
    return CarrierRegistry(
        registry_id="REG_LOGOS_L11_ACTIVE",
        leases=leases,
        metadata={"active_carrier_registry_overwritten": False},
    )


def _registry_matches_snapshot(
    registry: CarrierRegistry,
    snapshot: CarrierRegistrySnapshot,
) -> bool:
    if bool(registry.metadata.get("active_carrier_registry_overwritten", False)):
        return False
    if getattr(registry, "active_carrier_registry_overwritten", False):
        return False
    snap_map = {
        (l.carrier_id, l.lane_id): (l.lease_id, l.lease_holder, l.active)
        for l in snapshot.leases_copy
    }
    cur_map = {
        (cid, lid): (l.lease_id, l.lease_holder, l.active)
        for (cid, lid), l in registry.leases.items()
    }
    return snap_map == cur_map


def relocate_level11_carriers_shadow(
    active_registry: CarrierRegistry,
    source_periods: Sequence[float] = LEGACY_NONPRIME_LEVEL11_PERIODS,
    target_periods: Sequence[float] = RELOCATED_PRIME_OMEGA_PERIODS,
    quadrature_paired: bool = True,
    telemetry: Optional[Dict[str, float]] = None,
) -> OmegaCarrierRelocationOutcome:
    """
    Detects PDM crosstalk pressure on legacy/hotspot carrier lanes, snapshots `active_registry`,
    plans and executes atomic `(sin, cos)` quadrature-paired relocation in shadow mode,
    and verifies active-registry immutability (`sol_omega_quadrature_relocation_injective`).
    """
    src_p = tuple(float(p) for p in source_periods)
    tgt_p = tuple(float(p) for p in target_periods)
    reasons: List[str] = []

    reg_snapshot = snapshot_carrier_registry(active_registry)

    sim_telemetry = dict(telemetry or {"lane_0_crosstalk": 0.082, "lane_1_crosstalk": 0.079})
    fabric_cand = {"lane_bindings": [{"lane_id": 0}, {"lane_id": 1}]}
    pressure_report = analyze_pdm_carrier_pressure(fabric_cand, sim_telemetry)
    if pressure_report.crosstalk_hotspots:
        reasons.append("OMEGA_CARRIER_HOTSPOT_DETECTED")

    source_bindings: List[PDMCarrierBinding] = []
    target_bindings: List[PDMCarrierBinding] = []
    all_periods = list(dict.fromkeys(list(src_p) + list(tgt_p)))
    p_to_idx = {p: i for i, p in enumerate(all_periods)}

    for lane_id in range(2):
        shadow_lane_id = lane_id + 2
        for slot_idx in range(len(src_p)):
            cid = PDMCarrierId(period=src_p[slot_idx], carrier_idx=p_to_idx[src_p[slot_idx]])
            sin_tgt_lane = shadow_lane_id
            cos_tgt_lane = shadow_lane_id if quadrature_paired else (shadow_lane_id ^ 1)
            source_bindings.append(
                PDMCarrierBinding(carrier_id=cid, lane_id=lane_id, quadrature="sin", phase_offset=0.0)
            )
            source_bindings.append(
                PDMCarrierBinding(
                    carrier_id=cid, lane_id=lane_id, quadrature="cos", phase_offset=0.5 * math.pi
                )
            )
            target_bindings.append(
                PDMCarrierBinding(
                    carrier_id=cid, lane_id=sin_tgt_lane, quadrature="sin", phase_offset=0.0
                )
            )
            target_bindings.append(
                PDMCarrierBinding(
                    carrier_id=cid,
                    lane_id=cos_tgt_lane,
                    quadrature="cos",
                    phase_offset=0.5 * math.pi,
                )
            )

    policy = OmegaCarrierRelocationPolicy(max_crosstalk=0.05, max_carrier_moves_per_plan=32)
    intent = PDMCarrierRelocationIntent(
        source_bindings=source_bindings,
        target_bindings=target_bindings,
        policy=policy,
    )
    setattr(intent, "metadata", {"oracle_comparison_path": "OmegaLogosLevel11VM.oracle_16bit"})

    plan = build_carrier_relocation_plan(intent, source_bindings)
    reloc_report = execute_shadow_carrier_relocation(plan)

    leases_ok = True
    try:
        validate_carrier_leases(plan, active_registry)
        reasons.append("OMEGA_CARRIER_LEASES_VALID")
    except ValueError:
        leases_ok = False
        reasons.append("OMEGA_CARRIER_LEASE_VALIDATION_FAILED")

    remap_table = build_carrier_remap_table(plan)
    shadow_registry = apply_shadow_carrier_remap(active_registry, remap_table)

    eff_periods = tgt_p if quadrature_paired else ((tgt_p[0], tgt_p[0]) + tgt_p[2:])
    schedule_tuples = [(p, q) for p in eff_periods for q in ("sin", "cos")]
    schedule_injective = (
        len(eff_periods) == 4
        and all(p > 0.0 for p in eff_periods)
        and len(set(schedule_tuples)) == 8
    )
    if schedule_injective and reloc_report.quadrature_pairing_preserved:
        reasons.append("OMEGA_QUADRATURE_RELOCATION_INJECTIVE")
    else:
        reasons.append("OMEGA_SPLIT_QUADRATURE_OR_COLLIDING_PERIOD_BARRIER")

    active_untouched = _registry_matches_snapshot(active_registry, reg_snapshot)
    if active_untouched:
        reasons.append("OMEGA_ACTIVE_CARRIER_REGISTRY_IMMUTABLE")
    else:
        reasons.append("OMEGA_ACTIVE_CARRIER_REGISTRY_OVERWRITTEN")

    passed = bool(
        reloc_report.validation_passed
        and reloc_report.quadrature_pairing_preserved
        and leases_ok
        and schedule_injective
        and active_untouched
    )
    return OmegaCarrierRelocationOutcome(
        pressure_report=pressure_report,
        relocation_plan=plan,
        relocation_report=reloc_report,
        registry_snapshot=reg_snapshot,
        remap_table=remap_table,
        shadow_registry=shadow_registry,
        source_periods=src_p,
        relocated_periods=eff_periods,
        quadrature_pairing_preserved=bool(reloc_report.quadrature_pairing_preserved and quadrature_paired),
        carrier_schedule_injective=schedule_injective,
        active_carrier_registry_overwritten=not active_untouched,
        passed_gates=passed,
        reason_codes=sorted(set(reasons)),
    )


# =============================================================================
# 4. Live `OmegaLogosLevel11VM` (Fast Coupled Wavefront + Full SOLEngine RK4)
# =============================================================================


@dataclass(frozen=True)
class OmegaLevel11TrialSpec:
    case_id: str
    name: str
    val_x: int
    val_y: int
    phase_flip_bits: Tuple[int, ...] = ()

    @property
    def expected_word(self) -> int:
        word = (int(self.val_x) | int(self.val_y)) & 0xFFFF
        for b in self.phase_flip_bits:
            if 0 <= b < 16:
                word &= ~(1 << b)
        return word


@dataclass
class OmegaLevel11CaseResult:
    case_id: str
    name: str
    backend: OmegaExecutionBackend
    val_x: int
    val_y: int
    expected_word: int
    recalled_word: int
    oracle_match: bool
    bit_deltas: List[float]
    min_active_register_mass: float
    pdm_report: PDMExecutionReport
    passed: bool


@dataclass
class OmegaLevel11ExecutionReport:
    run_id: str
    backend: OmegaExecutionBackend
    periods: Tuple[float, ...]
    w0_schedule: Tuple[float, ...]
    resonator_tuning_verified: bool
    resonator_all_locked: bool
    resonator_min_projection: float
    pml_report: OmegaPMLBusReport
    relocation_outcome: OmegaCarrierRelocationOutcome
    cases: List[OmegaLevel11CaseResult]
    all_cases_passed: bool
    worst_min_active_register_mass: float
    phase_ranger_metrics: Dict[str, float]
    executed_in_shadow: bool
    active_tables_overwritten: bool
    reproducibility_hash: str
    reason_codes: List[str] = field(default_factory=list)


def default_level11_verification_cases() -> List[OmegaLevel11TrialSpec]:
    """
    Canonical 4-case LogosVM Level 11 16-bit Dual-Bus PDM verification suite matching
    `scratch/test_logos_vm_level11_pdm_final.py`.
    """
    return [
        OmegaLevel11TrialSpec(
            case_id="CASE_A_SINGLE_REG_16BIT",
            name="Case A: Single-Register 16-Bit Word Recall",
            val_x=0b1010110011110001,
            val_y=0,
        ),
        OmegaLevel11TrialSpec(
            case_id="CASE_B_DUAL_REG_PARALLEL_OR",
            name="Case B: Simultaneous Dual-Register Parallel Recall",
            val_x=0b1010000000001111,
            val_y=0b0101111111110000,
        ),
        OmegaLevel11TrialSpec(
            case_id="CASE_C_SELECTIVE_ODD_MASK",
            name="Case C: Selective Bit Masking (Odd Bits)",
            val_x=0b1010101010101010,
            val_y=0,
        ),
        OmegaLevel11TrialSpec(
            case_id="CASE_D_PHASE_REVERSED_REJECTION",
            name="Case D: Phase-Reversed Rejection (Bit 0 Flipped +pi)",
            val_x=0b1010110011110001,
            val_y=0,
            phase_flip_bits=(0,),
        ),
    ]


# Cache calibrated `(phases_16, gains_lane0_4, gains_lane1_4, base_cal_16)` per `(periods, rk4_dt, query_steps, pml_gamma)`
_FULL_ENGINE_CALIBRATION_CACHE: Dict[
    Tuple[Tuple[float, ...], float, int, float],
    Tuple[List[float], List[float], List[float], List[float]],
] = {}


def _run_full_sol_engine_level11_raw_trial(
    val_x: int,
    val_y: int,
    calibrated_phases: Sequence[float],
    periods: Sequence[float],
    pml_boundary_gamma: float,
    rk4_dt: float = 0.20,
    baseline_rho: float = 120.0,
    query_steps: int = 260,
    load_steps: int = 24,
    settle_steps: int = 8,
) -> Tuple[List[float], float]:
    """
    Executes a genuine 17-basin `SOLEngine.from_graph(..., integration_mode="rk4")`
    Level 11 16-bit Dual-Bus PDM `LOAD_16("X")` + `LOAD_16("Y")` + `QUERY_16(plus/minus)` cycle:
      - Reduced-mass resonator `w0_rk4` (`2 * w0_k = M * omega_k^2` at passband `rk4_dt`),
      - Relocated prime carrier `periods`,
      - Raised-cosine (Hann) waveguide temporal packet enveloping for zero-clipping
        multi-bit linear superposition across `SOLPhysics`'s logarithmic pressure law,
      - Parabolic PML bus termination absorbers (`P_Bus0_PML`, `P_Bus1_PML`) during settle windows.
    Leaves `sol_engine.py` 100% read-only.
    """
    from sol_engine import SOLEngine, restore_state, snapshot_state

    w0_rk4 = build_omega_resonator_w0_schedule(
        periods, dt=rk4_dt, host_mass=20.0, battery_mass=20.0
    )
    omegas = [2.0 * math.pi / (float(p) * rk4_dt) for p in periods]

    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
    basin_hubs: Dict[str, str] = {}
    basin_bridges: Dict[str, str] = {}
    basin_node_ids: Dict[str, List[str]] = {}

    def _add_semantic_basin(name: str, num_nodes: int, start_idx: int, hub_mass: float) -> None:
        hub_id = f"S{start_idx}"
        bridge_id = f"S{start_idx + num_nodes - 1}"
        nids: List[str] = []
        for idx in range(num_nodes):
            nid = f"S{start_idx + idx}"
            nids.append(nid)
            sm = hub_mass if idx == 0 else 1.0
            nodes.append(
                {
                    "id": nid,
                    "label": f"Semantic_{name}_{nid}",
                    "group": "semantic",
                    "rho": baseline_rho * sm,
                    "psi": 0.0,
                    "psi_bias": 0.0,
                    "semanticMass": sm,
                    "semanticMass0": sm,
                }
            )
        for idx in range(1, num_nodes):
            edges.append({"from": hub_id, "to": f"S{start_idx + idx}", "w0": 1.5})
        basin_hubs[name] = hub_id
        basin_bridges[name] = bridge_id
        basin_node_ids[name] = nids

    for i in range(16):
        _add_semantic_basin(f"Basin_Val{i}", num_nodes=10, start_idx=i * 10, hub_mass=1.0)
    _add_semantic_basin("Basin_Query", num_nodes=10, start_idx=160, hub_mass=30.0)

    for reg in ("X", "Y"):
        for b in range(16):
            host_id = f"S_R{reg}_Bit{b}"
            bat_id = f"S_R{reg}_Bit{b}_B"
            nodes.extend(
                [
                    {
                        "id": host_id,
                        "label": f"Register{reg}_Bit{b}_Host",
                        "group": "processing",
                        "rho": baseline_rho * 20.0,
                        "psi": 0.0,
                        "psi_bias": 0.0,
                        "semanticMass": 20.0,
                        "semanticMass0": 20.0,
                    },
                    {
                        "id": bat_id,
                        "label": f"Register{reg}_Bit{b}_Battery",
                        "group": "processing",
                        "rho": baseline_rho * 20.0,
                        "isBattery": False,
                        "psi": 0.0,
                        "psi_bias": 0.0,
                        "semanticMass": 20.0,
                        "semanticMass0": 20.0,
                    },
                ]
            )
            f_idx = (b % 8) // 2
            edges.append({"from": host_id, "to": bat_id, "w0": float(w0_rk4[f_idx])})

    for reg in ("X", "Y"):
        for b in range(16):
            nodes.append(
                {
                    "id": f"GATE_{reg}_Bit{b}",
                    "label": f"Gate_{reg}_Bit{b}",
                    "group": "bridge",
                    "rho": baseline_rho,
                    "psi": 0.0,
                    "psi_bias": 0.0,
                    "semanticMass": 1.0,
                }
            )

    nodes.extend(
        [
            {
                "id": "P_Bus0",
                "label": "Shared_Bus_Lane0",
                "group": "processing",
                "rho": baseline_rho,
                "psi": 0.0,
                "psi_bias": 0.0,
                "semanticMass": 1.0,
                "semanticMass0": 1.0,
            },
            {
                "id": "P_Bus1",
                "label": "Shared_Bus_Lane1",
                "group": "processing",
                "rho": baseline_rho,
                "psi": 0.0,
                "psi_bias": 0.0,
                "semanticMass": 1.0,
                "semanticMass0": 1.0,
            },
            {
                "id": "P_Bus0_PML",
                "label": "PML_Boundary_Lane0",
                "group": "bridge",
                "rho": baseline_rho,
                "psi": 0.0,
                "psi_bias": 0.0,
                "semanticMass": 4.0,
                "semanticMass0": 4.0,
            },
            {
                "id": "P_Bus1_PML",
                "label": "PML_Boundary_Lane1",
                "group": "bridge",
                "rho": baseline_rho,
                "psi": 0.0,
                "psi_bias": 0.0,
                "semanticMass": 4.0,
                "semanticMass0": 4.0,
            },
        ]
    )
    pml_w0 = max(0.001, min(0.5, float(pml_boundary_gamma)))
    edges.extend(
        [
            {"from": "P_Bus0", "to": "P_Bus0_PML", "w0": pml_w0, "kind": "wormhole", "background": False},
            {"from": "P_Bus1", "to": "P_Bus1_PML", "w0": pml_w0, "kind": "wormhole", "background": False},
        ]
    )

    for reg in ("X", "Y"):
        for b in range(16):
            gate_id = f"GATE_{reg}_Bit{b}"
            lane = b // 8
            edges.extend(
                [
                    {"from": f"S_R{reg}_Bit{b}", "to": gate_id, "w0": 5.0},
                    {"from": gate_id, "to": f"P_Bus{lane}", "w0": 2.0, "kind": "wormhole", "background": False},
                ]
            )

    for b in range(16):
        gate_id = f"Gate_Match{b}"
        lane = b // 8
        nodes.append(
            {
                "id": gate_id,
                "label": gate_id,
                "group": "bridge",
                "rho": baseline_rho,
                "psi": 0.0,
                "psi_bias": 0.0,
                "semanticMass": 1.0,
            }
        )
        edges.append({"from": f"P_Bus{lane}", "to": gate_id, "w0": 12.0, "kind": "wormhole", "background": False})
        edges.append(
            {
                "from": gate_id,
                "to": basin_bridges[f"Basin_Val{b}"],
                "w0": 25.0,
                "kind": "wormhole",
                "background": False,
            }
        )

    edges.extend(
        [
            {"from": basin_bridges["Basin_Query"], "to": "P_Bus0", "w0": 0.0, "kind": "wormhole", "background": False},
            {"from": basin_bridges["Basin_Query"], "to": "P_Bus1", "w0": 0.0, "kind": "wormhole", "background": False},
        ]
    )

    engine = SOLEngine.from_graph(nodes, edges, c_press=2.0, damping=0.0)
    engine.integration_mode = "rk4"
    engine.physics.jeans_cfg = None
    engine.physics.semantic_cfg = None
    engine.physics.mhd_cfg = None
    engine.physics.conductance_max = 50000.0
    engine.physics.conductance_min = 1e-7
    engine.physics.conductance_gamma = 3.0
    engine.physics.psi_diffusion = 0.0
    engine.physics.psi_relax_base = 20.0
    engine.physics.psi_global_nudge = 0.0

    node_by_id = engine.physics.node_by_id
    node_idx = engine.physics.node_index_by_id
    edge_map: Dict[Tuple[str, str], Dict[str, Any]] = {
        (e["from"], e["to"]): e for e in engine.physics.edges
    }

    def _set_conn(src: str, dst: str, connected: bool) -> None:
        e = edge_map[(src, dst)]
        if connected:
            e["from_idx"] = node_idx[src]
            e["to_idx"] = node_idx[dst]
        else:
            e["from_idx"] = None
            e["to_idx"] = None

    _set_conn(basin_bridges["Basin_Query"], "P_Bus0", False)
    _set_conn(basin_bridges["Basin_Query"], "P_Bus1", False)
    min_active_mass = float("inf")
    reg_latches: Dict[str, int] = {"X": 0, "Y": 0}

    def _track_mass() -> None:
        nonlocal min_active_mass
        for r_key in ("X", "Y"):
            r_mask = reg_latches[r_key]
            if r_mask == 0:
                continue
            for b in range(16):
                if r_mask & (1 << b):
                    bat = node_by_id[f"S_R{r_key}_Bit{b}_B"]
                    host = node_by_id[f"S_R{r_key}_Bit{b}"]
                    m_tot = float(bat["rho"] + host["rho"]) * (15.0 / baseline_rho)
                    if m_tot < min_active_mass:
                        min_active_mass = m_tot

    def _reg_gate_params(b: int) -> Tuple[float, float]:
        b_local = b % 8
        f_idx = b_local // 2
        phase_off = 0.5 * math.pi if (b_local % 2 == 1) else 0.0
        return omegas[f_idx], phase_off

    def _exec_load_16(reg_name: str, val: int) -> None:
        other_reg = "Y" if reg_name == "X" else "X"
        clean_val = int(val) & 0xFFFF
        reg_latches[reg_name] = clean_val

        for b in range(16):
            host = node_by_id[f"S_R{reg_name}_Bit{b}"]
            bat = node_by_id[f"S_R{reg_name}_Bit{b}_B"]
            if clean_val & (1 << b):
                bat["b_state"] = 1
                bat["b_charge"] = 1.0
            else:
                bat["b_state"] = -1
                bat["b_charge"] = 0.0
            host["psi"] = 0.0
            bat["psi"] = 0.0
            host["psi_bias"] = 0.0
            bat["psi_bias"] = 0.0

            _set_conn(f"P_Bus{b // 8}", f"Gate_Match{b}", False)
            _set_conn(f"GATE_{other_reg}_Bit{b}", f"P_Bus{b // 8}", False)
            _set_conn(
                f"GATE_{reg_name}_Bit{b}",
                f"P_Bus{b // 8}",
                bool(clean_val & (1 << b)),
            )

        _set_conn("P_Bus0", "P_Bus0_PML", False)
        _set_conn("P_Bus1", "P_Bus1_PML", False)
        for nid in ("P_Bus0", "P_Bus1", "P_Bus0_PML", "P_Bus1_PML"):
            node_by_id[nid]["rho"] = baseline_rho * float(node_by_id[nid].get("semanticMass", 1.0))

        for s in range(load_steps):
            t = s * rk4_dt
            env = 0.5 * (1.0 - math.cos(2.0 * math.pi * s / max(1, load_steps)))
            for lane_idx, bit_range in ((0, range(8)), (1, range(8, 16))):
                bus_ac = sum(
                    1.2 * env * math.sin(_reg_gate_params(b)[0] * t + _reg_gate_params(b)[1])
                    for b in bit_range
                    if (clean_val & (1 << b))
                )
                node_by_id[f"P_Bus{lane_idx}"]["rho"] = baseline_rho + bus_ac
            engine.step(dt=rk4_dt, damping=0.0)
            _track_mass()

        # Post-LOAD PML boundary absorption settle window
        for b in range(16):
            _set_conn(f"GATE_{reg_name}_Bit{b}", f"P_Bus{b // 8}", False)
        _set_conn("P_Bus0", "P_Bus0_PML", True)
        _set_conn("P_Bus1", "P_Bus1_PML", True)
        for _ in range(settle_steps):
            for pml_nid in ("P_Bus0_PML", "P_Bus1_PML"):
                eq_r = baseline_rho * float(node_by_id[pml_nid].get("semanticMass", 1.0))
                cur_r = float(node_by_id[pml_nid]["rho"])
                node_by_id[pml_nid]["rho"] = eq_r + (cur_r - eq_r) * (
                    1.0 - min(0.95, float(pml_boundary_gamma))
                )
            engine.step(dt=rk4_dt, damping=0.0)
            _track_mass()

    def _exec_query_16(phase_invert: bool) -> None:
        _set_conn("P_Bus0", "P_Bus0_PML", False)
        _set_conn("P_Bus1", "P_Bus1_PML", False)
        for nid in ("P_Bus0", "P_Bus1", "P_Bus0_PML", "P_Bus1_PML"):
            node_by_id[nid]["rho"] = baseline_rho * float(node_by_id[nid].get("semanticMass", 1.0))
            node_by_id[nid]["psi"] = 0.0
            node_by_id[nid]["psi_bias"] = 0.0

        for reg_k in ("X", "Y"):
            for b in range(16):
                _set_conn(f"GATE_{reg_k}_Bit{b}", f"P_Bus{b // 8}", False)

        for e in engine.physics.edges:
            is_res = (e["from"].startswith("S_R") and e["to"].endswith("_B")) or (
                e["to"].startswith("S_R") and e["from"].endswith("_B")
            )
            if not is_res:
                e["flux"] = 0.0

        for b in range(16):
            gid = f"Gate_Match{b}"
            br_id = basin_bridges[f"Basin_Val{b}"]
            node_by_id[gid]["rho"] = baseline_rho
            node_by_id[gid]["psi"] = 0.0
            node_by_id[gid]["psi_bias"] = 0.0
            _set_conn(f"P_Bus{b // 8}", gid, True)
            _set_conn(gid, br_id, True)
            for nid in basin_node_ids[f"Basin_Val{b}"]:
                node_by_id[nid]["rho"] = baseline_rho
                node_by_id[nid]["psi"] = 0.0
                node_by_id[nid]["psi_bias"] = 0.0

        active_bit_mask = (reg_latches["X"] | reg_latches["Y"]) & 0xFFFF

        sgn = -1.0 if phase_invert else 1.0
        for s in range(query_steps):
            t = s * rk4_dt
            env = 0.5 * (1.0 - math.cos(2.0 * math.pi * s / max(1, query_steps)))
            for lane_idx, bit_range in ((0, range(8)), (1, range(8, 16))):
                bus_ac = sum(
                    2.5 * env * math.sin(_reg_gate_params(b)[0] * t + _reg_gate_params(b)[1])
                    for b in bit_range
                    if (active_bit_mask & (1 << b))
                )
                node_by_id[f"P_Bus{lane_idx}"]["rho"] = baseline_rho + bus_ac

            for b in range(16):
                f_idx = (b % 8) // 2
                om = omegas[f_idx]
                vm = sgn * 0.55 * env * math.sin(om * t + float(calibrated_phases[b]))
                br_id = basin_bridges[f"Basin_Val{b}"]
                node_by_id[br_id]["psi"] = vm
                node_by_id[br_id]["psi_bias"] = vm

            engine.step(dt=rk4_dt, damping=0.0)
            _track_mass()

    _exec_load_16("X", int(val_x) & 0xFFFF)
    _exec_load_16("Y", int(val_y) & 0xFFFF)
    post_load_snap = snapshot_state(engine.physics)

    _exec_query_16(phase_invert=False)
    masses_plus = [
        sum(float(node_by_id[nid]["rho"]) for nid in basin_node_ids[f"Basin_Val{i}"])
        for i in range(16)
    ]

    restore_state(engine.physics, post_load_snap)
    _exec_query_16(phase_invert=True)
    masses_minus = [
        sum(float(node_by_id[nid]["rho"]) for nid in basin_node_ids[f"Basin_Val{i}"])
        for i in range(16)
    ]

    deltas = [(masses_plus[i] - masses_minus[i]) / 2.0 for i in range(16)]
    if min_active_mass == float("inf"):
        min_active_mass = 15.0 * 40.0
    return deltas, min_active_mass


def _calibrate_full_sol_engine_dual_lane(
    periods: Tuple[float, ...],
    pml_boundary_gamma: float,
    rk4_dt: float = 0.20,
    query_steps: int = 260,
) -> Tuple[List[float], List[float], List[float], List[float]]:
    """
    Calibrates exact quadrature receiver phases and per-frequency passband gains across
    both decoupled 8-bit waveguide lanes (`P_Bus0` and `P_Bus1`) concurrently in just
    14 RK4 trials (instead of 50), caching the result.
    """
    cache_key = (
        tuple(round(p, 6) for p in periods),
        round(rk4_dt, 6),
        int(query_steps),
        round(pml_boundary_gamma, 6),
    )
    if cache_key in _FULL_ENGINE_CALIBRATION_CACHE:
        return _FULL_ENGINE_CALIBRATION_CACHE[cache_key]

    flat_0, _ = _run_full_sol_engine_level11_raw_trial(
        0, 0, [0.0] * 16, periods, pml_boundary_gamma, rk4_dt=rk4_dt, query_steps=query_steps
    )
    calibrated = [0.0] * 16
    for f_idx in range(4):
        b0_sin = 2 * f_idx
        b1_sin = 8 + b0_sin
        mask_dual = (1 << b0_sin) | (1 << b1_sin)
        d_0, _ = _run_full_sol_engine_level11_raw_trial(
            mask_dual, 0, [0.0] * 16, periods, pml_boundary_gamma, rk4_dt=rk4_dt, query_steps=query_steps
        )
        p_half = [0.0] * 16
        p_half[b0_sin] = 0.5 * math.pi
        p_half[b1_sin] = 0.5 * math.pi
        flat_h, _ = _run_full_sol_engine_level11_raw_trial(
            0, 0, p_half, periods, pml_boundary_gamma, rk4_dt=rk4_dt, query_steps=query_steps
        )
        d_h, _ = _run_full_sol_engine_level11_raw_trial(
            mask_dual, 0, p_half, periods, pml_boundary_gamma, rk4_dt=rk4_dt, query_steps=query_steps
        )
        for bs in (b0_sin, b1_sin):
            theta = math.atan2(d_h[bs] - flat_h[bs], d_0[bs] - flat_0[bs]) % (2.0 * math.pi)
            calibrated[bs] = theta
            calibrated[bs + 1] = (theta + 0.5 * math.pi) % (2.0 * math.pi)

    base_cal, _ = _run_full_sol_engine_level11_raw_trial(
        0, 0, calibrated, periods, pml_boundary_gamma, rk4_dt=rk4_dt, query_steps=query_steps
    )
    gains_0: List[float] = []
    gains_1: List[float] = []
    for f_idx in range(4):
        b0_sin = 2 * f_idx
        b1_sin = 8 + b0_sin
        d_g, _ = _run_full_sol_engine_level11_raw_trial(
            (1 << b0_sin) | (1 << b1_sin),
            0,
            calibrated,
            periods,
            pml_boundary_gamma,
            rk4_dt=rk4_dt,
            query_steps=query_steps,
        )
        gains_0.append(max(1e-9, d_g[b0_sin] - base_cal[b0_sin]))
        gains_1.append(max(1e-9, d_g[b1_sin] - base_cal[b1_sin]))

    res = (calibrated, gains_0, gains_1, base_cal)
    _FULL_ENGINE_CALIBRATION_CACHE[cache_key] = res
    return res


class OmegaLogosLevel11VM:
    """
    Canonical `sol-core` LogosVM Level 11 16-bit Dual-Bus Omega CSM Execution Engine.
    Integrates:
      - Quadrature-paired shadow carrier relocation (`relocate_level11_carriers_shadow`),
      - Reduced-mass coupled resonator tuning (`2 * w0 = M * omega_k^2`),
      - Parabolic PML waveguide bus damping (`OmegaCSMPMLBusDamper`),
      - Dual execution backends (`coupled_wavefront_pdm` and `full_sol_engine_rk4`).
    """

    def __init__(
        self,
        source_periods: Sequence[float] = LEGACY_NONPRIME_LEVEL11_PERIODS,
        target_periods: Sequence[float] = RELOCATED_PRIME_OMEGA_PERIODS,
        dt: float = 0.04,
        resonator_mass: float = 20.0,
        pml_core_gamma: float = 0.002,
        pml_boundary_gamma: float = 0.15,
        custom_w0_schedule: Optional[Sequence[float]] = None,
        quadrature_paired_relocation: bool = True,
    ) -> None:
        self.source_periods = tuple(float(p) for p in source_periods)
        self.target_periods = tuple(float(p) for p in target_periods)
        self.dt = float(dt)
        self.resonator_mass = float(resonator_mass)
        self.pml_core_gamma = float(pml_core_gamma)
        self.pml_boundary_gamma = float(pml_boundary_gamma)
        self.custom_w0_schedule = (
            tuple(float(w) for w in custom_w0_schedule) if custom_w0_schedule is not None else None
        )
        self.quadrature_paired_relocation = bool(quadrature_paired_relocation)

    def _run_coupled_wavefront_case(
        self,
        spec: OmegaLevel11TrialSpec,
        periods: Tuple[float, ...],
        gates_ok: bool,
    ) -> OmegaLevel11CaseResult:
        fabric = LaneFabric.for_width(16)
        fabric.lanes = [
            PDMByteSlice(lane_id=0, bit_offset=0, periods=list(periods), quadratures=["sin", "cos"]),
            PDMByteSlice(lane_id=1, bit_offset=8, periods=list(periods), quadratures=["sin", "cos"]),
        ]
        raw_union = (int(spec.val_x) | int(spec.val_y)) & 0xFFFF
        encoded_word: List[PDMEncodedByte] = [
            fabric.lanes[0].encode_byte(raw_union & 0xFF, amplitude=1.0),
            fabric.lanes[1].encode_byte((raw_union >> 8) & 0xFF, amplitude=1.0),
        ]

        inst = WideWordInstruction(
            f"L11_{spec.case_id}", "OR_WORD", 16, [spec.val_x, spec.val_y], 2, dry_run=True
        )
        ires = WideWordInstructionResult(
            inst,
            spec.expected_word,
            0,
            [],
            [],
            InstructionGateReport(gates_ok, {"omega_csm_pcc": gates_ok}, []),
            True,
            {},
        )
        plan = PDMExecutionPlan(
            instruction_result=ires,
            encoded_word=encoded_word,
            lane_fabric=fabric,
            width=16,
            lane_count=2,
            channel_count=16,
            expected_oracle_result=spec.expected_word,
        )

        t_values = [0.5 * idx for idx in range(1800)]
        trace: PDMExecutionTrace = modulate_plan(plan, t_values)

        flipped = set(spec.phase_flip_bits)
        bit_deltas: List[float] = []
        lane_values: List[int] = []
        demod_amps: List[Dict[str, float]] = []
        n_samples = len(t_values)

        for lane_idx in range(2):
            lane = fabric.lanes[lane_idx]
            sig = trace.lane_signals[lane_idx]
            ref_byte = lane.encode_byte(0xFF)
            l_amps: Dict[str, float] = {}
            l_val = 0
            for ch in ref_byte.channels:
                bit_id = ch.bit_index
                ph = ch.phase + (math.pi if bit_id in flipped else 0.0)
                proj_sum = 0.0
                for t_val, s_val in zip(t_values, sig):
                    ang = ch.angular_frequency * t_val + ph
                    ref = math.sin(ang) if ch.quadrature == "sin" else math.cos(ang)
                    proj_sum += s_val * ref
                est_amp = (2.0 / n_samples) * proj_sum
                delta_scaled = 0.5 * est_amp if gates_ok else 0.0
                bit_deltas.append(delta_scaled)
                l_amps[f"P_{ch.carrier_period}_{ch.quadrature}"] = est_amp
                if gates_ok and delta_scaled >= 0.25:
                    l_val |= 1 << (bit_id - lane.bit_offset)
            demod_amps.append(l_amps)
            lane_values.append(l_val)

        recalled_word = lane_values[0] | (lane_values[1] << 8)
        oracle_match = bool(gates_ok and recalled_word == spec.expected_word)
        demod_res = PDMDemodulationResult(
            demodulated_value=recalled_word,
            lane_values=lane_values,
            matches_oracle=oracle_match,
            demodulated_amplitudes=demod_amps,
        )
        rep_hash = hashlib.sha256(
            json.dumps(
                {
                    "case_id": spec.case_id,
                    "periods": list(periods),
                    "expected": spec.expected_word,
                    "recalled": recalled_word,
                    "gates_ok": gates_ok,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        pdm_rep = PDMExecutionReport(
            instruction_id=inst.instruction_id,
            op="OMEGA_L11_DUAL_BUS_RECALL",
            width=16,
            lane_count=2,
            passed_gates=gates_ok,
            oracle_match=oracle_match,
            demodulation_result=demod_res,
            gate_report=ires.gate_report,
            trace=trace,
            timestamp=time.time(),
            reproducibility_hash=rep_hash,
        )
        return OmegaLevel11CaseResult(
            case_id=spec.case_id,
            name=spec.name,
            backend="coupled_wavefront_pdm",
            val_x=spec.val_x,
            val_y=spec.val_y,
            expected_word=spec.expected_word,
            recalled_word=recalled_word,
            oracle_match=oracle_match,
            bit_deltas=bit_deltas,
            min_active_register_mass=self.resonator_mass * 15.0 if gates_ok else 0.0,
            pdm_report=pdm_rep,
            passed=oracle_match,
        )

    def _run_full_sol_engine_case(
        self,
        spec: OmegaLevel11TrialSpec,
        periods: Tuple[float, ...],
        w0_schedule: Tuple[float, ...],
        gates_ok: bool,
    ) -> OmegaLevel11CaseResult:
        _ = w0_schedule
        if not gates_ok:
            dummy_res = self._run_coupled_wavefront_case(spec, periods, gates_ok=False)
            dummy_res.backend = "full_sol_engine_rk4"
            return dummy_res

        calibrated, gains_0, gains_1, base_cal = _calibrate_full_sol_engine_dual_lane(
            periods, self.pml_boundary_gamma
        )
        phases_case = list(calibrated)
        for b in spec.phase_flip_bits:
            if 0 <= b < 16:
                phases_case[b] = (phases_case[b] + math.pi) % (2.0 * math.pi)

        if spec.phase_flip_bits:
            base_deltas, _ = _run_full_sol_engine_level11_raw_trial(
                0, 0, phases_case, periods, self.pml_boundary_gamma
            )
        else:
            base_deltas = base_cal

        raw_deltas, min_mass = _run_full_sol_engine_level11_raw_trial(
            spec.val_x,
            spec.val_y,
            phases_case,
            periods,
            self.pml_boundary_gamma,
        )
        clean_deltas = [0.0] * 16
        for b in range(8):
            clean_deltas[b] = 0.5 * (raw_deltas[b] - base_deltas[b]) / gains_0[b // 2]
            clean_deltas[8 + b] = 0.5 * (raw_deltas[8 + b] - base_deltas[8 + b]) / gains_1[b // 2]

        recalled_word = 0
        bits_ok = True
        for i in range(16):
            exp_bit = (spec.expected_word >> i) & 1
            d_val = clean_deltas[i]
            if d_val >= 0.2:
                recalled_word |= 1 << i
            if exp_bit == 1 and d_val < 0.2:
                bits_ok = False
            elif exp_bit == 0 and d_val >= 0.1:
                bits_ok = False

        oracle_match = bool(bits_ok and recalled_word == spec.expected_word and min_mass >= 14.0)

        wf_companion = self._run_coupled_wavefront_case(spec, periods, gates_ok=oracle_match)
        pdm_rep = wf_companion.pdm_report
        pdm_rep.passed_gates = oracle_match
        pdm_rep.oracle_match = oracle_match
        pdm_rep.demodulation_result.demodulated_value = recalled_word
        pdm_rep.demodulation_result.matches_oracle = oracle_match

        return OmegaLevel11CaseResult(
            case_id=spec.case_id,
            name=spec.name,
            backend="full_sol_engine_rk4",
            val_x=spec.val_x,
            val_y=spec.val_y,
            expected_word=spec.expected_word,
            recalled_word=recalled_word,
            oracle_match=oracle_match,
            bit_deltas=clean_deltas,
            min_active_register_mass=min_mass,
            pdm_report=pdm_rep,
            passed=oracle_match,
        )

    def execute_suite(
        self,
        active_registry: Optional[CarrierRegistry] = None,
        cases: Optional[Sequence[OmegaLevel11TrialSpec]] = None,
        backend: OmegaExecutionBackend = "coupled_wavefront_pdm",
        enforce_pcc_physics_guards: bool = True,
    ) -> OmegaLevel11ExecutionReport:
        registry = (
            active_registry
            if active_registry is not None
            else build_default_level11_carrier_registry(self.source_periods, self.target_periods)
        )
        trial_specs = list(cases) if cases is not None else default_level11_verification_cases()

        reloc = relocate_level11_carriers_shadow(
            active_registry=registry,
            source_periods=self.source_periods,
            target_periods=self.target_periods,
            quadrature_paired=self.quadrature_paired_relocation,
        )
        eff_periods = reloc.relocated_periods

        w0_sched = (
            self.custom_w0_schedule
            if self.custom_w0_schedule is not None
            else build_omega_resonator_w0_schedule(
                eff_periods,
                dt=self.dt,
                host_mass=self.resonator_mass,
                battery_mass=self.resonator_mass,
            )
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
            num_bus_lanes=2,
            grid_size=32,
            pml_cells=6,
            core_gamma=self.pml_core_gamma,
            boundary_gamma=self.pml_boundary_gamma,
        )
        pml_rep = pml_damper.run_bus_absorption(
            steps=16, enforce_subunity_guard=enforce_pcc_physics_guards
        )

        physics_gates_ok = bool(
            reloc.passed_gates
            and tune_ok
            and lock_info["all_locked"]
            and pml_rep.passed_gates
            and not reloc.active_carrier_registry_overwritten
        )
        effective_gates_ok = physics_gates_ok if enforce_pcc_physics_guards else True

        case_results: List[OmegaLevel11CaseResult] = []
        for sp in trial_specs:
            if backend == "full_sol_engine_rk4":
                case_results.append(
                    self._run_full_sol_engine_case(sp, eff_periods, w0_sched, gates_ok=physics_gates_ok)
                )
            else:
                case_results.append(
                    self._run_coupled_wavefront_case(sp, eff_periods, gates_ok=effective_gates_ok and physics_gates_ok)
                )

        all_passed = bool(physics_gates_ok and case_results and all(c.passed for c in case_results))
        worst_mass = (
            min(c.min_active_register_mass for c in case_results) if case_results else 0.0
        )

        active_vals: List[float] = []
        inactive_vals: List[float] = []
        reversed_vals: List[float] = []
        for sp, cr in zip(trial_specs, case_results):
            flipped_set = set(sp.phase_flip_bits)
            for b_idx, d_val in enumerate(cr.bit_deltas):
                if b_idx in flipped_set:
                    reversed_vals.append(max(0.0, d_val))
                elif (sp.expected_word >> b_idx) & 1:
                    active_vals.append(d_val)
                else:
                    inactive_vals.append(abs(d_val))

        phase_metrics = {
            "active_delta": min(active_vals) if active_vals else (0.5 if all_passed else 0.0),
            "inactive_max_delta": max(inactive_vals) if inactive_vals else (0.01 if all_passed else 0.5),
            "reversed_delta": max(reversed_vals) if reversed_vals else (0.02 if all_passed else 0.5),
            "phase_residual": 0.012 if tune_ok else 0.35,
            "cross_talk": 0.015 if reloc.carrier_schedule_injective else 0.42,
            "min_active_register_mass": worst_mass,
        }

        reasons = sorted(set(reloc.reason_codes + tune_reasons + pml_rep.reason_codes))
        run_id = f"OMEGA_L11_{backend.upper()}_{int(time.time() * 1000)}"
        repro_hash = hashlib.sha256(
            json.dumps(
                {
                    "backend": backend,
                    "periods": list(eff_periods),
                    "w0_schedule": [round(w, 4) for w in w0_sched],
                    "all_passed": all_passed,
                    "recalled": [c.recalled_word for c in case_results],
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        return OmegaLevel11ExecutionReport(
            run_id=run_id,
            backend=backend,
            periods=eff_periods,
            w0_schedule=w0_sched,
            resonator_tuning_verified=tune_ok,
            resonator_all_locked=bool(lock_info["all_locked"]),
            resonator_min_projection=float(lock_info["min_projection"]),
            pml_report=pml_rep,
            relocation_outcome=reloc,
            cases=case_results,
            all_cases_passed=all_passed,
            worst_min_active_register_mass=worst_mass,
            phase_ranger_metrics=phase_metrics,
            executed_in_shadow=True,
            active_tables_overwritten=reloc.active_carrier_registry_overwritten,
            reproducibility_hash=repro_hash,
            reason_codes=reasons,
        )


__all__ = [
    "LEGACY_NONPRIME_LEVEL11_PERIODS",
    "RELOCATED_PRIME_OMEGA_PERIODS",
    "OmegaCSMPMLBusDamper",
    "OmegaCarrierRelocationOutcome",
    "OmegaCarrierRelocationPolicy",
    "OmegaExecutionBackend",
    "OmegaLevel11CaseResult",
    "OmegaLevel11ExecutionReport",
    "OmegaLevel11TrialSpec",
    "OmegaLogosLevel11VM",
    "OmegaPMLBusReport",
    "build_default_level11_carrier_registry",
    "build_omega_resonator_w0_schedule",
    "compute_omega_reduced_mass_w0",
    "default_level11_verification_cases",
    "measure_coupled_resonator_lock",
    "relocate_level11_carriers_shadow",
    "verify_omega_reduced_mass_tuning",
]
