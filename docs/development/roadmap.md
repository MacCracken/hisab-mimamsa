# Roadmap

> hisab-mimamsa — Forward-looking milestones only. Completed work is in [CHANGELOG.md](../../CHANGELOG.md).

## Planned

### 2.0.0 — the Cyrius port

The plan of record is [`hisab-mimamsa-port-plan.md`](hisab-mimamsa-port-plan.md), accepted on 2026-12-20. Rust 1.0.1 is the last Rust release. **Its start gate is met**: hisab 3.6.0 (2026-12-20) has what the port needs, checked on 2026-12-22 (plan §5). Nothing below folds into 2.0.0.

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
- [ ] Present-day age without an upper redshift: add the analytic radiation+matter tail beyond z_max
- [ ] Spinor algebra for full Dirac propagator
- [ ] BAO wiggles in cosmological power spectrum
- [ ] Dark energy equation of state w(z) models

## Dependencies for Scale Completion

| Scale | Upstream Crate | Status |
|-------|---------------|--------|
| 3 | jyotish (planetary astronomy) | v1.0.0, bridge complete |
| 4 | tara (stellar astrophysics) | v1.0.0, bridge complete |
| 5 | brahmanda (large-scale structure) | v1.0.0, bridge complete |
| 6 | (cosmology — internal) | Complete |
| 7 | (cosmology — internal) | Complete |
