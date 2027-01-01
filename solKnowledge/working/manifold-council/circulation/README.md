# Emergent circulation and cognitive persistence in SOL

**SOL-EVCP-001 · Research direction 0.2 · Techman Studios · 2026-12-29**  
**Status** — Cloud observation complete. Independent replication pending. Observation only.

[EVIDENCE] The [cloud result](CLOUD_RESULTS.md) found **zero directed loops in 200 post-input frames** of the default Python example. The gain-weighted component outside the triangle span reversed direction on successive steps. See the [replication handoff](EVCP_HANDOFF.json) for revision, protocol and measurements.

**Can SOL retain information in the way activity moves, even after the density pattern that started it has changed?** Look for the same signed flow around a region after an input ends. Then test whether that flow helps predict what SOL does next when density alone gives an incomplete answer.

This study accompanies [MNC-RD-001](../README.md). It has a narrower scope. It leaves the council proposal on hold and changes no physics, model, agent, benchmark, governance record or active work queue.

[Gemini Carbon science directive · EVCP-H4](GEMINI_CARBON.md) · [Graph census and reproduction](TOPOLOGY.md) · [Cloud prompt](CODEX_CLOUD.md) · [Local prompt](CODEX_LOCAL.md)

## 1. What might persist?

[SPECULATION/POETIC] A whirlpool keeps its shape while the water passes through. If SOL can sustain a recognizable pattern while its contents change, the pattern could carry state. A future agent might be able to use that state to keep track of an unfinished task.

| Intuition | First observable | What would weaken the interpretation? |
| --- | --- | --- |
| Condensation could store context | Concentration of density and stability of a basin | Density alone predicts all subsequent behavior |
| Circulation could maintain context in motion | Direction, strength and lifetime of a cycle component after input ends | The signal follows a phase gate, decays like the flux filter or vanishes after weighting |
| Synchronization could coordinate regions | Reproducible lag between separated flow patterns | Shared stimulus or the engine clock explains the alignment |
| [Identity through persistence](#5-identity-through-persistence) could preserve a distinguishable process as its state changes | Match a pattern to its own later continuation among plausible alternatives | Fixed carriers, reloaded memory, an external controller or the shared clock explain the match |

[HYPOTHESIS] The strongest early result would be two states with comparable density, pressure, phase and total activity but different directions of circulation that predict different future routes on held-out runs. Even that would establish predictive information only. Agency would require a separate demonstration of task-directed use, persistence across changes and causal value under controls.

## 2. What the existing engine gives us

[EVIDENCE] Source review used [SOL at 1d8322e8cbf0](https://github.com/TechmanStudios/sol/tree/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae). The research branch stores the proposal and contains an older Python engine. Pin the implementation actually analyzed.

| Source | Measurement implication |
| --- | --- |
| [Mathematical foundation §4.3](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/solMath_v2.tex#L168-L215) | SOL already specifies a potential-driven term and a divergence-free residual. The question is whether running systems exhibit a measurable residual. |
| [RD16](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/solArchive/MD/rd16.md#L31-L46) and [earlier loop experiment](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/data/emergent_cognition/report.md) | The printed pressure differences telescope to zero. A deliberately routed loop is a useful comparator. Check what actually ran before assigning an origin. |
| [Dashboard v3.8](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/sol_dashboard_v3_8_agentic.html#L2730-L2854) and [call site](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/sol_dashboard_v3_8_agentic.html#L3162) | Samples non-background triangles, averages absolute circulation and summarizes top nodes. Sampling can miss loops and conflate reversal with persistence. Check the graph actually loaded. |
| [Headless Python fields](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/tools/sol-core/sol_engine.py#L179-L192) and [metrics](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/tools/sol-core/sol_engine.py#L1039-L1059) | The two global vorticity values are initialized and returned. No updating assignment was found in that file. Trace backend and external writers before treating a zero as measured. |
| [Snapshot](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/tools/sol-core/sol_engine.py#L1064-L1084) and [live telemetry](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/tools/sol-core/sol_engine.py#L1286-L1301) | Ordered signed edge flux is available in memory. A snapshot needs the matching edge order. Telemetry may omit weak background edges. Neither a scalar total nor a single frame establishes a lifetime. |
| [Euler transport](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/tools/sol-core/sol_engine.py#L723-L857) | Effective pressure, conductance, tension, battery state, phase, inertia and endpoint gates all matter. A sleeping edge may retain stale flux. One-sided updates, decay and clamping complicate mass accounting. Verify RK4 and vectorized paths separately. |

**First result.** On the pinned default graph, triangle boundaries span 693 of 706 independent cycle directions. Thirteen additional four-edge loops complete the span. [The exact calculation](TOPOLOGY.md) measures a blind spot in triangle coverage. There is no dynamic finding yet.

## 3. Measure the flow without intervening

1. **Establish provenance.** Log source revision, backend, graph and edge-order hashes, node IDs, stable edge IDs, signs, masks, timestep, actual simulation time, stimulus boundaries, configuration, seed and capture stage. Split topology changes into separate epochs. Never silently zero-fill missing edges. Keep parallel channels distinct.
2. **Separate stored and transported flow.** Record signed edge state separately from edges refreshed this step and transfers accepted by both endpoints. Mark frozen edges and one-sided source or sink terms. Audit net node changes against injection, batteries, gates, decay, clipping and other known updates. If the event history is missing, label the result as stored flux only. A low net density change can coexist with high throughput.
3. **Measure ordinary and weighted circulation.** Use the same orientation as the math foundation. Each row of the edge-by-node incidence matrix $B$ is −1 at the tail and +1 at the head. Let $j$ be signed flux. Solve on each connected component with one fixed potential per component.

$$
(B^\top W B)x=B^\top j, \qquad r=j-WBx, \qquad B^\top r\approx 0.
$$

The sign of the physical potential can be absorbed into $x$. Start with $W=I$. Then repeat with verified positive effective edge gains from the same update stage. For the pinned Euler target these involve conductance, tension and diode gain, with reset gates inside the effective node pressure. Omit inactive edges explicitly from the active graph. If gains cannot be reconstructed, mark the weighted result unavailable. Never substitute an arbitrary floor for a closed edge.

$$
E_r=r^\top W^{-1}r, \qquad R=\frac{E_r}{j^\top W^{-1}j}.
$$

Report both the absolute squared norm and the fraction. Mark $R$ undefined near the numerical noise floor. Report divergence, reconstruction and weighted orthogonality errors. Unequal gains can produce a Euclidean cycle component from a pure weighted gradient. Inertia can preserve past gradients under changing gains. Neither effect establishes an independent rotational mechanism.

4. **Ask what the triangles missed.** Use the [triangle-span check](TOPOLOGY.md) to split the cycle component into a triangle component and its orthogonal remainder. Report their absolute magnitudes, signed time series and coverage. Only call the latter harmonic under an explicit choice of faces and metric. Check whether actual above-noise edge signs form a directed loop. A projected loop can be absent from the observed edge directions.
5. **Track identity.** For a fixed edge set, compare signed residuals to the last driven frame by cosine similarity, preserving reversal. For an instantaneous pulse before transport, anchor to the first above-floor post-pulse frame. Track overlap of the highest-magnitude edges, absolute amplitude, time to loss of coherence and net density drift. Report disappearance, reversals and right-censoring. Test the same region against matched alternatives. Density redistribution is a proxy for change. Establishing replacement of the original material requires tracer or provenance data.

## 4. Decision sequence

| Question | Test | Decision |
| --- | --- | --- |
| Can we measure it? | Reproduce a zero residual for a pure weighted gradient and recover a known signed cycle in analysis-only arrays. Check orientation flips, disconnected graphs, zero flux and a four-cycle without triangles. | Failed controls invalidate the affected measurement. Missing signs, timing or topology restrict the claim. |
| Is anything moving around a loop? | Compare observed flows against weight-matched gradients, inherited flux decay, a phase-matched baseline and any deliberately wired loops. Look for directed support as well as projection energy. | Report stored residual, supported transport or an explained artifact separately. A null is useful. |
| Does the pattern outlive the input? | Compare matched post-input intervals across runs with similar clock phase, activity and topology. Check signed persistence against block-shifted controls that preserve autocorrelation. | Require sustained amplitude and direction beyond expected decay, reproducible across independent runs. A continuously driven trace cannot establish post-input persistence. |
| Does it carry useful state? | Predict the next receiving region or an existing recall label. Compare density, pressure, belief, phase, gains, topology, stimulus history, lagged flux totals and simple autoregression with the same predictor plus circulation. Include raw lagged edge flux as a stronger comparator. | Require improvement on untouched run groups with uncertainty and a shuffled-label check. A useful compression of flux is a distinct claim from new information. |
| Could it support coordination? | Later, test separated regions for lagged coupling after conditioning on common inputs and clock phase. | Leave the council, substrate changes and causal interventions for a separate review. |

**Analysis discipline.** Before looking at outcomes, record the eligible runs, primary window, floor, test direction, effect size of interest, controls and holdout split. Use simulation time. Compare existing runs at $\Delta t=0.08,0.12,0.16$ only when matched. Treat multiple loops or time windows as exploratory unless corrected for selection. Resample independent runs, never frames as independent trials. A single trace is descriptive. If no defensible threshold or held-out set exists, return an exploratory estimate and state what is missing.

**Boundary.** First use existing artifacts. Where they are insufficient, the launch prompts permit a bounded passive observation of an existing unmodified scenario in disposable scratch. Keep raw local information private. No new forcing, parameter tuning, inserted loops, engine instrumentation, shared writes, promotion or branch changes. A positive result advances to replication only. A negative result narrows the hypothesis to the exact tested conditions.

## 5. Identity through persistence

**EVCP-H4 · Fourth hypothesis · Science directive ready · Results pending**

**December 30, 2026** — [Open the Gemini 4 Carbon directive for Antigravity](GEMINI_CARBON.md). The session tests whether a blinded observer can identify the same process after a change in the edges carrying its activity. The existing cloud and local replication prompts remain independent.

[HYPOTHESIS] Can we recognize *which process continued* after its activity moved to different edges or its density profile changed? Two runs may recall the same four bits, yet only one may preserve the trajectory that carried them. Call a continuously traceable process **persistence**. If the observable pattern disappears and is recreated from a cue or stored state, report **reconstruction**. If the trace has gaps, continuity remains unknown.

### Why revisit the Gemini experiments?

[EVIDENCE] The [M4 archive](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/data/rsi/amb_manifold_morphisms.json#L3030-L3124) records 1 of 16 four-bit inputs surviving the baseline and 16 of 16 surviving the selected policy across five damping regimes. The [harness](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/tools/sol-amb/sol_amb/manifold_morph_engine.py#L2000-L2116) creates a fresh simulation per input. Carrier choice, conditional stellar initialization, mass and gates vary between conditions. The result concerns controlled signal retention. It leaves the contribution of autonomous circulation open.

The winning M4 carriers were 4, 8, 10 and 12. The [H3 implementation](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/tools/sol-amb/sol_amb/hippocampal_dream_architect.py#L88-L94) explicitly assigns those same IDs to Engram Alpha. Its [cold-boot report](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/amb_validation/10_closed_loop_hippocampal_autopoietic_brain.md#L58-L60) records recovery of the quartet from each single-node cue with zero model calls. This gives us a reference case for reconstruction. The repeated node IDs do not establish independent discovery.

[STATIC CHECK] In the [default graph](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/tools/sol-core/default_graph.json), all four carriers have seven neighbors and share hubs 79, 82 and 89. Counting distinct neighbors in the undirected raw edge list, 57 of 74 degree-seven nodes share those hubs. Match these properties when choosing comparison groups. Recompute them for memory overlays.

### A test that could fail

1. Select complete, independently labeled histories with a known change in regime. Freeze the evaluation window and a scoring rule before inspecting held-out runs. If only summaries survive, mark continuity untested.
2. Give a blinded observer one early segment and several later candidates matched on payload, density, activity, elapsed time, phase and graph structure. Hide run IDs, carrier labels and metadata. Include a different history with the same recalled answer. Apply one random relabeling across the entire matched set, then repeat with label-invariant features to check for leakage from persistent IDs and ordering.
3. Compare identification from signed circulation and its evolution with density, carrier-only, raw flux, phase and controller-only baselines. Score top-one accuracy against matched permutations with uncertainty by independent run. Track uninterrupted support and direction through the transition. A correct final answer alone cannot distinguish the histories.
4. Separate plain SOL, a stored policy replayed without model calls, a restored memory overlay, and live shell guidance wherever matched evidence exists. A zero-call run can still inherit a learned policy. Keep unmatched cases descriptive. If only live guidance succeeds, attribute the effect to the coupled system pending further controls.

**Decision.** Advance to replication only if continuity and identification survive the controls on held-out histories with changed support. If frozen carriers, payload, clock, cached state or controller actions explain performance, narrow the claim accordingly. Even a positive result would concern process continuity. Agency and task-directed use require separate evidence.

**Future Lean 4 question.** Can we prove that the implemented observation and decoding rules meet the premises of the formal bounds? Start with the [M4 scaled integer bounds](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/amb_validation/lean/AMB/SOLManifoldMorphisms.lean#L278-L319) and compare each assumption with the [actual clamps, updates and readout](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/tools/sol-amb/sol_amb/manifold_morph_engine.py#L2048-L2099). Report unproved links explicitly. Keep experimental recognition rates separate from proved properties of the measurement.
