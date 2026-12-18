-- SOL-AMB v0.60.0 Autonomous Control-Plane Capstone (`C168`–`C171`)
-- Verbatim Live-Synthesized Lean 4.36.0 Proofs & Existential Non-Vacuity Witnesses
-- Models: gemini-4-carbon & gemini-4-neon (Hybrid Stage-A="high" / Stage-B="low")
-- Audit: 0 sorry, 0 Classical.choice, 0 custom axioms (all 4 witnesses: [] zero axioms!)

namespace AMB.Cortex.CriticalFlickerAdderBridge

inductive Regime where
  | turbulentLow
  | criticalFlickerD5
  | frozenExtinct
  deriving DecidableEq

def evalEnergeticAdder (reg : Regime) (a b c : Bool) : Option Nat :=
  if c then some 1
  else if !a then none
  else match reg with
    | .turbulentLow => some 9
    | .criticalFlickerD5 => if b then some 14 else some 9
    | .frozenExtinct => none

theorem critical_flicker_adder_partition_sound : ∀ (reg : Regime),
    (evalEnergeticAdder reg false false false = none ∧ evalEnergeticAdder reg false true false = none) ∧
    (∀ a b : Bool, evalEnergeticAdder reg a b true = some 1) ∧
    ((evalEnergeticAdder reg true false false ≠ evalEnergeticAdder reg true true false ∧
      evalEnergeticAdder reg true false false ≠ none ∧
      evalEnergeticAdder reg true true false ≠ none) ↔ reg = .criticalFlickerD5) := by
  intro reg
  cases reg
  · refine ⟨⟨rfl, rfl⟩, ?_, ?_⟩
    · intro a b
      cases a <;> cases b <;> rfl
    · decide
  · refine ⟨⟨rfl, rfl⟩, ?_, ?_⟩
    · intro a b
      cases a <;> cases b <;> rfl
    · decide
  · refine ⟨⟨rfl, rfl⟩, ?_, ?_⟩
    · intro a b
      cases a <;> cases b <;> rfl
    · decide

theorem critical_flicker_adder_partition_witness : ∃ (reg : Regime),
    evalEnergeticAdder reg true false false = some 9 ∧
    evalEnergeticAdder reg true true false = some 14 ∧
    evalEnergeticAdder reg false false true = some 1 := by
  refine ⟨.criticalFlickerD5, rfl, rfl, rfl⟩

end AMB.Cortex.CriticalFlickerAdderBridge

namespace AMB.Orchestrator.DelegationTrustAndTriggerBounds

def blendTrust (conf base neutral : Nat) : Nat :=
  (conf * base + (1000 - conf) * neutral) / 1000

def stepPass (prior alpha : Nat) : Nat :=
  prior + (alpha * (1000 - prior)) / 1000

def stepFail (prior alpha : Nat) : Nat :=
  prior - (alpha * prior) / 1000

def requiresHumanEscalation (highCrit reversible isSevereFault : Bool) : Bool :=
  highCrit && (!reversible) && isSevereFault

theorem delegation_trust_and_escalation_sound :
    ∀ (conf base neutral prior alpha : Nat) (highCrit reversible fault : Bool),
      (conf ≤ 1000 → base ≤ 1000 → neutral ≤ 1000 → blendTrust conf base neutral ≤ 1000) ∧
      (prior ≤ 1000 → alpha ≤ 1000 → stepFail prior alpha ≤ prior ∧ prior ≤ stepPass prior alpha ∧ stepPass prior alpha ≤ 1000) ∧
      ((highCrit = true ∧ reversible = false ∧ fault = true) → requiresHumanEscalation highCrit reversible fault = true) := by
  intro conf base neutral prior alpha highCrit reversible fault
  refine ⟨?_, ?_, ?_⟩
  · intro hconf hbase hneutral
    unfold blendTrust
    have h1 : conf * base ≤ conf * 1000 := Nat.mul_le_mul_left conf hbase
    have h2 : (1000 - conf) * neutral ≤ (1000 - conf) * 1000 := Nat.mul_le_mul_left (1000 - conf) hneutral
    omega
  · intro hprior halpha
    unfold stepFail stepPass
    have h3 : alpha * (1000 - prior) ≤ 1000 * (1000 - prior) := Nat.mul_le_mul_right (1000 - prior) halpha
    refine ⟨?_, ?_, ?_⟩
    · omega
    · omega
    · omega
  · intro ⟨hhc, hrev, hflt⟩
    unfold requiresHumanEscalation
    rw [hhc, hrev, hflt]
    rfl

theorem delegation_trust_and_escalation_witness :
    ∃ (prior alpha : Nat),
      prior ≤ 1000 ∧
      alpha ≤ 1000 ∧
      stepFail prior alpha < prior ∧
      prior < stepPass prior alpha ∧
      requiresHumanEscalation true false true = true := by
  refine ⟨500, 200, ?_⟩
  decide

end AMB.Orchestrator.DelegationTrustAndTriggerBounds

namespace AMB.Orchestrator.SelfReconfigureGovernanceGate

structure ProposalState where
  pid : Nat
  approved : Bool
  permanentlyBlocked : Bool
  revocations : Nat
  isRelaxMode : Bool
  deriving DecidableEq

def applyEscalation (maxCycles : Nat) (p : ProposalState) : ProposalState :=
  let blk := p.permanentlyBlocked || decide (maxCycles ≤ p.revocations)
  { p with approved := p.approved && (!blk), permanentlyBlocked := blk }

def canAcceptExplicit (p : ProposalState) : Bool :=
  (!p.permanentlyBlocked) && p.approved

def canAutoApprove (minTrust millitrust : Nat) (p : ProposalState) : Bool :=
  (!p.permanentlyBlocked) && (!p.approved) && p.isRelaxMode && decide (minTrust ≤ millitrust)

theorem self_reconfigure_governance_sound :
    ∀ (maxCycles minTrust millitrust : Nat) (p : ProposalState),
      ¬((applyEscalation maxCycles p).approved = true ∧ (applyEscalation maxCycles p).permanentlyBlocked = true) ∧
      (maxCycles ≤ p.revocations →
        (applyEscalation maxCycles p).permanentlyBlocked = true ∧
        canAcceptExplicit (applyEscalation maxCycles p) = false ∧
        canAutoApprove minTrust millitrust (applyEscalation maxCycles p) = false) ∧
      (canAutoApprove minTrust millitrust (applyEscalation maxCycles p) = true →
        (applyEscalation maxCycles p).isRelaxMode = true ∧ minTrust ≤ millitrust) := by
  intro maxCycles minTrust millitrust p
  simp only [applyEscalation, canAcceptExplicit, canAutoApprove]
  refine ⟨?_, ?_, ?_⟩
  · intro h
    cases h with
    | intro h1 h2 =>
      cases hpb : p.permanentlyBlocked <;> cases hdec : decide (maxCycles ≤ p.revocations) <;> cases hap : p.approved <;> simp [hpb, hdec, hap] at h1 h2
  · intro hle
    have hdec : decide (maxCycles ≤ p.revocations) = true := decide_eq_true hle
    cases p.permanentlyBlocked <;> simp [hdec]
  · intro hauto
    simp only [Bool.and_eq_true, decide_eq_true_eq] at hauto
    exact ⟨hauto.1.2, hauto.2⟩

theorem self_reconfigure_governance_witness : ∃ (p : ProposalState), p.approved = true ∧ (applyEscalation 2 p).permanentlyBlocked = true ∧ canAcceptExplicit (applyEscalation 2 p) = false := by
  refine ⟨{ pid := 1, approved := true, permanentlyBlocked := false, revocations := 2, isRelaxMode := false }, ?_⟩
  decide

end AMB.Orchestrator.SelfReconfigureGovernanceGate

namespace AMB.Orchestrator.ClosedLoopPipelineIntegrity

structure StageOutcome where
  (isCritical : Bool)
  (passed : Bool)
  (postCoreShaOk : Bool)
  deriving DecidableEq

def evalStages : List StageOutcome → Bool
  | [] => true
  | s :: rest => if !s.postCoreShaOk then false else if !s.passed then false else evalStages rest

def pipelineVerdict (preCoreShaOk finalCoreShaOk : Bool) (stages : List StageOutcome) : Bool :=
  preCoreShaOk && evalStages stages && finalCoreShaOk

theorem evalStages_true_iff (stages : List StageOutcome) :
    evalStages stages = true ↔ (∀ s ∈ stages, s.passed = true ∧ s.postCoreShaOk = true) := by
  induction stages with
  | nil =>
    simp [evalStages]
  | cons s rest ih =>
    cases h1 : s.postCoreShaOk <;> cases h2 : s.passed <;> simp [evalStages, h1, h2, ih]

theorem closed_loop_pipeline_verdict_sound :
    ∀ (preOk finalOk : Bool) (stages : List StageOutcome),
      pipelineVerdict false finalOk stages = false ∧
      (pipelineVerdict preOk finalOk stages = true ↔
        (preOk = true ∧ finalOk = true ∧ ∀ s ∈ stages, s.passed = true ∧ s.postCoreShaOk = true)) := by
  intro preOk finalOk stages
  constructor
  · rfl
  · have h := evalStages_true_iff stages
    cases preOk <;> cases finalOk <;> simp [pipelineVerdict, h]

theorem closed_loop_pipeline_verdict_witness :
    ∃ (good bad : StageOutcome),
      pipelineVerdict true true [good] = true ∧
      pipelineVerdict true true [bad, good] = false := by
  refine ⟨{ isCritical := true, passed := true, postCoreShaOk := true },
          { isCritical := true, passed := false, postCoreShaOk := true }, ?_⟩
  constructor <;> rfl

end AMB.Orchestrator.ClosedLoopPipelineIntegrity
