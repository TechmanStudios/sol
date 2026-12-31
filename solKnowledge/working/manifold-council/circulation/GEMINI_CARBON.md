# Can circulation carry the identity of a continuing process?

**SOL-EVCP-001 · EVCP-H4 · Science discovery directive for Gemini 4 Carbon in Antigravity**  
Techman Studios · 2026-12-30 · Ready for an investigator to launch · No result claimed

[Identity through persistence](README.md#5-identity-through-persistence) · [Graph census](TOPOLOGY.md) · [Council research](../README.md)

## Launch in Antigravity

Open the active SOL workspace. Give Carbon this file or paste the following request. The research branch holds the instructions. Leave the active checkout in place.

```text
Run EVCP-H4 as an independent scientific investigation. Read and follow the full directive in TechmanStudios/sol on branch research/manifold-council at solKnowledge/working/manifold-council/circulation/GEMINI_CARBON.md. Use read-only access for that document. Work on the active local SOL version without switching branches. Measure what you can, try to disprove the hypothesis, and return the evidence and EVCP_H4_HANDOFF in this session. Keep the engine, repositories and council unchanged.
```

## The question

Imagine two histories that end with the same four bits. You see the beginning of one history and two possible endings. **Can the direction and evolution of flow tell you which ending belongs to that beginning, even after different edges carry the activity?**

[HYPOTHESIS] A persistent circulation pattern may carry information about the history of a developing process. If that information follows the process as its physical support changes, it becomes a candidate mechanism for one aspect of agentic identity.

**Primary rival explanation.** A changing pattern can arise from pressure gradients filtered by past edge flux, changing conductances and the shared phase clock. A model, saved policy or memory overlay may also supply the continuity. Give each explanation a fair chance to win.

Answer three questions separately.

1. **Transport.** Is signed circulation present above numerical noise on edges that actually transfer activity?
2. **Continuity.** Can the process be followed through a change of support without disappearing, being reloaded or receiving a fresh cue?
3. **Recognition.** Can a blinded observer match the correct continuation better than simpler observations allow?

Only if task records exist, ask separately whether the pattern predicts which unfinished goal or next action is resumed. A positive recognition result supports a candidate process signature. Establishing agency or causal storage requires further evidence.

## 1. Establish the observation boundary

Read applicable project guidance. Record local revision, dirty state, backend, integration method, graph and ordered edge hashes, configuration, seed, simulation time, capture cadence and stimulus boundaries. Keep distinct versions and graph epochs separate. The source links below pin [SOL v0.64.0](https://github.com/TechmanStudios/sol/tree/53b36697dc8acd071272f719055e9bf4b3e8f5fd) for comparison. The older engine on the research branch is unsuitable as a silent substitute.

Use existing SOL artifacts first. Look for local signed edge histories, matching graph snapshots, experiments with recorded transitions, and any previous EVCP handoff. Inspect the actual writers of each field. Build a table showing which records can support each question. Exclude duplicates and distinguish missing observations from zero flow.

| Starting point | What to verify |
| --- | --- |
| [Cortex trace from December 28](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/data/cortex_sessions/CX-20261228-062512/runs/h-001/h-001_trace.csv#L1-L3) | All 300 data rows report zero for both global vorticity columns. Removing `rep` leaves five identical 60-row sequences. Recheck this. That CSV lacks signed edge histories. Do not count it as five independent histories or evidence of zero circulation. |
| [Headless metrics and snapshots](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-core/sol_engine.py#L1039-L1084) · [telemetry export](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-core/sol_engine.py#L1291-L1300) | The snapshot includes ordered `edgeFlux`. The live export can omit weak background edges. Check initialization, updates, signs and ordering. Never fill unknown edges with zeros. |
| [M4 retention experiment](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-amb/sol_amb/manifold_morph_engine.py#L1992-L2100) · [H3 engram](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-amb/sol_amb/hippocampal_dream_architect.py#L88-L94) | M4 starts fresh for each input and can alter mass, gates and ignition. H3 names the same four carriers, 4, 8, 10 and 12. Treat recovery from a cold boot as reconstruction. A repeated answer or shared carrier list cannot establish ancestry. |
| [Earlier wired loops](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/data/emergent_cognition/report.md#L1-L26) | Separate designed recurrence, replayed policies, restored overlays, continuously guided runs and unassisted dynamics. A zero-call replay can still inherit a learned policy. |

**If complete signed traces are missing**, use the unchanged [documented Python example](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-core/README.md#L50-L61) once in an isolated offline process, with one clean repetition for parity. Set `SOL_TELEMETRY_ENABLED=false` and `PYTHONDONTWRITEBYTECODE=1` before import. Check [telemetry behavior](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-core/telemetry.py#L25-L28) locally. Use `SOLEngine.from_default_graph()`, one successful `inject("grail", 50)` and 200 default `step()` calls. Copy primitive values before injection, after injection and after each step. Record the actual receiving node, clock, edge states and available node and gate fields. Check observer neutrality against the clean endpoint. This fallback can characterize flux and persistence within one run. It cannot establish independent recognition.

Keep analysis scripts and derived data in private, disposable scratch outside all repositories. Preserve untracked work. No code edits inside the project, changes to physics, instrumentation hooks, new stimuli, manufactured loops in SOL, tuning, extra model calls, outbound telemetry, installs, Git writes, uploads, new agents or council construction. If a path is blocked, continue the independent checks and name exactly what remains unmeasurable.

## 2. Freeze the design before looking at outcomes

Write a short, timestamped plan in scratch. Identify the eligible independent histories, split by originating run family, comparison groups, transition marker, early and late windows in simulation time, withheld interval, activity floor, support-change threshold, scorer, smallest worthwhile effect and uncertainty method. Use controls or development histories for calibration. Lock choices before testing. If data have already been inspected or no holdout exists, label the analysis exploratory.

Define support by an explicit rule, for example the smallest edge set carrying 90% of residual energy. Quantify its turnover by one minus the intersection divided by the union of early and late sets. Check ties and near-zero energy. Choose transition times from independent event records where possible. A mask change alone can mimic migration. Report whether the change survives analysis on stable, observable edges.

## 3. Measure flow and try to explain it away

Use the [study’s measurement conventions](README.md#3-measure-the-flow-without-intervening). Distinguish stored flux, refreshed flux and confirmed bilateral transport. A sleeping edge may hold its previous value. Updates accepted by only one endpoint, unequal gates, battery effects, decay and clipping require separate accounting. If transfer cannot be established, limit the claim to stored edge state.

For signed flux $j$, use one row of $B$ per edge with −1 at the tail and +1 at the head. On each connected component fix one potential and solve

$$
(B^\top W B)x=B^\top j,\qquad r=j-WBx,\qquad E_r=r^\top W^{-1}r.
$$

Start with $W=I$. Repeat with verified, positive transport gains from the correct update stage. Exclude closed edges explicitly. Mark the weighted test unavailable if those gains cannot be reconstructed. Record absolute energy, fraction of total weighted energy above the noise floor, divergence, reconstruction and orthogonality errors. Check for directed cycles in the **observed** above-floor signs.

Validate the observer on separate analysis arrays using a weighted gradient, known cycle, reversed flow, disconnected graph, zero signal and a square with no triangles. A coordinate reversal with its flux sign corrected should preserve the result. Reversing physical flow should reverse the signed pattern. Stop interpreting any measure that fails its controls.

Repeat the [triangle-span check](TOPOLOGY.md) on the actual graph. The reference gap of 13 out of 706 cycle dimensions describes what a triangle scan can miss. Compare the full residual, the triangle component and its orthogonal remainder. Treat a promising subset discovered after inspection as exploratory.

### A particularly useful null for this engine

In the [forward Euler update](https://github.com/TechmanStudios/sol/blob/53b36697dc8acd071272f719055e9bf4b3e8f5fd/tools/sol-core/sol_engine.py#L777-L856), a refreshed edge retains a fraction $1-\Delta t$ of its prior flux. On a fixed graph with all edges refreshed, constant positive $W$ and target flux in the image of $WB$, the same linear residual projection annihilates each new target. It follows that

$$
r_{t+1}=(1-\Delta t)\,r_t.
$$

For variable step sizes use the product of the retention factors across the interval. The direction can stay perfectly aligned while the amplitude decays. A high cosine alone is weak evidence. Verify the premises before applying this reference. For changing gains or masks, compare with the recorded sequence of pressure targets, actual refresh events and inherited flux. Reproducing the exact update is a consistency check. Test predictive value separately. Derive the appropriate comparison for RK4 or other backends.

## 4. Blind the continuation test

1. **Construct matched pairs.** For each eligible early segment choose its true later segment and one unrelated continuation with the same payload. Match graph structure, carrier properties, elapsed time, activity, density, phase, external inputs and policy as closely as the design permits. Randomize candidate order. If the alternatives cannot be matched, report the confound.
2. **Keep the middle hidden from the scorer.** Use nonoverlapping windows separated by the transition. Exclude run IDs, timestamps, filenames, carrier names, order and controller identifiers. Hold out entire run families including replays. Determine ancestry independently of the circulation features.
3. **Audit continuity separately.** On the withheld middle trace track signed alignment, absolute amplitude, active directed support, density drift, reversals, loss of support and time to loss. Include regions where the signal vanishes. Visible reappearance after a cue indicates reconstruction. A capture gap leaves continuity unknown. Label persistence through the final observed frame as right-censored.
4. **Try to beat the signal.** Compare the same scoring procedure with state and input history alone, then with circulation added. One option is a regularized same-history classifier trained on pairs from development runs. Rank the two endings by its score. For the added features, compare the signed residual trajectories and their evolution across adjacent edges. Fit normalization on training runs only. Include carrier-only, clock-only, controller-only and raw signed flux history comparators. Match model capacity and tuning effort. A compact representation of raw flux may help a limited decoder even though it is derived from those same measurements.
5. **Check for shortcuts.** Repeat after a consistent random relabeling across the matched set, then with label-invariant features. Use phase-matched block shifts to preserve local autocorrelation and shuffle the correspondence between beginnings and endings within matched sets. If fixed node identities or the policy explain the result, report that finding.
6. **Score once on held-out data.** Report correct matches over total, ties scored as half, chance of 50% for balanced two-choice trials, paired improvement over the strongest simpler baseline, and uncertainty grouped by independent run family. Report exclusions. A single trace, repeated seed, many frames or many loops cannot supply independent replication.

## 5. Return the discovery report

Lead with the strongest defensible statement and its best competing explanation. Include a compact results table, a signed time series spanning a transition if available, one negative example, and commands or observer code sufficient for another researcher to reproduce the analysis. Keep raw private traces local.

| Evidence | Conclusion allowed |
| --- | --- |
| Missing sign, ancestry, timing or independent matches | Mark the affected question untested and name the minimum missing record. |
| Valid measurement below the floor, or explained by a control | Report the tested conditions and the limiting explanation. |
| Sustained signed support without blinded recognition | Report circulation or persistence only, at the level actually measured. |
| Successful matching after a break or fresh cue | Report recognition or reconstruction. Continuity remains unestablished. |
| Continuous support across turnover and reproducible held-out improvement beyond controls | Recommend independent replication of a candidate process signature. Keep agentic identity and causal claims open. |

Finish with a valid JSON object under `EVCP_H4_HANDOFF`. Include the following fields. Use `null` for unmeasured quantities with reasons in `limitations`.

```json
{
  "study": "EVCP-H4",
  "revision_and_backend": null,
  "graph_and_edge_order": null,
  "provenance_and_independent_counts": null,
  "frozen_plan": null,
  "observer_checks": null,
  "transport": null,
  "continuity_and_turnover": null,
  "blinded_recognition_and_baselines": null,
  "task_relevance": null,
  "strongest_alternative": null,
  "limitations": [],
  "verdict": null,
  "next_decisive_test": null,
  "repository_status_before_and_after": null
}
```

End the session after the report. Recommend one follow-up that could overturn your conclusion. Leave the offline council build for a separate directive.
