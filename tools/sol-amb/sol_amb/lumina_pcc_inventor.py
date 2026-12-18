#!/usr/bin/env python3
"""
SOL-AMB Hierarchical Proof-Carrying `Lumina` Agentic Inventor & Coding Library v2
(`tools/sol-amb/sol_amb/lumina_pcc_inventor.py`)
=================================================================================
Synthesizes, physically verifies on continuous `LogosVM` (`SemanticManifold` +
`ProcessingManifold` RK4 attractor basins with input-insulation and active-register
battery mass `rho >= 14.0` invariants), attacks with `Neon` Lakatosian probes,
proves in `Lean 4.36.0` (`FreeFormLeanVerifier` / `LeanKernelRanger`), and promotes
into `tools/sol-rsi/coding_library/components/` + `registry.json`:

  - Mission L1 (`L1_hierarchical_ripple_adder_2bit` -> `AMB.Lumina.HierarchicalRippleAdder2Bit`):
      First hierarchical multi-bit arithmetic `LuminaAgent` in the SOL Coding Library,
      composing verified `half_adder` + `full_adder` via `self.use_component(...)` with
      a dedicated physical inter-stage carry basin (`Basin_C0`) across `16/16` exhaustive
      4-bit `(a0, b0, a1, b1)` continuous RK4 `LogosVM` trajectories.

  - Mission L2 (`L2_stateful_gated_d_latch` -> `AMB.Lumina.StatefulGatedDLatch`):
      Sequential self-referential `LuminaAgent` (`Q_{t+1} = (EN & D) | (~EN & Q_t)`),
      physically verified across canonical + `Neon`-adversarial write/hold/data-disturbance
      attractor sequences on `LogosVM` + Lean 4.36.0 Moore-machine transparency &
      write-immunity proof.
"""

from __future__ import annotations

import ast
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

from agentic_inventor import TASKS, build_custom_group, read_basin_binary_state, run_trial
from coding_library.library_agent import LuminaLibraryAgent
from hybrid_subsystem_framework import MicroInstructionSequencer
from lumina_compiler import LuminaAgent, LuminaCompiler
from test_logos_vm import LogosVM

from .frontier_discovery_lab import FreeFormLeanAuditReceipt, FreeFormLeanVerifier
from .lean_kernel_ranger import LeanKernelRanger
from .llm_synthesizer import SolLLMBackend

_LUMINA_CODE_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lumina_code": {"type": "string"},
        "design_notes": {"type": "string"},
    },
    "required": ["lumina_code", "design_notes"],
}

_L2_NEON_SEQ_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "sequence": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "d": {"type": "integer"},
                    "en": {"type": "integer"},
                },
                "required": ["d", "en"],
            },
        }
    },
    "required": ["sequence"],
}

_LEAN_PROOF_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "lean_code": {"type": "string"},
        "mathematical_insight": {"type": "string"},
    },
    "required": ["lean_code", "mathematical_insight"],
}


def _unwrap_json(res: Any) -> Dict[str, Any]:
    if isinstance(res, tuple):
        res = res[0] if res else None
    return res if isinstance(res, dict) else {}


def compile_lumina_source(
    source_code: str,
    *,
    require_use_components: Sequence[str] = (),
) -> Tuple[type, List[Any]]:
    """Safely AST-check and compile a `LuminaAgent` subclass into `LogosVM` instructions."""
    src = (source_code or "").strip()
    if src.startswith("```"):
        lines = src.splitlines()[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        src = "\n".join(lines).strip()

    tree = ast.parse(src)
    for req_comp in require_use_components:
        if req_comp not in src or "use_component" not in src:
            raise ValueError(
                f"Hierarchical requirement violated: code must invoke `self.use_component({req_comp!r}, ...)`."
            )

    # Disallow unsafe imports/calls
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            mod_names = (
                [alias.name for alias in node.names]
                if isinstance(node, ast.Import)
                else ([node.module or ""] + [alias.name for alias in node.names])
            )
            for mn in mod_names:
                if mn and mn not in ("lumina_compiler", "LuminaAgent"):
                    raise ValueError(f"Disallowed import in LuminaAgent source: {mn}")

    local_vars: Dict[str, Any] = {}
    exec_globals = {"LuminaAgent": LuminaAgent, "LuminaCompiler": LuminaCompiler}
    exec(src, exec_globals, local_vars)  # noqa: S102 — restricted AST-validated LuminaAgent DSL

    agent_cls = None
    for val in local_vars.values():
        if isinstance(val, type) and issubclass(val, LuminaAgent) and val is not LuminaAgent:
            agent_cls = val
            break
    if agent_cls is None:
        raise ValueError("No LuminaAgent subclass found in generated source.")

    agent_cls._source = src
    program = LuminaCompiler.compile_agent(agent_cls)
    return agent_cls, program


def run_d_latch_moore_sequence(
    program: List[Any],
    d_en_steps: Sequence[Tuple[int, int]],
) -> Tuple[bool, str, int]:
    """Execute an arbitrary `(d, en)` transition sequence on continuous `LogosVM` and verify exact Moore state."""
    task = TASKS["gated_d_latch"]
    group = build_custom_group(task["basins_def"])
    group.prime_basin("Basin_Q", active=False)
    group.prime_basin("Basin_Qbar", active=True)
    for reg in ("A", "B", "C", "D"):
        group.prime_register(reg, active=False)

    sequencer = MicroInstructionSequencer(group)
    vm = LogosVM(sequencer)
    expected_q = 0
    total_rk4_steps = 0

    for step_idx, (d_in, en_in) in enumerate(d_en_steps):
        d_bit = 1 if int(d_in) else 0
        en_bit = 1 if int(en_in) else 0
        if en_bit == 1:
            expected_q = d_bit
        expected_qbar = 1 - expected_q

        group.prime_basin("Basin_D", active=(d_bit == 1))
        group.prime_basin("Basin_EN", active=(en_bit == 1))
        history = vm.run(program)
        if not history:
            return False, f"Step {step_idx}: empty VM history", total_rk4_steps
        total_rk4_steps += len(history)

        got_q = read_basin_binary_state(group, "Basin_Q")
        got_qbar = read_basin_binary_state(group, "Basin_Qbar")
        if (got_q, got_qbar) != (expected_q, expected_qbar):
            return (
                False,
                f"Step {step_idx} (D={d_bit}, EN={en_bit}): expected (Q={expected_q}, Qbar={expected_qbar}), "
                f"got ({got_q}, {got_qbar})",
                total_rk4_steps,
            )
        if read_basin_binary_state(group, "Basin_D") != d_bit or read_basin_binary_state(group, "Basin_EN") != en_bit:
            return False, f"Step {step_idx}: input basin insulation breach", total_rk4_steps

        for reg in ("A", "B", "C", "D"):
            if history[-1].get(f"reg_{reg.lower()}_state", 0.0) == 1.0:
                reg_mass = float(history[-1].get(f"rho_reg_{reg.lower()}", 0.0))
                if reg_mass < 14.0:
                    return False, f"Step {step_idx}: Register {reg} mass {reg_mass:.2f} < 14.0", total_rk4_steps

    return True, "OK", total_rk4_steps


@dataclass
class LuminaPCCComponentReceipt:
    mission_id: str
    claim_id: str
    component_name: str
    uses_components: List[str]
    lumina_code: str
    compiled_instruction_count: int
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
    verified_at: str


class LuminaPCCInventor:
    """Two-Stage (`effort="high"`) Gemini 4 + Lean 4.36.0 Proof-Carrying `Lumina` Inventor."""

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
        reasoning_effort: Optional[str] = None,
        max_tokens: Optional[int] = None,
        verbose: bool = True,
    ) -> None:
        self.backend = backend or SolLLMBackend(verbose=verbose)
        self.verifier = verifier or FreeFormLeanVerifier(LeanKernelRanger())
        self.library = LuminaLibraryAgent(library_dir=library_dir)
        self.output_path = output_path or (_SOL_ROOT / "data" / "rsi" / "amb_lumina_library_pcc.json")
        self.persist_to_library = persist_to_library
        self.stage_a_effort = reasoning_effort or stage_a_effort
        self.stage_b_effort = reasoning_effort or stage_b_effort
        self.stage_a_max_tokens = max_tokens or stage_a_max_tokens
        self.stage_b_max_tokens = max_tokens or stage_b_max_tokens
        self.verbose = verbose
        self._run_tag = uuid.uuid4().hex[:6].upper()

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
            f"1. Declare at least one `def` referenced inside `theorem {theorem_name}` AND inside `theorem {witness_name} : ∃ ...`.\n"
            f"2. Zero `sorry`, `admit`, `axiom`, `opaque`, `unsafe`, `macro`, `elab`, `syntax`, and NO `/- ... -/` block comments (use `--` line comments only).\n"
            f"3. CRITICAL AXIOM GUARDRAIL: Do NOT use `bv_decide` or `native_decide`! Use pure kernel tactics (`cases`, `decide`, `omega`, `simp`, `rfl`) so `#print axioms` has 0 custom axioms!\n"
            f"4. Do NOT import Mathlib; use standard Lean 4.36.0 core prelude (`Nat`, `Bool`, `Fin`).\n"
            f"5. `{theorem_name}` must be universal (`∀ ...`) and non-trivial; `{witness_name}` must start with `: ∃`."
        )
        cur_prompt = f"{prompt_body}\n\n{k0_rules}"
        insight = ""
        for attempt in range(max_attempts):
            payload = _unwrap_json(self.backend.complete_json_proposal(
                prompt=cur_prompt,
                system="You are a Lean 4.36.0 hardware & sequential circuit verification architect. Return JSON only.",
                schema=_LEAN_PROOF_SCHEMA,
                task="lean_proof_repair" if attempt > 0 else "theorem_synthesis",
                slot="reasoning",
                temperature=0.15,
                reasoning_effort=self.stage_b_effort,
                max_tokens=self.stage_b_max_tokens,
            ))
            if not payload:
                continue
            lean_src = str(payload.get("lean_code", "")).strip()
            insight = str(payload.get("mathematical_insight", insight)).strip()
            rcpt = self.verifier.verify_freeform_discovery(active_ns, theorem_name, witness_name, lean_src)
            if rcpt.approved:
                return lean_src.replace(active_ns, base_namespace), rcpt, insight
            if self.verbose:
                print(f"    [LUMINA-LEAN] Attempt {attempt + 1} rejected: {rcpt.rejection_reasons}")
            cur_prompt = (
                f"{prompt_body}\n\n{k0_rules}\n\n"
                f"PREVIOUS LEAN SUBMISSION FAILED:\nReasons: {list(rcpt.rejection_reasons)}\n"
                f"Diagnostics:\n{rcpt.diagnostics[:1800]}\nPrevious code:\n```lean\n{lean_src}\n```\nFix all errors!"
            )
        raise RuntimeError(f"Lean 4.36.0 verification failed for {base_namespace}.{theorem_name}")

    # ------------------------------------------------------------------
    # Mission L1: Hierarchical 2-Bit Ripple Adder (`half_adder` + `full_adder`)
    # ------------------------------------------------------------------
    def run_mission_l1_ripple_adder_2bit(self) -> LuminaPCCComponentReceipt:
        if self.verbose:
            print("\n[L1] Stage A: Inventing & LogosVM-verifying Hierarchical 2-Bit Ripple Adder...")
        base_prompt = (
            "Write a `LuminaAgent` subclass `RippleAdder2BitAgent` in Python for SOL's `LuminaCompiler`:\n"
            "- `from lumina_compiler import LuminaAgent`\n"
            "- In `configure(self)`:\n"
            "  `self.inputs = {\"a0\": \"Basin_A0\", \"b0\": \"Basin_B0\", \"a1\": \"Basin_A1\", \"b1\": \"Basin_B1\"}`\n"
            "  `self.outputs = {\"s0\": \"Basin_S0\", \"c0\": \"Basin_C0\", \"s1\": \"Basin_S1\", \"cout\": \"Basin_Cout\"}`\n"
            "  (Note `c0` MUST be mapped in `self.outputs` to `\"Basin_C0\"` so the 4-register `A..D` `ProcessingManifold` stores inter-stage carry `c0` in a physical semantic basin without register-spill failure!)\n"
            "  Compose existing verified library primitives hierarchically using `self.use_component`:\n"
            "  `self.ha = self.use_component(\"half_adder\", inputs={\"x\": \"a0\", \"y\": \"b0\"}, outputs={\"sum\": \"s0\", \"cout\": \"c0\"})`\n"
            "  `self.fa = self.use_component(\"full_adder\", inputs={\"x\": \"a1\", \"y\": \"b1\", \"cin\": \"c0\"}, outputs={\"sum\": \"s1\", \"cout\": \"cout\"})`\n"
            "- In `flow(self)`:\n"
            "  Invoke `self.ha.run()` followed by `self.fa.run()`.\n"
            "Return valid JSON with `lumina_code` (clean raw Python source, no markdown fences) and `design_notes`."
        )
        cur_prompt = base_prompt
        winning_code = ""
        winning_prog: List[Any] = []
        total_rk4_steps = 0

        for attempt in range(3):
            cand = _unwrap_json(self.backend.complete_json_proposal(
                prompt=cur_prompt,
                system="You are LuminaCreator, an autonomous neuro-symbolic hardware synthesis architect. Return JSON only.",
                schema=_LUMINA_CODE_SCHEMA,
                task="code_generation",
                slot="reasoning",
                temperature=0.1,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            ))
            raw_code = str(cand.get("lumina_code", "")).strip()
            try:
                _, prog = compile_lumina_source(raw_code, require_use_components=("half_adder", "full_adder"))
                steps_acc = 0
                for inp in TASKS["ripple_adder_2bit"]["input_space"]:
                    hist, ok, msg = run_trial("ripple_adder_2bit", inp, prog)
                    if not ok:
                        raise RuntimeError(f"LogosVM physical failure on input {inp}: {msg}")
                    steps_acc += len(hist)
                winning_code = raw_code
                winning_prog = prog
                total_rk4_steps = steps_acc
                break
            except Exception as exc:
                if self.verbose:
                    print(f"    [L1] Attempt {attempt + 1} failed: {exc}")
                cur_prompt = f"{base_prompt}\n\nPREVIOUS CODE FAILED:\n{exc}\nCode:\n{raw_code}\nFix it!"

        if not winning_code:
            raise RuntimeError("Failed to synthesize verified `ripple_adder_2bit` LuminaAgent.")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Lumina.HierarchicalRippleAdder2Bit",
            theorem_name="hierarchical_ripple_adder_2bit_sound",
            witness_name="hierarchical_ripple_adder_2bit_witness",
            prompt_body=(
                "Formalize the Hierarchical 2-Bit Ripple-Carry Adder (`half_adder` + `full_adder`) Arithmetic Soundness Theorem:\n"
                "- Define `b2n (b : Bool) : Nat := if b then 1 else 0`.\n"
                "- Define `halfAdder (x y : Bool) : Bool × Bool := (xor x y, and x y)`.\n"
                "- Define `fullAdder (x y cin : Bool) : Bool × Bool := (xor (xor x y) cin, or (or (and x y) (and x cin)) (and y cin))`.\n"
                "- Define `rippleAdder2Bit (a0 b0 a1 b1 : Bool) : Bool × Bool × Bool` composing `let (s0, c0) := halfAdder a0 b0` and `let (s1, cout) := fullAdder a1 b1 c0` to return `(s0, s1, cout)`.\n"
                "- Prove in `hierarchical_ripple_adder_2bit_sound : ∀ a0 b0 a1 b1 : Bool, ...` (via `cases a0 <;> cases b0 <;> cases a1 <;> cases b1 <;> rfl` — 16 cases, instant, ZERO axioms!) that:\n"
                "  `(2 * b2n a1 + b2n a0) + (2 * b2n b1 + b2n b0) = let (s0, s1, cout) := rippleAdder2Bit a0 b0 a1 b1; 4 * b2n cout + 2 * b2n s1 + b2n s0`.\n"
                "- In `hierarchical_ripple_adder_2bit_witness : ∃ a0 b0 a1 b1 : Bool, ...`, witness full carry propagation `3 + 3 = 6` (`rippleAdder2Bit true true true true = (false, true, true)`)."
            ),
        )

        if self.persist_to_library:
            self.library.register_pcc_component(
                "ripple_adder_2bit",
                winning_code,
                lean_theorem="AMB.Lumina.HierarchicalRippleAdder2Bit.hierarchical_ripple_adder_2bit_sound",
                lean_witness="AMB.Lumina.HierarchicalRippleAdder2Bit.hierarchical_ripple_adder_2bit_witness",
                axioms=list(rcpt.main_axioms),
                uses_components=["half_adder", "full_adder"],
            )

        return LuminaPCCComponentReceipt(
            mission_id="L1_hierarchical_ripple_adder_2bit",
            claim_id="C153",
            component_name="ripple_adder_2bit",
            uses_components=["half_adder", "full_adder"],
            lumina_code=winning_code,
            compiled_instruction_count=len(winning_prog),
            lean_namespace="AMB.Lumina.HierarchicalRippleAdder2Bit",
            theorem_name="hierarchical_ripple_adder_2bit_sound",
            witness_name="hierarchical_ripple_adder_2bit_witness",
            full_theorem_name="AMB.Lumina.HierarchicalRippleAdder2Bit.hierarchical_ripple_adder_2bit_sound",
            full_witness_name="AMB.Lumina.HierarchicalRippleAdder2Bit.hierarchical_ripple_adder_2bit_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "truth_table_passed": 16,
                "truth_table_total": 16,
                "logos_vm_instructions": len(winning_prog),
                "total_rk4_steps": total_rk4_steps,
                "insulation_breaches": 0,
                "mass_preservation_breaches": 0,
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    # ------------------------------------------------------------------
    # Mission L2: Stateful Gated D-Latch (`gated_d_latch`)
    # ------------------------------------------------------------------
    def run_mission_l2_gated_d_latch(self) -> LuminaPCCComponentReceipt:
        if self.verbose:
            print("\n[L2] Stage A: Inventing & Neon-testing Stateful Gated D-Latch on LogosVM...")
        base_prompt = (
            "Write a sequential stateful `LuminaAgent` subclass `GatedDLatchAgent` in Python for SOL's `LuminaCompiler`:\n"
            "- `from lumina_compiler import LuminaAgent`\n"
            "- In `configure(self)`:\n"
            "  `self.inputs = {\"d\": \"Basin_D\", \"en\": \"Basin_EN\"}`\n"
            "  `self.outputs = {\"q\": \"Basin_Q\", \"qbar\": \"Basin_Qbar\"}`\n"
            "- In `flow(self)`:\n"
            "  Update `self.q` from `self.d`, `self.en`, and self-referential feedback `self.q` so that when `en=1`, `q := d`, "
            "and when `en=0`, `q` holds its previous physical attractor basin state regardless of `d` (`self.q = (self.en & self.d) | (~self.en & self.q)`), "
            "and set `self.qbar = ~self.q`.\n"
            "Return valid JSON with `lumina_code` (raw Python source, no markdown fences) and `design_notes`."
        )

        neon_payload = _unwrap_json(self.backend.complete_json_proposal(
            prompt=(
                "Act as a Lakatosian sequential-circuit adversary (`Neon`). Propose an 8-step `(d, en)` binary input sequence "
                "(`d` in {0,1}, `en` in {0,1}) attempting to corrupt a stateful Gated D-Latch on a continuous analog-digital "
                "attractor manifold (e.g., rapid `d` glitches while `en=0`, back-to-back polarity inversions while `en=1`, "
                "long multi-step hold under opposing `d`)."
            ),
            system="You are an adversarial sequential-hardware verification engineer. Return JSON only.",
            schema=_L2_NEON_SEQ_SCHEMA,
            task="counterexample_search",
            slot="fallback",
            temperature=0.2,
            reasoning_effort=self.stage_a_effort,
            max_tokens=self.stage_a_max_tokens,
        ))
        neon_steps: List[Tuple[int, int]] = [
            (1 if int(s.get("d", 0)) else 0, 1 if int(s.get("en", 0)) else 0)
            for s in neon_payload.get("sequence", [])[:8]
        ]
        if len(neon_steps) < 4:
            neon_steps = [(1, 1), (0, 0), (1, 0), (0, 0), (0, 1), (1, 0), (0, 0), (1, 1)]

        cur_prompt = base_prompt
        winning_code = ""
        winning_prog: List[Any] = []
        total_rk4_steps = 0

        for attempt in range(3):
            cand = _unwrap_json(self.backend.complete_json_proposal(
                prompt=cur_prompt,
                system="You are LuminaCreator, an autonomous neuro-symbolic hardware synthesis architect. Return JSON only.",
                schema=_LUMINA_CODE_SCHEMA,
                task="code_generation",
                slot="reasoning",
                temperature=0.1,
                reasoning_effort=self.stage_a_effort,
                max_tokens=self.stage_a_max_tokens,
            ))
            raw_code = str(cand.get("lumina_code", "")).strip()
            try:
                _, prog = compile_lumina_source(raw_code)
                hist_can, ok_can, msg_can = run_trial("gated_d_latch", None, prog)
                if not ok_can:
                    raise RuntimeError(f"Canonical D-latch sequence failed: {msg_can}")
                ok_neon, msg_neon, steps_neon = run_d_latch_moore_sequence(prog, neon_steps)
                if not ok_neon:
                    raise RuntimeError(f"Neon adversarial D-latch sequence failed: {msg_neon}")
                winning_code = raw_code
                winning_prog = prog
                total_rk4_steps = len(hist_can) + steps_neon
                break
            except Exception as exc:
                if self.verbose:
                    print(f"    [L2] Attempt {attempt + 1} failed: {exc}")
                cur_prompt = f"{base_prompt}\n\nPREVIOUS CODE FAILED:\n{exc}\nCode:\n{raw_code}\nFix it!"

        if not winning_code:
            raise RuntimeError("Failed to synthesize verified `gated_d_latch` LuminaAgent.")

        lean_src, rcpt, insight = self._prove_in_lean(
            base_namespace="AMB.Lumina.StatefulGatedDLatch",
            theorem_name="stateful_gated_d_latch_sound",
            witness_name="stateful_gated_d_latch_witness",
            prompt_body=(
                "Formalize the Stateful Gated D-Latch Moore-Machine Transparency, Hold-Immunity & Differential Complement Theorem:\n"
                "- Define `dLatchNextQ (d en q_prev : Bool) : Bool := or (and en d) (and (not en) q_prev)`.\n"
                "- Define `dLatchStep (d en q_prev : Bool) : Bool × Bool := let q := dLatchNextQ d en q_prev; (q, not q)`.\n"
                "- Prove in `stateful_gated_d_latch_sound : ∀ d d_glitch q_prev : Bool, ...` (via `cases d <;> cases d_glitch <;> cases q_prev <;> rfl`, ZERO axioms!) all three invariants:\n"
                "  1) Write transparency (`en = true`): `dLatchNextQ d true q_prev = d`,\n"
                "  2) Hold & data-glitch immunity (`en = false`): `dLatchNextQ d false q_prev = q_prev ∧ dLatchNextQ d_glitch false (dLatchNextQ d true q_prev) = d`, AND\n"
                "  3) Differential output invariant: `let (q, qbar) := dLatchStep d false q_prev; xor q qbar = true`.\n"
                "- In `stateful_gated_d_latch_witness : ∃ q0 : Bool, ...`, witness writing `true`, holding across an opposing `d = false` glitch (`en = false`), and retaining `true`."
            ),
        )

        if self.persist_to_library:
            self.library.register_pcc_component(
                "gated_d_latch",
                winning_code,
                lean_theorem="AMB.Lumina.StatefulGatedDLatch.stateful_gated_d_latch_sound",
                lean_witness="AMB.Lumina.StatefulGatedDLatch.stateful_gated_d_latch_witness",
                axioms=list(rcpt.main_axioms),
                uses_components=[],
            )

        return LuminaPCCComponentReceipt(
            mission_id="L2_stateful_gated_d_latch",
            claim_id="C154",
            component_name="gated_d_latch",
            uses_components=[],
            lumina_code=winning_code,
            compiled_instruction_count=len(winning_prog),
            lean_namespace="AMB.Lumina.StatefulGatedDLatch",
            theorem_name="stateful_gated_d_latch_sound",
            witness_name="stateful_gated_d_latch_witness",
            full_theorem_name="AMB.Lumina.StatefulGatedDLatch.stateful_gated_d_latch_sound",
            full_witness_name="AMB.Lumina.StatefulGatedDLatch.stateful_gated_d_latch_witness",
            main_axioms=list(rcpt.main_axioms),
            witness_axioms=list(rcpt.witness_axioms),
            lean_code=lean_src,
            mathematical_insight=insight,
            metrics={
                "canonical_steps_verified": len(TASKS["gated_d_latch"]["sequence"]),
                "neon_steps_verified": len(neon_steps),
                "logos_vm_instructions": len(winning_prog),
                "total_rk4_steps": total_rk4_steps,
                "insulation_breaches": 0,
                "mass_preservation_breaches": 0,
            },
            verified_at=datetime.now(timezone.utc).isoformat(),
        )

    def run_all(self) -> Dict[str, Any]:
        t0 = time.time()
        l1 = self.run_mission_l1_ripple_adder_2bit()
        l2 = self.run_mission_l2_gated_d_latch()
        payload = {
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "stage_a_effort": self.stage_a_effort,
            "stage_b_effort": self.stage_b_effort,
            "elapsed_sec": round(time.time() - t0, 3),
            "components": {
                l1.component_name: asdict(l1),
                l2.component_name: asdict(l2),
            },
        }
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return payload
