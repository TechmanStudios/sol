/-
  AMB/ShardedTransactionalGC.lean
  ===============================
  Machine-checked Lean 4.36.0 foundations for Sovereign Levels 18, 19, and 20
  Sharded, Transactional, Self-Compacting Omega (ω) CSM Execution:
    1. Level 18 — 2-Tier Hierarchical Shard Quorum Intersection (Global Shard Quorum ×
       Local Validator Quorum), Non-Strict 50% Hierarchical Shard Split Refutation,
       Idempotent Cross-Shard Query Hop Deduplication Soundness, & Non-Idempotent Sum
       Deduplication Refutation,
    2. Level 19 — S2PL 4-Mode Lock Compatibility Symmetry & Exclusive Mutual Exclusion,
       Canonical Alphabetical Shard-Order Cycle Deadlock Freedom, Unsorted 2-Shard
       Deadlock Witness, & Post-Commit Shrinking-Phase Lock Release Completeness,
    3. Level 20 — Root-Reachability Safe Manifold Garbage Collection (Exact Root-Walk
       Invariance under Orphan Deletion), Acyclic Transitive Path-Compressed Graph
       Compaction (Zero Dangling Endpoints), & Naive 1-Step Multi-Hop Chain Dangling-Edge
       Refutation Witness.

  Zero `sorry`s, zero custom axioms.
-/

import AMB.EntangledAtomicConsensus

namespace AMB.SOL.ShardedTxGC

open AMB.SOL.EntangledAtomic

/-! ## 1. Level 18: 2-Tier Hierarchical Shard Quorum & Query-Hop Deduplication -/

/-- Decidable witness that two boolean vote masks share a positive-weight member. -/
def hasCommonPositiveMember : List Nat → List Bool → List Bool → Bool
  | w :: ws, b1 :: bs1, b2 :: bs2 =>
      (b1 && b2 && decide (0 < w)) || hasCommonPositiveMember ws bs1 bs2
  | _,       _,         _         => false

theorem hasCommonPositiveMember_of_interWeight_pos
    (ws : List Nat) (q1 q2 : List Bool)
    (h_pos : 0 < interWeight ws q1 q2) :
    hasCommonPositiveMember ws q1 q2 = true := by
  induction ws generalizing q1 q2 with
  | nil =>
    cases q1 <;> cases q2 <;> simp [interWeight] at h_pos
  | cons w rest ih =>
    cases q1 with
    | nil =>
      cases q2 <;> simp [interWeight] at h_pos
    | cons b1 bs1 =>
      cases q2 with
      | nil =>
        simp [interWeight] at h_pos
      | cons b2 bs2 =>
        dsimp only [interWeight] at h_pos
        dsimp only [hasCommonPositiveMember]
        by_cases h_head : (b1 && b2 && decide (0 < w)) = true
        · simp [h_head]
        · have h_zero : (if b1 && b2 then w else 0) = 0 := by
            cases b1 <;> cases b2 <;> simp at h_head ⊢ <;> omega
          rw [h_zero, Nat.zero_add] at h_pos
          have h_tail := ih bs1 bs2 h_pos
          simp [h_tail]

/-- Per-shard hierarchical consensus record carrying shard weight and local validator votes. -/
structure ShardTierRecord where
  shardWeight : Nat
  valWeights  : List Nat
  localQ1     : List Bool
  localQ2     : List Bool
  deriving Repr, DecidableEq

/-- Every globally approved shard in `g1` achieved strict local validator majority (`2 * W > W_tot`). -/
def allApprovedShardsLocalQuorum1 : List ShardTierRecord → List Bool → Bool
  | [],      _         => true
  | _,       []        => true
  | s :: ss, g1 :: gs1 =>
      (!g1 || decide (2 * subsetWeight s.valWeights s.localQ1 > totalWeight s.valWeights)) &&
        allApprovedShardsLocalQuorum1 ss gs1

/-- Every globally approved shard in `g2` achieved strict local validator majority (`2 * W > W_tot`). -/
def allApprovedShardsLocalQuorum2 : List ShardTierRecord → List Bool → Bool
  | [],      _         => true
  | _,       []        => true
  | s :: ss, g2 :: gs2 =>
      (!g2 || decide (2 * subsetWeight s.valWeights s.localQ2 > totalWeight s.valWeights)) &&
        allApprovedShardsLocalQuorum2 ss gs2

/-- Witness that some positive-weight shard approved by both `g1` and `g2` also shares an honest validator. -/
def existsIntersectingShardAndValidator : List ShardTierRecord → List Bool → List Bool → Bool
  | s :: ss, g1 :: gs1, g2 :: gs2 =>
      (g1 && g2 && decide (0 < s.shardWeight) &&
        hasCommonPositiveMember s.valWeights s.localQ1 s.localQ2) ||
      existsIntersectingShardAndValidator ss gs1 gs2
  | _,       _,         _         => false

theorem hierarchical_intersection_of_interWeight_pos
    (shards : List ShardTierRecord) (g1 g2 : List Bool)
    (h_inter : 0 < interWeight (shards.map ShardTierRecord.shardWeight) g1 g2)
    (h_loc1 : allApprovedShardsLocalQuorum1 shards g1 = true)
    (h_loc2 : allApprovedShardsLocalQuorum2 shards g2 = true) :
    existsIntersectingShardAndValidator shards g1 g2 = true := by
  induction shards generalizing g1 g2 with
  | nil =>
    cases g1 <;> cases g2 <;> simp [interWeight] at h_inter
  | cons s rest ih =>
    cases g1 with
    | nil =>
      cases g2 <;> simp [interWeight] at h_inter
    | cons b1 bs1 =>
      cases g2 with
      | nil =>
        simp [interWeight] at h_inter
      | cons b2 bs2 =>
        dsimp only [List.map, interWeight] at h_inter
        dsimp only [allApprovedShardsLocalQuorum1] at h_loc1
        dsimp only [allApprovedShardsLocalQuorum2] at h_loc2
        rw [Bool.and_eq_true] at h_loc1 h_loc2
        dsimp only [existsIntersectingShardAndValidator]
        by_cases h_both : (b1 && b2 && decide (0 < s.shardWeight)) = true
        · cases b1 with
          | false => simp at h_both
          | true =>
            cases b2 with
            | false => simp at h_both
            | true =>
              simp only [Bool.not_true, Bool.false_or, Bool.true_and, decide_eq_true_eq] at h_loc1 h_loc2 h_both
              have h_val_pos :=
                sol_omega_quorum_intersection_nonempty s.valWeights s.localQ1 s.localQ2 h_loc1.1 h_loc2.1
              have h_val_mem :=
                hasCommonPositiveMember_of_interWeight_pos s.valWeights s.localQ1 s.localQ2 h_val_pos
              simp [h_both, h_val_mem]
        · have h_zero : (if b1 && b2 then s.shardWeight else 0) = 0 := by
            cases b1 <;> cases b2 <;> simp at h_both ⊢ <;> omega
          rw [h_zero, Nat.zero_add] at h_inter
          have h_tail := ih bs1 bs2 h_inter h_loc1.2 h_loc2.2
          simp [h_tail]

/--
  Theorem 1 (2-Tier Hierarchical Shard Quorum Intersection):
  If two global shard commits `g1, g2` each hold a strict global majority of shard weight
  AND every globally approved shard achieved a strict local validator majority, then
  `g1` and `g2` MUST share at least one shard whose local approving validator sets ALSO
  intersect in at least one positive-weight validator.
-/
theorem sol_omega_hierarchical_shard_quorum_intersection
    (shards : List ShardTierRecord) (g1 g2 : List Bool)
    (h_glob1 : 2 * subsetWeight (shards.map ShardTierRecord.shardWeight) g1 >
                totalWeight (shards.map ShardTierRecord.shardWeight))
    (h_glob2 : 2 * subsetWeight (shards.map ShardTierRecord.shardWeight) g2 >
                totalWeight (shards.map ShardTierRecord.shardWeight))
    (h_loc1 : allApprovedShardsLocalQuorum1 shards g1 = true)
    (h_loc2 : allApprovedShardsLocalQuorum2 shards g2 = true) :
    existsIntersectingShardAndValidator shards g1 g2 = true := by
  have h_shard_inter :=
    sol_omega_quorum_intersection_nonempty
      (shards.map ShardTierRecord.shardWeight) g1 g2 h_glob1 h_glob2
  exact hierarchical_intersection_of_interWeight_pos shards g1 g2 h_shard_inter h_loc1 h_loc2

/--
  Lakatosian Refutation 1 (Non-Strict 50% Global Shard Quorum Splits Even Under 100% Local Quorums):
  In a 4-shard ring `[1, 1, 1, 1]`, `{shard_0, shard_1}` and `{shard_2, shard_3}` each pass
  non-strict 50% global quorum (`2 * 2 >= 4`) and unanimous `3/3` local validator quorums,
  yet share ZERO shards (`existsIntersectingShardAndValidator = false`).
-/
theorem sol_omega_hierarchical_submajority_shard_split_witness :
    let mkShard (q1 q2 : List Bool) : ShardTierRecord :=
      { shardWeight := 1, valWeights := [1, 1, 1], localQ1 := q1, localQ2 := q2 }
    let shards :=
      [ mkShard [true, true, true] [false, false, false]
      , mkShard [true, true, true] [false, false, false]
      , mkShard [false, false, false] [true, true, true]
      , mkShard [false, false, false] [true, true, true] ]
    let g1 := [true, true, false, false]
    let g2 := [false, false, true, true]
    2 * subsetWeight (shards.map ShardTierRecord.shardWeight) g1 ≥
      totalWeight (shards.map ShardTierRecord.shardWeight) ∧
    2 * subsetWeight (shards.map ShardTierRecord.shardWeight) g2 ≥
      totalWeight (shards.map ShardTierRecord.shardWeight) ∧
    allApprovedShardsLocalQuorum1 shards g1 = true ∧
    allApprovedShardsLocalQuorum2 shards g2 = true ∧
    existsIntersectingShardAndValidator shards g1 g2 = false := by
  decide

/-- Boolean shard membership helper for target-shard hop lists. -/
def inHopList (q : Nat) : List Nat → Bool
  | []      => false
  | h :: hs => (q == h) || inHopList q hs

/-- Target-shard hop deduplication matching `optimize_query_tree` in `sol_query_optimizer.py`. -/
def dedupTargetHopsAux (seen : List Nat) : List Nat → List Nat
  | []      => []
  | h :: hs =>
      if inHopList h seen then
        dedupTargetHopsAux seen hs
      else
        h :: dedupTargetHopsAux (h :: seen) hs

def dedupTargetHops (hops : List Nat) : List Nat :=
  dedupTargetHopsAux [] hops

/-- Keyed shard-merge query semantics: returns `some (shardVal q)` iff shard `q` is queried by `hops`. -/
def evalKeyedMergeLookup (shardVal : Nat → Nat) (hops : List Nat) (q : Nat) : Option Nat :=
  if inHopList q hops then some (shardVal q) else none

theorem inHopList_dedupTargetHopsAux (seen hops : List Nat) (q : Nat) :
    (inHopList q seen || inHopList q (dedupTargetHopsAux seen hops)) =
      (inHopList q seen || inHopList q hops) := by
  induction hops generalizing seen with
  | nil =>
    simp [dedupTargetHopsAux, inHopList]
  | cons h hs ih =>
    dsimp only [dedupTargetHopsAux, inHopList]
    by_cases h_seen : inHopList h seen = true
    · simp only [h_seen, ↓reduceIte]
      rw [ih seen]
      by_cases h_qh : (q == h) = true
      · have h_eq : q = h := eq_of_beq h_qh
        subst h_eq
        simp [h_seen]
      · have h_qh_f : (q == h) = false := Bool.eq_false_iff.mpr h_qh
        simp [h_qh_f]
    · have h_seen_f : inHopList h seen = false := Bool.eq_false_iff.mpr h_seen
      simp only [h_seen_f, Bool.false_eq_true, ↓reduceIte, inHopList]
      have h_ih := ih (h :: seen)
      dsimp only [inHopList] at h_ih
      cases h_sq : inHopList q seen <;> cases h_qh : (q == h) <;> simp_all

/--
  Theorem 2 (Idempotent Cross-Shard Keyed-Merge Query Deduplication Homomorphism):
  Eliminating duplicate target-shard hops in `optimize_query_tree` preserves the exact
  recalled payload for every target shard `q` under keyed `merge` reduction.
-/
theorem sol_omega_idempotent_merge_dedup_sound
    (shardVal : Nat → Nat) (hops : List Nat) (q : Nat) :
    evalKeyedMergeLookup shardVal (dedupTargetHops hops) q =
      evalKeyedMergeLookup shardVal hops q := by
  have h_cont := inHopList_dedupTargetHopsAux [] hops q
  simp only [inHopList, Bool.false_or] at h_cont
  dsimp only [evalKeyedMergeLookup, dedupTargetHops]
  rw [h_cont]

/-- Additive `sum` reduction over cross-shard query hops. -/
def evalSumQuery (shardVal : Nat → Nat) : List Nat → Nat
  | []      => 0
  | h :: hs => shardVal h + evalSumQuery shardVal hs

/--
  Lakatosian Refutation 2 (Duplicate-Hop Deduplication Alters Non-Idempotent `sum` Reduction):
  On hop list `[0, 1, 0]` with shard values `0 ↦ 42, 1 ↦ 10`, deduplicating hops changes
  `evalSumQuery` from `94` to `52`!
-/
theorem sol_omega_nonidempotent_sum_dedup_witness :
    let shardVal := fun s => if s == 0 then 42 else 10
    evalSumQuery shardVal [0, 1, 0] = 94 ∧
    evalSumQuery shardVal (dedupTargetHops [0, 1, 0]) = 52 ∧
    evalSumQuery shardVal (dedupTargetHops [0, 1, 0]) ≠ evalSumQuery shardVal [0, 1, 0] := by
  decide

/-! ## 2. Level 19: S2PL Lock Compatibility, Deadlock Freedom & Shrinking-Phase Cleanup -/

/-- 4-mode shard lock taxonomy matching `COMPATIBILITY_MATRIX` in `sol_shard_lock_scheduler.py`. -/
inductive LockMode where
  | shared
  | exclusive
  | intentShared
  | intentExclusive
  deriving Repr, DecidableEq

/-- Exact lock compatibility matrix of `sol_shard_lock_scheduler.py`. -/
def lockCompatible : LockMode → LockMode → Bool
  | .shared,          .shared          => true
  | .shared,          .intentShared    => true
  | .intentShared,    .shared          => true
  | .intentShared,    .intentShared    => true
  | .intentShared,    .intentExclusive => true
  | .intentExclusive, .intentShared    => true
  | _,                _                => false

/--
  Theorem 3 (S2PL Lock Compatibility Symmetry & Exclusive Mutual Exclusion):
  The 4-mode shard lock matrix is symmetric, permits concurrent shared readers, and
  guarantees total mutual exclusion whenever an `exclusive` lock is held.
-/
theorem sol_omega_lock_compat_symm_and_exclusive_mutex :
    (∀ m1 m2 : LockMode, lockCompatible m1 m2 = lockCompatible m2 m1) ∧
    (∀ m : LockMode, lockCompatible .exclusive m = false ∧ lockCompatible m .exclusive = false) ∧
    lockCompatible .shared .shared = true := by
  refine ⟨?_, ?_, rfl⟩
  · intro m1 m2
    cases m1 <;> cases m2 <;> rfl
  · intro m
    cases m <;> decide

/--
  Theorem 4 (Canonical Alphabetical Shard-Lock Acquisition Prevents Wait-For Cycles):
  Under S2PL where every transaction acquires shards in strictly ascending canonical ID
  order (`shard_0 < shard_1 < shard_2 < shard_3`), any non-empty wait-for chain strictly
  ascends in shard ID and therefore CANNOT form a deadlock cycle back to `startShard`.
-/
theorem sol_omega_s2pl_canonical_order_no_wait_cycle
    (startShard nextShard : Nat) (restShards : List Nat)
    (h_order : strictAscLockChain startShard (nextShard :: restShards) = true) :
    chainEnd startShard (nextShard :: restShards) ≠ startShard :=
  sol_omega_strict_lock_order_no_cycle_deadlock startShard nextShard restShards h_order

/--
  Lakatosian Refutation 3 (Unsorted 2-Shard Lock Acquisition Causes Mutual Wait Deadlock):
  `txA` holds `shard 0` (`.exclusive`) and requests `shard 1` (`.exclusive`), while `txB`
  holds `shard 1` (`.exclusive`) and requests `shard 0` (`.exclusive`): canonical lock order
  is violated by `txB` (`strictAscLockChain 1 [0] = false`) and both requests block mutually!
-/
theorem sol_omega_unsorted_shard_deadlock_witness :
    strictAscLockChain 0 [1] = true ∧
    strictAscLockChain 1 [0] = false ∧
    lockCompatible .exclusive .exclusive = false := by
  decide

/-- Active shard lock entry modeling `_ACTIVE_LOCKS` in `sol_shard_lock_scheduler.py`. -/
structure ActiveShardLock where
  ownerTx : Nat
  shardId : Nat
  mode    : LockMode
  deriving Repr, DecidableEq

/-- Deterministic S2PL shrinking-phase lock release for a completed (committed/aborted) `txId`. -/
def releaseTxLocks (txId : Nat) (locks : List ActiveShardLock) : List ActiveShardLock :=
  locks.filter (fun l => l.ownerTx != txId)

/--
  Theorem 5 (S2PL Post-Commit Shrinking-Phase Cleanup Eliminates Zombie Locks):
  Releasing locks for `txId` removes every lock owned by `txId` (preventing zombie locks
  from blocking Level 20 GC) while preserving every lock owned by all other transactions.
-/
theorem sol_omega_s2pl_shrinking_phase_releases_all_tx_locks
    (txId : Nat) (locks : List ActiveShardLock) (l : ActiveShardLock) :
    l ∈ releaseTxLocks txId locks ↔ (l ∈ locks ∧ l.ownerTx ≠ txId) := by
  simp [releaseTxLocks, List.mem_filter, bne_iff_ne]

/-! ## 3. Level 20: Root-Reachability Safe Manifold GC & Transitive Graph Compaction -/

/-- Directed walk validator over an arbitrary boolean adjacency relation `edgeFn`. -/
def isValidWalk (edgeFn : Nat → Nat → Bool) (u : Nat) : List Nat → Bool
  | []        => true
  | v :: rest => edgeFn u v && isValidWalk edgeFn v rest

/-- Post-GC edge relation keeping only edges between reachable (non-orphan) nodes. -/
def gcFilteredEdge (reach : Nat → Bool) (hasEdge : Nat → Nat → Bool) (u v : Nat) : Bool :=
  reach u && reach v && hasEdge u v

theorem reachable_walk_invariant
    (reach : Nat → Bool) (hasEdge : Nat → Nat → Bool)
    (h_closed : ∀ u v : Nat, reach u = true → hasEdge u v = true → reach v = true)
    (u : Nat) (path : List Nat)
    (h_u : reach u = true) :
    isValidWalk (gcFilteredEdge reach hasEdge) u path = isValidWalk hasEdge u path := by
  induction path generalizing u with
  | nil =>
    rfl
  | cons v rest ih =>
    dsimp only [isValidWalk, gcFilteredEdge]
    by_cases h_uv : hasEdge u v = true
    · have h_v : reach v = true := h_closed u v h_u h_uv
      have h_tail := ih v h_v
      simp [h_u, h_v, h_uv, h_tail]
    · have h_uv_f : hasEdge u v = false := Bool.eq_false_iff.mpr h_uv
      simp [h_uv_f]

/--
  Theorem 6 (Safe Root-Reachability Orphan GC Preserves All Root Walks Exactly):
  If `reach` contains every pinned root (`M_REG_*`, `HCAM_*`, `PHASE_*`, active TX nodes)
  and is closed under outgoing edges, collecting all orphan nodes `{v | reach v = false}`
  and their incident edges leaves EVERY directed walk from ANY pinned root `r` 100% unchanged.
-/
theorem sol_omega_gc_orphan_removal_preserves_root_paths
    (isRoot reach : Nat → Bool) (hasEdge : Nat → Nat → Bool)
    (h_roots : ∀ r : Nat, isRoot r = true → reach r = true)
    (h_closed : ∀ u v : Nat, reach u = true → hasEdge u v = true → reach v = true)
    (r : Nat) (path : List Nat)
    (h_r : isRoot r = true) :
    isValidWalk (gcFilteredEdge reach hasEdge) r path = isValidWalk hasEdge r path :=
  reachable_walk_invariant reach hasEdge h_closed r path (h_roots r h_r)

/-- Fuel-bounded transitive path compression for linear-chain compaction remaps. -/
def resolveTransitiveRemap (remap : Nat → Option Nat) : Nat → Nat → Nat
  | 0,        v => v
  | fuel + 1, v =>
      match remap v with
      | none      => v
      | some pred => resolveTransitiveRemap remap fuel pred

/-- Naive single-step remap (`node_map.get(v, v)` in unpatched `sol_graph_compaction.py`). -/
def oneStepRemap (remap : Nat → Option Nat) (v : Nat) : Nat :=
  match remap v with
  | none      => v
  | some pred => pred

/--
  Theorem 7 (Transitive Path-Compressed Compaction Eliminates All Dangling Endpoints):
  For any acyclic compaction table `remap` (witnessed by strictly decreasing rank `depth`
  along `v ↦ pred`), `resolveTransitiveRemap` with `depth v ≤ fuel` ALWAYS terminates at
  a surviving non-deleted anchor node (`remap anchor = none`).
-/
theorem sol_omega_transitive_remap_no_dangling_endpoints
    (remap : Nat → Option Nat) (depth : Nat → Nat)
    (h_acyclic : ∀ v pred : Nat, remap v = some pred → depth pred < depth v)
    (fuel v : Nat)
    (h_fuel : depth v ≤ fuel) :
    remap (resolveTransitiveRemap remap fuel v) = none := by
  induction fuel generalizing v with
  | zero =>
    dsimp only [resolveTransitiveRemap]
    cases h_rv : remap v with
    | none => rfl
    | some pred =>
      have h_lt := h_acyclic v pred h_rv
      omega
  | succ f ih =>
    dsimp only [resolveTransitiveRemap]
    cases h_rv : remap v with
    | none => exact h_rv
    | some pred =>
      have h_lt := h_acyclic v pred h_rv
      exact ih pred (by omega)

/--
  Lakatosian Refutation 4 (Naive 1-Step Compaction Leaves Dangling Edge on 2-Hop Linear Chain):
  In chain `0 -> 1 -> 2 -> 3` where both `1` and `2` are degree-(1,1) compaction candidates
  (`1 ↦ 0`, `2 ↦ 1`), deleting `{1, 2}` and remapping edge `(2, 3)` by ONE step produces `(1, 3)`
  whose source `1` was deleted (`(remap (oneStepRemap remap 2)).isSome = true`)!
  Transitive path compression maps `(2, 3)` cleanly to `(0, 3)` (`remap 0 = none`).
-/
theorem sol_omega_one_step_compaction_dangling_edge_witness :
    let remap : Nat → Option Nat :=
      fun v => if v == 1 then some 0 else if v == 2 then some 1 else none
    oneStepRemap remap 2 = 1 ∧
    (remap (oneStepRemap remap 2)).isSome = true ∧
    resolveTransitiveRemap remap 2 2 = 0 ∧
    remap (resolveTransitiveRemap remap 2 2) = none := by
  decide

end AMB.SOL.ShardedTxGC
