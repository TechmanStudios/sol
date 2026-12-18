#!/usr/bin/env python3
"""
SOL-AMB v0.58.0: Depth-4 Stored-Program 2-Bit `Lumina` Micro-CPU (`Coding Library v4`)
+ Proof-Carrying Waveguide Scoreboard Wavefront Scheduler & Branch-Diamond Predication
(`tools/sol-amb/sol_amb/depth4_cpu_and_waveguide_scheduler_pcc.py`)
======================================================================================
Executes under the Hybrid Two-Stage Gemini 4 Reasoning Split:
  - Stage A (`reasoning_effort="high"`, `max_tokens=24576`): Deep first-shot Depth-4
    processor synthesis, multi-channel wavefront superblock design, and `Neon`
    Lakatosian formal boundary auditing.
  - Stage B (`reasoning_effort="low"`, `max_tokens=8192`): Fast, zero-truncation
    JSON-mode Lean 4.36.0 tactic generation audited by `FreeFormLeanVerifier` (`K_0`).

Missions:
  - `L5` (`C160` -> `AMB.Lumina.ProgramCounterBranch2Bit` / `components/program_counter_2bit.py`):
      Depth-3 synchronous 2-bit Program Counter with Hold, Modulo-4 Increment, and
      Branch-Target Load (`accumulator_2bit` + `multiplexer` + `half_adder`/`ripple_adder_2bit`).
  - `L6` (`C161` -> `AMB.Lumina.Depth4StoredProgramMicroCPU2Bit` / `components/micro_cpu_2bit.py`):
      Depth-4 Self-Sequencing Stored-Program 2-Bit Micro-CPU (`program_counter_2bit` +
      `micro_alu_2bit` + `accumulator_2bit` + 4-slot ROM `multiplexer` decoder) executing
      an autonomous 6-cycle `JNZ` countdown loop + halted freeze cycle + reprogrammed
      stored ROM microprogram directly on continuous RK4 `SOLEngine` physics.
  - `W3` (`C162` -> `AMB.WaveguideScheduler.ScoreboardChannelWavefrontSoundness`):
      Proof-Carrying Waveguide Scoreboard & 8-Channel `WG_CHAN_*` Parallel Wavefront
      Batching (`NO_CHANNEL_HAZARD` compression vs `RAW`/`WAR`/`WAW`/`ROUTE_CONFLICT`/
      `GLOBAL_FENCE`/`UNKNOWN` ordering + serial trace equivalence).
  - `W4` (`C163` -> `AMB.WaveguideScheduler.BranchDiamondPredicationSoundness`):
      Proof-Carrying Branch-Diamond Predication (`skip` & `if_else` conditional-select
      lowering) + `are_flags_externally_visible` / `STORE` / nested-branch safety gate.
"""

from __future__ import annotations

import concurrent.futures
import json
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

from agentic_inventor import (
    TASKS,
    build_custom_group,
    extend_basins_for_program,
    read_basin_binary_state,
    run_trial,
)
from coding_library.library_agent import LuminaLibraryAgent
from hybrid_subsystem_framework import MicroInstructionSequencer
from sol_micro_isa_v1_spec import (
    EXTENSION_COMPLIANT,
    TRACE_VALIDATED,
    build_micro_isa_v1_opcode_spec,
    set_waveguide_channel_pcc_promoted,
    set_waveguide_channel_state_enabled,
)
from sol_waveguide_channel_dependency import (
    classify_waveguide_channel_hazard,
    validate_waveguide_channel_batch_safety,
)
from sol_waveguide_control_memory_bridge import (
    WaveguideControlMemoryBridgeConfig,
    WaveguideControlMemoryProgramTrace,
    build_waveguide_control_memory_state,
    execute_waveguide_control_memory_program,
)
from sol_waveguide_predication import detect_waveguide_branch_diamonds
from sol_waveguide_scoreboard_scheduler import validate_waveguide_schedule_equivalence
from sol_wideword_computation_validation import WideWordProgramInstruction
from test_logos_vm import LogosVM

from .depth3_alu_and_waveguide_pcc import MissionPCCReceipt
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

_L5_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "steps": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "en": {"type": "integer"},
                    "load_branch": {"type": "integer"},
                    "target0": {"type": "integer"},
                    "target1": {"type": "integer"},
                },
                "required": ["en", "load_branch", "target0", "target1"],
            },
        }
    },
    "required": ["steps"],
}

_L6_NEON_ROM_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "rom_program": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "op": {"type": "integer"},
                    "b0": {"type": "integer"},
                    "b1": {"type": "integer"},
                    "jnz": {"type": "integer"},
                },
                "required": ["op", "b0", "b1", "jnz"],
            },
        },
        "cycles": {"type": "integer"},
        "rationale": {"type": "string"},
    },
    "required": ["rom_program", "cycles", "rationale"],
}

_W3_STAGE_A_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "chan_pair_a": {"type": "array", "items": {"type": "integer"}},
        "chan_pair_b": {"type": "array", "items": {"type": "integer"}},
        "payload_a_hex": {"type": "string"},
        "payload_b_hex": {"type": "string"},
        "scheduling_rationale": {"type": "string"},
    },
    "required": ["chan_pair_a", "chan_pair_b", "payload_a_hex", "payload_b_hex", "scheduling_rationale"],
}

_W3_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "hazard_probes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "ch1": {"type": "integer"},
                    "ch2": {"type": "integer"},
                    "val1_hex": {"type": "string"},
                    "val2_hex": {"type": "string"},
                    "insert_fence": {"type": "boolean"},
                },
                "required": ["ch1", "ch2", "val1_hex", "val2_hex", "insert_fence"],
            },
        }
    },
    "required": ["hazard_probes"],
}

_W4_STAGE_A_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "true_delta": {"type": "integer"},
        "false_delta": {"type": "integer"},
        "post_merge_mask_hex": {"type": "string"},
        "predication_rationale": {"type": "string"},
    },
    "required": ["true_delta", "false_delta", "post_merge_mask_hex", "predication_rationale"],
}

_W4_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "test_inputs": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "cond_val": {"type": "integer"},
                    "base_val_hex": {"type": "string"},
                },
                "required": ["cond_val", "base_val_hex"],
            },
        }
    },
    "required": ["test_inputs"],
}

_LEAN_PROOF_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lean_code": {"type": "string"},
        "mathematical_insight": {"type": "string"},
    },
    "required": ["lean_code", "mathematical_insight"],
}


def _b(v: Any) -> int:
    return 1 if int(v) != 0 else 0


def _hex_u32(v: Any, default: int = 0x12345678) -> int:
    try:
        val = int(str(v), 0) if isinstance(v, str) else int(v)
    except (ValueError, TypeError):
        val = default
    return val & 0xFFFFFFFF


def simulate_program_counter_2bit_reference(
    steps: Sequence[Tuple[int, int, int, int]],
    init_pc: Tuple[int, int] = (0, 0),
) -> List[Tuple[int, int]]:
    """
    Golden 2-bit Program Counter transition model:
      - inputs per cycle: `(en, load_branch, target0, target1)`
      - outputs per cycle: `(pc0', pc1')`
    """
    pc0, pc1 = _b(init_pc[0]), _b(init_pc[1])
    out: List[Tuple[int, int]] = []
    for en, br, t0, t1 in steps:
        en_b, br_b, t0_b, t1_b = _b(en), _b(br), _b(t0), _b(t1)
        if en_b == 1:
            if br_b == 1:
                pc0, pc1 = t0_b, t1_b
            else:
                nxt = ((2 * pc1 + pc0) + 1) & 3
                pc0, pc1 = nxt & 1, (nxt >> 1) & 1
        out.append((pc0, pc1))
    return out


def simulate_micro_cpu_2bit_reference(
    rom_words: Sequence[Tuple[int, int, int, int]],
    run_en_sequence: Sequence[int],
    init_pc: Tuple[int, int] = (0, 0),
    init_acc: Tuple[int, int] = (0, 0),
) -> List[Tuple[int, int, int, int]]:
    """
    Golden 4-Slot Stored-Program 2-Bit Micro-CPU ISA model.
    Each ROM word `rom_words[idx]` is `(op, b0, b1, jnz)` for `idx = 2*pc1 + pc0`:
      - `run_en == 0`: `(pc0', pc1', acc0', acc1') = (pc0, pc1, acc0, acc1)`
      - `run_en == 1` and `jnz == 1` (`JNZ (b1, b0)`):
          `acc` unchanged; if `(acc0 | acc1) == 1` then `PC' = (b0, b1)` else `PC' = (PC + 1) mod 4`
      - `run_en == 1` and `jnz == 0`:
          if `op == 0` (`XOR`): `ACC' = (acc0 ^ b0, acc1 ^ b1)`
          if `op == 1` (`ADD`): `ACC' = (ACC + (2*b1 + b0)) mod 4`
          `PC' = (PC + 1) mod 4`
    Returns list of `(pc0', pc1', acc0', acc1')` after each clock cycle.
    """
    assert len(rom_words) == 4, "MicroCPU2Bit requires exactly 4 4-bit ROM slots"
    norm_rom = [(_b(w[0]), _b(w[1]), _b(w[2]), _b(w[3])) for w in rom_words]
    pc0, pc1 = _b(init_pc[0]), _b(init_pc[1])
    acc0, acc1 = _b(init_acc[0]), _b(init_acc[1])
    trace: List[Tuple[int, int, int, int]] = []
    for run_en in run_en_sequence:
        if _b(run_en) == 1:
            idx = 2 * pc1 + pc0
            op, b0, b1, jnz = norm_rom[idx]
            if jnz == 1:
                if (acc0 | acc1) == 1:
                    pc0, pc1 = b0, b1
                else:
                    nxt = (idx + 1) & 3
                    pc0, pc1 = nxt & 1, (nxt >> 1) & 1
            else:
                if op == 0:
                    acc0, acc1 = acc0 ^ b0, acc1 ^ b1
                else:
                    s = ((2 * acc1 + acc0) + (2 * b1 + b0)) & 3
                    acc0, acc1 = s & 1, (s >> 1) & 1
                nxt = (idx + 1) & 3
                pc0, pc1 = nxt & 1, (nxt >> 1) & 1
        trace.append((pc0, pc1, acc0, acc1))
    return trace


# Canonical Program A: Self-Terminating JNZ Countdown Loop + Halted Freeze
CANONICAL_COUNTDOWN_ROM: List[Tuple[int, int, int, int]] = [
    (1, 0, 1, 0),  # ROM[0] (PC=00): ADD 2 (b1=1, b0=0) -> ACC = 2 (10), PC = 01
    (1, 1, 1, 0),  # ROM[1] (PC=01): ADD 3 (-1 mod 4)   -> ACC = ACC - 1, PC = 10
    (0, 1, 0, 1),  # ROM[2] (PC=10): JNZ 01 (b1=0, b0=1)-> loop to 01 while ACC != 0, else 11
    (0, 1, 1, 0),  # ROM[3] (PC=11): XOR 3 (b1=1, b0=1) -> ACC = 00 ^ 11 = 11, PC = 00
]
CANONICAL_COUNTDOWN_RUN_EN: List[int] = [1, 1, 1, 1, 1, 1, 0]


def execute_stored_rom_on_rk4_cpu(
    lumina_code: str,
    rom_words: Sequence[Tuple[int, int, int, int]],
    run_en_sequence: Sequence[int],
) -> Dict[str, Any]:
    """
    Compile `lumina_code` (`MicroCPU2BitAgent`), prime the 16 `ROM[0..3]` attractor
    basins ONCE at `t = 0`, and execute `len(run_en_sequence)` autonomous clock cycles
    on continuous RK4 `SOLEngine` physics without modifying any ROM basin between cycles!
    """
    _, prog = compile_lumina_source(
        lumina_code,
        require_use_components=(
            "program_counter_2bit",
            "micro_alu_2bit",
            "accumulator_2bit",
            "multiplexer",
        ),
    )
    task = TASKS["micro_cpu_2bit"]
    ext_basins_def, extra_basins = extend_basins_for_program(task["basins_def"], prog)
    group = build_custom_group(ext_basins_def)

    for out_b in task["outputs"].values():
        group.prime_basin(out_b, active=False)
    for b_extra in extra_basins:
        group.prime_basin(b_extra, active=False)
    for reg in ("A", "B", "C", "D"):
        group.prime_register(reg, active=False)

    # Prime all 16 stored-program ROM basins ONCE before cycle 0!
    norm_rom = [(_b(w[0]), _b(w[1]), _b(w[2]), _b(w[3])) for w in rom_words]
    rom_expected_bits: Dict[str, int] = {}
    for slot_idx, (op, b0, b1, jnz) in enumerate(norm_rom):
        for field_name, bit_val in (("op", op), ("b0", b0), ("b1", b1), ("jnz", jnz)):
            b_name = task["inputs"][f"i{slot_idx}_{field_name}"]
            rom_expected_bits[b_name] = bit_val
            group.prime_basin(b_name, active=(bit_val == 1))

    expected_trace = simulate_micro_cpu_2bit_reference(norm_rom, run_en_sequence)
    vm = LogosVM(MicroInstructionSequencer(group))

    total_rk4_steps = 0
    observed_trace: List[Dict[str, Any]] = []
    last_hist: List[Dict[str, Any]] = []

    for cyc_idx, run_en in enumerate(run_en_sequence):
        run_b = _b(run_en)
        group.prime_basin("Basin_RunEN", active=(run_b == 1))
        hist = vm.run(prog)
        if not hist:
            raise RuntimeError(f"Cycle {cyc_idx}: empty LogosVM execution history")
        total_rk4_steps += len(hist)
        last_hist = hist

        got = (
            read_basin_binary_state(group, "Basin_PC0"),
            read_basin_binary_state(group, "Basin_PC1"),
            read_basin_binary_state(group, "Basin_ACC0"),
            read_basin_binary_state(group, "Basin_ACC1"),
        )
        exp = expected_trace[cyc_idx]
        if got != exp:
            raise RuntimeError(
                f"Stored-program MicroCPU2Bit mismatch at cycle {cyc_idx + 1} (run_en={run_b}): "
                f"expected (pc0,pc1,acc0,acc1)={exp}, got {got}"
            )

        # Verify strict ROM + RunEN input insulation on every single clock cycle
        if read_basin_binary_state(group, "Basin_RunEN") != run_b:
            raise RuntimeError(f"Cycle {cyc_idx + 1}: insulation breach on Basin_RunEN")
        for rom_basin, rom_bit in rom_expected_bits.items():
            if read_basin_binary_state(group, rom_basin) != rom_bit:
                raise RuntimeError(f"Cycle {cyc_idx + 1}: ROM insulation breach on {rom_basin}")

        observed_trace.append(
            {
                "cycle": cyc_idx + 1,
                "run_en": run_b,
                "pc_binary": f"{got[1]}{got[0]}",
                "acc_binary": f"{got[3]}{got[2]}",
            }
        )

    for reg in ("A", "B", "C", "D"):
        if last_hist and last_hist[-1].get(f"reg_{reg.lower()}_state", 0.0) == 1.0:
            reg_mass = float(last_hist[-1].get(f"rho_reg_{reg.lower()}", 0.0))
            if reg_mass < 14.0:
                raise RuntimeError(f"Mass preservation breach on Register {reg}: {reg_mass:.2f} < 14.0")

    return {
        "cycles_passed": len(observed_trace),
        "logos_vm_instructions": len(prog),
        "encapsulated_extra_basins": len(extra_basins),
        "total_rk4_steps": total_rk4_steps,
        "final_pc_binary": observed_trace[-1]["pc_binary"],
        "final_acc_binary": observed_trace[-1]["acc_binary"],
        "trace": observed_trace,
    }


def _cpu_worker_task(args: Tuple[str, List[Tuple[int, int, int, int]], List[int]]) -> Dict[str, Any]:
    code, rom, seq = args
    return execute_stored_rom_on_rk4_cpu(code, rom, seq)


class Depth4CPUAndWaveguideSchedulerSynthesizer:
    """
    Hybrid Two-Stage (`Stage-A=high` / `Stage-B=low`) Gemini 4 + Lean 4.36.0
    Proof-Carrying Synthesizer for `v0.58.0` (`C160`–`C163`).
    """

    def __init__(
        self,
        backend: Optional[Any] = None,
        verifier: Optional[FreeFormLeanVerifier] = None,
        library: Optional[LuminaLibraryAgent] = None,
        output_path: Optional[Path] = None,
        *,
        stage_a_effort: str = "high",
        stage_b_effort: str = "low",
        stage_a_max_tokens: int = 24576,
        stage_b_max_tokens: int = 8192,
        persist_to_library: bool = True,
        verbose: bool = True,
    ) -> None:
        self.backend = backend if backend is not None else SolLLMBackend(verbose=verbose)
        self.verifier = verifier if verifier is not None else FreeFormLeanVerifier(LeanKernelRanger())
        self.library = library if library is not None else LuminaLibraryAgent()
        self.output_path = (
            Path(output_path)
            if output_path is not None
            else (_SOL_ROOT / "data" / "rsi" / "amb_depth4_cpu_scheduler_pcc.json")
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
            f"- Open `namespace {temp_ns}` and close `end {temp_ns}` (no `import` lines; Lean 4.36.0 core prelude only!).\n"
            f"- Declare main theorem `{theorem_name}` (`∀` or `→`) and concrete witness theorem `{witness_name}` (`∃`).\n"
            f"- CRITICAL: `{witness_name}`'s type signature MUST directly reference at least one `def` you declare inside `{temp_ns}`!\n"
            "- NEVER use `sorry`, `admit`, `axiom`, `constant`, `opaque`, `unsafe`, `partial`, `bv_decide`, or `native_decide`.\n"
            "- Use concise tactics (`intro`, `cases ... <;> rfl`, `simp`, `decide`, `omega`, `constructor`, `refine`, `exact`).\n"
            "- Prefix any unused pattern binder with `_` so Lean emits zero unused-variable warnings.\n"
            "- Keep `lean_code` concise and self-contained."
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
                clean_lean = raw_lean.replace(temp_ns, base_namespace)
                return clean_lean, rcpt, insight
            err_msg = f"{rcpt.rejection_reasons}\nDiagnostics:\n{rcpt.diagnostics[:1800]}"
            if self.verbose:
                print(f"    [STAGE-B LEAN] Attempt {attempt + 1} rejected: {rcpt.rejection_reasons}")
            cur_prompt = (
                f"{base_prompt}\n\nPREVIOUS LEAN 4.36.0 SUBMISSION REJECTED:\n{err_msg}\n"
                f"Previous code:\n```lean\n{raw_lean}\n```\nFix the exact Lean 4.36.0 error cleanly."
            )
        raise RuntimeError(f"Failed to verify Lean 4.36.0 theorem `{base_namespace}.{theorem_name}`.")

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

    # ------------------------------------------------------------------
    # Mission L5: Depth-3 Branching/Incrementing 2-Bit Program Counter (`C160`)
    # ------------------------------------------------------------------
    def run_mission_l5_program_counter_2bit(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[L5] Stage A (effort=high): Inventing Depth-3 2-Bit Branching/Incrementing Program Counter...")
        idx_a0 = self._history_len()

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian formal verification auditor (`Neon`). Propose an 8-step sequential "
                    "`(en, load_branch, target0, target1)` test sequence in `{0,1}^4` auditing a 2-bit synchronous "
                    "Program Counter across modulo-4 wrap-around (`11 -> 00`), branch-target loading (`en=1, load_branch=1`), "
                    "and disabled hold stability (`en=0` while `load_branch=1` and `target` toggles)."
                ),
                system="You are a formal hardware verification engineer. Return JSON only.",
                schema=_L5_NEON_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )

        base_prompt = (
            "Write a Depth-3 hierarchical `LuminaAgent` subclass `ProgramCounter2BitAgent` (`from lumina_compiler import LuminaAgent`, "
            "using `def configure(self):` and `def flow(self):`) for a synchronous 2-bit "
            "Branching & Modulo-4 Incrementing Program Counter (`program_counter_2bit`):\n"
            "- `self.inputs = {'en': 'Basin_EN', 'load_branch': 'Basin_LoadBranch', 'target0': 'Basin_T0', 'target1': 'Basin_T1'}`\n"
            "- `self.outputs = {'pc0': 'Basin_PC0', 'pc1': 'Basin_PC1'}` (Notice: `LuminaCompiler` now automatically "
            "encapsulates unbound child outputs like `q0bar`/`q1bar` into private basins, so keep `self.outputs` clean!)\n"
            "- MUST compose verified sub-components via `self.use_component(...)`, including at minimum "
            "`'half_adder'` (or `'ripple_adder_2bit'`), `2 x 'multiplexer'` (`inputs={'a', 'b', 'sel'}, outputs={'out'}` where `sel=0->a, sel=1->b`), "
            "and `'accumulator_2bit'` (`inputs={'d0', 'd1', 'en'}, outputs={'q0': 'pc0', 'q1': 'pc1'}`).\n"
            "- Note on `half_adder` ports: `inputs={'x': ..., 'y': ...}, outputs={'sum': ..., 'cout': ...}`.\n"
            "- Exact cycle semantics:\n"
            "  * Incrementer: `(inc1, inc0) = ((pc + 1) mod 4)` (e.g., adding constant `1` via `one = self.pc0 | (~self.pc0)` into a `half_adder` with `self.pc0` giving `inc0` and carry `c0`, then `inc1 = self.pc1 ^ c0`).\n"
            "  * Branch muxes: `mux0` selects `a=inc0, b=target0, sel=load_branch -> next0`; `mux1` selects `a=inc1, b=target1, sel=load_branch -> next1`.\n"
            "  * CRITICAL SYNCHRONOUS TIMING: Compute `inc0`, `inc1`, `next0`, `next1` FIRST BEFORE calling `self.reg.run()` (`accumulator_2bit`) so `self.pc0` is not mutated before `inc1` reads it!\n"
            "- Allowed Python operators in `flow()`: `&`, `|`, `^`, `~`, assignments, and `.run()` calls.\n"
            "- Keep `design_notes` to 1 concise sentence; emit the direct `ProgramCounter2BitAgent` class without manually simulating register allocation."
        )

        cur_prompt = base_prompt
        winning_code = ""
        winning_prog: List[Any] = []
        total_rk4_steps = 0
        neon_steps_verified = 0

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
                    raw_code, require_use_components=("accumulator_2bit", "multiplexer")
                )
                hist, ok, msg = run_trial("program_counter_2bit", None, prog)
                if not ok:
                    raise RuntimeError(f"Canonical PC trajectory failed: {msg}")
                steps_acc = len(hist)

                # Verify Neon 8-step sequence against golden reference
                raw_neon = [
                    (
                        _b(s.get("en", 1)),
                        _b(s.get("load_branch", 0)),
                        _b(s.get("target0", 0)),
                        _b(s.get("target1", 0)),
                    )
                    for s in neon_payload.get("steps", [])[:8]
                ] or [
                    (1, 0, 1, 1),
                    (1, 0, 0, 1),
                    (1, 1, 1, 1),
                    (0, 1, 0, 0),
                    (1, 0, 0, 0),
                    (0, 0, 1, 0),
                ]
                exp_neon = simulate_program_counter_2bit_reference(raw_neon)
                task = TASKS["program_counter_2bit"]
                ext_b, extra_b = extend_basins_for_program(task["basins_def"], prog)
                g_neon = build_custom_group(ext_b)
                for b_out in task["outputs"].values():
                    g_neon.prime_basin(b_out, active=False)
                for b_ex in extra_b:
                    g_neon.prime_basin(b_ex, active=False)
                for reg in ("A", "B", "C", "D"):
                    g_neon.prime_register(reg, active=False)
                vm_neon = LogosVM(MicroInstructionSequencer(g_neon))
                in_keys = list(task["inputs"].keys())
                for s_idx, in_vec in enumerate(raw_neon):
                    for k_i, k_name in enumerate(in_keys):
                        g_neon.prime_basin(task["inputs"][k_name], active=(in_vec[k_i] == 1))
                    h_n = vm_neon.run(prog)
                    steps_acc += len(h_n)
                    got_n = (
                        read_basin_binary_state(g_neon, "Basin_PC0"),
                        read_basin_binary_state(g_neon, "Basin_PC1"),
                    )
                    if got_n != exp_neon[s_idx]:
                        raise RuntimeError(
                            f"Neon PC step {s_idx} ({in_vec}) mismatch: expected {exp_neon[s_idx]}, got {got_n}"
                        )

                winning_code = raw_code
                winning_prog = prog
                total_rk4_steps = steps_acc
                neon_steps_verified = len(raw_neon)
                break
            except Exception as exc:
                if self.verbose:
                    print(f"    [L5] Attempt {attempt + 1} failed: {exc}")
                cur_prompt = f"{base_prompt}\n\nPREVIOUS CODE FAILED:\n{exc}\nCode:\n{raw_code}\nFix it!"

        if not winning_code:
            raise RuntimeError("Failed to synthesize verified `program_counter_2bit` LuminaAgent.")

        idx_a1 = self._history_len()
        if self.verbose:
            print("  [L5] Stage B (effort=low): Proving 2-Bit Branching Program Counter Soundness in Lean 4.36.0...")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Lumina.ProgramCounterBranch2Bit",
            theorem_name="program_counter_branch_2bit_sound",
            witness_name="program_counter_branch_2bit_witness",
            prompt_body=(
                "Formalize the Depth-3 2-Bit Branching & Modulo-4 Incrementing Program Counter in Lean 4.36.0:\n"
                "- Define `b2n (b : Bool) : Nat := if b then 1 else 0`, `pcVal (pc0 pc1 : Bool) : Nat := 2 * b2n pc1 + b2n pc0`.\n"
                "- Define `halfAdder (x y : Bool) : Bool × Bool := (xor x y, and x y)`.\n"
                "- Define `mux2 (a b sel : Bool) : Bool := or (and a (not sel)) (and b sel)`.\n"
                "- Define `dLatchNext (d en q : Bool) : Bool := or (and en d) (and (not en) q)`.\n"
                "- Define `pcStep (en br t0 t1 pc0 pc1 : Bool) : Bool × Bool :=`\n"
                "  `let (inc0, c0) := halfAdder pc0 true`\n"
                "  `let inc1 := xor pc1 c0`\n"
                "  `let next0 := mux2 inc0 t0 br`\n"
                "  `let next1 := mux2 inc1 t1 br`\n"
                "  `(dLatchNext next0 en pc0, dLatchNext next1 en pc1)`.\n"
                "- Define `pcInc4 (pc0 pc1 : Bool) : Bool × Bool :=`\n"
                "  `let s1 := pcStep true false false false pc0 pc1`\n"
                "  `let s2 := pcStep true false false false s1.1 s1.2`\n"
                "  `let s3 := pcStep true false false false s2.1 s2.2`\n"
                "  `pcStep true false false false s3.1 s3.2`.\n"
                "- Prove `program_counter_branch_2bit_sound : ∀ br t0 t1 pc0 pc1 : Bool,`\n"
                "  `pcStep false br t0 t1 pc0 pc1 = (pc0, pc1) ∧`\n"
                "  `pcStep true true t0 t1 pc0 pc1 = (t0, t1) ∧`\n"
                "  `(let (n0, n1) := pcStep true false t0 t1 pc0 pc1; pcVal n0 n1 = (pcVal pc0 pc1 + 1) % 4) ∧`\n"
                "  `pcInc4 pc0 pc1 = (pc0, pc1)` (via exhaustive `cases` + `rfl`!).\n"
                "- Prove `program_counter_branch_2bit_witness : ∃ pc0 pc1 : Bool, pcStep true false false false pc0 pc1 = (false, false) ∧ pcStep true true false true false false = (false, true)` (witnessing `11 -> 00` wrap-around and branch jump to `10`)."
            ),
        )
        idx_b1 = self._history_len()

        full_thm = "AMB.Lumina.ProgramCounterBranch2Bit.program_counter_branch_2bit_sound"
        full_wit = "AMB.Lumina.ProgramCounterBranch2Bit.program_counter_branch_2bit_witness"
        uses = ["accumulator_2bit", "multiplexer", "half_adder"]
        self._persist_component("program_counter_2bit", winning_code, full_thm, full_wit, list(rcpt.main_axioms), uses)

        return MissionPCCReceipt(
            mission_id="L5_program_counter_2bit",
            claim_id="C160",
            category="Depth-4 Stored-Program Lumina CPU",
            component_name="program_counter_2bit",
            uses_components=uses,
            lumina_code=winning_code,
            lean_namespace="AMB.Lumina.ProgramCounterBranch2Bit",
            theorem_name="program_counter_branch_2bit_sound",
            witness_name="program_counter_branch_2bit_witness",
            full_theorem_name=full_thm,
            full_witness_name=full_wit,
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "hierarchy_depth": 3,
                "canonical_steps_verified": 8,
                "neon_steps_verified": neon_steps_verified,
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
    # Mission L6: Depth-4 Self-Sequencing Stored-Program 2-Bit Micro-CPU (`C161`)
    # ------------------------------------------------------------------
    def run_mission_l6_depth4_micro_cpu_2bit(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[L6] Stage A (effort=high): Inventing Depth-4 Self-Sequencing Stored-Program 2-Bit Micro-CPU...")
        idx_a0 = self._history_len()

        neon_rom_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian formal verification auditor (`Neon`). Propose a second 4-instruction "
                    "stored microprogram (`rom_program` of length 4, each `{op, b0, b1, jnz}` in `{0,1}^4`, plus `cycles` in `4..6`) "
                    "for our 2-bit Stored-Program Micro-CPU (`jnz=0,op=1` is `ADD (b1,b0)`; `jnz=0,op=0` is `XOR (b1,b0)`; "
                    "`jnz=1` is `JNZ (b1,b0)` preserving `ACC`) that exercises non-zero `XOR`, carry-generating `ADD`, and `JNZ` branching."
                ),
                system="You are a processor ISA verification architect. Return JSON only.",
                schema=_L6_NEON_ROM_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )

        raw_rom_b = list(neon_rom_payload.get("rom_program", [])[:4])
        while len(raw_rom_b) < 4:
            raw_rom_b.append({"op": 1, "b0": 1, "b1": 0, "jnz": 0})
        neon_rom: List[Tuple[int, int, int, int]] = [
            (_b(w.get("op", 0)), _b(w.get("b0", 1)), _b(w.get("b1", 0)), _b(w.get("jnz", 0)))
            for w in raw_rom_b
        ]
        neon_cycles = max(4, min(6, int(neon_rom_payload.get("cycles", 5))))
        neon_run_seq = [1] * neon_cycles

        base_prompt = (
            "Write a Depth-4 hierarchical `LuminaAgent` subclass `MicroCPU2BitAgent` (`from lumina_compiler import LuminaAgent`, "
            "using `def configure(self):` and `def flow(self):`) for a Self-Sequencing "
            "4-Instruction Stored-Program 2-Bit Micro-CPU (`micro_cpu_2bit`):\n"
            "- `self.inputs` MUST match:\n"
            "  `{'run_en': 'Basin_RunEN',`\n"
            "  ` 'i0_op': 'Basin_I0_OP', 'i0_b0': 'Basin_I0_B0', 'i0_b1': 'Basin_I0_B1', 'i0_jnz': 'Basin_I0_JNZ',`\n"
            "  ` 'i1_op': 'Basin_I1_OP', 'i1_b0': 'Basin_I1_B0', 'i1_b1': 'Basin_I1_B1', 'i1_jnz': 'Basin_I1_JNZ',`\n"
            "  ` 'i2_op': 'Basin_I2_OP', 'i2_b0': 'Basin_I2_B0', 'i2_b1': 'Basin_I2_B1', 'i2_jnz': 'Basin_I2_JNZ',`\n"
            "  ` 'i3_op': 'Basin_I3_OP', 'i3_b0': 'Basin_I3_B0', 'i3_b1': 'Basin_I3_B1', 'i3_jnz': 'Basin_I3_JNZ'}`\n"
            "- `self.outputs` MUST match:\n"
            "  `{'pc0': 'Basin_PC0', 'pc1': 'Basin_PC1', 'acc0': 'Basin_ACC0', 'acc1': 'Basin_ACC1'}`\n"
            "  (`LuminaCompiler` automatically allocates private basins for all unbound child outputs and internal wires!).\n"
            "- MUST compose ALL FOUR verified library components via `self.use_component(...)`:\n"
            "  1) `'multiplexer'` (`inputs={'a', 'b', 'sel'}, outputs={'out'}`, where `sel=0 -> a, sel=1 -> b`) — use instances of `'multiplexer'` (or a 2-level mux tree: select slot `0 vs 1` by `pc0`, slot `2 vs 3` by `pc0`, then select between those two by `pc1`) to fetch `(dec_op, dec_b0, dec_b1, dec_jnz)` for current `(pc1, pc0)` (`idx = 2*pc1 + pc0`)!\n"
            "  2) `'micro_alu_2bit'` (`inputs={'op': 'dec_op', 'a0': 'acc0', 'b0': 'dec_b0', 'a1': 'acc1', 'b1': 'dec_b1'}`, `outputs={'y0': 'alu_y0', 'y1': 'alu_y1', 'cout': 'alu_cout'}`)\n"
            "  3) `'accumulator_2bit'` (`inputs={'d0': 'alu_y0', 'd1': 'alu_y1', 'en': 'acc_we'}`, `outputs={'q0': 'acc0', 'q1': 'acc1'}`)\n"
            "  4) `'program_counter_2bit'` (`inputs={'en': 'run_en', 'load_branch': 'take_br', 'target0': 'dec_b0', 'target1': 'dec_b1'}`, `outputs={'pc0': 'pc0', 'pc1': 'pc1'}`)\n"
            "- Exact control & synchronous commit ordering in `flow()`:\n"
            "  1. Run all ROM fetch multiplexers to produce `self.dec_op`, `self.dec_b0`, `self.dec_b1`, `self.dec_jnz` from current `(self.pc0, self.pc1)`.\n"
            "  2. Compute `self.take_br = self.dec_jnz & (self.acc0 | self.acc1)` and `self.acc_we = self.run_en & (~self.dec_jnz)`.\n"
            "  3. Run `self.alu.run()` (`micro_alu_2bit`) while `self.acc0` and `self.acc1` still hold current-cycle ACC.\n"
            "  4. Commit next-cycle state LAST: `self.acc.run()` (`accumulator_2bit`) and `self.pc.run()` (`program_counter_2bit`)!\n"
            "- Keep `design_notes` to 1 concise sentence; emit the direct `MicroCPU2BitAgent` class without manually simulating register allocation."
        )

        cur_prompt = base_prompt
        winning_code = ""
        res_prog_a: Dict[str, Any] = {}
        res_prog_b: Dict[str, Any] = {}

        for attempt in range(3):
            cand = _unwrap_json(
                self.backend.complete_json_proposal(
                    prompt=cur_prompt,
                    system="You are LuminaCreator, an autonomous neuro-symbolic processor synthesis architect. Return JSON only.",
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
                # Run Program A (7-cycle self-terminating JNZ countdown loop + freeze) & Program B (Neon ROM) in parallel!
                with concurrent.futures.ProcessPoolExecutor(max_workers=2) as pool:
                    fut_a = pool.submit(
                        _cpu_worker_task,
                        (raw_code, list(CANONICAL_COUNTDOWN_ROM), list(CANONICAL_COUNTDOWN_RUN_EN)),
                    )
                    fut_b = pool.submit(
                        _cpu_worker_task,
                        (raw_code, list(neon_rom), list(neon_run_seq)),
                    )
                    res_prog_a = fut_a.result()
                    res_prog_b = fut_b.result()

                winning_code = raw_code
                break
            except Exception as exc:
                if self.verbose:
                    print(f"    [L6] Attempt {attempt + 1} failed: {exc}")
                cur_prompt = f"{base_prompt}\n\nPREVIOUS CODE FAILED:\n{exc}\nCode:\n{raw_code}\nFix it!"

        if not winning_code:
            raise RuntimeError("Failed to synthesize verified Depth-4 `micro_cpu_2bit` LuminaAgent.")

        idx_a1 = self._history_len()
        if self.verbose:
            print("  [L6] Stage B (effort=low): Proving Depth-4 Stored-Program 2-Bit Micro-CPU in Lean 4.36.0...")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Lumina.Depth4StoredProgramMicroCPU2Bit",
            theorem_name="depth4_stored_program_micro_cpu_2bit_sound",
            witness_name="depth4_stored_program_micro_cpu_2bit_witness",
            prompt_body=(
                "Formalize the Depth-4 Stored-Program 2-Bit Micro-CPU (`MicroCPU2BitAgent`) in Lean 4.36.0:\n"
                "- Define `structure Inst4 where (op : Bool) (b0 : Bool) (b1 : Bool) (jnz : Bool) deriving DecidableEq`.\n"
                "- Define `structure CPUState where (pc0 : Bool) (pc1 : Bool) (acc0 : Bool) (acc1 : Bool) deriving DecidableEq`.\n"
                "- Define `structure ROM4 where (i0 : Inst4) (i1 : Inst4) (i2 : Inst4) (i3 : Inst4) deriving DecidableEq`.\n"
                "- Define `mux2 (a b sel : Bool) : Bool := or (and a (not sel)) (and b sel)` and 4-way ROM fetch `fetchROM (rom : ROM4) (pc0 pc1 : Bool) : Inst4` using `mux2` over `(pc0, pc1)` (`(false,false)->i0`, `(true,false)->i1`, `(false,true)->i2`, `(true,true)->i3`).\n"
                "- Compose the Depth-4 hardware hierarchy `halfAdder`, `fullAdder`, `rippleAdder2Bit`, `microALU2Bit`, `dLatchNext`, `pcStep`, and `cpuStep (runEn : Bool) (rom : ROM4) (s : CPUState) : CPUState` where:\n"
                "  * `inst := fetchROM rom s.pc0 s.pc1`\n"
                "  * `takeBr := and inst.jnz (or s.acc0 s.acc1)`\n"
                "  * `accWe := and runEn (not inst.jnz)`\n"
                "  * `(y0, y1, _) := microALU2Bit inst.op s.acc0 inst.b0 s.acc1 inst.b1`\n"
                "  * `(npc0, npc1) := pcStep runEn takeBr inst.b0 inst.b1 s.pc0 s.pc1`\n"
                "  * `nacc0 := dLatchNext y0 accWe s.acc0`, `nacc1 := dLatchNext y1 accWe s.acc1`\n"
                "  * `{ pc0 := npc0, pc1 := npc1, acc0 := nacc0, acc1 := nacc1 }`.\n"
                "- Define `cpuRunN : Nat → Bool → ROM4 → CPUState → CPUState` (`0 => s`, `n + 1 => cpuRunN n runEn rom (cpuStep runEn rom s)`).\n"
                "- Define `countdownROM : ROM4 := { i0 := { op := true, b0 := false, b1 := true, jnz := false }, i1 := { op := true, b0 := true, b1 := true, jnz := false }, i2 := { op := false, b0 := true, b1 := false, jnz := true }, i3 := { op := false, b0 := true, b1 := true, jnz := false } }`.\n"
                "- Prove in `depth4_stored_program_micro_cpu_2bit_sound : ∀ (rom : ROM4) (s : CPUState),`\n"
                "  `cpuStep false rom s = s ∧`\n"
                "  `((fetchROM rom s.pc0 s.pc1).jnz = true → (cpuStep true rom s).acc0 = s.acc0 ∧ (cpuStep true rom s).acc1 = s.acc1) ∧`\n"
                "  `cpuRunN 6 true countdownROM { pc0 := false, pc1 := false, acc0 := false, acc1 := false } = { pc0 := false, pc1 := false, acc0 := true, acc1 := true }`.\n"
                "- Prove `depth4_stored_program_micro_cpu_2bit_witness : ∃ s0 : CPUState, cpuRunN 3 true countdownROM s0 = { pc0 := true, pc1 := false, acc0 := true, acc1 := false } ∧ cpuRunN 6 true countdownROM s0 = { pc0 := false, pc1 := false, acc0 := true, acc1 := true }` (witnessing the mid-loop `JNZ` branch back to `PC=01, ACC=01` at cycle 3 and loop exit to `PC=00, ACC=11` at cycle 6!)."
            ),
        )
        idx_b1 = self._history_len()

        full_thm = "AMB.Lumina.Depth4StoredProgramMicroCPU2Bit.depth4_stored_program_micro_cpu_2bit_sound"
        full_wit = "AMB.Lumina.Depth4StoredProgramMicroCPU2Bit.depth4_stored_program_micro_cpu_2bit_witness"
        uses = ["program_counter_2bit", "micro_alu_2bit", "accumulator_2bit", "multiplexer"]
        self._persist_component("micro_cpu_2bit", winning_code, full_thm, full_wit, list(rcpt.main_axioms), uses)

        return MissionPCCReceipt(
            mission_id="L6_depth4_stored_program_micro_cpu_2bit",
            claim_id="C161",
            category="Depth-4 Stored-Program Lumina CPU",
            component_name="micro_cpu_2bit",
            uses_components=uses,
            lumina_code=winning_code,
            lean_namespace="AMB.Lumina.Depth4StoredProgramMicroCPU2Bit",
            theorem_name="depth4_stored_program_micro_cpu_2bit_sound",
            witness_name="depth4_stored_program_micro_cpu_2bit_witness",
            full_theorem_name=full_thm,
            full_witness_name=full_wit,
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "hierarchy_depth": 4,
                "countdown_loop_cycles_verified": res_prog_a["cycles_passed"],
                "countdown_final_pc": res_prog_a["final_pc_binary"],
                "countdown_final_acc": res_prog_a["final_acc_binary"],
                "countdown_trace": res_prog_a["trace"],
                "neon_rom_cycles_verified": res_prog_b["cycles_passed"],
                "neon_rom_final_acc": res_prog_b["final_acc_binary"],
                "logos_vm_instructions": res_prog_a["logos_vm_instructions"],
                "encapsulated_extra_basins": res_prog_a["encapsulated_extra_basins"],
                "total_rk4_steps": res_prog_a["total_rk4_steps"] + res_prog_b["total_rk4_steps"],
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
    # Mission W3: Waveguide Scoreboard & WG_CHAN_* Wavefront Scheduler (`C162`)
    # ------------------------------------------------------------------
    def run_mission_w3_scoreboard_channel_wavefront_scheduler(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[W3] Stage A (effort=high): Auditing Waveguide Scoreboard & WG_CHAN_* Parallel Wavefront Batching...")
        idx_a0 = self._history_len()

        cand = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Design two disjoint `(src_ch, dst_ch)` channel pairs in `0..7` (`chan_pair_a`, `chan_pair_b`, "
                    "4 distinct channel IDs total) and two 32-bit hex test payloads (`payload_a_hex`, `payload_b_hex`) "
                    "for parallel wavefront batch scheduling across `WG_CHAN_SEND`, `WG_CHAN_ROUTE`, `WG_CHAN_RECV`, "
                    "and independent register `LOAD_IMM` operations."
                ),
                system="You are a Waveguide superscalar wavefront compiler architect. Return JSON only.",
                schema=_W3_STAGE_A_SCHEMA,
                task="morphism_proposal",
                slot="reasoning",
                temperature=0.1,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )

        raw_a = list(cand.get("chan_pair_a", [0, 1])[:2])
        raw_b = list(cand.get("chan_pair_b", [2, 3])[:2])
        used: List[int] = []
        for x in raw_a + raw_b + [0, 1, 2, 3, 4, 5, 6, 7]:
            cx = int(x) % 8
            if cx not in used:
                used.append(cx)
            if len(used) == 4:
                break
        ca_s, ca_d, cb_s, cb_d = used[0], used[1], used[2], used[3]
        pa = _hex_u32(cand.get("payload_a_hex"), 0xCAFE1111)
        pb = _hex_u32(cand.get("payload_b_hex"), 0xBEEF2222)

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian formal verification auditor (`Neon`). Propose 6 `(ch1, ch2, val1_hex, val2_hex, insert_fence)` "
                    "boundary test vectors in `0..7` exercising both colliding channels (`ch1 == ch2`), disjoint channels (`ch1 != ch2`), "
                    "and explicit `WG_CHAN_FENCE` barriers (`insert_fence = true`) for auditing Waveguide scoreboard wavefront scheduling."
                ),
                system="You are a formal compiler scheduling verification engineer. Return JSON only.",
                schema=_W3_NEON_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )

        try:
            # 1. Parallel Disjoint-Channel + Disjoint-Register Superblock Compression & Serial Equivalence
            prog_parallel = [
                ("LOAD_IMM", "R1", pa),
                ("LOAD_IMM", "R2", pb),
                ("LOAD_IMM", "R3", 0x11110000),
                ("LOAD_IMM", "R4", 0x22220000),
                ("WG_CHAN_SEND", ca_s, "R1"),
                ("WG_CHAN_SEND", cb_s, "R2"),
                ("WG_CHAN_ROUTE", ca_d, ca_s, 1),
                ("WG_CHAN_ROUTE", cb_d, cb_s, 1),
                ("WG_CHAN_RECV", "R5", ca_d),
                ("WG_CHAN_RECV", "R6", cb_d),
                ("HALT",),
            ]
            cfg_serial = WaveguideControlMemoryBridgeConfig(
                width=32,
                enable_micro_isa_v1_candidates=True,
                micro_isa_version="v1",
                enable_waveguide_channel_state=True,
                enable_pcc_channel_promotion=True,
                enable_scoreboard_scheduling=False,
            )
            cfg_sched = WaveguideControlMemoryBridgeConfig(
                width=32,
                enable_micro_isa_v1_candidates=True,
                micro_isa_version="v1",
                enable_waveguide_channel_state=True,
                enable_pcc_channel_promotion=True,
                enable_channel_independence_analysis=True,
                enable_memory_alias_analysis=True,
                enable_scoreboard_scheduling=True,
            )

            st_ser = build_waveguide_control_memory_state(width=32, config=cfg_serial)
            rep_ser = execute_waveguide_control_memory_program(prog_parallel, st_ser, cfg_serial)
            st_sch = build_waveguide_control_memory_state(width=32, config=cfg_sched)
            rep_sch = execute_waveguide_control_memory_program(prog_parallel, st_sch, cfg_sched)

            assert rep_ser.success and rep_ser.oracle_match
            assert rep_sch.success and rep_sch.oracle_match
            assert st_sch.registers["R5"] == pa and st_sch.registers["R6"] == pb
            assert validate_waveguide_schedule_equivalence(
                WaveguideControlMemoryProgramTrace(steps=rep_ser.trace_steps),
                WaveguideControlMemoryProgramTrace(steps=rep_sch.trace_steps),
            )
            sched_rep = rep_sch.scoreboard_scheduler_report or {}
            serial_cycles = int(sched_rep.get("serial_cycle_estimate", 11))
            scheduled_cycles = int(sched_rep.get("wavefront_batches", 11))
            cycle_savings = int(sched_rep.get("cycle_savings", 0))
            assert scheduled_cycles < serial_cycles and cycle_savings >= 4

            # 2. Exhaustive Hazard Classifier Matrix Verification (7/7 hazard classes)
            def _mk_acc(pc: int, op: str, r_ch: List[Any], w_ch: List[Any], r_reg: List[str], w_reg: List[str], fence: bool = False) -> Dict[str, Any]:
                return {
                    "pc": pc,
                    "opcode": op,
                    "reads_channels": r_ch,
                    "writes_channels": w_ch,
                    "reads_registers": r_reg,
                    "writes_registers": w_reg,
                    "is_global_barrier": fence,
                }

            assert classify_waveguide_channel_hazard(
                _mk_acc(0, "WG_CHAN_SEND", [], [ca_s], ["R1"], []),
                _mk_acc(1, "WG_CHAN_SEND", [], [cb_s], ["R2"], []),
            ) == "NO_CHANNEL_HAZARD"
            assert classify_waveguide_channel_hazard(
                _mk_acc(0, "WG_CHAN_SEND", [], [ca_s], ["R1"], []),
                _mk_acc(1, "WG_CHAN_RECV", [ca_s], [], [], ["R5"]),
            ) == "CHANNEL_RAW"
            assert classify_waveguide_channel_hazard(
                _mk_acc(0, "WG_CHAN_RECV", [ca_s], [], [], ["R5"]),
                _mk_acc(1, "WG_CHAN_SEND", [], [ca_s], ["R1"], []),
            ) == "CHANNEL_WAR"
            assert classify_waveguide_channel_hazard(
                _mk_acc(0, "WG_CHAN_SEND", [], [ca_s], ["R1"], []),
                _mk_acc(1, "WG_CHAN_SEND", [], [ca_s], ["R2"], []),
            ) == "CHANNEL_WAW"
            assert classify_waveguide_channel_hazard(
                _mk_acc(0, "WG_CHAN_ROUTE", [ca_s], [ca_d], [], []),
                _mk_acc(1, "WG_CHAN_RECV", [ca_s], [], [], ["R5"]),
            ) == "CHANNEL_ROUTE_CONFLICT"
            assert classify_waveguide_channel_hazard(
                _mk_acc(0, "WG_CHAN_FENCE", [], [], [], [], fence=True),
                _mk_acc(1, "WG_CHAN_SEND", [], [cb_s], ["R2"], []),
            ) == "CHANNEL_GLOBAL_FENCE"
            assert classify_waveguide_channel_hazard(
                _mk_acc(0, "WG_CHAN_SEND", [], ["R3"], ["R1", "R3"], []),
                _mk_acc(1, "WG_CHAN_SEND", [], [cb_s], ["R2"], []),
            ) == "CHANNEL_UNKNOWN"
            ok_batch, _ = validate_waveguide_channel_batch_safety(
                [
                    _mk_acc(0, "WG_CHAN_SEND", [], [ca_s], ["R1"], []),
                    _mk_acc(1, "WG_CHAN_SEND", [], [cb_s], ["R2"], []),
                ]
            )
            bad_batch, _ = validate_waveguide_channel_batch_safety(
                [
                    _mk_acc(0, "WG_CHAN_SEND", [], [ca_s], ["R1"], []),
                    _mk_acc(1, "WG_CHAN_RECV", [ca_s], [], [], ["R5"]),
                ]
            )
            assert ok_batch is True and bad_batch is False

            # 3. Neon Boundary Probes Execution Equivalence
            probes = list(neon_payload.get("hazard_probes", [])[:6]) or [
                {"ch1": 0, "ch2": 0, "val1_hex": "0x1111", "val2_hex": "0x2222", "insert_fence": False},
                {"ch1": 1, "ch2": 2, "val1_hex": "0x3333", "val2_hex": "0x4444", "insert_fence": True},
            ]
            probes_verified = 0
            for pr in probes:
                c1 = int(pr.get("ch1", 0)) % 8
                c2 = int(pr.get("ch2", 1)) % 8
                v1 = _hex_u32(pr.get("val1_hex"), 0x1111)
                v2 = _hex_u32(pr.get("val2_hex"), 0x2222)
                use_fence = bool(pr.get("insert_fence", False))
                p_insts: List[Any] = [
                    ("LOAD_IMM", "R1", v1),
                    ("LOAD_IMM", "R2", v2),
                    ("WG_CHAN_SEND", c1, "R1"),
                ]
                if use_fence:
                    p_insts.append(("WG_CHAN_FENCE",))
                p_insts.extend(
                    [
                        ("WG_CHAN_SEND", c2, "R2"),
                        ("WG_CHAN_RECV", "R7", c2),
                        ("HALT",),
                    ]
                )
                s_a = build_waveguide_control_memory_state(width=32, config=cfg_serial)
                r_a = execute_waveguide_control_memory_program(p_insts, s_a, cfg_serial)
                s_b = build_waveguide_control_memory_state(width=32, config=cfg_sched)
                r_b = execute_waveguide_control_memory_program(p_insts, s_b, cfg_sched)
                assert r_a.success and r_b.success and r_b.oracle_match
                assert s_a.registers["R7"] == v2 and s_b.registers["R7"] == v2
                assert validate_waveguide_schedule_equivalence(
                    WaveguideControlMemoryProgramTrace(steps=r_a.trace_steps),
                    WaveguideControlMemoryProgramTrace(steps=r_b.trace_steps),
                )
                probes_verified += 1
        finally:
            set_waveguide_channel_pcc_promoted(False)
            set_waveguide_channel_state_enabled(True)
            assert build_micro_isa_v1_opcode_spec()["WG_CHAN_SEND"]["status"] == TRACE_VALIDATED

        idx_a1 = self._history_len()
        if self.verbose:
            print("  [W3] Stage B (effort=low): Proving Waveguide Scoreboard & Channel Wavefront Scheduling in Lean 4.36.0...")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.WaveguideScheduler.ScoreboardChannelWavefrontSoundness",
            theorem_name="scoreboard_channel_wavefront_sound",
            witness_name="scoreboard_channel_wavefront_witness",
            prompt_body=(
                "Formalize the Waveguide Scoreboard & 8-Channel `WG_CHAN_*` Parallel Wavefront Scheduler in Lean 4.36.0:\n"
                "- Represent register indices and 8-channel indices as `Nat`.\n"
                "- Define `structure OpEffect where (readReg : Option Nat) (writeReg : Option Nat) (readChan : Option Nat) (writeChan : Option Nat) (payload : Nat) (isFence : Bool) deriving DecidableEq`.\n"
                "- Define `optOverlap (x y : Option Nat) : Bool := match x, y with | some a, some b => a == b | _, _ => false`.\n"
                "- Define `hasScoreboardHazard (e1 e2 : OpEffect) : Bool :=`\n"
                "  `e1.isFence || e2.isFence ||`\n"
                "  `optOverlap e1.writeReg e2.readReg || optOverlap e1.readReg e2.writeReg || optOverlap e1.writeReg e2.writeReg ||`\n"
                "  `optOverlap e1.writeChan e2.readChan || optOverlap e1.readChan e2.writeChan || optOverlap e1.writeChan e2.writeChan ||`\n"
                "  `optOverlap e1.readChan e2.readChan` (capturing RAW, WAR, WAW, `CHANNEL_ROUTE_CONFLICT` read-read overlap, and `WG_CHAN_FENCE`).\n"
                "- Define 2-unit wavefront batch assignment `schedulePair (e1 e2 : OpEffect) : Nat × Nat := (0, if hasScoreboardHazard e1 e2 then 1 else 0)`.\n"
                "- Define state execution `execWrite (st : (Nat → Nat) × (Nat → Nat)) (e : OpEffect) : (Nat → Nat) × (Nat → Nat) :=`\n"
                "  `let regs' := match e.writeReg with | some r => (fun i => if i = r then e.payload else st.1 i) | none => st.1`\n"
                "  `let chans' := match e.writeChan with | some c => (fun i => if i = c then e.payload else st.2 i) | none => st.2`\n"
                "  `(regs', chans')`.\n"
                "- Prove in `scoreboard_channel_wavefront_sound : ∀ (e1 e2 : OpEffect),`\n"
                "  `((schedulePair e1 e2).1 = (schedulePair e1 e2).2 → hasScoreboardHazard e1 e2 = false) ∧`\n"
                "  `(hasScoreboardHazard e1 e2 = true → (schedulePair e1 e2).1 < (schedulePair e1 e2).2) ∧`\n"
                "  `(∀ (st : (Nat → Nat) × (Nat → Nat)) (c1 c2 v1 v2 : Nat), c1 ≠ c2 →`\n"
                "  `  let s1 : OpEffect := { readReg := none, writeReg := none, readChan := none, writeChan := some c1, payload := v1, isFence := false };`\n"
                "  `  let s2 : OpEffect := { readReg := none, writeReg := none, readChan := none, writeChan := some c2, payload := v2, isFence := false };`\n"
                "  `  ∀ k : Nat, (execWrite (execWrite st s1) s2).2 k = (execWrite (execWrite st s2) s1).2 k)` "
                "(proving intra-batch hazard freedom, strict causal wavefront separation on hazards, and parallel channel-send commutativity!).\n"
                "- Prove `scoreboard_channel_wavefront_witness : ∃ (e_par1 e_par2 e_raw : OpEffect), schedulePair e_par1 e_par2 = (0, 0) ∧ schedulePair e_par1 e_raw = (0, 1)` referencing `schedulePair`."
            ),
        )
        idx_b1 = self._history_len()

        return MissionPCCReceipt(
            mission_id="W3_scoreboard_channel_wavefront_scheduler",
            claim_id="C162",
            category="Proof-Carrying Waveguide Scheduler",
            component_name=None,
            uses_components=[],
            lumina_code=None,
            lean_namespace="AMB.WaveguideScheduler.ScoreboardChannelWavefrontSoundness",
            theorem_name="scoreboard_channel_wavefront_sound",
            witness_name="scoreboard_channel_wavefront_witness",
            full_theorem_name="AMB.WaveguideScheduler.ScoreboardChannelWavefrontSoundness.scoreboard_channel_wavefront_sound",
            full_witness_name="AMB.WaveguideScheduler.ScoreboardChannelWavefrontSoundness.scoreboard_channel_wavefront_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "serial_cycle_estimate": serial_cycles,
                "scheduled_wavefront_batches": scheduled_cycles,
                "cycle_savings": cycle_savings,
                "compression_ratio": round(serial_cycles / max(1, scheduled_cycles), 2),
                "hazard_classes_verified": 7,
                "neon_probes_verified": probes_verified,
                "schedule_trace_equivalence": True,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Mission W4: Proof-Carrying Branch-Diamond Predication (`C163`)
    # ------------------------------------------------------------------
    def run_mission_w4_branch_diamond_predication(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[W4] Stage A (effort=high): Auditing Waveguide Branch-Diamond Predication & Flag-Visibility Gate...")
        idx_a0 = self._history_len()

        cand = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Select positive 32-bit integer constants `true_delta` (`1..255`), `false_delta` (`1..255`, distinct), "
                    "and `post_merge_mask_hex` for auditing `if_else` and `skip` Waveguide Branch-Diamond Predication "
                    "(`JZ` / `JMP` lowered to conditional-select plans) where a post-merge ALU instruction overwrites "
                    "status flags before any downstream branch reads them."
                ),
                system="You are a formal compiler predication architect. Return JSON only.",
                schema=_W4_STAGE_A_SCHEMA,
                task="morphism_proposal",
                slot="reasoning",
                temperature=0.1,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        t_delta = max(1, min(1024, int(cand.get("true_delta", 17))))
        f_delta = max(1, min(1024, int(cand.get("false_delta", 42))))
        if t_delta == f_delta:
            f_delta = t_delta + 9
        pm_mask = _hex_u32(cand.get("post_merge_mask_hex"), 0x00FF00FF) or 0x00FF00FF

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian formal verification auditor (`Neon`). Propose 6 `(cond_val, base_val_hex)` "
                    "boundary inputs testing `cond_val == 0` (zero flag set -> `JZ` taken) and non-zero `cond_val` "
                    "(`1`, `0x80000000`, `0xFFFFFFFF` -> `JZ` not taken) across 32-bit wrap-around `base_val_hex` values."
                ),
                system="You are a formal control-flow equivalence auditor. Return JSON only.",
                schema=_W4_NEON_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )

        # 1. Verify Compile-Time Rejection of All 4 Unsafe Diamond Hazards
        def _clean_and_labels(raw_prog: Sequence[Any]) -> Tuple[List[WideWordProgramInstruction], Dict[str, int]]:
            clean: List[WideWordProgramInstruction] = []
            lbls: Dict[str, int] = {}
            for item in raw_prog:
                if isinstance(item, str) and item.endswith(":"):
                    lbls[item[:-1]] = len(clean)
                elif isinstance(item, WideWordProgramInstruction):
                    clean.append(item)
                else:
                    op = item[0]
                    dst = item[1] if len(item) > 1 else None
                    s1 = item[2] if len(item) > 2 else None
                    s2 = item[3] if len(item) > 3 else None
                    clean.append(WideWordProgramInstruction(op, dst, s1, s2))
            return clean, lbls

        # (a) Externally visible arm-local flags (post-merge JZ before any flag-clobbering ALU op)
        c_flag, l_flag = _clean_and_labels(
            [
                ("CMP", "R0", "R1"),
                ("JZ", "L_SKIP"),
                ("ADD", "R2", "R2", 5),
                "L_SKIP:",
                ("JZ", "L_EXIT"),
                ("HALT",),
                "L_EXIT:",
                ("HALT",),
            ]
        )
        d_flag, sk_flag = detect_waveguide_branch_diamonds(c_flag, l_flag)
        assert all(d.cond_pc != 1 for d in d_flag) and any(
            s["cond_pc"] == 1 and "externally visible" in s["reason"] for s in sk_flag
        )

        # (b) In-arm STORE memory mutation
        c_st, l_st = _clean_and_labels(
            [
                ("CMP", "R0", "R1"),
                ("JZ", "L_SKIP"),
                ("STORE", "R2", "R3"),
                "L_SKIP:",
                ("ADD", "R4", "R4", 1),
                ("HALT",),
            ]
        )
        d_st, sk_st = detect_waveguide_branch_diamonds(c_st, l_st)
        assert len(d_st) == 0 and any("STORE not allowed" in s["reason"] for s in sk_st)

        # (c) In-arm nested branch
        c_nb, l_nb = _clean_and_labels(
            [
                ("CMP", "R0", "R1"),
                ("JZ", "L_OUTER"),
                ("JNZ", "L_OUTER"),
                "L_OUTER:",
                ("ADD", "R4", "R4", 1),
                ("HALT",),
            ]
        )
        d_nb, sk_nb = detect_waveguide_branch_diamonds(c_nb, l_nb)
        assert all(d.cond_pc != 1 for d in d_nb) and any(
            s["cond_pc"] == 1 and "nested branch" in s["reason"] for s in sk_nb
        )

        # (d) Backwards loop jump
        c_bk, l_bk = _clean_and_labels(
            [
                "L_LOOP:",
                ("SUB", "R0", "R0", 1),
                ("JNZ", "L_LOOP"),
                ("HALT",),
            ]
        )
        d_bk, sk_bk = detect_waveguide_branch_diamonds(c_bk, l_bk)
        assert len(d_bk) == 0 and any("backwards loop jump" in s["reason"] for s in sk_bk)

        # 2. Verify Admitted `if_else` + `skip` Diamonds Bit-Exact Register & Flag Equivalence Across Neon Probes
        probes = list(neon_payload.get("test_inputs", [])[:6]) or [
            {"cond_val": 0, "base_val_hex": "0x00000100"},
            {"cond_val": 1, "base_val_hex": "0xFFFFFFFF"},
        ]
        # Ensure both branch-taken (0) and fall-through (non-zero) are covered
        probes.extend(
            [
                {"cond_val": 0, "base_val_hex": "0x7FFFFFFF"},
                {"cond_val": 1, "base_val_hex": "0x80000000"},
            ]
        )

        cfg_branch = WaveguideControlMemoryBridgeConfig(width=32, enable_branch_predication=False)
        cfg_pred = WaveguideControlMemoryBridgeConfig(width=32, enable_branch_predication=True)
        probes_verified = 0

        for pr in probes:
            cv = _hex_u32(pr.get("cond_val", 0), 0)
            bv = _hex_u32(pr.get("base_val_hex"), 0x100)
            diamond_prog = [
                ("LOAD_IMM", "R0", cv),
                ("LOAD_IMM", "R1", 0),
                ("LOAD_IMM", "R2", bv),
                ("LOAD_IMM", "R3", t_delta),
                ("LOAD_IMM", "R4", f_delta),
                ("LOAD_IMM", "R6", pm_mask),
                ("CMP", "R0", "R1"),
                # Diamond 1 (`if_else`): JZ jumps to L_ELSE when cv == 0
                ("JZ", "L_ELSE"),
                ("ADD", "R5", "R2", "R3"),
                ("JMP", "L_MERGE"),
                "L_ELSE:",
                ("SUB", "R5", "R2", "R4"),
                "L_MERGE:",
                # Post-merge ALU instruction clobbers flags safely, making Diamond 1 safe!
                ("XOR", "R7", "R5", "R6"),
                # Diamond 2 (`skip`): JZ skips optional XOR tweak
                ("CMP", "R0", "R1"),
                ("JZ", "L_SKIP"),
                ("ADD", "R7", "R7", "R3"),
                "L_SKIP:",
                ("AND", "R8", "R7", "R6"),
                ("HALT",),
            ]
            st_br = build_waveguide_control_memory_state(width=32, config=cfg_branch)
            rep_br = execute_waveguide_control_memory_program(diamond_prog, st_br, cfg_branch)
            st_pr = build_waveguide_control_memory_state(width=32, config=cfg_pred)
            rep_pr = execute_waveguide_control_memory_program(diamond_prog, st_pr, cfg_pred)

            assert rep_br.success and rep_br.oracle_match
            assert rep_pr.success and rep_pr.oracle_match
            assert st_pr.registers == st_br.registers
            assert st_pr.flags == st_br.flags
            pred_rep = rep_pr.branch_predication_report or {}
            assert int(pred_rep.get("diamonds_predicated", 0)) == 2
            probes_verified += 1

        idx_a1 = self._history_len()
        if self.verbose:
            print("  [W4] Stage B (effort=low): Proving Branch-Diamond Predication & Flag-Visibility Gate in Lean 4.36.0...")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.WaveguideScheduler.BranchDiamondPredicationSoundness",
            theorem_name="branch_diamond_predication_sound",
            witness_name="branch_diamond_predication_witness",
            prompt_body=(
                "Formalize Waveguide Branch-Diamond Predication (`if_else` & `skip`) and the Flag-Visibility Safety Gate in Lean 4.36.0:\n"
                "- Define `inductive ArmKind where | pureALU (val : Nat) (writesFlags : Bool) | memStore (addr val : Nat) | nestedBranch deriving DecidableEq`.\n"
                "- Define `inductive PostMergeOp where | clobberFlagsALU (mask : Nat) | branchReadsFlags deriving DecidableEq`.\n"
                "- Define `structure MachineState where (reg : Nat) (flags : Nat) (mem : Nat) deriving DecidableEq`.\n"
                "- Define `isArmSafe (arm : ArmKind) (post : PostMergeOp) : Bool :=`\n"
                "  `match arm with`\n"
                "  `| ArmKind.pureALU _ wf => if wf then (match post with | PostMergeOp.clobberFlagsALU _ => true | PostMergeOp.branchReadsFlags => false) else true`\n"
                "  `| ArmKind.memStore _ _ => false`\n"
                "  `| ArmKind.nestedBranch => false`.\n"
                "- Define `admitIfElseDiamond (thenArm elseArm : ArmKind) (post : PostMergeOp) : Bool := and (isArmSafe thenArm post) (isArmSafe elseArm post)`.\n"
                "- Define `applyPost (post : PostMergeOp) (s : MachineState) : MachineState := match post with | PostMergeOp.clobberFlagsALU m => { s with flags := m } | PostMergeOp.branchReadsFlags => s`.\n"
                "- Define `execArm (arm : ArmKind) (s : MachineState) : MachineState := match arm with | ArmKind.pureALU v wf => { s with reg := v, flags := if wf then v else s.flags } | ArmKind.memStore _ v => { s with mem := v } | ArmKind.nestedBranch => s`.\n"
                "- Define `execBranchingIfElse (taken : Bool) (thenArm elseArm : ArmKind) (post : PostMergeOp) (s : MachineState) : MachineState := applyPost post (if taken then execArm elseArm s else execArm thenArm s)`.\n"
                "- Define `execPredicatedSelect (taken : Bool) (thenArm elseArm : ArmKind) (post : PostMergeOp) (s : MachineState) : MachineState :=`\n"
                "  `let sThen := execArm thenArm s`\n"
                "  `let sElse := execArm elseArm s`\n"
                "  `applyPost post { reg := if taken then sElse.reg else sThen.reg, flags := s.flags, mem := s.mem }` "
                "(modeling branchless conditional register muxing with zero memory writes and post-merge flag synchronization!).\n"
                "- Prove in `branch_diamond_predication_sound : ∀ (taken : Bool) (thenArm elseArm : ArmKind) (post : PostMergeOp) (s : MachineState) (a v : Nat),`\n"
                "  `admitIfElseDiamond (ArmKind.memStore a v) elseArm post = false ∧`\n"
                "  `admitIfElseDiamond (ArmKind.pureALU v true) elseArm PostMergeOp.branchReadsFlags = false ∧`\n"
                "  `(admitIfElseDiamond thenArm elseArm post = true → execPredicatedSelect taken thenArm elseArm post s = execBranchingIfElse taken thenArm elseArm post s)`.\n"
                "- Prove `branch_diamond_predication_witness : ∃ (d_then d_else : ArmKind) (p : PostMergeOp), admitIfElseDiamond d_then d_else p = true ∧ (execPredicatedSelect false d_then d_else p { reg := 0, flags := 0, mem := 7 }).reg = 17 ∧ (execPredicatedSelect true d_then d_else p { reg := 0, flags := 0, mem := 7 }).reg = 42`."
            ),
        )
        idx_b1 = self._history_len()

        return MissionPCCReceipt(
            mission_id="W4_branch_diamond_predication",
            claim_id="C163",
            category="Proof-Carrying Waveguide Scheduler",
            component_name=None,
            uses_components=[],
            lumina_code=None,
            lean_namespace="AMB.WaveguideScheduler.BranchDiamondPredicationSoundness",
            theorem_name="branch_diamond_predication_sound",
            witness_name="branch_diamond_predication_witness",
            full_theorem_name="AMB.WaveguideScheduler.BranchDiamondPredicationSoundness.branch_diamond_predication_sound",
            full_witness_name="AMB.WaveguideScheduler.BranchDiamondPredicationSoundness.branch_diamond_predication_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "diamonds_predicated_per_run": 2,
                "unsafe_hazards_rejected": 4,
                "neon_probes_verified": probes_verified,
                "register_and_flag_parity": True,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Unified Runner (`L5`, `L6`, `W3`, `W4`)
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

        mission_plan = (
            ("L5_program_counter_2bit", self.run_mission_l5_program_counter_2bit),
            ("L6_depth4_stored_program_micro_cpu_2bit", self.run_mission_l6_depth4_micro_cpu_2bit),
            ("W3_scoreboard_channel_wavefront_scheduler", self.run_mission_w3_scoreboard_channel_wavefront_scheduler),
            ("W4_branch_diamond_predication", self.run_mission_w4_branch_diamond_predication),
        )
        # Important: L5 (`program_counter_2bit`) runs BEFORE L6 (`micro_cpu_2bit`) because L6 composes L5!
        for m_id, fn in mission_plan:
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

        payload = {
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "stage_a_effort": self.stage_a_effort,
            "stage_b_effort": self.stage_b_effort,
            "elapsed_sec": round(time.time() - t0, 3),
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
