/-
  AMB/EntangledAtomicConsensus.lean
  =================================
  Machine-checked Lean 4.36.0 foundations for Sovereign Levels 15, 16, and 17
  Multi-Manifold Distributed Omega (ω) CSM Execution:
    1. Level 15 — Multi-Hop Cross-Manifold Phase-Coherence Triangle Bound &
       Cumulative Hop-Drift Decoherence Refutation,
    2. Level 16 — Strict-Supermajority Weighted Quorum Intersection, Single-Voting
       Split-Brain Immunity, & Non-Strict 50% Split-Brain Refutation,
    3. Level 17 — Canonical Lock-Order Cycle Deadlock Freedom, 2-Phase Commit (2PC)
       All-or-Nothing Atomicity, Single-Failure Snapshot Restoration, & Missing-Snapshot
       Torn-State Refutation.

  Zero `sorry`s, zero custom axioms.
-/

namespace AMB.SOL.EntangledAtomic

/-! ## 1. Level 15: Multi-Hop Cross-Manifold Geodesic Phase-Coherence Triangle Bound -/

/-- Final phase arrived at after traversing intermediate/final manifold hops `[p1, ..., pk]`. -/
def endPhase (p0 : Int) : List Int → Int
  | []        => p0
  | p1 :: rest => endPhase p1 rest

/-- Cumulative hop-by-hop phase drift `∑ |p_j - p_{j-1}|` along a cross-manifold geodesic route. -/
def cumulativeHopDrift (p0 : Int) : List Int → Nat
  | []        => 0
  | p1 :: rest => Int.natAbs (p1 - p0) + cumulativeHopDrift p1 rest

/-- Integer-scaled phase coherence `scale - |pTgt - pSrc|` (matching `1.0 - |src - tgt|`). -/
def coherenceScaled (scale : Nat) (pSrc pTgt : Int) : Nat :=
  scale - Int.natAbs (pTgt - pSrc)

/--
  Theorem 1 (Multi-Hop Geodesic Phase-Drift Triangle Inequality):
  For any starting phase `p0` and arbitrary sequence of cross-manifold gateway hops,
  end-to-end phase drift is bounded above by cumulative hop-by-hop drift.
-/
theorem sol_omega_multihop_phase_drift_triangle_bound (p0 : Int) (hops : List Int) :
    Int.natAbs (endPhase p0 hops - p0) ≤ cumulativeHopDrift p0 hops := by
  induction hops generalizing p0 with
  | nil =>
    simp [endPhase, cumulativeHopDrift]
  | cons p1 rest ih =>
    simp only [endPhase, cumulativeHopDrift]
    have h_rest := ih p1
    have h_tri :
        Int.natAbs (endPhase p1 rest - p0) ≤
          Int.natAbs (p1 - p0) + Int.natAbs (endPhase p1 rest - p1) := by
      omega
    omega

/--
  Theorem 2 (End-to-End Cross-Manifold Coherence & Drift Stability Guarantee):
  Bounding cumulative hop drift below both `driftTol` and `scale - minCoh` strictly
  guarantees end-to-end transfer drift `< driftTol` and `coherenceScaled > minCoh`.
-/
theorem sol_omega_multihop_coherence_stability_preserved
    (scale minCoh driftTol : Nat) (p0 : Int) (hops : List Int)
    (h_coh_lt : minCoh < scale)
    (h_drift_ok : cumulativeHopDrift p0 hops < driftTol)
    (h_coh_budget : cumulativeHopDrift p0 hops < scale - minCoh) :
    Int.natAbs (endPhase p0 hops - p0) < driftTol ∧
      coherenceScaled scale p0 (endPhase p0 hops) > minCoh := by
  have h_tri := sol_omega_multihop_phase_drift_triangle_bound p0 hops
  dsimp only [coherenceScaled]
  omega

/--
  Lakatosian Refutation 1 (Locally Acceptable Hop Drift Accumulates into Decoherence):
  On scale `100` (`tolerance = 5`, `minCoherence = 90`), a 3-hop geodesic route `[4, 8, 12]`
  satisfies per-hop drift `4 < 5` on every hop, yet accumulates end-to-end drift `12 ≥ 5`
  and drops coherence to `88 ≤ 90`!
-/
theorem sol_omega_unbounded_hop_decoherence_witness :
    Int.natAbs ((4 : Int) - 0) < 5 ∧
    Int.natAbs ((8 : Int) - 4) < 5 ∧
    Int.natAbs ((12 : Int) - 8) < 5 ∧
    Int.natAbs (endPhase 0 [4, 8, 12] - 0) = 12 ∧
    coherenceScaled 100 0 (endPhase 0 [4, 8, 12]) = 88 := by
  decide

/-! ## 2. Level 16: Strict-Supermajority Quorum Intersection & Split-Brain Immunity -/

/-- Total eligible voting weight across a sequencer group. -/
def totalWeight : List Nat → Nat
  | []      => 0
  | w :: ws => w + totalWeight ws

/-- Total weight of sequencers approving a boolean vote mask. -/
def subsetWeight : List Nat → List Bool → Nat
  | w :: ws, b :: bs => (if b then w else 0) + subsetWeight ws bs
  | _,       _       => 0

/-- Weight of the intersection of two approval vote masks (`q1[i] && q2[i]`). -/
def interWeight : List Nat → List Bool → List Bool → Nat
  | w :: ws, b1 :: bs1, b2 :: bs2 => (if b1 && b2 then w else 0) + interWeight ws bs1 bs2
  | _,       _,         _         => 0

theorem subsetWeight_le_total (ws : List Nat) (q : List Bool) :
    subsetWeight ws q ≤ totalWeight ws := by
  induction ws generalizing q with
  | nil =>
    cases q <;> simp [subsetWeight, totalWeight]
  | cons w rest ih =>
    cases q with
    | nil =>
      simp [subsetWeight, totalWeight]
    | cons b bs =>
      have h_sub := ih bs
      cases b <;> simp [subsetWeight, totalWeight] <;> omega

theorem subsetWeight_sum_le_total_add_inter
    (ws : List Nat) (q1 q2 : List Bool) :
    subsetWeight ws q1 + subsetWeight ws q2 ≤ totalWeight ws + interWeight ws q1 q2 := by
  induction ws generalizing q1 q2 with
  | nil =>
    cases q1 <;> cases q2 <;> simp [subsetWeight, totalWeight, interWeight]
  | cons w rest ih =>
    cases q1 with
    | nil =>
      have h2 := subsetWeight_le_total (w :: rest) q2
      cases q2 <;> simp [subsetWeight, interWeight] at * <;> omega
    | cons b1 bs1 =>
      cases q2 with
      | nil =>
        have h1 := subsetWeight_le_total rest bs1
        cases b1 <;> simp [subsetWeight, totalWeight, interWeight] <;> omega
      | cons b2 bs2 =>
        have h_ih := ih bs1 bs2
        cases b1 <;> cases b2 <;> simp [subsetWeight, totalWeight, interWeight] <;> omega

/--
  Theorem 3 (Strict-Supermajority Quorum Intersection):
  Any two approval subsets `q1, q2` that each hold strictly more than half of the
  total sequencer weight (`2 * W(q) > W_total`) MUST have strictly positive intersection weight.
-/
theorem sol_omega_quorum_intersection_nonempty
    (ws : List Nat) (q1 q2 : List Bool)
    (hq1 : 2 * subsetWeight ws q1 > totalWeight ws)
    (hq2 : 2 * subsetWeight ws q2 > totalWeight ws) :
    0 < interWeight ws q1 q2 := by
  have h_sum := subsetWeight_sum_le_total_add_inter ws q1 q2
  omega

/-- Approval mask for state hash `h` given each sequencer's single optional vote. -/
def hashApprovalMask (h : Nat) : List (Option Nat) → List Bool
  | []             => []
  | some v :: rest => (v == h) :: hashApprovalMask h rest
  | none   :: rest => false :: hashApprovalMask h rest

theorem interWeight_disjoint_hashes
    (ws : List Nat) (votes : List (Option Nat)) (h1 h2 : Nat)
    (h_neq : h1 ≠ h2) :
    interWeight ws (hashApprovalMask h1 votes) (hashApprovalMask h2 votes) = 0 := by
  induction ws generalizing votes with
  | nil =>
    cases votes <;> simp [interWeight]
  | cons w rest ih =>
    cases votes with
    | nil =>
      simp [interWeight, hashApprovalMask]
    | cons mv vs =>
      have h_ih := ih vs
      cases mv with
      | none =>
        simp [hashApprovalMask, interWeight, h_ih]
      | some v =>
        have h_both_false : ((v == h1) && (v == h2)) = false := by
          by_cases hv1 : v = h1
          · subst hv1
            have h12 : (v == h2) = false := beq_false_of_ne h_neq
            simp [h12]
          · have hv1b : (v == h1) = false := beq_false_of_ne hv1
            simp [hv1b]
        simp [hashApprovalMask, interWeight, h_both_false, h_ih]

/--
  Theorem 4 (Single-Voting Split-Brain Immunity):
  When each sequencer approves at most one state hash per epoch, no two distinct
  state hashes `h1 ≠ h2` can both reach strict-majority quorum (`2 * W(h) > W_total`).
-/
theorem sol_omega_consensus_unique_committed_hash
    (ws : List Nat) (votes : List (Option Nat)) (h1 h2 : Nat)
    (hq1 : 2 * subsetWeight ws (hashApprovalMask h1 votes) > totalWeight ws)
    (hq2 : 2 * subsetWeight ws (hashApprovalMask h2 votes) > totalWeight ws) :
    h1 = h2 := by
  by_cases h_eq : h1 = h2
  · exact h_eq
  · have h_pos :=
      sol_omega_quorum_intersection_nonempty ws
        (hashApprovalMask h1 votes) (hashApprovalMask h2 votes) hq1 hq2
    have h_zero := interWeight_disjoint_hashes ws votes h1 h2 h_eq
    omega

/--
  Lakatosian Refutation 2 (Non-Strict 50% / Slack Quorum Causes Split-Brain Double-Commit):
  In a 4-sequencer group `[1, 1, 1, 1]` where `{0, 1}` vote for `0xAA` and `{2, 3}` vote
  for `0x55`, non-strict 50% majority (`2 * W >= W_total`) admits BOTH conflicting hashes!
-/
theorem sol_omega_submajority_split_brain_witness :
    let ws := [1, 1, 1, 1]
    let votes := [some 0xAA, some 0xAA, some 0x55, some 0x55]
    (0xAA ≠ (0x55 : Nat)) ∧
    2 * subsetWeight ws (hashApprovalMask 0xAA votes) ≥ totalWeight ws ∧
    2 * subsetWeight ws (hashApprovalMask 0x55 votes) ≥ totalWeight ws := by
  decide

/-! ## 3. Level 17: Canonical Lock Ordering & 2-Phase Commit All-or-Nothing Atomicity -/

/-- Checks whether a non-empty wait-for resource chain strictly ascends at every hop. -/
def strictAscLockChain (cur : Nat) : List Nat → Bool
  | []        => true
  | r1 :: rest => decide (cur < r1) && strictAscLockChain r1 rest

/-- Final resource ID at the end of a wait-for chain. -/
def chainEnd (cur : Nat) : List Nat → Nat
  | []        => cur
  | r1 :: rest => chainEnd r1 rest

theorem strictAscLockChain_lt_end (cur : Nat) ( r1 : Nat ) (rest : List Nat)
    (h_asc : strictAscLockChain cur (r1 :: rest) = true) :
    cur < chainEnd cur (r1 :: rest) := by
  induction rest generalizing cur r1 with
  | nil =>
    simp [strictAscLockChain, chainEnd] at h_asc ⊢
    exact h_asc
  | cons r2 tail ih =>
    dsimp only [strictAscLockChain] at h_asc
    rw [Bool.and_eq_true, decide_eq_true_eq] at h_asc
    have h_tail := ih r1 r2 h_asc.2
    simp only [chainEnd] at h_tail ⊢
    omega

/--
  Theorem 5 (Canonical Ascending Lock-Order Cycle Deadlock Freedom):
  If every cross-manifold transaction acquires shard locks in strictly ascending
  resource order (`cur < next`), no non-empty wait-for chain can close a cycle back to `start`.
-/
theorem sol_omega_strict_lock_order_no_cycle_deadlock
    (start r1 : Nat) (rest : List Nat)
    (h_asc : strictAscLockChain start (r1 :: rest) = true) :
    chainEnd start (r1 :: rest) ≠ start := by
  have h_lt := strictAscLockChain_lt_end start r1 rest h_asc
  omega

inductive CommitPhase where
  | committed
  | aborted
  deriving Repr, DecidableEq

structure ParticipantRecord where
  initVal     : Nat
  prepared    : Bool
  hasSnapshot : Bool
  deriving Repr, DecidableEq

def allParticipantsReady : List ParticipantRecord → Bool
  | []      => true
  | p :: ps => p.prepared && p.hasSnapshot && allParticipantsReady ps

/--
  Synchronized 2-Phase Commit transition across arbitrary participant manifolds:
  commits `intentVal` uniformly iff external consensus/sandbox gate AND every participant's
  `prepared` + `hasSnapshot` barriers hold; otherwise aborts and restores every `initVal`.
-/
def apply2PC (commitGate : Bool) (intentVal : Nat) (ps : List ParticipantRecord) :
    List (CommitPhase × Nat) :=
  if commitGate && allParticipantsReady ps then
    ps.map (fun _ => (CommitPhase.committed, intentVal))
  else
    ps.map (fun p => (CommitPhase.aborted, p.initVal))

/--
  Theorem 6 (2-Phase Commit All-or-Nothing Multi-Manifold Atomicity):
  Across any finite coordination group of manifolds, `apply2PC` either commits `intentVal`
  on EVERY participant or aborts and restores EVERY participant's pre-transaction `initVal`.
-/
theorem sol_omega_2pc_all_or_nothing_atomicity
    (quorumOk sandboxTokenOk : Bool) (intentVal : Nat) (ps : List ParticipantRecord) :
    apply2PC (quorumOk && sandboxTokenOk) intentVal ps =
        ps.map (fun _ => (CommitPhase.committed, intentVal)) ∨
      apply2PC (quorumOk && sandboxTokenOk) intentVal ps =
        ps.map (fun p => (CommitPhase.aborted, p.initVal)) := by
  dsimp only [apply2PC]
  cases h : ((quorumOk && sandboxTokenOk) && allParticipantsReady ps)
  · exact Or.inr rfl
  · exact Or.inl rfl

theorem not_allParticipantsReady_of_mem_unready
    (ps : List ParticipantRecord) (p : ParticipantRecord)
    (h_mem : p ∈ ps)
    (h_unready : p.prepared = false ∨ p.hasSnapshot = false) :
    allParticipantsReady ps = false := by
  induction ps with
  | nil =>
    cases h_mem
  | cons hd tl ih =>
    simp only [List.mem_cons] at h_mem
    cases h_mem with
    | inl h_eq =>
      subst h_eq
      cases h_unready with
      | inl hp => simp [allParticipantsReady, hp]
      | inr hs => simp [allParticipantsReady, hs]
    | inr h_tl =>
      have h_ih := ih h_tl
      simp [allParticipantsReady, h_ih]

/--
  Theorem 7 (Single-Participant Failure Guarantees Universal Snapshot Restoration):
  If ANY participating manifold fails `prepare` or lacks a pre-prepare rollback snapshot,
  `apply2PC` aborts the entire epoch and restores EVERY participant to `initVal`.
-/
theorem sol_omega_2pc_single_abort_restores_all_snapshots
    (commitGate : Bool) (intentVal : Nat)
    (ps : List ParticipantRecord) (p : ParticipantRecord)
    (h_mem : p ∈ ps)
    (h_unready : p.prepared = false ∨ p.hasSnapshot = false) :
    apply2PC commitGate intentVal ps =
      ps.map (fun q => (CommitPhase.aborted, q.initVal)) := by
  have h_not_ready := not_allParticipantsReady_of_mem_unready ps p h_mem h_unready
  simp [apply2PC, h_not_ready]

/-- Naive snapshot-free in-place staging model demonstrating torn multi-manifold state. -/
def naiveSnapshotFreeStage (intentVal : Nat) : List ParticipantRecord → List Nat
  | []      => []
  | p :: ps =>
      let staged := if p.prepared then intentVal else p.initVal
      (if p.hasSnapshot then p.initVal else staged) :: naiveSnapshotFreeStage intentVal ps

/--
  Lakatosian Refutation 3 (Missing Rollback Snapshot Leaves Torn Multi-Manifold State):
  When Manifold Alpha prepares (`prepared = true`) without a rollback snapshot (`hasSnapshot = false`)
  and Manifold Beta aborts (`prepared = false`), abort recovery leaves `[0xCAFE, 0x1111]` —
  neither uniformly committed `[0xCAFE, 0xCAFE]` nor restored to initial `[0x0000, 0x1111]`!
-/
theorem sol_omega_missing_snapshot_torn_state_witness :
    let ps : List ParticipantRecord :=
      [ { initVal := 0x0000, prepared := true,  hasSnapshot := false }
      , { initVal := 0x1111, prepared := false, hasSnapshot := true  } ]
    naiveSnapshotFreeStage 0xCAFE ps ≠ [0xCAFE, 0xCAFE] ∧
    naiveSnapshotFreeStage 0xCAFE ps ≠ [0x0000, 0x1111] := by
  decide

end AMB.SOL.EntangledAtomic
