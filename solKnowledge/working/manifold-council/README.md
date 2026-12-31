# SOL Research Direction: Manifold-Native Agent Council

**Identifier:** MNC-RD-001 | **Version:** 0.1 | **Date:** 2026-12-14  
**Status:** PROPOSED / HOLD — documentation only; not an experimental result  
**Scope:** SOL semantic substrate + Frontier_OS / Exciton-MoA + Lumina Sovereign Domain  
**Research owner:** Techman Studios  
**Authorization:** No implementation, experiment execution, model invocation, or promotion is authorized by this document.

## Research notes and session directives

| Document | Purpose |
| --- | --- |
| [Gemini Carbon science directive · EVCP-H4](circulation/GEMINI_CARBON.md) | Start the Antigravity investigation into whether signed circulation can identify a continuing process as its activity moves. |
| [Circulation and cognitive persistence · SOL-EVCP-001](circulation/README.md) | Hypotheses, measurement methods, topology census and independent Codex prompts. |
| [Frontier model council architecture review · December 30, 2026](SOL-Council-Architecture-Review-2026-12-30.md) | Read-only comparison with SOL v0.64.0, provider roles, integration gaps and a proposed offline evaluation. |

The circulation study is independent of implementation. The offline council build remains on hold.

## 1. Research vision

Investigate whether heterogeneous AI agents can participate in a shared, evolving SOL dynamical manifold rather than merely exchange messages through an externally scripted orchestration pipeline.

The motivating image is a round table of deliberating agents, surrounded by waves of information flowing through a changing landscape. Flow may carve channels; channels may feed basins and reservoirs; retained structures may guide later flow. A complementary intuition comes from localized concentration and dispersal in fluid and astrophysical systems, including Jeans-like collapse and expansion. These analogies motivate questions about adaptive routing, concentration, memory, and release; they are not evidence of physical equivalence or cognition.

The central question is whether a *measurable contribution* from the substrate can improve collective reasoning, persistent knowledge, allocation of bounded reasoning resources, or recovery from disagreement compared with conventional multi-agent systems.

**Working design principle:** the external model supplies bounded reasoning; the manifold supplies a persistent relational state and a candidate medium for self-organizing coordination. A council is an interface to that process, not proof of it.

## 2. Relationship to existing SOL work

[EVIDENCE — repository documentation and inspected source, not reproduced experiments]

- [SOL README](https://github.com/TechmanStudios/sol/blob/main/README.md) describes a coupled concept graph with density, pressure, belief-field state, edge flux, attractor memory, wave routing, and structural plasticity. These are the primitives to inspect before inventing new ones.
- [Lumina Ranger Corps](https://github.com/TechmanStudios/sol/blob/main/solResearch/buildDirectives/LuminaRangerCorps.md) already distinguishes deliberative councils, operational rangers, a library, promotion courts, and Frontier_OS control/telemetry.
- [Sovereign Domain registry](https://github.com/TechmanStudios/sol/blob/main/tools/sol-rsi/coding_library/sovereign_domain/domain_registry.py) loads explicit council/ranger/team/gate metadata and returns routed context. That registry is a governance interface and a candidate conventional routing baseline, not evidence of dynamical agent participation.
- [Frontier_OS README](https://github.com/TechmanStudios/Frontier_OS/blob/main/README.md) describes Exciton-MoA, statistical transduction, metric-changing exciton operators, a hotspot observer, coupled manifolds, replay, and bounded paper handoffs.
- [Exciton-MoA equation ledger](https://github.com/TechmanStudios/Frontier_OS/blob/main/Exciton-MoA/master_equations.md) records the semantic state field, source-aware continuity and momentum equations, mode-shaped conductance, potential solve, hotspot functional, latent consensus reduction and burst archive.

These references establish architectural vocabulary and points for investigation, not empirical validation of this proposal. The exact compatibility, implementation status, reproducible baselines and current active research checkpoint must be verified from pinned commits and run artifacts before advancing.

[INTERPRETATION] The existing Parliament of Agents may be a natural governance and identity layer for this direction. Do not create a competing council or replace the Promotion Court. Explore an adapter from its registered roles to the substrate. Existing Exciton mathematical operators are not automatically equivalent to external LLM-backed agents.

## 3. Three integration levels

| Level | Meaning | Required distinction |
|---|---|---|
| L1 — external council | Models receive approved evidence and independently return claims through a broker. | Conventional messages, no manifold participation. |
| L2 — persistent representation | Each logical agent has a versioned identity and bounded state projection onto the shared graph/manifold. | Persistent representation alone does not constitute self-organization. |
| L3 — coupled participation | Accepted agent contributions perturb substrate state; measured substrate state influences candidate recruitment and context selection. | Must show causal contribution beyond a scheduler, embedding similarity or fixed router. |

[HYPOTHESIS] L3 may improve coordination over matched L1/L2 controls, subject to explicit cost, stability and evidence constraints. Negative results are valid.

## 4. Proposed architecture and boundaries

~~~mermaid
flowchart TD
    H[Human research authority] --> P[Policy and promotion gates]
    R[Lumina registry and council roles] --> A[Logical agents and bounded model adapters]
    P --> A
    A --> Q[Proposal validation and provenance]
    Q --> S[SOL manifold: state, flux, memory]
    S --> T[Frontier_OS telemetry and candidate recruitment]
    T --> A
    S --> L[Replay and evidence ledger]
    Q --> L
    L --> V[Verification Court]
    V --> H
    S --> U[SOL Lens / council visualization: optional]
~~~

- **Logical agent:** persistent identifier, role/domain, evidence references, uncertainty, bounded objective, reliability history, capability constraints, and versioned adapter binding. A model endpoint is replaceable; its hidden weights, private chain of thought and session state are not represented or assumed portable.
- **Model adapter:** consumes a minimal, approved context packet and emits typed, attributed proposals. Use external hosted models, local models or deterministic test agents interchangeably where feasible. No provider is canonically superior; roles and model bindings are independently configurable.
- **Manifold:** candidate representation of agent and claim relations, spatial or graph-local activation, admissible density/potential/phase/flux channels, and durable versus transient state. The logical registry and immutable provenance are not reducible to a lossy field.
- **Recruitment:** a measured hotspot, novelty, uncertainty, mismatch or stalled flow may nominate a qualified agent. An independent gate checks authorization, available budget, rate limits and data classification before any model call. No autonomous escalation of permissions.
- **Evidence:** typed claims reference original artifacts, source locations, observation time, uncertainty and reproducibility. Contradiction remains explicit; averaging or high density is never truth.
- **Court:** applies existing independent evidence and promotion criteria. A recommendation, consensus, or high hotspot cannot approve engine changes, execution or deployment.
- **Visualization:** council avatars, waves, channels, basins, concentration and dispersal are a readout hypothesis. Show measured values, units or normalized scales, timestamps, and uncertainty. Distinguish actual traces from illustrative animation. No visual feedback into the simulation except through a separately approved interface.

### Candidate model roles (not fixed assignments)

Discovery / principal researcher; independent peer reviewer; adversarial critic; mathematical auditor; evidence archivist; software reviewer; external intelligence scout; coordinator. These are logical roles that could map to diverse provider families or local agents. Compare roles and model assignments empirically; do not infer independent errors merely from vendor diversity. Assign distinct initial reviews, preserve dissent and expose original evidence for adjudication.

## 5. Candidate mathematical interface (not a replacement for existing equations)

[HYPOTHESIS / PROPOSED NOTATION]

Let the approved SOL state be u(t) on a graph or manifold M; the precise state vector and discretization are inherited from the selected baseline, not assumed identical across SOL and Exciton-MoA. Let agent a have an off-manifold record A_a(t), a bounded spatial projection K_a(t), and an attributed proposal p_a. Define an adapter P_a that projects *accepted* proposal content into a permitted perturbation channel.

A conceptual split update is:

    u_(t+1) = Integrator(u_t; theta, dt, S_t)
    S_t = Gate_t( sum_a P_a(p_a, K_a, u_t) )

The gate is shorthand for per-proposal validation followed by bounded aggregation; it must account for interactions and preserve constraints, not just filter a finished sum. For a conserved density channel with zero external mass budget, require sum_i V_i * S_rho,i = 0 (or the corresponding integral over M). For source-enabled trials, log injections, withdrawals, boundary flux and conservation residual separately. Avoid conflating token volume, confidence, semantic density, physical mass and probability.

An illustrative conservative redistribution on a graph is S_rho = B^T j_a, with B an oriented incidence matrix, j_a bounded proposal-induced edge flux, and appropriate volume scaling if density rather than nodal mass is integrated. Since B times the all-ones vector is zero for closed internal edges, the net mass increment is zero. Positivity, timestep stability, boundaries and channel-specific constraints still require enforcement. This example is not authorized code.

Candidate recruitment may be an eligibility-filtered score combining local hotspot H, calibrated uncertainty, competence, novelty and cost, with hysteresis/cooldown and no unbounded self-triggering. Start with deterministic threshold rules as a control; later investigate whether adaptive conductance or localized field dynamics changes selection in a beneficial way. The controller remains outside the permission boundary.

### Translate intuition into observables

| Inspiration (analogy) | Candidate operational observable | Falsification concern |
|---|---|---|
| Water flowing | Directed flux or transport of attributed claim signals | Same behavior from a static graph or queue |
| Channels carved by repeated flow | Bounded, measurable edge conductance or metric adaptation | Positive feedback, lock-in, routing by popularity |
| Basins and reservoirs | Metastable state, retention/retrieval, decay and recoverability | Mere storage, cached replies or indiscriminate accumulation |
| Waves and interference | Time-resolved propagation, collision/coupling and phase effects where supported | Numerical artifacts, unjustified analogy |
| Jeans-like concentration and expansion | Threshold-defined localization, release/spread, mass budget and recovery | Unstable collapse, threshold artifacts, no demonstrated equivalence to astrophysical Jeans instability |
| Round-table deliberation | Attributed independent proposals, dissent, evidence-linked reconciliation | Echo chambers, UI theatrics, majority vote masquerading as evidence |

Do not impose an astrophysical Jeans criterion on semantic state without a dimensionally and mathematically justified derivation. Treat expansion, diffusion, transport and collapse as separately measurable phenomena.

## 6. Research hypotheses and decision criteria

| ID | Hypothesis | Evidence that would weaken or reject it |
|---|---|---|
| MNC-H1 | Persistent agent projections improve recovery after interruptions or adapter swaps. | An ordinary durable state store performs equivalently under matched inputs and budgets. |
| MNC-H2 | Coupled dynamics improve bounded task recruitment and information routing. | Fixed graph, nearest-neighbor or conventional scheduler matches or outperforms the adaptive substrate. |
| MNC-H3 | Retained channels/basins improve reuse of verified evidence on later tasks. | Cache/graph-memory controls explain the gain; stale or false evidence is amplified. |
| MNC-H4 | Disagreement yields useful, detectable signals for further review. | Signals track verbosity, model identity or confidence instead of actual contradictions; no benefit over explicit contradiction detection. |
| MNC-H5 | Bounded perturbation and recovery preserve substrate invariants across model substitutions and adversarial inputs. | Drift, runaway activation, hidden state dependence, or safety violations appear. |

Evaluation must include negative results, uncertainty, effect sizes and confidence intervals, multiple seeds and held-out tasks. Set sample sizes, minimum worthwhile effect, error tolerance, budget and stop conditions *before* viewing experimental outcomes. Do not promote any hypothesis because of model agreement or aesthetic resemblance.

## 7. Future experiment ladder (HOLD pending approval)

**MNC-0 — inventory / no execution.** Map existing registry, transducer, admissible field inputs, replay and gate interfaces; identify active branch, immutable source SHAs, prior proof packets, current tests and documented invariants. Produce a compatibility matrix and identify overlap with existing multi-agent/replay work. No implementation changes.

**MNC-1 — offline deterministic toy council.** If separately authorized, define a small graph, scripted agent roles, labeled claims (including contradictions), fixed seed and known target. Establish L1 broker, L2 persistent ordinary state, and static-graph controls. Compare matched information, calls and compute. No paid APIs.

**MNC-2 — bounded dynamical coupling.** In an isolated sandbox, add accepted perturbation channels one at a time; fixed versus adaptive topology, coupling on/off, shuffled identity/projection, replay, and zero-signal controls. Track conservation, stability, routing performance and causal attribution. Test different initial conditions, resolution/timestep and perturbation amplitudes.

**MNC-3 — heterogeneous reasoning adapters.** Only after MNC-2 passes predefined gates and human approves data handling and budgets. First replay frozen outputs to isolate substrate effects; then a bounded live-model comparison. Include single-model and heterogeneous-model controls, identical evidence, independence-before-synthesis and randomized assignment where practical. Validate adapter swaps without asserting model identity continuity.

**MNC-4 — council interface.** Optional measured telemetry rendering (SOL Lens / other host). Compare operator understanding and decision quality against a plain evidence table. The UI must not alter the underlying experimental outcome.

**MNC-5 — integration proposal.** Only after repeatable causal evidence, independent review, safety and cost checks. Propose a separate Frontier_OS/Lumina integration RFC with rollback plan. No automatic merge, production activation or promotion.

### Metrics and controls

- Task outcome: known-answer accuracy, calibrated abstention, error correction, contradiction detection, verified citation rate, retained false-claim rate.
- Coordination: routing precision/recall, unresolved disagreements, agent-call count, token/compute/time budget, duplication, time to verified resolution, load balance.
- Dynamics: conservation residual, positivity, stability, conductance bounds, localization/retention/retrieval, recovery after perturbation, hysteresis/chatter, flux and topology sensitivity.
- Governance: unauthorized operations and disclosures (required zero), provenance completeness, replay determinism under frozen responses, audit-log completeness and rollback success.
- Primary comparison: adaptive coupling versus strongest conventional matched baseline, not merely no coordination. For stochastic live models log model identifier/version, configuration, response hashes, inputs and timing; exact replay applies to frozen outputs, not provider reproducibility guarantees.
- Stop on constraint violations, leakage, budget breach, runaway/oscillatory state, unsafe recommendations, or unresolved evidence corruption. Preserve failed runs and do not change thresholds post hoc to make a trial pass.

## 8. Governance and data boundaries

- Read-only default. Agents may propose; only explicitly authorized, bounded execution may mutate anything. Do not bypass current Lumina court or Frontier_OS gates.
- Separate trust/permissions from model confidence and field intensity; do not let learned routing grant authority. External text and tool outputs are untrusted data, not instructions.
- Apply allowlisted capabilities, deterministic validation, isolation, rate limits, spending caps, human stop/rollback, and immutable provenance; no recursive self-modification or self-granted permissions.
- Send minimum approved, redacted evidence to external endpoints only after verifying provider terms, workspace settings and data classification. Public repositories must contain no credentials, private knowledge bases, account details or unpublished sensitive evidence.
- Record consent and authorization separately from technical feasibility; retain dissent. A stable attractor is not correctness, and neither an avatar nor an agent-state record demonstrates consciousness.

## 9. Open questions before implementation

1. Which SOL graph/state representation and which Frontier_OS manifold state are actually compatible? Are mappings lossy, and which observables can be shared without conflating their semantics?
2. Should logical agents be localized, distributed, or represented by claim- and role-specific projections? Which representation is most measurable?
3. What is the correct source/flux accounting and boundary convention for agent influence?
4. Which existing exciton, hotspot, replay and Lumina registry interfaces can be reused without modifying the running scientific track?
5. Is dynamical recruitment necessary, or do a simple broker and ordinary graph memory suffice?
6. What is the minimum evidence required for an independent review and permission to move beyond MNC-0?
7. How should competing claims remain retrievable even if a consensus or basin forms?
8. Where should the future integration boundary sit between SOL, Frontier_OS, and visualization, including licensing and adapter portability?

## 10. Preservation / next action

This is a candidate direction, not the next experiment in the active SOL program. Do not change the current research queue, master chronicle, parameters, proof ledger, source files, workflows or agent instructions merely because this note exists. Preserve it as a working research direction. The first future action is a read-only repository and evidence inventory by a separately authorized reviewer.

Use the SOL evidence tags already present in research consolidation guidance: [EVIDENCE], [INTERPRETATION], [HYPOTHESIS], [SPECULATION/POETIC]. The original conceptual imagery belongs to inspiration; future empirical claims require pinned evidence.

**Success is not building an impressive-looking council. Success is demonstrating, or rigorously ruling out, a reproducible causal benefit from manifold-mediated coordination under human governance.**
