# Roadmap

> hisab-mimamsa — Forward-looking milestones only. Completed work is in [CHANGELOG.md](../../CHANGELOG.md).

## Planned

### 2.0.0 — the Cyrius port

**Done, M0 to M7 (2026-12-22 to 2026-12-23), and `VERSION` is 2.0.0.** The plan of record is [`hisab-mimamsa-port-plan.md`](hisab-mimamsa-port-plan.md), and the state is in [`state.md`](state.md). Rust 1.0.1 is the last Rust release; it stays on crates.io. Everything 1.0.1 does, accurate by two gates ([ADR 008](../adr/008-two-gates-truth-and-bits.md)), f64 only. Nothing below is in it (D18).

| Milestone | Content |
|---|---|
| M0 | Scaffold, the oracle (truth and model), probes P1–P7 |
| M1 | Foundation: math, constants, errors, logging, JSON |
| M2 | Relativity: boosts, Schwarzschild, black holes, geodesics, lensing |
| M3 | Cosmology: H(z), distances, ages |
| M4 | Quantum fields: propagators, couplings, the vacuum, diagrams |
| M5 | The fixed point: entropy bounds, phases, the intensity |
| M6 | The scale bridge, Scales 3 to 7 |
| M7 | Release |

### After the port

- **2.0.1, the audit and its repairs**: done 2026-12-24 ([record](../audit/2026-12-24-audit.md)). Then the maintainer deletes `rust-old/`
- **2.1, bridges to other libraries**: bhava, tara, jyotish, and brahmanda's Scale 5, each with its own ADR and bundle

### From the audit of 2.0.0

- [ ] A lens takes d_ls itself: a second `einstein_ring_radius` and `critical_surface_density` with three distances, and a function that gives the
  distance between two redshifts. Today the caller makes two comoving distances of it, which is exact in flat space alone
- [ ] A tree-level amplitude with the caller's ε (10⁻¹⁰ GeV² today), and with each vertex's −i
- [ ] The propagator between two events at one place, (m/8π|t|)(Y₁(m|t|) + iJ₁(m|t|)): today's is the one of zero momentum
- [ ] The apparent horizon c/√(H² + kc²/a²) for the entropy of a curved universe, if curvature is to belong in the entropy ratio
  ([ADR 004](../adr/004-manifestation-intensity-model.md))
- [ ] House cusps that go round more than once, refused

### Post-v1.0 — Scale Integration

- [ ] Scale 3 enrichment: nakshatras, dasas, yogas from jyotish
- [ ] Scale 4 enrichment: spectral line profiles, HR region transitions, binary star interactions
- [ ] Scale 5 implementation: brahmanda galactic data → civilizational fields
- [ ] Cyclic cosmology extension for Scale 7 (cosmic breath oscillation phase)

### Post-v1.0 — Physics Extensions

- [ ] Kerr black holes (rotating)
- [ ] Reissner-Nordstrom black holes (charged)
- [ ] Loop corrections in QFT (requires Gamma function, dimensional regularization)
- [ ] Flavour thresholds and two-loop β-functions for α_s running (one loop, fixed n_f today)
- [ ] The other charged fermions, with their thresholds, in α's running (the electron alone today, so α is 5 % high at its mass)
- [ ] Present-day age without an upper redshift: add the analytic radiation+matter tail beyond z_max
- [ ] Spinor algebra for full Dirac propagator
- [ ] BAO wiggles in cosmological power spectrum
- [ ] Dark energy equation of state w(z) models

## Dependencies for Scale Completion

`scale_bridge` has all five, and takes plain numbers ([ADR 003](../adr/003-dependency-free-bridges.md)). What is open is where they come from:

| Scale | Upstream library | Status |
|-------|---------------|--------|
| 3 | jyotish (planetary astronomy) | ported to Cyrius; the bridge from its records is 2.1's |
| 4 | tara (stellar astrophysics) | ported to Cyrius; the bridge from its records is 2.1's |
| 5 | brahmanda (large-scale structure) | ported to Cyrius; the bridge from its records is 2.1's |
| 6 | (cosmology — internal) | Complete |
| 7 | (cosmology — internal) | Complete |
