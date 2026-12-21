# RUN BUNDLE — h-001 (2026-12-21 06:24)

## Identity
- seriesName: h-001
- engine: sol-core (headless Python)
- baselineModeUsed: fresh
- operator: sol-core auto_run
- rng_seed: 42

## Question
Does headless RK4/Euler execution confirm CL-1 (CL-1 (Robust): Baseline restore is non-negotiable for comparability — no proof packet foun) across damping=[0.5, 5.0, 20.0]?

## Invariants
- dt: 0.12
- c_press: 0.1
- rng_seed: 42

## Knobs (independent variables)
- damping: [0.5, 5.0, 20.0]

## Injections
- grail: 50 at step 0

## Protocol
- Steps per condition: 60
- Reps per condition: 1
- Metrics every: 1 steps
- Baseline: fresh

## Results Summary
- Total conditions: 3
- Total reps: 3
- Total steps simulated: 180
- Runtime: 1.78s

## Final Metrics by Condition

| Condition | Entropy | Flux | Mass | Active | RhoMax | RhoMaxNode |
| --- | --- | --- | --- | --- | --- | --- |
| damping=0.5 | 0.248585 | 6.2030 | 45.2975 | 7 | 37.7182 | 1 |
| damping=5.0 | 0.172277 | 4.6536 | 20.6995 | 4 | 18.3852 | 1 |
| damping=20.0 | 0.245221 | 1.5400 | 1.1517 | 1 | 0.9423 | 1 |

## Sanity Checks
- Overall: PASS
- ✓ baseline_declared: Baseline mode: fresh
- ✓ invariants: All 3 invariants constant
- ✓ no_nan: No NaN/Inf values found
- ✓ entropy_bounds: Entropy in [0,1] for all steps
- ✓ mass_conservation: Mass bounded: max=49.70 <= injected=50.00

## Falsifiers
- CL-1 fails deterministic reproducibility across damping=[0.5, 5.0, 20.0]
- MemoryOverlay introduces parasitic id>=1000 basin hijack during probe

## Notes
PCC formalization candidate for CL-1

## Deviations / Incidents
- (none — automated run)
