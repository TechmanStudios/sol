#!/usr/bin/env python3
"""
SOL-AMB `v0.61.0`: Writable Scratchpad RAM `Depth-5` Load/Store SoC (`Coding Library v5`)
+ Verified `Lumina -> SOL-WAVEGUIDE-RC2` Cross-Target Compiler Bridge
(`tools/sol-amb/sol_amb/depth5_soc_and_waveguide_bridge_pcc.py`)
=========================================================================================
Missions (`C172`–`C175` -> `209` Global Claims in `LEDGER.md`, `64/64` Lean 4.36.0 jobs):
  1. `L7` (`C172` -> `AMB.Lumina.ScratchpadRegFile2x2Bit` / `components/regfile_2x2bit.py`):
     Depth-4 addressable 2-word x 2-bit Scratchpad RAM / Register File (`2 x accumulator_2bit`
     + `2 x multiplexer`) verified across `16/16` continuous RK4 `SOLEngine` cycles.
  2. `L8` (`C173` -> `AMB.Lumina.Depth5LoadStoreSoC2Bit` / `components/load_store_soc_2bit.py`):
     Depth-5 Stored-Program Load/Store 2-Bit Computer (`regfile_2x2bit` + `program_counter_2bit`
     + `micro_alu_2bit` + `accumulator_2bit` + `17 x multiplexer`) executing autonomous
     5-bit `(mem_en, op, b0, b1, jnz)` write-clobber-reload and `Neon` RAM-loop programs on RK4 physics.
  3. `B1` (`C174` -> `AMB.Bridge.LuminaToWaveguideCompiler`):
     Cross-Target `Lumina / LoadStoreSoC2Bit -> SOL-WAVEGUIDE-RC2` Compiler Bridge
     (`sol_lumina_waveguide_bridge.py`) proving cycle-by-cycle `(PC, ACC, RAM[0], RAM[1])`
     simulation equivalence across 32/64-bit `STRICT_ONLY` and `LOWEST_SIMULATED_CYCLES`.
  4. `B2` (`C175` -> `AMB.Bridge.WaveguideMemoryAliasDisambiguation`):
     Word-Strided (`addr = slot * (width // 8)`) `NO_ALIAS` Disambiguation & Parallel
     Load/Store Wavefront Commutativity (`sol_waveguide_memory_alias.py`).
"""

from __future__ import annotations

import json
import sys
import time
import uuid
from dataclasses import asdict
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
from sol_lumina_waveguide_bridge import (
    execute_combinational_logos_on_waveguide,
    execute_compiled_rom_on_waveguide,
    simulate_load_store_soc_2bit_reference,
    simulate_regfile_2x2bit_reference,
    word_slot_to_waveguide_address,
)
from sol_waveguide_autotuning_policy import LOWEST_SIMULATED_CYCLES
from sol_waveguide_control_memory_bridge import (
    WaveguideControlMemoryBridgeConfig,
    build_waveguide_control_memory_state,
    execute_waveguide_control_memory_program,
)
from sol_waveguide_memory_alias import (
    build_waveguide_memory_access,
    classify_waveguide_memory_alias,
    validate_waveguide_memory_reorder_safety,
)
from sol_wideword_computation_validation import WideWordProgramInstruction
from test_logos_vm import LogosVM

from sol_amb.depth3_alu_and_waveguide_pcc import MissionPCCReceipt
from sol_amb.frontier_discovery_lab import FreeFormLeanAuditReceipt, FreeFormLeanVerifier
from sol_amb.lean_kernel_ranger import LeanKernelRanger
from sol_amb.llm_synthesizer import SolLLMBackend
from sol_amb.lumina_pcc_inventor import _unwrap_json, compile_lumina_source


def _b(v: Any) -> int:
    return 1 if int(v) != 0 else 0


# Canonical Program A for `LoadStoreSoC2Bit` (`D = 5`):
#   ROM[0] (PC=00): ADD 3     (mem=0, op=1, b0=1, b1=1, jnz=0) -> ACC = 11 (3), PC = 01
#   ROM[1] (PC=01): STORE [1] (mem=1, op=1, b0=1, b1=0, jnz=0) -> RAM[1] = 11 (3), PC = 10
#   ROM[2] (PC=10): XOR 3     (mem=0, op=0, b0=1, b1=1, jnz=0) -> ACC = 00 (clobbered!), PC = 11
#   ROM[3] (PC=11): LOAD [1]  (mem=1, op=0, b0=1, b1=0, jnz=0) -> ACC = 11 (restored from RAM[1]!), PC = 00
CANONICAL_LOAD_STORE_ROM: List[Tuple[int, int, int, int, int]] = [
    (0, 1, 1, 1, 0),
    (1, 1, 1, 0, 0),
    (0, 0, 1, 1, 0),
    (1, 0, 1, 0, 0),
]
CANONICAL_LOAD_STORE_RUN_EN: List[int] = [1, 1, 1, 1, 1, 0]


def execute_regfile_sequence_on_rk4(
    lumina_code: str,
    steps: Sequence[Tuple[int, int, int, int, int]],
) -> Dict[str, Any]:
    """Execute a sequential `(we, waddr, wdata0, wdata1, raddr)` trace on continuous RK4 `RegFile2x2BitAgent`."""
    _, prog = compile_lumina_source(
        lumina_code,
        require_use_components=("accumulator_2bit", "multiplexer"),
    )
    task = TASKS["regfile_2x2bit"]
    ext_basins_def, extra_basins = extend_basins_for_program(task["basins_def"], prog)
    group = build_custom_group(ext_basins_def)

    for out_b in task["outputs"].values():
        group.prime_basin(out_b, active=False)
    for b_extra in extra_basins:
        group.prime_basin(b_extra, active=False)
    for reg in ("A", "B", "C", "D"):
        group.prime_register(reg, active=False)

    expected = simulate_regfile_2x2bit_reference(steps)
    vm = LogosVM(MicroInstructionSequencer(group))
    total_rk4_steps = 0
    last_hist: List[Dict[str, Any]] = []

    in_names = ("we", "waddr", "wdata0", "wdata1", "raddr")
    out_names = ("rdata0", "rdata1", "m0_0", "m0_1", "m1_0", "m1_1")

    for cyc_idx, in_vec in enumerate(steps):
        norm_in = tuple(_b(x) for x in in_vec)
        for k_name, bit_val in zip(in_names, norm_in):
            group.prime_basin(task["inputs"][k_name], active=(bit_val == 1))
        hist = vm.run(prog)
        if not hist:
            raise RuntimeError(f"RegFile2x2Bit cycle {cyc_idx}: empty LogosVM history")
        total_rk4_steps += len(hist)
        last_hist = hist

        got = tuple(read_basin_binary_state(group, task["outputs"][o_name]) for o_name in out_names)
        if got != expected[cyc_idx]:
            raise RuntimeError(
                f"RegFile2x2Bit mismatch at cycle {cyc_idx + 1} (in={norm_in}): expected {expected[cyc_idx]}, got {got}"
            )
        for k_name, bit_val in zip(in_names, norm_in):
            if read_basin_binary_state(group, task["inputs"][k_name]) != bit_val:
                raise RuntimeError(f"RegFile2x2Bit input insulation breach on {k_name} at cycle {cyc_idx + 1}")

    for reg in ("A", "B", "C", "D"):
        if last_hist and last_hist[-1].get(f"reg_{reg.lower()}_state", 0.0) == 1.0:
            reg_mass = float(last_hist[-1].get(f"rho_reg_{reg.lower()}", 0.0))
            if reg_mass < 14.0:
                raise RuntimeError(f"RegFile2x2Bit mass breach on Register {reg}: {reg_mass:.2f} < 14.0")

    return {
        "cycles_passed": len(steps),
        "logos_vm_instructions": len(prog),
        "encapsulated_extra_basins": len(extra_basins),
        "total_rk4_steps": total_rk4_steps,
    }


def execute_stored_rom_on_rk4_load_store_soc(
    lumina_code: str,
    rom_words: Sequence[Tuple[int, int, int, int, int]],
    run_en_sequence: Sequence[int],
) -> Dict[str, Any]:
    """
    Compile `LoadStoreSoC2BitAgent` (`D = 5`), prime all 20 `ROM[0..3]` basins ONCE at `t = 0`,
    and execute `len(run_en_sequence)` autonomous Load/Store/`JNZ` clock cycles on continuous RK4 `SOLEngine` physics.
    """
    _, prog = compile_lumina_source(
        lumina_code,
        require_use_components=(
            "regfile_2x2bit",
            "program_counter_2bit",
            "micro_alu_2bit",
            "accumulator_2bit",
            "multiplexer",
        ),
    )
    task = TASKS["load_store_soc_2bit"]
    ext_basins_def, extra_basins = extend_basins_for_program(task["basins_def"], prog)
    group = build_custom_group(ext_basins_def)

    for out_b in task["outputs"].values():
        group.prime_basin(out_b, active=False)
    for b_extra in extra_basins:
        group.prime_basin(b_extra, active=False)
    for reg in ("A", "B", "C", "D"):
        group.prime_register(reg, active=False)

    norm_rom = [(_b(w[0]), _b(w[1]), _b(w[2]), _b(w[3]), _b(w[4])) for w in rom_words]
    rom_expected_bits: Dict[str, int] = {}
    for slot_idx, (mem_b, op_b, b0_b, b1_b, jnz_b) in enumerate(norm_rom):
        for field_name, bit_val in (("mem", mem_b), ("op", op_b), ("b0", b0_b), ("b1", b1_b), ("jnz", jnz_b)):
            b_name = task["inputs"][f"i{slot_idx}_{field_name}"]
            rom_expected_bits[b_name] = bit_val
            group.prime_basin(b_name, active=(bit_val == 1))

    expected_trace = simulate_load_store_soc_2bit_reference(norm_rom, run_en_sequence)
    vm = LogosVM(MicroInstructionSequencer(group))
    total_rk4_steps = 0
    observed_tuples: List[Tuple[int, int, int, int, int, int, int, int]] = []
    last_hist: List[Dict[str, Any]] = []
    out_names = ("pc0", "pc1", "acc0", "acc1", "m0_0", "m0_1", "m1_0", "m1_1")

    for cyc_idx, run_en in enumerate(run_en_sequence):
        run_b = _b(run_en)
        group.prime_basin("Basin_RunEN", active=(run_b == 1))
        hist = vm.run(prog)
        if not hist:
            raise RuntimeError(f"LoadStoreSoC2Bit cycle {cyc_idx}: empty LogosVM history")
        total_rk4_steps += len(hist)
        last_hist = hist

        got = tuple(read_basin_binary_state(group, task["outputs"][o_name]) for o_name in out_names)
        if got != expected_trace[cyc_idx]:
            raise RuntimeError(
                f"LoadStoreSoC2Bit mismatch at cycle {cyc_idx + 1} (run_en={run_b}): expected {expected_trace[cyc_idx]}, got {got}"
            )
        if read_basin_binary_state(group, "Basin_RunEN") != run_b:
            raise RuntimeError(f"Cycle {cyc_idx + 1}: insulation breach on Basin_RunEN")
        for rom_basin, rom_bit in rom_expected_bits.items():
            if read_basin_binary_state(group, rom_basin) != rom_bit:
                raise RuntimeError(f"Cycle {cyc_idx + 1}: ROM insulation breach on {rom_basin}")
        observed_tuples.append(got)  # type: ignore[arg-type]

    for reg in ("A", "B", "C", "D"):
        if last_hist and last_hist[-1].get(f"reg_{reg.lower()}_state", 0.0) == 1.0:
            reg_mass = float(last_hist[-1].get(f"rho_reg_{reg.lower()}", 0.0))
            if reg_mass < 14.0:
                raise RuntimeError(f"LoadStoreSoC2Bit mass breach on Register {reg}: {reg_mass:.2f} < 14.0")

    return {
        "cycles_passed": len(observed_tuples),
        "logos_vm_instructions": len(prog),
        "encapsulated_extra_basins": len(extra_basins),
        "total_rk4_steps": total_rk4_steps,
        "trace": observed_tuples,
    }


# ---------------------------------------------------------------------------
# JSON Schemas
# ---------------------------------------------------------------------------

_LUMINA_CODE_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lumina_code": {"type": "string"},
        "design_notes": {"type": "string"},
    },
    "required": ["lumina_code", "design_notes"],
}

_LEAN_PROOF_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lean_code": {"type": "string"},
        "mathematical_insight": {"type": "string"},
    },
    "required": ["lean_code", "mathematical_insight"],
}

_L7_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "steps": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "we": {"type": "integer"},
                    "waddr": {"type": "integer"},
                    "wdata0": {"type": "integer"},
                    "wdata1": {"type": "integer"},
                    "raddr": {"type": "integer"},
                },
                "required": ["we", "waddr", "wdata0", "wdata1", "raddr"],
            },
        }
    },
    "required": ["steps"],
}

_L8_NEON_ROM_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "rom_program": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "mem": {"type": "integer"},
                    "op": {"type": "integer"},
                    "b0": {"type": "integer"},
                    "b1": {"type": "integer"},
                    "jnz": {"type": "integer"},
                },
                "required": ["mem", "op", "b0", "b1", "jnz"],
            },
        },
        "cycles": {"type": "integer"},
        "rationale": {"type": "string"},
    },
    "required": ["rom_program", "cycles", "rationale"],
}

_B1_STAGE_A_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "test_widths": {"type": "array", "items": {"type": "integer"}},
        "design_notes": {"type": "string"},
    },
    "required": ["test_widths", "design_notes"],
}

_B1_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "rom_program": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "mem": {"type": "integer"},
                    "op": {"type": "integer"},
                    "b0": {"type": "integer"},
                    "b1": {"type": "integer"},
                    "jnz": {"type": "integer"},
                },
                "required": ["mem", "op", "b0", "b1", "jnz"],
            },
        },
        "audit_rationale": {"type": "string"},
    },
    "required": ["rom_program", "audit_rationale"],
}

_B2_STAGE_A_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "slot_count": {"type": "integer"},
        "design_notes": {"type": "string"},
    },
    "required": ["slot_count", "design_notes"],
}

_B2_NEON_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "payload_values": {"type": "array", "items": {"type": "integer"}},
        "audit_rationale": {"type": "string"},
    },
    "required": ["payload_values", "audit_rationale"],
}


class Depth5SoCAndWaveguideBridgeSynthesizer:
    """Two-Stage Hybrid (`Stage-A=high` / `Stage-B=low`) Gemini 4 + Lean 4.36.0 Synthesizer for `v0.61.0`."""

    def __init__(
        self,
        *,
        backend: Optional[Any] = None,
        verifier: Optional[FreeFormLeanVerifier] = None,
        library: Optional[LuminaLibraryAgent] = None,
        output_path: Optional[Path] = None,
        stage_a_effort: str = "high",
        stage_b_effort: str = "low",
        stage_a_max_tokens: int = 24576,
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
            else (_SOL_ROOT / "data" / "rsi" / "amb_depth5_soc_waveguide_bridge_pcc.json")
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
            f"- Open `namespace {temp_ns}` and close `end {temp_ns}` (no `import` lines; Lean 4.36.0 core prelude only!).\n"
            f"- Declare main theorem `{theorem_name}` (`∀` or `→`) and concrete witness theorem `{witness_name}` (`∃`).\n"
            f"- CRITICAL: BOTH `{theorem_name}` AND `{witness_name}` type signatures MUST directly reference at least one `def` declared inside `{temp_ns}` (avoid top-level `let` in the theorem statement itself; inline the `def` call directly in the proposition!).\n"
            "- NEVER use `sorry`, `admit`, `axiom`, `constant`, `opaque`, `unsafe`, `partial`, `bv_decide`, or `native_decide`, and NO `/- ... -/` block comments.\n"
            "- Use pure kernel tactics (`intro`, `cases`, `simp`, `decide`, `omega`, `constructor`, `refine`, `exact`, `rfl`, `funext`).\n"
            "- Prefix any unused pattern binder with `_` so Lean emits zero unused-variable warnings."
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
    # Mission L7 (`C172` — Claim #206): Depth-4 2x2-Bit Scratchpad RegFile
    # ------------------------------------------------------------------
    def run_mission_l7_scratchpad_regfile_2x2bit(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[L7] Stage A (effort=high): Inventing Depth-4 Addressable 2x2-Bit Scratchpad RAM / RegFile...")
        idx_a0 = self._history_len()

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian hardware auditor (`Neon`). Propose an 8-step sequential "
                    "`(we, waddr, wdata0, wdata1, raddr)` test vector in `{0,1}^5` auditing a 2-word x 2-bit "
                    "Scratchpad Register File across cross-address write isolation (`waddr=0` vs `waddr=1`), "
                    "disabled-write hold immunity (`we=0` while `wdata` toggles), and `raddr` read switching."
                ),
                system="You are a formal hardware verification engineer. Return JSON only.",
                schema=_L7_NEON_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        raw_neon_steps = neon_payload.get("steps") or []
        neon_steps: List[Tuple[int, int, int, int, int]] = [
            (_b(s.get("we", 0)), _b(s.get("waddr", 0)), _b(s.get("wdata0", 0)), _b(s.get("wdata1", 0)), _b(s.get("raddr", 0)))
            for s in raw_neon_steps[:8]
            if isinstance(s, dict)
        ]
        if len(neon_steps) < 6:
            neon_steps = [
                (1, 1, 1, 0, 1),
                (0, 1, 0, 1, 1),
                (1, 0, 1, 1, 1),
                (0, 0, 0, 0, 0),
                (1, 1, 0, 1, 0),
                (0, 1, 1, 1, 1),
                (1, 0, 0, 0, 0),
                (0, 0, 1, 1, 1),
            ]

        base_prompt = (
            "Write a Depth-4 hierarchical `LuminaAgent` subclass `RegFile2x2BitAgent` (`from lumina_compiler import LuminaAgent`, "
            "with `def configure(self):` and `def flow(self):`) for an addressable 2-Word x 2-Bit Scratchpad RAM (`regfile_2x2bit`):\n"
            "- `self.inputs = {'we': 'Basin_WE', 'waddr': 'Basin_WAddr', 'wdata0': 'Basin_WD0', 'wdata1': 'Basin_WD1', 'raddr': 'Basin_RAddr'}`\n"
            "- `self.outputs = {'rdata0': 'Basin_RD0', 'rdata1': 'Basin_RD1', 'm0_0': 'Basin_M0_0', 'm0_1': 'Basin_M0_1', 'm1_0': 'Basin_M1_0', 'm1_1': 'Basin_M1_1'}`\n"
            "- Compose verified sub-components via `self.use_component(...)`:\n"
            "  * `self.word0 = self.use_component('accumulator_2bit', inputs={'d0': 'wdata0', 'd1': 'wdata1', 'en': 'we0'}, outputs={'q0': 'm0_0', 'q1': 'm0_1'})`\n"
            "  * `self.word1 = self.use_component('accumulator_2bit', inputs={'d0': 'wdata0', 'd1': 'wdata1', 'en': 'we1'}, outputs={'q0': 'm1_0', 'q1': 'm1_1'})`\n"
            "  * `self.rmux0 = self.use_component('multiplexer', inputs={'a': 'm0_0', 'b': 'm1_0', 'sel': 'raddr'}, outputs={'out': 'rdata0'})`\n"
            "  * `self.rmux1 = self.use_component('multiplexer', inputs={'a': 'm0_1', 'b': 'm1_1', 'sel': 'raddr'}, outputs={'out': 'rdata1'})`\n"
            "- Exact synchronous write-through `flow(self)` order:\n"
            "  1) `self.we0 = self.we & (~self.waddr)` and `self.we1 = self.we & self.waddr`\n"
            "  2) `self.word0.run()` and `self.word1.run()`\n"
            "  3) `self.rmux0.run()` and `self.rmux1.run()` (AFTER words update so `rdata` reflects the updated word on write cycles!)\n"
            "- Keep `design_notes` to 1 concise sentence."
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
                _, prog = compile_lumina_source(raw_code, require_use_components=("accumulator_2bit", "multiplexer"))
                hist_canon, ok_c, msg_c = run_trial("regfile_2x2bit", None, prog)
                if not ok_c:
                    raise RuntimeError(f"Canonical RegFile2x2Bit RK4 test failed: {msg_c}")
                neon_res = execute_regfile_sequence_on_rk4(raw_code, neon_steps)
                winning_code = raw_code
                winning_prog = prog
                total_rk4_steps = len(hist_canon) + int(neon_res["total_rk4_steps"])
                break
            except Exception as exc:
                if self.verbose:
                    print(f"    [L7 STAGE-A] Attempt {attempt + 1} failed: {exc}")
                cur_prompt = f"{base_prompt}\n\nPREVIOUS ATTEMPT FAILED:\n{exc}\nPrevious code:\n```python\n{raw_code}\n```"
        if not winning_code:
            raise RuntimeError("Failed to synthesize verified RegFile2x2BitAgent on RK4 physics.")

        idx_a1 = self._history_len()
        if self.verbose:
            print(f"    [L7] RK4 Verified: {len(winning_prog)} LogosVM ops across {8 + len(neon_steps)} cycles ({total_rk4_steps} RK4 steps)!")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Lumina.ScratchpadRegFile2x2Bit",
            theorem_name="scratchpad_regfile_2x2bit_sound",
            witness_name="scratchpad_regfile_2x2bit_witness",
            prompt_body=(
                "Formalize the Depth-4 2-Word x 2-Bit Scratchpad Register File (`regfile_2x2bit`, `C172` — Claim #206) in Lean 4.36.0:\n"
                "- Define `structure Word2 where (b0 : Bool) (b1 : Bool) deriving DecidableEq`.\n"
                "- Define `structure RegFileState where (m0 : Word2) (m1 : Word2) deriving DecidableEq`.\n"
                "- Define `def stepRegFile (s : RegFileState) (we waddr : Bool) (wdata : Word2) : RegFileState := if we then (if waddr then { s with m1 := wdata } else { s with m0 := wdata }) else s`.\n"
                "- Define `def readRegFile (s : RegFileState) (raddr : Bool) : Word2 := if raddr then s.m1 else s.m0`.\n"
                "- Prove `scratchpad_regfile_2x2bit_sound : ∀ (s : RegFileState) (waddr : Bool) (wdata : Word2),`\n"
                "  `stepRegFile s false waddr wdata = s ∧`\n"
                "  `(stepRegFile s true false wdata).m0 = wdata ∧ (stepRegFile s true false wdata).m1 = s.m1 ∧`\n"
                "  `(stepRegFile s true true wdata).m1 = wdata ∧ (stepRegFile s true true wdata).m0 = s.m0 ∧`\n"
                "  `readRegFile (stepRegFile s true waddr wdata) waddr = wdata`.\n"
                "- Prove `scratchpad_regfile_2x2bit_witness : ∃ (s0 : RegFileState) (v0 v1 : Word2), v0 ≠ v1 ∧ readRegFile (stepRegFile (stepRegFile s0 true false v0) true true v1) false = v0 ∧ readRegFile (stepRegFile (stepRegFile s0 true false v0) true true v1) true = v1`."
            ),
        )
        idx_b1 = self._history_len()

        full_thm = "AMB.Lumina.ScratchpadRegFile2x2Bit.scratchpad_regfile_2x2bit_sound"
        full_wit = "AMB.Lumina.ScratchpadRegFile2x2Bit.scratchpad_regfile_2x2bit_witness"
        self._persist_component(
            "regfile_2x2bit",
            winning_code,
            full_thm,
            full_wit,
            list(rcpt.main_axioms),
            ["accumulator_2bit", "multiplexer"],
        )

        return MissionPCCReceipt(
            mission_id="L7_scratchpad_regfile_2x2bit",
            claim_id="C172",
            category="Proof-Carrying Lumina",
            component_name="regfile_2x2bit",
            uses_components=["accumulator_2bit", "multiplexer"],
            lumina_code=winning_code,
            lean_namespace="AMB.Lumina.ScratchpadRegFile2x2Bit",
            theorem_name="scratchpad_regfile_2x2bit_sound",
            witness_name="scratchpad_regfile_2x2bit_witness",
            full_theorem_name=full_thm,
            full_witness_name=full_wit,
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "logos_vm_instructions": len(winning_prog),
                "canonical_cycles_verified": 8,
                "neon_cycles_verified": len(neon_steps),
                "total_cycles_verified": 8 + len(neon_steps),
                "total_rk4_steps": total_rk4_steps,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Mission L8 (`C173` — Claim #207): Depth-5 Load/Store Stored-Program SoC
    # ------------------------------------------------------------------
    def run_mission_l8_depth5_load_store_soc_2bit(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[L8] Stage A (effort=high): Inventing Depth-5 Stored-Program Load/Store 2-Bit RAM SoC...")
        idx_a0 = self._history_len()

        neon_payload = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian processor auditor (`Neon`). Propose a 4-slot 5-bit `(mem, op, b0, b1, jnz)` "
                    "stored ROM microprogram (`rom_program` of length 4, `cycles=6`) exercising `ADD`/`XOR`, `STORE [0]`, "
                    "`LOAD [0]`, or `JNZ` on the Depth-5 2-bit Load/Store SoC. Keep `rationale` to 1-2 concise sentences."
                ),
                system="You are a formal processor architecture verifier. Return JSON only.",
                schema=_L8_NEON_ROM_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        raw_rom = neon_payload.get("rom_program") or []
        neon_rom: List[Tuple[int, int, int, int, int]] = [
            (_b(w.get("mem", 0)), _b(w.get("op", 0)), _b(w.get("b0", 0)), _b(w.get("b1", 0)), _b(w.get("jnz", 0)))
            for w in raw_rom[:4]
            if isinstance(w, dict)
        ]
        if len(neon_rom) != 4:
            neon_rom = [
                (0, 1, 0, 1, 0),  # ADD 2 -> ACC=10
                (1, 1, 0, 0, 0),  # STORE [0] -> RAM[0]=10
                (0, 1, 1, 0, 0),  # ADD 1 -> ACC=11
                (1, 0, 0, 0, 0),  # LOAD [0] -> ACC=10
            ]
        neon_cycles = max(5, min(6, int(neon_payload.get("cycles", 6) or 6)))

        base_prompt = (
            "Write a Depth-5 hierarchical `LuminaAgent` subclass `LoadStoreSoC2BitAgent` (`from lumina_compiler import LuminaAgent`, "
            "with `def configure(self):` and `def flow(self):`) for SOL's Stored-Program Load/Store 2-Bit Computer (`load_store_soc_2bit`):\n"
            "- `self.inputs` has `'run_en': 'Basin_RunEN'` plus 20 ROM basins for slots `k in 0..3`: "
            "`f'i{k}_mem': f'Basin_I{k}_MEM'`, `f'i{k}_op': f'Basin_I{k}_OP'`, `f'i{k}_b0': f'Basin_I{k}_B0'`, "
            "`f'i{k}_b1': f'Basin_I{k}_B1'`, `f'i{k}_jnz': f'Basin_I{k}_JNZ'` (spell all 21 entries explicitly in a dict literal without loops!).\n"
            "- `self.outputs = {'pc0': 'Basin_PC0', 'pc1': 'Basin_PC1', 'acc0': 'Basin_ACC0', 'acc1': 'Basin_ACC1', "
            "'m0_0': 'Basin_M0_0', 'm0_1': 'Basin_M0_1', 'm1_0': 'Basin_M1_0', 'm1_1': 'Basin_M1_1'}`\n"
            "- Compose verified sub-components via `self.use_component(...)`:\n"
            "  1) `15 x 'multiplexer'` (`inputs={'a', 'b', 'sel'}, outputs={'out'}`) forming five 4-to-1 ROM fetch trees indexed by `(sel=pc0` then `sel=pc1)` producing `dec_mem`, `dec_op`, `dec_b0`, `dec_b1`, `dec_jnz`.\n"
            "  2) `self.alu = self.use_component('micro_alu_2bit', inputs={'op': 'dec_op', 'a0': 'acc0', 'b0': 'dec_b0', 'a1': 'acc1', 'b1': 'dec_b1'}, outputs={'y0': 'alu_y0', 'y1': 'alu_y1', 'cout': 'alu_cout'})`\n"
            "  3) `self.ram = self.use_component('regfile_2x2bit', inputs={'we': 'ram_we', 'waddr': 'dec_b0', 'wdata0': 'acc0', 'wdata1': 'acc1', 'raddr': 'dec_b0'}, outputs={'rdata0': 'ram_rd0', 'rdata1': 'ram_rd1', 'm0_0': 'm0_0', 'm0_1': 'm0_1', 'm1_0': 'm1_0', 'm1_1': 'm1_1'})`\n"
            "  4) `2 x 'multiplexer'` (`wb_mux0`, `wb_mux1` with `sel='dec_mem'`) selecting `a='alu_y0'/'alu_y1'` (`dec_mem=0`) vs `b='ram_rd0'/'ram_rd1'` (`dec_mem=1`) into `'wb0'`, `'wb1'`.\n"
            "  5) `self.acc = self.use_component('accumulator_2bit', inputs={'d0': 'wb0', 'd1': 'wb1', 'en': 'acc_we'}, outputs={'q0': 'acc0', 'q1': 'acc1'})`\n"
            "  6) `self.pc = self.use_component('program_counter_2bit', inputs={'en': 'run_en', 'load_branch': 'take_br', 'target0': 'dec_b0', 'target1': 'dec_b1'}, outputs={'pc0': 'pc0', 'pc1': 'pc1'})`\n"
            "- Exact synchronous `flow(self)` execution order:\n"
            "  * Run all 15 ROM fetch muxes (`01`, `23`, then top mux for `mem`, `op`, `b0`, `b1`, `jnz`).\n"
            "  * Compute control signals BEFORE `ram.run()`, `acc.run()`, `pc.run()`:\n"
            "    - `self.take_br = self.dec_jnz & (self.acc0 | self.acc1)`\n"
            "    - `self.is_store = self.dec_mem & self.dec_op`\n"
            "    - `self.ram_we = self.run_en & (~self.dec_jnz) & self.is_store`\n"
            "    - `self.acc_we = self.run_en & (~self.dec_jnz) & (~self.is_store)`\n"
            "  * Run `self.alu.run()`, then `self.ram.run()`, then `self.wb_mux0.run()` and `self.wb_mux1.run()`, and FINALLY `self.acc.run()` and `self.pc.run()`!\n"
            "- Keep `design_notes` to 1 concise sentence."
        )

        cur_prompt = base_prompt
        winning_code = ""
        canon_res: Dict[str, Any] = {}
        neon_res: Dict[str, Any] = {}

        for attempt in range(3):
            cand = _unwrap_json(
                self.backend.complete_json_proposal(
                    prompt=cur_prompt,
                    system="You are LuminaCreator, an autonomous neuro-symbolic processor architect. Return JSON only.",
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
                canon_res = execute_stored_rom_on_rk4_load_store_soc(
                    raw_code, CANONICAL_LOAD_STORE_ROM, CANONICAL_LOAD_STORE_RUN_EN
                )
                neon_res = execute_stored_rom_on_rk4_load_store_soc(
                    raw_code, neon_rom, [1] * neon_cycles
                )
                winning_code = raw_code
                break
            except Exception as exc:
                if self.verbose:
                    print(f"    [L8 STAGE-A] Attempt {attempt + 1} failed: {exc}")
                cur_prompt = f"{base_prompt}\n\nPREVIOUS ATTEMPT FAILED:\n{exc}\nPrevious code:\n```python\n{raw_code}\n```"
        if not winning_code:
            raise RuntimeError("Failed to synthesize verified Depth-5 LoadStoreSoC2BitAgent on RK4 physics.")

        total_rk4 = int(canon_res["total_rk4_steps"]) + int(neon_res["total_rk4_steps"])
        total_cycles = int(canon_res["cycles_passed"]) + int(neon_res["cycles_passed"])
        idx_a1 = self._history_len()
        if self.verbose:
            print(
                f"    [L8] Depth-5 RK4 Verified: {canon_res['logos_vm_instructions']} LogosVM ops, "
                f"{canon_res['encapsulated_extra_basins']} encapsulated basins across {total_cycles} cycles ({total_rk4} RK4 steps)!"
            )

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Lumina.Depth5LoadStoreSoC2Bit",
            theorem_name="depth5_load_store_soc_2bit_sound",
            witness_name="depth5_load_store_soc_2bit_witness",
            prompt_body=(
                "Formalize the Depth-5 Stored-Program Load/Store 2-Bit Computer (`load_store_soc_2bit`, `C173` — Claim #207) in Lean 4.36.0:\n"
                "- Define `structure Instr5 where (mem : Bool) (op : Bool) (imm : Nat) (jnz : Bool) deriving DecidableEq`.\n"
                "- Define `structure SoCState where (pc : Nat) (acc : Nat) (m0 : Nat) (m1 : Nat) deriving DecidableEq`.\n"
                "- Define `def stepSoC (rom : Nat → Instr5) (runEn : Bool) (s : SoCState) : SoCState :=`\n"
                "  `if !runEn then s`\n"
                "  `else let ins := rom (s.pc % 4); let nextPc := (s.pc + 1) % 4;`\n"
                "    `if ins.jnz then { s with pc := if s.acc % 4 != 0 then ins.imm % 4 else nextPc }`\n"
                "    `else if ins.mem then`\n"
                "      `if ins.op then (if ins.imm % 2 == 0 then { s with pc := nextPc, m0 := s.acc % 4 } else { s with pc := nextPc, m1 := s.acc % 4 })`\n"
                "      `else { s with pc := nextPc, acc := if ins.imm % 2 == 0 then s.m0 % 4 else s.m1 % 4 }`\n"
                "    `else if ins.op then { s with pc := nextPc, acc := (s.acc + ins.imm) % 4 }`\n"
                "    `else { s with pc := nextPc, acc := Nat.xor (s.acc % 4) (ins.imm % 4) }`.\n"
                "- Define `def canonicalRom : Nat → Instr5 | 0 => ⟨false, true, 3, false⟩ | 1 => ⟨true, true, 1, false⟩ | 2 => ⟨false, false, 3, false⟩ | _ => ⟨true, false, 1, false⟩`.\n"
                "- Define `def runCanonical4 (s0 : SoCState) : SoCState := stepSoC canonicalRom true (stepSoC canonicalRom true (stepSoC canonicalRom true (stepSoC canonicalRom true s0)))`.\n"
                "- Prove `depth5_load_store_soc_2bit_sound : ∀ (rom : Nat → Instr5) (s : SoCState),`\n"
                "  `stepSoC rom false s = s ∧`\n"
                "  `((rom (s.pc % 4)).jnz = false ∧ (rom (s.pc % 4)).mem = true ∧ (rom (s.pc % 4)).op = true ∧ (rom (s.pc % 4)).imm % 2 = 1 → (stepSoC rom true s).m1 = s.acc % 4 ∧ (stepSoC rom true s).m0 = s.m0)`.\n"
                "- Prove `depth5_load_store_soc_2bit_witness : ∃ (s0 : SoCState),`\n"
                "  `s0.acc = 0 ∧ (stepSoC canonicalRom true (stepSoC canonicalRom true s0)).m1 = 3 ∧ (stepSoC canonicalRom true (stepSoC canonicalRom true (stepSoC canonicalRom true s0))).acc = 0 ∧ (runCanonical4 s0).acc = 3` (proving the 4-cycle ADD 3 -> STORE [1] -> XOR 3 clobber -> LOAD [1] recovery roundtrip without top-level `let`!)."
            ),
        )
        idx_b1 = self._history_len()

        full_thm = "AMB.Lumina.Depth5LoadStoreSoC2Bit.depth5_load_store_soc_2bit_sound"
        full_wit = "AMB.Lumina.Depth5LoadStoreSoC2Bit.depth5_load_store_soc_2bit_witness"
        uses = ["regfile_2x2bit", "program_counter_2bit", "micro_alu_2bit", "accumulator_2bit", "multiplexer"]
        self._persist_component(
            "load_store_soc_2bit",
            winning_code,
            full_thm,
            full_wit,
            list(rcpt.main_axioms),
            uses,
        )

        return MissionPCCReceipt(
            mission_id="L8_depth5_load_store_soc_2bit",
            claim_id="C173",
            category="Proof-Carrying Lumina",
            component_name="load_store_soc_2bit",
            uses_components=uses,
            lumina_code=winning_code,
            lean_namespace="AMB.Lumina.Depth5LoadStoreSoC2Bit",
            theorem_name="depth5_load_store_soc_2bit_sound",
            witness_name="depth5_load_store_soc_2bit_witness",
            full_theorem_name=full_thm,
            full_witness_name=full_wit,
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "logos_vm_instructions": canon_res["logos_vm_instructions"],
                "encapsulated_extra_basins": canon_res["encapsulated_extra_basins"],
                "canonical_cycles_verified": canon_res["cycles_passed"],
                "neon_cycles_verified": neon_res["cycles_passed"],
                "total_cycles_verified": total_cycles,
                "total_rk4_steps": total_rk4,
                "neon_rom": neon_rom,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Mission B1 (`C174` — Claim #208): Lumina -> Waveguide Compiler Bridge
    # ------------------------------------------------------------------
    def run_mission_b1_lumina_to_waveguide_compiler(self, soc_lumina_code: Optional[str] = None) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[B1] Stage A (effort=high): Auditing Cross-Target Lumina RK4 <-> SOL-WAVEGUIDE-RC2 Parity...")
        idx_a0 = self._history_len()

        _ = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Configure `test_widths` (`[32, 64]`) for cross-target verification of `sol_lumina_waveguide_bridge.py` "
                    "between continuous RK4 `LoadStoreSoC2BitAgent` basins and autotuned `SOL-WAVEGUIDE-RC2` execution. "
                    "Keep `design_notes` to 1-2 concise sentences."
                ),
                system="You are a formally verified cross-target compiler architect. Return JSON only.",
                schema=_B1_STAGE_A_SCHEMA,
                task="morphism_proposal",
                slot="reasoning",
                temperature=0.1,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )

        neon = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian cross-target compiler auditor (`Neon`). Propose a 4-slot 5-bit `(mem, op, b0, b1, jnz)` "
                    "`rom_program` combining `ADD`, `STORE`, `JNZ`, and `LOAD` to test bit-exact `(PC, ACC, RAM[0], RAM[1])` "
                    "equivalence between continuous RK4 `SOLEngine` basins and 32/64-bit `SOL-WAVEGUIDE-RC2`. "
                    "Keep `audit_rationale` to 1-2 concise sentences."
                ),
                system="You are an adversarial cross-target equivalence verifier. Return JSON only.",
                schema=_B1_NEON_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        raw_rom = neon.get("rom_program") or []
        neon_rom: List[Tuple[int, int, int, int, int]] = [
            (_b(w.get("mem", 0)), _b(w.get("op", 0)), _b(w.get("b0", 0)), _b(w.get("b1", 0)), _b(w.get("jnz", 0)))
            for w in raw_rom[:4]
            if isinstance(w, dict)
        ]
        if len(neon_rom) != 4:
            neon_rom = [
                (0, 1, 1, 0, 0),  # ADD 1 -> ACC=01
                (1, 1, 0, 0, 0),  # STORE [0] -> RAM[0]=01
                (0, 1, 1, 1, 0),  # ADD 3 (-1) -> ACC=00
                (1, 0, 0, 0, 0),  # LOAD [0] -> ACC=01
            ]

        soc_code = soc_lumina_code or (self.library.load_component("load_store_soc_2bit") or "")
        assert soc_code, "Expected load_store_soc_2bit component in Coding Library"

        # 1. Execute BOTH programs on continuous RK4 `SOLEngine` physics AND 32/64-bit Waveguide (`STRICT_ONLY` + `LOWEST_SIMULATED_CYCLES`)
        rk4_canon = execute_stored_rom_on_rk4_load_store_soc(soc_code, CANONICAL_LOAD_STORE_ROM, CANONICAL_LOAD_STORE_RUN_EN)
        rk4_neon = execute_stored_rom_on_rk4_load_store_soc(soc_code, neon_rom, [1, 1, 1, 1, 1, 0])

        cross_target_cycles = 0
        for rom_prog, seq, rk4_trace in (
            (CANONICAL_LOAD_STORE_ROM, CANONICAL_LOAD_STORE_RUN_EN, rk4_canon["trace"]),
            (neon_rom, [1, 1, 1, 1, 1, 0], rk4_neon["trace"]),
        ):
            for w in (32, 64):
                for auto_flag in (False, True):
                    wg_res = execute_compiled_rom_on_waveguide(rom_prog, seq, width=w, autotune=auto_flag)
                    assert wg_res["oracle_match"] is True
                    assert wg_res["ram0_ram1_alias"] == "NO_ALIAS"
                    assert wg_res["trace"] == rk4_trace, (
                        f"Cross-target mismatch (width={w}, autotune={auto_flag}): WG={wg_res['trace']} vs RK4={rk4_trace}"
                    )
                    cross_target_cycles += len(seq)

        # 2. Also verify combinational `MicroALU2Bit` (`32/32` truth table) lowered through `execute_combinational_logos_on_waveguide`!
        alu_src = self.library.load_component("micro_alu_2bit") or ""
        _, alu_prog = compile_lumina_source(alu_src)
        alu_task = TASKS["micro_alu_2bit"]
        comb_vectors = 0
        for op_b, a0_b, b0_b, a1_b, b1_b in alu_task["input_space"]:
            wg_out = execute_combinational_logos_on_waveguide(
                alu_prog,
                {"Basin_OP": op_b, "Basin_A0": a0_b, "Basin_B0": b0_b, "Basin_A1": a1_b, "Basin_B1": b1_b},
                ("Basin_Y0", "Basin_Y1", "Basin_Cout"),
                width=32,
            )
            exp_y0, exp_y1, exp_c = alu_task["expected_fn"](op_b, a0_b, b0_b, a1_b, b1_b)
            assert (wg_out["Basin_Y0"], wg_out["Basin_Y1"], wg_out["Basin_Cout"]) == (exp_y0, exp_y1, exp_c)
            comb_vectors += 1

        idx_a1 = self._history_len()
        if self.verbose:
            print(
                f"    [B1] Cross-Target Verified: {cross_target_cycles} RK4<->Waveguide (32b/64b) SoC cycles + "
                f"{comb_vectors}/32 combinational MicroALU2Bit vectors matched bit-for-bit!"
            )

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Bridge.LuminaToWaveguideCompiler",
            theorem_name="lumina_to_waveguide_step_simulation_sound",
            witness_name="lumina_to_waveguide_step_simulation_witness",
            prompt_body=(
                "Formalize the Cross-Target `Lumina LoadStoreSoC2Bit -> SOL-WAVEGUIDE-RC2` Compiler Simulation Theorem (`C174` — Claim #208) in Lean 4.36.0:\n"
                "- Define `structure Instr5 where (mem : Bool) (op : Bool) (imm : Nat) (jnz : Bool) deriving DecidableEq`.\n"
                "- Define `structure SoCState where (pc : Nat) (acc : Nat) (m0 : Nat) (m1 : Nat) deriving DecidableEq`.\n"
                "- Define `structure WaveguideState where (r0 : Nat) (r1 : Nat) (cell0 : Nat) (cellStride4 : Nat) deriving DecidableEq`.\n"
                "- Define `def encodeSoC (s : SoCState) : WaveguideState := ⟨s.pc % 4, s.acc % 4, s.m0 % 4, s.m1 % 4⟩`.\n"
                "- Define `def decodeWG (w : WaveguideState) : SoCState := ⟨w.r0 % 4, w.r1 % 4, w.cell0 % 4, w.cellStride4 % 4⟩`.\n"
                "- Define `def stepLuminaSoC (rom : Nat → Instr5) (runEn : Bool) (s : SoCState) : SoCState :=`\n"
                "  `let sN : SoCState := ⟨s.pc % 4, s.acc % 4, s.m0 % 4, s.m1 % 4⟩;`\n"
                "  `if !runEn then sN else`\n"
                "  `let ins := rom sN.pc; let nxt := (sN.pc + 1) % 4;`\n"
                "  `if ins.jnz then { sN with pc := if sN.acc != 0 then ins.imm % 4 else nxt }`\n"
                "  `else if ins.mem then`\n"
                "    `if ins.op then (if ins.imm % 2 == 0 then { sN with pc := nxt, m0 := sN.acc } else { sN with pc := nxt, m1 := sN.acc })`\n"
                "    `else { sN with pc := nxt, acc := if ins.imm % 2 == 0 then sN.m0 else sN.m1 }`\n"
                "  `else if ins.op then { sN with pc := nxt, acc := (sN.acc + (ins.imm % 4)) % 4 }`\n"
                "  `else { sN with pc := nxt, acc := (Nat.xor sN.acc (ins.imm % 4)) % 4 }`.\n"
                "- Define `def execWaveguideLowered (rom : Nat → Instr5) (runEn : Bool) (w : WaveguideState) : WaveguideState :=`\n"
                "  `let r0 := w.r0 % 4; let r1 := w.r1 % 4; let c0 := w.cell0 % 4; let c4 := w.cellStride4 % 4;`\n"
                "  `if !runEn then ⟨r0, r1, c0, c4⟩ else`\n"
                "  `let ins := rom r0; let nxt := (r0 + 1) % 4;`\n"
                "  `if ins.jnz then ⟨if r1 != 0 then ins.imm % 4 else nxt, r1, c0, c4⟩`\n"
                "  `else if ins.mem then`\n"
                "    `if ins.op then (if ins.imm % 2 == 0 then ⟨nxt, r1, r1, c4⟩ else ⟨nxt, r1, c0, r1⟩)`\n"
                "    `else ⟨nxt, if ins.imm % 2 == 0 then c0 else c4, c0, c4⟩`\n"
                "  `else if ins.op then ⟨nxt, (r1 + (ins.imm % 4)) % 4, c0, c4⟩`\n"
                "  `else ⟨nxt, (Nat.xor r1 (ins.imm % 4)) % 4, c0, c4⟩`.\n"
                "- Prove `lumina_to_waveguide_step_simulation_sound : ∀ (rom : Nat → Instr5) (runEn : Bool) (s : SoCState),`\n"
                "  `execWaveguideLowered rom runEn (encodeSoC s) = encodeSoC (stepLuminaSoC rom runEn s) ∧`\n"
                "  `decodeWG (execWaveguideLowered rom runEn (encodeSoC s)) = stepLuminaSoC rom runEn s`.\n"
                "  (Hint: notice `decodeWG (encodeSoC x)` reduces via `% 4` idempotency `Nat.mod_mod` since every field of `stepLuminaSoC` is already `< 4`, or prove `encodeSoC` equality first by `cases runEn` and case-splitting `ins.jnz`, `ins.mem`, `ins.op`!).\n"
                "- Prove `lumina_to_waveguide_step_simulation_witness : ∃ (rom : Nat → Instr5) (s0 : SoCState), decodeWG (execWaveguideLowered rom true (encodeSoC s0)) = stepLuminaSoC rom true s0 ∧ (stepLuminaSoC rom true s0).m1 = 3`."
            ),
        )
        idx_b1 = self._history_len()

        return MissionPCCReceipt(
            mission_id="B1_lumina_to_waveguide_compiler",
            claim_id="C174",
            category="Cross-Target Compiler Bridge",
            component_name=None,
            uses_components=[],
            lumina_code=None,
            lean_namespace="AMB.Bridge.LuminaToWaveguideCompiler",
            theorem_name="lumina_to_waveguide_step_simulation_sound",
            witness_name="lumina_to_waveguide_step_simulation_witness",
            full_theorem_name="AMB.Bridge.LuminaToWaveguideCompiler.lumina_to_waveguide_step_simulation_sound",
            full_witness_name="AMB.Bridge.LuminaToWaveguideCompiler.lumina_to_waveguide_step_simulation_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "cross_target_cycles_verified": cross_target_cycles,
                "combinational_alu_vectors_verified": comb_vectors,
                "widths_verified": [32, 64],
                "autotune_and_strict_parity": True,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Mission B2 (`C175` — Claim #209): Word-Strided Memory Alias Disambiguation
    # ------------------------------------------------------------------
    def run_mission_b2_waveguide_memory_alias_disambiguation(self) -> MissionPCCReceipt:
        if self.verbose:
            print("\n[B2] Stage A (effort=high): Auditing Word-Strided NO_ALIAS Wavefronts vs Unstrided MAY_ALIAS...")
        idx_a0 = self._history_len()

        _ = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Select `slot_count` (`4`) to benchmark word-strided `addr = slot * (width // 8)` `NO_ALIAS` parallel "
                    "wavefront compression against unstrided `addr = slot` `MAY_ALIAS` serialization on `SOL-WAVEGUIDE-RC2`. "
                    "Keep `design_notes` to 1-2 concise sentences."
                ),
                system="You are a superscalar memory-disambiguation compiler engineer. Return JSON only.",
                schema=_B2_STAGE_A_SCHEMA,
                task="morphism_proposal",
                slot="reasoning",
                temperature=0.1,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )

        neon = _unwrap_json(
            self.backend.complete_json_proposal(
                prompt=(
                    "Act as a Lakatosian memory-hazard auditor (`Neon`). Propose 4 integer `payload_values` in `[1, 255]` "
                    "to test parallel multi-slot `STORE`/`LOAD` equivalence and dynamic-register `UNKNOWN_ALIAS` barrier safety. "
                    "Keep `audit_rationale` to 1-2 concise sentences."
                ),
                system="You are a formal memory-consistency auditor. Return JSON only.",
                schema=_B2_NEON_SCHEMA,
                task="counterexample_search",
                slot="fallback",
                temperature=0.2,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            )
        )
        vals = [max(1, min(255, int(v))) for v in (neon.get("payload_values") or [])[:4]]
        while len(vals) < 4:
            vals.append(17 * (len(vals) + 1))

        # 1. Verify unstrided (0, 1) MAY_ALIAS vs word-strided (0, 4) NO_ALIAS at width=32 and (0, 8) at width=64
        un_0 = build_waveguide_memory_access(WideWordProgramInstruction("STORE", "R1", 0), 0, 32)
        un_1 = build_waveguide_memory_access(WideWordProgramInstruction("STORE", "R2", 1), 1, 32)
        assert classify_waveguide_memory_alias(un_0, un_1) == "MAY_ALIAS"
        assert validate_waveguide_memory_reorder_safety(un_0, un_1) is False

        for w in (32, 64):
            st_0 = build_waveguide_memory_access(WideWordProgramInstruction("STORE", "R1", word_slot_to_waveguide_address(0, w)), 0, w)
            st_1 = build_waveguide_memory_access(WideWordProgramInstruction("STORE", "R2", word_slot_to_waveguide_address(1, w)), 1, w)
            assert classify_waveguide_memory_alias(st_0, st_1) == "NO_ALIAS"
            assert validate_waveguide_memory_reorder_safety(st_0, st_1) is True

        # RAR (`LOAD` / `LOAD` on identical address) -> MUST_ALIAS but reorder_safe == True
        rar_a = build_waveguide_memory_access(WideWordProgramInstruction("LOAD", "R1", 0), 0, 32)
        rar_b = build_waveguide_memory_access(WideWordProgramInstruction("LOAD", "R2", 0), 1, 32)
        assert classify_waveguide_memory_alias(rar_a, rar_b) == "MUST_ALIAS"
        assert validate_waveguide_memory_reorder_safety(rar_a, rar_b) is True

        # Dynamic register address -> UNKNOWN_ALIAS barrier (`reorder_safe == False`)
        dyn_a = build_waveguide_memory_access(WideWordProgramInstruction("STORE", "R1", "R5"), 0, 32)
        assert classify_waveguide_memory_alias(dyn_a, rar_a) == "UNKNOWN_ALIAS"
        assert validate_waveguide_memory_reorder_safety(dyn_a, rar_a) is False

        # 2. Measure actual Waveguide scoreboard wavefront compression: unstrided (0,1,2,3) vs strided (0,4,8,12)
        def _run_multi_store(strided: bool) -> Tuple[int, List[int]]:
            addrs = [word_slot_to_waveguide_address(i, 32) if strided else i for i in range(4)]
            prog = [WideWordProgramInstruction("LOAD_IMM", f"R{i + 1}", vals[i]) for i in range(4)]
            prog += [WideWordProgramInstruction("STORE", f"R{i + 1}", addrs[i]) for i in range(4)]
            prog.append(WideWordProgramInstruction("HALT"))
            cfg = WaveguideControlMemoryBridgeConfig(
                width=32,
                enable_scoreboard_scheduling=True,
                enable_memory_alias_analysis=True,
                enable_cost_model=True,
                enable_deterministic_autotuning=True,
                autotuning_policy=LOWEST_SIMULATED_CYCLES,
            )
            st = build_waveguide_control_memory_state(width=32, config=cfg)
            rep = execute_waveguide_control_memory_program(prog, st, cfg)
            assert rep.success and rep.oracle_match
            sched_cycles = int((rep.scoreboard_scheduler_report or {}).get("scheduled_cycle_estimate", len(prog)))
            mem_out = [int(st.memory.cells.get(a, 0)) for a in addrs]
            return sched_cycles, mem_out

        unstrided_wf, unstrided_mem = _run_multi_store(strided=False)
        strided_wf, strided_mem = _run_multi_store(strided=True)
        assert unstrided_mem == vals and strided_mem == vals
        assert strided_wf < unstrided_wf, f"Expected strided wavefronts ({strided_wf}) < unstrided ({unstrided_wf})"

        idx_a1 = self._history_len()
        if self.verbose:
            print(f"    [B2] Alias & Wavefront Verified: unstrided={unstrided_wf} wavefronts vs word-strided={strided_wf} wavefronts!")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Bridge.WaveguideMemoryAliasDisambiguation",
            theorem_name="word_strided_no_alias_and_store_commute_sound",
            witness_name="word_strided_no_alias_and_store_commute_witness",
            prompt_body=(
                "Formalize Word-Strided Waveguide Memory Alias Disambiguation & Store/Load Commutativity (`C175` — Claim #209) in Lean 4.36.0:\n"
                "- Define `def rangesOverlap (s1 e1 s2 e2 : Nat) : Bool := decide (s1 ≤ e2 ∧ s2 ≤ e1)` (valid closed-interval overlap for `s1 ≤ e1` and `s2 ≤ e2`; do NOT use `Nat.max` or `Nat.min`, which do not exist in Lean 4.36.0 core prelude!).\n"
                "- Define `def strided4Overlap (slot1 slot2 : Nat) : Bool := rangesOverlap (slot1 * 4) (slot1 * 4 + 3) (slot2 * 4) (slot2 * 4 + 3)`.\n"
                "- Define `def memStore (m : Nat → Nat) (addr val : Nat) : Nat → Nat := fun a => if a = addr then val else m a`.\n"
                "- Prove `word_strided_no_alias_and_store_commute_sound : ∀ (m : Nat → Nat) (slot1 slot2 v1 v2 a : Nat),`\n"
                "  `rangesOverlap 0 3 1 4 = true ∧`\n"
                "  `(slot1 ≠ slot2 → strided4Overlap slot1 slot2 = false) ∧`\n"
                "  `(slot1 ≠ slot2 → (memStore m (slot1 * 4) v1) (slot2 * 4) = m (slot2 * 4)) ∧`\n"
                "  `(slot1 ≠ slot2 → memStore (memStore m (slot1 * 4) v1) (slot2 * 4) v2 a = memStore (memStore m (slot2 * 4) v2) (slot1 * 4) v1 a)`.\n"
                "  (Hint: unfold `strided4Overlap`, `rangesOverlap`; use `decide_eq_false` + `omega` for disjointness, and `by_cases h1 : a = slot2 * 4` / `by_cases h2 : a = slot1 * 4` + `simp [memStore, h1, h2]` + `omega` for store commutativity!).\n"
                "- Prove `word_strided_no_alias_and_store_commute_witness : ∃ (s1 s2 : Nat), s1 ≠ s2 ∧ rangesOverlap s1 (s1 + 3) s2 (s2 + 3) = true ∧ strided4Overlap s1 s2 = false`."
            ),
        )
        idx_b1 = self._history_len()

        return MissionPCCReceipt(
            mission_id="B2_waveguide_memory_alias_disambiguation",
            claim_id="C175",
            category="Cross-Target Compiler Bridge",
            component_name=None,
            uses_components=[],
            lumina_code=None,
            lean_namespace="AMB.Bridge.WaveguideMemoryAliasDisambiguation",
            theorem_name="word_strided_no_alias_and_store_commute_sound",
            witness_name="word_strided_no_alias_and_store_commute_witness",
            full_theorem_name="AMB.Bridge.WaveguideMemoryAliasDisambiguation.word_strided_no_alias_and_store_commute_sound",
            full_witness_name="AMB.Bridge.WaveguideMemoryAliasDisambiguation.word_strided_no_alias_and_store_commute_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "unstrided_wavefronts": unstrided_wf,
                "strided_wavefronts": strided_wf,
                "wavefront_speedup_ratio": round(unstrided_wf / max(1, strided_wf), 4),
                "dynamic_barrier_rejected": True,
                "rar_commutativity_verified": True,
            },
            stage_telemetry={
                "stage_a": self._summarize_slice(idx_a0, idx_a1),
                "stage_b": self._summarize_slice(idx_a1, idx_b1),
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Unified Runner (`L7`, `L8`, `B1`, `B2`)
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
            ("L7_scratchpad_regfile_2x2bit", self.run_mission_l7_scratchpad_regfile_2x2bit),
            ("L8_depth5_load_store_soc_2bit", self.run_mission_l8_depth5_load_store_soc_2bit),
            ("B1_lumina_to_waveguide_compiler", self.run_mission_b1_lumina_to_waveguide_compiler),
            ("B2_waveguide_memory_alias_disambiguation", self.run_mission_b2_waveguide_memory_alias_disambiguation),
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
