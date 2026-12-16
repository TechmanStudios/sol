/-
  AMB/Utility.lean
  Stage 4 Autoformalization: Computable Epistemic MDL (Seam C),
  Stationary Cumulative-Union Horizon Expansion (Seam E),
  Autopoietic Utility Functional U, and Tautology Elimination Lemma.
-/

namespace AMB

/-- Finite sum of `Nat`-valued sequence `f 0 + f 1 + ... + f (n - 1)`. -/
def sumNat (f : Nat → Nat) : Nat → Nat
  | 0     => 0
  | n + 1 => sumNat f n + f n

/-- Finite sum of `Int`-valued sequence `f 0 + f 1 + ... + f (n - 1)`. -/
def sumInt (f : Nat → Int) : Nat → Int
  | 0     => 0
  | n + 1 => sumInt f n + f n

theorem sumNat_zero (n : Nat) : sumNat (fun _ => 0) n = 0 := by
  induction n with
  | zero => rfl
  | succ k ih => simp [sumNat, ih]

theorem sumNat_add (f g : Nat → Nat) (n : Nat) :
    sumNat (fun k => f k + g k) n = sumNat f n + sumNat g n := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp [sumNat, ih]
    omega

theorem sumNat_le (f g : Nat → Nat) (n : Nat) (h : ∀ k, k < n → f k ≤ g k) :
    sumNat f n ≤ sumNat g n := by
  induction n with
  | zero => simp [sumNat]
  | succ k ih =>
    have ih' := ih (fun i hi => h i (Nat.lt_succ_of_lt hi))
    have hk  := h k (Nat.lt_succ_self k)
    simp [sumNat]
    omega

theorem sumInt_add (f g : Nat → Int) (n : Nat) :
    sumInt (fun k => f k + g k) n = sumInt f n + sumInt g n := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp [sumInt, ih]
    omega

theorem sumInt_ge_const {f : Nat → Int} {c : Int} (n : Nat)
    (h : ∀ k, k < n → f k ≥ c) :
    sumInt f n ≥ (n : Int) * c := by
  induction n with
  | zero => simp [sumInt]
  | succ k ih =>
    have ih' : (k : Int) * c ≤ sumInt f k := ih (fun i hi => h i (Nat.lt_succ_of_lt hi))
    have hk  : c ≤ f k := h k (Nat.lt_succ_self k)
    have hsum : (k : Int) * c + c ≤ sumInt f k + f k := Int.add_le_add ih' hk
    have hcast : ((k + 1 : Nat) : Int) * c = (k : Int) * c + c := by
      have h1 : ((k + 1 : Nat) : Int) = (k : Int) + 1 := by omega
      rw [h1, Int.add_mul, Int.one_mul]
    simp only [sumInt]
    rw [hcast]
    exact hsum

/-! ### 1. Computable Epistemic MDL Functional (Seam C Patch) -/

/-- Computable Typed-AST + Residual Description Length `L_comp` in bits. -/
def mdlLength (interfaceBits residualBits : Nat) : Nat :=
  interfaceBits + residualBits

/-- Incremental computable MDL compression gain `ΔI_MDL = L_before - L_after`. -/
def deltaIMDL (oldLen newLen : Nat) : Int :=
  (oldLen : Int) - (newLen : Int)

theorem telescoping_int_diff (L : Nat → Nat) (K : Nat) :
    sumInt (fun k => (L k : Int) - (L (k + 1) : Int)) K = (L 0 : Int) - (L K : Int) := by
  induction K with
  | zero => simp [sumInt]
  | succ k ih =>
    simp [sumInt, ih]
    omega

/-- Cumulative computable MDL gain across `K` epochs is bounded above by initial length `L 0`. -/
theorem mdl_telescoping_le_initial (L : Nat → Nat) (K : Nat) :
    sumInt (fun k => deltaIMDL (L k) (L (k + 1))) K ≤ (L 0 : Int) := by
  have h := telescoping_int_diff L K
  unfold deltaIMDL
  omega

/-! ### 2. Stationary Cumulative-Union Horizon Expansion (Seam E Patch) -/

/-- Cumulative monotone solved indicator for a single task across epochs `0..t`. -/
def cumulTaskSolved (hTask : Nat → Bool) : Nat → Bool
  | 0     => hTask 0
  | t + 1 => cumulTaskSolved hTask t || hTask (t + 1)

theorem cumulTaskSolved_of_zero (hTask : Nat → Bool) (h0 : hTask 0 = true) :
    ∀ k, cumulTaskSolved hTask k = true
  | 0     => h0
  | k + 1 => by simp [cumulTaskSolved, cumulTaskSolved_of_zero hTask h0 k]

/-- Single-task measure gain at step `t`: counts `w` iff newly solved outside `H_bar_t`. -/
def singleTaskDeltaH (w : Nat) (hTask : Nat → Bool) (t : Nat) : Nat :=
  if (!cumulTaskSolved hTask t) && hTask (t + 1) then w else 0

theorem boolGainStep (w : Nat) (ck hk1 : Bool) :
    (if (!false && ck) = true then w else 0) + (if (!ck && hk1) = true then w else 0) =
      if (!false && (ck || hk1)) = true then w else 0 := by
  cases ck <;> cases hk1 <;> simp

/--
  Exact telescoping identity for an arbitrary (possibly oscillating / non-monotone!)
  task solubility sequence `hTask : Nat → Bool`: a task is counted at most once!
-/
theorem singleTaskDeltaH_sum_exact (w : Nat) (hTask : Nat → Bool) (K : Nat) :
    sumNat (singleTaskDeltaH w hTask) K =
      if (!hTask 0) && cumulTaskSolved hTask K then w else 0 := by
  induction K with
  | zero =>
    cases h0 : hTask 0 <;> simp [sumNat, cumulTaskSolved, h0]
  | succ k ih =>
    simp only [sumNat, ih, singleTaskDeltaH, cumulTaskSolved]
    cases h0 : hTask 0
    · exact boolGainStep w (cumulTaskSolved hTask k) (hTask (k + 1))
    · have htrue : cumulTaskSolved hTask k = true := cumulTaskSolved_of_zero hTask h0 k
      simp [htrue]

theorem singleTaskDeltaH_sum_le (w : Nat) (hTask : Nat → Bool) (K : Nat) :
    sumNat (singleTaskDeltaH w hTask) K ≤ w := by
  rw [singleTaskDeltaH_sum_exact]
  split <;> omega

/-- Total stationary cumulative-union horizon expansion `ΔH_bar_B` across `numTasks` tasks at epoch `t`. -/
def deltaHBar (mu0 : Nat → Nat) (numTasks : Nat) (H : Nat → Nat → Bool) (t : Nat) : Nat :=
  sumNat (fun i => singleTaskDeltaH (mu0 i) (fun k => H k i) t) numTasks

theorem sumNat_swap (f : Nat → Nat → Nat) (K N : Nat) :
    sumNat (fun t => sumNat (fun i => f t i) N) K =
      sumNat (fun i => sumNat (fun t => f t i) K) N := by
  induction K with
  | zero =>
    simp [sumNat, sumNat_zero]
  | succ k ihk =>
    simp [sumNat, ihk, ← sumNat_add]

/--
  Seam E Resolution Theorem: For ANY (even oscillating/non-monotone) horizon trajectory `H`,
  cumulative stationary horizon gain across `K` epochs never exceeds total measure mass `∑ mu0`.
-/
theorem horizon_cumulative_le_total_mass
    (mu0 : Nat → Nat) (numTasks : Nat) (H : Nat → Nat → Bool) (K : Nat) :
    sumNat (deltaHBar mu0 numTasks H) K ≤ sumNat mu0 numTasks := by
  unfold deltaHBar
  rw [sumNat_swap]
  apply sumNat_le
  intro i _
  exact singleTaskDeltaH_sum_le (mu0 i) (fun k => H k i) K

/-! ### 3. Computable Autopoietic Utility & Tautology Elimination Lemma -/

/--
  Patched Computable Autopoietic Utility Functional (scaled integer representation):
  `U = α * ΔI_MDL + β * ΔW_B + γ * ΔH_bar_B`
-/
def autopoieticUtility (α β γ : Nat) (dMDL dWork : Int) (dHor : Nat) : Int :=
  (α : Int) * dMDL + (β : Int) * dWork + (γ : Int) * (dHor : Int)

/--
  Tautology Elimination Lemma:
  Any non-compressing valid tautology (`stmtBits > 0`, `newLen = oldLen + stmtBits`),
  with non-positive runtime speedup (`dWork ≤ 0`, e.g. dispatch overhead without firing)
  and zero frontier horizon expansion (`dHor = 0`), scores strictly negative utility (`U < 0`).
-/
theorem tautology_utility_strictly_negative
    (α β γ oldLen stmtBits : Nat) (dWork : Int)
    (hα : α > 0) (hStmt : stmtBits > 0) (hWork : dWork ≤ 0) :
    autopoieticUtility α β γ (deltaIMDL oldLen (oldLen + stmtBits)) dWork 0 < 0 := by
  unfold autopoieticUtility deltaIMDL
  have hDiff : (oldLen : Int) - ((oldLen + stmtBits : Nat) : Int) = -(stmtBits : Int) := by
    omega
  rw [hDiff]
  have ha : (α : Int) > 0 := by omega
  have hs : (-(stmtBits : Int)) < 0 := by omega
  have h1 : (α : Int) * (-(stmtBits : Int)) < 0 := Int.mul_neg_of_pos_of_neg ha hs
  have hb : (β : Int) ≥ 0 := by omega
  have h2 : (β : Int) * dWork ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos hb hWork
  omega

/-- Corollary: A tautology never clears any non-negative promotion threshold `τ_promote`. -/
theorem tautology_rejected_by_gate
    (α β γ oldLen stmtBits tauPromote : Nat) (dWork : Int)
    (hα : α > 0) (hStmt : stmtBits > 0) (hWork : dWork ≤ 0) :
    autopoieticUtility α β γ (deltaIMDL oldLen (oldLen + stmtBits)) dWork 0 < (tauPromote : Int) := by
  have hNeg := tautology_utility_strictly_negative α β γ oldLen stmtBits dWork hα hStmt hWork
  omega

end AMB
