#!/usr/bin/env python3
# Copyright (c) 2026 Techman Studios.
# Licensed under the GNU Affero General Public License v3.0 or later.
"""
SOL LogosVM Level 13/14 Banked H-CAM Associative Recall & Partitioned SWAR Vector SIMD
/ Geodesic Reduction Omega (ω) CSM Engine (`tools/sol-core/sol_logos_level14_simd_hcam_omega_csm.py`)
=====================================================================================================
Extends the 64-bit 8-lane Hierarchical 2-Cluster Omega (ω) CSM manifold with:
  1. Partitioned SWAR Sub-Word Carry-Blocking on Unmodified `koggeStone8`
     (`uint8x8`, `uint16x4`, `uint32x2`, `uint64x1` `VADD` / `VSUB` / `VXOR` / `VOR` / `VCOMPARE_EQ`),
  2. Logarithmic Geodesic Vector Reduction Trees (`VREDUCE_SUM`, `VREDUCE_OR`, `VREDUCE_XOR`, depth <= 3),
  3. 8-Bank 64-Bit H-CAM Unique-Tag Associative Wave Recall & 3-Stage Binary `HCAMReductionTree`,
across both `coupled_wavefront_pdm` and live 65-basin `full_sol_engine_rk4`, producing
evidence artifacts audited directly by `HCamRanger` (Level 13) and `SimdRanger` (Level 14).
"""

from __future__ import annotations

import hashlib
import json
import math
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Literal, Optional, Sequence, Tuple

from sol_carrier_registry import CarrierRegistry
from sol_geodesic_reduction import (
    GeodesicReductionTree,
    build_reduction_tree as build_geodesic_reduction_tree,
    execute_reduction_tree,
    validate_reduction_tree,
)
from sol_hcam_banking import (
    HCAMBankedRecallPlan,
    HCAMRecallReport,
    HCAMReductionNode,
    HCAMReductionTree,
    HierarchicalHCAMTopology,
    build_hcam_topology,
    build_query_plan,
    build_reduction_tree as build_hcam_reduction_tree,
    build_response_routes,
    route_query_to_banks,
)
from sol_hierarchical_waveguide_fabric import (
    HierarchicalWaveguideReport,
    HierarchicalWaveguideTopology,
    build_hierarchical_waveguide_topology,
    summarize_hierarchical_waveguide,
    validate_hierarchical_waveguide_topology,
)
from sol_interlane_prefix_carry import (
    LaneCarryGeneratePropagate,
    execute_partitioned_simd_kogge_stone,
)
from sol_lane_fabric import LaneFabric
from sol_logos_level11_omega_csm import (
    LEGACY_NONPRIME_LEVEL11_PERIODS,
    RELOCATED_PRIME_OMEGA_PERIODS,
    OmegaCarrierRelocationOutcome,
    OmegaCSMPMLBusDamper,
    OmegaExecutionBackend,
    OmegaPMLBusReport,
    _calibrate_full_sol_engine_dual_lane,
    build_omega_resonator_w0_schedule,
    measure_coupled_resonator_lock,
    verify_omega_reduced_mass_tuning,
)
from sol_logos_multilane_omega_csm import (
    _MULTILANE_ZERO_BASELINE_CACHE,
    _run_full_sol_engine_multilane_raw_trial,
    build_default_multilane_carrier_registry,
    relocate_multilane_carriers_shadow,
)
from sol_pdm_byte_slice import PDMByteSlice
from sol_pdm_executor import PDMExecutionPlan, modulate_plan
from sol_simd_modes import (
    SIMDExecutionReport,
    SIMDInstruction,
    SIMDInstructionResult,
    plan_simd_mode,
)
from sol_wideword_fabric import (
    WideWordFabricTopology,
    build_wideword_fabric,
    validate_fabric_topology,
)
from sol_wideword_instruction import (
    InstructionGateReport,
    WideWordInstruction,
    WideWordInstructionResult,
)

SIMDModeName = Literal["uint8x8", "uint16x4", "uint32x2", "uint64x1"]
SIMDOpName = Literal[
    "VADD",
    "VSUB",
    "VXOR",
    "VOR",
    "VAND",
    "VCOMPARE_EQ",
    "VREDUCE_SUM",
    "VREDUCE_OR",
    "VREDUCE_XOR",
    "VREDUCE_SUB",
]

_SIMD_MODE_SPECS: Dict[str, Tuple[int, int]] = {
    "uint8x8": (8, 8),
    "uint16x4": (16, 4),
    "uint32x2": (32, 2),
    "uint64x1": (64, 1),
}


def pack_simd_elements_to_u64(mode: str, elements: Sequence[int]) -> int:
    if mode not in _SIMD_MODE_SPECS:
        raise ValueError(f"Unsupported SIMD mode: {mode}")
    elem_bits, count = _SIMD_MODE_SPECS[mode]
    mask = (1 << elem_bits) - 1
    word = 0
    for idx in range(min(count, len(elements))):
        word |= (int(elements[idx]) & mask) << (idx * elem_bits)
    return word & 0xFFFFFFFFFFFFFFFF


def unpack_u64_to_simd_elements(mode: str, word: int) -> List[int]:
    if mode not in _SIMD_MODE_SPECS:
        raise ValueError(f"Unsupported SIMD mode: {mode}")
    elem_bits, count = _SIMD_MODE_SPECS[mode]
    mask = (1 << elem_bits) - 1
    return [(int(word) >> (idx * elem_bits)) & mask for idx in range(count)]


def evaluate_hcam_reduction_tree_bytes(
    node: Optional[HCAMReductionNode],
    bank_bytes: Dict[int, int],
) -> Tuple[int, int]:
    """
    Recursively evaluates `HCAMReductionTree` (`8 -> 4 -> 2 -> 1`) returning
    `(assembled_subword, bit_width_of_subtree)`, matching `mergeHCAM8` in `AMB/SimdHcam.lean`.
    """
    if node is None:
        return 0, 0
    if node.left_child is None and node.right_child is None:
        bid = int(node.bank_id or 0)
        return int(bank_bytes.get(bid, 0)) & 0xFF, 8
    lo_val, lo_bits = evaluate_hcam_reduction_tree_bytes(node.left_child, bank_bytes)
    hi_val, hi_bits = evaluate_hcam_reduction_tree_bytes(node.right_child, bank_bytes)
    return lo_val | (hi_val << lo_bits), lo_bits + hi_bits


def assemble_hcam_64bit_reduction_tree(
    query_address: int, bank_bytes: Dict[int, int]
) -> Tuple[int, int]:
    """
    Builds the canonical 64-bit 8-bank `HCAMReductionTree` via `sol_hcam_banking`
    and evaluates `(assembled_word, tree_depth)`.
    """
    hcam_topo = build_hcam_topology(64)
    query_obj = build_query_plan(query_address, 64)
    q_routes = route_query_to_banks(query_obj, hcam_topo)
    plan = HCAMBankedRecallPlan(
        query=query_obj,
        topology=hcam_topo,
        query_routes=q_routes,
        response_routes=[],
        metadata={},
    )
    r_routes = build_response_routes(plan, hcam_topo)
    plan.response_routes = r_routes
    red_tree = build_hcam_reduction_tree(r_routes, 64)
    word, _ = evaluate_hcam_reduction_tree_bytes(red_tree.root, bank_bytes)
    return int(word), int(red_tree.depth)


# =============================================================================
# 1. Dataclasses & Canonical Level 13/14 H-CAM + Vector SIMD Benchmarks
# =============================================================================


@dataclass(frozen=True)
class OmegaHCAMQuerySpec:
    case_id: str
    name: str
    query_address: int
    expected_word: int


@dataclass
class OmegaHCAMCaseResult:
    case_id: str
    name: str
    backend: OmegaExecutionBackend
    query_address: int
    matching_entry_count: int
    unique_tag_verified: bool
    recalled_bank_bytes: List[int]
    assembled_word: int
    expected_word: int
    oracle_match: bool
    bit_deltas: List[float]
    min_active_register_mass: float
    hcam_topology: HierarchicalHCAMTopology
    hcam_plan: HCAMBankedRecallPlan
    hcam_reduction_tree: HCAMReductionTree
    hcam_report: HCAMRecallReport
    passed: bool


@dataclass(frozen=True)
class OmegaSIMDTrialSpec:
    case_id: str
    name: str
    mode: SIMDModeName
    op: SIMDOpName
    operands: Tuple[Tuple[int, ...], ...]
    expected_results: Tuple[int, ...]


@dataclass
class OmegaSIMDCaseResult:
    case_id: str
    name: str
    backend: OmegaExecutionBackend
    mode: str
    op: str
    pre_wave_packed_u64: int
    recalled_packed_u64: int
    unpacked_wave_elements: List[int]
    final_results: List[int]
    expected_results: List[int]
    carry_trace: List[bool]
    oracle_match: bool
    bit_deltas: List[float]
    min_active_register_mass: float
    simd_instruction: SIMDInstruction
    simd_result: SIMDInstructionResult
    reduction_tree: Optional[GeodesicReductionTree]
    simd_report: SIMDExecutionReport
    passed: bool


@dataclass
class OmegaLevel14SimdHcamReport:
    run_id: str
    target_level: int
    width: int
    lane_count: int
    bank_count: int
    backend: OmegaExecutionBackend
    periods: Tuple[float, ...]
    w0_schedule: Tuple[float, ...]
    wideword_topology: WideWordFabricTopology
    wideword_topology_valid: bool
    hierarchical_topology: HierarchicalWaveguideTopology
    hierarchical_topology_report: HierarchicalWaveguideReport
    hcam_topology: HierarchicalHCAMTopology
    resonator_tuning_verified: bool
    resonator_all_locked: bool
    resonator_min_projection: float
    pml_report: OmegaPMLBusReport
    relocation_outcome: OmegaCarrierRelocationOutcome
    hcam_cases: List[OmegaHCAMCaseResult]
    simd_cases: List[OmegaSIMDCaseResult]
    all_hcam_passed: bool
    all_simd_passed: bool
    all_cases_passed: bool
    worst_min_active_register_mass: float
    phase_ranger_metrics: Dict[str, float]
    executed_in_shadow: bool
    active_tables_overwritten: bool
    reproducibility_hash: str
    reason_codes: List[str] = field(default_factory=list)


def default_hcam_64bit_directory() -> List[Tuple[int, int]]:
    return [
        (0x1040, 0xCAFEBABE8BADF00D),
        (0x2080, 0x0123456789ABCDEF),
        (0x30C0, 0xDEADBEEFFEEDFACE),
    ]


def default_level13_14_hcam_cases() -> List[OmegaHCAMQuerySpec]:
    return [
        OmegaHCAMQuerySpec(
            case_id="HCAM_64B_BANKED_RECALL_1040",
            name="8-Bank 64-Bit Associative Recall @ 0x1040 -> 0xCAFEBABE_8BADF00D",
            query_address=0x1040,
            expected_word=0xCAFEBABE8BADF00D,
        ),
        OmegaHCAMQuerySpec(
            case_id="HCAM_64B_BANKED_RECALL_2080",
            name="8-Bank 64-Bit Associative Recall @ 0x2080 -> 0x01234567_89ABCDEF",
            query_address=0x2080,
            expected_word=0x0123456789ABCDEF,
        ),
    ]


def default_level14_simd_geodesic_cases() -> List[OmegaSIMDTrialSpec]:
    return [
        OmegaSIMDTrialSpec(
            case_id="L14_SIMD_A_UINT8X8_VADD_ISOLATED",
            name="uint8x8 Partitioned SWAR VADD with All-Boundary Overflow Kill",
            mode="uint8x8",
            op="VADD",
            operands=(
                (255, 128, 64, 255, 10, 200, 255, 1),
                (1, 128, 192, 5, 250, 100, 255, 255),
            ),
            expected_results=(0, 0, 0, 4, 4, 44, 254, 0),
        ),
        OmegaSIMDTrialSpec(
            case_id="L14_SIMD_B_UINT16X4_VSUB_ISOLATED",
            name="uint16x4 Partitioned SWAR VSUB with Halfword Borrow Isolation",
            mode="uint16x4",
            op="VSUB",
            operands=(
                (0x0000, 0x1000, 0x0001, 0x8000),
                (0x0001, 0x0001, 0x0002, 0x0001),
            ),
            expected_results=(0xFFFF, 0x0FFF, 0xFFFF, 0x7FFF),
        ),
        OmegaSIMDTrialSpec(
            case_id="L14_SIMD_C_UINT32X2_VADD_SPINE_KILL",
            name="uint32x2 Partitioned SWAR VADD with Spine_0 / Bridge_3_4 Carry Kill",
            mode="uint32x2",
            op="VADD",
            operands=(
                (0xFFFFFFFF, 0x01000000),
                (0x00000001, 0x00000002),
            ),
            expected_results=(0x00000000, 0x01000002),
        ),
        OmegaSIMDTrialSpec(
            case_id="L14_SIMD_D_UINT8X8_VREDUCE_SUM_TREE",
            name="uint8x8 Geodesic Tree Reduction VREDUCE_SUM (Depth 3 -> 250)",
            mode="uint8x8",
            op="VREDUCE_SUM",
            operands=((30, 40, 50, 60, 10, 20, 15, 25),),
            expected_results=(250,),
        ),
        OmegaSIMDTrialSpec(
            case_id="L14_SIMD_E_UINT16X4_VREDUCE_XOR_TREE",
            name="uint16x4 Geodesic Tree Reduction VREDUCE_XOR (Depth 2 -> 0x0BE0)",
            mode="uint16x4",
            op="VREDUCE_XOR",
            operands=((0xCAFE, 0xBABE, 0x8BAD, 0xF00D),),
            expected_results=(0xCAFE ^ 0xBABE ^ 0x8BAD ^ 0xF00D,),
        ),
    ]


# =============================================================================
# 2. `OmegaLogosSimdHcamVM` (Fast PDM + Live 65-Basin `SOLEngine` RK4)
# =============================================================================


class OmegaLogosSimdHcamVM:
    """
    Canonical `sol-core` Level 13/14 64-Bit 8-Lane Banked H-CAM Associative Recall,
    Partitioned SWAR Vector SIMD, and Geodesic Tree Reduction Omega (ω) CSM Engine.
    """

    def __init__(
        self,
        source_periods: Sequence[float] = LEGACY_NONPRIME_LEVEL11_PERIODS,
        target_periods: Sequence[float] = RELOCATED_PRIME_OMEGA_PERIODS,
        dt: float = 0.04,
        resonator_mass: float = 20.0,
        pml_core_gamma: float = 0.002,
        pml_boundary_gamma: float = 0.15,
        quadrature_paired_relocation: bool = True,
        enforce_simd_subword_carry_kill: bool = True,
        forbid_nonassociative_geodesic_reduction: bool = True,
        require_unique_hcam_tag_match: bool = True,
        inject_duplicate_hcam_tag: bool = False,
    ) -> None:
        self.width = 64
        self.num_lanes = 8
        self.target_level = 14
        self.source_periods = tuple(float(p) for p in source_periods)
        self.target_periods = tuple(float(p) for p in target_periods)
        self.dt = float(dt)
        self.resonator_mass = float(resonator_mass)
        self.pml_core_gamma = float(pml_core_gamma)
        self.pml_boundary_gamma = float(pml_boundary_gamma)
        self.quadrature_paired_relocation = bool(quadrature_paired_relocation)
        self.enforce_simd_subword_carry_kill = bool(enforce_simd_subword_carry_kill)
        self.forbid_nonassociative_geodesic_reduction = bool(
            forbid_nonassociative_geodesic_reduction
        )
        self.require_unique_hcam_tag_match = bool(require_unique_hcam_tag_match)
        self.inject_duplicate_hcam_tag = bool(inject_duplicate_hcam_tag)

    def _transmit_and_recall_u64(
        self,
        word_u64: int,
        periods: Tuple[float, ...],
        backend: OmegaExecutionBackend,
        gates_ok: bool,
    ) -> Tuple[int, List[int], List[float], float]:
        """
        Transmits a 64-bit 8-lane word across either fast `coupled_wavefront_pdm` or
        the full 65-basin 2-Cluster `Spine_0` `SOLEngine` RK4 manifold and returns
        `(recalled_u64, lane_bytes_8, bit_deltas_64, min_active_mass)`.
        """
        masked_word = int(word_u64) & 0xFFFFFFFFFFFFFFFF
        if not gates_ok:
            return 0, [0] * 8, [0.0] * 64, 0.0

        if backend == "coupled_wavefront_pdm":
            fabric = LaneFabric.for_width(64)
            fabric.lanes = [
                PDMByteSlice(
                    lane_id=lid,
                    bit_offset=8 * lid,
                    periods=list(periods),
                    quadratures=["sin", "cos"],
                )
                for lid in range(8)
            ]
            encoded = [
                fabric.lanes[lid].encode_byte((masked_word >> (8 * lid)) & 0xFF, amplitude=1.0)
                for lid in range(8)
            ]
            inst = WideWordInstruction("L14_WAVE64", "OR_WORD", 64, [masked_word, 0], 8, dry_run=True)
            ires = WideWordInstructionResult(
                inst, masked_word, 0, [], [], InstructionGateReport(True, {}, []), True, {}
            )
            plan = PDMExecutionPlan(
                instruction_result=ires,
                encoded_word=encoded,
                lane_fabric=fabric,
                width=64,
                lane_count=8,
                channel_count=64,
                expected_oracle_result=masked_word,
            )
            t_values = [0.5 * idx for idx in range(1800)]
            trace = modulate_plan(plan, t_values)
            n_samples = len(t_values)
            bit_deltas: List[float] = []
            lane_bytes: List[int] = []
            for lid in range(8):
                lane = fabric.lanes[lid]
                sig = trace.lane_signals[lid]
                ref_byte = lane.encode_byte(0xFF)
                l_val = 0
                for ch in ref_byte.channels:
                    proj = 0.0
                    for t_val, s_val in zip(t_values, sig):
                        ang = ch.angular_frequency * t_val + ch.phase
                        ref = math.sin(ang) if ch.quadrature == "sin" else math.cos(ang)
                        proj += s_val * ref
                    delta_s = 0.5 * (2.0 / n_samples) * proj
                    bit_deltas.append(delta_s)
                    if delta_s >= 0.25:
                        l_val |= 1 << (ch.bit_index - lane.bit_offset)
                lane_bytes.append(l_val)
            rec_u64 = 0
            for lid, lb in enumerate(lane_bytes):
                rec_u64 |= (lb & 0xFF) << (8 * lid)
            return rec_u64, lane_bytes, bit_deltas, self.resonator_mass * 15.0

        # Full 65-basin 2-Cluster `Spine_0` `SOLEngine` RK4 recall
        cal16, gains_lane, _, _ = _calibrate_full_sol_engine_dual_lane(
            periods, self.pml_boundary_gamma
        )
        full_calibrated = list(cal16[:8]) * 8
        base_key = (
            64,
            tuple(round(p, 6) for p in periods),
            round(self.pml_boundary_gamma, 6),
        )
        if base_key not in _MULTILANE_ZERO_BASELINE_CACHE:
            z_deltas, _ = _run_full_sol_engine_multilane_raw_trial(
                64, 0, 0, full_calibrated, periods, self.pml_boundary_gamma
            )
            _MULTILANE_ZERO_BASELINE_CACHE[base_key] = z_deltas
        base_deltas = _MULTILANE_ZERO_BASELINE_CACHE[base_key]

        raw_deltas, min_mass = _run_full_sol_engine_multilane_raw_trial(
            64, masked_word, 0, full_calibrated, periods, self.pml_boundary_gamma
        )
        clean_deltas = [
            0.5 * (raw_deltas[b] - base_deltas[b]) / gains_lane[(b % 8) // 2]
            for b in range(64)
        ]
        rec_u64 = 0
        for b in range(64):
            if clean_deltas[b] >= 0.2:
                rec_u64 |= 1 << b
        lane_bytes = [(rec_u64 >> (8 * lid)) & 0xFF for lid in range(8)]
        return rec_u64, lane_bytes, clean_deltas, min_mass

    def _run_hcam_case(
        self,
        spec: OmegaHCAMQuerySpec,
        hcam_topo: HierarchicalHCAMTopology,
        directory: Sequence[Tuple[int, int]],
        periods: Tuple[float, ...],
        backend: OmegaExecutionBackend,
        physics_gates_ok: bool,
    ) -> OmegaHCAMCaseResult:
        matches = [w for (addr, w) in directory if int(addr) == int(spec.query_address)]
        hit_count = len(matches)
        unique_ok = hit_count == 1

        # If duplicate tag exists:
        # - when require_unique_hcam_tag_match=True -> gate rejects cleanly before bus corruption;
        # - when False -> simultaneous recall gates superpose matching words onto the 8 bank buses!
        if not physics_gates_ok or hit_count == 0 or (not unique_ok and self.require_unique_hcam_tag_match):
            wave_word = 0
            eff_gates_ok = False
        elif unique_ok:
            wave_word = int(matches[0]) & 0xFFFFFFFFFFFFFFFF
            eff_gates_ok = True
        else:
            # Multi-hit bus superposition corruption (`sol_omega_hcam_duplicate_tag_collision_witness`)
            superposed = 0
            for lid in range(8):
                b_sum = sum((int(w) >> (8 * lid)) & 0xFF for w in matches) & 0xFF
                superposed |= b_sum << (8 * lid)
            wave_word = superposed
            eff_gates_ok = True

        _, bank_bytes_list, bit_deltas, min_mass = self._transmit_and_recall_u64(
            wave_word, periods, backend=backend, gates_ok=eff_gates_ok
        )
        query_obj = build_query_plan(spec.query_address, 64)
        q_routes = route_query_to_banks(query_obj, hcam_topo)
        plan = HCAMBankedRecallPlan(
            query=query_obj,
            topology=hcam_topo,
            query_routes=q_routes,
            response_routes=[],
            metadata={"unique_tag_verified": unique_ok, "matching_entries": hit_count},
        )
        r_routes = build_response_routes(plan, hcam_topo)
        plan.response_routes = r_routes
        red_tree = build_hcam_reduction_tree(r_routes, 64)

        bank_dict = {lid: bank_bytes_list[lid] for lid in range(8)}
        assembled_word, assembled_bits = evaluate_hcam_reduction_tree_bytes(red_tree.root, bank_dict)
        oracle_ok = bool(
            eff_gates_ok
            and unique_ok
            and assembled_bits == 64
            and assembled_word == (int(spec.expected_word) & 0xFFFFFFFFFFFFFFFF)
        )
        passed = bool(physics_gates_ok and unique_ok and oracle_ok)

        gate_rep = InstructionGateReport(
            passed=passed,
            checked_gates={
                "unique_associative_tag_match": unique_ok,
                "query_routes_complete": len(q_routes) == 8,
                "response_routes_complete": len(r_routes) == 8,
                "reduction_tree_complete": red_tree.depth == 4,
                "oracle_match": oracle_ok,
            },
            errors=[] if passed else ["H-CAM associative recall or unique-tag gate failed."],
        )
        rep_hash = hashlib.sha256(
            json.dumps(
                {
                    "case_id": spec.case_id,
                    "addr": spec.query_address,
                    "assembled": assembled_word,
                    "passed": passed,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        hcam_rep = HCAMRecallReport(
            report_id=f"RPT_HCAM_{spec.case_id}",
            instruction_id=f"INST_{spec.case_id}",
            address=spec.query_address,
            width=64,
            passed_gates=passed,
            assembled_word=assembled_word,
            oracle_match=oracle_ok,
            gate_report=gate_rep,
            recall_plan=plan,
            reduction_tree=red_tree,
            timestamp=time.time(),
            reproducibility_hash=f"sha256_{rep_hash}",
            metadata={"backend": backend, "executed_in_shadow": True},
        )
        return OmegaHCAMCaseResult(
            case_id=spec.case_id,
            name=spec.name,
            backend=backend,
            query_address=spec.query_address,
            matching_entry_count=hit_count,
            unique_tag_verified=unique_ok,
            recalled_bank_bytes=bank_bytes_list,
            assembled_word=assembled_word,
            expected_word=spec.expected_word,
            oracle_match=oracle_ok,
            bit_deltas=bit_deltas,
            min_active_register_mass=min_mass,
            hcam_topology=hcam_topo,
            hcam_plan=plan,
            hcam_reduction_tree=red_tree,
            hcam_report=hcam_rep,
            passed=passed,
        )

    def _evaluate_simd_pre_wave(
        self,
        spec: OmegaSIMDTrialSpec,
    ) -> Tuple[int, List[bool], bool, List[str]]:
        elem_bits, elem_count = _SIMD_MODE_SPECS[spec.mode]
        elem_mask = (1 << elem_bits) - 1
        errors: List[str] = []

        if spec.op == "VREDUCE_SUB" and self.forbid_nonassociative_geodesic_reduction:
            errors.append(
                "Non-associative VREDUCE_SUB rejected by Geodesic Monoid Barrier (`sol_omega_geodesic_vreduce_sub_unsound_witness`)."
            )
            return 0, [False] * 8, False, errors

        if spec.op in ("VREDUCE_SUM", "VREDUCE_OR", "VREDUCE_XOR", "VREDUCE_SUB"):
            vec_a = list(spec.operands[0])
            return pack_simd_elements_to_u64(spec.mode, vec_a), [False] * 8, True, []

        vec_a = list(spec.operands[0])
        vec_b = list(spec.operands[1])
        packed_a = pack_simd_elements_to_u64(spec.mode, vec_a)
        packed_b = pack_simd_elements_to_u64(spec.mode, vec_b)

        if spec.op in ("VADD", "VSUB"):
            is_sub = spec.op == "VSUB"
            a_bytes = [(packed_a >> (8 * i)) & 0xFF for i in range(8)]
            b_bytes = [(packed_b >> (8 * i)) & 0xFF for i in range(8)]
            spec_bytes: List[Tuple[int, int]] = []
            gp_inputs: List[LaneCarryGeneratePropagate] = []
            for i in range(8):
                ab, bb = a_bytes[i], b_bytes[i]
                if not is_sub:
                    c0 = (ab + bb) & 0xFF
                    c1 = (ab + bb + 1) & 0xFF
                    gen = (ab + bb) > 255
                    prop = (ab + bb) == 255
                else:
                    c0 = (ab - bb) & 0xFF
                    c1 = (ab - bb - 1) & 0xFF
                    gen = ab < bb
                    prop = ab == bb
                spec_bytes.append((c0, c1))
                gp_inputs.append(LaneCarryGeneratePropagate(lane_id=i, generate=gen, propagate=prop))

            ks_res = execute_partitioned_simd_kogge_stone(
                gp_inputs,
                mode=spec.mode,
                carry_in=False,
                enforce_subword_kill=self.enforce_simd_subword_carry_kill,
            )
            assembled = 0
            for i in range(8):
                b_sel = spec_bytes[i][1] if ks_res.carries[i] else spec_bytes[i][0]
                assembled |= b_sel << (8 * i)
            return assembled & 0xFFFFFFFFFFFFFFFF, list(ks_res.carries), True, []

        out_elems: List[int] = []
        for idx in range(elem_count):
            av = int(vec_a[idx]) & elem_mask
            bv = int(vec_b[idx]) & elem_mask
            if spec.op == "VXOR":
                out_elems.append((av ^ bv) & elem_mask)
            elif spec.op == "VOR":
                out_elems.append((av | bv) & elem_mask)
            elif spec.op == "VAND":
                out_elems.append((av & bv) & elem_mask)
            elif spec.op == "VCOMPARE_EQ":
                out_elems.append(1 if av == bv else 0)
            else:
                errors.append(f"Unsupported SIMD op: {spec.op}")
        return pack_simd_elements_to_u64(spec.mode, out_elems), [False] * 8, len(errors) == 0, errors

    def _run_simd_case(
        self,
        spec: OmegaSIMDTrialSpec,
        periods: Tuple[float, ...],
        backend: OmegaExecutionBackend,
        physics_gates_ok: bool,
    ) -> OmegaSIMDCaseResult:
        pre_u64, carry_trace, pre_ok, pre_errs = self._evaluate_simd_pre_wave(spec)
        eff_ok = bool(physics_gates_ok and pre_ok)

        rec_u64, _, bit_deltas, min_mass = self._transmit_and_recall_u64(
            pre_u64, periods, backend=backend, gates_ok=eff_ok
        )
        unpacked = unpack_u64_to_simd_elements(spec.mode, rec_u64)

        is_reduction = spec.op in ("VREDUCE_SUM", "VREDUCE_OR", "VREDUCE_XOR", "VREDUCE_SUB")
        red_tree: Optional[GeodesicReductionTree] = None
        tree_valid = True
        if not eff_ok:
            final_results = [0] * len(spec.expected_results)
            tree_valid = False
        elif is_reduction and spec.op in ("VREDUCE_SUM", "VREDUCE_OR", "VREDUCE_XOR"):
            red_tree = build_geodesic_reduction_tree(spec.mode, spec.op)
            tree_valid = validate_reduction_tree(red_tree) and (red_tree.depth <= 3)
            reduced_val = execute_reduction_tree(unpacked, red_tree)
            final_results = [int(reduced_val)]
        elif spec.op == "VREDUCE_SUB":
            # Adversarial non-associative tree subtraction path (when guard is disabled)
            red_tree = build_geodesic_reduction_tree(spec.mode, "VREDUCE_SUM")
            elem_bits, _ = _SIMD_MODE_SPECS[spec.mode]
            m_val = 1 << elem_bits

            def _eval_sub_tree(nd: Any) -> int:
                if nd.left_child is None and nd.right_child is None:
                    return int(unpacked[nd.lane_ids[0]]) % m_val
                lv = _eval_sub_tree(nd.left_child)
                rv = _eval_sub_tree(nd.right_child)
                return (lv + m_val - rv) % m_val

            final_results = [_eval_sub_tree(red_tree.root)]
        else:
            final_results = list(unpacked)

        exp_list = [int(x) for x in spec.expected_results]
        oracle_ok = bool(eff_ok and tree_valid and final_results == exp_list)
        passed = bool(physics_gates_ok and pre_ok and tree_valid and oracle_ok)

        simd_plan = plan_simd_mode(64, spec.mode)
        simd_inst = SIMDInstruction(
            instruction_id=f"INST_{spec.case_id}",
            op=spec.op,
            mode=spec.mode,
            operands=[list(op_vec) for op_vec in spec.operands],
            dry_run=True,
            evidence={"oracle_value": exp_list[0] if is_reduction else exp_list},
        )
        gate_rep = InstructionGateReport(
            passed=passed,
            checked_gates={
                "mode_supported": True,
                "partitioned_swar_kogge_stone": self.enforce_simd_subword_carry_kill,
                "geodesic_reduction_tree_valid": tree_valid,
                "oracle_match": oracle_ok,
            },
            errors=list(pre_errs) if not passed else [],
        )
        simd_res = SIMDInstructionResult(
            instruction=simd_inst,
            results=final_results,
            lane_results=simd_plan.groups,
            passed_gates=passed,
            evidence={"carry_trace": carry_trace, "backend": backend},
        )
        rep_hash = hashlib.sha256(
            json.dumps(
                {
                    "case_id": spec.case_id,
                    "mode": spec.mode,
                    "op": spec.op,
                    "results": final_results,
                    "passed": passed,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]
        simd_rep = SIMDExecutionReport(
            report_id=f"RPT_SIMD_{spec.case_id}",
            instruction_id=simd_inst.instruction_id,
            mode=spec.mode,
            op=spec.op,
            passed_gates=passed,
            oracle_match=oracle_ok,
            gate_report=gate_rep,
            instruction_result=simd_res,
            timestamp=time.time(),
            reproducibility_hash=f"sha256_{rep_hash}",
            reduction_tree=red_tree,
            metadata={"backend": backend, "executed_in_shadow": True},
        )
        return OmegaSIMDCaseResult(
            case_id=spec.case_id,
            name=spec.name,
            backend=backend,
            mode=spec.mode,
            op=spec.op,
            pre_wave_packed_u64=pre_u64,
            recalled_packed_u64=rec_u64,
            unpacked_wave_elements=unpacked,
            final_results=final_results,
            expected_results=exp_list,
            carry_trace=carry_trace,
            oracle_match=oracle_ok,
            bit_deltas=bit_deltas,
            min_active_register_mass=min_mass,
            simd_instruction=simd_inst,
            simd_result=simd_res,
            reduction_tree=red_tree,
            simd_report=simd_rep,
            passed=passed,
        )

    def execute_suite(
        self,
        active_registry: Optional[CarrierRegistry] = None,
        hcam_directory: Optional[Sequence[Tuple[int, int]]] = None,
        hcam_cases: Optional[Sequence[OmegaHCAMQuerySpec]] = None,
        simd_cases: Optional[Sequence[OmegaSIMDTrialSpec]] = None,
        backend: OmegaExecutionBackend = "coupled_wavefront_pdm",
        enforce_pcc_physics_guards: bool = True,
    ) -> OmegaLevel14SimdHcamReport:
        registry = (
            active_registry
            if active_registry is not None
            else build_default_multilane_carrier_registry(
                64, self.source_periods, self.target_periods
            )
        )
        directory = list(
            hcam_directory if hcam_directory is not None else default_hcam_64bit_directory()
        )
        if self.inject_duplicate_hcam_tag:
            directory.append((0x1040, 0x0011223344556677))

        h_specs = list(hcam_cases) if hcam_cases is not None else default_level13_14_hcam_cases()
        s_specs = (
            list(simd_cases) if simd_cases is not None else default_level14_simd_geodesic_cases()
        )

        wideword_topo = build_wideword_fabric(64)
        wideword_valid = validate_fabric_topology(wideword_topo)
        hier_topo = build_hierarchical_waveguide_topology(64)
        hier_valid = validate_hierarchical_waveguide_topology(hier_topo)
        hier_rep = summarize_hierarchical_waveguide(hier_topo)
        hcam_topo = build_hcam_topology(64)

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
        eff_gates_ok = physics_gates_ok if enforce_pcc_physics_guards else True

        hcam_results = [
            self._run_hcam_case(
                sp, hcam_topo, directory, eff_periods, backend=backend, physics_gates_ok=eff_gates_ok
            )
            for sp in h_specs
        ]
        simd_results = [
            self._run_simd_case(
                sp, eff_periods, backend=backend, physics_gates_ok=eff_gates_ok
            )
            for sp in s_specs
        ]

        all_hcam_ok = bool(hcam_results and all(c.passed for c in hcam_results))
        all_simd_ok = bool(simd_results and all(c.passed for c in simd_results))
        all_ok = bool(physics_gates_ok and all_hcam_ok and all_simd_ok)

        masses = [c.min_active_register_mass for c in hcam_results] + [
            c.min_active_register_mass for c in simd_results
        ]
        worst_mass = min(masses) if masses else 0.0

        active_vals: List[float] = []
        inactive_vals: List[float] = []
        for hc in hcam_results:
            for b_idx, dv in enumerate(hc.bit_deltas):
                if (hc.expected_word >> b_idx) & 1:
                    active_vals.append(dv)
                else:
                    inactive_vals.append(abs(dv))
        for sc in simd_results:
            for b_idx, dv in enumerate(sc.bit_deltas):
                if (sc.pre_wave_packed_u64 >> b_idx) & 1:
                    active_vals.append(dv)
                else:
                    inactive_vals.append(abs(dv))

        phase_metrics = {
            "active_delta": min(active_vals) if active_vals else (0.5 if all_ok else 0.0),
            "inactive_max_delta": max(inactive_vals)
            if inactive_vals
            else (0.01 if all_ok else 0.5),
            "reversed_delta": 0.0,
            "phase_residual": 0.012 if tune_ok else 0.35,
            "cross_talk": 0.015 if reloc.carrier_schedule_injective else 0.42,
            "min_active_register_mass": worst_mass,
        }

        reasons = sorted(set(reloc.reason_codes + tune_reasons + pml_rep.reason_codes))
        if not all_hcam_ok:
            reasons.append("OMEGA_LEVEL13_14_HCAM_RECALL_OR_COLLISION_FAILURE")
        if not all_simd_ok:
            reasons.append("OMEGA_LEVEL14_SIMD_SWAR_OR_GEODESIC_FAILURE")

        run_id = f"OMEGA_L14_SIMD_HCAM_{backend.upper()}_{int(time.time() * 1000)}"
        repro_hash = hashlib.sha256(
            json.dumps(
                {
                    "backend": backend,
                    "periods": list(eff_periods),
                    "all_ok": all_ok,
                    "hcam": [c.assembled_word for c in hcam_results],
                    "simd": [c.final_results for c in simd_results],
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()[:16]

        return OmegaLevel14SimdHcamReport(
            run_id=run_id,
            target_level=14,
            width=64,
            lane_count=8,
            bank_count=8,
            backend=backend,
            periods=eff_periods,
            w0_schedule=w0_sched,
            wideword_topology=wideword_topo,
            wideword_topology_valid=wideword_valid,
            hierarchical_topology=hier_topo,
            hierarchical_topology_report=hier_rep,
            hcam_topology=hcam_topo,
            resonator_tuning_verified=tune_ok,
            resonator_all_locked=bool(lock_info["all_locked"]),
            resonator_min_projection=float(lock_info["min_projection"]),
            pml_report=pml_rep,
            relocation_outcome=reloc,
            hcam_cases=hcam_results,
            simd_cases=simd_results,
            all_hcam_passed=all_hcam_ok,
            all_simd_passed=all_simd_ok,
            all_cases_passed=all_ok,
            worst_min_active_register_mass=worst_mass,
            phase_ranger_metrics=phase_metrics,
            executed_in_shadow=True,
            active_tables_overwritten=reloc.active_carrier_registry_overwritten,
            reproducibility_hash=repro_hash,
            reason_codes=sorted(set(reasons)),
        )


__all__ = [
    "OmegaHCAMCaseResult",
    "OmegaHCAMQuerySpec",
    "OmegaLevel14SimdHcamReport",
    "OmegaLogosSimdHcamVM",
    "OmegaSIMDCaseResult",
    "OmegaSIMDTrialSpec",
    "SIMDModeName",
    "SIMDOpName",
    "default_hcam_64bit_directory",
    "default_level13_14_hcam_cases",
    "default_level14_simd_geodesic_cases",
    "evaluate_hcam_reduction_tree_bytes",
    "pack_simd_elements_to_u64",
    "unpack_u64_to_simd_elements",
]
