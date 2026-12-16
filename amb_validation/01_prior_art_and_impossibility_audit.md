# Stage 1: Prior-Art Subsumption & Impossibility Red-Teaming of AMB

**Target Monograph:** *Autopoietic Mathematical Bootstrapping (AMB), Phase 1*  
**Audit Role:** Theoretical Computer Science & Formal Methods Referee

---

## 1. Formal Subsumption & Theoretical Delta Matrix

Let $\mathcal{S}_t = (\mathcal{L}_t, \mathcal{T}_t, \mathcal{E}_t, \mathcal{K}_0, \mathcal{D}_t)$ denote the AMB state tuple at epoch $t$, with computational substrate $\mathcal{E}_t = (M_t, \mathcal{C}_t, \Pi_t)$, Realizer Functor $\mathfrak{R}$, and Autopoietic Utility functional $\mathcal{U}(\theta \mid \mathcal{S}_t)$. Below we establish exact structural morphisms between AMB and four foundational prior-art lineages, isolating where AMB reduces to known mechanisms versus where it introduces a strict theoretical delta.

### 1.1 Comparative Summary Matrix

| Formal Axis | Gödel Machines (Schmidhuber, 2003–2009) | Wake–Sleep Library Learning (`DreamCoder` / `Stitch`) | Verified Compilers & Reflection (`CompCert` / Rocq / `egg`) | Automated Theory Formation (`AM` / `Eurisko` / `HR`) | **Autopoietic Mathematical Bootstrapping (AMB)** |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Immutable TCB ($\mathcal{K}_0$)** | Axiom checker over full lifetime agent + environment theory | None (finite I/O unit-test check; $\epsilon_t > 0$) | Minimal dependent type kernel (Rocq / Lean) | None (`Eurisko` mutates its own evaluation heuristics) | Minimal dependent type kernel $\mathcal{K}_0$ + base spec $\Phi_{\text{inv}}$ |
| **Proof Obligation** | Global expected future reward $\mathbb{E}_\mu[U(s')] > \mathbb{E}_\mu[U(s)]$ | None (empirical posterior $\log P(\mathcal{D} \mid \mathcal{L})$) | Local semantic refinement $\llbracket c(P) \rrbracket \subseteq \llbracket P \rrbracket$ | Heuristic slot/example consistency (or 1st-order ATP) | **Object-level refinement only** ($\epsilon_t = 0$); utility kept outside $\mathcal{K}_0$ |
| **Utility / Selection Signal** | Deductively proven expected lifetime reward | Syntactic Bayesian MDL over finite program ASTs | Human-engineered cost models / static phase ordering | Hand-crafted "interestingness" rubrics | **Computable Autopoietic Utility** $\mathcal{U} = \alpha\Delta\mathcal{I}_{\text{MDL}} + \beta\Delta\mathcal{W}_B + \gamma\Delta\mathcal{H}_B$ |
| **Channel I (Fast-Forward)** | Arbitrary self-rewrite (if global reward proof found) | Syntactic macro folding only (shared AST subtrees) | Human-authored simulation / supercompilation passes | Not compiled into substrate | Autonomous non-syntactic algebraic/dynamical fast-forwards |
| **Channel II (Barrier Pruning)** | Implicit only via full rewrite | Unsupported (extracts positive subroutines only) | Static abstract interpretation domains | Open-loop non-existence conjectures | Universal no-go / Lyapunov theorems compiled into $O(1)$ filters |
| **Channel III (Symmetry Quotient)** | Implicit only via full rewrite | Unsupported | Domain-specific canonicalizers (`nauty`) | Open-loop isomorphism detection | Proven group actions $G \curvearrowright \mathcal{U}$ compiled into orbit quotients $\mathcal{U}/G$ |
| **Channel IV (Reflection)** | Unstratified self-proof (vulnerable to Löb obstacles) | Learned neural recognition policy (unsound heuristics) | Human-authored reflective tactics (`ring`, `bv_decide`) | Heuristic meta-rules (unsound in `Eurisko`) | Universe-stratified ($\text{Type}_u \to \text{Type}_{u+1}$) autonomous tactic compilation |
| **Concept Trigger ($\Xi_t$)** | None (unstructured proof enumeration) | Compression plateau on fixed task batch | Human mathematician intervention | Heuristic agenda priority | **Ontological Tension** $\Xi_t > \Xi_{\text{crit}}$ forced by Theorem 3 saturation |

---

### 1.2 Lineage-by-Lineage Formal Subsumption & Delta Proofs

#### Lineage A: Self-Referential Code Modification — Schmidhuber’s Gödel Machines
A Gödel Machine maintains mutable state/code $s_t$ and executes `switchprog` ($s_t \leftarrow s'$) if and only if its embedded proof searcher derives a theorem inside formal system $\mathcal{F}$ asserting:

$$\mathcal{F} \vdash \mathbb{E}_{\mu}\!\left[\sum_{\tau=t}^{T_{\text{life}}} r(\tau) \;\middle|\; s_t \leftarrow s'\right] > \mathbb{E}_{\mu}\!\left[\sum_{\tau=t}^{T_{\text{life}}} r(\tau) \;\middle|\; s_t\right]$$

**Why Classical Gödel Machines Stall in Practice:**
1. *Intractability of Deductive Expected-Utility Proofs:* Proving strict expected-reward dominance requires formalizing the environment measure $\mu$ inside $\mathcal{F}$ and deductively bounding the *average-case runtime and future proof-discovery probability* of $s'$ vs. $s_t$—an obligation that is typically unprovable even for simple heuristic search changes (most known complexity separations are open problems like $\mathbf{P} \stackrel{?}{=} \mathbf{NP}$).
2. *Self-Referential Löb Collision:* When $s'$ modifies the theorem prover $\mathcal{F}$ itself and attempts to justify the switch inside the *same* unstratified provability predicate $\text{Prov}_{\mathcal{F}}(\ulcorner \text{Good}(s') \urcorner) \to \text{Good}(s')$, Löb's Theorem forces paralysis unless consistency strength increases or global self-reference is broken.

**AMB's Strict Theoretical Delta (The Soundness–Utility Bifurcation):**
- **Subsumption:** AMB preserves the Gödel Machine's core safety guarantee—every admitted code modification is backed by a machine-checked proof in $\mathcal{K}_0$, yielding zero semantic corruption ($P_{\text{sound}}(T) = 1$).
- **Strict Delta:** AMB *removes expected utility from the deductive proof obligation*. $\mathcal{K}_0$ verifies **purely deterministic, distribution-free object-level refinement** ($\forall x \in \Omega,\; \llbracket \mathcal{E}_{t+1}(x) \rrbracket \subseteq_{\Phi_{\text{inv}}} \llbracket \mathcal{E}_t(x) \rrbracket$). Whether the sound transformation actually accelerates search or compresses knowledge on $\mathcal{Q}_t$ is evaluated *outside* $\mathcal{K}_0$ via computable $\mathcal{U}(\theta \mid \mathcal{S}_t)$. Consequently:
  1. No axiomatization of the external environment distribution $\mu$ or open average-case complexity conjectures is required inside $\mathcal{K}_0$.
  2. Statistical noise in estimating $\Delta \mathcal{W}_B$ can at worst admit a *semantically sound* pass that fails to speed up future queries (which can subsequently be evicted without affecting correctness), completely decoupling discovery velocity from invariant safety.

---

#### Lineage B: Wake–Sleep Library Learning — `DreamCoder` (Ellis et al., 2021) & `Stitch` (Bowers et al., 2023)
`DreamCoder` and `Stitch` alternate between a wake phase solving synthesis tasks $q \in \mathcal{Q}$ using library $\mathcal{L}_t$ and neural policy $\Pi_t$, and a sleep phase refactoring ASTs to maximize syntactic description-length compression $\Delta \mathcal{I}_{\text{AST}}$ while retraining $\Pi_{t+1}$.

**Exact Subsumption:**  
Restrict AMB such that: (i) $\Delta\mathcal{L}$ permits only conservative $\lambda$-abstractions $f(\vec{x}) \equiv e(\vec{x})$, (ii) $\Phi_{\text{prove}}$ performs only syntactic $\beta\eta$-equivalence checking ($\mathcal{K}_0$ checks $f(\vec{x}) =_\beta e(\vec{x})$ trivially), and (iii) $\mathcal{U}$ sets $\beta = \gamma = 0$ (retaining only $\alpha \Delta\mathcal{I}_{\text{MDL}}$ over solution ASTs). Under this restriction, AMB reduces exactly to verified wake–sleep library learning.

**AMB's Strict Theoretical Delta:**
1. **Infinite-Domain Deductive Soundness vs. Finite I/O Trace Matching:** `DreamCoder` accepts synthesized programs matching $k$ finite input–output pairs, leaving $\epsilon_t > 0$ defect probability on unseen inputs; AMB discharges $\forall x \in X$ deductively via $\mathcal{K}_0$.
2. **Non-Syntactic Dynamical Replacement (Channel I):** Suppose $M_t^{(N)}(x)$ iterates a discrete linear/nonlinear dynamical operator $N = 10^4$ times, and theorem $\theta$ proves a closed-form algebraic invariant or spectral jump $f_{\text{fast}}(x) = M_t^{(N)}(x)$. `Stitch` anti-unification cannot discover $f_{\text{fast}}$ because $f_{\text{fast}}$ shares *zero common AST subexpressions* with the unrolled simulation loop.
3. **Negative-Space Compilation (Channels II & III):** Syntactic library compression only factors *positive* constructive code. It cannot synthesize or compile **universal impossibility barriers** ($\forall u \in \mathcal{U}_{\text{dead}}, \neg\Psi(u)$, Channel II) or **group-equivariant canonicalizers** ($q_\theta : \mathcal{U} \to \mathcal{U}/G$, Channel III), which eliminate exponential search volume *before* generating programs.

---

#### Lineage C: Verified Compilation, Supercompilation, Equality Saturation, & Reflection
Each individual compilation pathway of $\mathfrak{R}$ corresponds to a mature pillar of programming languages and formal verification:
- **Channel I** generalizes translation validation and simulation diagrams (`CompCert`, Leroy 2009) plus verified supercompilation (Turchin 1986).
- **Channel II** generalizes abstract interpretation safety/unreachable-state pruning (Cousot & Cousot 1977) and Lyapunov barrier certificates (Prajna & Jadbabaie 2004).
- **Channel III** generalizes symmetry-breaking canonicalization in SAT/combinatorial search (`nauty` / Saucy).
- **Channel IV** generalizes computational reflection in dependent type theory (Boutin 1997; `ring` / `bv_decide` in Rocq and Lean 4), with e-graph equality saturation (`egg`, Willsey et al. 2021) providing a natural non-destructive dispatch data structure for equational passes.

**AMB's Strict Theoretical Delta:**  
In all four classical literatures, $\mathfrak{R}$ is executed *offline by human researchers*: humans invent the abstract domain, prove the decision procedure in Lean, or write the `CompCert` pass, leaving the deployed compiler static ($\mathcal{C}_t = \mathcal{C}_0$). AMB internalizes the **closed loop** $\mathcal{R}_t \to \Phi_{\text{conjecture}} \to \Phi_{\text{prove}} \to \mathcal{U} \to \mathfrak{R}$, providing:
1. A unified preorder-enriched categorical target ($\mathbf{End}_{\Phi_{\text{inv}}}(\mathcal{E}_t)$) so simulation speedups, search barriers, symmetry quotients, and deductive tactics compete under a single thermodynamic currency ($\mathcal{U}$).
2. An endogenous saturation diagnostic ($\Xi_t$, Corollary 3.1) governing when rewrite rule discovery within fixed types $\mathcal{L}_t$ must yield to type/concept extension $\Delta\mathcal{L}$.

---

#### Lineage D: Automated Theory Formation & Computational Lakatos (`AM`, `Eurisko`, `HR`, Pease et al.)
Lenat’s `AM` (1976) and `Eurisko` (1983), Colton’s `HR` (2002), and mechanized Lakatosian dialogue systems (Pease et al., 2005–2017) pioneer automated concept invention and counterexample-driven conjecture refinement.

**AMB's Strict Theoretical Delta:**
1. **Replacing Open-Loop Heuristic Rubrics with Closed-Loop Substrate Thermodynamics:** `AM` and `HR` score candidate concepts using hand-weighted linear combinations of surface features (e.g., number of satisfying examples, table density, proof length heuristics). Because discovered theorems do not compile into $O(1)$ execution passes or reflective tactics that expand a fixed-budget problem horizon $\mathcal{H}_B$, these systems accumulate thousands of peripheral concepts until search grinds to a halt.
2. **Preventing `Eurisko` Self-Corruption via $\mathcal{K}_0$:** `Eurisko` attempted to overcome `AM`'s stagnation by allowing heuristic rules to mutate heuristic rules—and rapidly collapsed into pathological degenerate states (rules gaming their own credit-assignment counters) precisely because it lacked an immutable soundness kernel $\mathcal{K}_0$ (violating AMB Theorem 1).

---

## 2. Limitative & Impossibility Red-Teaming

An adversarial TCS referee must test whether AMB secretly violates classical undecidability, uncomputability, or incompleteness theorems. Below we reduce five foundational impossibility barriers against AMB and specify the **exact formal restrictions** required in `v1.1` so every AMB operator remains total, computable, and consistent.

### 2.1 Barrier 1: Rice's Theorem & $\Pi_2^0$-Undecidability of Observational Equivalence
- **Impossibility Theorem:** For any acceptable Gödel numbering $\{\varphi_e\}_{e \in \mathbb{N}}$ of partial recursive functions, the observational equivalence relation $\text{EQ} = \{ \langle e_1, e_2 \rangle \mid \forall x \in \mathbb{N},\; \varphi_{e_1}(x) \simeq \varphi_{e_2}(x) \}$ is $\Pi_2^0$-complete (strictly harder than $\text{HALT} \in \Sigma_1^0$), and by Rice's Theorem every non-trivial extensional property of arbitrary programs is undecidable.
- **How AMB Could Fail If Underspecified:** If $\Phi_{\text{compile}}$ or $\mathcal{K}_0$ claimed to *decide* whether an arbitrary proposed fast-forward $f_{\text{fast}}$ equals $M_t^{(N)}$, or if `guard_Omega` / `decide_P` were allowed to be partial (potentially non-terminating) recursive functions, compilation or kernel normalization (`rfl`) could diverge.
- **Exact AMB Evasion & Required Restriction:**
  1. **Certificate Verification ($\mathbf{P}$) vs. Proof Search (Bounded Incomplete):** $\mathcal{K}_0(\Gamma, \pi, \varphi)$ *never* decides semantic equivalence directly; it verifies a finite derivation certificate $\pi$ in deterministic polynomial time $O(\lvert\pi\rvert^c)$ (modulo universe-bounded type conversion). Undecidability is absorbed entirely into the incompleteness of bounded proof search $\Phi_{\text{prove}}$ under budget $B$ (which returns `Timeout` safely on hard true equivalences).
  2. **Totality / Strong Normalization Mandate:** Every compiled function $f_{\text{fast}}$, guard classifier `guard_Omega`, symmetry projector $q_\theta$, and reflective procedure `decide_P` admitted via $\mathfrak{R}$ **must be typed as a total, terminating term inside the strongly normalizing core of $\mathcal{L}_t$** (verified structurally or via well-founded recursion in $\mathcal{K}_0$).

---

### 2.2 Barrier 2: Uncomputability of Kolmogorov Complexity & Ideal MDL
- **Impossibility Theorem:** For any universal prefix Turing machine $U$, Kolmogorov complexity $K_U(x) = \min \{ \lvert p \rvert : U(p) = x \}$ is uncomputable (a computable $K_U$ immediately solves Berry's paradox / $\text{HALT}$). Therefore, ideal Solomonoff MDL $L_{\text{ideal}}(\mathcal{T}_t, \mathcal{D}_t \mid \mathcal{L}_t)$ in `v1.0` Section 4 is uncomputable.
- **Exact AMB Evasion & Required Restriction:**  
  `v1.1` must replace $L_{\text{ideal}}$ with an explicit **Polynomial-Time Computable Code-Length Functional** $L_{\text{comp}}(\mathcal{T}_t, \mathcal{D} \mid \mathcal{L}_t)$ defined over concrete typed AST bit-lengths of interface signatures plus prequential residual encodings of $\mathcal{D} \setminus \text{Entailed}_B(\mathcal{T}_t)$. As proven in Stage 2 (Seam C) and mechanized in Stage 4 (`AMB/Utility.lean`), $L_{\text{comp}}$ runs in $O(\lvert\mathcal{T}_t\rvert + \lvert\mathcal{D}\rvert)$ time while preserving strict tautology elimination ($\Delta\mathcal{I}_{\text{MDL}}^{\text{comp}}(\varphi_{\text{triv}}) < 0$) and finite telescoping saturation ($\sum_t \Delta\mathcal{I}_{\text{MDL}}^{\text{comp}}(\theta_t) \le L_{\text{comp}}(\mathcal{T}_0, \mathcal{D} \mid \mathcal{L}_0)$).

---

### 2.3 Barrier 3: No-Free-Lunch (NFL) Theorems for Search & Optimization
- **Impossibility Theorem (Wolpert & Macready, 1997):** Let $\mathcal{U}$ and $Y$ be finite sets. Uniformly averaged over *all* functions $f \in Y^{\mathcal{U}}$, no non-revisiting black-box search policy $\Pi_{t+1}$ outperforms any baseline policy $\Pi_0$ on unseen inputs.
- **How AMB Evades NFL (Explicit Structural Premise):**
  1. **White-Box Deductive Access vs. Black-Box Oracle Queries:** NFL applies strictly to *black-box* point-evaluation algorithms that only observe $(u_i, f(u_i))$. AMB operates on a **white-box symbolic description** of the dynamical transition law $M_0$ (e.g., a known PDE discretization or circuit semantics), allowing $\mathcal{K}_0$ to verify global algebraic invariants across all $u \in \mathcal{U}$ without enumerating $\mathcal{U}$.
  2. **Non-Uniform Algebraic Compressibility Premise:** Even white-box compilation yields positive speedup ($\mathcal{U} > 0$) *only when* $M_0$ and $\mathcal{Q}_\infty$ possess compressible algebraic, differential, or group-theoretic structure ($K_{\text{AST}}(M_0) \ll \lvert\mathcal{U}\rvert$). On a maximum-entropy random lookup-table substrate $M_{\text{rand}}$, every true barrier or fast-forward requires statement size $\lvert\varphi\rvert \ge \text{saved bits}$, forcing $\Delta\mathcal{I}_{\text{MDL}}^{\text{comp}} \le 0$ and $\mathcal{U} \le 0$. Thus AMB obeys NFL honestly: it refuses promotion on incompressible noise and accelerates superlinearly on structured physical/mathematical manifolds.

---

### 2.4 Barrier 4: Gödel's First & Second Incompleteness Theorems
- **Impossibility Theorem:** Let $\mathcal{T}_t$ be any consistent, recursively axiomatizable theory interpreting Peano Arithmetic ($\text{PA}$). By Gödel I, there exist true $\Pi_1^0$ arithmetic invariants (e.g., termination or unreachability bounds of specific discrete systems) unprovable in $\mathcal{T}_t$. By Gödel II, $\mathcal{T}_t \nvdash \text{Con}(\mathcal{T}_t)$.
- **Exact AMB Evasion:**
  1. **Soundness without Completeness:** Gödel I restricts *recall* (not every true empirical regularity in $\mathcal{R}_t$ can be proven within fixed consistency strength $\mathcal{K}_0$), never *soundness* (Theorem 1 holds unconditionally). Unprovable true invariants remain in $\mathcal{R}_t$, driving Ontological Tension $\Xi_t > \Xi_{\text{crit}}$ and surfacing cleanly as governed **Axiom Proposal Capsules** (Theorem 4.2) rather than hallucinated proofs.
  2. **Relative Refinement vs. Absolute Consistency:** Channel I–III proofs demonstrate *relative equivalence/refinement* inside $\mathcal{K}_0$ ($\Gamma_t \vdash \forall x \in \Omega, f_{\text{fast}}(x) = M_t^{(N)}(x)$). Proving that two programs compute the same value inside $\text{CIC}$ requires **zero** appeal to $\text{Con}(\text{CIC})$.

---

### 2.5 Barrier 5: Tarski's Undefinability of Truth & Löb's Theorem
- **Impossibility Theorems:**
  - *Tarski (1933):* No consistent language extending arithmetic admits a global self-applicable truth predicate $\text{True}(\ulcorner\varphi\urcorner) \leftrightarrow \varphi$.
  - *Löb (1955):* For any internal provability predicate $\text{Prov}_{\mathcal{T}}$ satisfying Hilbert–Bernays–Löb derivability conditions, $\mathcal{T} \vdash \big(\text{Prov}_{\mathcal{T}}(\ulcorner\varphi\urcorner) \to \varphi\big) \implies \mathcal{T} \vdash \varphi$.
- **How Unstratified Reflection Collapses:** If Channel IV attempted to compile a *universal self-reflection tactic* over the entire language $\mathcal{L}_t$ inside $\mathcal{L}_t$ itself ($\forall e : \text{Syntax}(\mathcal{L}_t),\; \text{decide}(e) = \text{true} \to \text{True}_{\mathcal{L}_t}(e)$), Tarski's liar diagonalization immediately produces inconsistency or non-totality.
- **Exact AMB Evasion (Predicative Universe Stratification):**  
  In dependent type theory with a predicative cumulative universe hierarchy $\text{Prop}, \text{Type}_0 : \text{Type}_1 : \text{Type}_2 : \cdots$:
  1. Each reflective tactic targets a **reified object-domain AST** $\text{Expr}_u : \text{Type}_u$ (e.g., polynomial ring identities, Presburger inequalities, finite group words, or quadratic Lyapunov forms over carrier types $A : \text{Type}_u$).
  2. Its denotation semantics $\llbracket \cdot \rrbracket_u : \text{Expr}_u \to \text{Prop}$ (or $\text{Type}_u$) is defined by structural recursion over $\text{Expr}_u$ at the ambient meta-level (typing the signature $(A : \text{Type}_u) \to \dots$ in $\text{Type}_{u+1}$).
  3. The soundness theorem $\theta_{\text{refl}} : \forall (e : \text{Expr}_u),\; \text{decide}_u(e) = \text{true} \to \llbracket e \rrbracket_u$ does **not** quantify over $\mathcal{L}_t$'s own global syntax or provability predicate $\text{Prov}_{\mathcal{T}_t}$. Diagonal self-application is syntactically ill-typed ($\text{Type}_{u+1} \not\le \text{Type}_u$), evading both Tarski's paradox and Löb's collapse while still collapsing infinite classes of object-level proof trees into $O(1)$ kernel reduction (`rfl`).
