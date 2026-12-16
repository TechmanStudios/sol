/-
  AMB/MultiLaneWideWord.lean
  Level 12 (32-Bit, 4-Lane) & Level 13 (64-Bit, 8-Lane 2-Cluster) Multi-Lane Omega (ω) CSM Scaling:
  Machine-checked Lean 4.36.0 formalization of:
    1. Explicit 4-Lane (Depth-2) & 8-Lane (Depth-3, 2-Cluster Spine) Kogge-Stone Prefix Scans
       (`sol_omega_kogge_stone_4lane_exact`, `sol_omega_kogge_stone_8lane_exact`).
    2. Radix-B Speculative Dual-Rail Carry-Select WideWord Addition
       (`single_lane_carry_select_add_exact`, `sol_omega_carry_select_wideword_add_exact`).
    3. Radix-B Speculative Borrow-Select WideWord Subtraction
       (`single_lane_borrow_select_sub_exact`, `sol_omega_borrow_select_wideword_sub_exact`).
    4. Lakatosian Multi-Lane Counterexample Witnesses:
       - `sol_omega_naive_any_generate_carry_bug_witness` (refuting `any(generate)` without `propagate` gating),
       - `sol_omega_split_cluster_spine_cut_witness` (refuting dropped `Bridge_3_4` / `Spine_0` carry on 64-bit words).
    5. Multi-Lane Hierarchical Fabric Parabolic PML Lyapunov Contraction
       (`sol_omega_multilane_fabric_pml_lyapunov`).
  Zero `sorry`s, zero custom axioms.
-/

import AMB.WaveguidePhysics
import AMB.OmegaWaveguide

namespace AMB.SOL.MultiLane

open AMB.SOL.Waveguide
open AMB.SOL.OmegaWaveguide

/-! =========================================================================
    1. Explicit 4-Lane (32-Bit, Depth-2) & 8-Lane (64-Bit, Depth-3) Kogge-Stone
    ========================================================================= -/

/-- Sequential 4-lane (32-bit) ripple carries `(c0, c1, c2, c3, cOut)`. -/
def rippleCarries4 (s0 s1 s2 s3 : GPSignal) (cIn : Bool) :
    Bool × Bool × Bool × Bool × Bool :=
  let c0 := cIn
  let c1 := evalGP s0 c0
  let c2 := evalGP s1 c1
  let c3 := evalGP s2 c2
  let cOut := evalGP s3 c3
  (c0, c1, c2, c3, cOut)

/-- Logarithmic 2-stage (4-lane, 32-bit Level 12) Kogge-Stone parallel prefix scan. -/
def koggeStone4 (s0 s1 s2 s3 : GPSignal) (cIn : Bool) :
    Bool × Bool × Bool × Bool × Bool :=
  -- Stage 1 (step = 1)
  let l1_0 := s0
  let l1_1 := gpCompose s1 s0
  let l1_2 := gpCompose s2 s1
  let l1_3 := gpCompose s3 s2
  -- Stage 2 (step = 2)
  let l2_0 := l1_0
  let l2_1 := l1_1
  let l2_2 := gpCompose l1_2 l1_0
  let l2_3 := gpCompose l1_3 l1_1
  (cIn, evalGP l2_0 cIn, evalGP l2_1 cIn, evalGP l2_2 cIn, evalGP l2_3 cIn)

/--
  **Theorem ML1a (Level 12 32-Bit 4-Lane Kogge-Stone Exactness):**
  2-stage Kogge-Stone parallel prefix scan produces 100% identical per-lane incoming
  carries and `carryOut` to sequential ripple propagation across all `(g, p, cIn)` states.
-/
theorem sol_omega_kogge_stone_4lane_exact
    (s0 s1 s2 s3 : GPSignal) (cIn : Bool) :
    koggeStone4 s0 s1 s2 s3 cIn = rippleCarries4 s0 s1 s2 s3 cIn := by
  simp only [koggeStone4, rippleCarries4, sol_wg_prefix_carry_homomorphism]

/-- Sequential 8-lane (64-bit) ripple carries `(c0..c7, cOut)`. -/
def rippleCarries8 (s0 s1 s2 s3 s4 s5 s6 s7 : GPSignal) (cIn : Bool) :
    List Bool × Bool :=
  let c0 := cIn
  let c1 := evalGP s0 c0
  let c2 := evalGP s1 c1
  let c3 := evalGP s2 c2
  let c4 := evalGP s3 c3
  let c5 := evalGP s4 c4
  let c6 := evalGP s5 c5
  let c7 := evalGP s6 c6
  let cOut := evalGP s7 c7
  ([c0, c1, c2, c3, c4, c5, c6, c7], cOut)

/--
  Logarithmic 3-stage (8-lane, 64-bit Level 13, 2-Cluster `Spine_0` / `Bridge_3_4`)
  Kogge-Stone parallel prefix scan.
-/
def koggeStone8 (s0 s1 s2 s3 s4 s5 s6 s7 : GPSignal) (cIn : Bool) :
    List Bool × Bool :=
  -- Stage 1 (step = 1, intra-cluster adjacent bridges)
  let l1_0 := s0
  let l1_1 := gpCompose s1 s0
  let l1_2 := gpCompose s2 s1
  let l1_3 := gpCompose s3 s2
  let l1_4 := gpCompose s4 s3
  let l1_5 := gpCompose s5 s4
  let l1_6 := gpCompose s6 s5
  let l1_7 := gpCompose s7 s6
  -- Stage 2 (step = 2)
  let l2_0 := l1_0
  let l2_1 := l1_1
  let l2_2 := gpCompose l1_2 l1_0
  let l2_3 := gpCompose l1_3 l1_1
  let l2_4 := gpCompose l1_4 l1_2
  let l2_5 := gpCompose l1_5 l1_3
  let l2_6 := gpCompose l1_6 l1_4
  let l2_7 := gpCompose l1_7 l1_5
  -- Stage 3 (step = 4, inter-cluster Spine_0 composition Cluster 0 -> Cluster 1)
  let l3_0 := l2_0
  let l3_1 := l2_1
  let l3_2 := l2_2
  let l3_3 := l2_3
  let l3_4 := gpCompose l2_4 l2_0
  let l3_5 := gpCompose l2_5 l2_1
  let l3_6 := gpCompose l2_6 l2_2
  let l3_7 := gpCompose l2_7 l2_3
  ([cIn,
    evalGP l3_0 cIn,
    evalGP l3_1 cIn,
    evalGP l3_2 cIn,
    evalGP l3_3 cIn,
    evalGP l3_4 cIn,
    evalGP l3_5 cIn,
    evalGP l3_6 cIn],
   evalGP l3_7 cIn)

/--
  **Theorem ML1b (Level 13 64-Bit 8-Lane 2-Cluster Kogge-Stone Exactness):**
  3-stage hierarchical Kogge-Stone parallel prefix scan across `Cluster 0 [0..3]` and
  `Cluster 1 [4..7]` produces 100% identical carry vectors and `carryOut` to sequential
  8-lane ripple propagation across all `2^17` `(g, p, cIn)` configurations.
-/
theorem sol_omega_kogge_stone_8lane_exact
    (s0 s1 s2 s3 s4 s5 s6 s7 : GPSignal) (cIn : Bool) :
    koggeStone8 s0 s1 s2 s3 s4 s5 s6 s7 cIn =
    rippleCarries8 s0 s1 s2 s3 s4 s5 s6 s7 cIn := by
  simp only [koggeStone8, rippleCarries8, sol_wg_prefix_carry_homomorphism]


/-! =========================================================================
    2. Radix-B Speculative Dual-Rail Carry-Select WideWord Addition
    ========================================================================= -/

def bitVal (b : Bool) : Nat :=
  if b then 1 else 0

/-- Little-endian positional value `∑_{i=0}^{L-1} d_i * B^i` (`B = 256` for 8-bit lanes). -/
def wordVal (B : Nat) : List Nat → Nat
  | []      => 0
  | d :: ds => d + B * wordVal B ds

/-- Predicate ensuring every lane byte is strictly bounded by lane radix `B`. -/
def BoundedLanes (B : Nat) : List Nat → Prop
  | []      => True
  | d :: ds => d < B ∧ BoundedLanes B ds

/-- Speculative lane sums for `c_in = 0` and `c_in = 1`. -/
def laneSumC0 (B a b : Nat) : Nat := (a + b) % B
def laneSumC1 (B a b : Nat) : Nat := (a + b + 1) % B

/-- Exact lane generate (`a + b ≥ B`) and propagate (`a + b = B - 1`) signals. -/
def laneAddGP (B a b : Nat) : GPSignal :=
  { g := decide (a + b ≥ B), p := decide (a + b = B - 1) }

/-- Carry-select lane multiplexer choosing between `c_in = 1` and `c_in = 0` speculative sums. -/
def selectLaneSum (B a b : Nat) (c : Bool) : Nat :=
  if c then laneSumC1 B a b else laneSumC0 B a b

theorem mod_one_wrap {x B : Nat} (hlo : B ≤ x) (hhi : x < 2 * B) :
    x % B = x - B := by
  have h_decomp : x = (x - B) + B := by omega
  have h_sub_lt : x - B < B := by omega
  conv => lhs; rw [h_decomp]
  rw [Nat.add_mod_right, Nat.mod_eq_of_lt h_sub_lt]

/--
  **Lemma ML2a (Single-Lane Speculative Carry-Select Addition Identity):**
  For any lane radix `B > 0`, bounded lane digits `a < B`, `b < B`, and incoming carry `c`,
  selecting `selectLaneSum B a b c` and propagating `evalGP (laneAddGP B a b) c` satisfies
  exact arithmetic conservation `selected + c_next * B = a + b + c`.
-/
theorem single_lane_carry_select_add_exact
    (B a b : Nat) (c : Bool)
    (_hB : 0 < B) (ha : a < B) (hb : b < B) :
    selectLaneSum B a b c + bitVal (evalGP (laneAddGP B a b) c) * B =
    a + b + bitVal c := by
  cases c with
  | false =>
      dsimp only [selectLaneSum, laneSumC0, evalGP, laneAddGP, bitVal]
      by_cases hge : a + b ≥ B
      · have h_dec : decide (a + b ≥ B) = true := decide_eq_true hge
        have h_hi : a + b < 2 * B := by omega
        rw [h_dec, mod_one_wrap hge h_hi]
        simp
        omega
      · have h_dec : decide (a + b ≥ B) = false := decide_eq_false hge
        have h_lt : a + b < B := by omega
        rw [h_dec, Nat.mod_eq_of_lt h_lt]
        simp
  | true =>
      dsimp only [selectLaneSum, laneSumC1, evalGP, laneAddGP, bitVal]
      by_cases hge : a + b ≥ B
      · have h_dec : decide (a + b ≥ B) = true := decide_eq_true hge
        have h_lo1 : B ≤ a + b + 1 := by omega
        have h_hi1 : a + b + 1 < 2 * B := by omega
        rw [h_dec, mod_one_wrap h_lo1 h_hi1]
        simp
        omega
      · have h_dec_g : decide (a + b ≥ B) = false := decide_eq_false hge
        by_cases heq : a + b = B - 1
        · have h_dec_p : decide (a + b = B - 1) = true := decide_eq_true heq
          have h_sumB : a + b + 1 = B := by omega
          rw [h_dec_g, h_dec_p, h_sumB, Nat.mod_self]
          simp
          omega
        · have h_dec_p : decide (a + b = B - 1) = false := decide_eq_false heq
          have h_lt1 : a + b + 1 < B := by omega
          rw [h_dec_g, h_dec_p, Nat.mod_eq_of_lt h_lt1]
          simp

/-- Multi-lane carry-select wideword addition driven by prefix-resolved lane carries. -/
def carrySelectWideAdd (B : Nat) : List Nat → List Nat → Bool → List Nat × Bool
  | [],      [],      c => ([], c)
  | a :: as, b :: bs, c =>
      let s0 := selectLaneSum B a b c
      let cNext := evalGP (laneAddGP B a b) c
      let (rest, cOut) := carrySelectWideAdd B as bs cNext
      (s0 :: rest, cOut)
  | _,       _,       c => ([], c)

/--
  **Theorem ML2b (Multi-Lane Carry-Select WideWord Addition Soundness):**
  Across any number `L` of radix-`B` waveguide lanes (`16`-bit `L=2`, `32`-bit `L=4`,
  `64`-bit `L=8`, etc.), parallel speculative dual-rail lane sums selected by Kogge-Stone /
  prefix-resolved carries assemble to the exact multi-precision integer sum and carry-out!
-/
theorem sol_omega_carry_select_wideword_add_exact
    (B : Nat) (hB : 0 < B) :
    ∀ (as bs : List Nat) (cIn : Bool),
      as.length = bs.length →
      BoundedLanes B as →
      BoundedLanes B bs →
      let (sumLanes, cOut) := carrySelectWideAdd B as bs cIn
      wordVal B sumLanes + bitVal cOut * (B ^ as.length) =
      wordVal B as + wordVal B bs + bitVal cIn
  | [], [], cIn, _, _, _ => by
      simp [carrySelectWideAdd, wordVal, Nat.pow_zero]
  | _ :: _, [], _, hlen, _, _ => by simp at hlen
  | [], _ :: _, _, hlen, _, _ => by simp at hlen
  | a :: as, b :: bs, cIn, hlen, ⟨ha, hAs⟩, ⟨hb, hBs⟩ => by
      simp only [List.length_cons, Nat.add_right_cancel_iff] at hlen
      dsimp only [carrySelectWideAdd]
      let cNext := evalGP (laneAddGP B a b) cIn
      have ih := sol_omega_carry_select_wideword_add_exact B hB as bs cNext hlen hAs hBs
      rcases h_rec : carrySelectWideAdd B as bs cNext with ⟨rest, cOut⟩
      rw [h_rec] at ih
      dsimp only at ih ⊢
      have h_lane :
          selectLaneSum B a b cIn + bitVal cNext * B = a + b + bitVal cIn :=
        single_lane_carry_select_add_exact B a b cIn hB ha hb
      simp only [wordVal, List.length_cons, Nat.pow_succ]
      have h_pow_comm : bitVal cOut * (B ^ as.length * B) = B * (bitVal cOut * B ^ as.length) := by
        rw [← Nat.mul_assoc, Nat.mul_comm (bitVal cOut * B ^ as.length) B]
      have h_lhs :
          selectLaneSum B a b cIn + B * wordVal B rest + bitVal cOut * (B ^ as.length * B) =
          selectLaneSum B a b cIn + B * (wordVal B rest + bitVal cOut * B ^ as.length) := by
        rw [h_pow_comm, Nat.mul_add]
        omega
      rw [h_lhs, ih]
      have h_expand :
          B * (wordVal B as + wordVal B bs + bitVal cNext) =
          B * wordVal B as + B * wordVal B bs + bitVal cNext * B := by
        rw [Nat.mul_add, Nat.mul_add, Nat.mul_comm B (bitVal cNext)]
      rw [h_expand]
      omega


/-! =========================================================================
    3. Radix-B Speculative Borrow-Select WideWord Subtraction
    ========================================================================= -/

def laneDiffB0 (B a b : Nat) : Nat := (a + B - b) % B
def laneDiffB1 (B a b : Nat) : Nat := (a + B - b - 1) % B

/-- Exact lane borrow-generate (`a < b`) and borrow-propagate (`a = b`) signals. -/
def laneSubGP (a b : Nat) : GPSignal :=
  { g := decide (a < b), p := decide (a = b) }

def selectLaneDiff (B a b : Nat) (bIn : Bool) : Nat :=
  if bIn then laneDiffB1 B a b else laneDiffB0 B a b

/--
  **Lemma ML3a (Single-Lane Speculative Borrow-Select Subtraction Identity):**
  For `B > 0`, `a < B`, `b < B`, and incoming borrow `bIn`,
  `selectLaneDiff B a b bIn + b + bIn = a + b_next * B`.
-/
theorem single_lane_borrow_select_sub_exact
    (B a b : Nat) (bIn : Bool)
    (_hB : 0 < B) (ha : a < B) (hb : b < B) :
    selectLaneDiff B a b bIn + b + bitVal bIn =
    a + bitVal (evalGP (laneSubGP a b) bIn) * B := by
  cases bIn with
  | false =>
      dsimp only [selectLaneDiff, laneDiffB0, evalGP, laneSubGP, bitVal]
      by_cases hlt : a < b
      · have h_dec : decide (a < b) = true := decide_eq_true hlt
        have h_mod_lt : a + B - b < B := by omega
        rw [h_dec, Nat.mod_eq_of_lt h_mod_lt]
        simp
        omega
      · have h_dec : decide (a < b) = false := decide_eq_false hlt
        have h_lo : B ≤ a + B - b := by omega
        have h_hi : a + B - b < 2 * B := by omega
        rw [h_dec, mod_one_wrap h_lo h_hi]
        simp
        omega
  | true =>
      dsimp only [selectLaneDiff, laneDiffB1, evalGP, laneSubGP, bitVal]
      by_cases hlt : a < b
      · have h_dec : decide (a < b) = true := decide_eq_true hlt
        have h_mod_lt : a + B - b - 1 < B := by omega
        rw [h_dec, Nat.mod_eq_of_lt h_mod_lt]
        simp
        omega
      · have h_dec_g : decide (a < b) = false := decide_eq_false hlt
        by_cases heq : a = b
        · have h_dec_p : decide (a = b) = true := decide_eq_true heq
          have h_val : a + B - b - 1 = B - 1 := by omega
          have h_lt : B - 1 < B := by omega
          rw [h_dec_g, h_dec_p, h_val, Nat.mod_eq_of_lt h_lt]
          simp
          omega
        · have h_dec_p : decide (a = b) = false := decide_eq_false heq
          have h_lo : B ≤ a + B - b - 1 := by omega
          have h_hi : a + B - b - 1 < 2 * B := by omega
          rw [h_dec_g, h_dec_p, mod_one_wrap h_lo h_hi]
          simp
          omega

def borrowSelectWideSub (B : Nat) : List Nat → List Nat → Bool → List Nat × Bool
  | [],      [],      bIn => ([], bIn)
  | a :: as, b :: bs, bIn =>
      let d0 := selectLaneDiff B a b bIn
      let bNext := evalGP (laneSubGP a b) bIn
      let (rest, bOut) := borrowSelectWideSub B as bs bNext
      (d0 :: rest, bOut)
  | _,       _,       bIn => ([], bIn)

/--
  **Theorem ML3b (Multi-Lane Borrow-Select WideWord Subtraction Soundness):**
  Composing per-lane borrow `(g_sub, p_sub)` signals via the Kogge-Stone / prefix semigroup
  and selecting speculative differences yields exact multi-precision subtraction & borrow-out!
-/
theorem sol_omega_borrow_select_wideword_sub_exact
    (B : Nat) (hB : 0 < B) :
    ∀ (as bs : List Nat) (bIn : Bool),
      as.length = bs.length →
      BoundedLanes B as →
      BoundedLanes B bs →
      let (diffLanes, bOut) := borrowSelectWideSub B as bs bIn
      wordVal B diffLanes + wordVal B bs + bitVal bIn =
      wordVal B as + bitVal bOut * (B ^ as.length)
  | [], [], bIn, _, _, _ => by
      simp [borrowSelectWideSub, wordVal, Nat.pow_zero]
  | _ :: _, [], _, hlen, _, _ => by simp at hlen
  | [], _ :: _, _, hlen, _, _ => by simp at hlen
  | a :: as, b :: bs, bIn, hlen, ⟨ha, hAs⟩, ⟨hb, hBs⟩ => by
      simp only [List.length_cons, Nat.add_right_cancel_iff] at hlen
      dsimp only [borrowSelectWideSub]
      let bNext := evalGP (laneSubGP a b) bIn
      have ih := sol_omega_borrow_select_wideword_sub_exact B hB as bs bNext hlen hAs hBs
      rcases h_rec : borrowSelectWideSub B as bs bNext with ⟨rest, bOut⟩
      rw [h_rec] at ih
      dsimp only at ih ⊢
      have h_lane :
          selectLaneDiff B a b bIn + b + bitVal bIn = a + bitVal bNext * B :=
        single_lane_borrow_select_sub_exact B a b bIn hB ha hb
      simp only [wordVal, List.length_cons, Nat.pow_succ]
      have h_pow_comm : bitVal bOut * (B ^ as.length * B) = B * (bitVal bOut * B ^ as.length) := by
        rw [← Nat.mul_assoc, Nat.mul_comm (bitVal bOut * B ^ as.length) B]
      have h_lhs :
          (selectLaneDiff B a b bIn + B * wordVal B rest) + (b + B * wordVal B bs) + bitVal bIn =
          (selectLaneDiff B a b bIn + b + bitVal bIn) + B * (wordVal B rest + wordVal B bs) := by
        rw [Nat.mul_add B (wordVal B rest) (wordVal B bs)]
        omega
      rw [h_lhs, h_lane]
      have h_mid :
          (a + bitVal bNext * B) + B * (wordVal B rest + wordVal B bs) =
          a + B * (wordVal B rest + wordVal B bs + bitVal bNext) := by
        rw [Nat.mul_add B (wordVal B rest + wordVal B bs) (bitVal bNext)]
        rw [Nat.mul_comm B (bitVal bNext)]
        omega
      rw [h_mid, ih, Nat.mul_add, h_pow_comm, ← Nat.add_assoc]


/-! =========================================================================
    4. Lakatosian Multi-Lane Counterexample Witnesses
    ========================================================================= -/

/-- Buggy group-generate operator `g_hi || g_lo` (`any(generate)` without `p_hi` gating). -/
def gpComposeNaiveAny (hi lo : GPSignal) : GPSignal :=
  { g := hi.g || lo.g, p := hi.p && lo.p }

def evalNaiveAny4LaneAdd256 (a0 a1 a2 a3 b0 b1 b2 b3 : Nat) : Nat :=
  let s0 := laneAddGP 256 a0 b0
  let s1 := laneAddGP 256 a1 b1
  let s2 := laneAddGP 256 a2 b2
  let l1_0 := s0
  let l1_1 := gpComposeNaiveAny s1 s0
  let l1_2 := gpComposeNaiveAny s2 s1
  let l2_2 := gpComposeNaiveAny l1_2 l1_0
  let c0 := false
  let c1 := evalGP l1_0 false
  let c2 := evalGP l1_1 false
  let c3 := evalGP l2_2 false
  wordVal 256
    [selectLaneSum 256 a0 b0 c0,
     selectLaneSum 256 a1 b1 c1,
     selectLaneSum 256 a2 b2 c2,
     selectLaneSum 256 a3 b3 c3]

/--
  **Lakatosian Counterexample Witness ML4a (Phantom Carry from Naive `any(generate)`):**
  On 32-bit `0x000000FF + 0x00000001` (`[255, 0, 0, 0] + [1, 0, 0, 0]`), Lane 0 generates
  (`g_0 = true`) while Lane 1 blocks (`g_1 = false, p_1 = false`). Summarizing group generate
  via `any(generate)` sets `l1_1.g = true`, injecting a phantom carry into Lane 2 and
  producing `0x00010100` (`65792`) instead of `0x00000100` (`256`)!
-/
theorem sol_omega_naive_any_generate_carry_bug_witness :
    evalNaiveAny4LaneAdd256 255 0 0 0 1 0 0 0 ≠ 256 := by
  decide

/-- 64-bit 2-cluster addition when `Spine_0` / `Bridge_3_4` drops inter-cluster carry `c4 := false`. -/
def evalCutSpine8LaneAdd256 (lo4 hi4 bLo4 bHi4 : List Nat) : Nat :=
  let (resLo, _droppedClusterCarry) := carrySelectWideAdd 256 lo4 bLo4 false
  let (resHi, _) := carrySelectWideAdd 256 hi4 bHi4 false
  wordVal 256 (resLo ++ resHi)

/--
  **Lakatosian Counterexample Witness ML4b (64-Bit Split-Cluster `Spine_0` Carry Cut):**
  Omitting inter-cluster `Spine_0` / `Bridge_3_4` carry composition between `Cluster 0 [0..3]`
  and `Cluster 1 [4..7]` corrupts `0x00000000_FFFFFFFF + 1` into `0` instead of `2^32`!
-/
theorem sol_omega_split_cluster_spine_cut_witness :
    evalCutSpine8LaneAdd256 [255, 255, 255, 255] [0, 0, 0, 0] [1, 0, 0, 0] [0, 0, 0, 0] ≠
    wordVal 256 [0, 0, 0, 0, 1, 0, 0, 0] := by
  decide


/-! =========================================================================
    5. Multi-Lane Hierarchical Fabric Parabolic PML Lyapunov Contraction
    ========================================================================= -/

/-- Per-lane bus state `(mass, v, gamma)` for an `L`-lane waveguide fabric under scale `S`. -/
structure MultiLanePMLSpec where
  mass  : Int
  vel   : Int
  gamma : Int

def ValidMultiLanePML (S : Int) : List MultiLanePMLSpec → Prop
  | []        => True
  | sp :: sps => (0 ≤ sp.mass ∧ 0 ≤ sp.gamma ∧ sp.gamma ≤ S) ∧ ValidMultiLanePML S sps

def fabricEnergyBefore2x (S : Int) : List MultiLanePMLSpec → Int
  | []        => 0
  | sp :: sps => pmlKineticEnergy2x sp.mass (S * sp.vel) + fabricEnergyBefore2x S sps

def fabricEnergyAfter2x (S : Int) : List MultiLanePMLSpec → Int
  | []        => 0
  | sp :: sps => pmlKineticEnergy2x sp.mass ((S - sp.gamma) * sp.vel) + fabricEnergyAfter2x S sps

def fabricAbsorbedEnergy2x (S : Int) : List MultiLanePMLSpec → Int
  | []        => 0
  | sp :: sps => pmlAbsorbedEnergy2x sp.mass sp.vel S sp.gamma + fabricAbsorbedEnergy2x S sps

/--
  **Theorem ML5 (Multi-Lane Hierarchical Fabric PML Lyapunov Contraction):**
  For any `L`-lane waveguide bus fabric (`L = 4` for 32-bit Level 12, `L = 8` for 64-bit
  Level 13, or arbitrary `L`) where every lane's parabolic PML satisfies `0 ≤ gamma_l ≤ S`
  and `0 ≤ mass_l`, total multi-lane bus kinetic energy contracts monotonically and total
  absorbed boundary energy is strictly non-negative!
-/
theorem sol_omega_multilane_fabric_pml_lyapunov
    (S : Int) :
    ∀ (lanes : List MultiLanePMLSpec),
      ValidMultiLanePML S lanes →
      fabricEnergyAfter2x S lanes ≤ fabricEnergyBefore2x S lanes ∧
      0 ≤ fabricAbsorbedEnergy2x S lanes
  | [], _ => by
      simp [fabricEnergyAfter2x, fabricEnergyBefore2x, fabricAbsorbedEnergy2x]
  | sp :: sps, ⟨⟨hm, hgLo, hgHi⟩, hRest⟩ => by
      have ⟨hE1, hAbs1⟩ := sol_omega_pml_lyapunov_contraction sp.mass sp.vel S sp.gamma hm hgLo hgHi
      have ⟨hERest, hAbsRest⟩ := sol_omega_multilane_fabric_pml_lyapunov S sps hRest
      dsimp only [fabricEnergyAfter2x, fabricEnergyBefore2x, fabricAbsorbedEnergy2x]
      constructor <;> omega

end AMB.SOL.MultiLane
