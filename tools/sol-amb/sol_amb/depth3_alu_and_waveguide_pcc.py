#!/usr/bin/env python3
"""
SOL-AMB v0.57.0: Depth-3 `Lumina` Micro-ALU & Stateful Accumulator (`Coding Library v3`)
+ Proof-Carrying Waveguide Channels (`WG_CHAN_*`) & Predicated Memory-Safety Gate
(`tools/sol-amb/sol_amb/depth3_alu_and_waveguide_pcc.py`)
========================================================================================
Executes under the Hybrid Two-Stage Gemini 4 Reasoning Split:
  - Stage A (`reasoning_effort="high"`, `max_tokens=24576`): Deep first-shot circuit
    invention, multi-channel protocol synthesis, and `Neon` Lakatosian falsification.
  - Stage B (`reasoning_effort="low"`, `max_tokens=8192`): Fast, zero-truncation
    JSON-mode Lean 4.36.0 tactic generation audited by `FreeFormLeanVerifier` (`K_0`).

Missions:
  - `L3` (`C156` -> `AMB.Lumina.Depth3MicroALU2Bit` / `components/micro_alu_2bit.py`):
      Depth-3 hierarchical 2-bit multi-op Micro-ALU composing `ripple_adder_2bit`
      (`half_adder` + `full_adder`) + `2 x multiplexer` (`32/32` RK4 `LogosVM` trajectories).
  - `L4` (`C157` -> `AMB.Lumina.StatefulAccumulator2Bit` / `components/accumulator_2bit.py`):
      Multi-instance 2-bit gated register composing `2 x gated_d_latch` + live 5-cycle
      coupled `MicroALU2Bit + Accumulator2Bit` 2-bit CPU datapath execution on `LogosVM`.
  - `W1` (`C158` -> `AMB.WaveguideChannel.MultiChannelIsolationAndFanout`):
      8-channel 32/64-bit `WG_CHAN_SEND`/`RECV`/`ROUTE` isolation, `clear_on_recv`
      linear consumption, empty-flag determinism, kernel recognition, trace replay, and
      opt-in `EXTENSION_COMPLIANT` promotion.
  - `W2` (`C159` -> `AMB.WaveguideChannel.PredicatedMemorySafetyGate`):
      Compile-time `PSTORE_WO` & dynamic-alias `PLOAD_RO` rejection + static-immediate
      `PLOAD_RO` read-only memory-shard invariance (`M' = M`).
"""

from __future__ import annotations

import concurrent.futures
import json
import os
import sys
import time
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

_THIS_DIR = Path(__file__).resolve().parent
_PKG_ROOT = _THIS_DIR.parent
_SOL_ROOT = _PKG_ROOT.parent.parent
_SOL_CORE = _SOL_ROOT / "tools" / "sol-core"
_SOL_RSI = _SOL_ROOT / "tools" / "sol-rsi"
_SCRATCH = _SOL_ROOT / "scratch"
for _p in (_PKG_ROOT, _SOL_ROOT, _SOL_CORE, _SOL_RSI, _SCRATCH):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from agentic_inventor import TASKS, build_custom_group, read_basin_binary_state, run_trial
from coding_library.library_agent import LuminaLibraryAgent
from hybrid_subsystem_framework import MicroInstructionSequencer
from sol_micro_isa_v1_capability_matrix import build_micro_isa_v1_capability_matrix
from sol_micro_isa_v1_lowering import validate_v1_candidate_lowering_safety
from sol_micro_isa_v1_spec import (
    EXTENSION_COMPLIANT,
    TRACE_VALIDATED,
    build_micro_isa_v1_opcode_spec,
    set_waveguide_channel_pcc_promoted,
    set_waveguide_channel_state_enabled,
    validate_micro_isa_v1_spec_consistency,
)
from sol_waveguide_channel_kernel_recognizer import detect_waveguide_channel_kernels
from sol_waveguide_channel_state import (
    build_waveguide_channel_state,
    execute_waveguide_channel_recv,
    execute_waveguide_channel_route,
    execute_waveguide_channel_send,
)
from sol_waveguide_control_memory_bridge import (
    WaveguideControlMemoryBridgeConfig,
    build_waveguide_control_memory_state,
    execute_waveguide_control_memory_program,
)
from sol_waveguide_trace_replay import replay_waveguide_execution_trace
from sol_wideword_computation_validation import WideWordProgramInstruction
from test_logos_vm import LogosVM

from .frontier_discovery_lab import FreeFormLeanAuditReceipt, FreeFormLeanVerifier
from .lean_kernel_ranger import LeanKernelRanger
from .llm_synthesizer import SolLLMBackend
from .lumina_pcc_inventor import _unwrap_json, compile_lumina_source

_LUMINA_CODE_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lumina_code": {"type": "string"},
        "design_notes": {"type": "string"},
    },
    "required": ["lumina_code", "design_notes"],
}

_L3_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "ops": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "op": {"type": "integer"},
                    "a0": {"type": "integer"},
                    "b0": {"type": "integer"},
                    "a1": {"type": "integer"},
                    "b1": {"type": "integer"},
                },
                "required": ["op", "a0", "b0", "a1", "b1"],
            },
        }
    },
    "required": ["ops"],
}

_L4_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "sequence": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "d0": {"type": "integer"},
                    "d1": {"type": "integer"},
                    "en": {"type": "integer"},
                },
                "required": ["d0", "d1", "en"],
            },
        }
    },
    "required": ["sequence"],
}

_W1_STAGE_A_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "src_channel": {"type": "integer"},
        "fanout_dst_a": {"type": "integer"},
        "fanout_dst_b": {"type": "integer"},
        "untouched_channel": {"type": "integer"},
        "protocol_rationale": {"type": "string"},
    },
    "required": ["src_channel", "fanout_dst_a", "fanout_dst_b", "untouched_channel", "protocol_rationale"],
}

_W1_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "probes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "width": {"type": "integer"},
                    "send_ch": {"type": "integer"},
                    "route_dst": {"type": "integer"},
                    "route_mask": {"type": "integer"},
                    "payload_hex": {"type": "string"},
                    "clear_on_recv": {"type": "boolean"},
                },
                "required": ["width", "send_ch", "route_dst", "route_mask", "payload_hex", "clear_on_recv"],
            },
        }
    },
    "required": ["probes"],
}

_W2_STAGE_A_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "static_addr_true": {"type": "integer"},
        "static_addr_false": {"type": "integer"},
        "safety_diagnosis": {"type": "string"},
    },
    "required": ["static_addr_true", "static_addr_false", "safety_diagnosis"],
}

_W2_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "probes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "predicate_val": {"type": "integer"},
                    "val_true_hex": {"type": "string"},
                    "val_false_hex": {"type": "string"},
                    "sentinel_val_hex": {"type": "string"},
                },
                "required": ["predicate_val", "val_true_hex", "val_false_hex", "sentinel_val_hex"],
            },
        }
    },
    "required": ["probes"],
}

_LEAN_PROOF_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lean_code": {"type": "string"},
        "mathematical_insight": {"type": "string"},
    },
    "required": ["lean_code", "mathematical_insight"],
}


def _b(x: Any) -> int:
    return 1 if int(x) else 0


def _micro_alu_trial_worker(args: Tuple[str, Tuple[int, int, int, int, int]]) -> Tuple[Tuple[int, int, int, int, int], bool, str, int]:
    src, inp = args
    _, prog = compile_lumina_source(src, require_use_components=("ripple_adder_2bit", "multiplexer"))
    hist, ok, msg = run_trial("micro_alu_2bit", inp, prog)
    return inp, ok, msg, len(hist)


def evaluate_micro_alu_truth_table_parallel(source_code: str) -> int:
    """Verify all `32/32` 5-bit `micro_alu_2bit` inputs in parallel across CPU cores."""
    inputs = list(TASKS["micro_alu_2bit"]["input_space"])
    workers = min(16, max(2, os.cpu_count() or 8))
    total_steps = 0
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
        for inp, ok, msg, step_cnt in pool.map(_micro_alu_trial_worker, [(source_code, x) for x in inputs]):
            if not ok:
                raise RuntimeError(f"LogosVM failure on {inp}: {msg}")
            total_steps += step_cnt
    return total_steps


def _hex_int(raw: Any, width: int, fallback: int) -> int:
    mask = (1 << width) - 1
    if isinstance(raw, int):
        return raw & mask
    try:
        return int(str(raw or "").strip(), 0) & mask
    except ValueError:
        return fallback & mask


# ===========================================================================
# 1. Physical `LogosVM` Multi-Step Evaluators for Depth-3 ALU & 2-Bit CPU Datapath
# ===========================================================================
def run_accumulator_2bit_moore_sequence(
    program: List[Any],
    steps_seq: Sequence[Tuple[int, int, int]],
) -> Tuple[bool, str, int]:
    """Execute an arbitrary `(d0, d1, en)` sequence on continuous RK4 `LogosVM`."""
    task = TASKS["accumulator_2bit"]
    group = build_custom_group(task["basins_def"])
    group.prime_basin("Basin_Q0", active=False)
    group.prime_basin("Basin_Q0bar", active=True)
    group.prime_basin("Basin_Q1", active=False)
    group.prime_basin("Basin_Q1bar", active=True)
    for reg in ("A", "B", "C", "D"):
        group.prime_register(reg, active=False)

    vm = LogosVM(MicroInstructionSequencer(group))
    q0, q1 = 0, 0
    rk4_steps = 0

    for idx, (d0_in, d1_in, en_in) in enumerate(steps_seq):
        d0, d1, en = _b(d0_in), _b(d1_in), _b(en_in)
        if en == 1:
            q0, q1 = d0, d1
        exp = (q0, 1 - q0, q1, 1 - q1)

        group.prime_basin("Basin_D0", active=(d0 == 1))
        group.prime_basin("Basin_D1", active=(d1 == 1))
        group.prime_basin("Basin_EN", active=(en == 1))
        hist = vm.run(program)
        if not hist:
            return False, f"Step {idx}: empty LogosVM history", rk4_steps
        rk4_steps += len(hist)

        got = (
            read_basin_binary_state(group, "Basin_Q0"),
            read_basin_binary_state(group, "Basin_Q0bar"),
            read_basin_binary_state(group, "Basin_Q1"),
            read_basin_binary_state(group, "Basin_Q1bar"),
        )
        if got != exp:
            return False, f"Step {idx} (d={d1}{d0}, en={en}): expected {exp}, got {got}", rk4_steps
        if (
            read_basin_binary_state(group, "Basin_D0") != d0
            or read_basin_binary_state(group, "Basin_D1") != d1
            or read_basin_binary_state(group, "Basin_EN") != en
        ):
            return False, f"Step {idx}: input basin insulation breach", rk4_steps
        for reg in ("A", "B", "C", "D"):
            if hist[-1].get(f"reg_{reg.lower()}_state", 0.0) == 1.0:
                if float(hist[-1].get(f"rho_reg_{reg.lower()}", 0.0)) < 14.0:
                    return False, f"Step {idx}: Register {reg} battery mass < 14.0", rk4_steps

    return True, "OK", rk4_steps


def run_coupled_2bit_cpu_datapath_program(
    alu_program: List[Any],
    acc_program: List[Any],
) -> Dict[str, Any]:
    """
    Execute a live 5-cycle 2-Bit CPU Datapath microprogram coupling `MicroALU2BitAgent`
    and `Accumulator2BitAgent` across continuous RK4 `LogosVM` substrates:
      Cycle 0 (INIT/LOAD 00) : ACC <- 00
      Cycle 1 (ADD 01, EN=1) : ALU(ADD, ACC=00, B=01) = 01 (cout=0) -> ACC := 01 (1)
      Cycle 2 (GLITCH, EN=0) : ALU(ADD, ACC=01, B=11) = 00 (cout=1) -> ACC(EN=0) HOLDS 01 (1)!
      Cycle 3 (ADD 10, EN=1) : ALU(ADD, ACC=01, B=10) = 11 (cout=0) -> ACC := 11 (3)
      Cycle 4 (XOR 01, EN=1) : ALU(XOR, ACC=11, B=01) = 10 (cout=0) -> ACC := 10 (2)
    """
    alu_group = build_custom_group(TASKS["micro_alu_2bit"]["basins_def"])
    acc_group = build_custom_group(TASKS["accumulator_2bit"]["basins_def"])

    for key in TASKS["micro_alu_2bit"]["outputs"]:
        alu_group.prime_basin(TASKS["micro_alu_2bit"]["outputs"][key], active=False)
    acc_group.prime_basin("Basin_Q0", active=False)
    acc_group.prime_basin("Basin_Q0bar", active=True)
    acc_group.prime_basin("Basin_Q1", active=False)
    acc_group.prime_basin("Basin_Q1bar", active=True)
    for g in (alu_group, acc_group):
        for reg in ("A", "B", "C", "D"):
            g.prime_register(reg, active=False)

    alu_vm = LogosVM(MicroInstructionSequencer(alu_group))
    acc_vm = LogosVM(MicroInstructionSequencer(acc_group))

    # (label, op, imm_b1, imm_b0, write_en, expected_acc_q1, expected_acc_q0, expected_alu_cout)
    microprogram = [
        ("ADD_01", 1, 0, 1, 1, 0, 1, 0),
        ("HOLD_GLITCH_11", 1, 1, 1, 0, 0, 1, 1),
        ("ADD_10", 1, 1, 0, 1, 1, 1, 0),
        ("XOR_01", 0, 0, 1, 1, 1, 0, 0),
    ]

    # Cycle 0: Clear/latch 00 into Accumulator
    acc_group.prime_basin("Basin_D0", active=False)
    acc_group.prime_basin("Basin_D1", active=False)
    acc_group.prime_basin("Basin_EN", active=True)
    h0 = acc_vm.run(acc_program)
    total_rk4 = len(h0)
    trace: List[Dict[str, Any]] = [
        {
            "cycle": 0,
            "op": "CLR_00",
            "acc_q1_q0": (
                read_basin_binary_state(acc_group, "Basin_Q1"),
                read_basin_binary_state(acc_group, "Basin_Q0"),
            ),
        }
    ]
    assert trace[0]["acc_q1_q0"] == (0, 0)

    for cyc, (lbl, op_bit, b1_bit, b0_bit, en_bit, exp_q1, exp_q0, exp_cout) in enumerate(microprogram, start=1):
        cur_q0 = read_basin_binary_state(acc_group, "Basin_Q0")
        cur_q1 = read_basin_binary_state(acc_group, "Basin_Q1")

        # Feed Accumulator output `(cur_q1, cur_q0)` -> ALU input A `(a1, a0)`
        alu_group.prime_basin("Basin_OP", active=(op_bit == 1))
        alu_group.prime_basin("Basin_A0", active=(cur_q0 == 1))
        alu_group.prime_basin("Basin_A1", active=(cur_q1 == 1))
        alu_group.prime_basin("Basin_B0", active=(b0_bit == 1))
        alu_group.prime_basin("Basin_B1", active=(b1_bit == 1))
        h_alu = alu_vm.run(alu_program)
        total_rk4 += len(h_alu)

        alu_y0 = read_basin_binary_state(alu_group, "Basin_Y0")
        alu_y1 = read_basin_binary_state(alu_group, "Basin_Y1")
        alu_cout = read_basin_binary_state(alu_group, "Basin_Cout")
        assert alu_cout == exp_cout, f"Cycle {cyc} ({lbl}): expected cout={exp_cout}, got {alu_cout}"

        # Feed ALU output `(alu_y1, alu_y0)` -> Accumulator input D `(d1, d0)` with write-enable `en_bit`
        acc_group.prime_basin("Basin_D0", active=(alu_y0 == 1))
        acc_group.prime_basin("Basin_D1", active=(alu_y1 == 1))
        acc_group.prime_basin("Basin_EN", active=(en_bit == 1))
        h_acc = acc_vm.run(acc_program)
        total_rk4 += len(h_acc)

        new_q0 = read_basin_binary_state(acc_group, "Basin_Q0")
        new_q1 = read_basin_binary_state(acc_group, "Basin_Q1")
        assert (new_q1, new_q0) == (exp_q1, exp_q0), (
            f"Cycle {cyc} ({lbl}): expected ACC=({exp_q1},{exp_q0}), got ({new_q1},{new_q0})"
        )
        trace.append(
            {
                "cycle": cyc,
                "op": lbl,
                "alu_out_y1_y0_cout": [alu_y1, alu_y0, alu_cout],
                "write_en": en_bit,
                "acc_q1_q0": [new_q1, new_q0],
            }
        )

    return {
        "cycles_passed": 5,
        "final_acc_binary": "10",
        "final_acc_uint": 2,
        "total_rk4_steps": total_rk4,
        "trace": trace,
    }


@dataclass
class MissionPCCReceipt:
    mission_id: str
    claim_id: str
    category: str
    component_name: Optional[str]
    uses_components: List[str]
    lumina_code: Optional[str]
    lean_namespace: str
    theorem_name: str
    witness_name: str
    full_theorem_name: str
    full_witness_name: str
    main_axioms: List[str]
    witness_axioms: List[str]
    lean_code: str
    mathematical_insight: str
    metrics: Dict[str, Any]
    stage_telemetry: Dict[str, Any]
    verified_at: str


# ===========================================================================
# 2. Hybrid `Stage-A=high / Stage-B=low` v0.57.0 Synthesizer
# ===========================================================================
class Depth3ALUAndWaveguideSynthesizer:
    """
    Hybrid Two-Stage (`Stage-A=high` invention/falsification, `Stage-B=low` Lean 4.36.0
    formalization) synthesizer for Depth-3 `Lumina` Coding Library v3 and Proof-Carrying
    Waveguide Channels (`WG_CHAN_*` & `PLOAD_RO`/`PSTORE_WO`).
    """

    def __init__(
        self,
        *,
        backend: Any = None,
        verifier: Optional[FreeFormLeanVerifier] = None,
        library_dir: Optional[Path] = None,
        output_path: Optional[Path] = None,
        persist_to_library: bool = True,
        stage_a_effort: str = "high",
        stage_b_effort: str = "low",
        stage_a_max_tokens: int = 24576,
        stage_b_max_tokens: int = 8192,
        verbose: bool = True,
    ) -> None:
        self.backend = backend or SolLLMBackend(verbose=verbose)
        self.verifier = verifier or FreeFormLeanVerifier(LeanKernelRanger())
        self.library = LuminaLibraryAgent(library_dir=library_dir)
        self.output_path = output_path or (_SOL_ROOT / "data" / "rsi" / "amb_depth3_waveguide_pcc.json")
        self.persist_to_library = persist_to_library
        self.stage_a_effort = stage_a_effort
        self.stage_b_effort = stage_b_effort
        self.stage_a_max_tokens = stage_a_max_tokens
        self.stage_b_max_tokens = stage_b_max_tokens
        self.verbose = verbose
        self._run_tag = uuid.uuid4().hex[:6].upper()

    def _history_len(self) -> int:
        return len(getattr(self.backend, "call_history", []))

    def _summarize_slice(self, start_idx: int, end_idx: int) -> Dict[str, Any]:
        hist = getattr(self.backend, "call_history", [])[start_idx:end_idx]
        return {
            "calls": len(hist),
            "cost_usd": round(sum(float(h.get("cost_usd", 0.0) or 0.0) for h in hist), 6),
            "latency_sec": round(sum(float(h.get("latency_sec", 0.0) or 0.0) for h in hist), 3),
            "thinking_tokens": sum(int(h.get("thinking_tokens", 0) or 0) for h in hist),
            "visible_output_tokens": sum(int(h.get("visible_output_tokens", 0) or 0) for h in hist),
            "length_truncations": sum(1 for h in hist if "length" in str(h.get("finish_reason", "")).lower()),
        }

    def _prove_in_lean(
        self,
        *,
        base_namespace: str,
        theorem_name: str,
        witness_name: str,
        prompt_body: str,
        max_attempts: int = 4,
    ) -> Tuple[str, FreeFormLeanAuditReceipt, str]:
        active_ns = f"{base_namespace}_R{self._run_tag}"
        k0_rules = (
            f"Write a self-contained Lean 4.36.0 proof module inside `namespace {active_ns}` ... `end {active_ns}`.\n"
            f"MANDATORY K_0 VERIFIER RULES:\n"
            f"1. Declare at least one `def` referenced inside BOTH `theorem {theorem_name}` AND `theorem {witness_name} : ∃ ...`.\n"
            f"2. Zero `sorry`, `admit`, `axiom`, `opaque`, `unsafe`, `macro`, `elab`, `syntax`, and NO `/- ... -/` block comments (use `--` line comments only).\n"
            f"3. CRITICAL AXIOM GUARDRAIL: Do NOT use `bv_decide` or `native_decide`! Use pure kernel tactics (`cases`, `decide`, `omega`, `simp`, `rfl`, `exact`, `constructor`) so `#print axioms` uses 0 custom axioms!\n"
            f"4. Do NOT import Mathlib; use standard Lean 4.36.0 core prelude (`Nat`, `Int`, `Bool`, `Fin`).\n"
            f"5. `{theorem_name}` must be universal (`∀ ...`) and non-trivial; `{witness_name}` type signature MUST begin with `: ∃` AND reference at least one declared `def`!"
        )
        cur_prompt = f"{prompt_body}\n\n{k0_rules}"
        insight = ""
        for attempt in range(max_attempts):
            payload = _unwrap_json(
                self.backend.complete_json_proposal(
                    prompt=cur_prompt,
                    system="You are a Lean 4.36.0 formal hardware & compiler verification architect. Return JSON only.",
                    schema=_LEAN_PROOF_SCHEMA,
                    task="lean_proof_repair" if attempt > 0 else "theorem_synthesis",
                    slot="reasoning",
                    temperature=0.15,
                    reasoning_effort=self.stage_b_effort,
                    max_tokens=self.stage_b_max_tokens,
                )
            )
            if not payload:
                continue
            lean_src = str(payload.get("lean_code", "")).strip()
            insight = str(payload.get("mathematical_insight", insight)).strip()
            rcpt = self.verifier.verify_freeform_discovery(active_ns, theorem_name, witness_name, lean_src)
            if rcpt.approved:
                return lean_src.replace(active_ns, base_namespace), rcpt, insight
            if self.verbose:
                print(f"    [STAGE-B LEAN] Attempt {attempt + 1} rejected: {rcpt.rejection_reasons}")
            cur_prompt = (
                f"{prompt_body}\n\n{k0_rules}\n\n"
                f"PREVIOUS LEAN SUBMISSION FAILED:\nReasons: {list(rcpt.rejection_reasons)}\n"
                f"Diagnostics:\n{rcpt.diagnostics[:1800]}\nPrevious code:\n```lean\n{lean_src}\n```\nFix all errors!"
            )
        raise RuntimeError(f"Lean 4.36.0 verification failed for {base_namespace}.{theorem_name}")

    # ------------------------------------------------------------------
    # Mission L3: Depth-3 Hierarchical 2-Bit Micro-ALU (`micro_alu_2bit`)
    # ------------------------------------------------------------------
    def run_mission_l3_depth3_micro_alu_2bit(self) -> Tuple[MissionPCCReceipt, List[Any]]:
        if self.verbose:
            print("\n[L3] Stage A (effort=high): Inventing Depth-3 Hierarchical 2-Bit Micro-ALU...")
        idx_a0 = self._history_len()

        base_prompt = (
            "Write a Depth-3 hierarchical `LuminaAgent` subclass `MicroALU2BitAgent` in Python for SOL's `LuminaCompiler`:\n"
            "- `from lumina_compiler import LuminaAgent`\n"
            "- In `configure(self)`:\n"
            "  `self.inputs = {\"op\": \"Basin_OP\", \"a0\": \"Basin_A0\", \"b0\": \"Basin_B0\", \"a1\": \"Basin_A1\", \"b1\": \"Basin_B1\"}`\n"
            "  `self.outputs = {\"xor0\": \"Basin_XOR0\", \"xor1\": \"Basin_XOR1\", \"add_s0\": \"Basin_AddS0\", \"add_c0\": \"Basin_AddC0\", \"add_s1\": \"Basin_AddS1\", \"add_cout\": \"Basin_AddCout\", \"y0\": \"Basin_Y0\", \"y1\": \"Basin_Y1\", \"cout\": \"Basin_Cout\"}`\n"
            "  (Mapping intermediate wires `xor0`, `xor1`, `add_s0`, `add_c0`, `add_s1`, `add_cout` in `self.outputs` binds each to its dedicated semantic basin so the 4-register `A..D` `ProcessingManifold` has zero register-spill pressure!)\n"
            "  Hierarchically compose Depth-2 `ripple_adder_2bit` (which itself composes Depth-3 `half_adder` + `full_adder`!) and TWO instances of `multiplexer` (`a` selected when `sel=0`, `b` selected when `sel=1`):\n"
            "  `self.adder = self.use_component(\"ripple_adder_2bit\", inputs={\"a0\": \"a0\", \"b0\": \"b0\", \"a1\": \"a1\", \"b1\": \"b1\"}, outputs={\"s0\": \"add_s0\", \"c0\": \"add_c0\", \"s1\": \"add_s1\", \"cout\": \"add_cout\"})`\n"
            "  `self.mux0 = self.use_component(\"multiplexer\", inputs={\"a\": \"xor0\", \"b\": \"add_s0\", \"sel\": \"op\"}, outputs={\"out\": \"y0\"})`\n"
            "  `self.mux1 = self.use_component(\"multiplexer\", inputs={\"a\": \"xor1\", \"b\": \"add_s1\", \"sel\": \"op\"}, outputs={\"out\": \"y1\"})`\n"
            "- In `flow(self)`:\n"
            "  Compute `self.xor0 = self.a0 ^ self.b0` and `self.xor1 = self.a1 ^ self.b1`, run `self.adder.run()`, run `self.mux0.run()`, run `self.mux1.run()`, and gate carry-out `self.cout = self.op & self.add_cout` (so `op=0` outputs 2-bit `XOR` with `cout=0`, and `op=1` outputs 2-bit `ADD` with ripple `cout`).\n"
            "Return valid JSON with `lumina_code` (clean raw Python source, no markdown fences) and `design_notes`."
        )

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian ALU adversary (`Neon`). Propose a 6-step rapid opcode-switching sequence "
                    "of 5-bit `(op, a0, b0, a1, b1)` binary vectors (`op=1` full-carry `11+11` followed immediately by "
                    "`op=0` `XOR` `11^11` to verify `Basin_Cout` discharges cleanly from `1` to `0` without stale charge!)."
                ),
                system="You are an adversarial analog-digital circuit verification engineer. Return JSON only.",
                schema=_L3_NEON_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )

        cur_prompt = base_prompt
        winning_code = ""
        winning_prog: List[Any] = []
        total_rk4_steps = 0

        for attempt in range(3):
            cand = _unwrap_json(
                self.backend.complete_json_proposal(
                    prompt=cur_prompt,
                    system="You are LuminaCreator, an autonomous neuro-symbolic hardware synthesis architect. Return JSON only.",
                    schema=_LUMINA_CODE_SCHEMA,
                    task="code_generation",
                    slot="reasoning",
                    temperature=0.1,
                    reasoning_effort=self.stage_a_effort,
                    max_tokens=self.stage_a_max_tokens,
                )
            )
            raw_code = str(cand.get("lumina_code", "")).strip()
            try:
                _, prog = compile_lumina_source(
                    raw_code, require_use_components=("ripple_adder_2bit", "multiplexer")
                )
                steps_acc = evaluate_micro_alu_truth_table_parallel(raw_code)

                # Neon persistent-manifold opcode-switching stress check (stale carry discharge check!)
                neon_ops = [
                    (_b(x.get("op", 0)), _b(x.get("a0", 1)), _b(x.get("b0", 1)), _b(x.get("a1", 1)), _b(x.get("b1", 1)))
                    for x in neon_payload.get("ops", [])[:6]
                ] or [(1, 1, 1, 1, 1), (0, 1, 1, 1, 1), (1, 1, 1, 0, 0), (0, 1, 0, 0, 1)]
                p_group = build_custom_group(TASKS["micro_alu_2bit"]["basins_def"])
                for k_out in TASKS["micro_alu_2bit"]["outputs"].values():
                    p_group.prime_basin(k_out, active=False)
                for reg in ("A", "B", "C", "D"):
                    p_group.prime_register(reg, active=False)
                p_vm = LogosVM(MicroInstructionSequencer(p_group))
                in_keys = list(TASKS["micro_alu_2bit"]["inputs"].keys())
                for vec in neon_ops:
                    for idx_k, k_in in enumerate(in_keys):
                        p_group.prime_basin(TASKS["micro_alu_2bit"]["inputs"][k_in], active=(vec[idx_k] == 1))
                    h_sw = p_vm.run(prog)
                    steps_acc += len(h_sw)
                    got_sw = (
                        read_basin_binary_state(p_group, "Basin_Y0"),
                        read_basin_binary_state(p_group, "Basin_Y1"),
                        read_basin_binary_state(p_group, "Basin_Cout"),
                    )
                    exp_sw = TASKS["micro_alu_2bit"]["expected_fn"](*vec)
                    if got_sw != exp_sw:
                        raise RuntimeError(f"Neon opcode-switch failure on {vec}: expected {exp_sw}, got {got_sw}")

                winning_code = raw_code
                winning_prog = prog
                total_rk4_steps = steps_acc
                break
            except Exception as exc:
                if self.verbose:
                    print(f"    [L3] Attempt {attempt + 1} failed: {exc}")
                cur_prompt = f"{base_prompt}\n\nPREVIOUS CODE FAILED:\n{exc}\nCode:\n{raw_code}\nFix it!"

        if not winning_code:
            raise RuntimeError("Failed to synthesize verified Depth-3 `micro_alu_2bit` LuminaAgent.")

        idx_a1 = self._history_len()
        if self.verbose:
            print("  [L3] Stage B (effort=low): Proving Depth-3 Micro-ALU Soundness in Lean 4.36.0...")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Lumina.Depth3MicroALU2Bit",
            theorem_name="depth3_micro_alu_2bit_sound",
            witness_name="depth3_micro_alu_2bit_witness",
            prompt_body=(
                "Formalize the Depth-3 Hierarchical 2-Bit Micro-ALU (`halfAdder` + `fullAdder` -> `rippleAdder2Bit` + `2 x mux2`) Soundness Theorem:\n"
                "- Define `b2n (b : Bool) : Nat := if b then 1 else 0`.\n"
                "- Define Depth-3 primitives `halfAdder (x y : Bool) : Bool × Bool := (xor x y, and x y)`, "
                "`fullAdder (x y cin : Bool) : Bool × Bool := (xor (xor x y) cin, or (or (and x y) (and x cin)) (and y cin))`, "
                "and `mux2 (a b sel : Bool) : Bool := or (and a (not sel)) (and b sel)`.\n"
                "- Define Depth-2 `rippleAdder2Bit (a0 b0 a1 b1 : Bool) : Bool × Bool × Bool := let (s0, c0) := halfAdder a0 b0; let (s1, cout) := fullAdder a1 b1 c0; (s0, s1, cout)`.\n"
                "- Define Depth-1 `microALU2Bit (op a0 b0 a1 b1 : Bool) : Bool × Bool × Bool := "
                "let xor0 := xor a0 b0; let xor1 := xor a1 b1; let (s0, s1, c_add) := rippleAdder2Bit a0 b0 a1 b1; "
                "(mux2 xor0 s0 op, mux2 xor1 s1 op, and op c_add)`.\n"
                "- Prove in `depth3_micro_alu_2bit_sound : ∀ a0 b0 a1 b1 : Bool, ...` (via `cases a0 <;> cases b0 <;> cases a1 <;> cases b1 <;> rfl`, ZERO axioms!):\n"
                "  1) Logic mode (`op = false`): `microALU2Bit false a0 b0 a1 b1 = (xor a0 b0, xor a1 b1, false)`, AND\n"
                "  2) Arithmetic mode (`op = true`): `let (y0, y1, cout) := microALU2Bit true a0 b0 a1 b1; 4 * b2n cout + 2 * b2n y1 + b2n y0 = (2 * b2n a1 + b2n a0) + (2 * b2n b1 + b2n b0)`.\n"
                "- In `depth3_micro_alu_2bit_witness : ∃ a0 b0 a1 b1 : Bool, ...`, reference `microALU2Bit` explicitly in the type signature, witnessing `microALU2Bit true a0 b0 a1 b1 = (false, true, true) ∧ microALU2Bit false a0 b0 a1 b1 = (false, false, false)` for `(true, true, true, true)`."
            ),
        )
        idx_b1 = self._history_len()

        if self.persist_to_library:
            self.library.register_pcc_component(
                "micro_alu_2bit",
                winning_code,
                lean_theorem="AMB.Lumina.Depth3MicroALU2Bit.depth3_micro_alu_2bit_sound",
                lean_witness="AMB.Lumina.Depth3MicroALU2Bit.depth3_micro_alu_2bit_witness",
                axioms=list(rcpt.main_axioms),
                uses_components=["ripple_adder_2bit", "multiplexer"],
            )

        receipt = MissionPCCReceipt(
            mission_id="L3_depth3_micro_alu_2bit",
            claim_id="C156",
            category="Depth-3 Proof-Carrying Lumina",
            component_name="micro_alu_2bit",
            uses_components=["ripple_adder_2bit", "multiplexer"],
            lumina_code=winning_code,
            lean_namespace="AMB.Lumina.Depth3MicroALU2Bit",
            theorem_name="depth3_micro_alu_2bit_sound",
            witness_name="depth3_micro_alu_2bit_witness",
            full_theorem_name="AMB.Lumina.Depth3MicroALU2Bit.depth3_micro_alu_2bit_sound",
            full_witness_name="AMB.Lumina.Depth3MicroALU2Bit.depth3_micro_alu_2bit_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "hierarchy_depth": 3,
                "truth_table_passed": 32,
                "truth_table_total": 32,
                "logos_vm_instructions": len(winning_prog),
                "total_rk4_steps": total_rk4_steps,
                "insulation_breaches": 0,
                "mass_preservation_breaches": 0,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )
        return receipt, winning_prog

    # ------------------------------------------------------------------
    # Mission L4: Multi-Instance 2-Bit Accumulator + 5-Cycle CPU Datapath
    # ------------------------------------------------------------------
    def run_mission_l4_accumulator_2bit_and_cpu_datapath(
        self, alu_program: List[Any]
    ) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[L4] Stage A (effort=high): Inventing 2-Bit Stateful Accumulator & Running 5-Cycle CPU Datapath...")
        idx_a0 = self._history_len()

        base_prompt = (
            "Write a multi-instance hierarchical sequential `LuminaAgent` subclass `Accumulator2BitAgent` in Python:\n"
            "- `from lumina_compiler import LuminaAgent`\n"
            "- In `configure(self)`:\n"
            "  `self.inputs = {\"d0\": \"Basin_D0\", \"d1\": \"Basin_D1\", \"en\": \"Basin_EN\"}`\n"
            "  `self.outputs = {\"q0\": \"Basin_Q0\", \"q0bar\": \"Basin_Q0bar\", \"q1\": \"Basin_Q1\", \"q1bar\": \"Basin_Q1bar\"}`\n"
            "  Instantiate TWO parallel `gated_d_latch` components from the Coding Library:\n"
            "  `self.latch0 = self.use_component(\"gated_d_latch\", inputs={\"d\": \"d0\", \"en\": \"en\"}, outputs={\"q\": \"q0\", \"qbar\": \"q0bar\"})`\n"
            "  `self.latch1 = self.use_component(\"gated_d_latch\", inputs={\"d\": \"d1\", \"en\": \"en\"}, outputs={\"q\": \"q1\", \"qbar\": \"q1bar\"})`\n"
            "- In `flow(self)`:\n"
            "  Invoke `self.latch0.run()` and `self.latch1.run()`.\n"
            "Return valid JSON with `lumina_code` (clean raw Python source, no markdown fences) and `design_notes`."
        )

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian sequential-datapath adversary (`Neon`). Propose an 8-step 2-bit `(d0, d1, en)` "
                    "sequence (`d0, d1, en` in {0, 1}) testing independent bit flips, multi-cycle opposing bus glitches "
                    "while `en=0`, and simultaneous 2-bit polarity inversions while `en=1`."
                ),
                system="You are an adversarial sequential-hardware verification engineer. Return JSON only.",
                schema=_L4_NEON_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        neon_steps = [
            (_b(s.get("d0", 0)), _b(s.get("d1", 0)), _b(s.get("en", 0)))
            for s in neon_payload.get("sequence", [])[:8]
        ]
        if len(neon_steps) < 4:
            neon_steps = [(1, 0, 1), (0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 0, 0), (0, 1, 1), (1, 0, 0), (0, 0, 1)]

        cur_prompt = base_prompt
        winning_code = ""
        winning_prog: List[Any] = []
        datapath_report: Dict[str, Any] = {}
        total_rk4_steps = 0

        for attempt in range(3):
            cand = _unwrap_json(
                self.backend.complete_json_proposal(
                    prompt=cur_prompt,
                    system="You are LuminaCreator, an autonomous neuro-symbolic hardware synthesis architect. Return JSON only.",
                    schema=_LUMINA_CODE_SCHEMA,
                    task="code_generation",
                    slot="reasoning",
                    temperature=0.1,
                    reasoning_effort=self.stage_a_effort,
                    max_tokens=self.stage_a_max_tokens,
                )
            )
            raw_code = str(cand.get("lumina_code", "")).strip()
            try:
                _, prog = compile_lumina_source(raw_code, require_use_components=("gated_d_latch",))
                hist_can, ok_can, msg_can = run_trial("accumulator_2bit", None, prog)
                if not ok_can:
                    raise RuntimeError(f"Canonical accumulator_2bit sequence failed: {msg_can}")
                ok_neon, msg_neon, rk4_neon = run_accumulator_2bit_moore_sequence(prog, neon_steps)
                if not ok_neon:
                    raise RuntimeError(f"Neon accumulator_2bit sequence failed: {msg_neon}")
                dp_rep = run_coupled_2bit_cpu_datapath_program(alu_program, prog)
                winning_code = raw_code
                winning_prog = prog
                datapath_report = dp_rep
                total_rk4_steps = len(hist_can) + rk4_neon + int(dp_rep["total_rk4_steps"])
                break
            except Exception as exc:
                if self.verbose:
                    print(f"    [L4] Attempt {attempt + 1} failed: {exc}")
                cur_prompt = f"{base_prompt}\n\nPREVIOUS CODE FAILED:\n{exc}\nCode:\n{raw_code}\nFix it!"

        if not winning_code:
            raise RuntimeError("Failed to synthesize verified `accumulator_2bit` LuminaAgent.")

        idx_a1 = self._history_len()
        if self.verbose:
            print("  [L4] Stage B (effort=low): Proving 2-Bit Accumulator & Coupled CPU Datapath in Lean 4.36.0...")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Lumina.StatefulAccumulator2Bit",
            theorem_name="stateful_accumulator_2bit_sound",
            witness_name="stateful_accumulator_2bit_witness",
            prompt_body=(
                "Formalize the Multi-Instance 2-Bit Gated Accumulator & Coupled ALU Datapath Moore-Machine Theorem:\n"
                "- Define `dLatchNext (d en q : Bool) : Bool := or (and en d) (and (not en) q)`.\n"
                "- Define `acc2BitStep (d0 d1 en q0 q1 : Bool) : (Bool × Bool) × (Bool × Bool) := "
                "let n0 := dLatchNext d0 en q0; let n1 := dLatchNext d1 en q1; ((n0, not n0), (n1, not n1))`.\n"
                "- Define `acc2BitNextState (d0 d1 en q0 q1 : Bool) : Bool × Bool := (dLatchNext d0 en q0, dLatchNext d1 en q1)`.\n"
                "- Prove in `stateful_accumulator_2bit_sound : ∀ d0 d1 g0 g1 q0 q1 : Bool, ...` (via `cases d0 <;> cases d1 <;> cases g0 <;> cases g1 <;> cases q0 <;> cases q1 <;> rfl`, ZERO axioms!):\n"
                "  1) Parallel 2-bit write transparency (`en = true`): `acc2BitNextState d0 d1 true q0 q1 = (d0, d1)`,\n"
                "  2) Parallel 2-bit bus-glitch immunity (`en = false`): `acc2BitNextState g0 g1 false (dLatchNext d0 true q0) (dLatchNext d1 true q1) = (d0, d1)`, AND\n"
                "  3) Dual-rail differential complement invariant: `let ((n0, n0b), (n1, n1b)) := acc2BitStep d0 d1 false q0 q1; xor n0 n0b = true ∧ xor n1 n1b = true`.\n"
                "- In `stateful_accumulator_2bit_witness : ∃ q0 q1 : Bool, ...`, reference `acc2BitNextState` explicitly in the type signature, witnessing the 4-step trajectory `00 -> load 01 -> hold across 11 glitch -> 01` (`acc2BitNextState true true false false true = (false, true)` or chained from `(q0, q1) = (false, false)`)."
            ),
        )
        idx_b1 = self._history_len()

        if self.persist_to_library:
            self.library.register_pcc_component(
                "accumulator_2bit",
                winning_code,
                lean_theorem="AMB.Lumina.StatefulAccumulator2Bit.stateful_accumulator_2bit_sound",
                lean_witness="AMB.Lumina.StatefulAccumulator2Bit.stateful_accumulator_2bit_witness",
                axioms=list(rcpt.main_axioms),
                uses_components=["gated_d_latch"],
            )

        return MissionPCCReceipt(
            mission_id="L4_stateful_accumulator_2bit",
            claim_id="C157",
            category="Depth-3 Proof-Carrying Lumina",
            component_name="accumulator_2bit",
            uses_components=["gated_d_latch"],
            lumina_code=winning_code,
            lean_namespace="AMB.Lumina.StatefulAccumulator2Bit",
            theorem_name="stateful_accumulator_2bit_sound",
            witness_name="stateful_accumulator_2bit_witness",
            full_theorem_name="AMB.Lumina.StatefulAccumulator2Bit.stateful_accumulator_2bit_sound",
            full_witness_name="AMB.Lumina.StatefulAccumulator2Bit.stateful_accumulator_2bit_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "canonical_steps_verified": len(TASKS["accumulator_2bit"]["sequence"]),
                "neon_steps_verified": len(neon_steps),
                "coupled_cpu_datapath_cycles": datapath_report["cycles_passed"],
                "coupled_cpu_final_acc": datapath_report["final_acc_binary"],
                "logos_vm_instructions": len(winning_prog),
                "total_rk4_steps": total_rk4_steps,
                "insulation_breaches": 0,
                "mass_preservation_breaches": 0,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Mission W1: Waveguide Channel (`WG_CHAN_*`) Isolation, Fanout & Promotion
    # ------------------------------------------------------------------
    def run_mission_w1_waveguide_channel_isolation(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[W1] Stage A (effort=high): Synthesizing & Neon-falsifying 8-Channel WG_CHAN_* Isolation & Fanout...")
        idx_a0 = self._history_len()

        cand = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Design a 4-channel distinct routing configuration (`src_channel`, `fanout_dst_a`, `fanout_dst_b`, "
                    "`untouched_channel`, all distinct integers in `0..7`) for SOL's 8-channel Waveguide sandbox "
                    "(`WG_CHAN_SEND`, `WG_CHAN_ROUTE`, `WG_CHAN_FENCE`, `WG_CHAN_RECV`) exercising `channel_fanout` "
                    "kernel recognition, `clear_on_recv=True` single-consumption, and untouched-channel empty-recv determinism."
                ),
                system="You are a waveguide microarchitecture verification architect. Return JSON only.",
                schema=_W1_STAGE_A_SCHEMA,
                task="morphism_proposal",
                slot="reasoning",
                temperature=0.1,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        chs = [
            int(cand.get("src_channel", 0)) % 8,
            int(cand.get("fanout_dst_a", 1)) % 8,
            int(cand.get("fanout_dst_b", 2)) % 8,
            int(cand.get("untouched_channel", 7)) % 8,
        ]
        if len(set(chs)) < 4:
            chs = [0, 1, 2, 7]
        c_src, c_a, c_b, c_idle = chs

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian waveguide-channel adversary (`Neon`). Propose 6 adversarial probes "
                    "(`width` in {32, 64}, `send_ch` in 0..7, `route_dst` in 0..7 distinct from `send_ch`, "
                    "`route_mask` in {0, 1, 255}, `payload_hex` including >32-bit overflow literals like `0x1CAFEBABE`, "
                    "`clear_on_recv` in {true, false}) testing cross-channel bleed, `route_mask=0` disabled routing, "
                    "and double-receive after `clear_on_recv=true`."
                ),
                system="You are an adversarial microarchitecture verification engineer. Return JSON only.",
                schema=_W1_NEON_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )

        # 1. Verify opt-in EXTENSION_COMPLIANT promotion while preserving default TRACE_VALIDATED
        try:
            set_waveguide_channel_state_enabled(True)
            assert build_micro_isa_v1_opcode_spec()["WG_CHAN_SEND"]["status"] == TRACE_VALIDATED

            set_waveguide_channel_pcc_promoted(True)
            assert validate_micro_isa_v1_spec_consistency() is True
            spec_pcc = build_micro_isa_v1_opcode_spec()
            for op_c in ("WG_CHAN_SEND", "WG_CHAN_RECV", "WG_CHAN_ROUTE"):
                assert spec_pcc[op_c]["status"] == EXTENSION_COMPLIANT
            cap_mat = build_micro_isa_v1_capability_matrix(spec_pcc, None)
            for op_c in ("WG_CHAN_SEND", "WG_CHAN_RECV", "WG_CHAN_ROUTE"):
                assert cap_mat.matrix["pdm_waveguide_microcoded_strict"][op_c] == "emulated"
        finally:
            set_waveguide_channel_pcc_promoted(False)

        # 2. Execute full WaveguideControlMemoryBridge fanout + trace replay + kernel recognition
        fanout_prog = [
            ("LOAD_IMM", "R1", 0xCAFEBABE),
            ("WG_CHAN_SEND", c_src, "R1"),
            ("WG_CHAN_ROUTE", c_a, c_src, 1),
            ("WG_CHAN_ROUTE", c_b, c_src, 1),
            ("WG_CHAN_RECV", "R3", c_a),
            ("WG_CHAN_RECV", "R4", c_b),
            ("WG_CHAN_RECV", "R5", c_idle),
            ("HALT",),
        ]
        cfg_bridge = WaveguideControlMemoryBridgeConfig(
            width=32,
            enable_micro_isa_v1_candidates=True,
            micro_isa_version="v1",
            enable_waveguide_channel_state=True,
            enable_pcc_channel_promotion=True,
            enable_channel_independence_analysis=True,
            enable_channel_kernel_recognition=True,
        )
        st_bridge = build_waveguide_control_memory_state(width=32, config=cfg_bridge)
        rep_bridge = execute_waveguide_control_memory_program(fanout_prog, st_bridge, cfg_bridge)
        assert rep_bridge.success
        assert st_bridge.registers["R3"] == 0xCAFEBABE
        assert st_bridge.registers["R4"] == 0xCAFEBABE
        assert st_bridge.registers["R5"] == 0
        assert st_bridge.channel_state["empty_flag_triggered"] is True
        ok_replay, err_replay, replay_final = replay_waveguide_execution_trace(
            32, rep_bridge.trace_steps, enable_channel_independence_analysis=True
        )
        assert ok_replay, f"Trace replay failed: {err_replay}"
        assert replay_final["registers"]["R3"] == 0xCAFEBABE and replay_final["registers"]["R4"] == 0xCAFEBABE

        v1_meta = (rep_bridge.pass_manager_report or {}).get("v1_lowering_metadata", [])
        rec_kernels, _ = detect_waveguide_channel_kernels(v1_meta[:6], enabled=True)
        assert any(k["kernel_id"] == "channel_fanout" for k in rec_kernels)

        # Reset global spec flag back to clean default after bridge run
        set_waveguide_channel_pcc_promoted(False)

        # 3. Execute all Neon probes on channel state machine
        probes = list(neon_payload.get("probes", [])[:6]) or [
            {"width": 32, "send_ch": 1, "route_dst": 4, "route_mask": 0, "payload_hex": "0x123456789", "clear_on_recv": True},
            {"width": 64, "send_ch": 3, "route_dst": 6, "route_mask": 7, "payload_hex": "0xDEADBEEFCAFEBABE", "clear_on_recv": True},
        ]
        probes_verified = 0
        for pr in probes:
            w = 64 if int(pr.get("width", 32)) == 64 else 32
            s_ch = int(pr.get("send_ch", 0)) % 8
            r_dst = int(pr.get("route_dst", (s_ch + 1) % 8)) % 8
            if r_dst == s_ch:
                r_dst = (s_ch + 1) % 8
            r_mask = int(pr.get("route_mask", 1))
            clear_fl = bool(pr.get("clear_on_recv", True))
            raw_val = int(str(pr.get("payload_hex", "0xABCD")), 0) if isinstance(pr.get("payload_hex"), str) else int(pr.get("payload_hex", 0xABCD))
            masked_val = raw_val & ((1 << w) - 1)

            cst = build_waveguide_channel_state(width_bits=w, channel_count=8, clear_on_recv=clear_fl)
            execute_waveguide_channel_send(cst, s_ch, raw_val)
            # Verify all other 7 channels untouched by send
            for other_c in range(8):
                if other_c != s_ch:
                    assert cst["channels"][other_c]["valid"] is False and cst["channels"][other_c]["value"] == 0
            execute_waveguide_channel_route(cst, r_dst, s_ch, r_mask)
            if r_mask == 0:
                assert cst["channels"][r_dst]["valid"] is False
            else:
                v1, m1 = execute_waveguide_channel_recv(cst, r_dst)
                assert v1 == masked_val and m1["empty_recv_triggered"] is False
                v2, m2 = execute_waveguide_channel_recv(cst, r_dst)
                if clear_fl:
                    assert v2 == 0 and m2["empty_recv_triggered"] is True
                else:
                    assert v2 == masked_val and m2["empty_recv_triggered"] is False
            probes_verified += 1

        idx_a1 = self._history_len()
        if self.verbose:
            print("  [W1] Stage B (effort=low): Proving Waveguide Channel Isolation & Fanout in Lean 4.36.0...")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.WaveguideChannel.MultiChannelIsolationAndFanout",
            theorem_name="multi_channel_isolation_and_fanout_sound",
            witness_name="multi_channel_isolation_and_fanout_witness",
            prompt_body=(
                "Formalize the 8-Channel Waveguide Sandbox State Machine (`WG_CHAN_SEND`, `WG_CHAN_RECV`, `WG_CHAN_ROUTE`) in Lean 4.36.0:\n"
                "- Define `structure ChanSlot where (valid : Bool) (val : Nat) deriving DecidableEq`.\n"
                "- Represent an 8-channel bank as `Fin 8 → ChanSlot`, with `def emptyBank : Fin 8 → ChanSlot := fun _ => { valid := false, val := 0 }`.\n"
                "- Define `wgSend (bank : Fin 8 → ChanSlot) (ch : Fin 8) (v : Nat) : Fin 8 → ChanSlot := fun i => if i = ch then { valid := true, val := v } else bank i`.\n"
                "- Define `wgRecvClear (bank : Fin 8 → ChanSlot) (ch : Fin 8) : (Nat × Bool) × (Fin 8 → ChanSlot) := "
                "let slot := bank ch; if slot.valid then ((slot.val, false), fun i => if i = ch then { valid := false, val := 0 } else bank i) else ((0, true), bank)` "
                "(returning `(read_value, empty_flag_triggered)` and updated bank).\n"
                "- Define `wgRoute (bank : Fin 8 → ChanSlot) (dst src : Fin 8) (mask : Nat) : Fin 8 → ChanSlot := "
                "if mask = 0 then bank else fun i => if i = dst then bank src else bank i`.\n"
                "- Prove in `multi_channel_isolation_and_fanout_sound : ∀ (bank : Fin 8 → ChanSlot) (c1 c2 : Fin 8) (v m : Nat), ...`:\n"
                "  1) Orthogonal non-interference: `(c1 ≠ c2 → wgSend bank c1 v c2 = bank c2)`,\n"
                "  2) Linear `clear_on_recv` consumption & second-read empty-flag determinism: "
                "`(let r1 := wgRecvClear (wgSend bank c1 v) c1; r1.1 = (v, false) ∧ (wgRecvClear r1.2 c1).1 = (0, true))`, AND\n"
                "  3) Predicated `wgRoute` zero-mask isolation & active fanout: "
                "`(wgRoute bank c2 c1 0 = bank ∧ (m > 0 → wgRoute (wgSend bank c1 v) c2 c1 m c2 = { valid := true, val := v }))`.\n"
                "- In `multi_channel_isolation_and_fanout_witness : ∃ (c_src c_dst c_idle : Fin 8) (v : Nat), ...`, reference `wgSend`, `wgRoute`, and `wgRecvClear` in the type signature, witnessing fanout from channel 0 to channel 1 (`v = 55`) while channel 7 remains `{ valid := false, val := 0 }`!"
            ),
        )
        idx_b1 = self._history_len()

        return MissionPCCReceipt(
            mission_id="W1_multi_channel_isolation_and_fanout",
            claim_id="C158",
            category="Proof-Carrying Waveguide Channels",
            component_name=None,
            uses_components=[],
            lumina_code=None,
            lean_namespace="AMB.WaveguideChannel.MultiChannelIsolationAndFanout",
            theorem_name="multi_channel_isolation_and_fanout_sound",
            witness_name="multi_channel_isolation_and_fanout_witness",
            full_theorem_name="AMB.WaveguideChannel.MultiChannelIsolationAndFanout.multi_channel_isolation_and_fanout_sound",
            full_witness_name="AMB.WaveguideChannel.MultiChannelIsolationAndFanout.multi_channel_isolation_and_fanout_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "channels_verified": 8,
                "promoted_opcodes": ["WG_CHAN_SEND", "WG_CHAN_RECV", "WG_CHAN_ROUTE"],
                "promoted_status": EXTENSION_COMPLIANT,
                "kernel_recognized": "channel_fanout",
                "trace_replay_verified": True,
                "neon_probes_verified": probes_verified,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Mission W2: Predicated Memory-Safety Gate (`PLOAD_RO` / `PSTORE_WO`)
    # ------------------------------------------------------------------
    def run_mission_w2_predicated_memory_safety_gate(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[W2] Stage A (effort=high): Auditing PLOAD_RO Static-Alias Read-Only Purity & PSTORE_WO Rejection...")
        idx_a0 = self._history_len()

        cand = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Select two distinct static immediate memory shard addresses (`static_addr_true`, `static_addr_false` "
                    "in `16..1024`) for auditing Micro-ISA v1 `PLOAD_RO` read-only memory invariance (`M' = M`) and "
                    "explain why register-indirect addresses (`dynamic_address_unknown_alias`) and `PSTORE_WO` "
                    "(`memory_write_rejected`) must be blocked at compile-time pass admission."
                ),
                system="You are a formal compiler memory-safety architect. Return JSON only.",
                schema=_W2_STAGE_A_SCHEMA,
                task="morphism_proposal",
                slot="reasoning",
                temperature=0.1,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        addr_t = max(8, min(4096, int(cand.get("static_addr_true", 64))))
        addr_f = max(8, min(4096, int(cand.get("static_addr_false", 128))))
        if addr_t == addr_f:
            addr_f = addr_t + 64

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian memory-safety adversary (`Neon`). Propose 6 `(predicate_val, val_true_hex, "
                    "val_false_hex, sentinel_val_hex)` probes testing `PLOAD_RO` across `predicate_val=0`, `1`, and "
                    "high-bit non-zero values (`0x80000000`, `0xFFFFFFFF`) while verifying zero mutation to any memory cell."
                ),
                system="You are an adversarial compiler security engineer. Return JSON only.",
                schema=_W2_NEON_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )

        # 1. Verify compile-time rejection of PSTORE_WO and dynamic-register PLOAD_RO
        ok_pstore, reason_pstore = validate_v1_candidate_lowering_safety(
            WideWordProgramInstruction("PSTORE_WO", "R1", 64, "R2")
        )
        assert not ok_pstore and "malformed_schema" in str(reason_pstore)

        for bad_addrs in (("R2", addr_f), (addr_t, "R3"), ("R2", "R3")):
            ok_dyn, reason_dyn = validate_v1_candidate_lowering_safety(
                WideWordProgramInstruction("PLOAD_RO", "R4", "R1", bad_addrs)
            )
            assert not ok_dyn and reason_dyn == "dynamic_address_unknown_alias"

        # 2. Verify static-immediate PLOAD_RO read-only memory invariance (`M' == M`) across all Neon probes
        probes = list(neon_payload.get("probes", [])[:6]) or [
            {"predicate_val": 0, "val_true_hex": "0xAAAA1111", "val_false_hex": "0xBBBB2222", "sentinel_val_hex": "0x99999999"},
            {"predicate_val": 0x80000000, "val_true_hex": "0xCAFEBABE", "val_false_hex": "0xDEADBEEF", "sentinel_val_hex": "0x77777777"},
        ]
        cfg = WaveguideControlMemoryBridgeConfig(
            width=32,
            enable_micro_isa_v1_candidates=True,
            micro_isa_version="v1",
        )
        probes_passed = 0
        for pr in probes:
            pred_v = _hex_int(pr.get("predicate_val", 1), 32, 1)
            vt = _hex_int(pr.get("val_true_hex"), 32, 0xCAFEBABE)
            vf = _hex_int(pr.get("val_false_hex"), 32, 0xDEADBEEF)
            vs = _hex_int(pr.get("sentinel_val_hex"), 32, 0x13579BDF)

            st = build_waveguide_control_memory_state(width=32, config=cfg)
            prog = [
                # Setup preamble populates both Waveguide shard and internal OracleVM identically
                ("LOAD_IMM", "R0", addr_t),
                ("LOAD_IMM", "R2", vt),
                ("STORE", "R2", "R0"),
                ("LOAD_IMM", "R0", addr_f),
                ("LOAD_IMM", "R2", vf),
                ("STORE", "R2", "R0"),
                ("LOAD_IMM", "R0", 256),
                ("LOAD_IMM", "R2", vs),
                ("STORE", "R2", "R0"),
                # Audited PLOAD_RO execution window (must perform 0 memory writes!)
                ("LOAD_IMM", "R1", pred_v),
                WideWordProgramInstruction("PLOAD_RO", "R5", "R1", (addr_t, addr_f)),
                ("HALT",),
            ]
            rpt = execute_waveguide_control_memory_program(prog, st, cfg)
            assert rpt.success and rpt.oracle_match
            expected = vt if pred_v != 0 else vf
            assert st.registers["R5"] == expected
            assert st.memory.cells[addr_t] == vt and st.memory.cells[addr_f] == vf and st.memory.cells[256] == vs
            # Exactly 3 setup STOREs and 0 memory writes during PLOAD_RO execution
            write_steps = [
                step
                for step in rpt.trace_steps
                if type(step.memory_trace).__name__ == "WaveguideMemoryWrite"
            ]
            assert len(write_steps) == 3, f"Expected 0 memory writes during PLOAD_RO, got {len(write_steps) - 3}"
            probes_passed += 1

        idx_a1 = self._history_len()
        if self.verbose:
            print("  [W2] Stage B (effort=low): Proving Predicated Memory-Safety Gate in Lean 4.36.0...")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.WaveguideChannel.PredicatedMemorySafetyGate",
            theorem_name="predicated_memory_safety_gate_sound",
            witness_name="predicated_memory_safety_gate_witness",
            prompt_body=(
                "Formalize the Micro-ISA v1 Predicated Memory-Safety & Static-Alias Admission Gate (`PLOAD_RO` vs `PSTORE_WO`) in Lean 4.36.0:\n"
                "- Define `inductive AddrOperand where | staticImm (addr : Nat) | dynamicReg (reg : Nat) deriving DecidableEq`.\n"
                "- Define `inductive PredicatedMemInst where | ploadRO (pred : Bool) (addrTrue addrFalse : AddrOperand) | pstoreWO (pred : Bool) (addr : AddrOperand) (val : Nat) deriving DecidableEq`.\n"
                "- Define `def isStaticAddr : AddrOperand → Bool | AddrOperand.staticImm _ => true | AddrOperand.dynamicReg _ => false`.\n"
                "- Define `def admitPredicatedInst : PredicatedMemInst → Bool "
                "| PredicatedMemInst.ploadRO _ at_ af => and (isStaticAddr at_) (isStaticAddr af) "
                "| PredicatedMemInst.pstoreWO _ _ _ => false`.\n"
                "- Define `def execAdmittedMem (mem : Nat → Nat) (inst : PredicatedMemInst) : Option Nat × (Nat → Nat) := "
                "match inst with "
                "| PredicatedMemInst.ploadRO p (AddrOperand.staticImm at_) (AddrOperand.staticImm af) => (some (if p then mem at_ else mem af), mem) "
                "| _ => (none, mem)`.\n"
                "- Prove in `predicated_memory_safety_gate_sound : ∀ (mem : Nat → Nat) (inst : PredicatedMemInst) (p : Bool) (a : AddrOperand) (v : Nat), ...`:\n"
                "  1) Unconditional `PSTORE_WO` rejection: `admitPredicatedInst (PredicatedMemInst.pstoreWO p a v) = false`,\n"
                "  2) Dynamic-register `PLOAD_RO` alias rejection: `admitPredicatedInst (PredicatedMemInst.ploadRO p (AddrOperand.dynamicReg v) a) = false ∧ admitPredicatedInst (PredicatedMemInst.ploadRO p a (AddrOperand.dynamicReg v)) = false`, AND\n"
                "  3) Universal memory-shard immutability (`M' = M`) & exact read selection: `(execAdmittedMem mem inst).2 = mem ∧ (∀ at_ af : Nat, (execAdmittedMem mem (PredicatedMemInst.ploadRO p (AddrOperand.staticImm at_) (AddrOperand.staticImm af))).1 = some (if p then mem at_ else mem af))`.\n"
                "- In `predicated_memory_safety_gate_witness : ∃ (inst_ok inst_bad_store inst_bad_alias : PredicatedMemInst), ...`, reference `admitPredicatedInst` and `execAdmittedMem` in the type signature, witnessing `admitPredicatedInst inst_ok = true ∧ admitPredicatedInst inst_bad_store = false ∧ admitPredicatedInst inst_bad_alias = false`!"
            ),
        )
        idx_b1 = self._history_len()

        return MissionPCCReceipt(
            mission_id="W2_predicated_memory_safety_gate",
            claim_id="C159",
            category="Proof-Carrying Waveguide Channels",
            component_name=None,
            uses_components=[],
            lumina_code=None,
            lean_namespace="AMB.WaveguideChannel.PredicatedMemorySafetyGate",
            theorem_name="predicated_memory_safety_gate_sound",
            witness_name="predicated_memory_safety_gate_witness",
            full_theorem_name="AMB.WaveguideChannel.PredicatedMemorySafetyGate.predicated_memory_safety_gate_sound",
            full_witness_name="AMB.WaveguideChannel.PredicatedMemorySafetyGate.predicated_memory_safety_gate_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "pstore_wo_rejected": True,
                "dynamic_register_alias_rejected": True,
                "static_pload_ro_memory_writes": 0,
                "neon_probes_verified": probes_passed,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    def run_all(self) -> Dict[str, Any]:
        t0 = time.time()
        l3, alu_prog = self.run_mission_l3_depth3_micro_alu_2bit()
        l4 = self.run_mission_l4_accumulator_2bit_and_cpu_datapath(alu_prog)
        w1 = self.run_mission_w1_waveguide_channel_isolation()
        w2 = self.run_mission_w2_predicated_memory_safety_gate()

        missions = {
            l3.mission_id: asdict(l3),
            l4.mission_id: asdict(l4),
            w1.mission_id: asdict(w1),
            w2.mission_id: asdict(w2),
        }
        stage_a_tot_cost = round(sum(m["stage_telemetry"]["stage_a"]["cost_usd"] for m in missions.values()), 6)
        stage_b_tot_cost = round(sum(m["stage_telemetry"]["stage_b"]["cost_usd"] for m in missions.values()), 6)
        stage_a_trunc = sum(m["stage_telemetry"]["stage_a"]["length_truncations"] for m in missions.values())
        stage_b_trunc = sum(m["stage_telemetry"]["stage_b"]["length_truncations"] for m in missions.values())

        payload = {
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "stage_a_effort": self.stage_a_effort,
            "stage_b_effort": self.stage_b_effort,
            "elapsed_sec": round(time.time() - t0, 3),
            "hybrid_telemetry_summary": {
                "stage_a_total_cost_usd": stage_a_tot_cost,
                "stage_b_total_cost_usd": stage_b_tot_cost,
                "total_cost_usd": round(stage_a_tot_cost + stage_b_tot_cost, 6),
                "stage_a_length_truncations": stage_a_trunc,
                "stage_b_length_truncations": stage_b_trunc,
            },
            "missions": missions,
        }
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return payload
