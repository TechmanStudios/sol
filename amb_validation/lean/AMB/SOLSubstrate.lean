/-
  AMB/SOLSubstrate.lean
  Phase 2 Live `SOL` Prototype ("Theorem Loop v0"):
  Machine-checked formalization of `SOL` Level 5/6 (`agentic_inventor.py` + `LogosVM`)
  verification invariants and five concrete `SOL` compilation theorems:
    1. `sol_thm_input_insulation_barrier`       (Channel II: Input write-insulation breach)
    2. `sol_thm_causal_cone_barrier`            (Channel II: Disconnected input causal cone)
    3. `sol_thm_mass_deficit_barrier`           (Channel II: Active register mass < 14.0 floor)
    4. `sol_thm_symmetric_input_orbit_quotient` (Channel III: Z_2 / S_k input-orbit collapse)
    5. `sol_genesis_gf2_affine_parity_barrier`  (Phase 3 ΔL Genesis: GF(2) degree-1 vs AND/Cout)
  Zero `sorry`s, zero custom axioms.
-/

import AMB.State
import AMB.Utility
import AMB.MetaTheorems
import AMB.Genesis

namespace AMB.SOL

/-! =========================================================================
    1. Formal Model of `agentic_inventor.py` Trial Verification Semantics
    ========================================================================= -/

/-- Trial outcome tuple matching `agentic_inventor.py:run_trial` lines 210–232. -/
structure TrialCheck where
  logicalOk    : Bool
  insulationOk : Bool
  massOk       : Bool

def TrialCheck.passed (c : TrialCheck) : Bool :=
  c.logicalOk && c.insulationOk && c.massOk

/--
  Trivial Tautology Probe (`1 + 0 = 1`) used to verify that `LeanKernelRanger`
  certifies validity (`K_0 = 1`) while `AutopoieticUtilityGate` rejects `U < 0`.
-/
theorem sol_tautology_probe (n : Nat) : n + 0 = n :=
  Nat.add_zero n


/-! =========================================================================
    2. Channel II Theorem A: Input-Basin Write-Insulation Barrier
    (`agentic_inventor.py:217-222`)
    ========================================================================= -/

/--
  Checks whether final basin assignment preserves all designated input basins.
-/
def checkInputInsulation (inputBasins : List Nat) (initVal finalVal : Nat → Bool) : Bool :=
  inputBasins.all (fun b => finalVal b == initVal b)

theorem list_all_false_of_mem {α : Type} (p : α → Bool) (xs : List α) (x : α)
    (h_mem : x ∈ xs) (h_false : p x = false) :
    xs.all p = false := by
  induction xs with
  | nil => cases h_mem
  | cons hd tl ih =>
    simp only [List.all_cons]
    cases h_mem with
    | head =>
      simp [h_false]
    | tail _ h_tl =>
      have h_rest := ih h_tl
      simp [h_rest]

/--
  SOL CHANNEL II THEOREM 1 (`sol_thm_input_insulation_barrier`):
  If a candidate Lumina program overwrites any input basin `b ∈ inputBasins`
  to a value `finalVal b ≠ initVal b`, `checkInputInsulation` is guaranteed `false`,
  so `TrialCheck.passed` fails universally regardless of output logic or mass!
-/
theorem sol_thm_input_insulation_barrier
    (inputBasins : List Nat) (initVal finalVal : Nat → Bool)
    (logicalOk massOk : Bool) (b : Nat)
    (h_in : b ∈ inputBasins)
    (h_mut : finalVal b ≠ initVal b) :
    (TrialCheck.mk logicalOk (checkInputInsulation inputBasins initVal finalVal) massOk).passed = false := by
  unfold TrialCheck.passed checkInputInsulation
  have h_beq : (finalVal b == initVal b) = false := beq_false_of_ne h_mut
  have h_all : inputBasins.all (fun i => finalVal i == initVal i) = false :=
    list_all_false_of_mem (fun i => finalVal i == initVal i) inputBasins b h_in h_beq
  simp [h_all]


/-! =========================================================================
    3. Channel II Theorem B: Causal-Cone Input-Dependency No-Go Barrier
    ========================================================================= -/

/--
  SOL CHANNEL II THEOREM 2 (`sol_thm_causal_cone_barrier`):
  Suppose a task's expected boolean output `expectedFn : InputEnv → Bool` depends
  essentially on input `b_req` (there exist two environments `env₀, env₁` differing
  only at `b_req` such that `expectedFn env₀ ≠ expectedFn env₁`).
  If a candidate program's causal read-cone for that output excludes `b_req`
  (so `progEval env₀ = progEval env₁` whenever `env₀` and `env₁` agree outside `b_req`),
  then the program CANNOT match `expectedFn` on both `env₀` and `env₁`!
-/
theorem sol_thm_causal_cone_barrier
    {InputEnv : Type}
    (expectedFn progEval : InputEnv → Bool)
    (env₀ env₁ : InputEnv)
    (h_indep : progEval env₀ = progEval env₁)
    (h_essential : expectedFn env₀ ≠ expectedFn env₁) :
    ¬ (progEval env₀ = expectedFn env₀ ∧ progEval env₁ = expectedFn env₁) := by
  intro ⟨h0, h1⟩
  rw [← h0, ← h1] at h_essential
  exact h_essential h_indep


/-! =========================================================================
    4. Channel II Theorem C: Active-Register Mass-Retention Deficit Barrier
    (`agentic_inventor.py:55-57, 225-230`)
    ========================================================================= -/

/--
  Under passive/damped manifold evolution (`leak ≥ 0`), final register mass
  `hostMass + batMass + nudges - leak` cannot exceed `hostMass + batMass + nudges`.
  Whenever `hostMass + batMass + nudges < minRequiredMass` (e.g. `140` in tenths for `14.0`),
  the register breaches `minRequiredMass` for EVERY `leak : Nat`.
-/
theorem sol_thm_mass_deficit_barrier
    (hostMass batMass nudges leak minRequiredMass : Nat)
    (h_deficit : hostMass + batMass + nudges < minRequiredMass) :
    hostMass + batMass + nudges - leak < minRequiredMass := by
  omega


/-! =========================================================================
    5. Channel III Theorem: Input-Permutation Equivariant Orbit Quotient
    ========================================================================= -/

/--
  SOL CHANNEL III THEOREM (`sol_thm_symmetric_input_orbit_quotient`):
  Let `perm : InputEnv → InputEnv` be any symmetry permutation of a task's input space
  (e.g., swapping `(x, y)` in `xor_gate` / `half_adder`, or permuting `(x, y, cin)` in `full_adder`).
  If both the task specification (`expectedFn ∘ perm = expectedFn`) and the candidate
  Lumina program's observable semantics (`progOut ∘ perm = progOut`, `insulOk ∘ perm = insulOk`,
  `massOk ∘ perm = massOk`) are equivariant/invariant under `perm`, then verification on
  `perm env` is strictly identical to verification on `env`—collapsing each symmetry orbit
  to a single canonical representative!
-/
theorem sol_thm_symmetric_input_orbit_quotient
    {InputEnv OutputVal : Type} [BEq OutputVal]
    (perm : InputEnv → InputEnv)
    (expectedFn progOut : InputEnv → OutputVal)
    (insulOk massOk : InputEnv → Bool)
    (h_exp_sym  : ∀ e, expectedFn (perm e) = expectedFn e)
    (h_prog_sym : ∀ e, progOut (perm e) = progOut e)
    (h_ins_sym  : ∀ e, insulOk (perm e) = insulOk e)
    (h_mass_sym : ∀ e, massOk (perm e) = massOk e)
    (env : InputEnv) :
    (TrialCheck.mk (progOut (perm env) == expectedFn (perm env)) (insulOk (perm env)) (massOk (perm env))).passed =
    (TrialCheck.mk (progOut env == expectedFn env) (insulOk env) (massOk env)).passed := by
  rw [h_exp_sym env, h_prog_sym env, h_ins_sym env, h_mass_sym env]


/-! =========================================================================
    6. Phase 3 Ontological Genesis Capsule (`ΔL`): GF(2) Affine-Parity Functor
    (Triggered when `Ξ_t > Ξ_crit` on pure XOR/NOT circuits targeting AND/Cout/MUX)
    ========================================================================= -/

/--
  Reified `ΔL` Concept: Syntax of pure affine `GF(2)` boolean circuits
  (composed arbitrarily of constants, inputs, `NOT`, and `XOR` — excluding `AND`/`OR`/`CMOVE`).
-/
inductive AffineBoolExpr : Type where
  | const : Bool → AffineBoolExpr
  | varX  : AffineBoolExpr
  | varY  : AffineBoolExpr
  | notE  : AffineBoolExpr → AffineBoolExpr
  | xorE  : AffineBoolExpr → AffineBoolExpr → AffineBoolExpr
  deriving Repr, DecidableEq

/-- Inhabitation witness `π_inhabit` for `AffineBoolExpr` (Pathology 4 guard). -/
def affineExprInhabitant : AffineBoolExpr := .xorE .varX .varY

def evalAffine (e : AffineBoolExpr) (x y : Bool) : Bool :=
  match e with
  | .const c    => c
  | .varX       => x
  | .varY       => y
  | .notE sub   => !(evalAffine sub x y)
  | .xorE e1 e2 => xor (evalAffine e1 x y) (evalAffine e2 x y)

/--
  Reified `ΔL` Cohomological / Degree-2 Subcube Parity Invariant (`G_inv` / `G_obs`):
  Measures the 4-corner `GF(2)` derivative `f(0,0) ⊕ f(1,0) ⊕ f(0,1) ⊕ f(1,1)`.
  Vanishes (`false`) on ALL degree-≤1 affine functions; equals `true` on `AND` / `OR` (`deg = 2`).
-/
def subcubeParity2D (f : Bool → Bool → Bool) : Bool :=
  xor (xor (f false false) (f true false)) (xor (f false true) (f true true))

theorem affine_subcube_parity_zero (e : AffineBoolExpr) :
    subcubeParity2D (evalAffine e) = false := by
  induction e with
  | const c =>
    cases c <;> rfl
  | varX => rfl
  | varY => rfl
  | notE sub ih =>
    unfold subcubeParity2D at ih ⊢
    simp only [evalAffine]
    revert ih
    cases evalAffine sub false false <;>
      cases evalAffine sub true false <;>
      cases evalAffine sub false true <;>
      cases evalAffine sub true true <;> decide
  | xorE e1 e2 ih1 ih2 =>
    unfold subcubeParity2D at ih1 ih2 ⊢
    simp only [evalAffine]
    revert ih1 ih2
    cases evalAffine e1 false false <;>
      cases evalAffine e1 true false <;>
      cases evalAffine e1 false true <;>
      cases evalAffine e1 true true <;>
      cases evalAffine e2 false false <;>
      cases evalAffine e2 true false <;>
      cases evalAffine e2 false true <;>
      cases evalAffine e2 true true <;> decide

/--
  PHASE 3 GENESIS BRIDGE THEOREM (`sol_genesis_gf2_affine_parity_barrier`):
  No pure affine (`XOR`/`NOT`/`COPY`) Lumina expression `e : AffineBoolExpr` can EVER
  implement any target boolean specification `targetFn` whose 2D `GF(2)` subcube parity
  is `true` (such as `half_adder` carry `x && y`, `OR`, or 2-bit `full_adder` carry slice)!
-/
theorem sol_genesis_gf2_affine_parity_barrier
    (e : AffineBoolExpr) (targetFn : Bool → Bool → Bool)
    (h_nonlin : subcubeParity2D targetFn = true) :
    ¬ (∀ x y : Bool, evalAffine e x y = targetFn x y) := by
  intro h_eq
  have h_ext : subcubeParity2D (evalAffine e) = subcubeParity2D targetFn := by
    unfold subcubeParity2D
    rw [h_eq false false, h_eq true false, h_eq false true, h_eq true true]
  rw [affine_subcube_parity_zero e, h_nonlin] at h_ext
  contradiction


/-! =========================================================================
    7. Formal Verification of 4-Register (`A, B, C, D`) Pinned ALU Staging
    (Exposes & Proves the Patch for the `LuminaCompiler` `NOT` Swap Clobber)
    ========================================================================= -/

inductive Reg4 : Type where
  | A | B | C | D
  deriving Repr, DecidableEq

def regCopy {Val : Type} (rf : Reg4 → Val) (src dst : Reg4) : Reg4 → Val :=
  fun r => if r == dst then rf src else rf r

def regWrite {Val : Type} (rf : Reg4 → Val) (dst : Reg4) (v : Val) : Reg4 → Val :=
  fun r => if r == dst then v else rf r

/--
  COUNTEREXAMPLE WITNESS (`sol_lumina_unpinned_not_clobber_witness`):
  Models the exact 4-copy sequence previously emitted by `LuminaCompiler` when
  staging unary `NOT` into both `A` and `B` (`src1 = src2 = tmp` in `C`, while `B`
  held live `y`) and evacuating `dest = C` into the falsely-cleared `A`:
    `COPY C -> A`, `COPY B -> C`, `COPY A -> B`, `COPY C -> A`, `C := !(reg A)`.
  Proves that `C` receives `!y` (`!(rf .B)`) instead of `!tmp` (`!(rf .C)`)!
-/
theorem sol_lumina_unpinned_not_clobber_witness (rf : Reg4 → Bool) :
    let rf1 := regCopy rf .C .A
    let rf2 := regCopy rf1 .B .C
    let rf3 := regCopy rf2 .A .B
    let rf4 := regCopy rf3 .C .A
    let rf5 := regWrite rf4 .C (!(rf4 .A))
    rf5 .C = !(rf .B) := by
  rfl

/--
  SOL REGISTER-ALLOCATOR SOUNDNESS THEOREM 1 (`sol_thm_pinned_unary_not_sound`):
  When unary `NOT` reads `src` in-place (with `src` pinned, `dest ≠ src`, and optional
  live evacuation `COPY dest -> free` with `free ≠ src` and `free ≠ dest`), then:
    1. `dest` receives the exact logical inversion `!(rf src)`,
    2. `free` preserves the evacuated live value `rf dest`, and
    3. Every other untouched register `r` (`r ≠ dest`, `r ≠ free`) is strictly invariant!
-/
theorem sol_thm_pinned_unary_not_sound
    (rf : Reg4 → Bool) (src dest free : Reg4)
    (h_dest_ne_src : dest ≠ src)
    (h_free_ne_src : free ≠ src)
    (h_free_ne_dest : free ≠ dest) :
    let rf_evac := regCopy rf dest free
    let rf_post := regWrite rf_evac dest (!(rf_evac src))
    rf_post dest = !(rf src) ∧
    rf_post free = rf dest ∧
    (∀ r : Reg4, r ≠ dest → r ≠ free → rf_post r = rf r) := by
  revert h_dest_ne_src h_free_ne_src h_free_ne_dest
  cases src <;> cases dest <;> cases free <;>
    intro h1 h2 h3 <;>
    (try contradiction) <;>
    refine ⟨rfl, rfl, ?_⟩ <;>
    intro r hr1 hr2 <;>
    cases r <;> (try contradiction) <;> rfl

/--
  SOL REGISTER-ALLOCATOR SOUNDNESS THEOREM 2 (`sol_thm_pinned_binary_aliased_op_sound`):
  When a binary ALU gate `gateFn` has aliased operands (`src1 = src2` staged in `A`
  and duplicated via `COPY A -> B` while pinning both `{A, B}`), and `dest ∈ {C, D}`
  is evacuated to `free` with `free ∉ {A, B, dest}`, then:
    1. `dest` receives `gateFn (rf .A) (rf .A)` without clobbering `A` or `B`, and
    2. `free` preserves the evacuated live value `rf dest`!
-/
theorem sol_thm_pinned_binary_aliased_op_sound
    (gateFn : Bool → Bool → Bool)
    (rf : Reg4 → Bool) (dest free : Reg4)
    (h_dest_not_A : dest ≠ .A) (h_dest_not_B : dest ≠ .B)
    (h_free_not_A : free ≠ .A) (h_free_not_B : free ≠ .B)
    (h_free_ne_dest : free ≠ dest) :
    let rf_dup  := regCopy rf .A .B
    let rf_evac := regCopy rf_dup dest free
    let rf_post := regWrite rf_evac dest (gateFn (rf_evac .A) (rf_evac .B))
    rf_post dest = gateFn (rf .A) (rf .A) ∧
    rf_post free = rf dest := by
  revert h_dest_not_A h_dest_not_B h_free_not_A h_free_not_B h_free_ne_dest
  cases dest <;> cases free <;>
    intro h1 h2 h3 h4 h5 <;>
    (try contradiction) <;>
    exact ⟨rfl, rfl⟩

end AMB.SOL
