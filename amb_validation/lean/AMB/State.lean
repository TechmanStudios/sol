/-
  AMB/State.lean
  Stage 4 Autoformalization: Formal State Space, Immutable Kernel K_0,
  Set-Enclosure Refinement Preorder, and Preorder-Enriched Endomorphism Monoid.
-/

namespace AMB

/-- Safety and observational invariance specification Φ_inv(x, y). -/
abbrev SafetySpec (Input Obs : Type) : Type := Input → Obs → Prop

/--
  Immutable Verification Kernel K_0 (Trusted Computing Base).
  Checks syntactic proof terms `π` against contexts `Γ` and statements `φ`,
  carrying a universal soundness guarantee.
-/
structure VerificationKernel (Ctx Proof Stmt : Type) (SemValid : Ctx → Stmt → Prop) where
  check : Ctx → Proof → Stmt → Bool
  sound : ∀ (Γ : Ctx) (π : Proof) (φ : Stmt), check Γ π φ = true → SemValid Γ φ

/--
  Executable Computational Substrate E_t with set/interval-valued enclosure semantics
  (Seam A patch restoring true preorder transitivity).
-/
structure Substrate (Input Obs : Type) where
  enclosure    : Input → Obs → Prop
  activePasses : Nat
  perPassCost  : Nat

/-- Universal satisfaction of base safety specification Φ_inv across all inputs. -/
def SatisfiesSpec {Input Obs : Type} (E : Substrate Input Obs) (Φ : SafetySpec Input Obs) : Prop :=
  ∀ x y, E.enclosure x y → Φ x y

/-- Observational / set-enclosure refinement preorder E_new ⊑ E_old. -/
def Refines {Input Obs : Type} (E_new E_old : Substrate Input Obs) : Prop :=
  ∀ x y, E_new.enclosure x y → E_old.enclosure x y

theorem refines_refl {Input Obs : Type} (E : Substrate Input Obs) : Refines E E := by
  intro x y h
  exact h

theorem refines_trans {Input Obs : Type}
    {E₂ E₁ E₀ : Substrate Input Obs}
    (h₂₁ : Refines E₂ E₁) (h₁₀ : Refines E₁ E₀) : Refines E₂ E₀ := by
  intro x y h₂
  exact h₁₀ x y (h₂₁ x y h₂)

theorem refines_preserves_spec {Input Obs : Type}
    {E' E : Substrate Input Obs} {Φ : SafetySpec Input Obs}
    (h_ref : Refines E' E) (h_spec : SatisfiesSpec E Φ) : SatisfiesSpec E' Φ := by
  intro x y h'
  exact h_spec x y (h_ref x y h')

/--
  Deflationary Sound Substrate Endomorphisms (Seam D patch).
  Forms a monoid enriched over the refinement preorder `Refines`.
-/
structure EndSound (Input Obs : Type) where
  apply        : Substrate Input Obs → Substrate Input Obs
  deflationary : ∀ E, Refines (apply E) E

def EndSound.id (Input Obs : Type) : EndSound Input Obs where
  apply := fun E => E
  deflationary := fun E => refines_refl E

def EndSound.comp {Input Obs : Type} (g f : EndSound Input Obs) : EndSound Input Obs where
  apply := fun E => g.apply (f.apply E)
  deflationary := fun E => refines_trans (g.deflationary (f.apply E)) (f.deflationary E)

/-- Pointwise refinement preorder on sound substrate endomorphisms. -/
def EndRefines {Input Obs : Type} (F G : EndSound Input Obs) : Prop :=
  ∀ E, Refines (F.apply E) (G.apply E)

theorem EndSound.comp_assoc {Input Obs : Type} (h g f : EndSound Input Obs) :
    (EndSound.comp (EndSound.comp h g) f).apply = (EndSound.comp h (EndSound.comp g f)).apply :=
  rfl

theorem EndSound.id_comp {Input Obs : Type} (f : EndSound Input Obs) :
    (EndSound.comp (EndSound.id Input Obs) f).apply = f.apply :=
  rfl

theorem EndSound.comp_id {Input Obs : Type} (f : EndSound Input Obs) :
    (EndSound.comp f (EndSound.id Input Obs)).apply = f.apply :=
  rfl

theorem EndSound.comp_deflationary_step {Input Obs : Type} (g f : EndSound Input Obs) :
    EndRefines (EndSound.comp g f) f := by
  intro E
  exact g.deflationary (f.apply E)

/--
  Realizer Monoid Homomorphism R : List Cert → EndSound (Seam D patch).
  Maps a sequence of certified upgrades to their composed sound substrate endomorphism.
-/
def realizerHom {Cert Input Obs : Type}
    (compileSingle : Cert → EndSound Input Obs) : List Cert → EndSound Input Obs
  | []      => EndSound.id Input Obs
  | c :: cs => EndSound.comp (compileSingle c) (realizerHom compileSingle cs)

theorem realizerHom_nil {Cert Input Obs : Type} (compileSingle : Cert → EndSound Input Obs) :
    (realizerHom compileSingle []).apply = (EndSound.id Input Obs).apply :=
  rfl

theorem realizerHom_append {Cert Input Obs : Type}
    (compileSingle : Cert → EndSound Input Obs) (xs ys : List Cert) :
    (realizerHom compileSingle (xs ++ ys)).apply =
      (EndSound.comp (realizerHom compileSingle xs) (realizerHom compileSingle ys)).apply := by
  induction xs with
  | nil => rfl
  | cons c cs ih =>
    funext E
    simp [realizerHom, EndSound.comp, ih]

/--
  Untrusted Heuristic Proposal emitted by Φ_conjecture / Φ_prove.
  Note: `transform` carries NO a priori proof of soundness; it may be arbitrary or buggy!
-/
structure UntrustedProposal (Ctx Proof Stmt Input Obs : Type) where
  ctx        : Ctx
  stmt       : Stmt
  proof      : Proof
  transform  : Substrate Input Obs → Substrate Input Obs
  utilityPos : Bool

/--
  Full Autopoietic Mathematical System State Tuple S_t = (L_t, T_t, E_t, K_0, D_t).
-/
structure AMSState (Ctx Proof Stmt Input Obs Trace : Type)
    (SemValid : Ctx → Stmt → Prop) where
  ontology  : Ctx
  theoryDAG : List (Stmt × Proof)
  substrate : Substrate Input Obs
  kernel    : VerificationKernel Ctx Proof Stmt SemValid
  corpus    : List Trace

/--
  Kernel-Gated Epoch Transition:
  Admits an untrusted proposed transformation `p.transform` IF AND ONLY IF:
    1. Immutable kernel `K_0.check` validates `p.proof` for `p.stmt`,
    2. Syntactic realizer contract `bindsTransform` confirms `p.stmt` actually specifies `p.transform`,
    3. Autopoietic Utility gate `p.utilityPos` is satisfied.
-/
def stepAMS {Ctx Proof Stmt Input Obs Trace : Type}
    {SemValid : Ctx → Stmt → Prop}
    (bindsTransform : Stmt → (Substrate Input Obs → Substrate Input Obs) → Bool)
    (S : AMSState Ctx Proof Stmt Input Obs Trace SemValid)
    (p : UntrustedProposal Ctx Proof Stmt Input Obs) :
    AMSState Ctx Proof Stmt Input Obs Trace SemValid :=
  if S.kernel.check p.ctx p.proof p.stmt && bindsTransform p.stmt p.transform && p.utilityPos then
    { S with
      ontology  := p.ctx
      theoryDAG := (p.stmt, p.proof) :: S.theoryDAG
      substrate := p.transform S.substrate }
  else
    S

/-- Iterated execution across `T` epochs driven by an arbitrary untrusted proposal stream. -/
def runAMS {Ctx Proof Stmt Input Obs Trace : Type}
    {SemValid : Ctx → Stmt → Prop}
    (bindsTransform : Stmt → (Substrate Input Obs → Substrate Input Obs) → Bool)
    (S₀ : AMSState Ctx Proof Stmt Input Obs Trace SemValid)
    (proposals : Nat → UntrustedProposal Ctx Proof Stmt Input Obs) :
    Nat → AMSState Ctx Proof Stmt Input Obs Trace SemValid
  | 0     => S₀
  | t + 1 => stepAMS bindsTransform (runAMS bindsTransform S₀ proposals t) (proposals t)

end AMB
