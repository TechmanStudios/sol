#!/usr/bin/env python3
"""
Gemini 4 Open-Ended Conjecture & Lean 4.36.0 Proof Repair Engine
(`tools/sol-amb/sol_amb/llm_synthesizer.py`)
================================================================
Drives open-ended mathematical conjecture generation and compiler-guided Lean 4
proof synthesis using `SolLLM` (`gemini-4-carbon` reasoning/primary with automatic
failover to `gemini-4-neon`), gated by:
  1. Lakatosian boolean / operator-polymorphism counterexample pre-filtering,
  2. TCB dual compilation (`RealizerDSLSpec` -> locked Lean 4 goal + total Python pass),
  3. Real `Lean 4.36.0` (`LeanKernelRanger`) verification (`0` `sorry`s, `0` custom axioms).
"""

from __future__ import annotations

import json
import sys
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Protocol, Sequence, Tuple, Union

_THIS_DIR = Path(__file__).resolve().parent
_SOL_ROOT = _THIS_DIR.parent.parent.parent
_SOL_LLM_DIR = _SOL_ROOT / "tools" / "sol-llm"
if str(_SOL_LLM_DIR) not in sys.path:
    sys.path.insert(0, str(_SOL_LLM_DIR))

from client import SolLLM

from .contracts import (
    GenesisConjectureCapsule,
    KernelVerificationReceipt,
    SymbolicConjectureCapsule,
)
from .lean_kernel_ranger import LeanKernelRanger
from .realizer_dsl import (
    CompiledASTRewritePass,
    CompiledBarrierPass,
    CompiledContinuousPhysicsPass,
    CompiledWaveguidePass,
    ContinuousPhysicsSpec,
    EquationalRewriteSpec,
    GateCloneBarrierSpec,
    WaveguidePhysicsSpec,
    compile_continuous_physics_spec,
    compile_equational_rewrite,
    compile_gate_clone_barrier,
    compile_waveguide_physics_spec,
    lakatos_check_continuous_physics,
    lakatos_check_equational_rewrite,
    lakatos_check_gate_clone_barrier,
    lakatos_check_waveguide_physics,
)

ALLOWED_GEMINI4_MODELS: Tuple[str, ...] = ("gemini-4-carbon", "gemini-4-neon")


class LLMJsonBackend(Protocol):
    """Protocol for structured JSON generation (live Gemini 4 `SolLLM` or deterministic replay)."""

    def complete_json_proposal(
        self,
        prompt: str,
        system: str,
        schema: Dict[str, Any],
        task: str = "theorem_synthesis",
        slot: str = "reasoning",
        temperature: Optional[float] = None,
        reasoning_effort: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ) -> Tuple[Optional[Dict[str, Any]], str, str]:
        """Returns `(parsed_dict, error_or_raw, model_id)`."""
        ...


class SolLLMBackend:
    """
    Live `SolLLM` backend strictly enforcing the Gemini 4 family (`gemini-4-carbon` / `gemini-4-neon`).
    """

    def __init__(
        self,
        llm: Optional[SolLLM] = None,
        budget_overrides: Optional[Dict[str, Any]] = None,
        verbose: bool = True,
        role_model_override: Optional[str] = None,
    ) -> None:
        default_overrides = {
            "max_tokens_per_call": 12288,
            "max_calls_per_cycle": 1000,
            "max_cost_per_cycle_usd": 25.0,
            "max_cost_per_day_usd": 25.0,
            "max_calls_per_minute": 300,
            "max_calls_per_day": 10000,
            "max_retries": 2,
            "timeout_sec": 150,
        }
        if budget_overrides:
            default_overrides.update(budget_overrides)
        self.llm = llm or SolLLM(budget=default_overrides, verbose=verbose)
        self.role_model_override = role_model_override
        self.last_response_meta: Dict[str, Any] = {}
        self.call_history: List[Dict[str, Any]] = []
        self._history_lock = threading.RLock()

    def has_fatal_quota_error(self) -> bool:
        return bool(getattr(self.llm, "fatal_quota_error", None))

    @staticmethod
    def resolve_slot_for_model(model_or_slot: Optional[str], default_slot: str = "reasoning") -> str:
        if not model_or_slot:
            return default_slot
        lowered = model_or_slot.strip().lower()
        if lowered in ("gemini-4-neon", "neon", "fallback"):
            return "fallback"
        if lowered in ("gemini-4-carbon", "carbon", "reasoning"):
            return "reasoning"
        if lowered == "primary":
            return "primary"
        return default_slot

    def complete_json_proposal(
        self,
        prompt: str,
        system: str,
        schema: Dict[str, Any],
        task: str = "theorem_synthesis",
        slot: str = "reasoning",
        temperature: Optional[float] = None,
        reasoning_effort: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ) -> Tuple[Optional[Dict[str, Any]], str, str]:
        effective_slot = self.resolve_slot_for_model(self.role_model_override, default_slot=slot)
        resp = self.llm.complete_json(
            prompt=prompt,
            system=system,
            schema=schema,
            task=task,
            temperature=temperature,
            max_tokens=max_tokens,
            slot=effective_slot,
            reasoning_effort=reasoning_effort,
        )
        meta = {
            "model": resp.model,
            "role": resp.role,
            "slot_requested": effective_slot,
            "task": task,
            "reasoning_effort": getattr(resp, "reasoning_effort", ""),
            "input_tokens": resp.input_tokens,
            "output_tokens": resp.output_tokens,
            "visible_output_tokens": getattr(resp, "visible_output_tokens", resp.output_tokens),
            "thinking_tokens": getattr(resp, "thinking_tokens", 0),
            "finish_reason": getattr(resp, "finish_reason", ""),
            "cost_usd": resp.cost_usd,
            "latency_sec": resp.latency_sec,
            "success": resp.success,
            "fatal_quota": getattr(resp, "fatal_quota", False),
            "error": resp.error,
        }
        with self._history_lock:
            self.last_response_meta = meta
            self.call_history.append(dict(meta))
        if resp.success and resp.model:
            if not any(tag in resp.model for tag in ALLOWED_GEMINI4_MODELS):
                raise RuntimeError(
                    f"Model governance violation: received '{resp.model}', "
                    f"but only {ALLOWED_GEMINI4_MODELS} are permitted!"
                )
        if not resp.success or not isinstance(resp.parsed, dict):
            return None, resp.error or resp.content or "Empty/non-dict JSON response", resp.model or "unknown"
        return resp.parsed, resp.content, resp.model


class ScriptedReplayLLMBackend:
    """
    Deterministic offline replay backend for CI / unit tests of multi-round
    Lakatosian counterexample refutation and real `Lean 4.36.0` proof repair.
    """

    def __init__(
        self,
        responses: Union[Sequence[Dict[str, Any]], Callable[[int, str], Dict[str, Any]]],
        model_label: str = "gemini-4-carbon-replay",
    ) -> None:
        self._responses = responses
        self.model_label = model_label
        self.calls: List[Dict[str, Any]] = []

    def has_fatal_quota_error(self) -> bool:
        return False

    def complete_json_proposal(
        self,
        prompt: str,
        system: str,
        schema: Dict[str, Any],
        task: str = "theorem_synthesis",
        slot: str = "reasoning",
        temperature: Optional[float] = None,
        reasoning_effort: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ) -> Tuple[Optional[Dict[str, Any]], str, str]:
        idx = len(self.calls)
        self.calls.append(
            {
                "turn": idx,
                "task": task,
                "slot": slot,
                "temperature": temperature,
                "reasoning_effort": reasoning_effort,
                "max_tokens": max_tokens,
                "prompt": prompt,
                "system": system,
            }
        )
        if callable(self._responses):
            payload = self._responses(idx, prompt)
        else:
            if idx >= len(self._responses):
                return None, f"Replay script exhausted at turn {idx}", self.model_label
            payload = dict(self._responses[idx])
        return payload, json.dumps(payload), self.model_label


class ZeroLLMGuardBackend:
    """
    Cold-boot guard backend permitting ZERO LLM calls (`call_count == 0`).
    Raises an AssertionError immediately if any synthesis or repair call is attempted.
    """

    def __init__(self) -> None:
        self.call_count: int = 0

    def has_fatal_quota_error(self) -> bool:
        return False

    def complete_json_proposal(
        self,
        prompt: str,
        system: str,
        schema: Dict[str, Any],
        task: str = "theorem_synthesis",
        slot: str = "reasoning",
        temperature: Optional[float] = None,
        reasoning_effort: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ) -> Tuple[Optional[Dict[str, Any]], str, str]:
        self.call_count += 1
        raise AssertionError(
            f"ZeroLLMGuardBackend violation: unexpected LLM call #{self.call_count} "
            f"(task={task}, slot={slot}) during zero-LLM cold-boot hydration!"
        )


@dataclass
class SynthesisTurnRecord:
    round_idx: int
    model_used: str
    proposal_payload: Optional[Dict[str, Any]]
    lakatos_feedback: str = ""
    lean_rejection: str = ""
    lean_diagnostics: str = ""
    approved: bool = False


@dataclass
class SynthesizedRewriteResult:
    succeeded: bool
    spec: Optional[EquationalRewriteSpec] = None
    capsule: Optional[SymbolicConjectureCapsule] = None
    compiled_pass: Optional[CompiledASTRewritePass] = None
    kernel_receipt: Optional[KernelVerificationReceipt] = None
    history: List[SynthesisTurnRecord] = field(default_factory=list)


@dataclass
class SynthesizedCloneBarrierResult:
    succeeded: bool
    spec: Optional[GateCloneBarrierSpec] = None
    capsule: Optional[GenesisConjectureCapsule] = None
    compiled_pass: Optional[CompiledBarrierPass] = None
    kernel_receipt: Optional[KernelVerificationReceipt] = None
    history: List[SynthesisTurnRecord] = field(default_factory=list)


@dataclass
class SynthesizedContinuousPhysicsResult:
    succeeded: bool
    spec: Optional[ContinuousPhysicsSpec] = None
    capsule: Optional[Union[SymbolicConjectureCapsule, GenesisConjectureCapsule]] = None
    compiled_pass: Optional[CompiledContinuousPhysicsPass] = None
    kernel_receipt: Optional[KernelVerificationReceipt] = None
    history: List[SynthesisTurnRecord] = field(default_factory=list)


@dataclass
class SynthesizedWaveguideResult:
    succeeded: bool
    spec: Optional[WaveguidePhysicsSpec] = None
    capsule: Optional[Union[SymbolicConjectureCapsule, GenesisConjectureCapsule]] = None
    compiled_pass: Optional[CompiledWaveguidePass] = None
    kernel_receipt: Optional[KernelVerificationReceipt] = None
    history: List[SynthesisTurnRecord] = field(default_factory=list)


REWRITE_SYSTEM_PROMPT = """\
You are an Autopoietic Mathematical Theorist and Lean 4.36.0 Formal Proof Engineer for the SOL Engine.
Your task is to inspect valid but hardware-bloated Lumina boolean circuit programs, discover a universal
equational rewrite law `lhs_pattern => rhs_pattern` that strictly reduces hardware gate complexity, and
supply a complete, zero-`sorry`, zero-custom-axiom Lean 4.36.0 tactic proof.

TCB Dual-Compiler Rules:
1. `lhs_pattern` and `rhs_pattern` must be pure Python/Lumina boolean expressions using ONLY:
   - Schematic variables from `{a, b, c}` (NO constants `True`/`False`/`0`/`1`, NO `self.`)
   - Operators: bitwise NOT `~x`, bitwise AND `x & y`, bitwise OR `x | y`, bitwise XOR `x ^ y`,
     or conditional `t if c else f`.
2. Variable preservation: every variable appearing in `rhs_pattern` MUST appear in `lhs_pattern`.
3. Strict gate reduction: `rhs_pattern` MUST have strictly lower hardware gate cost than `lhs_pattern`
   (`Var=0`, `~=1`, `&/|/^=2`, `if-else=3`).
4. Lean 4.36.0 Goal Environment (Core Lean 4 only — NO Mathlib tactics like `ring` or `tauto`!):
   The TCB compiles your patterns (`~x` -> `(!x)`, `x & y` -> `(x && y)`, `x | y` -> `(x || y)`,
   `x ^ y` -> `(xor x y)`, `t if c else f` -> `(if c then t else f)`) into:
     `theorem thm_<rule_id> : ∀ (a b c : Bool), <lhs_lean> = <rhs_lean> := by`
       `<your lean_proof_tactics>`
   In pure Lean 4.36.0 Core, finite `Bool` identities can be proved constructively via
   `intro a b c; cases a <;> cases b <;> cases c <;> rfl` (or `decide`).
   Do NOT write `theorem`, `by` header declarations, `sorry`, or `axiom` inside `lean_proof_tactics`—
   provide ONLY the tactic lines inside the `by` block!
"""

REWRITE_JSON_SCHEMA: Dict[str, Any] = {
    "rule_id": "short_snake_case_identifier",
    "description": "Concise mathematical statement of the equational supercompilation identity",
    "lhs_pattern": "Python boolean expression over {a, b, c} matching redundant pattern in traces",
    "rhs_pattern": "Strictly simpler equivalent Python boolean expression over subset of lhs variables",
    "lean_proof_tactics": "Lean 4.36.0 Core tactic body proving `∀ (a b c : Bool), <lhs> = <rhs>`",
}

CLONE_GENESIS_SYSTEM_PROMPT = """\
You are an Autopoietic Mathematical Theorist executing Phase 3 Constructive Ontological Genesis (`ΔL`)
in Lean 4.36.0 for the SOL Engine when Ontological Tension `Ξ_t > Ξ_crit` fires.

You will be given:
  (a) Empirical traces of failed Lumina circuit mutations that ESCAPED all existing barriers and wasted
      thousands of RK4 PDE simulation steps, and
  (b) The boolean truth tables of the target synthesis tasks.

Your mission is to apply Emil Post's Functional Completeness / Polymorphism theory to invent a new
inductive operator sub-algebra (`allowed_ops`) and a preserved `k`-ary boolean relation `R ⊆ Bool^k`
(`1 <= k <= 4`) that:
  1. Every operator used in the unpruned failed circuits (`allowed_ops ⊆ ["NOT", "XOR", "AND", "OR", "ITE"]`)
     preserves componentwise on `Bool^k`, AND
  2. The target task output violates on at least one `k`-tuple of input rows whose coordinates all lie in `R`!

TCB Lean 4.36.0 Genesis Environment (Core Lean 4 only — NO Mathlib!):
Inside `namespace AMB.Synth.Clone_<clone_id>`, the TCB automatically generates:
  - `inductive CloneExpr : Type` with `.varE : Nat → CloneExpr` plus constructors ONLY for your `allowed_ops`
    in order `["NOT" -> .notE s, "AND" -> .andE e1 e2, "OR" -> .orE e1 e2, "XOR" -> .xorE e1 e2, "ITE" -> .iteE ec et ef]`.
    (Note: constructors appear in the exact order you list `allowed_ops`!)
  - `def evalClone (e : CloneExpr) (env : Nat → Bool) : Bool`
  - `def relClone (u1 ... uk : Bool) : Bool` (DNF over your `preserved_tuples`)
  - Theorem 1 signature (you provide ONLY `lean_preservation_tactics` inside `by`):
      `theorem clone_preserves_rel (e : CloneExpr) (env1 ... envk : Nat → Bool)`
      `    (h_vars : ∀ v : Nat, relClone (env1 v) ... (envk v) = true) :`
      `    relClone (evalClone e env1) ... (evalClone e envk) = true := by`
  - Theorem 2 signature (you provide ONLY `lean_bridge_tactics` inside `by`):
      `theorem clone_barrier (e : CloneExpr) (targetFn : (Nat → Bool) → Bool)`
      `    (env1 ... envk : Nat → Bool)`
      `    (h_in : ∀ v : Nat, relClone (env1 v) ... (envk v) = true)`
      `    (h_viol : relClone (targetFn env1) ... (targetFn envk) = false) :`
      `    ¬ (∀ env : Nat → Bool, evalClone e env = targetFn env) := by`

Lean 4.36.0 Core Proof Guidance:
- Do NOT use Mathlib tactics (`tauto`, `aesop`, `linarith`) and NEVER use `sorry` or `axiom`.
- In `lean_preservation_tactics`: `induction e with` handles `| varE v => exact h_vars v`, and for each
  constructor in `allowed_ops` (e.g. `| andE e1 e2 ih1 ih2 =>`), unfolding `relClone` at the hypotheses and goal,
  simplifying `evalClone`, `revert`ing the induction hypotheses, and case-splitting on each `evalClone sub env_j`
  followed by `<;> decide` discharges finite boolean polymorphism obligations cleanly in Core Lean 4!
- In `lean_bridge_tactics`: `intro h_eq`, apply `have h_p := clone_preserves_rel e env1 ... envk h_in`,
  rewrite `evalClone e env_j` using `h_eq env_j` and `h_viol`, and finish with `contradiction` (or `cases h_p`).
"""

CLONE_GENESIS_JSON_SCHEMA: Dict[str, Any] = {
    "clone_id": "short_snake_case_identifier",
    "description": "Mathematical description of the invented ΔL operator clone and polymorphism relation R",
    "allowed_ops": ["SUBSET_OF_NOT_XOR_AND_OR_ITE"],
    "relation_arity": 2,
    "preserved_tuples": [[False, False], [False, True]],
    "lean_preservation_tactics": "Lean 4.36.0 Core tactic body for `clone_preserves_rel`",
    "lean_bridge_tactics": "Lean 4.36.0 Core tactic body for `clone_barrier`",
}

CONTINUOUS_PHYSICS_SYSTEM_PROMPT = """\
You are an Autopoietic Mathematical Physicist and Lean 4.36.0 Formal Proof Engineer for the
continuous 140-node / 845-edge `SOLEngine` dynamical manifold (`tools/sol-core/sol_engine.py`).

`SOLPhysics.step(dt, c_press, damping)` evolves continuous node densities `rho_i >= 0`, pressures
`p_i = c_press * ln(1 + rho_i / m_i)`, phase-gated Lighthouse edge fluxes `F_e` (where `spirit-spirit`
edges freeze during `cos(10 * omega * t) >= 0.2` and wake when `< 0.2`, and half-awake `bridge-spirit` /
`bridge-tech` edges break skew-symmetry when `c_press > 0`), and Jeans stellar collapse (`J >= 18.0`
sets `isStellar = True`, scaling damping by `starDampingFactor = 0.18`).

Given empirical continuous `SOLEngine` traces, select the matching `law_family` (not yet admitted),
configure exact physical boundary guards so Lakatosian `SOLEngine` probes pass without counterexample,
and write pure Core Lean 4.36.0 inductive proofs (NO Mathlib, NO `sorry`, NO `axiom`, NO `AMB.SOL.Continuous`!):

1. `"isobaric_exponential_fast_forward"` (Channel Ia exact fast-forward when `c_press == 0` & `flux == 0`):
   - TCB Lean 4 Goal inside `namespace AMB.Synth.Cont_<law_id>`:
       `def stepIso (factor rho : Int) : Int := factor * rho`
       `def iterIso (factor : Int) : Nat → Int → Int | 0, rho => rho | n + 1, rho => stepIso factor (iterIso factor n rho)`
       `def powIso (base : Int) : Nat → Int | 0 => 1 | n + 1 => base * powIso base n`
       `theorem thm_cont (factor : Int) (N : Nat) (rho0 : Int) : iterIso factor N rho0 = powIso factor N * rho0 := by`
         `<your lean_proof_tactics>`
     (Tip: `induction N` with `simp [iterIso, powIso]` and `simp only [iterIso, stepIso, powIso]; rw [ih, Int.mul_assoc]`!)

2. `"causal_lightcone_barrier"` (Channel II finite-speed graph-geodesic light-cone barrier):
   - TCB Lean 4 Goals inside `namespace AMB.Synth.Cont_<law_id>`:
       `def iterRho (stepFn : (Nat → Int) → (Nat → Int)) : Nat → (Nat → Int) → (Nat → Int)`
       `  | 0, r0 => r0 | n + 1, r0 => stepFn (iterRho stepFn n r0)`
       Theorem A (`lean_proof_tactics`):
       `theorem lightcone_zero (adj : Nat → Nat → Bool) (dist : Nat → Nat)`
       `    (stepFn : (Nat → Int) → (Nat → Int)) (rho0 : Nat → Int)`
       `    (h_seed : ∀ v : Nat, 0 < dist v → rho0 v = 0)`
       `    (h_lip  : ∀ u v : Nat, adj u v = true → dist v ≤ dist u + 1)`
       `    (h_loc  : ∀ (rho : Nat → Int) (v : Nat), rho v = 0 → (∀ u : Nat, adj u v = true → rho u = 0) → stepFn rho v = 0) :`
       `    ∀ (N v : Nat), N < dist v → iterRho stepFn N rho0 v = 0 := by`
       Theorem B (`lean_bridge_tactics`):
       `theorem thm_cont (adj : Nat → Nat → Bool) (dist : Nat → Nat)`
       `    (stepFn : (Nat → Int) → (Nat → Int)) (rho0 : Nat → Int)`
       `    (h_seed : ∀ v : Nat, 0 < dist v → rho0 v = 0)`
       `    (h_lip  : ∀ u v : Nat, adj u v = true → dist v ≤ dist u + 1)`
       `    (h_loc  : ∀ (rho : Nat → Int) (v : Nat), rho v = 0 → (∀ u : Nat, adj u v = true → rho u = 0) → stepFn rho v = 0)`
       `    (N targetNode : Nat) (thresh : Int) (h_outside : N < dist targetNode) (h_pos : 0 < thresh) :`
       `    ¬ (thresh ≤ iterRho stepFn N rho0 targetNode) := by`

3. `"contractive_mass_flux_enclosure"` (Phase 3 `ΔL` Genesis 3-bucket Mass + Awake/Sleeping-Spirit Flux Cone):
   - TCB Lean 4 Goals inside `namespace AMB.Synth.Cont_<law_id>`:
       `structure ConeBox where (uM : Nat) (uFAlw : Nat) (uFSs : Nat)`
       `def Dominates (u s : ConeBox) : Prop := s.uM ≤ u.uM ∧ s.uFAlw ≤ u.uFAlw ∧ s.uFSs ≤ u.uFSs`
       `def iterCone (stepOp : Nat → ConeBox → ConeBox) : Nat → ConeBox → ConeBox`
       `  | 0, u0 => u0 | n + 1, u0 => stepOp n (iterCone stepOp n u0)`
       Theorem A (`lean_proof_tactics`):
       `theorem cone_enclosure (stepOp : Nat → ConeBox → ConeBox) (realTraj : Nat → ConeBox) (u0 : ConeBox)`
       `    (h_mono : ∀ (n : Nat) (a b : ConeBox), Dominates a b → Dominates (stepOp n a) (stepOp n b))`
       `    (h_init : Dominates u0 (realTraj 0))`
       `    (h_step : ∀ n : Nat, Dominates (stepOp n (realTraj n)) (realTraj (n + 1))) :`
       `    ∀ N : Nat, Dominates (iterCone stepOp N u0) (realTraj N) := by`
       Theorem B (`lean_bridge_tactics`):
       `theorem cone_barrier (stepOp : Nat → ConeBox → ConeBox) (realTraj : Nat → ConeBox) (u0 : ConeBox)`
       `    (h_mono : ∀ (n : Nat) (a b : ConeBox), Dominates a b → Dominates (stepOp n a) (stepOp n b))`
       `    (h_init : Dominates u0 (realTraj 0))`
       `    (h_step : ∀ n : Nat, Dominates (stepOp n (realTraj n)) (realTraj (n + 1)))`
       `    (N targetMass : Nat) (h_prune : (iterCone stepOp N u0).uM < targetMass) :`
       `    ¬ (targetMass ≤ (realTraj N).uM) := by`
"""

CONTINUOUS_PHYSICS_JSON_SCHEMA: Dict[str, Any] = {
    "law_id": "short_snake_case_identifier",
    "description": "Mathematical statement of the continuous SOLEngine manifold theorem",
    "law_family": "isobaric_exponential_fast_forward | causal_lightcone_barrier | contractive_mass_flux_enclosure",
    "requires_zero_c_press": True,
    "requires_zero_initial_flux": True,
    "max_hops_per_step": 1,
    "include_sleeping_spirit_bucket": True,
    "use_stellar_damping_floor": True,
    "lean_proof_tactics": "Core Lean 4.36.0 tactic body for primary induction theorem",
    "lean_bridge_tactics": "Core Lean 4.36.0 tactic body for bridge theorem (required for lightcone & cone_enclosure)",
}

WAVEGUIDE_PHYSICS_SYSTEM_PROMPT = """\
You are an Autopoietic Formal Compiler Architect and Lean 4.36.0 Proof Engineer for the
SOL Waveguide & Wideword RC2 Proof-Carrying Code (PCC) Pipeline (`tools/sol-core/`).

Given empirical bottleneck or failure traces from Wideword microcode execution, inter-lane
parallel-prefix carry propagation, or Phase-Division Multiplexed (PDM) multi-carrier wave
demodulation, select the matching `law_family` (not yet admitted), configure exact safety
guards so Lakatosian Wideword/PrefixCarry/PDM probes pass without counterexample, and author
pure Core Lean 4.36.0 proofs (NO Mathlib, NO `sorry`, NO `axiom`, NO `AMB.SOL.Waveguide`!):

1. `"wideword_algebraic_compaction"` (Channel Ia flag-safe wideword microcode supercompilation):
   - Note: Naive elimination (`MOV`) fails when a prior `ADD` set `carry=1` and a downstream `JC`
     branches on carry (`preserve_alu_flags` MUST be `true`!).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def wvXor : List Bool → List Bool → List Bool | a :: as, b :: bs => (xor a b) :: wvXor as bs | _, _ => []`
       `def isZeroWord : List Bool → Bool | [] => true | b :: bs => (!b) && isZeroWord bs`
       `structure ALUState where (acc : List Bool) (zFlag : Bool) (cFlag : Bool)`
       `def execXorPair (x y : List Bool) (_prevC : Bool) : ALUState :=`
       `  let r := wvXor (wvXor x y) y; { acc := r, zFlag := isZeroWord r, cFlag := false }`
       `def execFlagSafeId (x : List Bool) : ALUState := { acc := x, zFlag := isZeroWord x, cFlag := false }`
       `theorem thm_wg (x y : List Bool) (prevC : Bool) (h_len : y.length = x.length) :`
       `    execXorPair x y prevC = execFlagSafeId x := by`
         `<your lean_proof_tactics>`
     (Tip: prove `have h_xor : ∀ (u v : List Bool), v.length = u.length → wvXor (wvXor u v) v = u` by
      `intro u; induction u with | nil => ... | cons a as ih => intro v hv; cases v with | nil => simp at hv | cons b bs => ...`
      using `have hb : xor (xor a b) b = a := by cases a <;> cases b <;> rfl`, then `dsimp only [execXorPair, execFlagSafeId]; rw [h_xor x y h_len]`!)

2. `"prefix_carry_tree_associativity"` (Channel Ia Kogge-Stone Carry-Lookahead Semigroup):
   - Note: Carry composition `(hi ∘ lo)` is associative (`right_to_left_msb_first` MUST be `true`!)
     but NON-COMMUTATIVE (`lo ∘ hi != hi ∘ lo`).
   - TCB Lean 4 Goals inside `namespace AMB.Synth.WG_<law_id>`:
       `structure GPSig where (g : Bool) (p : Bool)`
       `def gpComp (hi lo : GPSig) : GPSig := { g := hi.g || (hi.p && lo.g), p := hi.p && lo.p }`
       `def evalGP (s : GPSig) (cIn : Bool) : Bool := s.g || (s.p && cIn)`
       Theorem A (`lean_proof_tactics`):
       `theorem gp_assoc (hi mid lo : GPSig) : gpComp hi (gpComp mid lo) = gpComp (gpComp hi mid) lo := by`
       Theorem B (`lean_bridge_tactics`):
       `theorem thm_wg (hi lo : GPSig) (cIn : Bool) : evalGP (gpComp hi lo) cIn = evalGP hi (evalGP lo cIn) := by`
     (Tip: destruct `GPSig` fields with `cases hi with | mk gh ph => ...` and `cases gh <;> cases ph <;> ... <;> rfl`!)

3. `"pdm_orthogonal_carrier_closure"` (Phase 3 `ΔL` Genesis: PDM Quadrature Carrier Orthogonality & Collision Barrier):
   - Note: `PDMByteSlice` requires 8 pairwise distinct `(period, quadrature)` carriers
     (`require_distinct_period_quadrature=true`) and `min_amplitude_threshold >= 0.5` (`est_amp > 0.5` detector).
   - TCB Lean 4 Goals inside `namespace AMB.Synth.WG_<law_id>`:
       `structure CarrierPair where (modeA : Nat) (modeB : Nat)`
       `def spec2 (p : CarrierPair) (b0 b1 : Bool) (amp : Int) (m : Nat) : Int :=`
       `  (if m == p.modeA then (if b0 then amp else 0) else 0) + (if m == p.modeB then (if b1 then amp else 0) else 0)`
       Theorem A (`lean_proof_tactics`):
       `theorem orthogonal_proj_exact (p : CarrierPair) (b0 b1 : Bool) (amp : Int)`
       `    (h_orth : (p.modeA == p.modeB) = false) :`
       `    spec2 p b0 b1 amp p.modeA = (if b0 then amp else 0) := by`
       Theorem B (`lean_bridge_tactics`):
       `theorem pdm_collision_barrier (p : CarrierPair) (amp : Int)`
       `    (h_coll : p.modeA = p.modeB) (demod : (Nat → Int) → Bool × Bool) :`
       `    ¬ (∀ b0 b1 : Bool, demod (spec2 p b0 b1 amp) = (b0, b1)) := by`
     (Tip for Theorem A: `have hs : (p.modeA == p.modeA) = true := by simp`, then `simp only [spec2, hs, h_orth, Bool.false_eq_true, ite_true, ite_false, Int.add_zero]`.
      Tip for Theorem B: `intro h_all; have h1 := h_all true false; have h2 := h_all false true; have h_eq : spec2 p true false amp = spec2 p false true amp := by funext m; simp only [spec2, h_coll]; cases (m == p.modeB) <;> simp; rw [h_eq, h2] at h1; injection h1 with h_tf; cases h_tf`!)

4. `"branch_diamond_predication_lowering"` (Channel Ia store-free, dead-flag branch-diamond `SELECT` lowering):
   - Note: `PSTORE_WO` inside untaken branch arms corrupts memory (`forbid_predicated_memory_stores=true`),
     and `SELECT`/`CMOV*` preserve status flags so arm-local flag writes must not be externally visible
     (`require_dead_arm_flags=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def updR (f : Nat → Int) (idx : Nat) (v : Int) (q : Nat) : Int := if q == idx then v else f q`
       `structure DState where (regs : Nat → Int) (flag : Bool) (mem : Nat → Int)`
       `def execBranched (cond : Bool) (dst : Nat) (vT vE : Int) (_fT _fE postFlag : Bool) (st : DState) : DState :=`
       `  { regs := if cond then updR st.regs dst vT else updR st.regs dst vE, flag := postFlag, mem := st.mem }`
       `def execPredicated (cond : Bool) (dst : Nat) (vT vE : Int) (postFlag : Bool) (st : DState) : DState :=`
       `  { regs := updR st.regs dst (if cond then vT else vE), flag := postFlag, mem := st.mem }`
       `theorem thm_wg (cond : Bool) (dst : Nat) (vT vE : Int) (fT fE postFlag : Bool) (st : DState) :`
       `    execPredicated cond dst vT vE postFlag st = execBranched cond dst vT vE fT fE postFlag st := by`
     (Tip: `cases cond <;> rfl`!)

5. `"superblock_wavefront_hazard_commutativity"` (Channel Ia scoreboard superblock & memory-shard non-interference):
   - Note: Overlapping static memory-shard `STORE`/`LOAD` pairs cannot execute in the same parallel
     wavefront (`enforce_raw_war_waw_and_shard_disjointness=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def updS (f : Nat → Int) (idx : Nat) (v : Int) (q : Nat) : Int := if q == idx then v else f q`
       `structure WFState where (regs : Nat → Int) (mem : Nat → Int)`
       `def execStore (slotW srcR : Nat) (st : WFState) : WFState := { st with mem := updS st.mem slotW (st.regs srcR) }`
       `def execLoad (dstR slotR : Nat) (st : WFState) : WFState := { st with regs := updS st.regs dstR (st.mem slotR) }`
       `def execParallelStoreLoad (slotW srcR dstR slotR : Nat) (st : WFState) : WFState :=`
       `  { regs := updS st.regs dstR (st.mem slotR), mem := updS st.mem slotW (st.regs srcR) }`
       `theorem thm_wg (slotW srcR dstR slotR : Nat) (st : WFState) (h_disj : (slotR == slotW) = false) :`
       `    execLoad dstR slotR (execStore slotW srcR st) = execParallelStoreLoad slotW srcR dstR slotR st := by`
     (Tip: `dsimp only [execLoad, execStore, execParallelStoreLoad, updS]; simp only [h_disj, Bool.false_eq_true, ite_false]`!)

6. `"v1_channel_kernel_fusion"` (Channel Ia Micro-ISA v1 `WG_CHAN_SEND`/`ROUTE`/`RECV` kernel motif fusion):
   - Note: Duplicate `WG_CHAN_RECV` under `clear_on_recv=True` causes `CHANNEL_ROUTE_CONFLICT`
     (`forbid_duplicate_clear_on_recv_channel=true`), and `WG_CHAN_ROUTE` requires `route_mask != 0`
     (`require_nonzero_route_mask=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def updC {α : Type} (f : Nat → α) (idx : Nat) (v : α) (q : Nat) : α := if q == idx then v else f q`
       `structure CSlot where (valid : Bool) (val : Nat)`
       `structure CState where (regs : Nat → Nat) (chans : Nat → CSlot)`
       `def cSend (ch srcR : Nat) (st : CState) : CState := { st with chans := updC st.chans ch { valid := true, val := st.regs srcR } }`
       `def cRoute (dstCh srcCh mask : Nat) (st : CState) : CState := if mask != 0 then { st with chans := updC st.chans dstCh (st.chans srcCh) } else st`
       `def cRecvKeep (dstR ch : Nat) (st : CState) : CState := let s := st.chans ch; if s.valid then { st with regs := updC st.regs dstR s.val } else { st with regs := updC st.regs dstR 0 }`
       `def fusedSendRouteRecv (cSrc cDst rIn rOut : Nat) (st : CState) : CState := let v := st.regs rIn; let sl : CSlot := { valid := true, val := v }; { regs := updC st.regs rOut v, chans := updC (updC st.chans cSrc sl) cDst sl }`
       `theorem thm_wg (cSrc cDst rIn rOut mask : Nat) (st : CState) (h_mask : (mask != 0) = true) :`
       `    cRecvKeep rOut cDst (cRoute cDst cSrc mask (cSend cSrc rIn st)) = fusedSendRouteRecv cSrc cDst rIn rOut st := by`
     (Tip: `simp [cSend, cRoute, cRecvKeep, fusedSendRouteRecv, updC, h_mask]`!)

7. `"omega_csm_pml_carrier_relocation_genesis"` (Phase 3 `ΔL` Genesis: Omega CSM Reduced-Mass Resonator, PML Lyapunov Contraction & Shadow Quadrature Carrier Relocation):
   - Note: Paired `SOLEngine` host-battery nodes of mass `M` oscillate at `omega_k` iff `2 * w0 = M * omega_k^2`
     (`use_reduced_mass_resonator_tuning=true`), PML boundaries dissipate energy iff `0 <= gamma <= 1`
     (`enforce_subunity_pml_damping=true`), and hotspot carrier relocations must preserve `(sin, cos)`
     quadrature pairs (`preserve_quadrature_pair_relocation=true`).
   - TCB Lean 4 Goals inside `namespace AMB.Synth.WG_<law_id>` (NO `AMB.SOL.OmegaWaveguide`!):
       `structure OmegaResonatorPMLSpec where (mass : Int) (omegaSq : Int) (w0 : Int) (scale : Int) (gamma : Int)`
       `def diffForce (s : OmegaResonatorPMLSpec) (psiH psiB : Int) : Int := (-s.w0 * (psiH - psiB)) - (-s.w0 * (psiB - psiH))`
       `def absorbedFactor (s : OmegaResonatorPMLSpec) : Int := s.gamma * (2 * s.scale - s.gamma)`
       Theorem A (`lean_proof_tactics`):
       `theorem reduced_mass_resonance (s : OmegaResonatorPMLSpec) (psiH psiB : Int) (h_tune : 2 * s.w0 = s.mass * s.omegaSq) :`
       `    diffForce s psiH psiB = -(s.mass * s.omegaSq * (psiH - psiB)) := by`
       Theorem B (`lean_bridge_tactics`):
       `theorem omega_pml_lyapunov_bridge (s : OmegaResonatorPMLSpec) (vSq : Int)`
       `    (h_m : 0 ≤ s.mass) (h_v : 0 ≤ vSq) (h_glo : 0 ≤ s.gamma) (h_ghi : s.gamma ≤ s.scale) :`
       `    0 ≤ (s.mass * vSq) * absorbedFactor s := by`
     (Tip for Theorem A: `dsimp only [diffForce]; have hd : psiB - psiH = -(psiH - psiB) := by omega; rw [hd, Int.mul_neg, Int.sub_eq_add_neg, Int.neg_neg, ← Int.add_mul]; have hw : -s.w0 + -s.w0 = -(2 * s.w0) := by omega; rw [hw, Int.neg_mul, h_tune]`.
      Tip for Theorem B: `dsimp only [absorbedFactor]; have h2s : 0 ≤ 2 * s.scale - s.gamma := by omega; exact Int.mul_nonneg (Int.mul_nonneg h_m h_v) (Int.mul_nonneg h_glo h2s)`!)

8. `"multilane_carry_select_wideword_scaling"` (Channel Ia 32-Bit 4-Lane & 64-Bit 8-Lane 2-Cluster Carry-Select + Kogge-Stone Scaling):
   - Note: Naive `any(generate)` without `propagate` gating injects phantom carries across blocking lanes
     (`forbid_naive_any_generate_carry=true`), and 64-bit 2-cluster fabrics must preserve `Spine_0` / `Bridge_3_4`
     carry propagation from Cluster 0 to Cluster 1 (`preserve_cluster_spine_carry=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def bitV (b : Bool) : Nat := if b then 1 else 0`
       `def selLane256 (a b : Nat) (c : Bool) : Nat := if c then (a + b + 1) % 256 else (a + b) % 256`
       `def gpStep256 (a b : Nat) (c : Bool) : Bool := decide (a + b ≥ 256) || (decide (a + b = 255) && c)`
       `theorem thm_wg (a b : Nat) (c : Bool) (ha : a < 256) (hb : b < 256) :`
       `    selLane256 a b c + bitV (gpStep256 a b c) * 256 = a + b + bitV c := by`
     (Tip: `cases c <;> dsimp only [selLane256, gpStep256, bitV] <;> by_cases h1 : a + b ≥ 256 <;> by_cases h2 : a + b = 255 <;> simp [h1, h2] <;> omega`!)

9. `"simd_swar_geodesic_hcam_scaling"` (Channel Ia Level 14 Partitioned SWAR Vector SIMD, Associative Geodesic Tree Reduction & 8-Bank H-CAM Recall):
   - Note: Partitioned SWAR vector `VADD`/`VSUB` on `koggeStone8` MUST mask `(g, p) := (false, false)` at subword MSB boundaries (`enforce_simd_subword_carry_kill=true`), parallel binary `GeodesicTree` reduction MUST forbid non-associative operations such as subtraction (`forbid_nonassociative_geodesic_reduction=true`), and 8-bank H-CAM recall MUST enforce unique-tag matching (`require_unique_hcam_tag_match=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `structure GPSig where (g : Bool) (p : Bool)`
       `def maskSubwordGP (killOut : Bool) (s : GPSig) : GPSig := if killOut then { g := false, p := false } else s`
       `def evalGP (s : GPSig) (c : Bool) : Bool := s.g || (s.p && c)`
       `def modAdd256 (x y : Nat) : Nat := (x + y) % 256`
       `theorem thm_wg (s : GPSig) (c : Bool) (a b d e : Nat) :`
       `    evalGP (maskSubwordGP true s) c = false ∧`
       `    modAdd256 (modAdd256 a b) (modAdd256 d e) = modAdd256 (modAdd256 (modAdd256 a b) d) e := by`
     (Tip: `dsimp only [maskSubwordGP, evalGP, modAdd256]; constructor; · rfl; · omega`!)

10. `"entangled_quorum_atomic_commit_scaling"` (Channel Ia Levels 15-17 Cross-Manifold Entanglement, Strict-Supermajority Quorum & 2PC Atomic Commit):
   - Note: Multi-hop cross-manifold routing MUST enforce cumulative hop phase-coherence triangle bounds (`enforce_multihop_coherence_budget=true`), distributed wavefront consensus MUST require strict supermajority quorum (`2 * W_app > W_tot`, `require_strict_majority_quorum=true`) to prevent 50% split-brain double-commits, and 2-Phase Commit MUST require pre-prepare rollback snapshots across all participants (`require_all_participant_rollback_snapshots=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def maj3 (a b c : Bool) : Bool := decide ((if a then 1 else 0) + (if b then 1 else 0) + (if c then 1 else 0) > 1)`
       `def exec2PC2 (prep0 prep1 snapOk : Bool) (init0 init1 vNew : Nat) : Nat × Nat := if prep0 && prep1 && snapOk then (vNew, vNew) else (init0, init1)`
       `theorem thm_wg (a1 b1 c1 a2 b2 c2 p0 p1 : Bool) (i0 i1 v : Nat) (hq1 : maj3 a1 b1 c1 = true) (hq2 : maj3 a2 b2 c2 = true) :`
       `    ((a1 && a2) || (b1 && b2) || (c1 && c2)) = true ∧`
       `    (exec2PC2 p0 p1 true i0 i1 v = (v, v) ∨ exec2PC2 p0 p1 true i0 i1 v = (i0, i1)) := by`
     (Tip: `cases a1 <;> cases b1 <;> cases c1 <;> cases a2 <;> cases b2 <;> cases c2 <;> cases p0 <;> cases p1 <;> simp_all [maj3, exec2PC2]`!)

11. `"sharded_s2pl_transitive_gc_scaling"` (Channel Ia Levels 18-20 Multi-Shard Partitioning, S2PL Deadlock-Free Transactions & Transitive Manifold Compaction):
   - Note: 2-tier hierarchical shard consensus MUST enforce strict local & global majorities (`require_hierarchical_strict_quorum=true`), S2PL cross-shard locking MUST enforce alphabetical shard ordering (`enforce_alphabetical_s2pl_lock_order=true`), and multi-hop degree-(1,1) linear chain compaction MUST resolve node remaps transitively (`require_transitive_compaction_remap=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def asc2 (s0 s1 : Nat) : Bool := decide (s0 < s1)`
       `def stepRemap2 (v : Nat) : Option Nat := if v == 1 then some 0 else if v == 2 then some 1 else none`
       `def transRemap2 (fuel v : Nat) : Nat := match fuel with | 0 => v | f + 1 => match stepRemap2 v with | none => v | some p => transRemap2 f p`
       `theorem thm_wg (s0 s1 : Nat) (h_ord : asc2 s0 s1 = true) :`
       `    asc2 s1 s0 = false ∧ stepRemap2 (transRemap2 2 2) = none := by`
     (Tip: `simp only [asc2, decide_eq_true_eq] at h_ord; constructor; · simp [asc2]; omega; · decide`!)

12. `"wavefront_tensor_pipeline_bypass_scaling"` (Channel Ia Levels 21-24 Vectorized Wavefront PML, 4-Core Remainder-Balanced Tensor Sharding, 8-Stage Consensus Pipeline & Causal Lock-Free Bypass):
   - Note: Vectorized CSR wavefront propagation MUST enforce CFL Courant step-size stability (`enforce_cfl_wavefront_stability=true`), multi-core tensor sharding MUST use remainder-balanced contiguous partitioning (`require_balanced_remainder_tensor_sharding=true`), and lock-free pipeline bypasses MUST forbid bypassing `consensus` checkpoints, premature `RAW` edges, or `exclusive` cross-core lock boundaries (`forbid_consensus_and_exclusive_lock_bypass=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def shardEnd4 (i n : Nat) : Nat := (i + 1) * (n / 4) + Nat.min (i + 1) (n % 4)`
       `def allowCausalBypass (isConsensus isExclusive hasPrematureRAW : Bool) : Bool := (!isConsensus) && (!isExclusive) && (!hasPrematureRAW)`
       `theorem thm_wg (n : Nat) (b1 b2 : Bool) :`
       `    shardEnd4 3 n = n ∧ allowCausalBypass true b1 b2 = false ∧ allowCausalBypass b1 true b2 = false ∧ allowCausalBypass b1 b2 true = false := by`
     (Tip: `refine ⟨?_, ?_⟩; · dsimp only [shardEnd4]; have h_mod : n % 4 < 4 := Nat.mod_lt n (by decide); have h_min : Nat.min 4 (n % 4) = n % 4 := Nat.min_eq_right (Nat.le_of_lt h_mod); rw [h_min]; exact Nat.div_add_mod n 4; · cases b1 <;> cases b2 <;> decide`!)

13. `"rebalance_relocation_multimanifold_sync_scaling"` (Channel Ia Levels 25-28 Congestion-Variance Rebalancing, Token-Gated Sandbox Relocation & 2-Tier Uniform-Hash Multi-Manifold Sync):
   - Note: Live relocation MUST require an authorized sandbox token & PDM drift/crosstalk/reflection/mass gates with in-place rollback (`require_sandbox_token_and_pdm_relocation_guard=true`), multi-manifold locks MUST enforce acyclic global Wait-For Graphs (`enforce_cross_manifold_wait_for_acyclic_locks=true`), and wavefront transaction epochs MUST enforce 2-tier quorum + uniform checkpoint `state_hash` consensus (`require_two_tier_quorum_and_uniform_checkpoint_hash=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def quadLoad (a b : Nat) : Nat := a * a + b * b`
       `def rollbackOnAbort (aborted : Bool) (snap0 mutated : Nat) : Nat := if aborted then snap0 else mutated`
       `def uniformHash2 (c0 c1 : Bool) (h0 h1 expected : Nat) : Bool := c0 && c1 && decide (h0 = expected) && decide (h1 = expected)`
       `theorem thm_wg (snap0 mutated h0 h1 exp : Nat) :`
       `    quadLoad 5 2 < quadLoad 6 1 ∧ rollbackOnAbort true snap0 mutated = snap0 ∧ (uniformHash2 true true h0 h1 exp = true → h0 = h1) := by`
     (Tip: `refine ⟨by decide, rfl, ?_⟩; intro h_u; dsimp only [uniformHash2] at h_u; simp only [Bool.and_eq_true, decide_eq_true_eq] at h_u; omega`!)

14. `"court_calibration_fabric_reshape_scaling"` (Channel Ia Levels 29-32 Level-Aligned Court Manifests, Closed-Loop Candidate Phase Isolation, 4-Mode Partitioned SIMD Fabric Synthesis & Lossless Bijective Manifold Reshape):
   - Note: `PromotionManifest` review MUST verify exact `verdict` level alignment (`require_manifest_level_verdict_alignment=true`), candidate phase tables MUST stay isolated on negative candidate lanes (`lane_id == -30` vs. active `0`, `require_candidate_phase_table_isolation=true`), and multi-dimensional reshapes + PDM carrier relocations MUST enforce positive-dimension volume bijection, active leases, quadrature pairing, and zero co-channel carrier collision (`require_lossless_bijective_reshape_and_quadrature_leases=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def levelAligned (mLvl vLvl : Nat) : Bool := decide (29 ≤ mLvl) && decide (vLvl = mLvl)`
       `def candIsolated (candLane actLane : Int) : Bool := decide (candLane < 0) && decide (0 ≤ actLane)`
       `def flat2D (cols r c : Nat) : Nat := r * cols + c`
       `def unflat2D (cols k : Nat) : Nat × Nat := (k / cols, k % cols)`
       `theorem thm_wg (candLane actLane : Int) (k : Nat) (h_iso : candIsolated candLane actLane = true) :`
       `    levelAligned 32 29 = false ∧ candLane ≠ actLane ∧ flat2D 8 (unflat2D 8 k).1 (unflat2D 8 k).2 = k := by`
     (Tip: `refine ⟨by decide, ?_, ?_⟩; · dsimp only [candIsolated] at h_iso; simp only [Bool.and_eq_true, decide_eq_true_eq] at h_iso; omega; · dsimp only [flat2D, unflat2D]; rw [Nat.mul_comm (k / 8) 8]; exact Nat.div_add_mod k 8`!)

15. `"cadence_entangled_feedback_governance_scaling"` (Channel Ia Levels 33-36 Tick-Aligned Temporal Cadence, Unanimous `approve`-Only Synchronized Sequencer Commits, 3-Axis Entangled Feedback & Passive PML Bounds, and Acyclic 16-Gate Scoped-Token Sovereign Runtime Governance):
   - Note: `TransactionCadenceEpoch` and `SynchronizedCommitBarrier` MUST enforce common checkpoint tick alignment and strict `approve`-only sequencer unanimity (`require_tick_aligned_cadence_and_unanimous_sequencers=true`), 3-axis entangled feedback MUST contract `phase`/`cadence`/`carrier` drift simultaneously while bounding PML absorption inside `[0.05, 1.0]` (`require_multiaxis_feedback_and_passive_pml_bounds=true`), and `SovereignRuntime` MUST enforce acyclic topological `LevelUpSequence` ordering, `sandbox_scope` token matching, and non-auto-promotion (`require_acyclic_levelup_dag_and_scoped_sandbox_tokens=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def tickAligned2 (t0 t1 : Nat) : Bool := decide (t0 = t1)`
       `def passivePML (gammaNew gammaMin unitScale : Nat) : Bool := decide (gammaMin ≤ gammaNew) && decide (gammaNew ≤ unitScale)`
       `def scopeMatch (tokScope reqScope : Nat) (allowProd : Bool) : Bool := (!allowProd) && decide (tokScope = reqScope)`
       `theorem thm_wg (t0 t1 g : Nat) (h_t : tickAligned2 t0 t1 = true) (h_p : passivePML g 5 100 = true) :`
       `    t0 = t1 ∧ (5 ≤ g ∧ g ≤ 100) ∧ scopeMatch 1 2 false = false := by`
     (Tip: `dsimp only [tickAligned2] at h_t; dsimp only [passivePML] at h_p; simp only [decide_eq_true_eq] at h_t; simp only [Bool.and_eq_true, decide_eq_true_eq] at h_p; exact ⟨h_t, h_p, by decide⟩`!)

16. `"arithmetic_atomic_relocation_fault_rebalance_scaling"` (Channel Ia Levels 37-41 5-Stage Brent-Kung Prefix Arithmetic, Prepared-Only 2PC Atomic Commits, Total Non-Null StateHashGuard Relocation, Fail-Closed 35-Case Safety Oracle & Geodesic Route/Waveguide Rebalancing):
   - Note: `brent_kung_shadow` prefix trees and `MultiManifoldAtomicCommit` MUST enforce true `[0..i]` prefix DAG spans and prepared-only 2PC participant transitions (`require_brent_kung_prefix_and_prepared_atomic_2pc=true`), `StateHashGuard` and `RelocationSafetyOracle` MUST block `None == None` missing-hash spoofing and fail-open `accept_shadow` fallthrough on unknown faults (`require_total_state_hash_guard_and_fail_closed_oracle=true`), and `TransactionalGeodesicRoute` / `RouteRebalanceProtocol` MUST score candidates by real geodesic cost+risk and block truthy-failed-report commits (`require_scored_geodesic_routes_and_verified_rebalance_commit=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def prepared2PC (p0 p1 snap0 snap1 : Bool) : Bool := p0 && p1 && snap0 && snap1`
       `def totalHashEq (presentA presentB : Bool) (hA hB : Nat) : Bool := presentA && presentB && decide (hA = hB)`
       `def failClosedOracle (hasFault : Bool) : Bool := !hasFault`
       `def verifiedRebalanceCommit (routeOk rebalOk costImproved : Bool) : Bool := routeOk && rebalOk && costImproved`
       `theorem thm_wg (hA hB : Nat) (h_tot : totalHashEq true true hA hB = true) :`
       `    hA = hB ∧ prepared2PC true false true true = false ∧ totalHashEq false false 0 0 = false ∧ failClosedOracle true = false ∧ verifiedRebalanceCommit false true true = false := by`
     (Tip: `dsimp only [totalHashEq] at h_tot; simp [decide_eq_true_eq] at h_tot; exact ⟨h_tot, by decide, by decide, by decide, by decide⟩`!)

17. `"route_fault_topology_resonant_core_assembly_scaling"` (Channel Ia Levels 42-45 42-Case Route/Optimization Fault Matrices & 7-Map Rollback, Node+Edge Lossless Topology Relocation & Abort-Monotonic Migration, None-Safe Resonant Cadence Sync & 2/4/8-Core Disjoint Multi-Core Assembly):
   - Note: `RouteRebalanceFaultMatrix` (`33` cases) and `OptimizationRegressionMatrix` (`9` cases) MUST enforce non-empty matrix checks, cost/waveguide report conjunction, and 7-map baseline rollback (`require_nonempty_route_fault_matrices_and_7map_rollback=true`), `TopologyShapeGuard` and `TopologyMigrationProtocol` MUST conserve BOTH node and edge counts and enforce post-abort commit blocking (`require_edge_preserving_topology_guard_and_abort_monotonic_migration=true`), and `ResonantCadenceRanger` + `CoreWaveguideBinding` MUST use `None`-safe boolean extraction (preventing `False or True == True`) and disjoint `numCores <= numLanes` bindings within `<= 0.10` latency budgets (`require_none_safe_resonant_sync_and_disjoint_multicore_binding=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def nonemptyMatrixReady (total failed : Nat) (wgOk : Bool) : Bool := decide (0 < total) && decide (failed = 0) && wgOk`
       `def losslessTopoReady (n0 n1 e0 e1 : Nat) (aborted : Bool) : Bool := decide (n0 = n1) && decide (e0 = e1) && decide (aborted = false)`
       `def noneSafeSync (inner : Option Bool) : Bool := match inner with | some b => b | none => true`
       `def disjointCoreBind (cores lanes : Nat) (lat maxLat : Nat) : Bool := decide (0 < cores) && decide (cores ≤ lanes) && decide (lat ≤ maxLat)`
       `theorem thm_wg (e0 e1 : Nat) (h_topo : losslessTopoReady 64 64 e0 e1 false = true) :`
       `    e0 = e1 ∧ nonemptyMatrixReady 0 0 true = false ∧ losslessTopoReady 64 64 28 0 false = false ∧ noneSafeSync (some false) = false ∧ disjointCoreBind 8 4 3 10 = false ∧ disjointCoreBind 8 16 28 10 = false := by`
     (Tip: `dsimp only [losslessTopoReady] at h_topo; simp [decide_eq_true_eq] at h_topo; exact ⟨h_topo, by decide, by decide, by decide, by decide, by decide⟩`!)

18. `"pipeline_wavefront_burnin_release_finalization_scaling"` (Channel Ia Levels 46-50 All-Packet Wavefront Interval Enclosure & Geodesic Pipeline Balancing, 45-Case Fail-Closed Wavefront Fault Oracle & 6-Map Rollback, Monotonic Hash-Chained Burn-In & 9-Component Rollback, RC-49 Ordered API Freeze & Level-50 Default-Deny 11-Gate/12-Lockdown Finalization):
   - Note: `WavefrontUncertaintyWindow` & `PipelineWavefrontRanger` MUST enforce all-packet `[min, max]` interval enclosure while `PipelineWavefrontSafetyOracle` & `PipelineWavefrontRollbackProof` enforce fail-closed zero-day rejection and 6-map baseline restoration (`require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback=true`), `StabilityLedger` & `APIStabilityContract` MUST enforce monotonic non-decreasing burn-in cycle chains with verified checkpoints and position-sensitive ordered parameter compatibility (`require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze=true`), and `ProductionGateway`, `FinalGateRegistry`, `SystemLockdown` & `FinalizationDocket` MUST enforce default-deny production sealing, unmasked boolean gate failures, 12 lockdown settings, and explicit-approval payload-preserving finalization dockets (`require_default_deny_gateway_12inv_lockdown_and_payload_finalization=true`).
   - TCB Lean 4 Goal inside `namespace AMB.Synth.WG_<law_id>`:
       `def enclosedInterval (v lo hi : Int) : Bool := decide (lo ≤ hi) && decide (lo ≤ v) && decide (v ≤ hi)`
       `def monotonicChain2 (c0 c1 : Nat) (chkOk : Bool) : Bool := decide (c0 ≤ c1) && chkOk`
       `def orderedFields2 (e0 e1 a0 a1 : Nat) : Bool := decide (e0 = a0) && decide (e1 = a1)`
       `def sealedFinalReady (isProd gateFalse : Bool) (verdictCode : Nat) : Bool := (!isProd) && (!gateFalse) && decide (verdictCode = 1)`
       `theorem thm_wg (v lo hi : Int) (h_enc : enclosedInterval v lo hi = true) :`
       `    (lo ≤ v ∧ v ≤ hi) ∧ enclosedInterval 95 20 80 = false ∧ monotonicChain2 2 1 true = false ∧ orderedFields2 1 2 2 1 = false ∧ sealedFinalReady true false 1 = false ∧ sealedFinalReady false true 1 = false ∧ sealedFinalReady false false 0 = false := by`
     (Tip: `dsimp only [enclosedInterval] at h_enc; simp only [Bool.and_eq_true, decide_eq_true_eq] at h_enc; exact ⟨⟨by omega, by omega⟩, by decide, by decide, by decide, by decide, by decide, by decide⟩`!)
"""

WAVEGUIDE_PHYSICS_JSON_SCHEMA: Dict[str, Any] = {
    "law_id": "short_snake_case_identifier",
    "description": "Mathematical statement of the Waveguide / Micro-ISA / Omega CSM theorem",
    "law_family": (
        "wideword_algebraic_compaction | prefix_carry_tree_associativity | pdm_orthogonal_carrier_closure | "
        "branch_diamond_predication_lowering | superblock_wavefront_hazard_commutativity | "
        "v1_channel_kernel_fusion | omega_csm_pml_carrier_relocation_genesis | "
        "multilane_carry_select_wideword_scaling | simd_swar_geodesic_hcam_scaling | "
        "entangled_quorum_atomic_commit_scaling | sharded_s2pl_transitive_gc_scaling | "
        "wavefront_tensor_pipeline_bypass_scaling | rebalance_relocation_multimanifold_sync_scaling | "
        "court_calibration_fabric_reshape_scaling | cadence_entangled_feedback_governance_scaling | "
        "arithmetic_atomic_relocation_fault_rebalance_scaling | route_fault_topology_resonant_core_assembly_scaling | "
        "pipeline_wavefront_burnin_release_finalization_scaling"
    ),
    "preserve_alu_flags": True,
    "right_to_left_msb_first": True,
    "require_distinct_period_quadrature": True,
    "min_amplitude_threshold": 0.5,
    "forbid_predicated_memory_stores": True,
    "require_dead_arm_flags": True,
    "enforce_raw_war_waw_and_shard_disjointness": True,
    "forbid_duplicate_clear_on_recv_channel": True,
    "require_nonzero_route_mask": True,
    "use_reduced_mass_resonator_tuning": True,
    "preserve_quadrature_pair_relocation": True,
    "enforce_subunity_pml_damping": True,
    "forbid_naive_any_generate_carry": True,
    "preserve_cluster_spine_carry": True,
    "enforce_simd_subword_carry_kill": True,
    "forbid_nonassociative_geodesic_reduction": True,
    "require_unique_hcam_tag_match": True,
    "enforce_multihop_coherence_budget": True,
    "require_strict_majority_quorum": True,
    "require_all_participant_rollback_snapshots": True,
    "require_hierarchical_strict_quorum": True,
    "enforce_alphabetical_s2pl_lock_order": True,
    "require_transitive_compaction_remap": True,
    "enforce_cfl_wavefront_stability": True,
    "require_balanced_remainder_tensor_sharding": True,
    "forbid_consensus_and_exclusive_lock_bypass": True,
    "require_sandbox_token_and_pdm_relocation_guard": True,
    "enforce_cross_manifold_wait_for_acyclic_locks": True,
    "require_two_tier_quorum_and_uniform_checkpoint_hash": True,
    "require_manifest_level_verdict_alignment": True,
    "require_candidate_phase_table_isolation": True,
    "require_lossless_bijective_reshape_and_quadrature_leases": True,
    "require_tick_aligned_cadence_and_unanimous_sequencers": True,
    "require_multiaxis_feedback_and_passive_pml_bounds": True,
    "require_acyclic_levelup_dag_and_scoped_sandbox_tokens": True,
    "require_brent_kung_prefix_and_prepared_atomic_2pc": True,
    "require_total_state_hash_guard_and_fail_closed_oracle": True,
    "require_scored_geodesic_routes_and_verified_rebalance_commit": True,
    "require_nonempty_route_fault_matrices_and_7map_rollback": True,
    "require_edge_preserving_topology_guard_and_abort_monotonic_migration": True,
    "require_none_safe_resonant_sync_and_disjoint_multicore_binding": True,
    "require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback": True,
    "require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze": True,
    "require_default_deny_gateway_12inv_lockdown_and_payload_finalization": True,
    "lean_proof_tactics": "Core Lean 4.36.0 tactic body for primary theorem",
    "lean_bridge_tactics": "Core Lean 4.36.0 tactic body for bridge theorem (required for prefix_carry, pdm_orthogonal_carrier_closure & omega_csm_pml_carrier_relocation_genesis)",
}


class LLMConjectureSynthesizer:
    """
    Closed-loop neuro-symbolic mathematician coupling Gemini 4 (`SolLLMBackend`),
    Lakatosian counterexample falsification, and real `Lean 4.36.0` compiler feedback.
    """

    def __init__(
        self,
        kernel_ranger: LeanKernelRanger,
        backend: Optional[LLMJsonBackend] = None,
        max_repair_rounds: int = 4,
    ) -> None:
        self.kernel_ranger = kernel_ranger
        self.backend: LLMJsonBackend = backend or SolLLMBackend()
        self.max_repair_rounds = max(1, int(max_repair_rounds))

    def synthesize_equational_rewrite(
        self,
        bloated_valid_traces: Sequence[Dict[str, Any]],
        already_discovered_lhs: Sequence[str] = (),
        entailed_claim_ids: Tuple[str, ...] = (),
    ) -> SynthesizedRewriteResult:
        """
        Synthesizes, Lakatos-filters, repairs, and `Lean 4.36.0`-verifies a new
        Channel Ia AST supercompilation theorem from empirical bloated circuit traces.
        """
        trace_lines: List[str] = ["## Empirical Valid Circuit Traces with High RK4 Gate Overhead"]
        for i, tr in enumerate(bloated_valid_traces, 1):
            trace_lines.append(
                f"### Trace {i} (task={tr.get('task')}, rk4_steps={tr.get('rk4_steps')}, "
                f"instruction_count={tr.get('instruction_count')}):\n```python\n{tr.get('code_src', '').strip()}\n```"
            )
        if already_discovered_lhs:
            trace_lines.append(
                "\n## Already Admitted LHS Patterns (DO NOT REPEAT — discover a DIFFERENT pattern!):\n"
                + "\n".join(f"- `{p}`" for p in already_discovered_lhs)
            )
        trace_lines.append(
            "\nInspect the `flow(self)` expressions above, formulate a general universal Boolean equational "
            "rewrite `lhs_pattern => rhs_pattern` over `{a, b, c}` that simplifies the redundant gate structure "
            "(and differs from any already-admitted LHS pattern), and provide its Lean 4.36.0 Core tactic proof."
        )
        base_prompt = "\n".join(trace_lines)

        history: List[SynthesisTurnRecord] = []
        repair_feedback = ""

        for round_idx in range(1, self.max_repair_rounds + 1):
            prompt = base_prompt if not repair_feedback else f"{base_prompt}\n\n{repair_feedback}"
            task_tag = "theorem_synthesis" if round_idx == 1 else "proof_repair"
            parsed, raw_or_err, model_used = self.backend.complete_json_proposal(
                prompt=prompt,
                system=REWRITE_SYSTEM_PROMPT,
                schema=REWRITE_JSON_SCHEMA,
                task=task_tag,
                slot="reasoning",
            )

            turn_rec = SynthesisTurnRecord(
                round_idx=round_idx,
                model_used=model_used,
                proposal_payload=parsed,
            )

            if parsed is None:
                turn_rec.lakatos_feedback = f"Invalid JSON output: {raw_or_err}"
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} Error (JSON Schema Failure)\n"
                    f"Your previous output could not be parsed as JSON: `{raw_or_err}`.\n"
                    "Respond ONLY with a valid JSON object matching the required schema."
                )
                continue

            try:
                spec = EquationalRewriteSpec(
                    rule_id=str(parsed.get("rule_id", f"rw_r{round_idx}")),
                    description=str(parsed.get("description", "Synthesized boolean supercompilation identity")),
                    lhs_pattern=str(parsed.get("lhs_pattern", "")).strip(),
                    rhs_pattern=str(parsed.get("rhs_pattern", "")).strip(),
                    lean_proof_tactics=str(parsed.get("lean_proof_tactics", "")).strip(),
                    entailed_claim_ids=entailed_claim_ids,
                )
            except Exception as exc:
                turn_rec.lakatos_feedback = f"Spec construction failed: {exc}"
                history.append(turn_rec)
                repair_feedback = f"## Round {round_idx} Spec Error\n`{exc}`\nFix the fields and retry."
                continue

            if spec.lhs_pattern in set(already_discovered_lhs):
                msg = f"Duplicate LHS pattern `{spec.lhs_pattern}` already admitted; propose a distinct rewrite."
                turn_rec.lakatos_feedback = msg
                history.append(turn_rec)
                repair_feedback = f"## Round {round_idx} Duplicate Conjecture Rejected\n{msg}"
                continue

            # 1. Lakatosian Truth-Cube & Structural Pre-Filter
            try:
                lakatos_err = lakatos_check_equational_rewrite(spec)
            except ValueError as exc:
                lakatos_err = {"kind": "parse_error", "reason": str(exc)}

            if lakatos_err is not None:
                turn_rec.lakatos_feedback = lakatos_err["reason"]
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} Lakatosian Counterexample / Refutation\n"
                    f"Your proposed rewrite `{spec.lhs_pattern} => {spec.rhs_pattern}` was REFUTED:\n"
                    f"- **{lakatos_err['kind']}**: {lakatos_err['reason']}\n"
                    "Revise your conjecture into a universally valid, strictly gate-reducing identity and update your Lean 4 proof."
                )
                continue

            # 2. TCB Dual Compilation (Spec -> Locked Lean 4 Goal + Total Python AST Pass)
            try:
                capsule, compiled_pass = compile_equational_rewrite(spec)
            except ValueError as exc:
                turn_rec.lean_rejection = f"TCB tactic confinement error: {exc}"
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} TCB Confinement Rejection\n"
                    f"`{exc}`\nProvide ONLY confined Lean 4 tactics inside `lean_proof_tactics` (no top-level keywords)."
                )
                continue

            # 3. Live Lean 4.36.0 (`LeanKernelRanger` K_0) Verification
            self.kernel_ranger.register_theorem_binding(
                capsule.lean_theorem_full_name,
                compiled_pass.pass_id,
                compiled_pass.transform_sha256,
            )
            k_receipt, _ = self.kernel_ranger.verify_capsule(capsule)

            if k_receipt.approved:
                turn_rec.approved = True
                history.append(turn_rec)
                return SynthesizedRewriteResult(
                    succeeded=True,
                    spec=spec,
                    capsule=capsule,
                    compiled_pass=compiled_pass,
                    kernel_receipt=k_receipt,
                    history=history,
                )

            # Remove unapproved temporary binding and feed exact Lean 4.36.0 compiler diagnostics back!
            self.kernel_ranger.registered_transform_hashes.pop(capsule.lean_theorem_full_name, None)
            turn_rec.lean_rejection = k_receipt.rejection_reason
            turn_rec.lean_diagnostics = k_receipt.compiler_diagnostics
            history.append(turn_rec)

            repair_feedback = (
                f"## Round {round_idx} Lean 4.36.0 Kernel (`K_0`) Compiler Rejection\n"
                f"Your conjecture `{spec.lhs_pattern} => {spec.rhs_pattern}` passed boolean truth-table checks, "
                f"but `lake env lean` rejected your proof (`{k_receipt.rejection_reason}`).\n\n"
                f"### Generated Lean 4 File Sent to Kernel:\n```lean\n{capsule.inline_lean_snippet}\n```\n\n"
                f"### Lean 4.36.0 Compiler Diagnostics:\n```text\n{k_receipt.compiler_diagnostics}\n```\n\n"
                "Repair `lean_proof_tactics` (using pure Lean 4.36.0 Core tactics, zero `sorry`s, zero custom axioms) "
                "and return the complete JSON object."
            )

        return SynthesizedRewriteResult(succeeded=False, history=history)

    def synthesize_genesis_clone_barrier(
        self,
        unpruned_failure_traces: Sequence[Dict[str, Any]],
        task_truth_tables: Dict[str, Dict[str, Any]],
        xi_t: float,
        entailed_claim_ids: Tuple[str, ...] = (),
    ) -> SynthesizedCloneBarrierResult:
        """
        When Ontological Tension `Xi_t > Xi_crit` fires, prompts Gemini 4 to invent a
        Phase 3 `ΔL` Post-lattice gate clone (`allowed_ops`) + `k`-ary polymorphism
        relation `R ⊆ Bool^k`, verifies operator preservation via Lakatosian pre-check,
        and repairs Lean 4.36.0 structural-induction proofs via compiler diagnostics.
        """
        prompt_parts: List[str] = [
            f"## Ontological Tension Trigger Fired: Ξ_t = {xi_t:.2f} > Ξ_crit",
            "The following failed Lumina circuit candidates ESCAPED all existing barriers in `L_t` "
            "(including input insulation, causal read-cone, mass deficit, symmetry orbit, and GF(2) affine parity):",
            "",
        ]
        for i, tr in enumerate(unpruned_failure_traces, 1):
            prompt_parts.append(
                f"### Unpruned Doomed Candidate {i} (task={tr.get('task')}, wasted_rk4_steps={tr.get('rk4_steps')}):\n"
                f"Failure observed after PDE simulation: `{tr.get('failure_msg')}`\n"
                f"```python\n{tr.get('code_src', '').strip()}\n```"
            )

        prompt_parts.append("\n## Target Task Truth Tables")
        for t_name, t_info in task_truth_tables.items():
            prompt_parts.append(
                f"- **{t_name}** (inputs={t_info['inputs']}, outputs={t_info['outputs']}): "
                f"rows={json.dumps(t_info['rows'])}"
            )

        prompt_parts.append(
            "\nIdentify the exact boolean operator subset `allowed_ops` used by these unpruned doomed circuits, "
            "invent the preserved `k`-ary relation `R ⊆ Bool^k` (`relation_arity` and `preserved_tuples`) that "
            "every operator in `allowed_ops` preserves componentwise yet the target task output violates, and "
            "provide zero-`sorry` Lean 4.36.0 Core tactic proofs for `clone_preserves_rel` and `clone_barrier`."
        )
        base_prompt = "\n".join(prompt_parts)

        history: List[SynthesisTurnRecord] = []
        repair_feedback = ""

        for round_idx in range(1, self.max_repair_rounds + 1):
            prompt = base_prompt if not repair_feedback else f"{base_prompt}\n\n{repair_feedback}"
            task_tag = "theorem_synthesis" if round_idx == 1 else "proof_repair"
            parsed, raw_or_err, model_used = self.backend.complete_json_proposal(
                prompt=prompt,
                system=CLONE_GENESIS_SYSTEM_PROMPT,
                schema=CLONE_GENESIS_JSON_SCHEMA,
                task=task_tag,
                slot="reasoning",
            )

            turn_rec = SynthesisTurnRecord(
                round_idx=round_idx,
                model_used=model_used,
                proposal_payload=parsed,
            )

            if parsed is None:
                turn_rec.lakatos_feedback = f"Invalid JSON output: {raw_or_err}"
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} Error (JSON Schema Failure)\n"
                    f"Could not parse JSON: `{raw_or_err}`. Return ONLY valid JSON matching the schema."
                )
                continue

            try:
                raw_ops = parsed.get("allowed_ops", [])
                if not isinstance(raw_ops, list):
                    raise ValueError("`allowed_ops` must be a JSON list of operator strings.")
                raw_tuples = parsed.get("preserved_tuples", [])
                if not isinstance(raw_tuples, list):
                    raise ValueError("`preserved_tuples` must be a JSON list of boolean tuples.")
                conv_tuples = tuple(
                    tuple(bool(x) for x in row) for row in raw_tuples if isinstance(row, (list, tuple))
                )
                spec = GateCloneBarrierSpec(
                    clone_id=str(parsed.get("clone_id", f"clone_r{round_idx}")),
                    description=str(parsed.get("description", "Synthesized Post-lattice polymorphism barrier")),
                    allowed_ops=tuple(str(op).upper().strip() for op in raw_ops),
                    relation_arity=int(parsed.get("relation_arity", 0)),
                    preserved_tuples=conv_tuples,
                    lean_preservation_tactics=str(parsed.get("lean_preservation_tactics", "")).strip(),
                    lean_bridge_tactics=str(parsed.get("lean_bridge_tactics", "")).strip(),
                    functor_kind="G_inv",
                    xi_trigger_value=xi_t,
                    entailed_claim_ids=entailed_claim_ids,
                )
            except Exception as exc:
                turn_rec.lakatos_feedback = f"Spec parse error: {exc}"
                history.append(turn_rec)
                repair_feedback = f"## Round {round_idx} Spec Parse Error\n`{exc}`\nFix the JSON types and retry."
                continue

            # 1. Lakatosian Polymorphism Counterexample Pre-Filter
            lakatos_err = lakatos_check_gate_clone_barrier(spec)
            if lakatos_err is not None:
                turn_rec.lakatos_feedback = lakatos_err["reason"]
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} Lakatosian Polymorphism Counterexample\n"
                    f"Your proposed clone `allowed_ops={list(spec.allowed_ops)}` with relation "
                    f"`R={ [list(t) for t in spec.preserved_tuples] }` was REFUTED:\n"
                    f"- **{lakatos_err['kind']}**: {lakatos_err['reason']}\n"
                    "Adjust `allowed_ops` or `preserved_tuples` so every operator in `allowed_ops` preserves `R` "
                    "componentwise while `R` remains violated by the target task output, and update your proofs."
                )
                continue

            # 2. TCB Dual Compilation (`ΔL` Lean 4 Genesis Capsule + Total Python Barrier Pass)
            try:
                capsule, compiled_pass = compile_gate_clone_barrier(spec)
            except ValueError as exc:
                turn_rec.lean_rejection = f"TCB confinement error: {exc}"
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} TCB Confinement Rejection\n"
                    f"`{exc}`\nProvide ONLY confined Lean 4 tactics inside `lean_preservation_tactics` and `lean_bridge_tactics`."
                )
                continue

            # 3. Live Lean 4.36.0 (`LeanKernelRanger` K_0) Verification
            self.kernel_ranger.register_theorem_binding(
                capsule.lean_bridge_theorem_name,
                compiled_pass.pass_id,
                compiled_pass.transform_sha256,
            )
            k_receipt, _ = self.kernel_ranger.verify_capsule(capsule)

            if k_receipt.approved:
                turn_rec.approved = True
                history.append(turn_rec)
                return SynthesizedCloneBarrierResult(
                    succeeded=True,
                    spec=spec,
                    capsule=capsule,
                    compiled_pass=compiled_pass,
                    kernel_receipt=k_receipt,
                    history=history,
                )

            self.kernel_ranger.registered_transform_hashes.pop(capsule.lean_bridge_theorem_name, None)
            turn_rec.lean_rejection = k_receipt.rejection_reason
            turn_rec.lean_diagnostics = k_receipt.compiler_diagnostics
            history.append(turn_rec)

            repair_feedback = (
                f"## Round {round_idx} Lean 4.36.0 Kernel (`K_0`) Compiler Rejection\n"
                f"Your polymorphism relation `R` passed Lakatosian checks, but `lake env lean` rejected your "
                f"Lean 4 proof (`{k_receipt.rejection_reason}`).\n\n"
                f"### Generated Lean 4 File Sent to Kernel:\n```lean\n{capsule.inline_lean_snippet}\n```\n\n"
                f"### Lean 4.36.0 Compiler Diagnostics:\n```text\n{k_receipt.compiler_diagnostics}\n```\n\n"
                "Repair `lean_preservation_tactics` and/or `lean_bridge_tactics` (pure Lean 4.36.0 Core, "
                "zero `sorry`s, zero custom axioms) and return the complete JSON object."
            )

        return SynthesizedCloneBarrierResult(succeeded=False, history=history)

    def synthesize_continuous_physics_law(
        self,
        continuous_traces: Sequence[Dict[str, Any]],
        already_admitted_families: Sequence[str] = (),
        xi_t: float = 0.0,
        entailed_claim_ids: Tuple[str, ...] = (),
    ) -> SynthesizedContinuousPhysicsResult:
        """
        Synthesizes, Lakatos-falsifies on live `SOLEngine` trajectories, repairs, and
        `Lean 4.36.0`-verifies a continuous `SOLEngine` manifold theorem (`ContinuousPhysicsSpec`).
        """
        parts: List[str] = [
            f"## Continuous `SOLEngine` Manifold Bottleneck Traces (Ontological Tension Ξ_t = {xi_t:.2f})"
        ]
        for idx, tr in enumerate(continuous_traces, 1):
            parts.append(
                f"### Protocol Trace {idx}:\n"
                f"```json\n{json.dumps(tr, indent=2)}\n```"
            )
        if already_admitted_families:
            parts.append(
                "\n## Already Admitted Continuous Law Families (DO NOT REPEAT — choose a DIFFERENT family!):\n"
                + "\n".join(f"- `{fam}`" for fam in already_admitted_families)
            )
        parts.append(
            "\nInspect the continuous `SOLEngine` traces above, formulate the matching `ContinuousPhysicsSpec` "
            "(setting physical guard booleans accurately so Lakatosian `SOLEngine` boundary checks pass), "
            "and author zero-`sorry` Core Lean 4.36.0 proofs."
        )
        base_prompt = "\n".join(parts)

        history: List[SynthesisTurnRecord] = []
        repair_feedback = ""

        for round_idx in range(1, self.max_repair_rounds + 1):
            prompt = base_prompt if not repair_feedback else f"{base_prompt}\n\n{repair_feedback}"
            task_tag = "theorem_synthesis" if round_idx == 1 else "proof_repair"
            parsed, raw_or_err, model_used = self.backend.complete_json_proposal(
                prompt=prompt,
                system=CONTINUOUS_PHYSICS_SYSTEM_PROMPT,
                schema=CONTINUOUS_PHYSICS_JSON_SCHEMA,
                task=task_tag,
                slot="reasoning",
            )

            turn_rec = SynthesisTurnRecord(
                round_idx=round_idx,
                model_used=model_used,
                proposal_payload=parsed,
            )

            if parsed is None:
                turn_rec.lakatos_feedback = f"Invalid JSON output: {raw_or_err}"
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} JSON Parse Failure\n`{raw_or_err}`\nReturn ONLY valid JSON."
                )
                continue

            try:
                fam = str(parsed.get("law_family", "")).strip()
                spec = ContinuousPhysicsSpec(
                    law_id=str(parsed.get("law_id", f"cont_r{round_idx}")),
                    description=str(parsed.get("description", "Continuous SOLEngine physics theorem")),
                    law_family=fam,  # type: ignore[arg-type]
                    lean_proof_tactics=str(parsed.get("lean_proof_tactics", "")).strip(),
                    lean_bridge_tactics=str(parsed.get("lean_bridge_tactics", "")).strip(),
                    requires_zero_c_press=bool(parsed.get("requires_zero_c_press", True)),
                    requires_zero_initial_flux=bool(parsed.get("requires_zero_initial_flux", True)),
                    max_hops_per_step=int(parsed.get("max_hops_per_step", 1)),
                    include_sleeping_spirit_bucket=bool(parsed.get("include_sleeping_spirit_bucket", True)),
                    use_stellar_damping_floor=bool(parsed.get("use_stellar_damping_floor", True)),
                    xi_trigger_value=max(2.5, float(xi_t)),
                    entailed_claim_ids=entailed_claim_ids,
                )
            except Exception as exc:
                turn_rec.lakatos_feedback = f"Spec parse error: {exc}"
                history.append(turn_rec)
                repair_feedback = f"## Round {round_idx} Spec Parse Error\n`{exc}`\nFix JSON fields and retry."
                continue

            if spec.law_family in set(already_admitted_families):
                msg = f"Continuous law family `{spec.law_family}` is already admitted; synthesize a different family."
                turn_rec.lakatos_feedback = msg
                history.append(turn_rec)
                repair_feedback = f"## Round {round_idx} Duplicate Family Rejected\n{msg}"
                continue

            # 1. Lakatosian Live `SOLEngine` Continuous Trajectory Falsification
            lak_err = lakatos_check_continuous_physics(spec)
            if lak_err is not None:
                turn_rec.lakatos_feedback = lak_err["reason"]
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} Lakatosian Continuous `SOLEngine` Counterexample\n"
                    f"Your continuous conjecture (`law_family={spec.law_family}`) was REFUTED by a live "
                    f"140-node `SOLEngine` probe:\n- **{lak_err['kind']}**: {lak_err['reason']}\n"
                    "Refine your guard flags and return the updated JSON object."
                )
                continue

            # 2. TCB Dual Compilation
            try:
                capsule, compiled_pass = compile_continuous_physics_spec(spec)
            except ValueError as exc:
                turn_rec.lean_rejection = f"TCB compilation/confinement error: {exc}"
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} TCB Confinement Rejection\n`{exc}`\n"
                    "Provide ONLY confined Core Lean 4.36.0 tactics (do NOT reference `AMB.SOL.Continuous` or top-level keywords)."
                )
                continue

            thm_name = (
                capsule.lean_bridge_theorem_name
                if isinstance(capsule, GenesisConjectureCapsule)
                else capsule.lean_theorem_full_name
            )
            self.kernel_ranger.register_theorem_binding(
                thm_name,
                compiled_pass.pass_id,
                compiled_pass.transform_sha256,
            )
            k_receipt, _ = self.kernel_ranger.verify_capsule(capsule)

            if k_receipt.approved:
                turn_rec.approved = True
                history.append(turn_rec)
                return SynthesizedContinuousPhysicsResult(
                    succeeded=True,
                    spec=spec,
                    capsule=capsule,
                    compiled_pass=compiled_pass,
                    kernel_receipt=k_receipt,
                    history=history,
                )

            self.kernel_ranger.registered_transform_hashes.pop(thm_name, None)
            turn_rec.lean_rejection = k_receipt.rejection_reason
            turn_rec.lean_diagnostics = k_receipt.compiler_diagnostics
            history.append(turn_rec)

            repair_feedback = (
                f"## Round {round_idx} Lean 4.36.0 Kernel (`K_0`) Compiler Rejection\n"
                f"Your continuous physics conjecture passed `SOLEngine` Lakatosian checks, but `lake env lean` "
                f"rejected your proof (`{k_receipt.rejection_reason}`).\n\n"
                f"### Generated Lean 4 File Sent to Kernel:\n```lean\n{capsule.inline_lean_snippet}\n```\n\n"
                f"### Lean 4.36.0 Compiler Diagnostics:\n```text\n{k_receipt.compiler_diagnostics}\n```\n\n"
                "Repair `lean_proof_tactics` and/or `lean_bridge_tactics` (Core Lean 4.36.0, zero `sorry`s, "
                "zero custom axioms) and return the complete JSON object."
            )

        return SynthesizedContinuousPhysicsResult(succeeded=False, history=history)

    def synthesize_waveguide_pass(
        self,
        waveguide_traces: Sequence[Dict[str, Any]],
        already_admitted_families: Sequence[str] = (),
        xi_t: float = 0.0,
        entailed_claim_ids: Tuple[str, ...] = (),
    ) -> SynthesizedWaveguideResult:
        """
        Synthesizes, Lakatos-falsifies on real Wideword / PrefixCarry / PDM traces,
        repairs, and `Lean 4.36.0`-verifies a Proof-Carrying Waveguide pass (`WaveguidePhysicsSpec`).
        """
        parts: List[str] = [
            f"## SOL Waveguide & Wideword/PDM Bottleneck Traces (Ontological Tension Ξ_t = {xi_t:.2f})"
        ]
        for idx, tr in enumerate(waveguide_traces, 1):
            parts.append(f"### Waveguide Trace {idx}:\n```json\n{json.dumps(tr, indent=2)}\n```")
        if already_admitted_families:
            parts.append(
                "\n## Already Admitted Waveguide Law Families (DO NOT REPEAT — choose a DIFFERENT family!):\n"
                + "\n".join(f"- `{fam}`" for fam in already_admitted_families)
            )
        parts.append(
            "\nInspect the Wideword/PDM traces above, formulate the matching `WaveguidePhysicsSpec` "
            "(setting physical/architectural guard flags accurately so Lakatosian probes pass), "
            "and author zero-`sorry` Core Lean 4.36.0 proofs."
        )
        base_prompt = "\n".join(parts)

        history: List[SynthesisTurnRecord] = []
        repair_feedback = ""

        for round_idx in range(1, self.max_repair_rounds + 1):
            prompt = base_prompt if not repair_feedback else f"{base_prompt}\n\n{repair_feedback}"
            task_tag = "theorem_synthesis" if round_idx == 1 else "proof_repair"
            parsed, raw_or_err, model_used = self.backend.complete_json_proposal(
                prompt=prompt,
                system=WAVEGUIDE_PHYSICS_SYSTEM_PROMPT,
                schema=WAVEGUIDE_PHYSICS_JSON_SCHEMA,
                task=task_tag,
                slot="reasoning",
            )

            turn_rec = SynthesisTurnRecord(
                round_idx=round_idx,
                model_used=model_used,
                proposal_payload=parsed,
            )

            if parsed is None:
                turn_rec.lakatos_feedback = f"Invalid JSON output: {raw_or_err}"
                history.append(turn_rec)
                repair_feedback = f"## Round {round_idx} JSON Parse Failure\n`{raw_or_err}`\nReturn ONLY valid JSON."
                continue

            try:
                fam = str(parsed.get("law_family", "")).strip()
                spec = WaveguidePhysicsSpec(
                    law_id=str(parsed.get("law_id", f"wg_r{round_idx}")),
                    description=str(parsed.get("description", "Proof-carrying SOL Waveguide theorem")),
                    law_family=fam,  # type: ignore[arg-type]
                    lean_proof_tactics=str(parsed.get("lean_proof_tactics", "")).strip(),
                    lean_bridge_tactics=str(parsed.get("lean_bridge_tactics", "")).strip(),
                    preserve_alu_flags=bool(parsed.get("preserve_alu_flags", True)),
                    right_to_left_msb_first=bool(parsed.get("right_to_left_msb_first", True)),
                    require_distinct_period_quadrature=bool(
                        parsed.get("require_distinct_period_quadrature", True)
                    ),
                    min_amplitude_threshold=float(parsed.get("min_amplitude_threshold", 0.5)),
                    forbid_predicated_memory_stores=bool(
                        parsed.get("forbid_predicated_memory_stores", True)
                    ),
                    require_dead_arm_flags=bool(parsed.get("require_dead_arm_flags", True)),
                    enforce_raw_war_waw_and_shard_disjointness=bool(
                        parsed.get("enforce_raw_war_waw_and_shard_disjointness", True)
                    ),
                    forbid_duplicate_clear_on_recv_channel=bool(
                        parsed.get("forbid_duplicate_clear_on_recv_channel", True)
                    ),
                    require_nonzero_route_mask=bool(
                        parsed.get("require_nonzero_route_mask", True)
                    ),
                    use_reduced_mass_resonator_tuning=bool(
                        parsed.get("use_reduced_mass_resonator_tuning", True)
                    ),
                    preserve_quadrature_pair_relocation=bool(
                        parsed.get("preserve_quadrature_pair_relocation", True)
                    ),
                    enforce_subunity_pml_damping=bool(
                        parsed.get("enforce_subunity_pml_damping", True)
                    ),
                    forbid_naive_any_generate_carry=bool(
                        parsed.get("forbid_naive_any_generate_carry", True)
                    ),
                    preserve_cluster_spine_carry=bool(
                        parsed.get("preserve_cluster_spine_carry", True)
                    ),
                    enforce_simd_subword_carry_kill=bool(
                        parsed.get("enforce_simd_subword_carry_kill", True)
                    ),
                    forbid_nonassociative_geodesic_reduction=bool(
                        parsed.get("forbid_nonassociative_geodesic_reduction", True)
                    ),
                    require_unique_hcam_tag_match=bool(
                        parsed.get("require_unique_hcam_tag_match", True)
                    ),
                    enforce_multihop_coherence_budget=bool(
                        parsed.get("enforce_multihop_coherence_budget", True)
                    ),
                    require_strict_majority_quorum=bool(
                        parsed.get("require_strict_majority_quorum", True)
                    ),
                    require_all_participant_rollback_snapshots=bool(
                        parsed.get("require_all_participant_rollback_snapshots", True)
                    ),
                    require_hierarchical_strict_quorum=bool(
                        parsed.get("require_hierarchical_strict_quorum", True)
                    ),
                    enforce_alphabetical_s2pl_lock_order=bool(
                        parsed.get("enforce_alphabetical_s2pl_lock_order", True)
                    ),
                    require_transitive_compaction_remap=bool(
                        parsed.get("require_transitive_compaction_remap", True)
                    ),
                    enforce_cfl_wavefront_stability=bool(
                        parsed.get("enforce_cfl_wavefront_stability", True)
                    ),
                    require_balanced_remainder_tensor_sharding=bool(
                        parsed.get("require_balanced_remainder_tensor_sharding", True)
                    ),
                    forbid_consensus_and_exclusive_lock_bypass=bool(
                        parsed.get("forbid_consensus_and_exclusive_lock_bypass", True)
                    ),
                    require_sandbox_token_and_pdm_relocation_guard=bool(
                        parsed.get("require_sandbox_token_and_pdm_relocation_guard", True)
                    ),
                    enforce_cross_manifold_wait_for_acyclic_locks=bool(
                        parsed.get("enforce_cross_manifold_wait_for_acyclic_locks", True)
                    ),
                    require_two_tier_quorum_and_uniform_checkpoint_hash=bool(
                        parsed.get("require_two_tier_quorum_and_uniform_checkpoint_hash", True)
                    ),
                    require_manifest_level_verdict_alignment=bool(
                        parsed.get("require_manifest_level_verdict_alignment", True)
                    ),
                    require_candidate_phase_table_isolation=bool(
                        parsed.get("require_candidate_phase_table_isolation", True)
                    ),
                    require_lossless_bijective_reshape_and_quadrature_leases=bool(
                        parsed.get("require_lossless_bijective_reshape_and_quadrature_leases", True)
                    ),
                    require_tick_aligned_cadence_and_unanimous_sequencers=bool(
                        parsed.get("require_tick_aligned_cadence_and_unanimous_sequencers", True)
                    ),
                    require_multiaxis_feedback_and_passive_pml_bounds=bool(
                        parsed.get("require_multiaxis_feedback_and_passive_pml_bounds", True)
                    ),
                    require_acyclic_levelup_dag_and_scoped_sandbox_tokens=bool(
                        parsed.get("require_acyclic_levelup_dag_and_scoped_sandbox_tokens", True)
                    ),
                    require_brent_kung_prefix_and_prepared_atomic_2pc=bool(
                        parsed.get("require_brent_kung_prefix_and_prepared_atomic_2pc", True)
                    ),
                    require_total_state_hash_guard_and_fail_closed_oracle=bool(
                        parsed.get("require_total_state_hash_guard_and_fail_closed_oracle", True)
                    ),
                    require_scored_geodesic_routes_and_verified_rebalance_commit=bool(
                        parsed.get("require_scored_geodesic_routes_and_verified_rebalance_commit", True)
                    ),
                    require_nonempty_route_fault_matrices_and_7map_rollback=bool(
                        parsed.get("require_nonempty_route_fault_matrices_and_7map_rollback", True)
                    ),
                    require_edge_preserving_topology_guard_and_abort_monotonic_migration=bool(
                        parsed.get(
                            "require_edge_preserving_topology_guard_and_abort_monotonic_migration",
                            True,
                        )
                    ),
                    require_none_safe_resonant_sync_and_disjoint_multicore_binding=bool(
                        parsed.get(
                            "require_none_safe_resonant_sync_and_disjoint_multicore_binding", True
                        )
                    ),
                    require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback=bool(
                        parsed.get(
                            "require_all_packet_wavefront_enclosure_and_fail_closed_6map_rollback",
                            True,
                        )
                    ),
                    require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze=bool(
                        parsed.get(
                            "require_monotonic_hash_chained_burnin_and_ordered_api_rc_freeze",
                            True,
                        )
                    ),
                    require_default_deny_gateway_12inv_lockdown_and_payload_finalization=bool(
                        parsed.get(
                            "require_default_deny_gateway_12inv_lockdown_and_payload_finalization",
                            True,
                        )
                    ),
                    xi_trigger_value=max(2.5, float(xi_t)),
                    entailed_claim_ids=entailed_claim_ids,
                )
            except Exception as exc:
                turn_rec.lakatos_feedback = f"Spec parse error: {exc}"
                history.append(turn_rec)
                repair_feedback = f"## Round {round_idx} Spec Parse Error\n`{exc}`\nFix JSON fields and retry."
                continue

            if spec.law_family in set(already_admitted_families):
                msg = f"Waveguide law family `{spec.law_family}` is already admitted; synthesize a different family."
                turn_rec.lakatos_feedback = msg
                history.append(turn_rec)
                repair_feedback = f"## Round {round_idx} Duplicate Family Rejected\n{msg}"
                continue

            # 1. Lakatosian Live Wideword / PrefixCarry / PDM Counterexample Check
            lak_err = lakatos_check_waveguide_physics(spec)
            if lak_err is not None:
                turn_rec.lakatos_feedback = lak_err["reason"]
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} Lakatosian Waveguide / PDM Counterexample\n"
                    f"Your waveguide conjecture (`law_family={spec.law_family}`) was REFUTED by a live "
                    f"`sol-core` Wideword/PDM probe:\n- **{lak_err['kind']}**: {lak_err['reason']}\n"
                    "Refine your guard flags and return the updated JSON object."
                )
                continue

            # 2. TCB Dual Compilation
            try:
                capsule, compiled_pass = compile_waveguide_physics_spec(spec)
            except ValueError as exc:
                turn_rec.lean_rejection = f"TCB compilation/confinement error: {exc}"
                history.append(turn_rec)
                repair_feedback = (
                    f"## Round {round_idx} TCB Confinement Rejection\n`{exc}`\n"
                    "Provide ONLY confined Core Lean 4.36.0 tactics (do NOT reference `AMB.SOL.Waveguide` or top-level keywords)."
                )
                continue

            thm_name = (
                capsule.lean_bridge_theorem_name
                if isinstance(capsule, GenesisConjectureCapsule)
                else capsule.lean_theorem_full_name
            )
            self.kernel_ranger.register_theorem_binding(
                thm_name,
                compiled_pass.pass_id,
                compiled_pass.transform_sha256,
            )
            k_receipt, _ = self.kernel_ranger.verify_capsule(capsule)

            if k_receipt.approved:
                turn_rec.approved = True
                history.append(turn_rec)
                return SynthesizedWaveguideResult(
                    succeeded=True,
                    spec=spec,
                    capsule=capsule,
                    compiled_pass=compiled_pass,
                    kernel_receipt=k_receipt,
                    history=history,
                )

            self.kernel_ranger.registered_transform_hashes.pop(thm_name, None)
            turn_rec.lean_rejection = k_receipt.rejection_reason
            turn_rec.lean_diagnostics = k_receipt.compiler_diagnostics
            history.append(turn_rec)

            repair_feedback = (
                f"## Round {round_idx} Lean 4.36.0 Kernel (`K_0`) Compiler Rejection\n"
                f"Your Waveguide PCC conjecture passed Lakatosian checks, but `lake env lean` "
                f"rejected your proof (`{k_receipt.rejection_reason}`).\n\n"
                f"### Generated Lean 4 File Sent to Kernel:\n```lean\n{capsule.inline_lean_snippet}\n```\n\n"
                f"### Lean 4.36.0 Compiler Diagnostics:\n```text\n{k_receipt.compiler_diagnostics}\n```\n\n"
                "Repair `lean_proof_tactics` and/or `lean_bridge_tactics` (Core Lean 4.36.0, zero `sorry`s, "
                "zero custom axioms) and return the complete JSON object."
            )

        return SynthesizedWaveguideResult(succeeded=False, history=history)
