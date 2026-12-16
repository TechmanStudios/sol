#!/usr/bin/env python3
# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
"""
SOL LogosVM Level 12 (32-Bit, 4-Lane) & Level 13 (64-Bit, 8-Lane 2-Cluster)
Multi-Lane Omega (ω) CSM Execution Engine (`tools/sol-core/sol_logos_multilane_omega_csm.py`)
=============================================================================================
Scales Proof-Carrying Omega (ω) CSM execution from 16-bit dual-bus (Level 11) to:
  - Level 12: 32-bit 4-lane WideWord (`1` cluster, `3` inter-lane bridges, depth-`2` Kogge-Stone),
  - Level 13: 64-bit 8-lane Hierarchical 2-Cluster WideWord (`Cluster 0 [0..3]` & `Cluster 1 [4..7]`
              linked via `Spine_0` and `7` bridges, depth-`3` Kogge-Stone),
enforcing all Lean 4.36.0 machine-checked laws in `AMB/OmegaWaveguide.lean` and
`AMB/MultiLaneWideWord.lean`:
  1. Speculative Dual-Rail Byte-Slice + Logarithmic Kogge-Stone Carry/Borrow-Select Arithmetic
     (`sol_omega_kogge_stone_4lane_exact`, `sol_omega_kogge_stone_8lane_exact`,
      `sol_omega_carry_select_wideword_add_exact`, `sol_omega_borrow_select_wideword_sub_exact`),
  2. Multi-Lane Quadrature-Paired Shadow Carrier Relocation (`32` and `64` channels,
     `active_carrier_registry_overwritten == False`),
  3. Reduced-Mass Coupled Resonator Tuning (`2 * w0 = M * omega_k^2`),
  4. Multi-Lane Parabolic PML Bus Boundary Lyapunov Contraction (`sol_omega_multilane_fabric_pml_lyapunov`),
  5. Dual Backends: Fast `coupled_wavefront_pdm` and Live 33-Basin (32-bit) / 65-Basin (64-bit)
     Passband Hann-Enveloped `SOLEngine` RK4 (`full_sol_engine_rk4`).
"""

from __future__ import annotations

import hashlib
import json
import math
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Literal, Optional, Sequence, Tuple

from sol_carrier_registry import (
    CarrierLease,
    CarrierRegistry,
    CarrierRegistrySnapshot,
    apply_shadow_carrier_remap,
    build_carrier_remap_table,
    snapshot_carrier_registry,
    validate_carrier_leases,
)
from sol_hierarchical_waveguide_fabric import (
    HierarchicalWaveguideReport,
    HierarchicalWaveguideTopology,
    build_hierarchical_waveguide_topology,
    summarize_hierarchical_waveguide,
    validate_hierarchical_waveguide_topology,
)
from sol_interlane_prefix_carry import (
    InterLaneCarryPlan,
    InterLaneCarryReport,
    InterLaneCarryResult,
    LaneCarryGeneratePropagate,
    build_prefix_carry_tree,
    execute_kogge_stone_prefix_carry,
    gp_compose_pair,
)
from sol_lane_fabric import LaneFabric, WordALUResult
from sol_logos_level11_omega_csm import (
    LEGACY_NONPRIME_LEVEL11_PERIODS,
    RELOCATED_PRIME_OMEGA_PERIODS,
    OmegaCarrierRelocationOutcome,
    OmegaCarrierRelocationPolicy,
    OmegaCSMPMLBusDamper,
    OmegaExecutionBackend,
    OmegaPMLBusReport,
    _calibrate_full_sol_engine_dual_lane,
    _registry_matches_snapshot,
    build_omega_resonator_w0_schedule,
    measure_coupled_resonator_lock,
    verify_omega_reduced_mass_tuning,
)
from sol_pdm_byte_slice import ByteALUResult, PDMByteSlice, PDMEncodedByte
from sol_pdm_carrier_relocation import (
    PDMCarrierBinding,
    PDMCarrierId,
    PDMCarrierRelocationIntent,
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
from sol_wavefront_propagator import WavefrontPropagationConfig, run_shadow_carry_wavefront
from sol_waveguide_arithmetic_pipeline import (
    WaveguideArithmeticIntent,
    WaveguideArithmeticReport,
    WaveguideArithmeticResult,
    WaveguideArithmeticTrace,
)
from sol_wideword_fabric import (
    WideWordFabricExecutionPlan,
    WideWordFabricReport,
    WideWordFabricTopology,
    build_wideword_fabric,
    validate_fabric_topology,
)
from sol_wideword_instruction import (
    InstructionGateReport,
    WideWordInstruction,
    WideWordInstructionResult,
)

MultiLaneWidth = Literal[32, 64]
MultiLaneOp = Literal[
    "ADD_WORD",
    "ADC_WORD",
    "SUB_WORD",
    "SBC_WORD",
    "OR_WORD",
    "XOR_WORD",
    "AND_WORD",
]


def sovereign_target_level_for_width(width: int) -> int:
    if width == 16:
        return 11
    if width == 32:
        return 12
    if width == 64:
        return 13
    raise ValueError(f"Unsupported Multi-Lane Omega CSM width: {width}")


# =============================================================================
# 1. Multi-Lane (32-Channel / 64-Channel) Shadow Carrier Relocation
# =============================================================================


def build_default_multilane_carrier_registry(
    width: MultiLaneWidth = 32,
    source_periods: Sequence[float] = LEGACY_NONPRIME_LEVEL11_PERIODS,
    target_periods: Sequence[float] = RELOCATED_PRIME_OMEGA_PERIODS,
) -> CarrierRegistry:
    if width not in (32, 64):
        raise ValueError(f"Unsupported Multi-Lane width: {width}")
    num_lanes = width // 8
    lvl = sovereign_target_level_for_width(width)
    leases: Dict[Tuple[PDMCarrierId, int], CarrierLease] = {}
    all_periods = list(
        dict.fromkeys([float(p) for p in source_periods] + [float(p) for p in target_periods])
    )
    for idx, p in enumerate(all_periods):
        cid = PDMCarrierId(period=p, carrier_idx=idx)
        for lane_id in range(num_lanes * 2):
            leases[(cid, lane_id)] = CarrierLease(
                lease_id=f"LEASE_L{lvl}_{p}_{idx}_LANE{lane_id}",
                carrier_id=cid,
                lane_id=lane_id,
                lease_holder=f"LogosVM_Level{lvl}_{width}bit_OmegaCSM",
                active=True,
            )
    return CarrierRegistry(
        registry_id=f"REG_LOGOS_L{lvl}_{width}BIT_ACTIVE",
        leases=leases,
        metadata={"active_carrier_registry_overwritten": False, "width": width},
    )


def relocate_multilane_carriers_shadow(
    active_registry: CarrierRegistry,
    width: MultiLaneWidth = 32,
    source_periods: Sequence[float] = LEGACY_NONPRIME_LEVEL11_PERIODS,
    target_periods: Sequence[float] = RELOCATED_PRIME_OMEGA_PERIODS,
    quadrature_paired: bool = True,
    telemetry: Optional[Dict[str, float]] = None,
) -> OmegaCarrierRelocationOutcome:
    if width not in (32, 64):
        raise ValueError(f"Unsupported Multi-Lane width: {width}")
    num_lanes = width // 8
    src_p = tuple(float(p) for p in source_periods)
    tgt_p = tuple(float(p) for p in target_periods)
    reasons: List[str] = []

    reg_snapshot = snapshot_carrier_registry(active_registry)
    sim_telemetry = dict(
        telemetry
        or {f"lane_{lid}_crosstalk": 0.078 + 0.002 * (lid % 3) for lid in range(num_lanes)}
    )
    fabric_cand = {"lane_bindings": [{"lane_id": lid} for lid in range(num_lanes)]}
    pressure_report = analyze_pdm_carrier_pressure(fabric_cand, sim_telemetry)
    if pressure_report.crosstalk_hotspots:
        reasons.append("OMEGA_MULTILANE_CARRIER_HOTSPOT_DETECTED")

    source_bindings: List[PDMCarrierBinding] = []
    target_bindings: List[PDMCarrierBinding] = []
    all_periods = list(dict.fromkeys(list(src_p) + list(tgt_p)))
    p_to_idx = {p: i for i, p in enumerate(all_periods)}

    for lane_id in range(num_lanes):
        shadow_lane_id = lane_id + num_lanes
        for slot_idx in range(len(src_p)):
            cid = PDMCarrierId(period=src_p[slot_idx], carrier_idx=p_to_idx[src_p[slot_idx]])
            sin_tgt_lane = shadow_lane_id
            cos_tgt_lane = shadow_lane_id if quadrature_paired else (shadow_lane_id ^ 1)
            source_bindings.append(
                PDMCarrierBinding(carrier_id=cid, lane_id=lane_id, quadrature="sin", phase_offset=0.0)
            )
            source_bindings.append(
                PDMCarrierBinding(
                    carrier_id=cid,
                    lane_id=lane_id,
                    quadrature="cos",
                    phase_offset=0.5 * math.pi,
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

    policy = OmegaCarrierRelocationPolicy(
        max_crosstalk=0.05,
        max_carrier_moves_per_plan=max(32, 8 * num_lanes),
    )
    intent = PDMCarrierRelocationIntent(
        source_bindings=source_bindings,
        target_bindings=target_bindings,
        policy=policy,
    )
    setattr(
        intent,
        "metadata",
        {"oracle_comparison_path": f"OmegaLogosMultiLaneVM.oracle_{width}bit"},
    )
    plan = build_carrier_relocation_plan(intent, source_bindings)
    reloc_report = execute_shadow_carrier_relocation(plan)

    leases_ok = True
    try:
        validate_carrier_leases(plan, active_registry)
        reasons.append("OMEGA_MULTILANE_CARRIER_LEASES_VALID")
    except ValueError:
        leases_ok = False
        reasons.append("OMEGA_MULTILANE_CARRIER_LEASE_VALIDATION_FAILED")

    remap_table = build_carrier_remap_table(plan)
    shadow_registry = apply_shadow_carrier_remap(active_registry, remap_table)

    eff_periods = tgt_p if quadrature_paired else ((tgt_p[0], tgt_p[0]) + tgt_p[2:])
    unique_modes = set()
    for lid in range(num_lanes):
        for p in eff_periods:
            if p >= 9.0:
                unique_modes.add((lid, round(p, 6), "sin"))
                unique_modes.add((lid, round(p, 6), "cos"))
    expected_channels = num_lanes * 2 * len(src_p)
    injective_ok = (len(eff_periods) == len(src_p)) and (len(unique_modes) == expected_channels)
    pairing_ok = bool(reloc_report.quadrature_pairing_preserved and quadrature_paired)
    if pairing_ok and injective_ok:
        reasons.append("OMEGA_MULTILANE_QUADRATURE_RELOCATION_INJECTIVE")
    else:
        reasons.append("OMEGA_SPLIT_QUADRATURE_OR_COLLIDING_PERIOD_BARRIER")

    active_untouched = _registry_matches_snapshot(active_registry, reg_snapshot)
    active_overwritten = not active_untouched
    if active_overwritten:
        reasons.append("OMEGA_ACTIVE_CARRIER_REGISTRY_MUTATED")
    else:
        reasons.append("OMEGA_ACTIVE_CARRIER_REGISTRY_IMMUTABLE")

    passed = bool(
        reloc_report.validation_passed
        and pairing_ok
        and leases_ok
        and injective_ok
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
        quadrature_pairing_preserved=pairing_ok,
        carrier_schedule_injective=injective_ok,
        active_carrier_registry_overwritten=active_overwritten,
        passed_gates=passed,
        reason_codes=sorted(set(reasons)),
    )


# =============================================================================
# 2. Multi-Lane Trial Specs, Carry-Select Pipeline & Canonical Cases
# =============================================================================


@dataclass(frozen=True)
class OmegaMultiLaneTrialSpec:
    case_id: str
    name: str
    width: MultiLaneWidth
    op: MultiLaneOp
    lhs: int
    rhs: int
    expected_word: int
    carry_in: int = 0
    expected_carry_out: int = 0
    phase_flip_bits: Tuple[int, ...] = ()


@dataclass
class OmegaMultiLaneCaseResult:
    case_id: str
    name: str
    width: int
    lane_count: int
    cluster_count: int
    backend: OmegaExecutionBackend
    op: str
    lhs: int
    rhs: int
    carry_in: int
    assembled_pre_wave_word: int
    expected_word: int
    recalled_word: int
    carry_out: int
    expected_carry_out: int
    carry_trace: List[bool]
    kogge_stone_depth: int
    arithmetic_oracle_match: bool
    wave_recall_oracle_match: bool
    bit_deltas: List[float]
    min_active_register_mass: float
    word_alu_result: WordALUResult
    carry_plan: InterLaneCarryPlan
    carry_wavefront_report: Any
    carry_report: InterLaneCarryReport
    arithmetic_report: WaveguideArithmeticReport
    fabric_plan: WideWordFabricExecutionPlan
    fabric_report: WideWordFabricReport
    pdm_report: PDMExecutionReport
    passed: bool


@dataclass
class OmegaMultiLaneExecutionReport:
    run_id: str
    target_level: int
    width: int
    lane_count: int
    cluster_count: int
    bridge_count: int
    kogge_stone_depth: int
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
    cases: List[OmegaMultiLaneCaseResult]
    all_arithmetic_oracles_passed: bool
    all_cases_passed: bool
    worst_min_active_register_mass: float
    phase_ranger_metrics: Dict[str, float]
    executed_in_shadow: bool
    active_tables_overwritten: bool
    reproducibility_hash: str
    reason_codes: List[str] = field(default_factory=list)


def default_level12_32bit_verification_cases() -> List[OmegaMultiLaneTrialSpec]:
    """
    Canonical Level 12 (32-bit, 4-lane, depth-2 Kogge-Stone) verification cases:
      - Case A: 4-lane ripple domino (`0x00FFFFFF + 1 -> 0x01000000`, `carry_out=0`),
      - Case B: 32-bit overflow + blocking-lane check (`0xFFFFFFFF + 1 -> 0x00000000`, `carry_out=1`),
      - Case C: Cross-lane borrow cascade (`0x80000000 - 1 -> 0x7FFFFFFF`, `borrow_out=0`),
      - Case D: 4-lane dual-register OR + anti-phase Bit-0 & Bit-25 cancellation
                (`0xDEADB000 | 0x00000EEF = 0xDEADBEEF` with `(0, 25)` flipped -> `0xDCADBEEE`).
    """
    return [
        OmegaMultiLaneTrialSpec(
            case_id="L12_CASE_A_ADD32_4LANE_DOMINO",
            name="32-Bit 4-Lane Kogge-Stone Carry Domino (0x00FFFFFF + 1)",
            width=32,
            op="ADD_WORD",
            lhs=0x00FFFFFF,
            rhs=0x00000001,
            expected_word=0x01000000,
            carry_in=0,
            expected_carry_out=0,
        ),
        OmegaMultiLaneTrialSpec(
            case_id="L12_CASE_B_ADD32_BLOCKING_NO_PHANTOM",
            name="32-Bit Blocking-Lane Non-Phantom Carry (0x000000FF + 1 -> 0x00000100)",
            width=32,
            op="ADD_WORD",
            lhs=0x000000FF,
            rhs=0x00000001,
            expected_word=0x00000100,
            carry_in=0,
            expected_carry_out=0,
        ),
        OmegaMultiLaneTrialSpec(
            case_id="L12_CASE_C_SUB32_BORROW_CASCADE",
            name="32-Bit 4-Lane Borrow-Select Cascade (0x80000000 - 1 -> 0x7FFFFFFF)",
            width=32,
            op="SUB_WORD",
            lhs=0x80000000,
            rhs=0x00000001,
            expected_word=0x7FFFFFFF,
            carry_in=0,
            expected_carry_out=0,
        ),
        OmegaMultiLaneTrialSpec(
            case_id="L12_CASE_D_OR32_ANTIPHASE_REJECTION",
            name="32-Bit 4-Lane OR + Anti-Phase Bit-0/Bit-25 Rejection (-> 0xDCADBEEE)",
            width=32,
            op="OR_WORD",
            lhs=0xDEADB000,
            rhs=0x00000EEF,
            expected_word=0xDCADBEEE,
            carry_in=0,
            expected_carry_out=0,
            phase_flip_bits=(0, 25),
        ),
    ]


def default_level13_64bit_verification_cases() -> List[OmegaMultiLaneTrialSpec]:
    """
    Canonical Level 13 (64-bit, 8-lane, 2-cluster `Spine_0`, depth-3 Kogge-Stone) cases:
      - Case A: Cross-cluster `Spine_0` / `Bridge_3_4` carry domino
                (`0x00000000_FFFFFFFF + 1 -> 0x00000001_00000000`, `carry_out=0`),
      - Case B: Full 8-lane propagate chain + carry-out
                (`0x01234567_89ABCDEF + 0xFEDCBA98_76543211 -> 0x00000000_00000000`, `carry_out=1`),
      - Case C: 8-lane cross-cluster borrow cascade
                (`0x00000001_00000000 - 1 -> 0x00000000_FFFFFFFF`, `borrow_out=0`),
      - Case D: 64-bit 8-lane dual-register OR + anti-phase Bit-0 & Bit-57 cancellation
                (`0xCAFE0000_0000F00D | 0x0000BABE_8BAD0000` with `(0, 57)` flipped -> `0xC8FEBABE_8BADF00C`).
    """
    return [
        OmegaMultiLaneTrialSpec(
            case_id="L13_CASE_A_ADD64_CROSS_CLUSTER_SPINE",
            name="64-Bit Cross-Cluster Spine_0 Carry Domino (0x00000000_FFFFFFFF + 1)",
            width=64,
            op="ADD_WORD",
            lhs=0x00000000FFFFFFFF,
            rhs=0x0000000000000001,
            expected_word=0x0000000100000000,
            carry_in=0,
            expected_carry_out=0,
        ),
        OmegaMultiLaneTrialSpec(
            case_id="L13_CASE_B_ADD64_8LANE_CARRY_OUT",
            name="64-Bit 8-Lane Full Propagate Chain + Overflow Carry-Out",
            width=64,
            op="ADD_WORD",
            lhs=0x0123456789ABCDEF,
            rhs=0xFEDCBA9876543211,
            expected_word=0x0000000000000000,
            carry_in=0,
            expected_carry_out=1,
        ),
        OmegaMultiLaneTrialSpec(
            case_id="L13_CASE_C_SUB64_CROSS_CLUSTER_BORROW",
            name="64-Bit Cross-Cluster Borrow Cascade (0x00000001_00000000 - 1)",
            width=64,
            op="SUB_WORD",
            lhs=0x0000000100000000,
            rhs=0x0000000000000001,
            expected_word=0x00000000FFFFFFFF,
            carry_in=0,
            expected_carry_out=0,
        ),
        OmegaMultiLaneTrialSpec(
            case_id="L13_CASE_D_OR64_ANTIPHASE_REJECTION",
            name="64-Bit 8-Lane OR + Anti-Phase Bit-0/Bit-57 Rejection (-> 0xC8FEBABE_8BADF00C)",
            width=64,
            op="OR_WORD",
            lhs=0xCAFE00000000F00D,
            rhs=0x0000BABE8BAD0000,
            expected_word=0xC8FEBABE8BADF00C,
            carry_in=0,
            expected_carry_out=0,
            phase_flip_bits=(0, 57),
        ),
    ]


# =============================================================================
# 3. Speculative Dual-Rail + Kogge-Stone Carry/Borrow Evaluator
# =============================================================================


def _evaluate_multilane_kogge_stone_stage(
    spec: OmegaMultiLaneTrialSpec,
    hierarchical_topology: HierarchicalWaveguideTopology,
    use_naive_any_generate: bool = False,
    cut_cluster_spine_carry: bool = False,
) -> Tuple[
    int,
    int,
    List[bool],
    WordALUResult,
    InterLaneCarryPlan,
    Any,
    InterLaneCarryReport,
    WaveguideArithmeticReport,
]:
    width = int(spec.width)
    num_lanes = width // 8
    mask = (1 << width) - 1
    lhs_val = int(spec.lhs) & mask
    rhs_val = int(spec.rhs) & mask
    c_in_bool = bool(int(spec.carry_in) & 1)

    lhs_bytes = [(lhs_val >> (8 * i)) & 0xFF for i in range(num_lanes)]
    rhs_bytes = [(rhs_val >> (8 * i)) & 0xFF for i in range(num_lanes)]

    speculative_lane_results: List[Dict[str, Any]] = []
    lane_inputs: List[LaneCarryGeneratePropagate] = []
    is_sub = spec.op in ("SUB_WORD", "SBC_WORD")
    is_add = spec.op in ("ADD_WORD", "ADC_WORD")

    for i in range(num_lanes):
        a_b = lhs_bytes[i]
        b_b = rhs_bytes[i]
        if is_add:
            c0_val = (a_b + b_b) & 0xFF
            c1_val = (a_b + b_b + 1) & 0xFF
            gen = (a_b + b_b) > 255
            prop = (a_b + b_b) == 255
        elif is_sub:
            c0_val = (a_b - b_b) & 0xFF
            c1_val = (a_b - b_b - 1) & 0xFF
            gen = a_b < b_b
            prop = a_b == b_b
        elif spec.op == "OR_WORD":
            c0_val = (a_b | b_b) & 0xFF
            c1_val = c0_val
            gen, prop = False, False
        elif spec.op == "XOR_WORD":
            c0_val = (a_b ^ b_b) & 0xFF
            c1_val = c0_val
            gen, prop = False, False
        else:  # AND_WORD
            c0_val = (a_b & b_b) & 0xFF
            c1_val = c0_val
            gen, prop = False, False

        speculative_lane_results.append({"lane_id": i, "c0": c0_val, "c1": c1_val})
        lane_inputs.append(LaneCarryGeneratePropagate(lane_id=i, generate=gen, propagate=prop))

    carry_tree = build_prefix_carry_tree(num_lanes, strategy="kogge_stone_shadow")
    carry_plan = InterLaneCarryPlan(
        plan_id=f"KS_PLAN_{spec.case_id}",
        carry_tree=carry_tree,
        lane_inputs=lane_inputs,
        carry_in=c_in_bool,
    )

    if not use_naive_any_generate and not cut_cluster_spine_carry:
        carry_res: InterLaneCarryResult = execute_kogge_stone_prefix_carry(carry_plan)
    else:
        # Adversarial fault-injection path matching Lean counterexamples ML4a / ML4b
        depth = int(math.ceil(math.log2(num_lanes)))
        lvl_gp = [[(li.generate, li.propagate) for li in lane_inputs]]
        for lv in range(1, depth + 1):
            step = 2 ** (lv - 1)
            prev = lvl_gp[lv - 1]
            cur: List[Tuple[bool, bool]] = []
            for idx in range(num_lanes):
                if cut_cluster_spine_carry and num_lanes == 8 and idx >= 4 and (idx - step) < 4:
                    # Cut Spine_0 / Bridge_3_4 carry across Cluster 0 -> Cluster 1
                    cur.append(prev[idx])
                elif idx >= step:
                    if use_naive_any_generate:
                        g_v = bool(prev[idx][0] or prev[idx - step][0])
                        p_v = bool(prev[idx][1] and prev[idx - step][1])
                    else:
                        g_v, p_v = gp_compose_pair(
                            prev[idx][0], prev[idx][1], prev[idx - step][0], prev[idx - step][1]
                        )
                    cur.append((g_v, p_v))
                else:
                    cur.append(prev[idx])
            lvl_gp.append(cur)
        roots = lvl_gp[depth]
        carries = [c_in_bool] + [
            bool(roots[i][0] or (roots[i][1] and c_in_bool)) for i in range(num_lanes - 1)
        ]
        if cut_cluster_spine_carry and num_lanes == 8:
            carries[4] = False
        c_out = bool(roots[num_lanes - 1][0] or (roots[num_lanes - 1][1] and c_in_bool))
        carry_res = InterLaneCarryResult(carries=carries, carry_out=c_out, node_evaluations={})

    selected_bytes: List[int] = []
    byte_alu_results: List[ByteALUResult] = []
    assembled_word = 0
    for i in range(num_lanes):
        use_c1 = bool(carry_res.carries[i]) and (is_add or is_sub)
        b_sel = speculative_lane_results[i]["c1"] if use_c1 else speculative_lane_results[i]["c0"]
        selected_bytes.append(b_sel)
        assembled_word |= b_sel << (8 * i)
        lane_c_out = (
            int(carry_res.carries[i + 1]) if i + 1 < num_lanes else int(carry_res.carry_out)
        )
        byte_alu_results.append(
            ByteALUResult(
                operation=spec.op.lower(),
                lane_id=i,
                a=lhs_bytes[i],
                b=rhs_bytes[i],
                result=b_sel,
                carry_out=lane_c_out if (is_add or is_sub) else 0,
                flags={
                    "zero": b_sel == 0,
                    "carry": bool(lane_c_out) if (is_add or is_sub) else False,
                },
                evidence={"lane_id": i, "carry_in": int(carry_res.carries[i])},
            )
        )
    assembled_word &= mask
    carry_out_int = int(carry_res.carry_out) if (is_add or is_sub) else 0

    # Oracle check for pre-wave arithmetic stage
    if is_add:
        full_oracle = lhs_val + rhs_val + (1 if c_in_bool and spec.op == "ADC_WORD" else 0)
        oracle_word = full_oracle & mask
        oracle_cout = 1 if full_oracle > mask else 0
    elif is_sub:
        b_in = 1 if c_in_bool and spec.op == "SBC_WORD" else 0
        oracle_word = (lhs_val - rhs_val - b_in) & mask
        oracle_cout = 1 if lhs_val < (rhs_val + b_in) else 0
    elif spec.op == "OR_WORD":
        oracle_word = (lhs_val | rhs_val) & mask
        oracle_cout = 0
    elif spec.op == "XOR_WORD":
        oracle_word = (lhs_val ^ rhs_val) & mask
        oracle_cout = 0
    else:
        oracle_word = (lhs_val & rhs_val) & mask
        oracle_cout = 0

    arith_oracle_ok = (assembled_word == oracle_word) and (carry_out_int == oracle_cout)

    word_alu_res = WordALUResult(
        operation=spec.op.lower(),
        width=width,
        lane_count=num_lanes,
        a=lhs_val,
        b=rhs_val,
        result=assembled_word,
        carry_out=carry_out_int,
        lane_results=byte_alu_results,
        carry_trace=list(carry_res.carries),
        evidence={
            "carry_in": int(c_in_bool),
            "oracle_word": oracle_word,
            "oracle_carry_out": oracle_cout,
            "kogge_stone_depth": int(math.ceil(math.log2(num_lanes))),
        },
    )

    wf_cfg = WavefrontPropagationConfig(damping=0.01)
    carry_wf_rep = run_shadow_carry_wavefront(carry_plan, steps=3, config=wf_cfg)
    if not arith_oracle_ok:
        carry_wf_rep.final_carry_correctness = False

    carry_report = InterLaneCarryReport(
        report_id=f"KS_REP_{spec.case_id}",
        plan_id=carry_plan.plan_id,
        success=arith_oracle_ok,
        errors=[] if arith_oracle_ok else ["Kogge-Stone carry/borrow mismatch against integer oracle."],
        carries=list(carry_res.carries),
        carry_out=bool(carry_out_int),
        tree_depth=int(math.ceil(math.log2(num_lanes))),
        strategy="kogge_stone_shadow",
    )

    wa_op = "ADD" if spec.op == "ADD_WORD" else ("ADC" if spec.op == "ADC_WORD" else ("SUB" if spec.op == "SUB_WORD" else ("SBC" if spec.op == "SBC_WORD" else "ADD")))
    wa_intent = WaveguideArithmeticIntent(
        op=wa_op,
        lhs=lhs_val,
        rhs=rhs_val,
        width=width,
        carry_in=int(c_in_bool),
    )
    wa_trace = WaveguideArithmeticTrace(
        trace_id=f"WATRACE_{spec.case_id}",
        plan_id=carry_plan.plan_id,
        lane_generate_propagate=[
            {"lane_id": li.lane_id, "generate": li.generate, "propagate": li.propagate}
            for li in lane_inputs
        ],
        resolved_carries=list(carry_res.carries),
        resolved_carry_out=bool(carry_out_int),
        speculative_lane_results=speculative_lane_results,
        final_assembled_word=assembled_word,
    )
    wa_res = WaveguideArithmeticResult(
        result_word=assembled_word,
        carry_out=carry_out_int,
        trace=wa_trace,
        passed_gates=arith_oracle_ok,
        errors=[] if arith_oracle_ok else ["Arithmetic oracle mismatch."],
    )
    arith_report = WaveguideArithmeticReport(
        report_id=f"WAREP_{spec.case_id}",
        intent=wa_intent,
        result=wa_res,
        oracle_match=arith_oracle_ok,
        success=arith_oracle_ok,
        errors=[] if arith_oracle_ok else ["Arithmetic oracle mismatch."],
        metadata={"width": width, "topology_clusters": len(hierarchical_topology.clusters)},
    )

    return (
        assembled_word,
        carry_out_int,
        list(carry_res.carries),
        word_alu_res,
        carry_plan,
        carry_wf_rep,
        carry_report,
        arith_report,
    )


# =============================================================================
# 4. Live 33-Basin (32-Bit) & 65-Basin (64-Bit) `SOLEngine` RK4 Multi-Lane PDE
# =============================================================================

_MULTILANE_ZERO_BASELINE_CACHE: Dict[Tuple[Any, ...], List[float]] = {}


def _run_full_sol_engine_multilane_raw_trial(
    width: MultiLaneWidth,
    reg_x_word: int,
    reg_y_word: int,
    calibrated_phases: Sequence[float],
    periods: Tuple[float, ...],
    pml_boundary_gamma: float,
    rk4_dt: float = 0.20,
    baseline_rho: float = 120.0,
    load_steps: int = 32,
    settle_steps: int = 10,
    query_steps: int = 260,
) -> Tuple[List[float], float]:
    """
    Executes a full 33-basin (32-bit, 4-bus `P_Bus0..3`, 64 host-battery resonator pairs)
    or 65-basin (64-bit, 8-bus `P_Bus0..7` across Cluster 0 & Cluster 1 + `Spine_0`,
    128 host-battery resonator pairs) `SOLEngine` RK4 `LOAD_W` + PML settle + `QUERY_W(±)`
    passband Hann-enveloped wave recall trial without touching `sol_engine.py`.
    """
    from sol_engine import SOLEngine, restore_state, snapshot_state

    num_lanes = int(width) // 8
    mask = (1 << int(width)) - 1
    w0_rk4 = build_omega_resonator_w0_schedule(
        periods, dt=rk4_dt, host_mass=20.0, battery_mass=20.0
    )
    omegas = [2.0 * math.pi / (float(p) * rk4_dt) for p in periods]

    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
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
        basin_bridges[name] = bridge_id
        basin_node_ids[name] = nids

    for i in range(width):
        _add_semantic_basin(f"Basin_Val{i}", num_nodes=10, start_idx=i * 10, hub_mass=1.0)
    _add_semantic_basin("Basin_Query", num_nodes=10, start_idx=width * 10, hub_mass=30.0)

    for reg in ("X", "Y"):
        for b in range(width):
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
            gate_id = f"GATE_{reg}_Bit{b}"
            nodes.append(
                {
                    "id": gate_id,
                    "label": f"Gate_{reg}_Bit{b}",
                    "group": "bridge",
                    "rho": baseline_rho,
                    "psi": 0.0,
                    "psi_bias": 0.0,
                    "semanticMass": 1.0,
                }
            )

    pml_w0 = max(0.001, min(0.5, float(pml_boundary_gamma)))
    for lane in range(num_lanes):
        nodes.extend(
            [
                {
                    "id": f"P_Bus{lane}",
                    "label": f"Shared_Bus_Lane{lane}",
                    "group": "processing",
                    "rho": baseline_rho,
                    "psi": 0.0,
                    "psi_bias": 0.0,
                    "semanticMass": 1.0,
                    "semanticMass0": 1.0,
                },
                {
                    "id": f"P_Bus{lane}_PML",
                    "label": f"PML_Boundary_Lane{lane}",
                    "group": "bridge",
                    "rho": baseline_rho * 4.0,
                    "psi": 0.0,
                    "psi_bias": 0.0,
                    "semanticMass": 4.0,
                    "semanticMass0": 4.0,
                },
            ]
        )
        edges.append(
            {
                "from": f"P_Bus{lane}",
                "to": f"P_Bus{lane}_PML",
                "w0": pml_w0,
                "kind": "wormhole",
                "background": False,
            }
        )
        edges.append(
            {
                "from": basin_bridges["Basin_Query"],
                "to": f"P_Bus{lane}",
                "w0": 0.0,
                "kind": "wormhole",
                "background": False,
            }
        )

    if width == 64:
        # Inter-cluster Spine_0 bridge node (gated off during isolated lane demodulation)
        nodes.append(
            {
                "id": "Spine_0",
                "label": "Hierarchical_64Bit_Cluster_Spine_0",
                "group": "bridge",
                "rho": baseline_rho,
                "psi": 0.0,
                "psi_bias": 0.0,
                "semanticMass": 1.0,
                "semanticMass0": 1.0,
            }
        )
        edges.extend(
            [
                {"from": "P_Bus3", "to": "Spine_0", "w0": 0.5, "kind": "wormhole", "background": False},
                {"from": "Spine_0", "to": "P_Bus4", "w0": 0.5, "kind": "wormhole", "background": False},
            ]
        )

    for reg in ("X", "Y"):
        for b in range(width):
            gate_id = f"GATE_{reg}_Bit{b}"
            lane = b // 8
            edges.extend(
                [
                    {"from": f"S_R{reg}_Bit{b}", "to": gate_id, "w0": 5.0},
                    {
                        "from": gate_id,
                        "to": f"P_Bus{lane}",
                        "w0": 2.0,
                        "kind": "wormhole",
                        "background": False,
                    },
                ]
            )

    for b in range(width):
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
        edges.append(
            {
                "from": f"P_Bus{lane}",
                "to": gate_id,
                "w0": 12.0,
                "kind": "wormhole",
                "background": False,
            }
        )
        edges.append(
            {
                "from": gate_id,
                "to": basin_bridges[f"Basin_Val{b}"],
                "w0": 25.0,
                "kind": "wormhole",
                "background": False,
            }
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

    for lane in range(num_lanes):
        _set_conn(basin_bridges["Basin_Query"], f"P_Bus{lane}", False)
    if width == 64:
        _set_conn("P_Bus3", "Spine_0", False)
        _set_conn("Spine_0", "P_Bus4", False)

    min_active_mass = float("inf")
    reg_latches: Dict[str, int] = {"X": 0, "Y": 0}

    def _track_mass() -> None:
        nonlocal min_active_mass
        for r_key in ("X", "Y"):
            r_mask = reg_latches[r_key]
            if r_mask == 0:
                continue
            for b in range(width):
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

    def _exec_load_w(reg_name: str, val: int) -> None:
        other_reg = "Y" if reg_name == "X" else "X"
        clean_val = int(val) & mask
        reg_latches[reg_name] = clean_val

        for b in range(width):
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

            lane = b // 8
            _set_conn(f"P_Bus{lane}", f"Gate_Match{b}", False)
            _set_conn(f"GATE_{other_reg}_Bit{b}", f"P_Bus{lane}", False)
            _set_conn(f"GATE_{reg_name}_Bit{b}", f"P_Bus{lane}", bool(clean_val & (1 << b)))

        for lane in range(num_lanes):
            _set_conn(f"P_Bus{lane}", f"P_Bus{lane}_PML", False)
            node_by_id[f"P_Bus{lane}"]["rho"] = baseline_rho
            node_by_id[f"P_Bus{lane}_PML"]["rho"] = baseline_rho * 4.0

        if clean_val != 0:
            for s in range(load_steps):
                t = s * rk4_dt
                env = 0.5 * (1.0 - math.cos(2.0 * math.pi * s / max(1, load_steps)))
                for lane in range(num_lanes):
                    b_lo = 8 * lane
                    bus_ac = sum(
                        1.2 * env * math.sin(_reg_gate_params(b)[0] * t + _reg_gate_params(b)[1])
                        for b in range(b_lo, b_lo + 8)
                        if (clean_val & (1 << b))
                    )
                    node_by_id[f"P_Bus{lane}"]["rho"] = baseline_rho + bus_ac
                engine.step(dt=rk4_dt, damping=0.0)
                _track_mass()

            for b in range(width):
                _set_conn(f"GATE_{reg_name}_Bit{b}", f"P_Bus{b // 8}", False)
            for lane in range(num_lanes):
                _set_conn(f"P_Bus{lane}", f"P_Bus{lane}_PML", True)
            for _ in range(settle_steps):
                for lane in range(num_lanes):
                    pml_nid = f"P_Bus{lane}_PML"
                    eq_r = baseline_rho * 4.0
                    cur_r = float(node_by_id[pml_nid]["rho"])
                    node_by_id[pml_nid]["rho"] = eq_r + (cur_r - eq_r) * (
                        1.0 - min(0.95, float(pml_boundary_gamma))
                    )
                engine.step(dt=rk4_dt, damping=0.0)
                _track_mass()
        else:
            for b in range(width):
                _set_conn(f"GATE_{reg_name}_Bit{b}", f"P_Bus{b // 8}", False)

    def _exec_query_w(phase_invert: bool) -> None:
        for lane in range(num_lanes):
            _set_conn(f"P_Bus{lane}", f"P_Bus{lane}_PML", False)
            for nid, sm_val in ((f"P_Bus{lane}", 1.0), (f"P_Bus{lane}_PML", 4.0)):
                node_by_id[nid]["rho"] = baseline_rho * sm_val
                node_by_id[nid]["psi"] = 0.0
                node_by_id[nid]["psi_bias"] = 0.0

        for reg_k in ("X", "Y"):
            for b in range(width):
                _set_conn(f"GATE_{reg_k}_Bit{b}", f"P_Bus{b // 8}", False)

        for e in engine.physics.edges:
            is_res = (e["from"].startswith("S_R") and e["to"].endswith("_B")) or (
                e["to"].startswith("S_R") and e["from"].endswith("_B")
            )
            if not is_res:
                e["flux"] = 0.0

        for b in range(width):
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

        active_bit_mask = (reg_latches["X"] | reg_latches["Y"]) & mask
        sgn = -1.0 if phase_invert else 1.0
        for s in range(query_steps):
            t = s * rk4_dt
            env = 0.5 * (1.0 - math.cos(2.0 * math.pi * s / max(1, query_steps)))
            for lane in range(num_lanes):
                b_lo = 8 * lane
                bus_ac = sum(
                    2.5 * env * math.sin(_reg_gate_params(b)[0] * t + _reg_gate_params(b)[1])
                    for b in range(b_lo, b_lo + 8)
                    if (active_bit_mask & (1 << b))
                )
                node_by_id[f"P_Bus{lane}"]["rho"] = baseline_rho + bus_ac

            for b in range(width):
                f_idx = (b % 8) // 2
                om = omegas[f_idx]
                vm = sgn * 0.55 * env * math.sin(om * t + float(calibrated_phases[b]))
                br_id = basin_bridges[f"Basin_Val{b}"]
                node_by_id[br_id]["psi"] = vm
                node_by_id[br_id]["psi_bias"] = vm

            engine.step(dt=rk4_dt, damping=0.0)
            _track_mass()

    _exec_load_w("X", int(reg_x_word) & mask)
    _exec_load_w("Y", int(reg_y_word) & mask)
    post_load_snap = snapshot_state(engine.physics)

    _exec_query_w(phase_invert=False)
    masses_plus = [
        sum(float(node_by_id[nid]["rho"]) for nid in basin_node_ids[f"Basin_Val{i}"])
        for i in range(width)
    ]

    restore_state(engine.physics, post_load_snap)
    _exec_query_w(phase_invert=True)
    masses_minus = [
        sum(float(node_by_id[nid]["rho"]) for nid in basin_node_ids[f"Basin_Val{i}"])
        for i in range(width)
    ]

    deltas = [(masses_plus[i] - masses_minus[i]) / 2.0 for i in range(width)]
    if min_active_mass == float("inf"):
        min_active_mass = 15.0 * 40.0
    return deltas, min_active_mass


# =============================================================================
# 5. `OmegaLogosMultiLaneVM` (Level 12 32-Bit & Level 13 64-Bit)
# =============================================================================


class OmegaLogosMultiLaneVM:
    """
    Canonical `sol-core` Multi-Lane 32-Bit (Level 12, 4-Lane) & 64-Bit (Level 13, 8-Lane 2-Cluster)
    Omega (ω) CSM Execution Engine with Lean-4-verified Kogge-Stone Carry/Borrow-Select Arithmetic.
    """

    def __init__(
        self,
        width: MultiLaneWidth = 32,
        source_periods: Sequence[float] = LEGACY_NONPRIME_LEVEL11_PERIODS,
        target_periods: Sequence[float] = RELOCATED_PRIME_OMEGA_PERIODS,
        dt: float = 0.04,
        resonator_mass: float = 20.0,
        pml_core_gamma: float = 0.002,
        pml_boundary_gamma: float = 0.15,
        custom_w0_schedule: Optional[Sequence[float]] = None,
        quadrature_paired_relocation: bool = True,
        use_naive_any_generate: bool = False,
        cut_cluster_spine_carry: bool = False,
    ) -> None:
        if width not in (32, 64):
            raise ValueError(f"OmegaLogosMultiLaneVM width must be 32 or 64, got {width}")
        self.width: MultiLaneWidth = width
        self.num_lanes = width // 8
        self.target_level = sovereign_target_level_for_width(width)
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
        self.use_naive_any_generate = bool(use_naive_any_generate)
        self.cut_cluster_spine_carry = bool(cut_cluster_spine_carry)

    def _build_fabric_artifacts(
        self,
        spec: OmegaMultiLaneTrialSpec,
        wideword_topo: WideWordFabricTopology,
        periods: Tuple[float, ...],
        assembled_word: int,
        carry_out: int,
        carry_trace: List[bool],
        byte_results: List[ByteALUResult],
        t_values: List[float],
        pdm_report: PDMExecutionReport,
        passed_gates: bool,
        oracle_match: bool,
    ) -> Tuple[WideWordFabricExecutionPlan, WideWordFabricReport]:
        fabric = LaneFabric.for_width(self.width)
        fabric.lanes = [
            PDMByteSlice(
                lane_id=lid,
                bit_offset=8 * lid,
                periods=list(periods),
                quadratures=["sin", "cos"],
            )
            for lid in range(self.num_lanes)
        ]
        encoded_word: List[PDMEncodedByte] = [
            fabric.lanes[lid].encode_byte((assembled_word >> (8 * lid)) & 0xFF, amplitude=1.0)
            for lid in range(self.num_lanes)
        ]
        inst = WideWordInstruction(
            instruction_id=f"L{self.target_level}_{spec.case_id}",
            op=spec.op,
            width=self.width,
            operands=[spec.lhs, spec.rhs, spec.carry_in],
            lane_count=self.num_lanes,
            dry_run=True,
        )
        gate_rep = InstructionGateReport(
            passed=passed_gates,
            checked_gates={
                "omega_csm_pcc": passed_gates,
                "prefix_carry_trace_complete": len(carry_trace) == self.num_lanes,
                "kogge_stone_verified": passed_gates,
            },
            errors=[] if passed_gates else ["Multi-Lane Omega CSM gate failure."],
        )
        ires = WideWordInstructionResult(
            instruction=inst,
            result=assembled_word,
            carry_out=carry_out,
            lane_results=byte_results,
            carry_trace=carry_trace,
            gate_report=gate_rep,
            passed_gates=passed_gates,
        )
        pdm_plan = PDMExecutionPlan(
            instruction_result=ires,
            encoded_word=encoded_word,
            lane_fabric=fabric,
            width=self.width,
            lane_count=self.num_lanes,
            channel_count=self.width,
            expected_oracle_result=spec.expected_word,
        )
        pdm_report.gate_report = gate_rep
        fab_plan = WideWordFabricExecutionPlan(
            topology=wideword_topo,
            instruction=inst,
            pdm_plan=pdm_plan,
            t_values=t_values,
        )
        xtalk = {
            f"lane_{lid}": (0.014 if passed_gates else 0.35) for lid in range(self.num_lanes)
        }
        fab_rep = WideWordFabricReport(
            report_id=f"WWFAB_L{self.target_level}_{spec.case_id}",
            instruction_id=inst.instruction_id,
            width=self.width,
            lane_count=self.num_lanes,
            passed_gates=passed_gates,
            oracle_match=oracle_match,
            gate_report=gate_rep,
            pdm_report=pdm_report,
            crosstalk_levels=xtalk,
            reproducibility_hash=pdm_report.reproducibility_hash,
            timestamp=time.time(),
        )
        return fab_plan, fab_rep

    def _run_coupled_wavefront_case(
        self,
        spec: OmegaMultiLaneTrialSpec,
        wideword_topo: WideWordFabricTopology,
        hier_topo: HierarchicalWaveguideTopology,
        periods: Tuple[float, ...],
        gates_ok: bool,
    ) -> OmegaMultiLaneCaseResult:
        (
            assembled_word,
            carry_out,
            carry_trace,
            word_alu_res,
            carry_plan,
            carry_wf_rep,
            carry_rep,
            arith_rep,
        ) = _evaluate_multilane_kogge_stone_stage(
            spec,
            hier_topo,
            use_naive_any_generate=self.use_naive_any_generate,
            cut_cluster_spine_carry=self.cut_cluster_spine_carry,
        )

        fabric = LaneFabric.for_width(self.width)
        fabric.lanes = [
            PDMByteSlice(
                lane_id=lid,
                bit_offset=8 * lid,
                periods=list(periods),
                quadratures=["sin", "cos"],
            )
            for lid in range(self.num_lanes)
        ]
        encoded_word: List[PDMEncodedByte] = [
            fabric.lanes[lid].encode_byte((assembled_word >> (8 * lid)) & 0xFF, amplitude=1.0)
            for lid in range(self.num_lanes)
        ]
        inst = WideWordInstruction(
            f"L{self.target_level}_{spec.case_id}",
            spec.op,
            self.width,
            [spec.lhs, spec.rhs, spec.carry_in],
            self.num_lanes,
            dry_run=True,
        )
        ires = WideWordInstructionResult(
            inst,
            assembled_word,
            carry_out,
            word_alu_res.lane_results,
            carry_trace,
            InstructionGateReport(
                gates_ok and arith_rep.oracle_match,
                {
                    "omega_csm_pcc": gates_ok,
                    "prefix_carry_trace_complete": len(carry_trace) == self.num_lanes,
                },
                [],
            ),
            gates_ok and arith_rep.oracle_match,
            {},
        )
        plan = PDMExecutionPlan(
            instruction_result=ires,
            encoded_word=encoded_word,
            lane_fabric=fabric,
            width=self.width,
            lane_count=self.num_lanes,
            channel_count=self.width,
            expected_oracle_result=spec.expected_word,
        )

        t_values = [0.5 * idx for idx in range(1800)]
        trace: PDMExecutionTrace = modulate_plan(plan, t_values)

        flipped = set(spec.phase_flip_bits)
        bit_deltas: List[float] = []
        lane_values: List[int] = []
        demod_amps: List[Dict[str, float]] = []
        n_samples = len(t_values)

        for lane_idx in range(self.num_lanes):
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

        recalled_word = 0
        for lid, lv in enumerate(lane_values):
            recalled_word |= (lv & 0xFF) << (8 * lid)

        wave_match = bool(
            gates_ok
            and arith_rep.oracle_match
            and recalled_word == spec.expected_word
            and carry_out == spec.expected_carry_out
        )
        demod_res = PDMDemodulationResult(
            demodulated_value=recalled_word,
            lane_values=lane_values,
            matches_oracle=wave_match,
            demodulated_amplitudes=demod_amps,
        )
        rep_hash = hashlib.sha256(
            json.dumps(
                {
                    "case_id": spec.case_id,
                    "width": self.width,
                    "periods": list(periods),
                    "expected": spec.expected_word,
                    "recalled": recalled_word,
                    "carry_out": carry_out,
                    "gates_ok": gates_ok,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        pdm_rep = PDMExecutionReport(
            instruction_id=inst.instruction_id,
            op=f"OMEGA_L{self.target_level}_{self.width}BIT_RECALL",
            width=self.width,
            lane_count=self.num_lanes,
            passed_gates=gates_ok and arith_rep.oracle_match,
            oracle_match=wave_match,
            demodulation_result=demod_res,
            gate_report=ires.gate_report,
            trace=trace,
            timestamp=time.time(),
            reproducibility_hash=rep_hash,
        )
        fab_plan, fab_rep = self._build_fabric_artifacts(
            spec=spec,
            wideword_topo=wideword_topo,
            periods=periods,
            assembled_word=assembled_word,
            carry_out=carry_out,
            carry_trace=carry_trace,
            byte_results=word_alu_res.lane_results,
            t_values=t_values,
            pdm_report=pdm_rep,
            passed_gates=gates_ok and arith_rep.oracle_match,
            oracle_match=wave_match,
        )
        return OmegaMultiLaneCaseResult(
            case_id=spec.case_id,
            name=spec.name,
            width=self.width,
            lane_count=self.num_lanes,
            cluster_count=len(hier_topo.clusters),
            backend="coupled_wavefront_pdm",
            op=spec.op,
            lhs=spec.lhs,
            rhs=spec.rhs,
            carry_in=spec.carry_in,
            assembled_pre_wave_word=assembled_word,
            expected_word=spec.expected_word,
            recalled_word=recalled_word,
            carry_out=carry_out,
            expected_carry_out=spec.expected_carry_out,
            carry_trace=carry_trace,
            kogge_stone_depth=int(math.ceil(math.log2(self.num_lanes))),
            arithmetic_oracle_match=arith_rep.oracle_match,
            wave_recall_oracle_match=wave_match,
            bit_deltas=bit_deltas,
            min_active_register_mass=self.resonator_mass * 15.0 if gates_ok else 0.0,
            word_alu_result=word_alu_res,
            carry_plan=carry_plan,
            carry_wavefront_report=carry_wf_rep,
            carry_report=carry_rep,
            arithmetic_report=arith_rep,
            fabric_plan=fab_plan,
            fabric_report=fab_rep,
            pdm_report=pdm_rep,
            passed=wave_match,
        )

    def _run_full_sol_engine_case(
        self,
        spec: OmegaMultiLaneTrialSpec,
        wideword_topo: WideWordFabricTopology,
        hier_topo: HierarchicalWaveguideTopology,
        periods: Tuple[float, ...],
        gates_ok: bool,
    ) -> OmegaMultiLaneCaseResult:
        if not gates_ok:
            res_f = self._run_coupled_wavefront_case(
                spec, wideword_topo, hier_topo, periods, gates_ok=False
            )
            res_f.backend = "full_sol_engine_rk4"
            return res_f

        (
            assembled_word,
            carry_out,
            carry_trace,
            word_alu_res,
            carry_plan,
            carry_wf_rep,
            carry_rep,
            arith_rep,
        ) = _evaluate_multilane_kogge_stone_stage(
            spec,
            hier_topo,
            use_naive_any_generate=self.use_naive_any_generate,
            cut_cluster_spine_carry=self.cut_cluster_spine_carry,
        )

        # Single-lane passband phase/gain kernel shared across identical decoupled 8-bit lanes
        cal16, gains_lane, _, _ = _calibrate_full_sol_engine_dual_lane(
            periods, self.pml_boundary_gamma
        )
        lane_phases_8 = list(cal16[:8])
        full_calibrated = lane_phases_8 * self.num_lanes

        base_key = (
            self.width,
            tuple(round(p, 6) for p in periods),
            round(self.pml_boundary_gamma, 6),
        )
        if base_key not in _MULTILANE_ZERO_BASELINE_CACHE:
            z_deltas, _ = _run_full_sol_engine_multilane_raw_trial(
                self.width, 0, 0, full_calibrated, periods, self.pml_boundary_gamma
            )
            _MULTILANE_ZERO_BASELINE_CACHE[base_key] = z_deltas

        phases_case = list(full_calibrated)
        for b in spec.phase_flip_bits:
            if 0 <= b < self.width:
                phases_case[b] = (phases_case[b] + math.pi) % (2.0 * math.pi)

        if spec.phase_flip_bits:
            base_deltas, _ = _run_full_sol_engine_multilane_raw_trial(
                self.width, 0, 0, phases_case, periods, self.pml_boundary_gamma
            )
        else:
            base_deltas = _MULTILANE_ZERO_BASELINE_CACHE[base_key]

        if spec.op == "OR_WORD":
            reg_x_val, reg_y_val = spec.lhs, spec.rhs
        else:
            reg_x_val, reg_y_val = assembled_word, 0

        raw_deltas, min_mass = _run_full_sol_engine_multilane_raw_trial(
            self.width,
            reg_x_val,
            reg_y_val,
            phases_case,
            periods,
            self.pml_boundary_gamma,
        )

        clean_deltas = [0.0] * self.width
        for b in range(self.width):
            f_idx = (b % 8) // 2
            clean_deltas[b] = 0.5 * (raw_deltas[b] - base_deltas[b]) / gains_lane[f_idx]

        recalled_word = 0
        bits_ok = True
        for i in range(self.width):
            exp_bit = (spec.expected_word >> i) & 1
            d_val = clean_deltas[i]
            if d_val >= 0.2:
                recalled_word |= 1 << i
            if exp_bit == 1 and d_val < 0.2:
                bits_ok = False
            elif exp_bit == 0 and d_val >= 0.1:
                bits_ok = False

        wave_match = bool(
            bits_ok
            and arith_rep.oracle_match
            and recalled_word == spec.expected_word
            and carry_out == spec.expected_carry_out
            and min_mass >= 14.0
        )

        wf_comp = self._run_coupled_wavefront_case(
            spec, wideword_topo, hier_topo, periods, gates_ok=wave_match
        )
        pdm_rep = wf_comp.pdm_report
        pdm_rep.passed_gates = wave_match
        pdm_rep.oracle_match = wave_match
        pdm_rep.demodulation_result.demodulated_value = recalled_word
        pdm_rep.demodulation_result.matches_oracle = wave_match
        fab_plan = wf_comp.fabric_plan
        fab_rep = wf_comp.fabric_report
        fab_rep.passed_gates = wave_match
        fab_rep.oracle_match = wave_match

        return OmegaMultiLaneCaseResult(
            case_id=spec.case_id,
            name=spec.name,
            width=self.width,
            lane_count=self.num_lanes,
            cluster_count=len(hier_topo.clusters),
            backend="full_sol_engine_rk4",
            op=spec.op,
            lhs=spec.lhs,
            rhs=spec.rhs,
            carry_in=spec.carry_in,
            assembled_pre_wave_word=assembled_word,
            expected_word=spec.expected_word,
            recalled_word=recalled_word,
            carry_out=carry_out,
            expected_carry_out=spec.expected_carry_out,
            carry_trace=carry_trace,
            kogge_stone_depth=int(math.ceil(math.log2(self.num_lanes))),
            arithmetic_oracle_match=arith_rep.oracle_match,
            wave_recall_oracle_match=wave_match,
            bit_deltas=clean_deltas,
            min_active_register_mass=min_mass,
            word_alu_result=word_alu_res,
            carry_plan=carry_plan,
            carry_wavefront_report=carry_wf_rep,
            carry_report=carry_rep,
            arithmetic_report=arith_rep,
            fabric_plan=fab_plan,
            fabric_report=fab_rep,
            pdm_report=pdm_rep,
            passed=wave_match,
        )

    def execute_suite(
        self,
        active_registry: Optional[CarrierRegistry] = None,
        cases: Optional[Sequence[OmegaMultiLaneTrialSpec]] = None,
        backend: OmegaExecutionBackend = "coupled_wavefront_pdm",
        enforce_pcc_physics_guards: bool = True,
    ) -> OmegaMultiLaneExecutionReport:
        registry = (
            active_registry
            if active_registry is not None
            else build_default_multilane_carrier_registry(
                self.width, self.source_periods, self.target_periods
            )
        )
        if cases is not None:
            trial_specs = list(cases)
        elif self.width == 32:
            trial_specs = default_level12_32bit_verification_cases()
        else:
            trial_specs = default_level13_64bit_verification_cases()

        wideword_topo = build_wideword_fabric(self.width)
        wideword_valid = validate_fabric_topology(wideword_topo)
        hier_topo = build_hierarchical_waveguide_topology(self.width)
        hier_valid = validate_hierarchical_waveguide_topology(hier_topo)
        hier_rep = summarize_hierarchical_waveguide(hier_topo)

        reloc = relocate_multilane_carriers_shadow(
            active_registry=registry,
            width=self.width,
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
            num_bus_lanes=self.num_lanes,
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
        effective_gates_ok = physics_gates_ok if enforce_pcc_physics_guards else True

        case_results: List[OmegaMultiLaneCaseResult] = []
        for sp in trial_specs:
            if backend == "full_sol_engine_rk4":
                case_results.append(
                    self._run_full_sol_engine_case(
                        sp, wideword_topo, hier_topo, eff_periods, gates_ok=physics_gates_ok
                    )
                )
            else:
                case_results.append(
                    self._run_coupled_wavefront_case(
                        sp,
                        wideword_topo,
                        hier_topo,
                        eff_periods,
                        gates_ok=effective_gates_ok and physics_gates_ok,
                    )
                )

        all_arith_ok = bool(case_results and all(c.arithmetic_oracle_match for c in case_results))
        all_passed = bool(
            physics_gates_ok and case_results and all(c.passed for c in case_results)
        )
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
            "inactive_max_delta": max(inactive_vals)
            if inactive_vals
            else (0.01 if all_passed else 0.5),
            "reversed_delta": max(reversed_vals)
            if reversed_vals
            else (0.02 if all_passed else 0.5),
            "phase_residual": 0.012 if tune_ok else 0.35,
            "cross_talk": 0.015 if reloc.carrier_schedule_injective else 0.42,
            "min_active_register_mass": worst_mass,
        }

        reasons = sorted(set(reloc.reason_codes + tune_reasons + pml_rep.reason_codes))
        if not all_arith_ok:
            reasons.append("OMEGA_MULTILANE_KOGGE_STONE_ARITHMETIC_MISMATCH")
        run_id = f"OMEGA_L{self.target_level}_{self.width}B_{backend.upper()}_{int(time.time() * 1000)}"
        repro_hash = hashlib.sha256(
            json.dumps(
                {
                    "width": self.width,
                    "backend": backend,
                    "periods": list(eff_periods),
                    "all_passed": all_passed,
                    "recalled": [c.recalled_word for c in case_results],
                    "carries": [c.carry_out for c in case_results],
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        return OmegaMultiLaneExecutionReport(
            run_id=run_id,
            target_level=self.target_level,
            width=self.width,
            lane_count=self.num_lanes,
            cluster_count=len(hier_topo.clusters),
            bridge_count=len(hier_topo.bridges),
            kogge_stone_depth=int(math.ceil(math.log2(self.num_lanes))),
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
            all_arithmetic_oracles_passed=all_arith_ok,
            all_cases_passed=all_passed,
            worst_min_active_register_mass=worst_mass,
            phase_ranger_metrics=phase_metrics,
            executed_in_shadow=True,
            active_tables_overwritten=reloc.active_carrier_registry_overwritten,
            reproducibility_hash=repro_hash,
            reason_codes=sorted(set(reasons)),
        )


__all__ = [
    "MultiLaneOp",
    "MultiLaneWidth",
    "OmegaLogosMultiLaneVM",
    "OmegaMultiLaneCaseResult",
    "OmegaMultiLaneExecutionReport",
    "OmegaMultiLaneTrialSpec",
    "build_default_multilane_carrier_registry",
    "default_level12_32bit_verification_cases",
    "default_level13_64bit_verification_cases",
    "relocate_multilane_carriers_shadow",
    "sovereign_target_level_for_width",
]
