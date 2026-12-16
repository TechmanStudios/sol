/-
  AMB/SimdHcam.lean
  Level 13 (8-Bank H-CAM Associative Recall) & Level 14 (Partitioned SWAR Vector SIMD
  & Geodesic Reduction Trees) on the 64-Bit 8-Lane Omega (ω) CSM Manifold:
  Machine-checked Lean 4.36.0 formalization of:
    1. Partitioned SWAR Sub-Word Carry-Blocking on Unmodified `koggeStone8`
       (`sol_omega_simd_uint8x8_kogge_stone_isolated`,
        `sol_omega_simd_uint16x4_kogge_stone_partitioned`,
        `sol_omega_simd_uint16x4_element_add_mod_exact`,
        `sol_omega_simd_uint32x2_splits_into_dual_ks4`,
        `sol_omega_unmasked_simd_carry_bleed_witness`).
    2. Logarithmic Geodesic Vector Reduction Tree Equivalence & Subtraction Barrier
       (`geodesic_monoid_tree_eq_foldl`,
        `sol_omega_geodesic_vreduce_sum_tree_eq_fold`,
        `sol_omega_geodesic_vreduce_or_tree_eq_fold`,
        `sol_omega_geodesic_vreduce_xor_tree_eq_fold`,
        `sol_omega_geodesic_vreduce_sub_unsound_witness`).
    3. 8-Bank H-CAM Unique-Tag Associative Wave Recall, 3-Stage Binary Merge Tree,
       and Duplicate-Tag Superposition Collision Barrier
       (`sol_omega_hcam_unique_tag_bank_recall_exact`,
        `sol_omega_hcam_8bank_reduction_tree_exact`,
        `sol_omega_hcam_duplicate_tag_collision_witness`).
  Zero `sorry`s, zero custom axioms.
-/

import AMB.MultiLaneWideWord

namespace AMB.SOL.SimdHcam

open AMB.SOL.Waveguide
open AMB.SOL.MultiLane

/-! =========================================================================
    1. Partitioned SWAR Sub-Word Carry-Blocking on Unmodified `koggeStone8`
    ========================================================================= -/

/--
  Level-0 SWAR sub-word MSB carry-kill mask:
  Setting `killOut = true` on sub-word MSB lanes (`{0..7}` for `uint8x8`,
  `{1,3,5,7}` for `uint16x4`, `{3,7}` for `uint32x2`, `{}` for `uint64x1`)
  blocks carry/borrow bleed into the next SIMD element on unmodified `koggeStone8`.
-/
def maskSubwordGP (killOut : Bool) (s : GPSignal) : GPSignal :=
  if killOut then { g := false, p := false } else s

/--
  **Theorem SH1a (`uint8x8` Partitioned Kogge-Stone Complete Byte Isolation):**
  Masking all 8 byte-lane carry-outs on unmodified `koggeStone8` forces every lane's
  incoming carry and `carryOut` to `false`, isolating all 8 `uint8x8` vector lanes.
-/
theorem sol_omega_simd_uint8x8_kogge_stone_isolated
    (s0 s1 s2 s3 s4 s5 s6 s7 : GPSignal) :
    koggeStone8
      (maskSubwordGP true s0) (maskSubwordGP true s1)
      (maskSubwordGP true s2) (maskSubwordGP true s3)
      (maskSubwordGP true s4) (maskSubwordGP true s5)
      (maskSubwordGP true s6) (maskSubwordGP true s7) false =
    ([false, false, false, false, false, false, false, false], false) := by
  rfl

/--
  **Theorem SH1b (`uint16x4` Partitioned Kogge-Stone Halfword Isolation):**
  Masking MSB lanes `{1, 3, 5, 7}` on unmodified `koggeStone8` propagates internal
  low-to-high byte carries `(s0.g, s2.g, s4.g, s6.g)` inside each 16-bit element while
  forcing inter-element carries `(c0, c2, c4, c6, cOut)` strictly to `false`!
-/
theorem sol_omega_simd_uint16x4_kogge_stone_partitioned
    (s0 s1 s2 s3 s4 s5 s6 s7 : GPSignal) :
    koggeStone8
      s0 (maskSubwordGP true s1)
      s2 (maskSubwordGP true s3)
      s4 (maskSubwordGP true s5)
      s6 (maskSubwordGP true s7) false =
    ([false, s0.g, false, s2.g, false, s4.g, false, s6.g], false) := by
  rw [sol_omega_kogge_stone_8lane_exact]
  simp [rippleCarries8, maskSubwordGP, evalGP]

theorem selectLaneSum_lt (B a b : Nat) (c : Bool) (hB : 0 < B) :
    selectLaneSum B a b c < B := by
  cases c <;> dsimp only [selectLaneSum, laneSumC0, laneSumC1] <;> exact Nat.mod_lt _ hB

/--
  **Theorem SH1c (`uint16x4` Isolated 2-Byte Element Modular Addition Exactness):**
  Each 2-byte (`16`-bit) SIMD element `(aLo, aHi) + (bLo, bHi)` driven by partitioned
  carries `(cLo = false, cHi = (laneAddGP B aLo bLo).g)` equals exact modular sum
  `(wordVal B [aLo, aHi] + wordVal B [bLo, bHi]) % (B * B)`.
-/
theorem sol_omega_simd_uint16x4_element_add_mod_exact
    (B aLo aHi bLo bHi : Nat)
    (hB : 0 < B) (ha0 : aLo < B) (ha1 : aHi < B) (hb0 : bLo < B) (hb1 : bHi < B) :
    let sLo := selectLaneSum B aLo bLo false
    let sHi := selectLaneSum B aHi bHi (laneAddGP B aLo bLo).g
    wordVal B [sLo, sHi] = (wordVal B [aLo, aHi] + wordVal B [bLo, bHi]) % (B * B) := by
  have h_wide :=
    sol_omega_carry_select_wideword_add_exact B hB [aLo, aHi] [bLo, bHi] false rfl
      ⟨ha0, ⟨ha1, trivial⟩⟩ ⟨hb0, ⟨hb1, trivial⟩⟩
  have h_c1 : evalGP (laneAddGP B aLo bLo) false = (laneAddGP B aLo bLo).g := by
    simp [evalGP]
  dsimp only [carrySelectWideAdd, bitVal] at h_wide
  rw [h_c1] at h_wide
  let sLo := selectLaneSum B aLo bLo false
  let sHi := selectLaneSum B aHi bHi (laneAddGP B aLo bLo).g
  let cOut := evalGP (laneAddGP B aHi bHi) (laneAddGP B aLo bLo).g
  change wordVal B [sLo, sHi] + bitVal cOut * (B ^ 2) =
         wordVal B [aLo, aHi] + wordVal B [bLo, bHi] + 0 at h_wide
  have h_pow2 : B ^ 2 = B * B := by
    simp [Nat.pow_succ, Nat.pow_zero]
  rw [h_pow2, Nat.add_zero] at h_wide
  have hs0 : sLo < B := selectLaneSum_lt B aLo bLo false hB
  have hs1 : sHi < B := selectLaneSum_lt B aHi bHi (laneAddGP B aLo bLo).g hB
  have h_word_lt : wordVal B [sLo, sHi] < B * B := by
    simp only [wordVal, Nat.mul_zero, Nat.add_zero]
    have h_le1 : sHi ≤ B - 1 := by omega
    have h_mul_le : B * sHi ≤ B * (B - 1) := Nat.mul_le_mul_left B h_le1
    have h_split : B * (B - 1) + B = B * B := by
      have h_one : B - 1 + 1 = B := by omega
      calc
        B * (B - 1) + B = B * (B - 1) + B * 1 := by simp
        _ = B * (B - 1 + 1) := (Nat.mul_add B (B - 1) 1).symm
        _ = B * B := by rw [h_one]
    omega
  rw [← h_wide, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt h_word_lt]

/--
  **Theorem SH1d (`uint32x2` Partitioned Kogge-Stone Dual 4-Lane Split at `Spine_0`):**
  Masking `Bridge_3_4` (`Spine_0`, lane 3) and lane 7 splits unmodified `koggeStone8`
  into two completely independent 32-bit `koggeStone4` prefix scans!
-/
theorem sol_omega_simd_uint32x2_splits_into_dual_ks4
    (s0 s1 s2 s3 s4 s5 s6 s7 : GPSignal) :
    let (cs8, cOut8) :=
      koggeStone8 s0 s1 s2 (maskSubwordGP true s3) s4 s5 s6 (maskSubwordGP true s7) false
    let (l0, l1, l2, l3, _) := koggeStone4 s0 s1 s2 s3 false
    let (h0, h1, h2, h3, _) := koggeStone4 s4 s5 s6 s7 false
    cs8 = [l0, l1, l2, l3, h0, h1, h2, h3] ∧ cOut8 = false := by
  rw [sol_omega_kogge_stone_8lane_exact,
      sol_omega_kogge_stone_4lane_exact s0 s1 s2 s3 false,
      sol_omega_kogge_stone_4lane_exact s4 s5 s6 s7 false]
  simp [rippleCarries8, rippleCarries4, maskSubwordGP, evalGP]

/--
  **Lakatosian Counterexample Witness SH1e (Unmasked SWAR Sub-Word Carry Bleed):**
  On `uint16x4` `[0xFFFF, 0x0000, ...] + [0x0001, 0x0000, ...]`, omitting `killOut` at
  `Bridge_1_2` leaks Element 0's carry into Lane 2 (`c2 = true`), corrupting Element 1!
-/
theorem sol_omega_unmasked_simd_carry_bleed_witness :
    let gGen : GPSignal := laneAddGP 256 255 1
    let gProp : GPSignal := laneAddGP 256 255 0
    let gZero : GPSignal := laneAddGP 256 0 0
    (koggeStone8 gGen gProp gZero gZero gZero gZero gZero gZero false).1 ≠
    (koggeStone8 gGen (maskSubwordGP true gProp) gZero (maskSubwordGP true gZero)
                 gZero (maskSubwordGP true gZero) gZero (maskSubwordGP true gZero) false).1 := by
  decide


/-! =========================================================================
    2. Logarithmic Geodesic Vector Reduction Trees & Subtraction Barrier
    ========================================================================= -/

/-- Binary geodesic reduction tree matching `sol_geodesic_reduction.py`. -/
inductive GeodesicTree (α : Type) where
  | leaf  : α → GeodesicTree α
  | merge : GeodesicTree α → GeodesicTree α → GeodesicTree α
  deriving Repr, DecidableEq

def flattenGeodesic {α : Type} : GeodesicTree α → List α
  | .leaf x    => [x]
  | .merge l r => flattenGeodesic l ++ flattenGeodesic r

def evalGeodesic {α : Type} (op : α → α → α) : GeodesicTree α → α
  | .leaf x    => x
  | .merge l r => op (evalGeodesic op l) (evalGeodesic op r)

theorem foldl_monoid_shift {α : Type}
    (op : α → α → α) (e : α)
    (h_assoc : ∀ x y z : α, op (op x y) z = op x (op y z))
    (h_id_l  : ∀ x : α, op e x = x)
    (h_id_r  : ∀ x : α, op x e = x) :
    ∀ (xs : List α) (acc : α), xs.foldl op acc = op acc (xs.foldl op e)
  | [], acc => by
      simp [List.foldl, h_id_r]
  | x :: rest, acc => by
      simp only [List.foldl, h_id_l]
      rw [foldl_monoid_shift op e h_assoc h_id_l h_id_r rest (op acc x),
          foldl_monoid_shift op e h_assoc h_id_l h_id_r rest x,
          h_assoc]

theorem foldl_append_eq {α β : Type} (f : β → α → β) :
    ∀ (xs ys : List α) (init : β), (xs ++ ys).foldl f init = ys.foldl f (xs.foldl f init)
  | [], _ys, _init => rfl
  | x :: xs, ys, init => foldl_append_eq f xs ys (f init x)

/--
  **Theorem SH2a (General Geodesic Monoid Tree vs. Sequential Fold Equivalence):**
  For any monoid `(op, e)`, pairwise logarithmic geodesic tree reduction equals
  sequential left-to-right folding across all tree shapes and depths!
-/
theorem geodesic_monoid_tree_eq_foldl {α : Type}
    (op : α → α → α) (e : α)
    (h_assoc : ∀ x y z : α, op (op x y) z = op x (op y z))
    (h_id_l  : ∀ x : α, op e x = x)
    (h_id_r  : ∀ x : α, op x e = x) :
    ∀ (t : GeodesicTree α), evalGeodesic op t = (flattenGeodesic t).foldl op e
  | .leaf x => by
      simp [evalGeodesic, flattenGeodesic, List.foldl, h_id_l]
  | .merge l r => by
      simp only [evalGeodesic, flattenGeodesic]
      rw [foldl_append_eq,
          geodesic_monoid_tree_eq_foldl op e h_assoc h_id_l h_id_r l,
          geodesic_monoid_tree_eq_foldl op e h_assoc h_id_l h_id_r r,
          ← foldl_monoid_shift op e h_assoc h_id_l h_id_r (flattenGeodesic r)
              ((flattenGeodesic l).foldl op e)]

/--
  **Theorem SH2b (`VREDUCE_OR` & `VREDUCE_XOR` Geodesic Tree Soundness):**
  Bit-slice geodesic tree reductions for `OR` and `XOR` produce 100% identical outputs
  to sequential lane folding.
-/
theorem sol_omega_geodesic_vreduce_or_tree_eq_fold (t : GeodesicTree Bool) :
    evalGeodesic or t = (flattenGeodesic t).foldl or false :=
  geodesic_monoid_tree_eq_foldl or false
    (by intro x y z; cases x <;> cases y <;> cases z <;> rfl)
    (by intro x; cases x <;> rfl)
    (by intro x; cases x <;> rfl)
    t

theorem sol_omega_geodesic_vreduce_xor_tree_eq_fold (t : GeodesicTree Bool) :
    evalGeodesic xor t = (flattenGeodesic t).foldl xor false :=
  geodesic_monoid_tree_eq_foldl xor false
    (by intro x y z; cases x <;> cases y <;> cases z <;> rfl)
    (by intro x; cases x <;> rfl)
    (by intro x; cases x <;> rfl)
    t

/-- Modular `VREDUCE_SUM` tree evaluation matching `sol_geodesic_reduction.py:194`. -/
def evalGeodesicAddMod (M : Nat) : GeodesicTree Nat → Nat
  | .leaf x    => x % M
  | .merge l r => (evalGeodesicAddMod M l + evalGeodesicAddMod M r) % M

def foldAddMod (M : Nat) (xs : List Nat) : Nat :=
  xs.foldl (fun acc x => (acc + x) % M) 0

def evalTreeRawSum : GeodesicTree Nat → Nat
  | .leaf x    => x
  | .merge l r => evalTreeRawSum l + evalTreeRawSum r

def listRawSum : List Nat → Nat
  | []      => 0
  | x :: xs => x + listRawSum xs

theorem listRawSum_append : ∀ (xs ys : List Nat), listRawSum (xs ++ ys) = listRawSum xs + listRawSum ys
  | [], ys => by simp [listRawSum]
  | x :: xs, ys => by
      simp only [List.cons_append, listRawSum, listRawSum_append xs ys, Nat.add_assoc]

theorem evalTreeRawSum_eq_listRawSum :
    ∀ (t : GeodesicTree Nat), evalTreeRawSum t = listRawSum (flattenGeodesic t)
  | .leaf _ => by simp [evalTreeRawSum, flattenGeodesic, listRawSum]
  | .merge l r => by
      simp only [evalTreeRawSum, flattenGeodesic, listRawSum_append,
                 evalTreeRawSum_eq_listRawSum l, evalTreeRawSum_eq_listRawSum r]

theorem evalGeodesicAddMod_eq_raw_mod (M : Nat) :
    ∀ (t : GeodesicTree Nat), evalGeodesicAddMod M t = (evalTreeRawSum t) % M
  | .leaf _ => rfl
  | .merge l r => by
      dsimp only [evalGeodesicAddMod, evalTreeRawSum]
      rw [evalGeodesicAddMod_eq_raw_mod M l,
          evalGeodesicAddMod_eq_raw_mod M r,
          ← Nat.add_mod]

theorem foldAddMod_acc_eq_raw_mod (M : Nat) :
    ∀ (xs : List Nat) (acc : Nat),
      xs.foldl (fun a x => (a + x) % M) (acc % M) = (acc + listRawSum xs) % M
  | [], acc => by simp [List.foldl, listRawSum]
  | x :: rest, acc => by
      simp only [List.foldl, listRawSum]
      have h_step : (acc % M + x) % M = (acc + x) % M := by
        rw [Nat.mod_add_mod]
      rw [h_step, foldAddMod_acc_eq_raw_mod M rest (acc + x), Nat.add_assoc]

/--
  **Theorem SH2c (`VREDUCE_SUM` Modular Geodesic Tree Equivalence):**
  For any lane modulus `M` (`2^8, 2^16, 2^32, 2^64`) and any `GeodesicTree Nat` `t`,
  logarithmic pairwise modular tree summation equals sequential left-fold modular summation!
-/
theorem sol_omega_geodesic_vreduce_sum_tree_eq_fold (M : Nat) (t : GeodesicTree Nat) :
    evalGeodesicAddMod M t = foldAddMod M (flattenGeodesic t) := by
  rw [evalGeodesicAddMod_eq_raw_mod, evalTreeRawSum_eq_listRawSum]
  unfold foldAddMod
  have h0 : (0 : Nat) = 0 % M := (Nat.zero_mod M).symm
  conv => rhs; arg 2; rw [h0]
  rw [foldAddMod_acc_eq_raw_mod M (flattenGeodesic t) 0, Nat.zero_add]

def subMod256 (x y : Nat) : Nat := (x + 256 - (y % 256)) % 256

/--
  **Lakatosian Counterexample Witness SH2d (Non-Associative `VSUB` Geodesic Tree Divergence):**
  Pairwise binary tree reduction on modular subtraction `subMod256` over `[10, 3, 2, 1]`
  yields `((10 - 3) - (2 - 1)) = 6`, whereas sequential fold yields `(((10 - 3) - 2) - 1) = 4`!
-/
theorem sol_omega_geodesic_vreduce_sub_unsound_witness :
    let t : GeodesicTree Nat := .merge (.merge (.leaf 10) (.leaf 3)) (.merge (.leaf 2) (.leaf 1))
    evalGeodesic subMod256 t ≠ (flattenGeodesic t).foldl subMod256 20 := by
  decide


/-! =========================================================================
    3. 8-Bank H-CAM Associative Recall & Multi-Hit Superposition Barrier
    ========================================================================= -/

/--
  Associative H-CAM bank wave superposition on `P_Bus{bankIdx}` across stored
  entries `List (addrTag × bankByteVector)`. All entries matching `queryTag`
  open their `Gate_Recall` simultaneously, summing onto the bank response bus.
-/
def hcamBankWaveRecall (queryTag : Nat) : List (Nat × Nat) → Nat
  | [] => 0
  | (tag, bankVal) :: rest =>
      (if tag == queryTag then bankVal else 0) + hcamBankWaveRecall queryTag rest

theorem hcamBankWaveRecall_miss (queryTag : Nat) :
    ∀ (entries : List (Nat × Nat)),
      (∀ e ∈ entries, e.1 ≠ queryTag) →
      hcamBankWaveRecall queryTag entries = 0
  | [], _ => rfl
  | (tag, bankVal) :: rest, h_no => by
      have h_ne : tag ≠ queryTag := h_no (tag, bankVal) (List.Mem.head rest)
      have h_beq : (tag == queryTag) = false := beq_false_of_ne h_ne
      have h_tail : ∀ e ∈ rest, e.1 ≠ queryTag :=
        fun e he => h_no e (List.Mem.tail (tag, bankVal) he)
      simp only [hcamBankWaveRecall, h_beq, Bool.false_eq_true, ite_false, Nat.zero_add]
      exact hcamBankWaveRecall_miss queryTag rest h_tail

theorem hcamBankWaveRecall_append (queryTag : Nat) :
    ∀ (xs ys : List (Nat × Nat)),
      hcamBankWaveRecall queryTag (xs ++ ys) =
      hcamBankWaveRecall queryTag xs + hcamBankWaveRecall queryTag ys
  | [], ys => by simp [hcamBankWaveRecall]
  | (tag, bankVal) :: xs, ys => by
      simp only [List.cons_append, hcamBankWaveRecall,
                 hcamBankWaveRecall_append queryTag xs ys, Nat.add_assoc]

/--
  **Theorem SH3a (H-CAM Unique-Tag Associative Bank Recall Exactness):**
  When `queryTag` matches a unique entry `(queryTag, targetByte)` in `pre ++ (queryTag, targetByte) :: post`
  (no duplicate tag in `pre` or `post`), associative bank wave recall recovers `targetByte` with zero crosstalk!
-/
theorem sol_omega_hcam_unique_tag_bank_recall_exact
    (queryTag targetByte : Nat)
    (pre post : List (Nat × Nat))
    (h_pre  : ∀ e ∈ pre, e.1 ≠ queryTag)
    (h_post : ∀ e ∈ post, e.1 ≠ queryTag) :
    hcamBankWaveRecall queryTag (pre ++ (queryTag, targetByte) :: post) = targetByte := by
  rw [hcamBankWaveRecall_append, hcamBankWaveRecall_miss queryTag pre h_pre]
  simp only [hcamBankWaveRecall, beq_self_eq_true, ite_true,
             hcamBankWaveRecall_miss queryTag post h_post, Nat.zero_add, Nat.add_zero]

/--
  3-Stage Binary `HCAMReductionTree` Merge (`8 banks -> 4 pairs -> 2 32-bit clusters -> 1 64-bit word`),
  matching `sol_hcam_banking.py:build_reduction_tree`.
-/
def mergeHCAM8 (B b0 b1 b2 b3 b4 b5 b6 b7 : Nat) : Nat :=
  let m01 := b0 + B * b1
  let m23 := b2 + B * b3
  let m45 := b4 + B * b5
  let m67 := b6 + B * b7
  let c0  := m01 + (B * B) * m23
  let c1  := m45 + (B * B) * m67
  c0 + (B * B * B * B) * c1

/--
  **Theorem SH3b (8-Bank `HCAMReductionTree` 64-Bit Word Assembly Exactness):**
  3-stage logarithmic binary byte-bank merging (`8 -> 4 -> 2 -> 1`) produces the exact
  little-endian wideword `wordVal B [b0, b1, b2, b3, b4, b5, b6, b7]` for any radix `B`!
-/
theorem sol_omega_hcam_8bank_reduction_tree_exact
    (B b0 b1 b2 b3 b4 b5 b6 b7 : Nat) :
    mergeHCAM8 B b0 b1 b2 b3 b4 b5 b6 b7 =
    wordVal B [b0, b1, b2, b3, b4, b5, b6, b7] := by
  simp only [mergeHCAM8, wordVal, Nat.mul_zero, Nat.add_zero, Nat.mul_add]
  ac_rfl

/--
  **Lakatosian Counterexample Witness SH3c (Duplicate-Tag H-CAM Multi-Hit Bus Superposition):**
  If two active entries `(0x1040, 0x05)` and `(0x1040, 0x09)` share a colliding address tag,
  simultaneous `Gate_Recall` activation superposes `0x05 + 0x09 = 0x0E ≠ 0x05` on the bank bus!
-/
theorem sol_omega_hcam_duplicate_tag_collision_witness :
    hcamBankWaveRecall 0x1040 [(0x1040, 5), (0x1040, 9)] ≠ 5 := by
  decide

end AMB.SOL.SimdHcam
