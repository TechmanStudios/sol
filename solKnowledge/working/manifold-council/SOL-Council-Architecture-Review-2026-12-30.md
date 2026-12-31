# SOL’s frontier model council

**Techman Studios · Independent architecture review · December 30, 2026**  
Companion to [MNC-RD-001](https://github.com/TechmanStudios/sol/blob/2bca264e4247749906f533b28aa39760816ec8d4/solKnowledge/working/manifold-council/README.md) and [SOL-EVCP-001](https://github.com/TechmanStudios/sol/blob/2bca264e4247749906f533b28aa39760816ec8d4/solKnowledge/working/manifold-council/circulation/README.md). The research proposal remains on hold. This review covers source and archived records. It introduces no changes to the research queue, repositories or runtime.

## Decision

Give SOL ownership of the **open question**. Give the council member a temporary assignment to resolve one part of it. An assignment can expire, change providers or finish while SOL retains the question, evidence, dissent and next test.

The first useful demonstration would be a handoff. Carbon proposes an explanation. SOL detects a conflict and asks for a specific piece of evidence. Astra examines that evidence independently. Carbon then becomes unavailable. A replacement must pick up the unresolved issue, identify the correct next test and preserve an earlier dissenting result. A conventional database-backed agent gets the same opportunity. This separates the engineering value of continuity from the scientific question of whether the manifold helps.

**Recommendation** — Review the offline MNC-1 exercise described below. Keep live multi-provider execution, production actions and physics changes on hold. Three issues deserve attention first.

1. The companion pins an older SOL revision. The current two-cycle kernel will reject a direct engine substitution.
2. The specialist demo can reconcile incompatible answers without checking their absolute feasibility.
3. The proof workflow explicitly restricts its live backend to two Gemini models. Preserve that baseline and add a separate experimental provider interface.

## 1. What the repositories establish

| Component | Evidence | Use in the council |
| --- | --- | --- |
| Council design | The [December 14 proposal](https://github.com/TechmanStudios/sol/blob/2bca264e4247749906f533b28aa39760816ec8d4/solKnowledge/working/manifold-council/README.md#L33-L71) distinguishes an external council, persistent agent representations and two-way coupling. Provider assignments are open. | Keep a logical role stable across changing model bindings. Record each substitution. |
| Existing agent identities | [Lumina’s registry](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-rsi/coding_library/sovereign_domain/agent_registry.json) lists five councils and guilds. [SovereignDomain.route](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-rsi/coding_library/sovereign_domain/domain_registry.py#L75-L137) returns context and gate metadata. | Resolve a role and its scope here. Add an explicit binding from role to an approved model. Missing gate data must block promotion. |
| Selecting a problem | [SOL Cortex](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-cortex/run_loop.py#L146-L189) can rank up to five candidate gaps using an engine probe. [The session loop](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-cortex/run_loop.py#L329-L363) can enrich a selected gap with memory. | Observe the selected gap before hypothesis generation. Record what a conventional priority queue would have chosen. |
| Gemini companion | The [companion runner](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/scripts/run_sol_companion.py#L595-L641) loads SOL’s Gemini client, selects a tool surface and passes calls to a sandbox. [The gateway](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/csm_domain.py#L477-L529) already exposes `sol_csm_domain_step`. | Retain a SOL-owned interface. Have each vendor adapter submit a proposal through a narrow validation step. |
| Specialist team | [The ADK hierarchy](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/adk_synergy.py#L1343-L1407) assigns power, structures and guidance in parallel. The [synthesizer and critic](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/adk_synergy.py#L1478-L1498) use the same model reference. | Bind by role per episode. Preserve blind first answers before sharing critiques. Compare five roles on one model against mixed providers. |
| Proof generation | [The AMB backend](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-amb/sol_amb/llm_synthesizer.py#L56-L173) recognizes Carbon and Neon, maps unknown overrides to an existing slot and checks returned model names after a call. [Replay and zero-call backends](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-amb/sol_amb/llm_synthesizer.py#L176-L251) exist. | Reject an unknown binding before dispatch. Keep AMB intact. Reuse the proposal shape and offline test pattern outside its Gemini-only path. |
| Dynamics | [SOL](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-core/sol_engine.py#L1343-L1373) exposes injection, snapshots, restoration and node state. [Frontier_OS](https://github.com/TechmanStudios/Frontier_OS/blob/26e8ee2e99b3d472499c622bb17783b07e9be4db/Exciton-MoA/teleMetry/telemetry.py#L129-L170) computes local hotspot signals and [archives bursts](https://github.com/TechmanStudios/Frontier_OS/blob/26e8ee2e99b3d472499c622bb17783b07e9be4db/Exciton-MoA/teleMetry/telemetry.py#L265-L306). | Test whether a hotspot predicts a useful specialist request. A field value cannot authorize a call. Keep SOL node identities and Frontier_OS coordinates separate until their mapping is tested. |
| Governance | [KΩ](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-decide/sol_decide/interop/k_omega_kernel.py#L9-L30) defines a two-cycle boundary. [The ADK plugin](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/adk_synergy.py#L766-L772) denies production authority. [Level 50](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-rsi/coding_library/sovereign_domain/promotion_gates.json#L278-L292) retains production restrictions. | Preserve the original claim and the independent verifier’s result. Only an authorized review can promote a change. |

**Names.** The [December 9 research note](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/RESEARCH_NOTE_CONTINUOUS_SEMANTIC_MANIFOLD_DOMAIN_AND_OMEGA_CSM_LAW.md#L20-L44) calls the domain the Continuous Semantic Manifold (CSM) and its four-stage law Ω_CSM. KΩ is the two-cycle boundary kernel. The separate [AMB track](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/amb_validation/06_live_gemini4_synthesis_benchmark.md#L12-L16) is Autopoietic Mathematical Bootstrapping. These are plausible matches for the recalled acronym. The reviewed council note does not establish a fixed provider roster or a canonical SSA implementation.

## 2. Two integration checks that change the build order

### Check the engine revision before adding providers

The [sol-systems tree](https://github.com/TechmanStudios/sol-systems/tree/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10) pins [SOL 86ef5035](https://github.com/TechmanStudios/sol/blob/86ef503505032c89ddc3e0d51153a5f99f032382/tools/sol-core/sol_engine.py) and [Frontier_OS cbbe500a](https://github.com/TechmanStudios/Frontier_OS/blob/cbbe500a7bbb46b8219bc5afaa189a578c91dd4d/Exciton-MoA/teleMetry/telemetry.py). SOL [v0.64.0](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/amb_validation/20_omega_csm_pcc_and_depth7_autonomous_soc.md#L1-L20) is [343 commits ahead of that SOL pin](https://github.com/TechmanStudios/sol/compare/86ef503505032c89ddc3e0d51153a5f99f032382...53b36697dc8acd071272f719055e9bf4b3e8f5fd). The [older registry](https://github.com/TechmanStudios/sol/blob/86ef503505032c89ddc3e0d51153a5f99f032382/csm/backends.py#L382-L403) has three compute backends. The [newer registry](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/csm/backends.py#L509-L529) keeps those defaults and adds opt-in Lean-PCC. These entries run computations. Model providers belong in a different registry.

I independently recomputed LF-normalized SHA-256 values from the two engine source files and checked the source blobs against GitHub. The [KΩ constant and comparison](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-decide/sol_decide/interop/k_omega_kernel.py#L69-L117) require the first digest. [KΩ execution](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-decide/sol_decide/interop/k_omega_kernel.py#L1016-L1030) enables that check before calling a plugin.

| Source | SHA-256 of sol_engine.py |
| --- | --- |
| [Companion pin](https://github.com/TechmanStudios/sol/blob/86ef503505032c89ddc3e0d51153a5f99f032382/tools/sol-core/sol_engine.py) | `bbe503b8706990168a33705a6a8ef00d078c8f8df5d708959b45f9a7aec1601e` |
| [SOL v0.64.0](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-core/sol_engine.py) | `a0330418ffe7e728e7038becd73cf676860f1701294dde6c86907c6d880af72f` |

A direct replacement would stop at the integrity check on that path. The original pinned configuration matches. Preserve the original checkout as the reference, compare the same fixtures against the newer engine in isolation, then review any new version-specific manifest with parity evidence. A changed digest establishes a file difference. Numerical equivalence remains untested here.

### Test the case where every member agrees and every member is wrong

[Session 14](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/docs/companion_sessions/2026-12-09_session_14_google_adk_csm_synergy_live_exercise.md#L9-L20) sets a 12 MW ceiling. In the [ADK arbitrator](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/adk_synergy.py#L969-L1038), reconciliation replaces three proposals with their mean and removes the loop offset. The difference operator then returns zero for **any common finite value in the normal operating range**. In the [eligibility branch](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/adk_synergy.py#L1094-L1114), a separate 12 MW ceiling check is absent. These predictions follow from reading the code. They are proposed regression fixtures.

| Submitted MW | Reconciled MW | What the council should do |
| --- | --- | --- |
| 12, 12, 12 | 12 | Accept the power limit if the inputs are valid. Check all other constraints separately. |
| 18.5, 18.5, 18.5 | 18.5 | Quarantine the result. All three agree on a 6.5 MW overload. |
| 18.5, 9, 8.5 | 12 | Preserve the original outlier. Require a justified revision before attributing agreement to all three. |
| Missing, 12, 12 | Defaulting can yield 12 | Record an abstention or missing evidence. Never invent a valid measurement. |
| 12, 12, 12 after the ceiling falls to 10 | 12 | Invalidate the previous repair and re-evaluate the new constraint. |

Keep separate fields for **agreement**, **constraint satisfaction**, **evidence quality** and **execution authority**. Validate the original claims and any proposed joint solution. On the formal side, a useful next Lean goal would state that eligibility implies every applicable hard limit holds, including after memory restoration. [The existing three-cycle theorem](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/amb_validation/lean/AMB/SOLOmegaCSMAndDepth7SoC.lean#L75-L105) concerns consistency of differences. It cannot establish the truth of a shared absolute value.

The [current prompts](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/adk_synergy.py#L1351-L1371) supply 12 MW and the expected reconciliation flag. The [wave routine](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/adk_synergy.py#L243-L282) also applies a programmed attenuation factor during repair. Use these as reproducibility fixtures. Remove answer hints from discovery tests, and measure any claimed emergent behavior independently of those programmed steps.

## 3. Connect four providers through one proposal format

**Proposed placement.** Put a provider-neutral council module beside the CSM gateway in `sol-continuum`. In the ADK experiment, replace the single `model_ref` with a binding for each role. Keep provider-specific transports in SOL-LLM and the current proof runner on its original path. Give the first live candidate read-only evidence and no tools. The provider assignments below are hypotheses for a crossover test.

| Candidate | Initial responsibility | What would earn continued use |
| --- | --- | --- |
| Gemini Carbon | Lead scientist, hypothesis and Lean candidate generation | More independently verified results at an agreed cost |
| Gemini Neon | Existing counterexample-search comparator | Reproducible failures caught before synthesis |
| OpenAI GPT-6.3 Astra | Independent audit of the claim, proof scope and code | Additional genuine defects caught, with few false alarms |
| Grok | Competing explanations and attempted falsification | Distinct, checkable counterexamples missed by the existing pair |
| Claude, later | Independent methods review and replication plan | A second reviewer can reproduce the result from the supplied evidence |

Rotate reviewer roles on held-out tasks. Give each reviewer the same approved evidence, hide other verdicts initially, then ask for a targeted response to any unresolved difference. Compare error overlap, including cases where all members fail together. The first additional binding worth testing is **Astra reviewing Carbon and Neon’s completed work**, with no change to the live Gemini pipeline.

### Proposed control flow

```mermaid
flowchart TD
  A["SOL task record and CSM observations"] --> B{"Is a new review useful?"}
  B -->|No| C["Keep evidence and pause"]
  B -->|Yes| D["Check role, data access and remaining budget"]
  D -->|Denied| C
  D -->|Approved| E["Request independent proposals from selected models"]
  E --> F["Check sources, hard limits and applicable proofs"]
  F -->|Conflict| G["Record dissent and the next test"]
  G --> A
  F -->|Verified| H["Submit evidence to the existing court"]
  H --> I["Record the disposition and retire the assignment"]
```

Only a validated event may enter a proposed CSM projection. For the first comparison, keep the scientific engine unchanged and log proposed projections separately. In a later isolated coupling test, measure source and withdrawal terms, conservation error, positivity and restoration. Replay a frozen episode if a change violates an invariant, and keep the failed trace.

**Interface.** Each adapter receives the same permitted question and returns data SOL can check. The official [Gemini](https://ai.google.dev/gemini-api/docs/structured-output), [OpenAI](https://developers.openai.com/api/docs/guides/structured-outputs), [Grok](https://docs.x.ai/developers/model-capabilities/text/structured-outputs) and [Claude](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) APIs support structured outputs on compatible models. Use a small common schema and validate it locally. [OpenAI Responses](https://developers.openai.com/api/docs/guides/migrate-to-responses) is a suitable starting point for Astra. Test each provider’s supported schema, version, timeout and refusal behavior before enabling it.

| Owned by | Minimum record |
| --- | --- |
| SOL | Stable question ID, role ID, constraint revision, evidence references, permitted context, unresolved alternatives, next test and stopping rule |
| Provider adapter | Requested and actual provider/model, prompt version, attempt ID, time, usage, cost, outcome and raw response reference under access controls |
| Model | Claim, cited evidence, assumptions, proposed falsifier, uncertainty, dissent or abstention |
| Independent verifier | Checked constraints, evidence validity, proof or test receipt, open objections, eligibility and reason |

The [current slots](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-llm/models.json#L31-L72) all point to Gemini. [Provider configuration](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-llm/models.json#L4-L30) includes OpenAI and Anthropic, while [Grok appears in a GitHub catalog](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-llm/models.json#L117-L142). The [generic client](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-llm/client.py#L1047-L1096) creates an OpenAI-compatible client. These entries alone do not establish direct cross-provider readiness. Avoid process-wide overrides for concurrent roles. Fail closed on unapproved substitution. If a reviewer falls back to the proposer, record the loss of independence.

Use redacted evidence packets with an explicit provider allowlist. Keep private corpora, credentials, unrelated project material and provider session IDs out of shared prompts. Untrusted model outputs can nominate a test. SOL checks policy, input limits, source identity and cost before any action.

## 4. Let the council expand and contract

Treat an SSA as a proposed **self-sustaining agent** whose task state SOL can maintain while no hosted model is running. Separate three measurements.

- **Active roles** count the assignments currently consuming reasoning resources. Start with one. Recruit a reviewer when there is a specific unresolved conflict or missing test. Give each assignment a bounded duration, one defined deliverable and a shared spending limit.
- **Spatial extent** measures how widely the agent’s contribution is distributed. For a separately attributed nonnegative activity vector with normalized weights pᵢ, track effective support as 1 / Σ pᵢ². It equals one on one node and ten on ten equally weighted nodes. Record zero activity separately. Never infer agent count or authority from this value.
- **Continuity** asks what survives a pause or a provider switch. Preserve the objective, rejected alternatives, evidence revisions and pending verification. Retire a role when its question closes. Reopen it only for changed evidence or a newly observed conflict. If no useful test remains, retain the disagreement and stop.

A provider can disappear while its task persists. A much stronger claim would be that SOL maintains a task-relevant process through its own dynamics. The [EVCP-H4 study](https://github.com/TechmanStudios/sol/blob/2bca264e4247749906f533b28aa39760816ec8d4/solKnowledge/working/manifold-council/circulation/README.md#L75-L97) distinguishes uninterrupted persistence from reconstruction after a cue. Test these separately. A database restore demonstrates recovery. To show a dynamical contribution, identify which of several matched histories continued and whether that information improves the next decision.

[Session 14B](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/docs/companion_sessions/2026-12-09_session_14_google_adk_csm_synergy_live_exercise.md#L32-L40) reported a warm-start reduction from two loops to one in a repeated task. The [memory service](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/adk_synergy.py#L487-L500) holds records in memory. The [witness](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/adk_synergy.py#L531-L546) is derived from a previous session and lesson, and [recall](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/sol-continuum/sol_continuum/adk_synergy.py#L1521-L1546) selects a witness from prior memories. Recheck its applicability against the current case, limits, evidence version and verifier before allowing it to suppress a review. Test restart recovery separately.

## 5. Proposed evaluation sequence

### MNC-1 · Offline readiness

Use scripted responses and a zero-network guard. Freeze an answer key with valid, contradictory, stale, missing and infeasible cases. Include the table above and a handoff in which the first provider disappears after a dissent is filed. Supply no hidden answer in the prompts. Check the same conditions with and without an earlier stored lesson.

Require every hard violation in this fixture set to be blocked, every valid control to remain resolvable, all dissent and evidence references to survive the handoff, and frozen replay to reproduce the decision. Require zero external calls, unauthorized writes and authority grants. These are engineering gates. Passing them says nothing yet about comparative reasoning performance.

### MNC-2 · Does SOL choose the right next question?

Give each case several plausible open issues and a limited number of evidence requests. Each request reveals a predetermined fact at a fixed cost. Hold the available facts, requests, verification rules, initial state and compute ceiling constant. Make the ranking consequential by limiting how many requests each system can afford.

| Comparison | What it isolates |
| --- | --- |
| Single reviewer with a second pass and a conventional broker | Value of distributing the work |
| Ordinary persistent task store and a static graph router | Value of memory and graph structure |
| Explicit constraint checker with priority routing | Whether a simpler deterministic method already solves the problem |
| SOL-ranked gaps with frozen responses | Value of selecting the next question from dynamics |
| Same method with shuffled signals, disabled coupling or erased field state | Whether correct state alignment matters |

Measure the fraction of cases correctly resolved within budget, including justified abstentions. Track false approvals, missed conflicts, correct handoffs, useful requests, latency and actual cost. Include sequential proof-repair tasks as well as separable reviews. [Google Research’s 180-configuration study](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/) found that the effect of adding agents depended on task structure.

Before looking at held-out results, choose the minimum worthwhile improvement, sample size, independent case families and uncertainty procedure. Compare against the strongest baseline selected on development data. Use paired differences with intervals clustered by case family. If the gain vanishes after matching the evidence budget or survives signal shuffling unchanged, withhold a claim of manifold-mediated coordination. Stop for drift, non-reproducibility, lost dissent, runaway recruitment or a hard-limit breach.

### MNC-3 · Live comparison only after the offline checks pass

Begin with frozen evidence and one independent Astra audit. Compare Carbon plus Neon against a same-budget second Gemini review and a mixed-provider review. Add Grok and then Claude only where their marginal error detection justifies the added cost. Pre-authorize the allowed data and total spend. Reserve budget before concurrent calls, settle each attempt, cap retries and stop if cost is unknown.

**Why count attempts?** The [v0.64.0 report](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/amb_validation/20_omega_csm_pcc_and_depth7_autonomous_soc.md#L25-L33) and [mission receipts](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/data/rsi/amb_omega_csm_depth7_soc_pcc.json#L1-L17) record ten calls totaling USD 0.415335 across four retained missions. The [14 ledger entries added in the same commit](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/data/rsi/llm_cost_ledger.jsonl#L621-L634) sum to USD 0.667376. The difference is four calls and USD 0.252041. [The summary writer](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-amb/sol_amb/omega_csm_and_depth7_soc_pcc.py#L1318-L1368) sums retained receipts and supports resume. The ledger has no per-mission key to establish why the four entries differ. These are recorded estimates with different scopes. Neither is a verified provider invoice.

## Evidence boundaries

The source links above pin the [council branch](https://github.com/TechmanStudios/sol/blob/2bca264e4247749906f533b28aa39760816ec8d4/solKnowledge/working/manifold-council/README.md), [SOL v0.64.0](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/data/rsi/amb_omega_csm_depth7_soc_pcc.json), [sol-systems](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/RESEARCH_NOTE_CONTINUOUS_SEMANTIC_MANIFOLD_DOMAIN_AND_OMEGA_CSM_LAW.md) and [Frontier_OS telemetry](https://github.com/TechmanStudios/Frontier_OS/blob/26e8ee2e99b3d472499c622bb17783b07e9be4db/Exciton-MoA/teleMetry/telemetry.py). The reviewed [offline ADK tests](https://github.com/TechmanStudios/sol-systems/blob/497ad43edd26b7d8f3a492a0bfe1aa4787cfee10/tests/test_google_adk_csm_synergy.py#L92-L131) and [backend compatibility tests](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-amb/tests/test_omega_csm_and_depth7_soc.py#L106-L130) are useful starting points. No repository code, simulations, live council calls or Lean builds were run for this review. Local Antigravity changes, account entitlements, live pricing and any separate provider-specific notebook remain unverified. No production change is proposed.
