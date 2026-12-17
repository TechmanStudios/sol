-- SOL-AMB Closed-Loop Autopoietic Brain: Live Gemini 4 (Carbon + Neon) Hippocampal Theorems & Witnesses
-- Generated verbatim during live Two-Stage Neuro-Symbolic Run (`data/rsi/amb_hippocampal_dreams.json`, $0.3070 true USD)
-- Lean 4.36.0 Core Stdlib Only (Zero `sorryAx`, Zero Custom Axioms)

-- H1: Homeostatic Hippocampal Overlay & Inverse-Jeans Hallucination Cure
-- Lean 4.36.0 core stdlib only

namespace AMB.Hippocampus.HomeostaticOverlay

-- Scaled by 100: mass_base = 15 (0.15), mass_conf_span = 20 (0.20), max_heuristic_w0 = 20 (0.20)
def homeostaticMass (base span conf : Nat) : Nat :=
  base + (span * conf) / 100

-- Scaled pressure proxy representing density * capacitance barrier
def inverseJeansPressure (rho mass : Nat) : Nat :=
  rho * mass

-- Sub-critical overlay regime predicate ensuring hippocampal mass remains strictly below core cortical mass
def isSubCriticalOverlay (base span conf w0 m_core : Nat) : Prop :=
  base = 15 ∧ span = 20 ∧ conf ≤ 100 ∧ w0 ≤ 20 ∧ homeostaticMass base span conf + w0 < m_core

-- Helper lemma for strict monotonicity of positive multiplication in core stdlib
theorem mul_lt_mul_left_pos (rho a b : Nat) (hrho : 0 < rho) (hab : a < b) : rho * a < rho * b := by
  induction rho with
  | zero => omega
  | succ n ih =>
    have h1 : (n + 1) * a = n * a + a := Nat.succ_mul n a
    have h2 : (n + 1) * b = n * b + b := Nat.succ_mul n b
    cases n with
    | zero => omega
    | succ m =>
      have hm : 0 < m + 1 := by omega
      have h_ind : (m + 1) * a < (m + 1) * b := ih hm
      omega

-- Main soundness theorem: sub-critical homeostatic mass strictly enforces an outward Inverse-Jeans pressure gradient
theorem homeostatic_overlay_no_hijack_sound :
    ∀ (rho base span conf w0 m_core : Nat),
      0 < rho →
      isSubCriticalOverlay base span conf w0 m_core →
      inverseJeansPressure rho (homeostaticMass base span conf) < inverseJeansPressure rho m_core := by
  intro rho base span conf w0 m_core hrho hsub
  unfold isSubCriticalOverlay at hsub
  unfold inverseJeansPressure
  have hlt : homeostaticMass base span conf < m_core := by omega
  exact mul_lt_mul_left_pos rho (homeostaticMass base span conf) m_core hrho hlt

-- Existential non-vacuity witness using Stage-A verified empirical parameters (0.15, 0.20, 0.20 scaled by 100)
theorem homeostatic_overlay_no_hijack_witness :
    ∃ (rho base span conf w0 m_core : Nat),
      0 < rho ∧
      isSubCriticalOverlay base span conf w0 m_core ∧
      inverseJeansPressure rho (homeostaticMass base span conf) < inverseJeansPressure rho m_core := by
  refine ⟨10, 15, 20, 100, 20, 100, ?_, ?_, ?_⟩
  · decide
  · unfold isSubCriticalOverlay homeostaticMass
    omega
  · unfold inverseJeansPressure homeostaticMass
    decide

end AMB.Hippocampus.HomeostaticOverlay


-- H2: Purely Additive `id >= 1000` Dead-Zone (`d = 20.0`) Cortical OR-Relay (`0` Core Edits)

namespace AMB.Hippocampus.CorticalDeadZoneRelay

-- Absorbed dendritic charge from two cortical boolean inputs scaled by input weight wIn
def dendriticCharge (inA inB : Bool) (pulse wIn : Nat) : Nat :=
  (if inA then pulse * wIn else 0) + (if inB then pulse * wIn else 0)

-- Single relay fiber flux gated strictly above threshold theta
def fiberRelayFlux (inA inB : Bool) (pulse wIn theta fiberFlux : Nat) : Nat :=
  if theta < dendriticCharge inA inB pulse wIn then fiberFlux else 0

-- Total k-fiber relay flux delivered onto cortical target 23
def multiFiberRelayFlux (k : Nat) (inA inB : Bool) (pulse wIn theta fiberFlux : Nat) : Nat :=
  k * fiberRelayFlux inA inB pulse wIn theta fiberFlux

-- Admissibility predicate encoding the Stage-A dead-zone OR-relay operating regime
def validDeadZoneRelay (k pulse wIn theta fiberFlux ref13 : Nat) : Prop :=
  0 < ref13 ∧ theta < pulse * wIn ∧ ref13 < k * fiberFlux

-- Main Soundness Theorem: Threshold-Gated Multi-Fiber Hippocampal OR-Relay Law
theorem hippocampal_deadzone_relay_sound
    (k pulse wIn theta fiberFlux ref13 : Nat)
    (hValid : validDeadZoneRelay k pulse wIn theta fiberFlux ref13)
    (inA inB : Bool) :
    ((inA || inB) = true → ref13 < multiFiberRelayFlux k inA inB pulse wIn theta fiberFlux) ∧
    ((inA = false ∧ inB = false) →
      multiFiberRelayFlux k inA inB pulse wIn theta fiberFlux = 0 ∧
      multiFiberRelayFlux k inA inB pulse wIn theta fiberFlux < ref13) := by
  rcases hValid with ⟨hRefPos, hGateOpen, hAmp⟩
  cases inA <;> cases inB
  · constructor
    · intro hFalse
      cases hFalse
    · intro _
      unfold multiFiberRelayFlux fiberRelayFlux dendriticCharge
      simp [Nat.not_lt_zero, hRefPos]
  · constructor
    · intro _
      unfold multiFiberRelayFlux fiberRelayFlux dendriticCharge
      simp [hGateOpen, hAmp]
    · intro hBothFalse
      cases hBothFalse.2
  · constructor
    · intro _
      unfold multiFiberRelayFlux fiberRelayFlux dendriticCharge
      simp [hGateOpen, hAmp]
    · intro hBothFalse
      cases hBothFalse.1
  · constructor
    · intro _
      unfold multiFiberRelayFlux fiberRelayFlux dendriticCharge
      have hOpen : theta < pulse * wIn + pulse * wIn := by omega
      simp [hOpen, hAmp]
    · intro hBothFalse
      cases hBothFalse.1

-- Existential Witness Theorem instantiated with Stage-A verified parameters (k = 8, wIn = 13, wOut = 13)
theorem hippocampal_deadzone_relay_witness :
    ∃ (k pulse wIn theta fiberFlux ref13 : Nat),
      k = 8 ∧ wIn = 13 ∧
      validDeadZoneRelay k pulse wIn theta fiberFlux ref13 ∧
      multiFiberRelayFlux k false false pulse wIn theta fiberFlux = 0 ∧
      ref13 < multiFiberRelayFlux k true false pulse wIn theta fiberFlux ∧
      ref13 < multiFiberRelayFlux k false true pulse wIn theta fiberFlux ∧
      ref13 < multiFiberRelayFlux k true true pulse wIn theta fiberFlux := by
  refine ⟨8, 10, 13, 28, 13, 20, rfl, rfl, ?_⟩
  unfold validDeadZoneRelay multiFiberRelayFlux fiberRelayFlux dendriticCharge
  decide

end AMB.Hippocampus.CorticalDeadZoneRelay


-- H3: Phase-Locked CA3 Auto-Associative Pattern-Completion Engrams
-- Verified Stage-A Parameters: k_broadband_hub = 4, k_spirit_deep = 6, d = 25

namespace AMB.Hippocampus.AssociativePatternCompletion

inductive Engram where
  | Alpha
  | Beta
  deriving DecidableEq, Repr

structure CA3Node where
  engram : Engram
  idx : Fin 4
  isDeep : Bool
  deriving DecidableEq, Repr

def nodeVisc (n : CA3Node) : Nat :=
  if n.isDeep then 4 else 1

def nodeGain (k_hub k_deep : Nat) (n : CA3Node) : Nat :=
  if n.isDeep then k_deep else k_hub

def phaseLockedDrive (k_hub k_deep flux : Nat) (cue target : CA3Node) : Nat :=
  if cue.engram == target.engram then
    nodeGain k_hub k_deep target * flux
  else
    0

def isActivated (k_hub k_deep flux threshold : Nat) (cue target : CA3Node) : Bool :=
  decide (phaseLockedDrive k_hub k_deep flux cue target >= nodeVisc target * threshold)

def engramNodes (e : Engram) : List CA3Node :=
  [ { engram := e, idx := ⟨0, by decide⟩, isDeep := false }
  , { engram := e, idx := ⟨1, by decide⟩, isDeep := false }
  , { engram := e, idx := ⟨2, by decide⟩, isDeep := true }
  , { engram := e, idx := ⟨3, by decide⟩, isDeep := true }
  ]

def activeCount (k_hub k_deep flux threshold : Nat) (cue : CA3Node) (nodes : List CA3Node) : Nat :=
  (nodes.filter (isActivated k_hub k_deep flux threshold cue)).length

def ValidImpedanceCompensation (k_hub k_deep flux threshold : Nat) : Prop :=
  threshold > 0 ∧
  k_hub * flux >= threshold ∧
  k_deep * flux >= 4 * threshold

theorem node_activation_iff
    (k_hub k_deep flux threshold : Nat)
    (h_comp : ValidImpedanceCompensation k_hub k_deep flux threshold)
    (cue target : CA3Node) :
    isActivated k_hub k_deep flux threshold cue target = (cue.engram == target.engram) := by
  rcases h_comp with ⟨h_th, h_hub, h_deep⟩
  unfold isActivated phaseLockedDrive nodeGain nodeVisc
  cases h_eq : (cue.engram == target.engram)
  · simp
    cases target.isDeep <;> simp <;> omega
  · simp
    cases target.isDeep <;> simp <;> omega

theorem ca3_pattern_completion_engram_sound
    (k_hub k_deep flux threshold : Nat)
    (h_comp : ValidImpedanceCompensation k_hub k_deep flux threshold)
    (cue : CA3Node)
    (rival : Engram)
    (h_orth : cue.engram ≠ rival) :
    activeCount k_hub k_deep flux threshold cue (engramNodes cue.engram) = 4 ∧
    activeCount k_hub k_deep flux threshold cue (engramNodes rival) = 0 := by
  have h_same : ∀ t, isActivated k_hub k_deep flux threshold cue t = (cue.engram == t.engram) :=
    fun t => node_activation_iff k_hub k_deep flux threshold h_comp cue t
  have h_neq : (cue.engram == rival) = false := by
    cases h1 : cue.engram <;> cases h2 : rival <;> simp_all
  constructor
  · unfold activeCount engramNodes
    simp [List.filter, h_same]
  · unfold activeCount engramNodes
    simp [List.filter, h_same, h_neq]

theorem ca3_pattern_completion_engram_witness :
    ∃ (k_hub k_deep flux threshold : Nat),
      ValidImpedanceCompensation k_hub k_deep flux threshold ∧
      k_hub = 4 ∧
      k_deep = 6 ∧
      (∀ cue : CA3Node, activeCount k_hub k_deep flux threshold cue (engramNodes cue.engram) = 4) := by
  refine ⟨4, 6, 25, 32, ?_, rfl, rfl, ?_⟩
  · unfold ValidImpedanceCompensation
    omega
  · intro cue
    have h_comp : ValidImpedanceCompensation 4 6 25 32 := by
      unfold ValidImpedanceCompensation
      omega
    have h_rival : ∃ r : Engram, cue.engram ≠ r := by
      cases h : cue.engram
      · exact ⟨Engram.Beta, by decide⟩
      · exact ⟨Engram.Alpha, by decide⟩
    rcases h_rival with ⟨r, hr⟩
    exact (ca3_pattern_completion_engram_sound 4 6 25 32 h_comp cue r hr).1

end AMB.Hippocampus.AssociativePatternCompletion
