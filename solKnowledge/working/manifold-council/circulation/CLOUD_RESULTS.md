# SOL-EVCP-001 · Signed circulation after a single pulse

**NO DETECTABLE SIGNAL for persistent directed transport.** No directed loop appeared
in any of the 200 post-input frames, even with sleeping edges included.
**EXPLAINED for the projected signal.** The gain-weighted residual and its component
outside the triangle span each reversed direction on all 198 eligible consecutive
transitions. The pressure update with changing gains and retained flux reproduces
the observation.

This is provisional evidence from one trajectory. Independent replication remains
open. The experiment did not test prediction, recall, agency or process identity.

[Study](README.md) · [Cloud protocol](CODEX_CLOUD.md) · [Machine-readable handoff](EVCP_HANDOFF.json) · [Bilateral series](EVCP001-F01.csv) · [Local replication](CODEX_LOCAL.md)

## What ran

[EVIDENCE] The observer used a clean, temporary checkout of
[main at c157f1e2d272f1982e24d5a6b68e36351414ef9c](https://github.com/TechmanStudios/sol/tree/c157f1e2d272f1982e24d5a6b68e36351414ef9c).
The documentation branch contains an older engine. All source locations below refer
to the measured revision.

- **EVCP001-F01** followed the [README example](https://github.com/TechmanStudios/sol/blob/c157f1e2d272f1982e24d5a6b68e36351414ef9c/tools/sol-core/README.md#L50-L60).
  A fresh default Python dictionary engine, forward Euler, seed 42, dt 0.12,
  pressure coefficient 0.1, damping 0.2 and no cap law. Injection returned true.
  Grail (node 1) went from density 0 to 50 before the first transport step.
  The observer copied primitive values before and after injection and after each
  of 200 steps, through simulation time 24. Telemetry and bytecode were disabled.
- **EVCP001-F02** repeated the same example from fresh construction without
  intermediate reads. Final nodes, edges and metrics matched exactly. This checks
  observer effects only.
- **Archive analysis blocked.** The scan found 369 run-bundle Markdown files and
  767 CSVs. No eligible complete signed history surfaced with matching order, times
  and injection boundaries. Under `tools/sol-core/results/`, the files
  `dual_inject_timing/dual_inject_timing_trace.csv:1–301` and
  `damping_sweep_smoke/damping_sweep_smoke_trace.csv:1–241` contain aggregate
  samples. `data/fine_boundary_sigmoid_map/MASTER_busTrace.csv:1` names selected
  edges. Availability of external exports in
  `solResearch/sol_external_artifacts_manifest_v2.md:8–38` remains UNKNOWN.
  The numbers below come exclusively from F01.

## Measurements

[EVIDENCE] The [default graph](https://github.com/TechmanStudios/sol/blob/c157f1e2d272f1982e24d5a6b68e36351414ef9c/tools/sol-core/default_graph.json#L2-L4085)
has 140 nodes, 845 edges and one component. Independent enumeration reproduced
the [reference census](TOPOLOGY.md). The 1,893 oriented triangles span 693 of 706
cycle dimensions. Adding 1,454 chordless squares raises rank to 706. The remaining
13 dimensions describe what triangles can miss on the full graph. The analysis
recomputed the span for each active edge set.

The table gives independent maxima. Each fraction uses total energy on the same
frame and support. Units are squared engine flux for identity weights and squared
engine flux divided by gain for weighted energies. Fractions are dimensionless.

| Edges | Weights | Residual energy | Residual fraction | Outside triangles energy | Outside fraction | Directed frames |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Stored | Identity | 0.0015913 | 0.015072 | 3.9222e-6 | 2.8648e-6 | 0/200 |
| Updated | Identity | 0.0015906 | 0.015072 | 3.8959e-6 | 2.8648e-6 | 0/200 |
| Bilateral | Identity | 0.0015906 | 0.015050 | 3.8959e-6 | 2.8664e-6 | 0/200 |
| Stored | Gain | 0.069023 | 0.046611 | 2.5800e-5 | 1.9269e-5 | 0/200 |
| Updated | Gain | 0.069023 | 0.046605 | 2.5761e-5 | 1.9269e-5 | 0/200 |
| Bilateral | Gain | 0.069023 | 0.046483 | 2.5761e-5 | 1.9269e-5 | 0/200 |

At step 200 all endpoints were awake. The weighted bilateral residual accounted
for 4.5733% of total energy. Its component outside the triangle span accounted
for 0.0019269% of total energy. Original bilateral flux stayed aligned with step 1
(minimum cosine 0.9799), while both residual measures under both metrics passed
the alignment screen for at most one consecutive step.

### A square at the strongest apparent signal

At step 184 the gain-weighted bilateral energy outside triangles peaked. The existing
square with the largest absolute weighted overlap with that component was
**93 → 107 → 116 → 138 → 93**. In traversal order its signed fluxes were
**−0.00745448, +0.00091316, +0.00707403, −0.00191983**. Two edges opposed either
traversal direction. All endpoints were awake.

| Step | Time | Weighted residual energy | Outside triangles energy | Outside cosine to step 2 |
| ---: | ---: | ---: | ---: | ---: |
| 183 | 21.96 | 0.039928 | 8.826e-6 | −0.189 |
| 184 | 22.08 | 0.063571 | 2.576e-5 | +0.158 |
| 185 | 22.20 | 0.039693 | 8.849e-6 | −0.189 |
| 186 | 22.32 | 0.063200 | 2.574e-5 | +0.158 |

**Negative example.** Edge 7 → 6 stored −0.0054927415 at step 166. The value
remained identical while both endpoints slept through steps 167–182. No transport
occurred there during those 16 steps. It updated to −0.0054411171 at step 183.

### Why the residual alternates

[INTERPRETATION] External input ended before step 1. Internal pressure differences
continued. Total density fell from 50 to 38.500731, with −2.078322 from gated
transport and −9.420947 from damping. Grail ended at 11.979742. Pure retention
of the first flux vector predicts an endpoint norm of 1.35e-12 versus 1.1364 observed.

On updated edges the recurrence was
`j[t] = 0.88 j[t-1] + 0.12 W[t] (p'[tail] - p'[head])`, with reset-gated pressure
`p'`. Subtracting retained flux and dividing by gain recovered the scaled pressure
difference within 4.17e-17. The previous flux need not be a gradient in the
current gain metric. Median gain-vector changes were 16.663 across one step and
0.00629 across two. Median adjacent cosines were −0.99785 for the weighted residual
and −0.97578 outside triangles. Two-step medians were +0.999999 and +0.999971.
The alternating projection is consistent with that recurrence even on an acyclic
directed graph.

## Replication and limits

[EVIDENCE] The frozen window covered complete finite steps 1–200. The edge and norm
floor was 1e-10, energy floor 1e-20, rank cutoff 1e-10 and closure tolerance 1e-9.
All edge values entered the fits. A persistent signed vector required cosine ≥0.8
and norm ≥10% of the first above-floor reference for five consecutive steps.
Identity references began at step 1 and weighted residual references at step 2.
Changing supports used zero-padded physical vectors for cosine. A directed candidate
required the same bilateral loop above the edge floor for five consecutive frames.
Strongly connected components and a separate topological sort verified the null
on original signs.

The phase is `cos(0.15 × t × 10)` after advancing the clock. Tech wakes above −0.2,
spirit below +0.2 and bridge stays awake. Either awake endpoint permits a flux update.
Both must be awake for bilateral transfer. The 83 spirit-sleeping, 91 tech-sleeping
and 26 fully awake frames had 645, 838 and 845 bilateral edges respectively.
Of 1,411 skipped edge updates, 1,216 retained above-floor flux. Another 15,826
updates had one awake endpoint. The density reconstruction agreed within 1.78e-15
and no density clipped.

Following [§4.3](https://github.com/TechmanStudios/sol/blob/c157f1e2d272f1982e24d5a6b68e36351414ef9c/solMath_v2.tex#L191-L215),
orient each row of B as −tail, +head. Ground one node per component, solve
`(Bᵀ W B)x = Bᵀ j` and set `r = j − WBx`. For oriented triangle columns C,
orthogonally project `W^(-1/2) r` off the span of `W^(-1/2) C` and map back by
`W^(1/2)` to obtain h. Compute each energy as `vᵀ W^(-1) v`. This avoids counting
overlapping loops repeatedly. Direct pivoted QR agreed with the complement method
within 1.67e-15 at step 184. Maximum residual divergence was 7.66e-14 and
reconstruction error 1.74e-18. Offline controls passed for a weighted gradient,
triangle, triangle-free square, reversal, zero, disconnected components and a
gradient plus cycle. None entered SOL.

The [handoff](EVCP_HANDOFF.json) includes the observer, configuration and hashes.
The [CSV](EVCP001-F01.csv) contains derived per-step bilateral energies and signed
cosines. Blank cosines denote below-floor reference comparisons. The raw trace
was temporary. Reproduce it in scratch using the pinned engine before comparing
another revision.

### Source audit at the measured revision

Paths below are relative to `tools/sol-core/` unless indicated.

| Source and lines | What to check |
| --- | --- |
| `sol_engine.py:115–132,1125–1166,1228–1237` | Input order is preserved, with no background expansion by default. |
| `sol_engine.py:179–199,1038–1058,1064–1084,1291–1299` | Global vorticity and EMA return initialized zeros on this path. Snapshots preserve signed edge order. Aggregate metrics use absolute stored flux. Live telemetry can omit weak background edges. |
| [Euler update](https://github.com/TechmanStudios/sol/blob/c157f1e2d272f1982e24d5a6b68e36351414ef9c/tools/sol-core/sol_engine.py#L723-L859), `sol_engine.py:255–260,359–387` | Conductance times tension, spirit 0.8 overriding tech 1.2, otherwise 1. No battery modulation. Gains ranged from 0.377894 to 2.130287. Current gains on skipped edges are a metric only. |
| `sol_graph_kernel.py:238–322`, `sol_engine_backend_adapter.py:22–41` | Vectorized path decays sleeping pairs toward zero and recomputes conductance after restoration. |
| `sol_engine.mjs:423–437,490–533,741–742` and root `sol_dashboard_v3_8_agentic.html:2730–2854,3053–3162` | Sampled absolute triangle proxy, top ten and EMA, seeded in headless JS and random in the dashboard. Dashboard skips either sleeping endpoint and scales outflows. |

[UNKNOWN] Other backends, distinct histories and independent replication remain
open. A same-direction bilateral loop meeting the five-step criterion in a matching
trace would warrant review. A non-gradient innovation above closure tolerance
would challenge the explanation. No council, governance or engine change follows.
