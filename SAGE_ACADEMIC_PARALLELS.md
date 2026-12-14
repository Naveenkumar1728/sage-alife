# SAGE_ACADEMIC_PARALLELS.md

Maintained per CLAUDE.md §10. Every entry records: **concept**, **where it appears in Sage**, **source**, **status**.

- **verified** — confirmed in the design session.
- **to verify** — from general knowledge; must be checked before citing anywhere.

Rules for this file:

- Never invent citations, page numbers or DOIs. If unsure, mark **to verify**.
- Sources are reproduced exactly as supplied in CLAUDE.md §10. Nothing has been added to, expanded from, or "completed" in those citation strings.
- A parallel is a *resemblance*, not a claim that Sage implements or reproduces the cited work.
- Add an entry whenever the build uses or resembles an established research concept.

Last updated: 21 September 2026. Entries 3.5-3.7 added when the point interior became the chord model (CLAUDE.md v2 §4.5), replacing the triangle model of v1.

---

## 1. Seed entries — verified in design session

Statuses were supplied by the design session and are reproduced unchanged. The "where in Sage" field is descriptive and was written by Claude Code; correct it if it misstates the intent.

### 1.1 Neuronal avalanches

- **Concept:** Neuronal avalanches, size exponent ≈ −3/2, duration ≈ −2.
- **Where in Sage:** §5.2 secondary measurement. Avalanche size and duration distributions from slow-drive diagnostic runs, fitted by maximum likelihood. §5.2 lists these as *reference values, not targets*, and §7 criterion 5 does not test the exponent values.
- **Source:** Beggs & Plenz (2003), J. Neurosci. 23:11167.
- **Status:** **verified**
- **Note:** §5.2 states the same exponents as positive numbers (≈1.5, ≈2.0) and §10 as negative (≈−3/2, ≈−2). Same quantity, opposite sign convention. See `OPEN_QUESTIONS.md` OQ-31 — the reporting convention must be fixed before results are written up.

### 1.2 Power law vs alternatives; shuffled surrogates

- **Concept:** Testing power laws in avalanche data against alternative distributions; shuffled surrogates destroy the power law.
- **Where in Sage:** §5.2 likelihood-ratio tests against exponential and lognormal; §5.3 time-shuffle surrogate control; §7 criterion 5.
- **Source:** Klaus, Yu & Plenz (2011), PLoS ONE.
- **Status:** **verified**

### 1.3 Maximum-likelihood power-law fitting

- **Concept:** ML estimation of power-law exponents with x_min selection and goodness-of-fit testing, rather than fitting a line to a log-log histogram.
- **Where in Sage:** §5.2, via the `powerlaw` Python package. Fitted exponents, fitting range and number of decades are all reported.
- **Source:** Clauset, Shalizi & Newman (2009), SIAM Review 51:661.
- **Status:** **verified**

### 1.4 Power laws without criticality

- **Concept:** Power-law-looking distributions can arise from non-critical mechanisms, so a power law alone is not evidence of criticality.
- **Where in Sage:** The reason avalanches are *secondary* (§12 decisions log) while the branching ratio is primary; the reason §7 requires the `linear` control and the shuffled surrogate to fail the same tests.
- **Source:** Touboul & Destexhe (2017; arXiv 1503.08033); Destexhe & Touboul (2021), eNeuro.
- **Status:** **verified**

### 1.5 MR estimator and the reverberating regime

- **Concept:** Multistep-regression estimation of the branching ratio, robust to subsampling; the "reverberating" regime just below m = 1.
- **Where in Sage:** §5.1 primary measurement, via the `mrestimator` package; m̂ and its confidence interval drive §7 criteria 1–4.
- **Source:** Wilting & Priesemann (2018), Nat. Commun. 9:2325; toolbox Spitzner et al. (2021), PLoS ONE 16:e0249447.
- **Status:** **verified**

### 1.6 Excitable networks at criticality

- **Concept:** Excitable units on a network, with a threshold and a refractory period, showing optimised dynamic range at a critical coupling.
- **Where in Sage:** §4.8 `excitable` firing mode — threshold θ, injected amplitude A = G·θ, refractory period τ_ref — and G as the primary sweep parameter (§6).
- **Source:** Kinouchi & Copelli (2006), Nat. Phys. 2:348.
- **Status:** **verified**

### 1.7 Phylogenetic refinement; behaviour as control of state

- **Concept:** Nervous-system function understood through evolutionary refinement; behaviour as the control of an organism's state rather than as stimulus-response mapping.
- **Where in Sage:** Not used in Stage 1 code. Background for the Stage 3 world loop and drive (§11).
- **Source:** Cisek (2019), Atten. Percept. Psychophys.
- **Status:** **verified**

### 1.8 Five breakthroughs

- **Concept:** Steering → reinforcing → simulating → mentalizing → speaking.
- **Where in Sage:** Not used in Stage 1 code. Background for the staged build order (§11).
- **Source:** Bennett (2023), book. Popular synthesis, not consensus.
- **Status:** **verified** (as a popular synthesis; the "not consensus" qualifier is part of the entry)

### 1.9 Infant agency in the mobile paradigm

- **Concept:** Infants detecting that their own movement controls an external object.
- **Where in Sage:** Not used in Stage 1 code. Background for the Stage 3 four-phase contingency test (§11).
- **Source:** Sloan, Jones & Kelso (2023), PNAS 120(39); paradigm from Rovee & Rovee (1969).
- **Status:** **verified**

### 1.10 Nerve nets as the first nervous systems

- **Concept:** Diffuse nerve nets, without a centre, as the earliest nervous systems.
- **Where in Sage:** The overall shape of Stage 1 — an undirected, decentralised mesh of coupled points with no layers, no centre and no designated processing hierarchy (§4.4 topology).
- **Source:** Phil. Trans. R. Soc. B 376:20200347 (2021) (author to verify).
- **Status:** **verified** as a parallel; **author to verify** before citing.

### 1.11 Motor babbling and body schema

- **Concept:** Undirected self-generated motion used to learn the mapping between action and sensory consequence.
- **Where in Sage:** Not used in Stage 1 code. Background for Stage 3 (§11). The random pokes of §4.11 are *input*, not self-generated action, and are not an instance of this.
- **Source:** developmental robotics literature (specific source to verify).
- **Status:** **verified** as a parallel; **specific source to verify**.

---

## 2. Seed entries — to verify

Supplied by the design session with status **to verify**. None of these may be cited until checked.

| # | Concept | Where in Sage | Source | Status |
|---|---------|---------------|--------|--------|
| 2.1 | Small-world networks | §4.4: mostly-local k-nearest-neighbour wiring with a `p_long = 0.05` fraction connected instead to uniformly random distant points; §4.4 requires clustering coefficient and mean shortest path to be reported against a degree-matched random graph | Watts & Strogatz (1998) | **to verify** |
| 2.2 | Coupled-oscillator synchronisation threshold | The existence of a sharp coupling threshold separating incoherent from coherent collective behaviour — the qualitative shape of what the G sweep (§6) looks for | Kuramoto | **to verify** |
| 2.3 | Self-organised criticality | The general idea that an extended dissipative system can sit at a critical point. Sage is **not** self-organised in Stage 1: G is set externally by the sweep, which is the opposite of SOC | Bak, Tang & Wiesenfeld (1987) | **to verify** |
| 2.4 | Lossless scattering junctions (digital waveguide networks) | §4.6–§4.7: bidirectional delay lines held as ring buffers, and the junction rule p_J = 2·Σ(w_i·a_i)/Σ(w_i), b_i = p_J − a_i, with w_i = 1/√s_i. The direct technical ancestor of Sage's signal model | J. O. Smith III | **to verify** |
| 2.5 | Reservoir computing | The idea of a fixed random recurrent substrate whose rich transient dynamics are useful, and the associated argument for why operating near criticality matters. Nothing is read out in Stage 1 | Jaeger (echo state networks); Maass (liquid state machines) | **to verify** |
| 2.6 | Self-organising maps | Spatially organised representation. Not used in Stage 1 | Kohonen | **to verify** |
| 2.7 | Hopfield networks | Attractor dynamics and retrieval. Listed in §11 as an open problem for later | Hopfield (1982) | **to verify** |
| 2.8 | Predictive coding | §4.14 allocates one spare float per line named `predicted`, unused in Stage 1; Stage 4 is local per-point prediction (§11) | Rao & Ballard (1999) | **to verify** |
| 2.9 | Comparator model / sense of agency | Background for Stages 3–4 (§11) | Frith, Wolpert and colleagues | **to verify** |
| 2.10 | Synapse count peaks in childhood then declines | Background for Stage 2 growth and pruning (§11) | Huttenlocher | **to verify** |
| 2.11 | Integrated Information Theory | Not used. Listed as a parallel only | Tononi | **to verify** |

---

## 3. Entries proposed by Claude Code

Added while reading the spec, before any code was written. **All are marked to verify and none have been confirmed by the design session.** Delete any that the author does not want carried. No page numbers or DOIs have been supplied for these, deliberately.

| # | Concept | Where in Sage | Source | Status |
|---|---------|---------------|--------|--------|
| 3.1 | Excitable media with an explicit refractory state | §4.8 `excitable` mode is a threshold-plus-refractory rule on a network — the same three-state structure (quiescent / excited / refractory) used in classical excitable-medium models | Greenberg & Hastings — cellular-automaton model of excitable media | **to verify** |
| 3.2 | Galton–Watson branching process | The object the branching ratio of §5.1 estimates: m is the mean number of descendant events per event, with m = 1 the critical case. §7 criteria 1–3 are statements about this quantity | Classical branching-process theory (Galton–Watson); Harris, *The Theory of Branching Processes* | **to verify** |
| 3.3 | Random geometric and k-nearest-neighbour graphs | §4.4 before the long-range substitution: the local graph is a k-nearest-neighbour graph on a uniform point process in a ball. Connectivity thresholds and degree statistics for these graphs are a studied subject | Penrose, *Random Geometric Graphs* | **to verify** |
| 3.5 | Contacts made where fibres pass close, along their length, rather than at terminals | §4.5 chord model: a thread passes through a point as a chord and touches another chord wherever the two pass within δ. The biological analogue of a contact made *en passant* rather than at an end | *En passant* boutons — synapses formed along the length of an axon | **to verify** |
| 3.6 | Connectivity set by geometric proximity rather than by specific targeting | §4.5 "extra contacts (geometry only): every other pair is a contact if and only if g < δ. No other rule." This is the strongest form of a proximity-only connection rule, and §1 rule 1 forbids adding anything to it | Peters' rule, as discussed in the cortical connectivity literature (Braitenberg & Schüz) | **to verify** |
| 3.7 | Scattering meshes in more than one dimension | §4.5–§4.7: the point interior is now a small mesh of crossing waveguides meeting at 4-line scattering junctions, rather than a set of discrete connections. This is closer to a waveguide *mesh* than to the 1-D waveguide networks of entry 2.4 | Digital waveguide mesh (2-D and 3-D), J. O. Smith III and others | **to verify** |
| 3.8 | Semi-parametric bootstrap for power-law fits | §14 F5 power check (`measure.criterion_5_power`): synthetic samples that resample the run's own avalanches below x_min and draw from an exact discrete power law with the fitted α above it, each refitted through the whole pipeline. Clauset, Shalizi & Newman use this construction for a goodness-of-fit p-value; Sage uses the same samples to ask a different question — how often the pass test would pass if the tail really were a power law (its power). The discrete draws use inverse-transform sampling on the exact tail function | Clauset, Shalizi & Newman 2009 (as named in CLAUDE.md §14 F5; same source as entry 1.3) | **to verify** |
| 3.9 | Delete-one-block (blocked) jackknife for dependent series | §15 D2, N1: m_direct's interval drops one of 10 contiguous blocks at a time and uses the spread of the leave-one-out ratios; contiguous blocks are what lets a resampling method cope with autocorrelation, and it fails when blocks are not long against the correlation time (seen in the D2 validation, OQ-67) | Künsch 1989 (the block jackknife and bootstrap for stationary observations); the batch-means idea in simulation output analysis | **to verify** |
| 3.10 | Heterogeneous unit thresholds | §15 D1: each point's own threshold θ_i ~ U[0.5, 1.5] × θ. Threshold heterogeneity is a common ingredient of threshold-network models, where a spread of thresholds can turn an abrupt (all-or-nothing) transition into a gradual one | Threshold models of collective behaviour (Granovetter 1978) | **to verify** |
| 3.11 | Branching ratio counted as the share of events not caused by the drive | §15 D2: m_direct = 1 − poked fires / all events. In a stationary branching process with immigration, the mean activity is h / (1 − m), so the share of activity that is not immigration equals m | Branching processes with immigration (the Galton–Watson setting of entry 3.2) | **to verify** |
| 3.12 | Absorbing-state phase transitions; critical slowing down | §15.2 T1: the edge is where activity, once the drive stops, changes from reaching the quiet (absorbing) state to surviving; near it, the time to reach quiet grows. This is how contact-process and directed-percolation models define their critical point, and the draft criteria classify the undriven tail the same way (dies / slow fade / holds) | Reviews of non-equilibrium phase transitions into absorbing states (e.g. Hinrichsen, 2000) | **to verify** |
| 3.13 | Griffiths phase (rare-region effects in heterogeneous networks; proposed for brain networks) | §15 D1 gives every point its own threshold, so the substrate is heterogeneous. In such networks the transition between dying and sustained activity can be smeared over a range of control values by rare regions that are locally more excitable — here, the low-threshold groups that keep firing on their own (OQ-71). A slow-fade band that is wide, or that shifts with size, is what such rare-region effects would produce | Griffiths-phase literature; its application to brain networks (e.g. work by Moretti and Muñoz) | **to verify** |
| 3.14 | Homeostatic intrinsic plasticity; adaptive firing thresholds | Stage 2a, A6 (proposed, `STAGE2_SPEC.md` §2): each point raises its threshold when its own running firing rate is above a shared target and lowers it when below. Rules of this kind keep each unit's mean rate at a set point; a threshold rule of the form T ← T + η (x − H) appears in self-organising recurrent network models | Homeostatic plasticity literature (e.g. work by Turrigiano); the SORN model (Lazar, Pipa & Triesch, 2009) | **to verify** |
| 3.15 | Up and down states; relaxation oscillation under slow negative feedback | Stage 2a dev runs (`reports/STAGE2A_PROPOSAL_2026-10-28.md` §3.4): with A6, a substrate that has two states (dying, self-sustaining) alternates between them, the slow threshold feedback switching it on and off, and the mean rate meets the target only on average. Networks with slow adaptation and bistability are known to alternate between active and quiet epochs in this way. The 28 Oct real-speed dev runs (`reports/STAGE2A_REALSPEED_2026-10-28.md` §4) found the bistability directly: with the thresholds frozen, the same network stays silent or in rhythm depending on how it starts (hysteresis) | Literature on up/down states and on adaptation-driven relaxation oscillations in neural network models | **to verify** |
| 3.16 | Inhibitory interneurons; excitation–inhibition balance | Stage 2a candidate B1 (`STAGE2_SPEC.md` §7.1, dev only): a fixed fraction of calming points (proposed 20%, the approximate share of inhibitory neurons in cortex) make the points they reach harder to fire for a short time | Literature on balanced excitatory–inhibitory networks (e.g. van Vreeswijk & Sompolinsky, 1996; Brunel, 2000); cortical cell-type counts | **to verify** |
| 3.17 | Short-term synaptic depression; dynamical synapses and self-organised criticality | Stage 2a candidate B2 (`STAGE2_SPEC.md` §7.2, dev only): each thread's resource is used up by firing and recovers over a few rest periods. Depressing synapses of this kind were proposed as a route to self-organised criticality in neural network models | Tsodyks & Markram, 1997 (depressing synapses); Levina, Herrmann & Geisel, 2007 (dynamical synapses causing self-organised criticality) | **to verify** |
| 3.18 | Coincidence detection vs temporal integration; synchronous volleys in feed-forward chains (synfire chains); rhythmic active sniffing | Stage 3 design review, 12 Dec 2026 (`reports/STAGE3_SNIFF_DESIGN_2026-12-12.md`; nothing built): whether bunched smell pokes stay together over hops, and a leaky activation as the alternative | Literature to be confirmed; no citation given | **to verify** |
| 3.4 | Nearest-neighbour distance statistics for a Poisson point process | §4.3's sanity check 0.554 × (V/N₀)^(1/3) is the mean nearest-neighbour distance for a 3-D Poisson process; the k-th nearest-neighbour distance distribution is used in `IMPLEMENTATION_PLAN.md` for the timing and memory estimates | Chandrasekhar — stochastic problems in physics and astronomy | **to verify** |

---

## 4. Explicitly *not* claimed

Recorded so that no future reader infers more than Stage 1 shows (CLAUDE.md §2).

- Sage is not a model of any specific nervous system, cortical area or organism.
- Criticality, if measured, is necessary and not sufficient for anything further. It says nothing about meaning, cognition or consciousness.
- The resemblance to digital waveguide networks (2.4) is structural. Sage is not a model of acoustics and makes no acoustic claim.
- No entry in this file is evidence that Sage reproduces the cited result.
