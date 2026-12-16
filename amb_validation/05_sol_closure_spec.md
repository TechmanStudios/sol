# Stage 5.2: `SOL` Autopoietic Closure Specification (`v1.1` Interface Contracts)

**Target Codebase:** `g:\docs\TechmanStudios\sol`  
**Formal Theory Anchor:** `autopoietic_mathematical_bootstrapping_v1_1.md` & `amb_validation/lean/AMB`

---

## 1. Architectural Diagnosis: Closing `SOL`'s Open Back-Edge

Inspection of the local `SOL` stack confirms that `SOL` already implements the *empirical shadow* of an Autopoietic Mathematical System, but stops one edge short of deductive reflexive closure:

1. **Continuous & Discrete Graph Physics ($M_0$):** [solMath_v2.tex](file:///g:/docs/TechmanStudios/sol/solMath_v2.tex#L152-L243) defines conservative finite-volume incidence dynamics $\dot{\rho} + B^\top j = s_\rho$ with divergence-free circulatory flux $B^\top j^{(r)} = 0$ and damped edge momentum $\dot{j} + A(j,\rho) = -W_e B p - \alpha j + f_e$. Yet at runtime, [agentic_inventor.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/agentic_inventor.py#L47-L57) evaluates every candidate `LuminaAgent` by stepping `MicroInstructionSequencer` through explicit `SETTLE` loops and post-hoc threshold assertions (`rho_reg >= 14.0`).
2. **Empirical Claim Extraction ($\Phi_{\text{execute}}$):** [claim_compiler.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/claim_compiler.py#L18-L84) scans experiment JSON sweeps into `PendingClaim` instances (`BASIN_STABILITY`, `DEAD_ZONE_LOCK`, `ENERGY_THRESHOLD`, `CASCADE_FIDELITY`) with statistical trial ratios `confidence: float` (`0.0 - 1.0`), writing prose tables to `solKnowledge/proof_packets/`.
3. **Governance & Pass Admission ($\mathcal{K}_0$ / $\mathcal{C}_t$ Gap):**
   - [promotion_court.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/coding_library/sovereign_domain/promotion_court.py#L31-L133) and [evidence_packet.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/coding_library/sovereign_domain/evidence_packet.py#L15-L37) evaluate empirical tolerance thresholds (`max_phase_error <= 0.05`, `reflection_score <= 0.05`) per run.
   - [sol_waveguide_rc_promotion_court.py](file:///g:/docs/TechmanStudios/sol/tools/sol-core/sol_waveguide_rc_promotion_court.py#L248-L269) (`ProofLedgerRanger`) verifies only that `"proof_claims_status"` metadata and sandbox caveats exist on disk.
   - [sol_waveguide_compiler_pass_admission.py](file:///g:/docs/TechmanStudios/sol/tools/sol-core/sol_waveguide_compiler_pass_admission.py#L189-L200) restricts admission to a **static hardcoded Python set** (`governed_passes = {"channel_kernel_recognition", "cost_model_evaluation", "deterministic_policy_selection"}`).

```mermaid
flowchart TD
    subgraph Existing ["Existing Open-Loop Empirical Flow in SOL"]
        A1["agentic_inventor.py (SETTLE Simulation Sweeps)"] --> A2["claim_compiler.py (PendingClaim, statistical confidence)"]
        A2 --> A3["solKnowledge/proof_packets/LEDGER.md"]
    end

    subgraph Closure ["New v1.1 AMB Closure Modules (Non-Mutating Extension Contracts)"]
        A2 --> B1["LakatosianConjectureFoundry (SymbolicConjectureCapsule + Z3 Monster-Barring)"]
        B1 --> B2["LeanKernelRanger (lake env lean = Immutable K_0 + Axiom Audit)"]
        B2 --> B3["AutopoieticUtilityGate (Computable L_comp + Delta W_B + Stationary Delta H_bar)"]
        B3 -- "U > tau_promote" --> B4["SOLRealizerCompiler R(theta)"]
        B3 -- "U <= tau & Xi_t > Xi_crit" --> B5["OntologicalTensionAlert -> Concept Foundry (Delta L)"]
        B4 -- "Channels Ia/Ib" --> C1["sol_waveguide_compiler_pass_admission.py (Dynamic Proof-Carrying Pass)"]
        B4 -- "Channels II/III" --> C2["agentic_inventor.py (Pre-SETTLE O(1) Barrier & Orbit Quotient)"]
        B4 -- "Channel IV" --> C3["Lean SOL/Tactics.lean (Reflective Decision Procedure)"]
    end
```

---

## 2. Interface Contract 1: Discrete `SOL` Graph Physics in Lean 4 (`SOL/SubstrateSpec.lean`)

To ensure Theorem 1 zero-drift soundness (**Seam A** patch), Lean 4 theorems proved by `SOL` must target the exact discrete graph semantics of [solMath_v2.tex](file:///g:/docs/TechmanStudios/sol/solMath_v2.tex#L168-L242) and [agentic_inventor.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/agentic_inventor.py#L40-L58).

```lean
namespace SOL

/-- Exact rational / fixed-point interval `[lo, hi]` for Channel Ib verified enclosures (Seam A). -/
structure QInterval where
  lo : Int
  hi : Int
  valid : lo ≤ hi

/-- Incidence-matrix semantic graph `G = (V, E)` from `solMath_v2.tex` Section 4.1. -/
structure DiscreteManifoldSpec (numNodes numEdges : Nat) where
  /-- Signed incidence matrix `B ∈ {-1, 0, +1}^{m × n}`: row `e = (i -> j)` has `-1` at `i`, `+1` at `j`. -/
  incidenceB   : Fin numEdges → Fin numNodes → Int
  /-- Each oriented edge has zero column-sum (`∑_v B_{e,v} = 0`), guaranteeing `1ᵀ Bᵀ j = 0`. -/
  zeroRowSum   : ∀ e : Fin numEdges, (List.finRange numNodes).foldl (fun acc v => acc + incidenceB e v) 0 = 0
  /-- Base damping `α ≥ 0` (scaled fixed-point integer) and register retention floor (`14.0` scaled). -/
  dampingAlpha : Nat
  minRegMass   : Int

/-- Foundational Safety & Invariance Specification `Φ_inv` for `SOL` substrates. -/
structure SOLInvariants (numNodes : Nat) where
  massConserved     : Bool  -- `∑_i ρ_i(t) = ∑_i ρ_i(0) + ∑_τ s_ρ(τ)`
  positivityPres    : Bool  -- `∀ i, ρ_i(t) ≥ 0`
  inputInsulated    : Bool  -- Input basins retain logical bit state `[agentic_inventor.py:216]`
  activeRegRetained : Bool  -- Active registers satisfy `ρ_host + ρ_bat ≥ minRegMass` `[agentic_inventor.py:55]`

end SOL
```

---

## 3. Interface Contract 2: Upgrading `claim_compiler.py` (`PendingClaim` $\to$ `SymbolicConjectureCapsule`)

Extend [claim_compiler.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/claim_compiler.py#L73-L84) with a deterministic abductive translator and Z3/interval Lakatosian counterexample refiner (`tools/sol-rsi/conjecture_foundry.py`):

```python
from dataclasses import dataclass, field
from typing import Any, Dict, List, Literal, Optional
from claim_compiler import PendingClaim

CompilationChannel = Literal["Ia_exact_fast_forward", "Ib_interval_enclosure", "II_barrier_prune", "III_symmetry_quotient", "IV_reflection_tactic"]

@dataclass(frozen=True)
class ComputableGuardContract:
    """Seam F compliant total computable guard classifier."""
    guard_id: str
    python_predicate_src: str     # Restricted total AST subset (e.g. "damping >= 12 and c_press <= 100")
    lean_guard_def: str           # Corresponding `Bool`-valued Lean 4 guard function
    worst_case_ops: int           # Charged unconditionally inside `W(q | R(theta)(E_t))`
    guard_ast_sha256: str

@dataclass
class SymbolicConjectureCapsule:
    """Bridges empirical `PendingClaim` (`[AUTO-Cnn]`) into a formal Lean 4 proof obligation."""
    capsule_id: str
    parent_claim: PendingClaim
    channel: CompilationChannel
    ontology_extensions: List[str]          # Empty `[]` in frozen L_t; non-empty `Delta_L` when Xi_t > Xi_crit
    guard: ComputableGuardContract
    lean_namespace: str
    lean_statement_src: str                 # Universal Lean 4 theorem signature (no `sorry`)
    target_transform_ast_sha256: str        # Bound to `bindsTransform` in K_0!
    lakatos_counterexamples: List[Dict[str, Any]] = field(default_factory=list)
    ast_interface_bits: int = 0             # Canonical serialization bit-length for `L_comp` (Seam C)
```

### Lakatosian Pre-Filter Protocol
1. Ingest `PendingClaim` with `confidence == 1.0` and `trials >= 32` (e.g. `DEAD_ZONE_LOCK` or `BASIN_STABILITY` in [claim_compiler.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/claim_compiler.py#L19-L26)).
2. Search via Z3 / boundary perturbation of $(\rho, \alpha, dt, w_e)$ for falsifying state $x^*$ outside the sampled sweep grid.
3. On `sat` counterexample $x^*$, append $x^*$ to `lakatos_counterexamples` and tighten `guard: ComputableGuardContract` (e.g. synthesizing explicit CFL stability inequality `dt * max_weight * c_press <= 2 * alpha`), repeating up to $k_{\max} = 5$ refinements before dispatching to Lean 4 proof search.

---

## 4. Interface Contract 3: `K_0`-Gated Promotion Court & Autopoietic Utility Gate

Upgrade [evidence_packet.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/coding_library/sovereign_domain/evidence_packet.py#L15-L37), [promotion_court.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/coding_library/sovereign_domain/promotion_court.py#L31-L56), and [sol_waveguide_rc_promotion_court.py](file:///g:/docs/TechmanStudios/sol/tools/sol-core/sol_waveguide_rc_promotion_court.py#L248-L269) without breaking existing `SovereignPacket` serialization:

```python
from dataclasses import dataclass
from typing import List, Optional, Tuple

@dataclass(frozen=True)
class KernelVerificationReceipt:
    """Output of immutable `LeanKernelRanger` (`K_0`)."""
    lean_version: str                       # e.g., "4.36.0"
    theorem_full_name: str
    kernel_exit_zero: bool
    axioms_used: Tuple[str, ...]            # Must be subset of `{"propext", "Quot.sound"}` (NO `sorryAx`, NO custom axioms!)
    binds_transform_verified: bool          # Confirms Lean theorem AST hashes match `target_transform_ast_sha256`
    proof_file_sha256: str

@dataclass(frozen=True)
class AutopoieticUtilityReceipt:
    """Computable `v1.1` utility audit (Seams B, C, E, F compliant)."""
    delta_i_mdl_bits: int                   # `L_comp(before) - L_comp(after)`
    delta_w_log_speedup: float              # Includes trie dispatch cost + `guard.worst_case_ops`
    delta_h_bar_stationary: float           # Measured against stationary `mu_0` over cumulative union `H_bar_t`
    alpha: float
    beta: float
    gamma: float
    total_utility: float
    tau_promote: float
    ontological_tension_xi: float
    trigger_concept_invention: bool         # Fires when `max_U_L_t <= eps_0` and `Xi_t > Xi_crit`
```

### Integration into `PromotionCourt` & `ProofLedgerRanger`
- **`LeanKernelRanger`** runs `lake env lean <Module>.lean` plus `#print axioms <theorem_full_name>` in an isolated subprocess with network disabled and read-only access to `SOL/SubstrateSpec.lean`. Any occurrence of `sorryAx`, unratified `axiom`, non-zero exit code, or mismatch between the theorem's compiled operator digest and `target_transform_ast_sha256` forces `recommendation = "reject"`.
- **`ProofLedgerRanger`** ([sol_waveguide_rc_promotion_court.py](file:///g:/docs/TechmanStudios/sol/tools/sol-core/sol_waveguide_rc_promotion_court.py#L248-L269)) gains Tier-2 **Deductive Promotion Mode**: whenever `SovereignPacket.evidence["kernel_receipt"]` carries `kernel_exit_zero == True` and `utility_receipt.total_utility > tau_promote`, the candidate is authorized for **Realizer Compilation** ($\mathfrak{R}(\theta)$).
- **Wake vs. Dream (`sol-hippocampus`) Utility Cadence:**
  - *Wake (`sol-rsi` / `agentic_inventor` runs):* $(\alpha, \beta, \gamma) = (0.02, 1.5, 4.0)$ — prioritizes immediate wall-clock `SETTLE` speedup and newly soluble circuit levels.
  - *Dream (`sol-hippocampus` nightly consolidation):* $(\alpha, \beta, \gamma) = (0.25, 0.5, 2.0)$ — prioritizes unifying hundreds of `[AUTO-Cnn]` empirical packets in `solKnowledge/proof_packets/` into compact foundational lemmas and evicting subsumed compiler passes ($\lvert\mathcal{C}_t\rvert \le C_{\max}$, Seam B).

---

## 5. Interface Contract 4: Realizer Functor Targets ($\mathfrak{R}(\theta)$)

### Target A: Dynamic Proof-Carrying Waveguide Pass Admission
In [sol_waveguide_compiler_pass_admission.py](file:///g:/docs/TechmanStudios/sol/tools/sol-core/sol_waveguide_compiler_pass_admission.py#L28-L67), extend `WaveguidePassAdmissionRequest` with optional proof-carrying fields (defaulting to `None` for full RC1/RC2 backward compatibility):

```python
@dataclass
class ProofCarryingPassDescriptor:
    pass_name: str
    channel: str                            # "Ia_exact_fast_forward" | "Ib_interval_enclosure"
    lean_theorem_full_name: str
    kernel_receipt_digest: str
    utility_receipt_digest: str
    guard_contract: ComputableGuardContract
    callable_entrypoint: str                # Deterministically compiled total Python transform
```

In `evaluate_waveguide_pass_admission` (lines 189–248), replace static rejection of passes outside `governed_passes` when a valid `ProofCarryingPassDescriptor` is presented whose `kernel_receipt_digest` and `utility_receipt_digest` match signed verdicts in `SOL_WAVEGUIDE_RC_COURT_VERDICT_RC2.json`. Admitted passes are indexed in a prefix **Discrimination Tree** keyed on waveguide IR opcodes so pass-dispatch overhead scales logarithmically $O(\log \lvert\mathcal{C}_t\rvert)$ (Seam B).

### Target B: Pre-`SETTLE` Barrier & Symmetry Compilation in `agentic_inventor.py`
In [agentic_inventor.py](file:///g:/docs/TechmanStudios/sol/tools/sol-rsi/agentic_inventor.py#L135-L233), insert a deterministic `CompiledTheoremRegistry.pre_screen(task, program_ast)` hook right before `build_custom_group` and `vm.run(program)` in `run_trial`:
1. **Channel II Barrier Pruning ($O(1)$ Static Rejection):** Compiled conservation and insulation theorems (e.g., proving that a `LuminaAgent` AST lacking source decoupling or violating minimum nudge mass `< 14.0 - rho_init` cannot satisfy `rho_reg >= 14.0` at line 229) reject doomed candidate programs in $< 0.05\text{ ms}$ instead of executing multi-input `SETTLE` PDE trajectories.
2. **Channel III Symmetry Quotienting ($\mathcal{U}/G$ Canonicalization):** Compiled basin-permutation equivariance theorems canonicalize symmetric input-basin and scratch-register permutations (`('A','B','C','D')` at line 143) into a single canonical normal form before simulation, dividing redundant LLM/evolutionary trial evaluations by $\lvert S_k \rvert = k!$.
