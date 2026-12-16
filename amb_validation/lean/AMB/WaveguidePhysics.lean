/-
  AMB/WaveguidePhysics.lean
  Phase 2 Option B — Proof-Carrying Waveguide Compiler & Wideword/PDM Physics:
  Machine-checked Lean 4.36.0 formalization of:
    1. Wideword Algebraic Supercompilation & Flag-Preservation Barriers
       (`sol_wg_wideword_xor_cancel_peephole`, `sol_wg_flag_clobber_witness`,
        `sol_wg_wideword_flag_safe_compaction`).
    2. Parallel-Prefix Carry/Borrow Semigroup & Binary Tree Reduction
       (`sol_wg_prefix_carry_monoid_assoc`, `sol_wg_prefix_carry_noncommutative_witness`,
        `sol_wg_prefix_carry_homomorphism`, `sol_wg_prefix_tree_eq_ripple`).
    3. Phase 3 ΔL PDM Quadrature Carrier Orthogonality & Resonance-Collision Barrier
       (`sol_wg_pdm_carrier_collision_barrier`, `sol_wg_pdm_orthogonal_demod_exact`).
  Zero `sorry`s, zero custom axioms.
-/

namespace AMB.SOL.Waveguide

/-! =========================================================================
    1. Wideword Algebraic Supercompilation & ALU Flag-Preservation Semantics
    ========================================================================= -/

/-- Exact width-parameterized wideword bit-list (`32`-bit, `64`-bit, or arbitrary `W`-bit). -/
def wvXor : List Bool → List Bool → List Bool
  | a :: as, b :: bs => (xor a b) :: wvXor as bs
  | _,       _       => []

def wvAnd : List Bool → List Bool → List Bool
  | a :: as, b :: bs => (a && b) :: wvAnd as bs
  | _,       _       => []

def wvOr : List Bool → List Bool → List Bool
  | a :: as, b :: bs => (a || b) :: wvOr as bs
  | _,       _       => []

def wvNot : List Bool → List Bool
  | a :: as => (!a) :: wvNot as
  | []      => []

/-- Helper: `(a ^^ b) ^^ b = a` on `Bool`. -/
theorem bool_xor_self_cancel (a b : Bool) : xor (xor a b) b = a := by
  cases a <;> cases b <;> rfl

/--
  **Theorem W1a (Wideword Bitvector XOR Self-Inverse Supercompilation):**
  For any `W`-bit widewords `x, y` of equal width (`y.length = x.length`),
  `(x ⊕ y) ⊕ y = x`.
-/
theorem sol_wg_wideword_xor_cancel_peephole :
    ∀ (x y : List Bool), y.length = x.length → wvXor (wvXor x y) y = x
  | [], [] => fun _ => rfl
  | _ :: _, [] => fun h => by simp at h
  | [], _ :: _ => fun h => by simp at h
  | a :: as, b :: bs => fun h => by
      simp only [List.length_cons, Nat.add_right_cancel_iff] at h
      simp only [wvXor, bool_xor_self_cancel]
      exact congrArg (List.cons a) (sol_wg_wideword_xor_cancel_peephole as bs h)

/-- Wideword ALU Architectural Flags (`zero`, `sign`, `carry`, `borrow`, `overflow`). -/
structure WideWordALUState where
  acc      : List Bool
  zeroFlag : Bool
  carryFlag : Bool
  deriving Repr, DecidableEq

def isAllZero : List Bool → Bool
  | []      => true
  | b :: bs => (!b) && isAllZero bs

/-- Bitwise wideword ALU op clears `carryFlag := false` and updates `zeroFlag := isAllZero res`. -/
def execBitwiseXorPair (x y : List Bool) (_prevCarry : Bool) : WideWordALUState :=
  let r1 := wvXor x y
  let r2 := wvXor r1 y
  { acc := r2, zeroFlag := isAllZero r2, carryFlag := false }

/-- Naive flag-oblivious peephole elimination leaves stale `prevCarry` intact! -/
def execNaiveNoOp (x : List Bool) (prevZero prevCarry : Bool) : WideWordALUState :=
  { acc := x, zeroFlag := prevZero, carryFlag := prevCarry }

/-- Flag-regenerating compacted move clears `carryFlag := false` and refreshes `zeroFlag`. -/
def execFlagSafeCompacted (x : List Bool) : WideWordALUState :=
  { acc := x, zeroFlag := isAllZero x, carryFlag := false }

/--
  **Lakatosian Counterexample Witness (`preserve_alu_flags = false`):**
  When `prevCarry = true`, naive elimination of `(x ⊕ y) ⊕ y` leaves `carryFlag = true`,
  diverging from true wideword execution (`carryFlag = false`) and corrupting subsequent `JC`/`JNC`!
-/
theorem sol_wg_flag_clobber_witness :
    execBitwiseXorPair [true] [false] true ≠ execNaiveNoOp [true] false true := by
  decide

/--
  **Theorem W1b (Flag-Safe Wideword Compaction Soundness):**
  For all equal-width widewords `x, y` and arbitrary incoming carry state `prevCarry`,
  `execBitwiseXorPair x y prevCarry = execFlagSafeCompacted x`.
-/
theorem sol_wg_wideword_flag_safe_compaction
    (x y : List Bool) (prevCarry : Bool) (h_len : y.length = x.length) :
    execBitwiseXorPair x y prevCarry = execFlagSafeCompacted x := by
  dsimp only [execBitwiseXorPair, execFlagSafeCompacted]
  rw [sol_wg_wideword_xor_cancel_peephole x y h_len]


/-! =========================================================================
    2. Parallel-Prefix Carry/Borrow Semigroup & Kogge-Stone Tree Equivalence
    ========================================================================= -/

/-- Generate-Propagate signal pair `(g, p)` for a wideword byte lane. -/
structure GPSignal where
  g : Bool
  p : Bool
  deriving Repr, DecidableEq

/--
  Associative (but non-commutative!) Carry-Lookahead operator:
  `(g_hi, p_hi) ∘ (g_lo, p_lo) = (g_hi ∨ (p_hi ∧ g_lo), p_hi ∧ p_lo)`.
-/
def gpCompose (hi lo : GPSignal) : GPSignal :=
  { g := hi.g || (hi.p && lo.g), p := hi.p && lo.p }

/-- Action of a `GPSignal` summary on an incoming carry bit `cIn`. -/
def evalGP (s : GPSignal) (cIn : Bool) : Bool :=
  s.g || (s.p && cIn)

/--
  **Theorem W2a (Carry-Lookahead Semigroup Associativity):**
  `gpCompose` is strictly associative across all lane signals.
-/
theorem sol_wg_prefix_carry_monoid_assoc (hi mid lo : GPSignal) :
    gpCompose hi (gpCompose mid lo) = gpCompose (gpCompose hi mid) lo := by
  cases hi with | mk gh ph =>
  cases mid with | mk gm pm =>
  cases lo with | mk gl pl =>
  cases gh <;> cases ph <;> cases gm <;> cases pm <;> cases gl <;> cases pl <;> rfl

/--
  **Lakatosian Counterexample Witness (Non-Commutativity of `gpCompose`):**
  Reversing high and low lanes (`gpCompose lo hi` instead of `gpCompose hi lo`) is UNSOUND!
-/
theorem sol_wg_prefix_carry_noncommutative_witness :
    gpCompose { g := true, p := false } { g := false, p := false } ≠
    gpCompose { g := false, p := false } { g := true, p := false } := by
  decide

/--
  **Theorem W2b (Carry-Action Homomorphism):**
  Evaluating a composed `(hi ∘ lo)` summary on `cIn` equals sequential propagation
  through `lo` followed by `hi`.
-/
theorem sol_wg_prefix_carry_homomorphism (hi lo : GPSignal) (cIn : Bool) :
    evalGP (gpCompose hi lo) cIn = evalGP hi (evalGP lo cIn) := by
  cases hi with | mk gh ph =>
  cases lo with | mk gl pl =>
  cases gh <;> cases ph <;> cases gl <;> cases pl <;> cases cIn <;> rfl

/-- Arbitrary-parenthesization binary reduction tree (`loSubtree` → `hiSubtree`). -/
inductive PrefixTree : Type where
  | leaf : GPSignal → PrefixTree
  | node : PrefixTree → PrefixTree → PrefixTree
  deriving Repr, DecidableEq

/-- Parallel logarithmic tree reduction using `gpCompose`. -/
def reduceTree : PrefixTree → GPSignal
  | .leaf s        => s
  | .node loT hiT  => gpCompose (reduceTree hiT) (reduceTree loT)

/-- Sequential LSB-to-MSB lane order (`lo` followed by `hi`). -/
def flattenTree : PrefixTree → List GPSignal
  | .leaf s        => [s]
  | .node loT hiT  => flattenTree loT ++ flattenTree hiT

/-- Sequential `O(L)` ripple carry evaluation matching `PrefixCarry.resolve_prefix_carries`. -/
def evalRipple : List GPSignal → Bool → Bool
  | [],      cIn => cIn
  | s :: ss, cIn => evalRipple ss (evalGP s cIn)

theorem evalRipple_append (xs ys : List GPSignal) (cIn : Bool) :
    evalRipple (xs ++ ys) cIn = evalRipple ys (evalRipple xs cIn) := by
  induction xs generalizing cIn with
  | nil => rfl
  | cons x rest ih =>
      simp only [List.cons_append, evalRipple]
      exact ih (evalGP x cIn)

/--
  **Theorem W2c (Parallel Prefix Tree vs. Sequential Ripple Equivalence):**
  Every binary reduction tree (`balanced`, `kogge_stone`, `brent_kung`) produces
  the exact same resolved carry-out as sequential `O(L)` ripple propagation!
-/
theorem sol_wg_prefix_tree_eq_ripple (t : PrefixTree) (cIn : Bool) :
    evalGP (reduceTree t) cIn = evalRipple (flattenTree t) cIn := by
  induction t generalizing cIn with
  | leaf s =>
      rfl
  | node loT hiT ihLo ihHi =>
      simp only [reduceTree, flattenTree]
      rw [sol_wg_prefix_carry_homomorphism, evalRipple_append, ihLo, ihHi]


/-! =========================================================================
    3. Phase 3 ΔL Genesis: PDM Quadrature Carrier Orthogonality & Collision Barrier
    ========================================================================= -/

/--
  Phase 3 ΔL Object: Discrete Quadrature Spectrum over orthogonal carrier modes `m : Nat`
  (where each `(period, quadrature)` pair in `PDMByteSlice` maps to a mode index `m`).
  `spectrum m` records the net superposed carrier amplitude on mode `m`.
-/
def PDMSpectrum := Nat → Int

/-- Contribution of a single bit channel `b` with amplitude `amp` placed on carrier `targetMode`. -/
def channelContribution (bitVal : Bool) (targetMode : Nat) (amp : Int) (m : Nat) : Int :=
  if m == targetMode then (if bitVal then amp else 0) else 0

/-- Superposes channels `0, 1, ..., numCh - 1` onto the waveguide carrier spectrum. -/
def modulatePDM (schedule : Nat → Nat) (bits : Nat → Bool) (amp : Int) : Nat → Nat → Int
  | 0,     _ => 0
  | k + 1, m => modulatePDM schedule bits amp k m + channelContribution (bits k) (schedule k) amp m

/-- Single-bit excitation word (`true` at `idx`, `false` elsewhere). -/
def singleBitWord (idx : Nat) (q : Nat) : Bool :=
  q == idx

theorem modulatePDM_zero_off_support
    (schedule : Nat → Nat) (amp : Int) (idx : Nat) :
    ∀ (k : Nat), idx ≥ k → ∀ m : Nat, modulatePDM schedule (singleBitWord idx) amp k m = 0
  | 0, _, _ => rfl
  | k + 1, h_ge, m => by
      have h_gt : idx > k := Nat.lt_of_lt_of_le (Nat.lt_succ_self k) h_ge
      have h_neq : (k == idx) = false := beq_false_of_ne (Nat.ne_of_lt h_gt)
      simp only [modulatePDM, singleBitWord, channelContribution, h_neq]
      have h_prev := modulatePDM_zero_off_support schedule amp idx k (Nat.le_of_lt h_gt) m
      rw [h_prev]
      cases (m == schedule k) <;> rfl

theorem modulatePDM_singleBit_exact
    (schedule : Nat → Nat) (amp : Int) (idx : Nat) :
    ∀ (n : Nat), idx < n → ∀ m : Nat,
      modulatePDM schedule (singleBitWord idx) amp n m =
      (if m == schedule idx then amp else 0)
  | 0, h_lt, _ => absurd h_lt (Nat.not_lt_zero idx)
  | k + 1, h_lt, m => by
      by_cases h_eq : idx = k
      · subst h_eq
        simp only [modulatePDM]
        rw [modulatePDM_zero_off_support schedule amp idx idx (Nat.le_refl idx) m]
        have h_self : (singleBitWord idx idx) = true := by
          simp [singleBitWord]
        simp only [channelContribution, h_self, Int.zero_add]
        cases (m == schedule idx) <;> rfl
      · have h_lt_k : idx < k := Nat.lt_of_le_of_ne (Nat.le_of_lt_succ h_lt) h_eq
        simp only [modulatePDM]
        rw [modulatePDM_singleBit_exact schedule amp idx k h_lt_k m]
        have h_neq : (k == idx) = false := beq_false_of_ne (Ne.symm h_eq)
        simp only [singleBitWord, channelContribution, h_neq]
        cases (m == schedule k) <;> simp

/--
  **Theorem W3a (Phase 3 ΔL PDM Carrier-Collision Obstruction Barrier):**
  If two distinct bit channels `i ≠ j` (`i < n`, `j < n`) share the same carrier
  `(period, quadrature)` mode (`schedule i = schedule j`), then `singleBitWord i`
  and `singleBitWord j` emit **identically equal** waveguide spectra across ALL modes `m`,
  making error-free demodulation mathematically impossible for ANY decoder `demod`!
-/
theorem sol_wg_pdm_carrier_collision_barrier
    (schedule : Nat → Nat) (amp : Int) (n i j : Nat)
    (hi : i < n) (hj : j < n) (h_distinct : i ≠ j)
    (h_collide : schedule i = schedule j)
    (demod : (Nat → Int) → (Nat → Bool)) :
    ¬ (∀ (bits : Nat → Bool) (q : Nat), q < n → demod (modulatePDM schedule bits amp n) q = bits q) := by
  intro h_perfect
  have h_spec_eq : modulatePDM schedule (singleBitWord i) amp n = modulatePDM schedule (singleBitWord j) amp n := by
    funext m
    rw [modulatePDM_singleBit_exact schedule amp i n hi m]
    rw [modulatePDM_singleBit_exact schedule amp j n hj m]
    rw [h_collide]
  have h1 := h_perfect (singleBitWord i) i hi
  have h2 := h_perfect (singleBitWord j) i hi
  rw [h_spec_eq] at h1
  rw [h1] at h2
  have h_true : singleBitWord i i = true := by simp [singleBitWord]
  have h_false : singleBitWord j i = false := by
    simp only [singleBitWord]
    exact beq_false_of_ne h_distinct
  rw [h_true, h_false] at h2
  cases h2

/--
  **Theorem W3b (Kronecker-Orthogonal PDM Analytic Demodulation Exactness):**
  When `schedule` is injective on `0..n-1` (`∀ a < n, ∀ b < n, schedule a = schedule b → a = b`),
  projecting `modulatePDM schedule bits amp n` onto carrier `schedule q` (`q < n`) yields
  `if bits q then amp else 0` in `O(1)`—recovering `bits q` directly whenever `0 < amp`!
-/
theorem modulatePDM_orthogonal_proj
    (schedule : Nat → Nat) (bits : Nat → Bool) (amp : Int) :
    ∀ (k q : Nat),
      (∀ a b : Nat, a < k → b < k → schedule a = schedule b → a = b) →
      (∀ a : Nat, a < k → schedule a ≠ schedule q → (schedule q == schedule a) = false) →
      q < k →
      modulatePDM schedule bits amp k (schedule q) = (if bits q then amp else 0)
  | 0, q, _, _, h_lt => absurd h_lt (Nat.not_lt_zero q)
  | k + 1, q, h_inj, h_beq, h_lt => by
      by_cases h_eq : q = k
      · subst h_eq
        simp only [modulatePDM]
        -- All earlier `a < q` have `schedule a ≠ schedule q` by injectivity!
        have h_zero_prefix : ∀ (r : Nat), r ≤ q → modulatePDM schedule bits amp r (schedule q) = 0 := by
          intro r hr
          induction r with
          | zero => rfl
          | succ r0 ih =>
              have hr0_lt_q : r0 < q := Nat.lt_of_lt_of_le (Nat.lt_succ_self r0) hr
              have hr0_lt_succ : r0 < q + 1 := Nat.lt_succ_of_lt hr0_lt_q
              have h_ne_sched : schedule r0 ≠ schedule q := by
                intro h_same
                have h_idx_eq := h_inj r0 q hr0_lt_succ (Nat.lt_succ_self q) h_same
                exact Nat.ne_of_lt hr0_lt_q h_idx_eq
              have h_bf := h_beq r0 hr0_lt_succ h_ne_sched
              simp only [modulatePDM, channelContribution, h_bf]
              rw [ih (Nat.le_of_lt hr0_lt_q)]
              rfl
        rw [h_zero_prefix q (Nat.le_refl q)]
        have h_self : (schedule q == schedule q) = true := by simp
        simp only [channelContribution, h_self, Int.zero_add, ite_true]
      · have h_q_lt_k : q < k := Nat.lt_of_le_of_ne (Nat.le_of_lt_succ h_lt) h_eq
        simp only [modulatePDM]
        have h_inj_k : ∀ a b : Nat, a < k → b < k → schedule a = schedule b → a = b :=
          fun a b ha hb => h_inj a b (Nat.lt_succ_of_lt ha) (Nat.lt_succ_of_lt hb)
        have h_beq_k : ∀ a : Nat, a < k → schedule a ≠ schedule q → (schedule q == schedule a) = false :=
          fun a ha => h_beq a (Nat.lt_succ_of_lt ha)
        rw [modulatePDM_orthogonal_proj schedule bits amp k q h_inj_k h_beq_k h_q_lt_k]
        have h_ne_kq : schedule k ≠ schedule q := by
          intro h_same
          have h_k_eq_q := h_inj k q (Nat.lt_succ_self k) h_lt h_same
          exact h_eq h_k_eq_q.symm
        have h_bf := h_beq k (Nat.lt_succ_self k) h_ne_kq
        simp only [channelContribution, h_bf, Bool.false_eq_true, ite_false, Int.add_zero]

theorem sol_wg_pdm_orthogonal_demod_exact
    (schedule : Nat → Nat) (bits : Nat → Bool) (amp : Int) (n q : Nat)
    (h_amp : 0 < amp)
    (h_inj : ∀ a b : Nat, a < n → b < n → schedule a = schedule b → a = b)
    (h_lt  : q < n) :
    decide (0 < modulatePDM schedule bits amp n (schedule q)) = bits q := by
  have h_beq : ∀ a : Nat, a < n → schedule a ≠ schedule q → (schedule q == schedule a) = false := by
    intro a _ h_ne
    exact beq_false_of_ne (Ne.symm h_ne)
  rw [modulatePDM_orthogonal_proj schedule bits amp n q h_inj h_beq h_lt]
  cases bits q
  · simp
  · simp [h_amp]

end AMB.SOL.Waveguide
