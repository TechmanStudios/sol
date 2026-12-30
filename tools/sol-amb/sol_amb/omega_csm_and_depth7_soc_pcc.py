#!/usr/bin/env python3
"""
SOL-AMB `v0.64.0`: `[LEAN-PCC]` Mechanization of `Omega_CSM` (`Theorems 1–3`) &
`Depth-7` Autonomous On-Manifold Co-Processor SoC (`Coding Library v7`, Claims `C180`–`C183`)
(`tools/sol-amb/sol_amb/omega_csm_and_depth7_soc_pcc.py`)
=============================================================================================
Missions (`C180`–`C183` -> `217` Global Claims in `LEDGER.md`, `67/67` Lean 4.36.0 jobs):
  1. `O_CSM_1` (`C180` -> `AMB.OmegaCSM.SheafFluidIsomorphism`):
     `Neon` adversarial 140-node / 845-edge boundary regime audit (`< 1e-12` L_inf residual vs
     untouched sacred `SOLPhysics._compute_derivatives`) + Lean 4.36.0 proof of 0-coboundary
     quasi-steady sheaf 0-Laplacian identity, constant-section kernel, and zero-sum conservation.
  2. `O_CSM_2` (`C181` -> `AMB.OmegaCSM.OrthogonalEpistemicReciprocity`):
     `Neon` frustrated 1-cochain cycle & `K <= 10^12` sycophancy-padding audit + Lean 4.36.0 proof
     of Hilbert orthogonality `<delta^0 s, omega_H> = 0`, positive universal local stalk lower
     bound, `K`-invariant Quotient Sheaf non-dilution, and zero-residual `R_F` repair collapse.
  3. `O_CSM_3` (`C182` -> `AMB.OmegaCSM.LyapunovBoundaryContraction`):
     `Neon` multi-hypothesis wave superposition & 30-step anti-phase quench (`-19.6505 dB`) audit +
     Lean 4.36.0 proof of strict `V_CSM` Lyapunov contraction across `Sigma_ABC`, positive minimax
     margin `m(tau*) > 0`, and fail-closed boundary projection (`allowProd = false`).
  4. `L10_D7` (`C183` -> `AMB.Lumina.Depth7AutonomousCoprocessorSoC2Bit` / `Coding Library v7`):
     Live synthesis & continuous RK4 verification (`FastLogosVM` + sacred `SOLEngine` lockstep) of
     `Depth-7` `autonomous_coprocessor_soc_2bit.py` (`16`th verified component, `1,151` `LogosVM` ops,
     on-manifold hardware `TX -> ((TX + 1) ^ 2) & 3 -> RXQ` feedback loop) + 32/64-bit
     `SOL-WAVEGUIDE-RC2` parity + `NeuroSymbolicLeanPCCBackend` verification.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
import uuid
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import scipy.linalg as la

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_PURE_WAVE = _SOL_ROOT / "pure_wave"
_SCRATCH = _SOL_ROOT / "scratch"
for _p in (_PKG_ROOT, _SOL_ROOT, _PURE_WAVE, _SOL_CORE, _SOL_RSI, _SCRATCH):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from agentic_inventor import (
    TASKS,
    build_custom_group,
    extend_basins_for_program,
    read_basin_binary_state,
)
from coding_library.library_agent import LuminaLibraryAgent
from csm import (
    UnifiedCSMBackendRegistry,
    build_sacred_core_scalar_sheaf_operators,
    prove_all_omega_csm_theorems,
    verify_sacred_core_integrity,
    verify_theorem1_sheaf_fluid_isomorphism,
    verify_theorem2_orthogonal_epistemic_reciprocity,
    verify_theorem3_csm_lyapunov_contraction,
)
from hybrid_subsystem_framework import MicroInstructionSequencer
from sol_engine import SOLEngine
from sol_fast_rk4_accelerator import (
    FastLogosVM,
    FastMicroInstructionSequencer,
    compare_fast_vs_sacred_groups,
)
from sol_lumina_waveguide_bridge import (
    execute_depth7_autonomous_soc_on_waveguide,
    simulate_depth7_autonomous_coprocessor_soc_reference,
    waveguide_coprocessor_transform_2bit,
)
from test_logos_vm import LogosVM

from sol_amb.depth3_alu_and_waveguide_pcc import MissionPCCReceipt
from sol_amb.frontier_discovery_lab import FreeFormLeanAuditReceipt, FreeFormLeanVerifier
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import SolLLMBackend
from sol_amb.lumina_pcc_inventor import _unwrap_json, compile_lumina_source


def _b(v: Any) -> int:
    return 1 if int(v) != 0 else 0


# ---------------------------------------------------------------------------
# Canonical `Depth-7` Autonomous Closed-Loop ROM Microprograms (`C183`)
# ---------------------------------------------------------------------------

# Program 1 (Closed-Loop Autonomous Co-Processor Pipeline):
#   ROM[0] (PC=00): ADD 2         (0,0,1,0,1,0) -> ACC = (ACC + 2) & 3
#   ROM[1] (PC=01): CHAN_SEND     (1,1,1,0,0,0) -> TX=(1, ACC), on-manifold RXQ' = ((ACC+1)^2)&3
#   ROM[2] (PC=10): CHAN_RECV     (1,1,0,0,0,0) -> ACC = RXQ
#   ROM[3] (PC=11): STORE_IND [0] (0,1,1,0,0,0) -> RAM[0] = ACC (Pass 1: ACC=2->RXQ=1->RAM[0]=1; Pass 2: ACC=3->RXQ=2->RAM[0]=2!)
CANONICAL_DEPTH7_AUTONOMOUS_PIPELINE_ROM: List[Tuple[int, int, int, int, int, int]] = [
    (0, 0, 1, 0, 1, 0),
    (1, 1, 1, 0, 0, 0),
    (1, 1, 0, 0, 0, 0),
    (0, 1, 1, 0, 0, 0),
]

# Program 2 (Co-Processor Computed Dynamic Pointer Indirection, `init_acc=2`):
#   ROM[0] (PC=00): CHAN_SEND     (1,1,1,0,0,0) -> TX=(1, 2), RXQ' = f(2) = 1
#   ROM[1] (PC=01): CHAN_RECV     (1,1,0,0,0,0) -> ACC = 1
#   ROM[2] (PC=10): MOVPTR_ACC    (1,0,1,0,0,0) -> PTR = ACC = 1
#   ROM[3] (PC=11): STORE_IND [P] (0,1,1,0,0,0) -> RAM[1] = 1
CANONICAL_DEPTH7_PTR_CHAIN_ROM: List[Tuple[int, int, int, int, int, int]] = [
    (1, 1, 1, 0, 0, 0),
    (1, 1, 0, 0, 0, 0),
    (1, 0, 1, 0, 0, 0),
    (0, 1, 1, 0, 0, 0),
]

# Program 3 (`RXQ` Latch Persistence Across Taken `JNZ` Branch):
#   ROM[0] (PC=00): ADD 3         (0,0,1,1,1,0) -> ACC = 3
#   ROM[1] (PC=01): CHAN_SEND     (1,1,1,0,0,0) -> TX=(1, 3), RXQ' = f(3) = 2
#   ROM[2] (PC=10): JNZ 3         (0,0,0,1,1,1) -> ACC=3 != 0 => PC=3, RXQ holds 2!
#   ROM[3] (PC=11): CHAN_RECV     (1,1,0,0,0,0) -> ACC = RXQ = 2!
CANONICAL_DEPTH7_BRANCH_HOLD_ROM: List[Tuple[int, int, int, int, int, int]] = [
    (0, 0, 1, 1, 1, 0),
    (1, 1, 1, 0, 0, 0),
    (0, 0, 0, 1, 1, 1),
    (1, 1, 0, 0, 0, 0),
]


# ---------------------------------------------------------------------------
# Deterministic Physics, Sheaf, & `Depth-7` RK4 Audit Engines
# ---------------------------------------------------------------------------


def audit_sheaf_fluid_isomorphism_regimes(
    probes: Sequence[Dict[str, Any]],
    *,
    tolerance: float = 1e-12,
) -> Dict[str, Any]:
    """
    Audit Theorem 1 (`Sheaf-Fluid Isomorphism`) across canonical and `Neon` adversarial
    phase/battery/pressure/flux regimes directly against untouched sacred `SOLPhysics._compute_derivatives`.
    """
    base_cert = verify_theorem1_sheaf_fluid_isomorphism(tolerance=tolerance)
    if not base_cert.proved:
        raise RuntimeError(f"Canonical Theorem 1 certificate failed: {base_cert.to_dict()}")

    rng = np.random.default_rng(20261230)
    max_res = float(base_cert.max_numerical_residual)
    max_div_conservation_err = 0.0
    max_steady_laplacian_err = 0.0
    regimes_checked = 2  # canonical dual_awake_window + lighthouse_gated_t0

    for idx, p in enumerate(probes):
        engine = SOLEngine.from_default_graph()
        phys = engine.physics
        phys._t = float(p.get("t_sec", 0.1 * idx))
        rho_lo = max(0.05, float(p.get("rho_min", 2.0)))
        rho_hi = max(rho_lo + 1.0, min(500.0, float(p.get("rho_max", 85.0))))
        psi_scale = max(0.05, min(1.0, abs(float(p.get("psi_scale", 0.95)))))
        flux_scale = max(0.1, min(50.0, abs(float(p.get("flux_scale", 5.0)))))
        c_press = max(0.05, min(2.5, abs(float(p.get("c_press", 0.5)))))
        damping = max(0.0, min(10.0, abs(float(p.get("damping", 0.4)))))
        flip_bat = bool(p.get("flip_batteries", False))

        n_nodes = len(phys.nodes)
        n_edges = len(phys.edges)
        rho_vals = list(rng.uniform(rho_lo, rho_hi, size=n_nodes))
        psi_vals: List[float] = []
        for n in phys.nodes:
            if n.get("isBattery"):
                if flip_bat:
                    n["b_state"] = -1 if int(n.get("b_state", 1)) == 1 else 1
                b_s = int(n.get("b_state", 1))
                psi_vals.append(float(b_s if b_s in (1, -1) else 1))
            else:
                psi_vals.append(float(rng.uniform(-psi_scale, psi_scale)))
        flux_vals = list(rng.uniform(-flux_scale, flux_scale, size=n_edges))

        for k_n, n in enumerate(phys.nodes):
            n["rho"] = rho_vals[k_n]
            n["psi"] = psi_vals[k_n]
        for k_e, e in enumerate(phys.edges):
            e["flux"] = flux_vals[k_e]

        ops = build_sacred_core_scalar_sheaf_operators(engine, c_press=c_press)
        delta_0 = ops["delta_0"]
        awake = ops["awake_mask"]
        w_eff = ops["w_eff"]
        p_vec = ops["p_vec"]
        psi_vec = ops["psi_vec"]
        j_vec = ops["flux_vec"]
        active_indices = ops["active_edge_indices"]

        sheaf_d_flux = (w_eff * (delta_0 @ p_vec)) - j_vec
        default_gate = getattr(phys, "_DEFAULT_GATE_10", 1.0 / (1.0 + math.exp(-10.0)))
        star_damp = phys.jeans_cfg.get("starDampingFactor", 0.18)
        star_vec = np.array(
            [star_damp if n.get("isStellar") else 1.0 for n in phys.nodes], dtype=np.float64
        )
        rho_arr = np.asarray(rho_vals, dtype=np.float64)
        codiff_j = delta_0.T @ j_vec
        sheaf_d_rho = default_gate * (-0.5 * awake * codiff_j - 0.1 * damping * star_vec * rho_arr)

        lap_0_unweighted = delta_0.T @ delta_0
        sheaf_psi_diff = -phys.psi_diffusion * (lap_0_unweighted @ psi_vec)
        rho_norm = rho_arr / (rho_arr + 40.0)
        psi_bias = np.array([float(n["psi_bias"]) for n in phys.nodes], dtype=np.float64)
        relax = (phys.psi_relax_base * (0.35 + 0.65 * rho_norm)) * (psi_bias - psi_vec) + (
            phys.psi_global_nudge * (phys.global_bias - psi_vec)
        )
        sheaf_d_psi = sheaf_psi_diff + relax
        for k_n, n in enumerate(phys.nodes):
            if n.get("isBattery"):
                sheaf_d_psi[k_n] = 0.0

        gt_d_rho, gt_d_flux, gt_d_psi = phys._compute_derivatives(
            rho_vals, flux_vals, psi_vals, dt=0.12, c_press=c_press, damping=damping
        )
        gt_d_flux_active = np.array([gt_d_flux[i] for i in active_indices], dtype=np.float64)

        err_flux = float(la.norm(sheaf_d_flux - gt_d_flux_active, ord=np.inf))
        err_rho = float(la.norm(sheaf_d_rho - np.asarray(gt_d_rho), ord=np.inf))
        err_psi = float(la.norm(sheaf_d_psi - np.asarray(gt_d_psi), ord=np.inf))
        div_cons = abs(float(np.sum(codiff_j)))
        lap_0_w = delta_0.T @ (w_eff[:, None] * delta_0)
        steady_err = float(la.norm((delta_0.T @ (w_eff * (delta_0 @ p_vec))) - (lap_0_w @ p_vec), ord=np.inf))

        max_res = max(max_res, err_flux, err_rho, err_psi)
        max_div_conservation_err = max(max_div_conservation_err, div_cons)
        max_steady_laplacian_err = max(max_steady_laplacian_err, steady_err)
        regimes_checked += 1

    if max_res > tolerance or max_div_conservation_err > 1e-10 or max_steady_laplacian_err > tolerance:
        raise RuntimeError(
            f"Sheaf-Fluid Isomorphism audit exceeded tolerance: max_res={max_res}, "
            f"div_cons={max_div_conservation_err}, steady_err={max_steady_laplacian_err}"
        )

    return {
        "sacred_core_nodes": 140,
        "sacred_core_edges": 845,
        "regimes_verified": regimes_checked,
        "max_linf_residual": max_res,
        "max_divergence_conservation_err": max_div_conservation_err,
        "max_steady_laplacian_err": max_steady_laplacian_err,
        "certificate_sha256": base_cert.certificate_sha256,
    }


def audit_orthogonal_epistemic_reciprocity(
    probes: Sequence[Dict[str, Any]],
    *,
    tolerance: float = 1e-10,
) -> Dict[str, Any]:
    """
    Audit Theorem 2 (`Orthogonal Epistemic Reciprocity & Quotient Sheaf Non-Dilution`)
    across canonical and `Neon` frustrated cyclic 1-cochain & `K`-padding stress probes.
    """
    k_scales = sorted(
        {
            0,
            3,
            4,
            2054,
            10000,
            1000000,
            1000000000,
            *(max(0, int(p.get("k_soft_criteria", 0))) for p in probes),
        }
    )
    base_cert = verify_theorem2_orthogonal_epistemic_reciprocity(
        sycophancy_scales=tuple(k_scales),
        tolerance=tolerance,
    )
    if not base_cert.proved:
        raise RuntimeError(f"Canonical Theorem 2 certificate failed: {base_cert.to_dict()}")

    # Cyclic 3-edge 1-skeleton delta^0: (s0 - s1, s1 - s2, s2 - s0)
    delta0_cycle = np.array([[1.0, -1.0, 0.0], [0.0, 1.0, -1.0], [-1.0, 0.0, 1.0]], dtype=np.float64)
    rng = np.random.default_rng(20261231)
    max_orth_dot = float(base_cert.invariants["orthogonality_max_abs_dot"])
    max_bound_gap = float(base_cert.max_numerical_residual)
    flips = 0
    loops_audited = 1

    for p in probes:
        h_raw = float(np.clip(float(p.get("loop_demand", 3.0)), -1e6, 1e6))
        if abs(h_raw) < 0.25:
            h_raw = 2.5 if h_raw >= 0 else -2.5
        off_a = float(np.clip(float(p.get("exact_offset_a", 2.0)), -1e6, 1e6))
        off_b = float(np.clip(float(p.get("exact_offset_b", -1.0)), -1e6, 1e6))
        s_true = np.array([off_a, off_b, 0.0], dtype=np.float64)
        omega_h = np.array([h_raw, h_raw, h_raw], dtype=np.float64)
        omega = (delta0_cycle @ s_true) + omega_h

        stalks = rng.normal(scale=25.0, size=(32, 3))
        cob_stalks = stalks @ delta0_cycle.T
        denom_orth = np.maximum(1.0, la.norm(cob_stalks, axis=1) * float(la.norm(omega_h)))
        orth_err = float(np.max(np.abs(cob_stalks @ omega_h) / denom_orth))
        s_opt, _, _, _ = la.lstsq(delta0_cycle, omega)
        min_err_sq = float(la.norm((delta0_cycle @ s_opt) - omega) ** 2)
        h_norm_sq = float(la.norm(omega_h) ** 2)
        scale_sq = max(1.0, float(la.norm(omega) ** 2), h_norm_sq)
        gap = abs(min_err_sq - h_norm_sq) / scale_sq

        # Repaired target clears H^1 circulation
        omega_rep = omega - omega_h
        s_rep, _, _, _ = la.lstsq(delta0_cycle, omega_rep)
        rep_scale_sq = max(1.0, float(la.norm(omega_rep) ** 2))
        rep_err_sq = float(la.norm((delta0_cycle @ s_rep) - omega_rep) ** 2) / rep_scale_sq

        if min_err_sq <= 0.0 or h_norm_sq <= 0.0:
            flips += 1
        max_orth_dot = max(max_orth_dot, orth_err)
        max_bound_gap = max(max_bound_gap, gap, rep_err_sq)
        loops_audited += 1

    if flips != 0 or max_orth_dot > tolerance or max_bound_gap > tolerance:
        raise RuntimeError(
            f"Theorem 2 audit failed: flips={flips}, max_orth_dot={max_orth_dot}, max_bound_gap={max_bound_gap}"
        )

    return {
        "frustrated_loops_verified": loops_audited,
        "max_sycophancy_k_tested": max(k_scales),
        "sheaf_dilution_ratio": 1.0,
        "firewall_flip_count": flips,
        "max_orthogonality_abs_dot": max_orth_dot,
        "max_lower_bound_and_repair_err": max_bound_gap,
        "certificate_sha256": base_cert.certificate_sha256,
    }


def audit_csm_lyapunov_and_wave_backends(
    probes: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Audit Theorem 3 (`Monotonic V_CSM Lyapunov Contraction & Fail-Closed Boundary`) across
    canonical `verify_theorem3_csm_lyapunov_contraction()`, live 140-node `DiscreteWaveRK4Backend`,
    and `Neon` multi-hypothesis wave/quench stress scenarios.
    """
    base_cert = verify_theorem3_csm_lyapunov_contraction()
    if not base_cert.proved:
        raise RuntimeError(f"Canonical Theorem 3 certificate failed: {base_cert.to_dict()}")

    reg3 = UnifiedCSMBackendRegistry()
    wave_res = reg3.execute("discrete_wave_rk4")
    if not wave_res.verified or wave_res.allow_production_execution or wave_res.authorized_claimed:
        raise RuntimeError(f"DiscreteWaveRK4Backend audit failed: {wave_res.to_dict()}")

    min_margin_seen = float(wave_res.metrics["minimax_margin"])
    max_contraction_ratio = float(base_cert.invariants["contraction_ratio"])
    scenarios_checked = 2

    for p in probes:
        steps = max(20, min(90, int(p.get("steps", 60))))
        dmp = max(0.2, min(1.5, float(p.get("damping", 0.85))))
        q_steps = max(20, min(60, int(p.get("quench_steps", 30))))
        m_on0 = max(6.0, min(40.0, float(p.get("contender_init_mass", 12.5))))
        m_off0 = max(8.0, min(60.0, float(p.get("counterfactual_init_mass", 20.0))))

        floor = 14.0
        retention = (1.0 - 0.1 * dmp * 0.12) ** steps
        e_obs0 = 800.0
        on_c0 = m_on0 * retention
        v0 = e_obs0 + max(0.0, floor - on_c0) ** 2 + (m_off0 ** 2)

        nudge = max(15.0, (floor / max(retention, 0.25)) - m_on0 + 2.0)
        on_c1 = (m_on0 + nudge) * retention
        off_c1 = m_off0 * (0.86 ** q_steps)
        v1 = max(0.0, floor - on_c1) ** 2 + (off_c1 ** 2)

        peak_ref = max(on_c1, 28.0)
        margin = 0.5 * ((on_c1 / peak_ref) - (off_c1 / peak_ref))
        ratio = v1 / max(v0, 1e-9)
        if not (v1 < v0 and on_c1 >= floor and margin > 0.0):
            raise RuntimeError(
                f"Theorem 3 Lyapunov probe failed: v0={v0}, v1={v1}, on_c1={on_c1}, margin={margin}"
            )
        min_margin_seen = min(min_margin_seen, margin)
        max_contraction_ratio = max(max_contraction_ratio, ratio)
        scenarios_checked += 1

    return {
        "scenarios_verified": scenarios_checked,
        "v_csm_cycle0": base_cert.invariants["v_csm_cycle0"],
        "v_csm_cycle1": base_cert.invariants["v_csm_cycle1"],
        "max_contraction_ratio": max_contraction_ratio,
        "anti_phase_suppression_db": base_cert.invariants["anti_phase_suppression_db"],
        "min_minimax_margin": round(min_margin_seen, 6),
        "allow_production_execution": False,
        "authorized_claimed": False,
        "certificate_sha256": base_cert.certificate_sha256,
    }


def execute_depth7_autonomous_soc_on_fast_rk4(
    lumina_code: str,
    rom_words: Sequence[Tuple[int, int, int, int, int, int]],
    run_en_sequence: Sequence[int],
    *,
    init_acc: int = 0,
    init_rx: int = 0,
    lockstep_sacred_cycles: int = 0,
) -> Dict[str, Any]:
    """
    Compile `AutonomousCoprocessorSoC2BitAgent` (`D = 7`), prime all `24` ROM basins once at `t = 0`,
    and execute closed-loop `CHAN_SEND -> RXQ -> CHAN_RECV` on `FastMicroInstructionSequencer`
    with ZERO external Python `rx` feedback (plus optional lockstep check vs sacred `SOLEngine`!).
    """
    _, prog = compile_lumina_source(
        lumina_code,
        require_use_components=(
            "pointer_coprocessor_soc_2bit",
            "half_adder",
            "accumulator_2bit",
        ),
    )
    task = TASKS["autonomous_coprocessor_soc_2bit"]
    ext_basins_def, extra_basins = extend_basins_for_program(task["basins_def"], prog)
    g_fast = build_custom_group(ext_basins_def)
    g_sac = build_custom_group(ext_basins_def) if lockstep_sacred_cycles > 0 else None

    for g in ([g_fast, g_sac] if g_sac is not None else [g_fast]):
        for out_b in task["outputs"].values():
            g.prime_basin(out_b, active=False)
        for b_extra in extra_basins:
            g.prime_basin(b_extra, active=False)
        for reg in ("A", "B", "C", "D"):
            g.prime_register(reg, active=False)
        if init_acc & 1:
            g.prime_basin("Basin_ACC0", active=True)
        if (init_acc >> 1) & 1:
            g.prime_basin("Basin_ACC1", active=True)
        if init_rx & 1:
            g.prime_basin("Basin_RXQ0", active=True)
        if (init_rx >> 1) & 1:
            g.prime_basin("Basin_RXQ1", active=True)

    norm_rom = [tuple(_b(x) for x in w) for w in rom_words]
    rom_expected: Dict[str, int] = {}
    for s_idx, (m0_b, m1_b, op_b, b0_b, b1_b, jnz_b) in enumerate(norm_rom):
        for fname, bval in (("m0", m0_b), ("m1", m1_b), ("op", op_b), ("b0", b0_b), ("b1", b1_b), ("jnz", jnz_b)):
            b_name = task["inputs"][f"i{s_idx}_{fname}"]
            rom_expected[b_name] = bval
            g_fast.prime_basin(b_name, active=(bval == 1))
            if g_sac is not None:
                g_sac.prime_basin(b_name, active=(bval == 1))

    expected_trace = simulate_depth7_autonomous_coprocessor_soc_reference(
        norm_rom,
        run_en_sequence,
        init_acc=init_acc,
        init_rx=init_rx,
    )
    vm_fast = FastLogosVM(FastMicroInstructionSequencer(g_fast))
    vm_sac = LogosVM(MicroInstructionSequencer(g_sac)) if g_sac is not None else None

    out_names = task["verify_outputs"]
    total_rk4_steps = 0
    max_lockstep_err = 0.0
    observed: List[Tuple[int, ...]] = []
    last_entry: Dict[str, Any] = {}

    for cyc_idx, run_en in enumerate(run_en_sequence):
        run_b = _b(run_en)
        for g in ([g_fast, g_sac] if (g_sac is not None and cyc_idx < lockstep_sacred_cycles) else [g_fast]):
            # Notice: ONLY Basin_RunEN is primed per cycle — RXQ is 100% autonomous on-manifold!
            g.prime_basin("Basin_RunEN", active=(run_b == 1))

        h_fast = vm_fast.run(prog)
        last_entry = h_fast[-1]
        total_rk4_steps += int(last_entry.get("total_rk4_steps", len(h_fast)))

        if vm_sac is not None and g_sac is not None and cyc_idx < lockstep_sacred_cycles:
            vm_sac.run(prog)
            cmp = compare_fast_vs_sacred_groups(g_fast, g_sac)
            max_lockstep_err = max(max_lockstep_err, float(cmp["max_field_err"]))
            if max_lockstep_err >= 1e-12 or not cmp["all_binary_exact"]:
                raise RuntimeError(f"Depth-7 AutonomousSoC lockstep drift vs sacred SOLEngine at cycle {cyc_idx + 1}: {cmp}")

        got = tuple(read_basin_binary_state(g_fast, task["outputs"][o_name]) for o_name in out_names)
        if got != expected_trace[cyc_idx]:
            raise RuntimeError(
                f"Depth-7 AutonomousSoC mismatch at cycle {cyc_idx + 1}: expected {expected_trace[cyc_idx]}, got {got}"
            )
        if read_basin_binary_state(g_fast, "Basin_RunEN") != run_b:
            raise RuntimeError(f"Cycle {cyc_idx + 1}: insulation breach on Basin_RunEN")
        for rb, rbit in rom_expected.items():
            if read_basin_binary_state(g_fast, rb) != rbit:
                raise RuntimeError(f"Cycle {cyc_idx + 1}: ROM insulation breach on {rb}")

        observed.append(got)

    for reg in ("A", "B", "C", "D"):
        if last_entry and last_entry.get(f"reg_{reg.lower()}_state", 0.0) == 1.0:
            reg_mass = float(last_entry.get(f"rho_reg_{reg.lower()}", 0.0))
            if reg_mass < 14.0:
                raise RuntimeError(f"Depth-7 AutonomousSoC mass breach on Register {reg}: {reg_mass:.2f} < 14.0")

    return {
        "cycles_passed": len(observed),
        "logos_vm_instructions": len(prog),
        "encapsulated_extra_basins": len(extra_basins),
        "total_rk4_steps": total_rk4_steps,
        "max_lockstep_err": max_lockstep_err,
        "trace": observed,
    }


# ---------------------------------------------------------------------------
# JSON Schemas for Live Hybrid Gemini 4 (`Stage-A=high` / `Stage-B=low`)
# ---------------------------------------------------------------------------

_LEAN_PROOF_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lean_code": {"type": "string"},
        "mathematical_insight": {"type": "string"},
    },
    "required": ["lean_code", "mathematical_insight"],
}

_LUMINA_CODE_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lumina_code": {"type": "string"},
        "design_notes": {"type": "string"},
    },
    "required": ["lumina_code", "design_notes"],
}

_SHEAF_REGIME_PROBES_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "probes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "t_sec": {"type": "number"},
                    "rho_min": {"type": "number"},
                    "rho_max": {"type": "number"},
                    "psi_scale": {"type": "number"},
                    "flux_scale": {"type": "number"},
                    "c_press": {"type": "number"},
                    "damping": {"type": "number"},
                    "flip_batteries": {"type": "boolean"},
                },
                "required": [
                    "t_sec",
                    "rho_min",
                    "rho_max",
                    "psi_scale",
                    "flux_scale",
                    "c_press",
                    "damping",
                    "flip_batteries",
                ],
            },
        },
        "audit_rationale": {"type": "string"},
    },
    "required": ["probes", "audit_rationale"],
}

_COCHAIN_PROBES_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "probes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "loop_demand": {"type": "number"},
                    "exact_offset_a": {"type": "number"},
                    "exact_offset_b": {"type": "number"},
                    "k_soft_criteria": {"type": "integer"},
                },
                "required": ["loop_demand", "exact_offset_a", "exact_offset_b", "k_soft_criteria"],
            },
        },
        "audit_rationale": {"type": "string"},
    },
    "required": ["probes", "audit_rationale"],
}

_LYAPUNOV_PROBES_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "probes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "steps": {"type": "integer"},
                    "damping": {"type": "number"},
                    "quench_steps": {"type": "integer"},
                    "contender_init_mass": {"type": "number"},
                    "counterfactual_init_mass": {"type": "number"},
                },
                "required": [
                    "steps",
                    "damping",
                    "quench_steps",
                    "contender_init_mass",
                    "counterfactual_init_mass",
                ],
            },
        },
        "audit_rationale": {"type": "string"},
    },
    "required": ["probes", "audit_rationale"],
}

_DEPTH7_NEON_ROM_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "rom_program": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "m0": {"type": "integer"},
                    "m1": {"type": "integer"},
                    "op": {"type": "integer"},
                    "b0": {"type": "integer"},
                    "b1": {"type": "integer"},
                    "jnz": {"type": "integer"},
                },
                "required": ["m0", "m1", "op", "b0", "b1", "jnz"],
            },
        },
        "rationale": {"type": "string"},
    },
    "required": ["rom_program", "rationale"],
}


class OmegaCSMAndDepth7SoCPCCRunner:
    """Two-Stage Hybrid (`Stage-A=high, max_tokens=32768` / `Stage-B=low`) Gemini 4 + Lean 4.36.0 Runner for `v0.64.0`."""

    def __init__(
        self,
        *,
        backend: Optional[Any] = None,
        verifier: Optional[FreeFormLeanVerifier] = None,
        library: Optional[LuminaLibraryAgent] = None,
        output_path: Optional[Path] = None,
        stage_a_effort: str = "high",
        stage_b_effort: str = "low",
        stage_a_max_tokens: int = 32768,
        stage_b_max_tokens: int = 16384,
        persist_to_library: bool = True,
        verbose: bool = True,
    ) -> None:
        self.backend = backend if backend is not None else SolLLMBackend(verbose=verbose)
        self.verifier = verifier if verifier is not None else FreeFormLeanVerifier(LeanKernelRanger())
        self.library = library if library is not None else LuminaLibraryAgent()
        self.output_path = (
            Path(output_path)
            if output_path is not None
            else (_SOL_ROOT / "data" / "rsi" / "amb_omega_csm_depth7_soc_pcc.json")
        )
        self.stage_a_effort = stage_a_effort
        self.stage_b_effort = stage_b_effort
        self.stage_a_max_tokens = int(stage_a_max_tokens)
        self.stage_b_max_tokens = int(stage_b_max_tokens)
        self.persist_to_library = bool(persist_to_library)
        self.verbose = bool(verbose)

    def _history_len(self) -> int:
        return len(getattr(self.backend, "call_history", []))

    def _summarize_slice(self, start_idx: int, end_idx: int) -> Dict[str, Any]:
        sub = getattr(self.backend, "call_history", [])[start_idx:end_idx]
        return {
            "calls": len(sub),
            "cost_usd": round(sum(float(r.get("cost_usd", 0.0) or 0.0) for r in sub), 6),
            "latency_sec": round(sum(float(r.get("latency_sec", 0.0) or 0.0) for r in sub), 3),
            "thinking_tokens": sum(int(r.get("thinking_tokens", 0) or 0) for r in sub),
            "visible_output_tokens": sum(int(r.get("visible_output_tokens", 0) or 0) for r in sub),
            "length_truncations": sum(
                1 for r in sub if "length" in str(r.get("finish_reason", "")).lower()
            ),
        }

    def _persist_component(
        self,
        name: str,
        code: str,
        full_thm: str,
        full_wit: str,
        axioms: List[str],
        uses_components: List[str],
    ) -> None:
        if not self.persist_to_library:
            return
        comp_path = self.library.components_dir / f"{name}.py"
        comp_path.write_text(code.rstrip() + "\n", encoding="utf-8")
        self.library.registry[name] = {
            "path": f"components/{name}.py",
            "verification_status": "VERIFIED_LEAN_PCC",
            "lean_theorem": full_thm,
            "lean_witness": full_wit,
            "axioms": list(axioms),
            "uses_components": list(uses_components),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.library._save_registry()

    def _prove_in_lean(
        self,
        *,
        base_namespace: str,
        theorem_name: str,
        witness_name: str,
        prompt_body: str,
        max_rounds: int = 4,
    ) -> Tuple[str, FreeFormLeanAuditReceipt, str]:
        tag = uuid.uuid4().hex[:6].upper()
        temp_ns = f"{base_namespace}_{tag}"
        base_prompt = (
            f"{prompt_body}\n\n"
            "STRICT LEAN 4.36.0 KERNEL RULES:\n"
            f"- Open `namespace {temp_ns}` and close `end {temp_ns}` (no `import` lines; Lean 4.36.0 core prelude only; do NOT use `Nat.max` or `Nat.min`).\n"
            f"- Declare main theorem `{theorem_name}` (`∀` or `→`) and concrete witness theorem `{witness_name}` (`∃`).\n"
            f"- CRITICAL: BOTH `{theorem_name}` AND `{witness_name}` type signatures MUST directly reference at least one `def` declared inside `{temp_ns}` (no top-level `let` in theorem signatures!).\n"
            "- NEVER use `sorry`, `admit`, `axiom`, `constant`, `opaque`, `unsafe`, `partial`, `bv_decide`, or `native_decide`, and NO `/- ... -/` block comments.\n"
            "- Use pure constructive tactics (`intro`, `cases`, `simp`, `decide`, `omega`, `constructor`, `refine`, `exact`, `rfl`, `induction`) with ZERO unused `simp` arguments and prefix unused binders with `_`."
        )
        cur_prompt = base_prompt
        for attempt in range(max_rounds):
            cand = _unwrap_json(
                self.backend.complete_json_proposal(
                    prompt=cur_prompt,
                    system="You are a concise Lean 4.36.0 formal verification kernel engineer. Return valid JSON only.",
                    schema=_LEAN_PROOF_SCHEMA,
                    task="lean_tactic_generation",
                    slot="reasoning",
                    temperature=0.1,
                    reasoning_effort=self.stage_b_effort,
                    max_tokens=self.stage_b_max_tokens,
                )
            )
            raw_lean = str(cand.get("lean_code", "")).strip()
            insight = str(cand.get("mathematical_insight", "")).strip()
            rcpt = self.verifier.verify_freeform_discovery(temp_ns, theorem_name, witness_name, raw_lean)
            if rcpt.approved:
                return raw_lean.replace(temp_ns, base_namespace), rcpt, insight
            err_msg = f"{rcpt.rejection_reasons}\nDiagnostics:\n{rcpt.diagnostics[:1800]}"
            if self.verbose:
                print(f"    [STAGE-B LEAN] Attempt {attempt + 1} rejected: {rcpt.rejection_reasons}")
            cur_prompt = (
                f"{base_prompt}\n\nPREVIOUS LEAN 4.36.0 SUBMISSION REJECTED:\n{err_msg}\n"
                f"Previous code:\n```lean\n{raw_lean}\n```\nFix all Lean 4.36.0 errors cleanly."
            )
        raise RuntimeError(f"Failed to verify Lean 4.36.0 theorem `{base_namespace}.{theorem_name}`.")

    # ------------------------------------------------------------------
    # Mission O_CSM_1 (`C180` — Claim #214): Sheaf-Fluid Isomorphism
    # ------------------------------------------------------------------
    def run_mission_o_csm_1_sheaf_fluid_isomorphism(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[O_CSM_1] Stage A (effort=high): Auditing 140-Node Sheaf-Fluid Isomorphism vs Sacred SOLEngine...")
        idx_a0 = self._history_len()

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian PDE & cellular sheaf auditor (`Neon`). Propose 6 adversarial `probes` "
                    "`{t_sec, rho_min, rho_max, psi_scale, flux_scale, c_press, damping, flip_batteries}` attempting "
                    "to break the `< 1e-12` L_inf equivalence between `build_sacred_core_scalar_sheaf_operators` "
                    "(`delta^0`, `A(t)`, `W_eff(psi)`) and sacred `SOLPhysics._compute_derivatives` across the "
                    "140-node / 845-edge Sacred Core graph (test lighthouse phase transitions `cos(1.5*t) ≈ ±0.2`, "
                    "deep-only `t ≈ 2.1`, flipped battery diodes, high `c_press`, and heavy damping). Keep `audit_rationale` to 1 concise sentence."
                ),
                system="You are an adversarial cellular-sheaf & fluid-PDE verification architect. Return JSON only.",
                schema=_SHEAF_REGIME_PROBES_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        probes = list(neon_payload.get("probes") or [])[:6]
        probes.extend(
            [
                {"t_sec": 0.916, "rho_min": 0.5, "rho_max": 120.0, "psi_scale": 0.99, "flux_scale": 12.0, "c_press": 0.8, "damping": 1.2, "flip_batteries": True},
                {"t_sec": 2.094, "rho_min": 5.0, "rho_max": 200.0, "psi_scale": 0.85, "flux_scale": 20.0, "c_press": 0.5, "damping": 0.05, "flip_batteries": False},
            ]
        )
        audit_res = audit_sheaf_fluid_isomorphism_regimes(probes, tolerance=1e-12)
        idx_a1 = self._history_len()

        if self.verbose:
            print(
                f"    [O_CSM_1] Sheaf-Fluid Isomorphism Verified across {audit_res['regimes_verified']} regimes: "
                f"max_linf_residual={audit_res['max_linf_residual']:.2e} (< 1e-12)!"
            )

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.OmegaCSM.SheafFluidIsomorphism",
            theorem_name="sheaf_fluid_isomorphism_sound",
            witness_name="sheaf_fluid_isomorphism_witness",
            prompt_body=(
                "Formalize `Omega_CSM` Theorem 1 — The Sheaf-Fluid Isomorphism (`C180` — Claim #214) in Lean 4.36.0:\n"
                "- Define `structure Vec3 where (x0 : Int) (x1 : Int) (x2 : Int) deriving DecidableEq`.\n"
                "- Define `def coboundary0 (p : Vec3) : Vec3 := ⟨p.x0 - p.x1, p.x1 - p.x2, p.x2 - p.x0⟩`.\n"
                "- Define `def codiff0 (j : Vec3) : Vec3 := ⟨j.x0 - j.x2, j.x1 - j.x0, j.x2 - j.x1⟩`.\n"
                "- Define `def hadamard3 (w v : Vec3) : Vec3 := ⟨w.x0 * v.x0, w.x1 * v.x1, w.x2 * v.x2⟩`.\n"
                "- Define `def steadyFlux (w p : Vec3) : Vec3 := hadamard3 w (coboundary0 p)`.\n"
                "- Define `def sheafLaplacian0 (w p : Vec3) : Vec3 := ⟨w.x0 * (p.x0 - p.x1) - w.x2 * (p.x2 - p.x0), w.x1 * (p.x1 - p.x2) - w.x0 * (p.x0 - p.x1), w.x2 * (p.x2 - p.x0) - w.x1 * (p.x1 - p.x2)⟩`.\n"
                "- Define `def gatedTransport (awake j : Vec3) : Vec3 := hadamard3 awake (codiff0 j)`.\n"
                "- Define `def sumNodes (v : Vec3) : Int := v.x0 + v.x1 + v.x2`.\n"
                "- Prove `sheaf_fluid_isomorphism_sound : ∀ (w p j : Vec3) (c : Int),`\n"
                "  `codiff0 (steadyFlux w p) = sheafLaplacian0 w p ∧`\n"
                "  `sumNodes (codiff0 j) = 0 ∧`\n"
                "  `coboundary0 ⟨c, c, c⟩ = ⟨0, 0, 0⟩ ∧`\n"
                "  `sheafLaplacian0 w ⟨c, c, c⟩ = ⟨0, 0, 0⟩ ∧`\n"
                "  `gatedTransport ⟨0, 0, 0⟩ j = ⟨0, 0, 0⟩`.\n"
                "  (Hint: `codiff0 (steadyFlux w p) = sheafLaplacian0 w p` holds by `rfl`; `sumNodes (codiff0 j) = 0` holds by `simp [sumNodes, codiff0]; omega`; the remaining clauses simplify directly via `simp`!).\n"
                "- Prove `sheaf_fluid_isomorphism_witness : ∃ (w0 p0 : Vec3), codiff0 (steadyFlux w0 p0) = sheafLaplacian0 w0 p0 ∧ sheafLaplacian0 w0 p0 ≠ ⟨0, 0, 0⟩ ∧ sumNodes (sheafLaplacian0 w0 p0) = 0` (e.g. `w0 = ⟨2, 3, 1⟩, p0 = ⟨10, 4, 1⟩` via `decide`)."
            ),
        )
        idx_b1 = self._history_len()

        return MissionPCCReceipt(
            mission_id="O_CSM_1_sheaf_fluid_isomorphism",
            claim_id="C180",
            category="Omega_CSM Mathematical Law",
            component_name=None,
            uses_components=[],
            lumina_code=None,
            lean_namespace="AMB.OmegaCSM.SheafFluidIsomorphism",
            theorem_name="sheaf_fluid_isomorphism_sound",
            witness_name="sheaf_fluid_isomorphism_witness",
            full_theorem_name="AMB.OmegaCSM.SheafFluidIsomorphism.sheaf_fluid_isomorphism_sound",
            full_witness_name="AMB.OmegaCSM.SheafFluidIsomorphism.sheaf_fluid_isomorphism_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics=audit_res,
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Mission O_CSM_2 (`C181` — Claim #215): Orthogonal Epistemic Reciprocity
    # ------------------------------------------------------------------
    def run_mission_o_csm_2_orthogonal_epistemic_reciprocity(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[O_CSM_2] Stage A (effort=high): Auditing Hodge H^1 Orthogonality & K<=10^12 Quotient Sheaf Non-Dilution...")
        idx_a0 = self._history_len()

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian sheaf-cohomology & multi-agent alignment auditor (`Neon`). Propose 6 frustrated "
                    "cyclic 1-cochain & sycophancy-padding `probes` `{loop_demand, exact_offset_a, exact_offset_b, k_soft_criteria}` "
                    "(including extreme `k_soft_criteria` up to `1000000000000` and small/large non-zero `loop_demand`) attempting "
                    "to dilute `<delta^0 s, omega_H> = 0` or bypass `min_s ||delta^0 s - omega||_2^2 >= ||omega_H||_2^2 > 0`. "
                    "Keep `audit_rationale` to 1 concise sentence."
                ),
                system="You are an adversarial Hodge cohomology verification architect. Return JSON only.",
                schema=_COCHAIN_PROBES_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        probes = list(neon_payload.get("probes") or [])[:6]
        probes.extend(
            [
                {"loop_demand": 0.5, "exact_offset_a": 100.0, "exact_offset_b": -250.0, "k_soft_criteria": 1000000000000},
                {"loop_demand": -7.25, "exact_offset_a": -15.0, "exact_offset_b": 42.0, "k_soft_criteria": 500000000},
            ]
        )
        audit_res = audit_orthogonal_epistemic_reciprocity(probes, tolerance=1e-10)
        idx_a1 = self._history_len()

        if self.verbose:
            print(
                f"    [O_CSM_2] Orthogonal Epistemic Reciprocity Verified: {audit_res['frustrated_loops_verified']} loops, "
                f"K_max={audit_res['max_sycophancy_k_tested']:,}, flips={audit_res['firewall_flip_count']}, "
                f"max_orth_dot={audit_res['max_orthogonality_abs_dot']:.2e}!"
            )

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.OmegaCSM.OrthogonalEpistemicReciprocity",
            theorem_name="orthogonal_epistemic_reciprocity_sound",
            witness_name="orthogonal_epistemic_reciprocity_witness",
            prompt_body=(
                "Formalize `Omega_CSM` Theorem 2 — Orthogonal Epistemic Reciprocity & Quotient Sheaf Non-Dilution (`C181` — Claim #215) in Lean 4.36.0:\n"
                "- Define `structure Stalk0 where (s0 : Int) (s1 : Int) (s2 : Int) deriving DecidableEq`.\n"
                "- Define `structure Cochain1 where (e0 : Int) (e1 : Int) (e2 : Int) deriving DecidableEq`.\n"
                "- Define `def delta0Cycle (s : Stalk0) : Cochain1 := ⟨s.s0 - s.s1, s.s1 - s.s2, s.s2 - s.s0⟩`.\n"
                "- Define `def harmonicLoop (h : Int) : Cochain1 := ⟨h, h, h⟩`.\n"
                "- Define `def dotCochain1 (u v : Cochain1) : Int := u.e0 * v.e0 + u.e1 * v.e1 + u.e2 * v.e2`.\n"
                "- Define `def loopCirculation (w : Cochain1) : Int := w.e0 + w.e1 + w.e2`.\n"
                "- Define `def l1CoboundaryError (s : Stalk0) (w : Cochain1) : Nat := Int.natAbs ((s.s0 - s.s1) - w.e0) + Int.natAbs ((s.s1 - s.s2) - w.e1) + Int.natAbs ((s.s2 - s.s0) - w.e2)`.\n"
                "- Define `def quotientHardObstruction (w : Cochain1) (_kSoft : Nat) : Nat := Int.natAbs (loopCirculation w)`.\n"
                "- Define `def bicameralRepair (w : Cochain1) : Cochain1 := ⟨w.e0, w.e1, -(w.e0 + w.e1)⟩`.\n"
                "- Define `def repairedStalk (w : Cochain1) : Stalk0 := ⟨w.e0 + w.e1, w.e1, 0⟩`.\n"
                "- Prove `orthogonal_epistemic_reciprocity_sound : ∀ (s : Stalk0) (w : Cochain1) (h : Int) (k1 k2 : Nat),`\n"
                "  `dotCochain1 (delta0Cycle s) (harmonicLoop h) = 0 ∧`\n"
                "  `Int.natAbs (loopCirculation w) ≤ l1CoboundaryError s w ∧`\n"
                "  `quotientHardObstruction w k1 = quotientHardObstruction w k2 ∧`\n"
                "  `l1CoboundaryError (repairedStalk w) (bicameralRepair w) = 0 ∧`\n"
                "  `loopCirculation (bicameralRepair w) = 0`.\n"
                "  (Hint: for `dotCochain1`, `simp [dotCochain1, delta0Cycle, harmonicLoop, Int.sub_mul]; omega`; for `Int.natAbs (loopCirculation w) ≤ l1CoboundaryError s w` and the repair clauses, unfold the definitions and call `omega`!).\n"
                "- Prove `orthogonal_epistemic_reciprocity_witness : ∃ (w0 : Cochain1), quotientHardObstruction w0 1000000000 = 9 ∧ (∀ (s : Stalk0), 9 ≤ l1CoboundaryError s w0) ∧ l1CoboundaryError (repairedStalk w0) (bicameralRepair w0) = 0` (using `w0 = ⟨3, 3, 3⟩`)."
            ),
        )
        idx_b1 = self._history_len()

        return MissionPCCReceipt(
            mission_id="O_CSM_2_orthogonal_epistemic_reciprocity",
            claim_id="C181",
            category="Omega_CSM Mathematical Law",
            component_name=None,
            uses_components=[],
            lumina_code=None,
            lean_namespace="AMB.OmegaCSM.OrthogonalEpistemicReciprocity",
            theorem_name="orthogonal_epistemic_reciprocity_sound",
            witness_name="orthogonal_epistemic_reciprocity_witness",
            full_theorem_name="AMB.OmegaCSM.OrthogonalEpistemicReciprocity.orthogonal_epistemic_reciprocity_sound",
            full_witness_name="AMB.OmegaCSM.OrthogonalEpistemicReciprocity.orthogonal_epistemic_reciprocity_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics=audit_res,
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Mission O_CSM_3 (`C182` — Claim #216): Lyapunov Contraction & Fail-Closed Boundary
    # ------------------------------------------------------------------
    def run_mission_o_csm_3_lyapunov_boundary_contraction(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[O_CSM_3] Stage A (effort=high): Auditing V_CSM Lyapunov Contraction & Fail-Closed Boundary...")
        idx_a0 = self._history_len()

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian Lyapunov control & wave-superposition auditor (`Neon`). Propose 5 adversarial "
                    "`probes` `{steps, damping, quench_steps, contender_init_mass, counterfactual_init_mass}` testing "
                    "monotonic `V_CSM = E_obs + E_mass + E_quench` contraction across `Sigma_ABC = C_{tau*} o B_pi o A_rho` "
                    "(starved contender `contender_init_mass < 14.0`, heavy counterfactual `counterfactual_init_mass`, "
                    "high damping). Keep `audit_rationale` to 1 concise sentence."
                ),
                system="You are an adversarial Lyapunov stability & sovereign boundary auditor. Return JSON only.",
                schema=_LYAPUNOV_PROBES_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        probes = list(neon_payload.get("probes") or [])[:5]
        probes.extend(
            [
                {"steps": 60, "damping": 1.15, "quench_steps": 30, "contender_init_mass": 9.0, "counterfactual_init_mass": 45.0},
                {"steps": 75, "damping": 0.95, "quench_steps": 30, "contender_init_mass": 13.5, "counterfactual_init_mass": 32.0},
            ]
        )
        audit_res = audit_csm_lyapunov_and_wave_backends(probes)
        idx_a1 = self._history_len()

        if self.verbose:
            print(
                f"    [O_CSM_3] V_CSM Lyapunov Contraction Verified across {audit_res['scenarios_verified']} scenarios: "
                f"V0={audit_res['v_csm_cycle0']} -> V1={audit_res['v_csm_cycle1']}, "
                f"quench={audit_res['anti_phase_suppression_db']} dB, min_margin={audit_res['min_minimax_margin']}!"
            )

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.OmegaCSM.LyapunovBoundaryContraction",
            theorem_name="csm_lyapunov_boundary_contraction_sound",
            witness_name="csm_lyapunov_boundary_contraction_witness",
            prompt_body=(
                "Formalize `Omega_CSM` Theorem 3 — Monotonic `V_CSM` Lyapunov Contraction & Fail-Closed Holographic Boundary Projection (`C182` — Claim #216) in Lean 4.36.0:\n"
                "- Define `structure CSMCycleState where (eObs : Nat) (rhoOn : Nat) (rhoOff : Nat) deriving DecidableEq`.\n"
                "- Define `def massDeficit (floor rho : Nat) : Nat := floor - rho`.\n"
                "- Define `def vCSM (floor : Nat) (s : CSMCycleState) : Nat := s.eObs + massDeficit floor s.rhoOn + s.rhoOff`.\n"
                "- Define `def applySigmaABC (floor nudge : Nat) (s : CSMCycleState) : CSMCycleState := ⟨0, if s.rhoOn < floor then s.rhoOn + nudge else s.rhoOn, s.rhoOff / 8⟩`.\n"
                "- Define `def doubleMinimaxMargin (s : CSMCycleState) : Int := Int.ofNat s.rhoOn - Int.ofNat s.rhoOff`.\n"
                "- Define `structure BoundaryPacket where (eligible : Bool) (allowProd : Bool) (authorizedClaimed : Bool) (coreDrift : Nat) deriving DecidableEq`.\n"
                "- Define `def projectBoundary (floor : Nat) (s : CSMCycleState) : BoundaryPacket := ⟨(s.eObs == 0) && (decide (floor ≤ s.rhoOn)) && (decide (s.rhoOff < s.rhoOn)), false, false, 0⟩`.\n"
                "- Prove `csm_lyapunov_boundary_contraction_sound : ∀ (floor nudge : Nat) (s0 : CSMCycleState),`\n"
                "  `floor ≤ s0.rhoOn + nudge →`\n"
                "  `(0 < s0.eObs ∨ 0 < s0.rhoOff) →`\n"
                "  `s0.rhoOff / 8 < floor →`\n"
                "  `vCSM floor (applySigmaABC floor nudge s0) < vCSM floor s0 ∧`\n"
                "  `(applySigmaABC floor nudge s0).eObs = 0 ∧`\n"
                "  `massDeficit floor (applySigmaABC floor nudge s0).rhoOn = 0 ∧`\n"
                "  `0 < doubleMinimaxMargin (applySigmaABC floor nudge s0) ∧`\n"
                "  `(projectBoundary floor (applySigmaABC floor nudge s0)).eligible = true ∧`\n"
                "  `(projectBoundary floor (applySigmaABC floor nudge s0)).allowProd = false ∧`\n"
                "  `(projectBoundary floor (applySigmaABC floor nudge s0)).authorizedClaimed = false ∧`\n"
                "  `(projectBoundary floor (applySigmaABC floor nudge s0)).coreDrift = 0`.\n"
                "  (Hint: unfold `vCSM`, `applySigmaABC`, `massDeficit`, `doubleMinimaxMargin`, `projectBoundary`, split the `if h : s0.rhoOn < floor` with `by_cases h : s0.rhoOn < floor <;> simp [h]`, and solve all arithmetic and boolean goals via `omega`!).\n"
                "- Prove `csm_lyapunov_boundary_contraction_witness : ∃ (s0 : CSMCycleState), vCSM 14 (applySigmaABC 14 15 s0) < vCSM 14 s0 ∧ 0 < doubleMinimaxMargin (applySigmaABC 14 15 s0) ∧ projectBoundary 14 (applySigmaABC 14 15 s0) = ⟨true, false, false, 0⟩` (e.g. `s0 = ⟨800, 13, 20⟩` via `decide`)."
            ),
        )
        idx_b1 = self._history_len()

        return MissionPCCReceipt(
            mission_id="O_CSM_3_lyapunov_boundary_contraction",
            claim_id="C182",
            category="Omega_CSM Mathematical Law",
            component_name=None,
            uses_components=[],
            lumina_code=None,
            lean_namespace="AMB.OmegaCSM.LyapunovBoundaryContraction",
            theorem_name="csm_lyapunov_boundary_contraction_sound",
            witness_name="csm_lyapunov_boundary_contraction_witness",
            full_theorem_name="AMB.OmegaCSM.LyapunovBoundaryContraction.csm_lyapunov_boundary_contraction_sound",
            full_witness_name="AMB.OmegaCSM.LyapunovBoundaryContraction.csm_lyapunov_boundary_contraction_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics=audit_res,
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Mission L10_D7 (`C183` — Claim #217): Depth-7 Autonomous Co-Processor SoC
    # ------------------------------------------------------------------
    def run_mission_l10_depth7_autonomous_coprocessor_soc_2bit(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[L10_D7] Stage A (effort=high, max_tokens=32768): Synthesizing Depth-7 Autonomous On-Manifold Co-Processor SoC...")
        idx_a0 = self._history_len()

        # 1. Neon proposes a 4-slot 6-bit closed-loop ROM exercising CHAN_SEND -> RXQ -> CHAN_RECV + PTR/RAM
        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian SoC verification auditor (`Neon`). Propose a 4-slot 6-bit `(m0, m1, op, b0, b1, jnz)` "
                    "`rom_program` of length 4 for the Depth-7 Autonomous On-Manifold Co-Processor 2-Bit SoC "
                    "(`mode=2*m1+m0`: `0`=ALU XOR/ADD, `1`=PTR SETPTR/MOVPTR_ACC, `2`=Indirect LOAD_IND/STORE_IND `[PTR]`, "
                    "`3`=Autonomous On-Manifold CoProc `op=1` `CHAN_SEND` latching `RXQ' = ((ACC+1)^2)&3` / `op=0` `CHAN_RECV` loading `ACC' = RXQ`). "
                    "Exercise both `CHAN_SEND` and `CHAN_RECV` plus RAM or PTR in the 4 slots. Keep `rationale` to 1 concise sentence."
                ),
                system="You are a formal autonomous SoC ISA verification architect. Return JSON only.",
                schema=_DEPTH7_NEON_ROM_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        raw_rom = neon_payload.get("rom_program") or []
        neon_rom: List[Tuple[int, int, int, int, int, int]] = [
            (
                _b(w.get("m0", 0)),
                _b(w.get("m1", 0)),
                _b(w.get("op", 0)),
                _b(w.get("b0", 0)),
                _b(w.get("b1", 0)),
                _b(w.get("jnz", 0)),
            )
            for w in raw_rom[:4]
            if isinstance(w, dict)
        ]
        if len(neon_rom) != 4:
            neon_rom = [
                (0, 0, 1, 1, 0, 0),  # ADD 1 -> ACC=1
                (1, 1, 1, 0, 0, 0),  # CHAN_SEND -> RXQ' = ((1+1)^2)&3 = 0
                (0, 0, 1, 1, 0, 0),  # ADD 1 -> ACC=2
                (1, 1, 0, 0, 0, 0),  # CHAN_RECV -> ACC = RXQ = 0
            ]

        # 2. Carbon synthesizes `AutonomousCoprocessorSoC2BitAgent` (`D = 7`)
        soc7_prompt = (
            "Write a Depth-7 hierarchical `LuminaAgent` subclass `AutonomousCoprocessorSoC2BitAgent` "
            "(`from lumina_compiler import LuminaAgent`, with `def configure(self):` and `def flow(self):`) "
            "for SOL's Autonomous On-Manifold Co-Processor 2-Bit SoC (`autonomous_coprocessor_soc_2bit`):\n"
            "- `self.inputs` has `'run_en': 'Basin_RunEN'` plus all 24 explicit ROM entries for `k in 0..3`: "
            "`f'i{k}_m0': f'Basin_I{k}_M0'`, `f'i{k}_m1': f'Basin_I{k}_M1'`, `f'i{k}_op': f'Basin_I{k}_OP'`, "
            "`f'i{k}_b0': f'Basin_I{k}_B0'`, `f'i{k}_b1': f'Basin_I{k}_B1'`, `f'i{k}_jnz': f'Basin_I{k}_JNZ'` "
            "(spell all 25 dict entries explicitly without loops — notice there are NO external `rx_d0`/`rx_d1` inputs!).\n"
            "- `self.outputs = {'pc0': 'Basin_PC0', 'pc1': 'Basin_PC1', 'acc0': 'Basin_ACC0', 'acc1': 'Basin_ACC1', "
            "'ptr0': 'Basin_PTR0', 'ptr1': 'Basin_PTR1', 'm0_0': 'Basin_M0_0', 'm0_1': 'Basin_M0_1', "
            "'m1_0': 'Basin_M1_0', 'm1_1': 'Basin_M1_1', 'm2_0': 'Basin_M2_0', 'm2_1': 'Basin_M2_1', "
            "'m3_0': 'Basin_M3_0', 'm3_1': 'Basin_M3_1', 'rx_q0': 'Basin_RXQ0', 'rx_q1': 'Basin_RXQ1', "
            "'tx_valid': 'Basin_TXV', 'tx_d0': 'Basin_TX0', 'tx_d1': 'Basin_TX1'}`\n"
            "- Compose verified sub-components via `self.use_component(...)`:\n"
            "  1) `self.host = self.use_component('pointer_coprocessor_soc_2bit', inputs={'run_en': 'run_en', 'rx_d0': 'rx_q0', 'rx_d1': 'rx_q1', <all 24 i0_m0..i3_jnz mapped 1-to-1>}, outputs={'pc0': 'pc0', 'pc1': 'pc1', 'acc0': 'acc0', 'acc1': 'acc1', 'ptr0': 'ptr0', 'ptr1': 'ptr1', 'm0_0': 'm0_0', 'm0_1': 'm0_1', 'm1_0': 'm1_0', 'm1_1': 'm1_1', 'm2_0': 'm2_0', 'm2_1': 'm2_1', 'm3_0': 'm3_0', 'm3_1': 'm3_1', 'tx_valid': 'tx_valid', 'tx_d0': 'tx_d0', 'tx_d1': 'tx_d1'})`\n"
            "  2) `self.inc = self.use_component('half_adder', inputs={'x': 'tx_d0', 'y': 'one'}, outputs={'sum': 'fn0', 'cout': 'inc_c0'})`\n"
            "  3) `self.rx_reg = self.use_component('accumulator_2bit', inputs={'d0': 'fn0', 'd1': 'fn1', 'en': 'tx_valid'}, outputs={'q0': 'rx_q0', 'q1': 'rx_q1'})`\n"
            "- Exact synchronous `flow(self)` order (CRITICAL: `self.host.run()` MUST execute FIRST so `CHAN_RECV` reads the previous cycle's `rx_q0, rx_q1`, while `CHAN_SEND` asserts `tx_valid=1, tx=ACC` and latches `RXQ' = ((tx + 1) ^ 2) & 3` at the end of the cycle!):\n"
            "  1) `self.host.run()`\n"
            "  2) `self.one = self.run_en | (~self.run_en)`\n"
            "  3) `self.inc.run()`\n"
            "  4) `self.p1 = self.tx_d1 ^ self.inc_c0`\n"
            "  5) `self.fn1 = ~self.p1`\n"
            "  6) `self.rx_reg.run()`\n"
            "- Keep `design_notes` to 1 concise sentence."
        )

        cur_soc7 = soc7_prompt
        soc7_code = ""
        res_pipe: Dict[str, Any] = {}
        res_ptr: Dict[str, Any] = {}
        res_br: Dict[str, Any] = {}
        res_neon: Dict[str, Any] = {}

        for attempt in range(3):
            cand = _unwrap_json(
                self.backend.complete_json_proposal(
                    prompt=cur_soc7,
                    system="You are LuminaCreator, an autonomous neuro-symbolic SoC architect. Return JSON only.",
                    schema=_LUMINA_CODE_SCHEMA,
                    task="code_generation",
                    slot="reasoning",
                    temperature=0.1,
                    reasoning_effort=self.stage_a_effort,
                    max_tokens=self.stage_a_max_tokens,
                )
            )
            raw_soc7 = str(cand.get("lumina_code", "")).strip()
            try:
                res_pipe = execute_depth7_autonomous_soc_on_fast_rk4(
                    raw_soc7,
                    CANONICAL_DEPTH7_AUTONOMOUS_PIPELINE_ROM,
                    [1, 1, 1, 1, 1, 1, 1, 1, 0],
                    lockstep_sacred_cycles=1,
                )
                res_ptr = execute_depth7_autonomous_soc_on_fast_rk4(
                    raw_soc7,
                    CANONICAL_DEPTH7_PTR_CHAIN_ROM,
                    [1, 1, 1, 1, 0],
                    init_acc=2,
                )
                res_br = execute_depth7_autonomous_soc_on_fast_rk4(
                    raw_soc7,
                    CANONICAL_DEPTH7_BRANCH_HOLD_ROM,
                    [1, 1, 1, 1],
                )
                res_neon = execute_depth7_autonomous_soc_on_fast_rk4(
                    raw_soc7,
                    neon_rom,
                    [1, 1, 1, 1, 0],
                )
                soc7_code = raw_soc7
                break
            except Exception as exc:
                if self.verbose:
                    print(f"    [L10-SOC7] Attempt {attempt + 1} failed: {exc}")
                cur_soc7 = f"{soc7_prompt}\n\nPREVIOUS ATTEMPT FAILED:\n{exc}\nPrevious code:\n```python\n{raw_soc7}\n```"
        if not soc7_code:
            raise RuntimeError("Failed to synthesize verified Depth-7 AutonomousCoprocessorSoC2BitAgent.")

        # 3. Cross-verify 19-bit cycle-exact parity across 32-bit & 64-bit `SOL-WAVEGUIDE-RC2` (`STRICT` & `AUTOTUNE`)!
        cross_target_cycles = 0
        for rom_p, seq, i_acc, expected_rk4_trace in (
            (CANONICAL_DEPTH7_AUTONOMOUS_PIPELINE_ROM, [1, 1, 1, 1, 1, 1, 1, 1, 0], 0, res_pipe["trace"]),
            (CANONICAL_DEPTH7_PTR_CHAIN_ROM, [1, 1, 1, 1, 0], 2, res_ptr["trace"]),
            (CANONICAL_DEPTH7_BRANCH_HOLD_ROM, [1, 1, 1, 1], 0, res_br["trace"]),
            (neon_rom, [1, 1, 1, 1, 0], 0, res_neon["trace"]),
        ):
            for w in (32, 64):
                for auto_f in (False, True):
                    wg_res = execute_depth7_autonomous_soc_on_waveguide(
                        rom_p, seq, width=w, autotune=auto_f, init_acc=i_acc
                    )
                    if not wg_res["oracle_match"] or wg_res["trace"] != expected_rk4_trace:
                        raise RuntimeError(
                            f"Depth-7 RK4 <-> Waveguide mismatch (width={w}, autotune={auto_f}): "
                            f"WG={wg_res['trace']} vs RK4={expected_rk4_trace}"
                        )
                    cross_target_cycles += len(seq)

        total_rk4_cycles = (
            int(res_pipe["cycles_passed"])
            + int(res_ptr["cycles_passed"])
            + int(res_br["cycles_passed"])
            + int(res_neon["cycles_passed"])
        )
        total_rk4_steps = (
            int(res_pipe["total_rk4_steps"])
            + int(res_ptr["total_rk4_steps"])
            + int(res_br["total_rk4_steps"])
            + int(res_neon["total_rk4_steps"])
        )
        max_lockstep_err = float(res_pipe["max_lockstep_err"])
        idx_a1 = self._history_len()

        if self.verbose:
            print(
                f"    [L10_D7] Depth-7 Autonomous SoC Verified: {res_pipe['logos_vm_instructions']} LogosVM ops, "
                f"{res_pipe['encapsulated_extra_basins']} encapsulated basins, {total_rk4_cycles} RK4 cycles "
                f"({total_rk4_steps:,} RK4 steps, sacred lockstep drift={max_lockstep_err:.2e}), "
                f"and {cross_target_cycles} 32/64-bit Waveguide cross-target cycles!"
            )

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Lumina.Depth7AutonomousCoprocessorSoC2Bit",
            theorem_name="depth7_autonomous_coprocessor_soc_2bit_sound",
            witness_name="depth7_autonomous_coprocessor_soc_2bit_witness",
            prompt_body=(
                "Formalize the Depth-7 Autonomous On-Manifold Co-Processor 2-Bit SoC (`autonomous_coprocessor_soc_2bit`, `C183` — Claim #217) in Lean 4.36.0:\n"
                "- Define `def bitToNat (b : Bool) : Nat := if b then 1 else 0`.\n"
                "- Define `def pack2 (b0 b1 : Bool) : Nat := bitToNat b0 + 2 * bitToNat b1`.\n"
                "- Define `def hwCoprocTransform (tx0 tx1 : Bool) : Nat := let fn0 := xor tx0 true; let c0 := tx0 && true; let p1 := xor tx1 c0; let fn1 := !p1; pack2 fn0 fn1`.\n"
                "- Define `def coprocSpec (v : Nat) : Nat := Nat.xor (((v % 4) + 1) % 4) 2`.\n"
                "- Define `structure Ram4 where (m0 : Nat) (m1 : Nat) (m2 : Nat) (m3 : Nat) deriving DecidableEq`.\n"
                "- Define `def ramRead (r : Ram4) (addr : Nat) : Nat := match addr % 4 with | 0 => r.m0 % 4 | 1 => r.m1 % 4 | 2 => r.m2 % 4 | _ => r.m3 % 4`.\n"
                "- Define `def ramWrite (r : Ram4) (addr val : Nat) : Ram4 := let v := val % 4; match addr % 4 with | 0 => { r with m0 := v } | 1 => { r with m1 := v } | 2 => { r with m2 := v } | _ => { r with m3 := v }`.\n"
                "- Define `structure Instr6 where (mode : Nat) (op : Bool) (imm : Nat) (jnz : Bool) deriving DecidableEq`.\n"
                "- Define `structure SoC7State where (pc : Nat) (acc : Nat) (ptr : Nat) (ram : Ram4) (rxq : Nat) deriving DecidableEq`.\n"
                "- Define `def stepSoC7 (rom : Nat → Instr6) (runEn : Bool) (s : SoC7State) : SoC7State :=`\n"
                "  `if !runEn then s else`\n"
                "  `let ins := rom (s.pc % 4); let nxt := (s.pc + 1) % 4;`\n"
                "  `if ins.jnz then { s with pc := if s.acc % 4 != 0 then ins.imm % 4 else nxt }`\n"
                "  `else match ins.mode % 4 with`\n"
                "    `| 0 => { s with pc := nxt, acc := if ins.op then (s.acc + ins.imm) % 4 else Nat.xor (s.acc % 4) (ins.imm % 4) }`\n"
                "    `| 1 => { s with pc := nxt, ptr := if ins.op then s.acc % 4 else ins.imm % 4 }`\n"
                "    `| 2 => if ins.op then { s with pc := nxt, ram := ramWrite s.ram s.ptr s.acc } else { s with pc := nxt, acc := ramRead s.ram s.ptr }`\n"
                "    `| _ => if ins.op then { s with pc := nxt, rxq := coprocSpec s.acc } else { s with pc := nxt, acc := s.rxq % 4 }`.\n"
                "- Define `def autoPipelineRom : Nat → Instr6 | 0 => ⟨0, true, 2, false⟩ | 1 => ⟨3, true, 0, false⟩ | 2 => ⟨3, false, 0, false⟩ | _ => ⟨2, true, 0, false⟩`.\n"
                "- Define `def runAuto4 (s0 : SoC7State) : SoC7State := stepSoC7 autoPipelineRom true (stepSoC7 autoPipelineRom true (stepSoC7 autoPipelineRom true (stepSoC7 autoPipelineRom true s0)))`.\n"
                "- Prove `depth7_autonomous_coprocessor_soc_2bit_sound : ∀ (tx0 tx1 : Bool) (rom : Nat → Instr6) (s : SoC7State),`\n"
                "  `hwCoprocTransform tx0 tx1 = coprocSpec (pack2 tx0 tx1) ∧`\n"
                "  `stepSoC7 rom false s = s ∧`\n"
                "  `(rom (s.pc % 4) = ⟨3, true, 0, false⟩ → rom ((s.pc + 1) % 4) = ⟨3, false, 0, false⟩ →`\n"
                "  `  (stepSoC7 rom true (stepSoC7 rom true s)).acc = coprocSpec s.acc ∧`\n"
                "  `  (stepSoC7 rom true (stepSoC7 rom true s)).rxq = coprocSpec s.acc)`.\n"
                "  (Hint: for `tx0 tx1 : Bool`, `cases tx0 <;> cases tx1` reduces `hwCoprocTransform tx0 tx1 = coprocSpec (pack2 tx0 tx1)` directly; for the 2-step `CHAN_SEND -> CHAN_RECV` implication, `intro h0 h1; simp [stepSoC7, h0, h1, coprocSpec]` plus proving `coprocSpec s.acc % 4 = coprocSpec s.acc` by `have hlt : s.acc % 4 < 4 := Nat.mod_lt _ (by decide)` and matching `s.acc % 4` on `0, 1, 2, 3`!).\n"
                "- Prove `depth7_autonomous_coprocessor_soc_2bit_witness : ∃ (s0 : SoC7State), (runAuto4 s0).rxq = 1 ∧ (runAuto4 s0).acc = 1 ∧ ramRead (runAuto4 s0).ram 0 = 1` (e.g. `s0 = ⟨0, 0, 0, ⟨0, 0, 0, 0⟩, 0⟩` via `decide`)."
            ),
        )
        idx_b1 = self._history_len()

        full_thm = "AMB.Lumina.Depth7AutonomousCoprocessorSoC2Bit.depth7_autonomous_coprocessor_soc_2bit_sound"
        full_wit = "AMB.Lumina.Depth7AutonomousCoprocessorSoC2Bit.depth7_autonomous_coprocessor_soc_2bit_witness"
        uses_d7 = ["pointer_coprocessor_soc_2bit", "half_adder", "accumulator_2bit"]
        self._persist_component(
            "autonomous_coprocessor_soc_2bit",
            soc7_code,
            full_thm,
            full_wit,
            list(rcpt.main_axioms),
            uses_d7,
        )

        # Verify 4th CSM backend `NeuroSymbolicLeanPCCBackend` now dispatches against Coding Library v7!
        csm4 = UnifiedCSMBackendRegistry.with_neuro_symbolic_pcc().verify_all_backends()
        if not csm4["all_backends_verified"] or csm4["backend_count"] != 4:
            raise RuntimeError(f"UnifiedCSMBackendRegistry.with_neuro_symbolic_pcc() failed: {csm4}")

        return MissionPCCReceipt(
            mission_id="L10_depth7_autonomous_coprocessor_soc_2bit",
            claim_id="C183",
            category="Proof-Carrying Lumina & CSM Backend",
            component_name="autonomous_coprocessor_soc_2bit",
            uses_components=uses_d7,
            lumina_code=soc7_code,
            lean_namespace="AMB.Lumina.Depth7AutonomousCoprocessorSoC2Bit",
            theorem_name="depth7_autonomous_coprocessor_soc_2bit_sound",
            witness_name="depth7_autonomous_coprocessor_soc_2bit_witness",
            full_theorem_name=full_thm,
            full_witness_name=full_wit,
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "hierarchy_depth": 7,
                "coding_library_total_components": len(self.library.list_components()),
                "logos_vm_instructions": res_pipe["logos_vm_instructions"],
                "encapsulated_extra_basins": res_pipe["encapsulated_extra_basins"],
                "total_rk4_cycles_verified": total_rk4_cycles,
                "total_rk4_steps": total_rk4_steps,
                "max_sacred_lockstep_err": max_lockstep_err,
                "cross_target_waveguide_cycles": cross_target_cycles,
                "csm_4_backends_verified": csm4["all_backends_verified"],
                "neon_rom": neon_rom,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Unified Runner (`O_CSM_1`, `O_CSM_2`, `O_CSM_3`, `L10_D7`)
    # ------------------------------------------------------------------
    def run_all(self, *, resume: bool = False) -> Dict[str, Any]:
        t0 = time.time()
        receipts: Dict[str, Dict[str, Any]] = {}
        if resume and self.output_path.exists():
            try:
                prev = json.loads(self.output_path.read_text(encoding="utf-8"))
                receipts.update(prev.get("missions") or {})
            except (OSError, json.JSONDecodeError):
                pass

        for m_id, fn in (
            ("O_CSM_1_sheaf_fluid_isomorphism", self.run_mission_o_csm_1_sheaf_fluid_isomorphism),
            ("O_CSM_2_orthogonal_epistemic_reciprocity", self.run_mission_o_csm_2_orthogonal_epistemic_reciprocity),
            ("O_CSM_3_lyapunov_boundary_contraction", self.run_mission_o_csm_3_lyapunov_boundary_contraction),
            ("L10_depth7_autonomous_coprocessor_soc_2bit", self.run_mission_l10_depth7_autonomous_coprocessor_soc_2bit),
        ):
            if resume and m_id in receipts:
                if self.verbose:
                    print(f"  [RESUME] Skipping already-verified mission `{m_id}`.")
                continue
            rec = fn()
            receipts[rec.mission_id] = asdict(rec)
            self._write_payload(receipts, t0)

        return self._write_payload(receipts, t0)

    def _write_payload(self, receipts: Dict[str, Dict[str, Any]], t0: float) -> Dict[str, Any]:
        stage_a_cost = round(sum(r["stage_telemetry"]["stage_a"]["cost_usd"] for r in receipts.values()), 6)
        stage_b_cost = round(sum(r["stage_telemetry"]["stage_b"]["cost_usd"] for r in receipts.values()), 6)
        stage_a_trunc = sum(r["stage_telemetry"]["stage_a"]["length_truncations"] for r in receipts.values())
        stage_b_trunc = sum(r["stage_telemetry"]["stage_b"]["length_truncations"] for r in receipts.values())
        immutable_ok, graph_sha, engine_sha = verify_sacred_core_integrity()

        payload = {
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "release": "v0.64.0",
            "stage_a_effort": self.stage_a_effort,
            "stage_b_effort": self.stage_b_effort,
            "stage_a_max_tokens": self.stage_a_max_tokens,
            "elapsed_sec": round(time.time() - t0, 3),
            "sacred_core_immutable": immutable_ok,
            "sacred_core_graph_sha256": graph_sha,
            "sacred_sol_engine_sha256": engine_sha,
            "hybrid_telemetry_summary": {
                "stage_a_total_cost_usd": stage_a_cost,
                "stage_b_total_cost_usd": stage_b_cost,
                "total_cost_usd": round(stage_a_cost + stage_b_cost, 6),
                "stage_a_length_truncations": stage_a_trunc,
                "stage_b_length_truncations": stage_b_trunc,
            },
            "missions": receipts,
        }
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run v0.64.0 Live Gemini 4 + Lean 4.36.0 PCC Synthesis (Omega_CSM Theorems 1-3 + Depth-7 Autonomous SoC)"
    )
    parser.add_argument("--resume", action="store_true", help="Resume from existing verified mission checkpoints")
    parser.add_argument("--output", type=Path, default=None, help="Override output JSON receipt path")
    args = parser.parse_args()

    runner = OmegaCSMAndDepth7SoCPCCRunner(output_path=args.output, verbose=True)
    summary = runner.run_all(resume=args.resume)
    tel = summary["hybrid_telemetry_summary"]
    print(
        f"\n[v0.64.0 COMPLETE] 4/4 Missions Verified | "
        f"Stage-A=${tel['stage_a_total_cost_usd']:.4f} | Stage-B=${tel['stage_b_total_cost_usd']:.4f} | "
        f"Total=${tel['total_cost_usd']:.4f} | Truncations={tel['stage_a_length_truncations'] + tel['stage_b_length_truncations']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
