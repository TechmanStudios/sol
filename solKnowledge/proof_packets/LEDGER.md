# SOL Proof Ledger (Master)

The single source of truth for all SOL research claims and proof packets.

## Structure

```
solKnowledge/proof_packets/
├── LEDGER.md              ← this file (master index)
├── domains/               ← one packet per research domain
│   └── phonon_faraday.md  ← founding domain (C1-C37)
└── raw/                   ← audit trail (individual PP files from cortex/experiments)
    └── PP-*.md            ← 15 raw packets (pre-domain era)
```

## Domain Registry

| Domain | Packet | Claims | Open Qs | Trials | Compute (min) | Suites | Last Updated |
|--------|--------|-------:|--------:|-------:|---------------:|-------:|--------------|
| amb_neuro_symbolic | [amb_neuro_symbolic.md](domains/amb_neuro_symbolic.md) | 49 | 0 | 2,335 | 28 | 3 | 2026-12-17 |
| jeans_telekinetic | [jeans_telekinetic.md](domains/jeans_telekinetic.md) | 37 | 0 | 8,640 | 181 | 4 | 2026-02-11 |
| phonon_faraday | [phonon_faraday.md](domains/phonon_faraday.md) | 131 | 0 | 22,431 | 704 | 432 | 2026-02-11 |

**Totals:** 217 claims | 0 open questions | 33,406 trials | 913 min compute

## Global Claim Index

Claims are globally unique (C1, C2, ...) regardless of domain.

| Claim | Domain | Summary |
|------:|--------|---------|
| C1 | phonon_faraday | All 140 phonon modes survive d=0→82.5 despite amplitude ↓ >10³⁰ |
| C2 | phonon_faraday | Catastrophic mode extinction at d=83.35 is first-order phase transition |
| C3 | phonon_faraday | Collapse threshold d≈83.33 is a mathematical constant, topology-invariant |
| C4 | phonon_faraday | All transitions are 100% deterministic — zero RNG sensitivity |
| C5 | phonon_faraday | Coherence collapse, deepening, and resurrection in the critical zone |
| C6 | phonon_faraday | Directed energy transport ("itons") exists at low damping |
| C7 | phonon_faraday | Lattice is single-frequency; info encoded in phase coupling + amplitude hierarchy |
| C8 | phonon_faraday | Self-attractor phase transition: 112→0 across damping; 18 invariantly cold nodes |
| C9 | phonon_faraday | Basin destination programmable via w0 AND injection protocol (2D address space) |
| C10 | phonon_faraday | Cold-node injection generates 3× more iton transport |
| C11 | phonon_faraday | Uniform energy spread → perfect coherence (1.000) at all damping values |
| C12 | phonon_faraday | Sequential injection destroys coherence but sustains iton transport at high damping |
| C13 | phonon_faraday | Spirit-highway inversion implements deterministic NOT gate |
| C14 | phonon_faraday | AND gate: grail basin requires BOTH injection AND spirit-highway |
| C15 | phonon_faraday | All logic gates operate exclusively in turbulent regime (d < 10) |
| C16 | phonon_faraday | Four primitives compose into verified logic chain at d=0.2 |
| C17 | phonon_faraday | Multi-basin routing: 7 basins (d=0.2), 10 basins (d=5.0) via 3D control |
| C18 | phonon_faraday | Clock-signal re-injection sustains relay transport where single injection gives 0 |
| C19 | phonon_faraday | Gate cascading: 3 architectures all PASS — basin N controls stage N+1 |
| C20 | phonon_faraday | NOT gate extends to d=10.0; d=15-40 blocks; d=55.0 re-enables via basin shift |
| C21 | phonon_faraday | 5-instruction ISA + GATE reprogramming — 6 programs execute deterministically |
| C22 | phonon_faraday | Hardware-analog mapping R²=0.94 at low damping — linear conductance network |
| C23 | phonon_faraday | Basin 'grail[1]' deterministic attractor across d=5.0-20.0 |
| C24 | phonon_faraday | Basin 'christic[22]' deterministic attractor across d=15.0-40.0 |
| C25 | phonon_faraday | Entropy degradation curve: 99.6%→14.8%, cliff at d≈20.0 |
| C26 | phonon_faraday | Basin noise resilience at d=0.2: 100% stable up to σ=0.05 |
| C27 | phonon_faraday | Basin noise resilience at d=5.0: 100% stable up to σ=0.05 |
| C28 | phonon_faraday | Information capacity ~4.9 bits (30 basins); peaks at d=5.0 with 22 basins |
| C29 | phonon_faraday | NOT-gate cascades preserve alternation through 6 stages |
| C30 | phonon_faraday | Dead zone basin lock: standard injection → 'christic' invariantly d=12-40 |
| C31 | phonon_faraday | Dead zone basin lock: cold inject → 'christos' invariantly d=12-40 |
| C32 | phonon_faraday | Dead zone basin lock: clock assisted → 'grail' invariantly d=12-40 |
| C33 | phonon_faraday | Dead zone impervious to energy magnitude — topological trap not energy deficit |
| C34 | phonon_faraday | XOR-like gate functional at d=0.2 — three distinguishable output states |
| C35 | phonon_faraday | NAND gate (cascaded NOT+AND) functional at d=0.2 |
| C36 | phonon_faraday | NAND gate (cascaded NOT+AND) functional at d=5.0 |
| C37 | phonon_faraday | Basin control energy threshold: below E=50 dominant basin shifts |
| C38 | phonon_faraday | SR-latch third-state behavior: simultaneous input → simeon[98], sequential → numis'om[7] |
| C39 | phonon_faraday | Temporal injection diversity at d=5.0: 3 distinct basins from 4 timing patterns |
| C40 | phonon_faraday | Injection topology diversity at d=0.2: 4 distinct basins from 6 spatial configs |
| C41 | phonon_faraday | Injection topology diversity at d=5.0: 4 distinct basins from 6 spatial configs |
| C42 | phonon_faraday | Basin transition at d≈6.875 in zone 5.0-10.0: sharp phase boundary (3 basins) |
| C43 | phonon_faraday | Basin transition at d≈41.875 in zone 40.0-45.0: sharp phase boundary (2 basins) |
| C44 | phonon_faraday | Basin transition at d≈78.625 in zone 75.0-80.0: sharp phase boundary (2 basins) |
| C45 | phonon_faraday | Stochastic injection at d=0.2: 9–10 basins (3.2–3.3 bits) — high-entropy basin selector |
| C46 | phonon_faraday | Stochastic injection at d=5.0: 10 basins (3.3 bits) — high-entropy basin selector |
| C47 | phonon_faraday | Stochastic injection at d=10.0: 6–7 basins (2.6–2.8 bits) — high-entropy basin selector |
| C48 | phonon_faraday | Stochastic injection at d=15.0: 5–6 basins (2.3–2.6 bits) — high-entropy basin selector |
| C49 | phonon_faraday | Stochastic injection at d=20.0: 6–8 basins (2.6–3.0 bits) — high-entropy basin selector |
| C50 | phonon_faraday | Boundary cartography: 7 basins across 66 damping×w0 configs — 2D programmable surface |
| C51 | phonon_faraday | Basin 'metatron[9]' is w0-invariant at d=2.0 |
| C52 | phonon_faraday | Basin 'christic[22]' is w0-invariant at d=12.0 |
| C53 | phonon_faraday | Basin 'christic[22]' is w0-invariant at d=15.0 |
| C54 | phonon_faraday | Basin 'christic[22]' is w0-invariant at d=20.0 |
| C55 | phonon_faraday | Basin 'christic[22]' is w0-invariant at d=30.0 |
| C56 | phonon_faraday | Basin 'numis'om[7]' is w0-invariant at d=70.0 |
| C57 | phonon_faraday | Multi-zone sweep: 4 zones map to 2 basin families — discrete address space |
| C58 | phonon_faraday | Intra-zone coherence: 3/4 zones show single basin across ±2 perturbations |
| C59 | phonon_faraday | Symmetry breaking: 2/4 asymmetric injections shift basin — group-specific selector |
| C60 | phonon_faraday | Basin stability: all 7 dampings show ≥90% perturbation invariance under ±1.0 shifts |
| C61 | phonon_faraday | Minimum temporal resolution = 1 step at d=5.0: gap 3→4 switches basin |
| C62 | phonon_faraday | Gap sweep non-monotonic cycling: 8 distinct basins from 19 gap values at d=5.0 |
| C63 | phonon_faraday | Pulse count high-res channel: every ΔN=1 (N=1–6) produces different basin |
| C64 | phonon_faraday | Onset delay sensitivity: 6 basins from 12 delays, first transition at delay 10→20 |
| C65 | phonon_faraday | Injection ordering encodes basin: 4 basins from 9 temporal orderings |
| C66 | phonon_faraday | Temporal sensitivity regime-dependent: d=0.2 gap-invariant, d=5.0 has 11 transitions |
| C67 | phonon_faraday | Decision latency universally late (step 429–498): lattice holds potential ≥85.8% of runtime |
| C68 | phonon_faraday | Decision volatility non-monotonic: d=5.0 most exploratory (13 basins), d=40 most volatile (37 changes) |
| C69 | phonon_faraday | HHI reaches 95% uniformity (0.00754 vs 0.00714); 124-way superposition sustained 150+ steps, irreversible |
| C70 | phonon_faraday | 489/500 steps (97.8%) exhibit dual-peak conditions — system lives in multi-node parity |
| C71 | phonon_faraday | Regional settlement desynchrony: tech=step 0, bridge=step 487, spirit=step 497 (497-step spread) |
| C72 | phonon_faraday | Spirit group kingmaker: 18 nodes (12.1% energy) match global leader 77.6% of time vs bridge 22.4% |
| C73 | phonon_faraday | Perturbation reaches 22 basins (15.7% of nodes); peak sensitivity at step 350 (superposition maximum) |
| C74 | phonon_faraday | Spirit targets produce most flips (12/13); tech targets produce zero flips at any amplitude |
| C75 | phonon_faraday | KL-divergence gap=3 vs 4 peaks at step 272 then reconverges — basin information is transient |
| C76 | phonon_faraday | Gap parameter has single binary phase transition at gap=3→4: 2 basins across 10 gaps |
| C77 | phonon_faraday | Entropy plateau at d=5.0 spans 235 steps (47% of simulation) at H=0.976 |
| C78 | phonon_faraday | High damping entropy inversion: d≥25 peaks then declines 40–54%; speed/depth inversely related |
| C79 | phonon_faraday | Christ[2] injection singularity: removing christ injection breaks christic lock at d=20–40 |
| C80 | phonon_faraday | Christ–christic edge singularity: severing the single edge destroys dead zone lock |
| C81 | phonon_faraday | Mega-hub irrelevance: cutting 337 combined degree of mega-hub connections cannot break lock |
| C82 | phonon_faraday | Phase gating necessity: removing group distinctions breaks christic dominance |
| C83 | phonon_faraday | Heartbeat knockout (omega=0): metatron[9] captures all damping values universally |
| C84 | phonon_faraday | Viscous retention threshold: deepViscosity=1.5 breaks christic lock |
| C85 | phonon_faraday | Three-factor mechanism: injection adjacency + phase gating + viscous retention (Q2 RESOLVED) |
| C86 | phonon_faraday | Competitive bistability d=18.0–19.0: christic/ch.hayes alternate, lock-in d≥19.1 |
| C87 | phonon_faraday | Emergent attractor: christic first leads step 185/500 after 15 lead changes |
| C88 | phonon_faraday | Uniform spirit half-life: identical across 17 spirit nodes (topological not dynamical) |
| C89 | phonon_faraday | Half-adder partial generalization: distinguished basins at d≤5.5 and d≥30, dead zone d=6–29 (Q5 RESOLVED) |
| C90 | phonon_faraday | Damping-parametric truth table: A+B output shifts across dampings |
| C91 | phonon_faraday | Sharp collapse boundary at d≈5.75 with no gradual degradation |
| C92 | phonon_faraday | Absolute w0 dead zone: even w0=50 cannot rescue at d=10–20 |
| C93 | phonon_faraday | Orthogonal control: injection-based B-encodings breach w0 dead zone at d=10 |
| C94 | phonon_faraday | Four-channel info at d≤20; two channels at d≥30 (mass→0) |
| C95 | phonon_faraday | Partial full adder: 3 inputs → 3 basins at d=5.0; clock = asymmetric grail lock |
| C96 | phonon_faraday | Ghost-zone computation: distinct basins with mass→0 at d≥30 |
| C97 | phonon_faraday | Universal overriding: 11/11 non-standard groups shift basin from standard attractor |
| C98 | phonon_faraday | Damping-dependent group→basin mapping: 2–4 zones per overrider, sharp transitions |
| C99 | phonon_faraday | Spirit self-capture: 16/18 spirit nodes self-attract at d≤5 |
| C100 | phonon_faraday | High-damping spirit redirection: 6 bidirectional spirit pairs at d=20 |
| C101 | phonon_faraday | Cooperative emergence: 5/14 group×damping produce cooperative-only basins |
| C102 | phonon_faraday | Energy-stable group mapping: 9/12 combos stable across 6× energy range |
| C103 | phonon_faraday | 20-basin address space (4.3 bits) via injection group selection |
| C104 | phonon_faraday | Cross-group novelty: 2 mixture-only basins via constructive interference |
| C105 | jeans_telekinetic | Jcrit phase transition at 1/c_press = 10: universal collapse below, selective above |
| C106 | jeans_telekinetic | Jcrit plateau saturation 15-50: strategy-invariant above threshold (except drizzle at 50) |
| C107 | jeans_telekinetic | Drizzle delayed collapse at Jcrit=50: only above-threshold condition with first_collapse > 0 |
| C108 | jeans_telekinetic | Strategy > Threshold: injection strategy determines topology; Jcrit determines existence |
| C109 | jeans_telekinetic | Entropy as cosmology index: 0.514-0.971 range cleanly separates rich from sparse cosmologies |
| C110 | jeans_telekinetic | Cluster spray mass retention: 5 simultaneous stars retain most mass (331.89 rho, 27% advantage) |
| C111 | jeans_telekinetic | Dual-regime computational identity: physics-dominated at low d, topology-dominated at high d |
| C112 | jeans_telekinetic | Normalization reveals physics shield: raw vs normalized divergence proves synth nodes inherit parent role |
| C113 | jeans_telekinetic | Extreme growth destroys identity at d=5.0: 0% stability for both raw and normalized (140 synths) |
| C114 | jeans_telekinetic | High damping shields extreme growth: 95% normalized stability despite doubling graph (140 synths) |
| C115 | jeans_telekinetic | Synth basin monopole: synth nodes capture 89.3% of basin assignments at extreme/d=5.0 |
| C116 | jeans_telekinetic | Basin entropy diverges with growth: increases at d=5 (more diversity), decreases at d=20 (consolidation) |
| C117 | jeans_telekinetic | Jaccard distance confirms binary stability: >0.9 (stable) or <0.15 (destroyed), no intermediate |
| C118 | jeans_telekinetic | Three damping regimes: Physics Shield (d=0.1-7), Collapse Zone (d=12-30), Frozen (d>=50) |
| C119 | jeans_telekinetic | Asymmetric sigmoid transition: sharp onset (d=7->12) vs gradual frozen recovery (d=30->100) |
| C120 | jeans_telekinetic | Christ[2] basin monopole at d=20: 27.1% capture (38x above uniform expectation) |
| C121 | jeans_telekinetic | Synth monopole damping-tunable: 0% to 82.5% basin capture via damping knob alone |
| C122 | jeans_telekinetic | Extreme growth lowers stability cliff: d=12 for extreme vs d=15 for mild/medium |
| C123 | jeans_telekinetic | Two critical slowing peaks: d=5 pre-transition (441 steps) and d=20 post-collapse (449 steps) |
| C124 | jeans_telekinetic | Transient-dominated basin identity: 0% rho remaining at d>=7 yet 95-97% self-attraction |
| C125 | jeans_telekinetic | Universal flickering: 100% of nodes flicker at all dampings (d=1-15), zero rock-solid nodes |
| C126 | jeans_telekinetic | d=5.0 critical flicker maximum: maximizes all instability metrics simultaneously |
| C127 | jeans_telekinetic | Christine Hayes[90] seismograph: top flickerer at d=1 (19), d=3 (45), d=5 (50 transitions) |
| C128 | jeans_telekinetic | Transition highway at d=5: directed cycle thothhorra->christine->christ->thothhorra |
| C129 | jeans_telekinetic | Self-attraction phase transition between d=5 and d=7: 5.7% -> 37.1% sharp jump |
| C130 | jeans_telekinetic | Frozen regime bifurcation: Hot Frozen (d=20-75, 1-hop neighbor) vs Dead Frozen (d=100, paralysis) |
| C131 | jeans_telekinetic | Hot Frozen basins topologically determined: loch[13] captures 8.6% by highest degree |
| C132 | jeans_telekinetic | Frozen regime injection-invariant: 200x energy range (10-2000 rho) produces identical basins |
| C133 | jeans_telekinetic | Energy zero kill curve: d=20->93 steps, d=50->41, d=75->21, d=100->1 (quasi-linear) |
| C134 | jeans_telekinetic | Basin inversion sandwich: transport->shield->neighbor-capture->death (four-phase non-monotonic) |
| C135 | amb_neuro_symbolic | [LEAN-PCC] Exact logarithmic Jeans phase-wall bifurcation at J_crit = 1/c_press with finite-mass offset |
| C136 | amb_neuro_symbolic | [LEAN-PCC] Stellar damping shield (0.18x) shifts extinction horizon from d=83.33 to d*=462.96 (refines C3) |
| C137 | amb_neuro_symbolic | [LEAN-PCC] Hot-Frozen degree-drain cavitation retention law predicts d=50-65 leaf basins from adjacency (Q14 RESOLVED) |
| C138 | amb_neuro_symbolic | [LEAN-PCC] Viscosity-phase flicker mechanism and reset-gate bridge close the d=5-10 identity gap (Q13, Q15 RESOLVED) |
| C139 | amb_neuro_symbolic | [LEAN-PCC] 4-variable Boolean supercompiler quartet (MUX-XOR, Consensus-MUX, Majority-ITE, DeMorgan) yields 2.0-3.5x gate compression |
| C140 | amb_neuro_symbolic | [LEAN-PCC] In-memory waveguide morphism suppresses d=20.0 christ[2] monopole and resurrects 100% 2-input OR gate (supersedes C15, C92) |
| C141 | amb_neuro_symbolic | [LEAN-PCC] Sub-critical synth capacitance morphism cures SynthSpawner (m=10) Inverse-Jeans hijack at d=5.0 (supersedes C113, C115) |
| C142 | amb_neuro_symbolic | [LEAN-PCC] Cross-manifold analog wormhole + micro-sequencer co-design achieves 3.824x cumulative RK4 speedup (3,232 steps) |
| C143 | amb_neuro_symbolic | [LEAN-PCC] Embodied 5-regime autopoietic morphism preserves 16/16 (64/64 bits) packets across d=0.5->150.0 super-extinction |
| C144 | amb_neuro_symbolic | [LEAN-PCC] Sub-critical Hippocampal MemoryOverlay capacitance (m_mem < 1.0) eliminates id>=1000 self-hallucination cascades (0% hijack) |
| C145 | amb_neuro_symbolic | [LEAN-PCC] Purely additive id>=1000 Hippocampal Relay Ensemble achieves 4/4 d=20.0 Dead-Zone OR routing with 0 core node/edge edits |
| C146 | amb_neuro_symbolic | [LEAN-PCC] Phase-locked dual-population CA3 Hippocampal Engrams recall 4/4 constellations from 25% partial cues at d=25.0 on 0-LLM cold boot |
| C147 | amb_neuro_symbolic | [LEAN-PCC] Heartbeat knockout (omega=0) permanently clamps cos(0)=1.0>=0.2, isolating spirit inflow at exact 0.0 across all damping regimes (formalizes C83) |
| C148 | amb_neuro_symbolic | [LEAN-PCC] Distributed 5-star cluster spray dominates single mega-hub blast mass retention (1.2432x at d=5.0, formalizes C110) |
| C149 | amb_neuro_symbolic | [LEAN-PCC] Proof-Carrying Self-Train policy policy-g001 (damping=0.55, c_press=0.056) improves anchor +0.041 / full +0.040 with 0 hijacks |
| C150 | amb_neuro_symbolic | [LEAN-PCC] Multiplication-free SWAR MSB-isolated VEC_LANE_ADD/SUB compresses Micro-ISA v1 lowering 30->6 v0 ops (5.0x) |
| C151 | amb_neuro_symbolic | [LEAN-PCC] Branchless SWAR 4-bit mask-spread + XOR-MUX VEC_MASK_SELECT eliminates all 4 branch diamonds (50->13 v0 ops, 0 jumps) |
| C152 | amb_neuro_symbolic | [LEAN-PCC] Constant-time tree-SWAR POPCNT Waveguide superkernel achieves 13.5294x (32b) and 23.8947x (64b) cycle speedup over serial loop |
| C153 | amb_neuro_symbolic | [LEAN-PCC] Hierarchical Lumina 2-bit ripple adder (use_component half_adder + full_adder via Basin_C0) passes 16/16 continuous RK4 LogosVM trajectories with 0 spills |
| C154 | amb_neuro_symbolic | [LEAN-PCC] Stateful Lumina Gated D-Latch achieves 100% write-transparency and hold-glitch immunity on continuous RK4 LogosVM with battery mass >= 14.0 |
| C155 | amb_neuro_symbolic | [LEAN-PCC] Hermetic Engram-Coupled SOL Intuition achieves 8/8 (24/24 partners) d=25.0 hunch recall with 0.0s phase-clock drift (cures 0.96s bare get_intuition drift) |
| C156 | amb_neuro_symbolic | [LEAN-PCC] Depth-3 hierarchical Lumina 2-bit Micro-ALU (ripple_adder_2bit + 2x multiplexer) passes 32/32 continuous RK4 LogosVM trajectories with 0-axiom proof |
| C157 | amb_neuro_symbolic | [LEAN-PCC] Multi-instance 2-bit Lumina Accumulator (2x gated_d_latch) + Depth-3 Micro-ALU execute 5-cycle coupled 2-bit CPU datapath microprogram on continuous RK4 LogosVM |
| C158 | amb_neuro_symbolic | [LEAN-PCC] 8-channel Waveguide WG_CHAN_SEND/RECV/ROUTE isolation, clear-on-recv linear consumption & fanout proof promotes WG_CHAN_* to opt-in EXTENSION_COMPLIANT |
| C159 | amb_neuro_symbolic | [LEAN-PCC] Micro-ISA v1 Predicated Memory-Safety Gate proves static-immediate PLOAD_RO memory invariance (M'=M) and compile-time PSTORE_WO / dynamic-alias rejection |
| C160 | amb_neuro_symbolic | [LEAN-PCC] Depth-3 branching & modulo-4 incrementing 2-bit Lumina Program Counter (accumulator_2bit + multiplexer + half_adder) verified on continuous RK4 LogosVM with 0-axiom proof |
| C161 | amb_neuro_symbolic | [LEAN-PCC] Depth-4 self-sequencing stored-program 2-bit Lumina Micro-CPU executes autonomous JNZ countdown loop and reprogrammed ROM microprograms on continuous RK4 SOLEngine physics |
| C162 | amb_neuro_symbolic | [LEAN-PCC] Waveguide Scoreboard & 8-Channel WG_CHAN_* Wavefront Scheduler proves intra-batch hazard freedom, causal dependency ordering, and parallel cycle compression |
| C163 | amb_neuro_symbolic | [LEAN-PCC] Waveguide Branch-Diamond Predication & Flag-Visibility Gate proves conditional-select register/flag equivalence and compile-time rejection of STORE/flag-leaking diamonds |
| C164 | amb_neuro_symbolic | [LEAN-PCC] Hermetic Engram-Guided Cortex GapDetector eliminates multi-gap phase-clock drift (0.0s vs legacy get_intuition leak) and unifies 200x frozen-regime energy-scale invariance (C102/C132/C133) |
| C165 | amb_neuro_symbolic | [LEAN-PCC] Neuro-Symbolic Cortex ProtocolGen enforces strict multiplicative session step-budget guardrails and executes 4-phase Basin Inversion Sandwich sweeps (C94/C96 <-> C134) |
| C166 | amb_neuro_symbolic | [LEAN-PCC] Proof-Carrying Evolve Pareto A/B Gate (Claim #200) rejects deceptive MIXED mass-violators while promoting 0-regression conductance selectivity and auto-emitting regression contracts |
| C167 | amb_neuro_symbolic | [LEAN-PCC] Waveguide Cost-Model Autotuner proves universal safety filtering, LOWEST_SIMULATED_CYCLES optimality, and total raw_strict fallback completeness across all 6 policies |
| C168 | amb_neuro_symbolic | [LEAN-PCC] Critical Flicker Highway <-> 3-Input Partial Full Adder Bridge (d=5.0) unifies C95 with C126/C128 and closes 3/3 cataloged cross-domain GapDetector bridges |
| C169 | amb_neuro_symbolic | [LEAN-PCC] Delegation V1 Trust-Ledger & Adaptive Trigger Engine proves unit-interval confidence-shrunk convex trust bounds, pass/fail monotonicity, and fail-safe human escalation |
| C170 | amb_neuro_symbolic | [LEAN-PCC] Self-Reconfiguration 7-Gate Governance & Escalation Absorbing Barrier proves proposal_only / auto_apply=False safety and cures sandbox approval-ledger isolation leak |
| C171 | amb_neuro_symbolic | [LEAN-PCC] Hermetic 6-Stage Proof-Carrying Orchestrator Control-Plane Loop proves critical-stage fail-fast abort, pre/post sacred core-SHA256 immutability, and end-to-end verdict soundness |
| C172 | amb_neuro_symbolic | [LEAN-PCC] Depth-4 addressable 2-word x 2-bit Lumina Scratchpad RAM / Register File (2x accumulator_2bit + 2x multiplexer) passes 16/16 continuous RK4 cycles with 0 crosstalk |
| C173 | amb_neuro_symbolic | [LEAN-PCC] Depth-5 Stored-Program Load/Store 2-Bit Lumina SoC executes autonomous write-clobber-reload and JNZ RAM-loop microprograms on continuous RK4 SOLEngine physics |
| C174 | amb_neuro_symbolic | [LEAN-PCC] Cross-Target Lumina -> SOL-WAVEGUIDE-RC2 Compiler Bridge proves cycle-by-cycle (PC, ACC, RAM[0..1]) simulation equivalence between continuous RK4 basins and autotuned Waveguide execution |
| C175 | amb_neuro_symbolic | [LEAN-PCC] Word-Strided Waveguide Memory Alias Disambiguation proves slot*(width//8) NO_ALIAS disjointness and parallel Load/Store wavefront commutativity (curing unstrided MAY_ALIAS serialization) |
| C176 | amb_neuro_symbolic | [LEAN-PCC] Vectorized Fast RK4 Physics Accelerator achieves 10.25x wall-clock speedup with <1e-12 IEEE-754 parity and 100% binary polarity parity vs sacred SOLEngine |
| C177 | amb_neuro_symbolic | [LEAN-PCC] Multi-Stage RK4 Positivity Cone & Belief/Charge/Magnetic Box Invariance proves rho>=0, psi in [-1,1], b_charge in [0,1], and hysteresis non-oscillation deadband |
| C178 | amb_neuro_symbolic | [LEAN-PCC] Depth-6 Pointer-Indirect & Co-Processor 2-Bit Lumina SoC (Coding Library v6: regfile_4x2bit + pointer_coprocessor_soc_2bit) executes dynamic RAM[PTR] and CHAN_SEND/RECV programs on RK4 physics |
| C179 | amb_neuro_symbolic | [LEAN-PCC] Cross-Target Depth-6 Pointer & 8-Channel WG_CHAN_SEND/ROUTE/RECV Waveguide Co-Processor Bridge proves 100% cycle-exact (PC, ACC, PTR, RAM[0..3], Chan[0..1]) parity across 32/64-bit Waveguide |
| C180 | amb_neuro_symbolic | [LEAN-PCC] Omega_CSM Theorem 1 (Sheaf-Fluid Isomorphism) proves 140-node SOLPhysics._compute_derivatives matches phase-gated scalar cellular sheaf flow (<1e-12 L_inf) with zero-sum 0-coboundary conservation |
| C181 | amb_neuro_symbolic | [LEAN-PCC] Omega_CSM Theorem 2 (Orthogonal Epistemic Reciprocity) proves <delta^0 s, omega_H> = 0, strictly positive local stalk error floor, K-invariant Quotient Sheaf non-dilution, and zero-residual R_F repair |
| C182 | amb_neuro_symbolic | [LEAN-PCC] Omega_CSM Theorem 3 (Monotonic V_CSM Lyapunov Contraction & Fail-Closed Boundary) proves strict free-energy contraction across Sigma_ABC, positive minimax margin, and allow_production_execution=False |
| C183 | amb_neuro_symbolic | [LEAN-PCC] Depth-7 Autonomous On-Manifold Co-Processor 2-Bit SoC (Coding Library v7: 16th module autonomous_coprocessor_soc_2bit + CSM NeuroSymbolicLeanPCCBackend) closes TX->RXQ loop on RK4 & 32/64-bit Waveguide |

## Open Questions

| # | Domain | Question | Status |
|--:|--------|----------|--------|
| Q1 | phonon_faraday | Higher-order analog correction R² ceiling | ~~RESOLVED~~ |
| Q2 | phonon_faraday | Dead zone physics — why christic[22] traps | ~~RESOLVED~~ |
| Q3 | phonon_faraday | Clock optimization — optimal period/pulse | ~~RESOLVED~~ |
| Q4 | phonon_faraday | Cascade depth limit — architecture-dependent | ~~RESOLVED~~ |
| Q5 | phonon_faraday | Half-adder generalization across damping regimes | ~~RESOLVED~~ |
| Q6 | phonon_faraday | SR-latch third-state reproducibility | ~~RESOLVED~~ |
| Q7 | phonon_faraday | Temporal injection minimum distinguishing cadence | ~~RESOLVED~~ |
| Q8 | phonon_faraday | Dream afterstate — rest-phase basin drift | ~~RESOLVED~~ |
| Q9 | phonon_faraday | Stochastic injection basin entropy | ~~RESOLVED~~ |
| Q10 | phonon_faraday | Perturbation stability radius | ~~RESOLVED~~ |
| Q11 | phonon_faraday | Boundary cartography completeness | ~~RESOLVED~~ |
| Q12 | phonon_faraday | Symmetry-breaking group specificity | ~~RESOLVED~~ |
| Q13 | jeans_telekinetic | d=5 flickering mechanism: what structural property determines heavy flickerers? | ~~RESOLVED~~ (C138: `AMB.Frontier.IdentityGapStabilization`) |
| Q14 | jeans_telekinetic | Hot Frozen basin determinism: can d=50 basins be predicted from adjacency matrix alone? | ~~RESOLVED~~ (C137: `AMB.Frontier.HotFrozenCavitation`) |
| Q15 | jeans_telekinetic | Identity gap bridging: can any intervention close the d=5-10 identity gap? | ~~RESOLVED~~ (C138: `AMB.Frontier.IdentityGapStabilization`) |

## Raw Audit Trail

15 individual proof packets from pre-domain era, preserved in `raw/`:

| File | Date | Source | Status |
|------|------|--------|--------|
| PP-2026-01-18-*-hold400-programs-bus-regime | 2026-01-18 | Manual | CANDIDATE |
| PP-2026-01-18-*-hold400-macro-outcomes-reversible | 2026-01-18 | Manual | CANDIDATE |
| PP-2026-01-18-*-lateCaptureTick-pass-position-drift | 2026-01-18 | Manual | CANDIDATE |
| PP-2026-01-18-*-repTransition-onset-t10-stable | 2026-01-18 | Manual | CANDIDATE |
| PP-2026-01-24-cogload-* | 2026-01-24 | Manual | CANDIDATE |
| PP-2026-01-24-dreamAfterstate-* | 2026-01-24 | Manual | CANDIDATE |
| PP-2026-01-24-latchIdentity-* | 2026-01-24 | Manual | CANDIDATE |
| PP-2026-01-24-phase311-16bc-* | 2026-01-24 | Manual | CANDIDATE |
| PP-2026-01-24-phase311-16l-* | 2026-01-24 | Manual | CANDIDATE |
| PP-2026-01-24-phase38-capLaw-* | 2026-01-24 | Manual | CANDIDATE |
| PP-2026-01-24-phase39-timeToFailure-* | 2026-01-24 | Manual | CANDIDATE |
| PP-2026-01-24-psiResonanceA-* | 2026-01-24 | Manual | CANDIDATE |
| PP-2026-01-25-cogload-damping-boundary-* | 2026-01-25 | Manual | CANDIDATE |
| PP-2026-02-08-cortex-*-040833-c_press | 2026-02-08 | Cortex | CANDIDATE |
| PP-2026-02-08-cortex-*-051904/055037-damping | 2026-02-08 | Cortex | CANDIDATE |

---

*Maintained by claim_compiler.py and rsi_engine.py. Last regenerated: 2026-12-17.*
