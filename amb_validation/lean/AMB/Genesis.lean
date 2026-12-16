/-
  AMB/Genesis.lean
  Stage 4 Autoformalization of AMB Phase 3 (Constructive Ontological Genesis ΔL):
    * FaithfulRetraction & GenesisCapsule
    * Theorem 5 (Conservative Ideal-Element Transfer: Fast-Forward & Barrier)
    * Quotient Congruence Trajectory Soundness
    * Concrete Z[i] (`GaussianExt`) Binary-Exponentiation Genesis Witness
    * Theorem 6 (Escape from Fixed-Ontology Saturation & Collapse of Ξ_{t+1})
    * Theorem 7 (Anti-Bloat & Single-Use Syntactic Macro Rejection)
  Zero `sorry`s, zero custom axioms.
-/

import AMB.State
import AMB.Utility
import AMB.MetaTheorems

namespace AMB

/-! =========================================================================
    1. Iterated Dynamics, Faithful Retraction, and Genesis Capsule
    ========================================================================= -/

/-- `n`-step discrete dynamical evolution `M^[n](x)`. -/
def iterStep {α : Type} (M : α → α) : Nat → α → α
  | 0,     x => x
  | n + 1, x => M (iterStep M n x)

/--
  Faithful Embedding–Retraction Pair (`r ∘ ι = id_Base`).
  Guarantees conservative extension without ideal collapse (`I ∩ A = {0}`).
-/
structure FaithfulRetraction (Base Ext : Type) where
  embed    : Base → Ext
  retract  : Ext → Base
  left_inv : ∀ x : Base, retract (embed x) = x

/-- Any faithful retraction enforces strict injectivity of `embed` (preventing Pathology 1). -/
theorem FaithfulRetraction.embed_injective {Base Ext : Type}
    (tr : FaithfulRetraction Base Ext) {x y : Base}
    (h : tr.embed x = tr.embed y) : x = y := by
  have h_ret : tr.retract (tr.embed x) = tr.retract (tr.embed y) := congrArg tr.retract h
  rw [tr.left_inv x, tr.left_inv y] at h_ret
  exact h_ret

/--
  Certified Ontological Genesis Capsule `G = (ΔL, π_wf, π_inhabit, Transfer, Θ_bridge)`.
-/
structure GenesisCapsule (Base Ext Input Obs : Type) where
  witnessInhabit : Ext
  transfer       : FaithfulRetraction Base Ext
  defBits        : Nat
  defBits_pos    : defBits > 0
  bridgeRealizer : EndSound Input Obs


/-! =========================================================================
    2. Theorem 5: Conservative Ideal-Element Transfer & Quotient Congruence
    ========================================================================= -/

/-- One-step dynamical semi-conjugacy lifts inductively to all horizons `n : Nat`. -/
theorem semiconj_iter {Base Ext : Type}
    (embed : Base → Ext) (M : Base → Base) (M_hat : Ext → Ext)
    (h_semiconj : ∀ x : Base, embed (M x) = M_hat (embed x)) :
    ∀ (n : Nat) (x : Base), embed (iterStep M n x) = iterStep M_hat n (embed x)
  | 0,     _ => rfl
  | n + 1, x => by
    simp only [iterStep]
    rw [h_semiconj (iterStep M n x), semiconj_iter embed M M_hat h_semiconj n x]

/--
  THEOREM 5(a) (Conservative Ideal-Element Fast-Forward Transfer / Hilbert Elimination):
  If `(embed, retract)` is a faithful retraction and `M_hat` is semi-conjugate to `M`,
  then ANY verified fast-forward operator `fastHat` in the adjoined ontology `Ext`
  retracts to an exact, zero-defect `n`-step fast-forward on base carrier `Base`.
-/
theorem theorem5_conservative_ideal_transfer
    {Base Ext : Type}
    (tr : FaithfulRetraction Base Ext)
    (M : Base → Base) (M_hat : Ext → Ext)
    (h_semiconj : ∀ x : Base, tr.embed (M x) = M_hat (tr.embed x))
    (fastHat : Nat → Ext → Ext)
    (h_fast : ∀ (n : Nat) (z : Ext), fastHat n z = iterStep M_hat n z) :
    ∀ (n : Nat) (x : Base), tr.retract (fastHat n (tr.embed x)) = iterStep M n x := by
  intro n x
  rw [h_fast n (tr.embed x)]
  rw [← semiconj_iter tr.embed M M_hat h_semiconj n x]
  exact tr.left_inv (iterStep M n x)

theorem invariant_iter {Ext W : Type} (M_hat : Ext → Ext) (J_hat : Ext → W)
    (h_inv : ∀ z : Ext, J_hat (M_hat z) = J_hat z) :
    ∀ (n : Nat) (z : Ext), J_hat (iterStep M_hat n z) = J_hat z
  | 0,     _ => rfl
  | n + 1, z => by
    simp only [iterStep]
    rw [h_inv (iterStep M_hat n z), invariant_iter M_hat J_hat h_inv n z]

/--
  THEOREM 5(b) (Conservative Ideal-Element Barrier Transfer — Channel II):
  Any conserved invariant `J_hat` in the adjoined space `Ext` under semi-conjugacy
  yields a zero-false-negative unreachability barrier on base dynamics `M`.
-/
theorem theorem5_ideal_barrier_transfer
    {Base Ext W : Type}
    (tr : FaithfulRetraction Base Ext)
    (M : Base → Base) (M_hat : Ext → Ext)
    (h_semiconj : ∀ x : Base, tr.embed (M x) = M_hat (tr.embed x))
    (J_hat : Ext → W)
    (h_inv : ∀ z : Ext, J_hat (M_hat z) = J_hat z)
    (x₀ x_target : Base)
    (h_diff : J_hat (tr.embed x₀) ≠ J_hat (tr.embed x_target)) :
    ∀ n : Nat, iterStep M n x₀ ≠ x_target := by
  intro n h_reach
  have h_emb : tr.embed (iterStep M n x₀) = tr.embed x_target := congrArg tr.embed h_reach
  rw [semiconj_iter tr.embed M M_hat h_semiconj n x₀] at h_emb
  have h_j : J_hat (iterStep M_hat n (tr.embed x₀)) = J_hat (tr.embed x_target) :=
    congrArg J_hat h_emb
  rw [invariant_iter M_hat J_hat h_inv n (tr.embed x₀)] at h_j
  exact h_diff h_j

/--
  Quotient Morphogenesis Soundness (`G_quot` Bridge Theorem — prevents Pathology 2):
  Dynamical congruence + observable congruence lift across arbitrary trajectory horizons `n`.
-/
theorem quotient_congruence_iter_sound
    {Base Obs : Type}
    (eqv : Base → Base → Prop)
    (M : Base → Base)
    (obs : Base → Obs)
    (h_cong : ∀ x y, eqv x y → eqv (M x) (M y))
    (h_obs  : ∀ x y, eqv x y → obs x = obs y)
    {x y : Base} (h_xy : eqv x y) :
    ∀ n : Nat, obs (iterStep M n x) = obs (iterStep M n y) := by
  suffices h_eqv_n : ∀ n : Nat, eqv (iterStep M n x) (iterStep M n y) by
    intro n
    exact h_obs _ _ (h_eqv_n n)
  intro n
  induction n with
  | zero => exact h_xy
  | succ k ih =>
    simp only [iterStep]
    exact h_cong _ _ ih


/-! =========================================================================
    3. Concrete Z[i] (`GaussianExt`) Logarithmic Fast-Power Genesis Witness
    ========================================================================= -/

/-- Adjoined quadratic ring `Z[ξ] / (ξ² + 1)` synthesized by `G_adj` (`ξ² = -1`). -/
structure GaussianExt where
  re : Int
  im : Int
  deriving Repr, DecidableEq

namespace GaussianExt

def one : GaussianExt := ⟨1, 0⟩

def mul (u v : GaussianExt) : GaussianExt :=
  ⟨u.re * v.re - u.im * v.im, u.re * v.im + u.im * v.re⟩

theorem one_mul (z : GaussianExt) : mul one z = z := by
  cases z with
  | mk r i =>
    simp [mul, one]

theorem mul_one (z : GaussianExt) : mul z one = z := by
  cases z with
  | mk r i =>
    simp [mul, one]

theorem mul_assoc (u v w : GaussianExt) :
    mul (mul u v) w = mul u (mul v w) := by
  cases u with
  | mk u1 u2 =>
    cases v with
    | mk v1 v2 =>
      cases w with
      | mk w1 w2 =>
        simp only [mul, mk.injEq]
        constructor
        · simp only [Int.sub_mul, Int.add_mul, Int.mul_sub, Int.mul_add, Int.mul_assoc]
          omega
        · simp only [Int.sub_mul, Int.add_mul, Int.mul_sub, Int.mul_add, Int.mul_assoc]
          omega

/-- Sequential exponentiation `z^n` in `GaussianExt`. -/
def pow (z : GaussianExt) : Nat → GaussianExt
  | 0     => one
  | n + 1 => mul z (pow z n)

theorem pow_add (z : GaussianExt) (m n : Nat) :
    pow z (m + n) = mul (pow z m) (pow z n) := by
  induction m with
  | zero =>
    simp [pow, one_mul]
  | succ k ih =>
    have h_succ : k + 1 + n = (k + n) + 1 := by omega
    rw [h_succ]
    simp only [pow, ih, mul_assoc]

theorem pow_sq (z : GaussianExt) (k : Nat) :
    pow (mul z z) k = pow z (2 * k) := by
  induction k with
  | zero => rfl
  | succ m ih =>
    have h2 : 2 * (m + 1) = 2 + 2 * m := by omega
    have h_lhs : pow (mul z z) (m + 1) = mul (mul z z) (pow (mul z z) m) := rfl
    have h_p2 : pow z 2 = mul z z := by simp [pow, mul_one]
    rw [h_lhs, ih, h2, pow_add, h_p2]

/-- `O(log n)` Binary Exponentiation in `GaussianExt` (Channel Ia Supercompilation Target). -/
def fastPow (z : GaussianExt) (n : Nat) : GaussianExt :=
  if n == 0 then
    one
  else
    let half := fastPow (mul z z) (n / 2)
    if n % 2 == 1 then mul z half else half
termination_by n
decreasing_by
  have h_pos : n > 0 := by
    cases n with
    | zero => contradiction
    | succ k => omega
  exact Nat.div_lt_self h_pos (by decide)

/-- Machine-checked equivalence of `O(log n)` `fastPow` and sequential `pow` for ALL `n : Nat`. -/
theorem fastPow_eq_pow (z : GaussianExt) (n : Nat) :
    fastPow z n = pow z n := by
  induction n using Nat.strongRecOn generalizing z with
  | ind m ih =>
    unfold fastPow
    by_cases hm0 : m = 0
    · subst hm0
      rfl
    · have hm_beq : (m == 0) = false := beq_false_of_ne hm0
      have hm_pos : m > 0 := Nat.pos_of_ne_zero hm0
      have h_lt : m / 2 < m := Nat.div_lt_self hm_pos (by decide)
      simp only [hm_beq]
      have h_half := ih (m / 2) h_lt (mul z z)
      rw [h_half, pow_sq]
      by_cases h_odd : m % 2 = 1
      · have h_odd_beq : (m % 2 == 1) = true := beq_iff_eq.mpr h_odd
        simp only [h_odd_beq]
        have h_decomp : m = 1 + 2 * (m / 2) := by omega
        conv => rhs; rw [h_decomp]
        rw [pow_add]
        simp [pow, mul_one]
      · have h_odd_beq : (m % 2 == 1) = false := beq_false_of_ne h_odd
        simp only [h_odd_beq]
        have h_even : m = 2 * (m / 2) := by omega
        conv => rhs; rw [h_even]
        simp

end GaussianExt

/-- Concrete 2D coupled linear recurrence on `Int × Int` resisting 1D scalar decoupling. -/
def coupledRotStep (a b : Int) (p : Int × Int) : Int × Int :=
  (a * p.1 - b * p.2, b * p.1 + a * p.2)

/-- Faithful vector-module isomorphism between `Int × Int` and `GaussianExt`. -/
def gaussianTransfer : FaithfulRetraction (Int × Int) GaussianExt where
  embed    := fun p => ⟨p.1, p.2⟩
  retract  := fun z => (z.re, z.im)
  left_inv := fun ⟨_, _⟩ => rfl

theorem coupledRot_semiconj (a b : Int) (p : Int × Int) :
    gaussianTransfer.embed (coupledRotStep a b p) =
      GaussianExt.mul ⟨a, b⟩ (gaussianTransfer.embed p) := by
  cases p with
  | mk x y =>
    simp [gaussianTransfer, coupledRotStep, GaussianExt.mul, Int.add_comm]

theorem iter_gaussian_mul (g z : GaussianExt) (n : Nat) :
    iterStep (fun w => GaussianExt.mul g w) n z =
      GaussianExt.mul (GaussianExt.pow g n) z := by
  induction n with
  | zero =>
    simp [iterStep, GaussianExt.pow, GaussianExt.one_mul]
  | succ k ih =>
    simp only [iterStep, GaussianExt.pow, ih, GaussianExt.mul_assoc]

/--
  CONCRETE Z[i] GENESIS FAST-FORWARD WITNESS:
  Retracting `O(log n)` binary exponentiation `(a + bξ)^n · (x + yξ)` in the adjoined
  ring `GaussianExt` equals `n`-fold iteration of the coupled 2D base system `(ax - by, bx + ay)`
  universally across all `a b : Int`, `n : Nat`, and `p : Int × Int`!
-/
theorem gaussian_genesis_fast_forward_sound (a b : Int) (n : Nat) (p : Int × Int) :
    gaussianTransfer.retract
      (GaussianExt.mul (GaussianExt.fastPow ⟨a, b⟩ n) (gaussianTransfer.embed p)) =
    iterStep (coupledRotStep a b) n p := by
  let M_hat : GaussianExt → GaussianExt := fun w => GaussianExt.mul ⟨a, b⟩ w
  let fastHat : Nat → GaussianExt → GaussianExt :=
    fun k w => GaussianExt.mul (GaussianExt.fastPow ⟨a, b⟩ k) w
  have h_fast : ∀ (k : Nat) (w : GaussianExt), fastHat k w = iterStep M_hat k w := by
    intro k w
    dsimp [fastHat, M_hat]
    rw [GaussianExt.fastPow_eq_pow, iter_gaussian_mul]
  exact theorem5_conservative_ideal_transfer
    gaussianTransfer (coupledRotStep a b) M_hat (coupledRot_semiconj a b) fastHat h_fast n p

/-- Concrete check: 4-step trajectory of `(3x - 4y, 4x + 3y)` from `(1, 0)` equals `(-527, -336)`. -/
theorem gaussian_genesis_fastpow_eval_check :
    gaussianTransfer.retract
      (GaussianExt.mul (GaussianExt.fastPow ⟨3, 4⟩ 4) (gaussianTransfer.embed (1, 0))) =
    (-527, -336) ∧
    iterStep (coupledRotStep 3 4) 4 (1, 0) = (-527, -336) := by
  rw [GaussianExt.fastPow_eq_pow]
  exact ⟨rfl, rfl⟩


/-! =========================================================================
    4. Theorems 6 & 7: Saturation Escape & Anti-Bloat / Macro Rejection
    ========================================================================= -/

/--
  Definition 3: Ontological Genesis Utility Functional `V(G | S_t)`
  charging positive Definitional Tax `-κ * defBits`.
-/
def genesisUtility (α β γ κ : Nat) (dMDLBridge dWork : Int) (dHor defBits : Nat) : Int :=
  autopoieticUtility α β γ dMDLBridge dWork dHor - (κ : Int) * (defBits : Int)

/--
  THEOREM 6 (Escape from Fixed-Ontology Saturation & Collapse of Ontological Tension):
  Suppose frozen ontology `L_t` has saturated (`maxU_Before ≤ eps0` and `OntologicalTensionFires`),
  and admitting a Genesis Capsule `G` (`defBits > 0`, `κ > 0`) clears `V(G) ≥ tauGenesis > 0`
  while resolving residual friction below `xiCrit * max(eps0, maxU_After)`. Then:
    1. Joint bridge utility in `L_t ⊕ ΔL` strictly breaks the positive ceiling `> tauGenesis > 0`, and
    2. Post-genesis Ontological Tension collapses back into the Exploitation Regime (`¬ OntologicalTensionFires`).
-/
theorem theorem6_saturation_escape_via_genesis
    (α β γ κ tauGenesis defBits dHor : Nat)
    (dMDLBridge dWork : Int)
    (residualBefore residualAfter eps0 maxU_Before maxU_After xiCrit : Nat)
    (h_tau : tauGenesis > 0)
    (h_kappa : κ > 0)
    (h_def : defBits > 0)
    (h_sat_before : maxU_Before ≤ eps0)
    (h_fires_before : residualBefore > xiCrit * eps0)
    (h_admit : genesisUtility α β γ κ dMDLBridge dWork dHor defBits ≥ (tauGenesis : Int))
    (h_resolved : residualAfter ≤ xiCrit * Nat.max eps0 maxU_After) :
    OntologicalTensionFires residualBefore eps0 maxU_Before xiCrit ∧
    autopoieticUtility α β γ dMDLBridge dWork dHor > (tauGenesis : Int) ∧
    autopoieticUtility α β γ dMDLBridge dWork dHor > 0 ∧
    ¬ OntologicalTensionFires residualAfter eps0 maxU_After xiCrit := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · exact corollary3_1_ontological_tension_trigger
      residualBefore eps0 maxU_Before xiCrit h_sat_before h_fires_before
  · unfold genesisUtility at h_admit
    have hk_pos : (κ : Int) > 0 := by omega
    have hd_pos : (defBits : Int) > 0 := by omega
    have h_tax_pos : (κ : Int) * (defBits : Int) > 0 := Int.mul_pos hk_pos hd_pos
    omega
  · unfold genesisUtility at h_admit
    have hk_pos : (κ : Int) > 0 := by omega
    have hd_pos : (defBits : Int) > 0 := by omega
    have h_tax_pos : (κ : Int) * (defBits : Int) > 0 := Int.mul_pos hk_pos hd_pos
    have h_tau_pos : (tauGenesis : Int) > 0 := by omega
    omega
  · unfold OntologicalTensionFires
    omega

/--
  THEOREM 7, PART 1 (Random / Unused Concept Rejection):
  Any candidate concept extension `ΔL` (`defBits > 0`, `κ > 0`) whose bridge theorems yield
  non-positive MDL reduction (`dMDLBridge ≤ 0`), non-positive speedup (`dWork ≤ 0`), and
  zero horizon gain (`dHor = 0`) scores strictly negative Genesis Utility `V ≤ -κ * defBits < 0`.
-/
theorem theorem7_unused_concept_rejected
    (α β γ κ defBits : Nat) (dMDLBridge dWork : Int)
    (h_kappa : κ > 0) (h_def : defBits > 0)
    (h_mdl : dMDLBridge ≤ 0) (h_work : dWork ≤ 0) :
    genesisUtility α β γ κ dMDLBridge dWork 0 defBits ≤ -((κ : Int) * (defBits : Int)) ∧
    genesisUtility α β γ κ dMDLBridge dWork 0 defBits < 0 := by
  unfold genesisUtility autopoieticUtility
  have ha : (α : Int) ≥ 0 := by omega
  have hb : (β : Int) ≥ 0 := by omega
  have h1 : (α : Int) * dMDLBridge ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos ha h_mdl
  have h2 : (β : Int) * dWork ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos hb h_work
  have hk_pos : (κ : Int) > 0 := by omega
  have hd_pos : (defBits : Int) > 0 := by omega
  have h_tax : (κ : Int) * (defBits : Int) > 0 := Int.mul_pos hk_pos hd_pos
  omega

/--
  THEOREM 7, PART 2 (Single-Use Syntactic Macro-Degeneracy Rejection):
  Suppose a macro wraps an existing expression of size `exprBits > 0` (`defBits ≥ exprBits`)
  and is invoked at only ONE call-site of invocation cost `callSiteBits > 0`
  (net AST change `dMDLBridge = exprBits - (exprBits + callSiteBits) = -callSiteBits < 0`),
  yielding zero asymptotic speedup (`dWork ≤ 0`) and zero horizon expansion (`dHor = 0`).
  Then for any `α > 0` and `κ > 0`, `V < -κ * exprBits < 0` strictly!
-/
theorem theorem7_single_use_macro_rejected
    (α β γ κ exprBits defBits callSiteBits : Nat) (dWork : Int)
    (h_alpha : α > 0) (h_kappa : κ > 0)
    (h_expr : exprBits > 0) (h_def : defBits ≥ exprBits)
    (h_call : callSiteBits > 0) (h_work : dWork ≤ 0) :
    genesisUtility α β γ κ
      ((exprBits : Int) - ((exprBits + callSiteBits : Nat) : Int)) dWork 0 defBits <
      -((κ : Int) * (exprBits : Int)) ∧
    genesisUtility α β γ κ
      ((exprBits : Int) - ((exprBits + callSiteBits : Nat) : Int)) dWork 0 defBits < 0 := by
  unfold genesisUtility autopoieticUtility
  have h_diff : (exprBits : Int) - ((exprBits + callSiteBits : Nat) : Int) = -(callSiteBits : Int) := by
    omega
  rw [h_diff]
  have ha : (α : Int) > 0 := by omega
  have hc : (-(callSiteBits : Int)) < 0 := by omega
  have h_mdl_neg : (α : Int) * (-(callSiteBits : Int)) < 0 := Int.mul_neg_of_pos_of_neg ha hc
  have hb : (β : Int) ≥ 0 := by omega
  have h_w_nonpos : (β : Int) * dWork ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos hb h_work
  have hk_nonneg : (κ : Int) ≥ 0 := by omega
  have h_def_ge : (defBits : Int) ≥ (exprBits : Int) := by omega
  have h_tax_ge : (κ : Int) * (exprBits : Int) ≤ (κ : Int) * (defBits : Int) :=
    Int.mul_le_mul_of_nonneg_left h_def_ge hk_nonneg
  have hk_pos : (κ : Int) > 0 := by omega
  have he_pos : (exprBits : Int) > 0 := by omega
  have h_expr_tax_pos : (κ : Int) * (exprBits : Int) > 0 := Int.mul_pos hk_pos he_pos
  omega

end AMB
