# hisab-mimamsa

> **Hisab** (Arabic: حساب — calculation) + **Mimamsa** (Sanskrit: मीमांसा — critical inquiry into the nature of things)

**Theoretical physics engine** — general relativity, quantum field theory, cosmology, and unified field models. Built on the [hisab](https://github.com/MacCracken/hisab) math foundation.

[![License: GPL-3.0-only](https://img.shields.io/badge/license-GPL--3.0--only-blue.svg)](LICENSE)

## Status

**Hisab-Mimamsa is being ported from Rust to Cyrius. So far the port has its foundation (constants, errors, JSON and logging),
all of `relativity` and `cosmology`, and the momenta, propagators and vacuum of `quantum_field`.** It ships as 2.0.0.
Progress is in [`state.md`](docs/development/state.md), and the [port plan](docs/development/hisab-mimamsa-port-plan.md) says what comes when.

Until then, use the Rust crate. 1.0.1 is the final Rust release; it stays on crates.io and receives no new features. Its documentation is
on [docs.rs](https://docs.rs/hisab-mimamsa/1.0.1), and its four example programs are in [`rust-old/examples/`](rust-old/examples/).

```toml
[dependencies]
hisab-mimamsa = { version = "1", features = ["unified"] }
```

The modules below are 1.0.1's, which is the port's functional spec. Where 1.0.1 is not accurate, 2.0.0 is:
[ADR 007](docs/adr/007-port-divergences.md) lists every difference.

## Modules

### Relativity (`relativity`)

**Special relativity** — Lorentz transformations, four-vectors, boosts, time dilation, length contraction, relativistic energy/momentum, velocity addition, Doppler effect.

**General relativity** — Schwarzschild metric (event horizon, ISCO, photon sphere), gravitational time dilation, redshift, geodesics (effective potential, light deflection, Shapiro delay), black hole thermodynamics (Hawking temperature, Bekenstein-Hawking entropy, evaporation time), gravitational lensing (Einstein rings, magnification, critical density).

### Cosmology (`cosmology`)

**Friedmann equations** — Hubble parameter H(z), critical density, deceleration parameter, age of universe. Planck 2018 ΛCDM parameters (H₀=67.4 km/s/Mpc, Ω_m=0.315, Ω_Λ=0.685).

**Cosmic expansion** — comoving, transverse comoving, luminosity, and angular diameter distances (curvature included), lookback time, Hubble distance, scale factor, CMB temperature evolution. Distance and time integrals use composite Simpson in ln(1+z), accurate to ~10⁻⁷ with 100 steps up to z = 1100.

### Quantum Field Theory (`quantum_field`)

**Propagators** — scalar (Klein-Gordon), fermion (Dirac scalar part), gauge boson (Feynman gauge), position-space at zero separation (iε limit taken analytically; converges to e^{−im|t|}/2m).

**Vacuum energy** — zero-point energy, Casimir force/energy, regularized vacuum density, dimensional regularization.

**Running couplings** — QED/QCD one-loop β-functions (both as dα/d ln μ), numerical (RK4) and analytic running with Landau-pole detection, asymptotic freedom detection.

**Feynman diagrams** — tree-level amplitude evaluation, Mandelstam variables (s, t, u), differential and total cross-sections.

### Unified Field (`unified`)

**Holographic principle** — Bekenstein bound, holographic entropy bound, information content, black hole information bits, cosmological horizon entropy.

**Fixed point convergence** — cosmic phase classification, entropy ratio, manifestation intensity scalar, unity parameter.

**Scale bridge** — Scales 3–7 bridge functions for bhava/soorat: planetary field (Scale 3), stellar field (Scale 4), galactic field (Scale 5), manifestation intensity (Scale 6), cosmic breath phase (Scale 7).

In 1.0.1 the features `cosmology`, `qft` and `unified` turn the last three on. In 2.0.0 one bundle holds everything, and dead-code
elimination drops what a program does not call.

### Errors and logging (`error`, `logging`)

One error type with nine kinds. Rejected inputs log at `warn` and failed computations at `error`, filtered by `HISAB_MIMAMSA_LOG`. In 1.0.1
the `logging` feature turns the subscriber on; in 2.0.0 it is the build flag `-D MIMAMSA_LOGGING`.

## Building the port

```sh
cyrius deps                                      # vendors the pinned stdlib and hisab into lib/
cyrius build src/main.cyr build/hisab-mimamsa    # compile
cyrius test                                      # run the suites
```

## Validated Physics

1.0.1's checks against known results, which the port carries over:

| Test | Expected | Verified |
|------|----------|----------|
| Electron rest energy | 0.511 MeV | 0.511 MeV |
| Sun Schwarzschild radius | ~2953 m | 2953 m |
| Solar light deflection (Eddington) | 1.75 arcsec | 1.75 arcsec |
| Velocity addition (0.9c + 0.9c) | < c (~0.9945c) | 0.9945c |
| Age of universe since z = 1100 (Planck ΛCDM) | 13.790356 Gyr (independent quadrature) | to 10⁻⁶ |
| Comoving distance to z = 1 | 3400.94 Mpc (independent quadrature) | to 10⁻⁵ |
| Open universe (Ω_m = 0.3, Ω_k = 0.7) luminosity distance | Mattig closed form | to 10⁻⁹ |
| Einstein–de Sitter age | (2/3H₀)(1 − (1+z)^−3/2) | to 10⁻¹⁰ |
| CMB temperature today | 2.7255 K | 2.7255 K |
| Hawking T ∝ 1/M | 2× mass → 0.5× temp | confirmed |
| BH entropy ∝ M² | 2× mass → 4× entropy | confirmed |
| Lorentz boost preserves interval | Δs² invariant | confirmed |
| q₀ < 0 (accelerating expansion) | dark energy dominated | confirmed |
| QED coupling increases with energy | α(1 TeV) > α(M_Z) | confirmed |
| QCD asymptotic freedom | α_s(1 TeV) < α_s(M_Z) | confirmed |
| One-loop α_s(1 TeV), n_f = 5 | 0.08769 | 0.08769 |
| Running consistent with β(α) = dα/d ln μ | finite difference | to 10⁻⁶ |
| Position-space propagator Δ_F(t, 0) | e^{−im\|t\|}/(2m) | converges with cutoff |
| Kinetic energy at 1 m/s | ½mv² | to 10⁻¹⁵ |
| Orbital speed at the ISCO | c/2 | to 10⁻¹² |
| Shapiro radar echo (Sun, 1 AU) | ≈ 239 µs | confirmed |
| Casimir force at 1 μm | ~1.3e-3 N/m² | confirmed |
| Mandelstam identity s+t+u = Σm² | for 2→2 scattering | confirmed |
| Holographic bound = BH entropy | for Schwarzschild BH | confirmed |
| Entropy ratio(z=0) ≈ Ω_Λ | ~0.685 | confirmed |

## Relationship to AGNOS Science Stack

```
hisab (math foundation)
  ├── hisab-mimamsa (this) — theoretical physics
  │     ├── relativity — spacetime, geodesics, black holes
  │     ├── cosmology — Friedmann, CMB, expansion
  │     ├── quantum_field — propagators, vacuum, couplings, Feynman
  │     └── unified — holographic, fixed point, Scale 3-7 bridges
  ├── brahmanda — galactic / large-scale structure (Scale 5)
  ├── tara — stellar astrophysics (Scale 4)
  ├── jyotish — astronomical computation (Scale 3)
  ├── falak — orbital mechanics
  ├── kana — quantum mechanics (circuits, states, operators)
  └── tanmatra — atomic/subatomic (Standard Model, nuclear, decay)
```

## bhava Bridge (consciousness model)

The unified module provides bridge functions for [bhava](https://crates.io/crates/bhava) (emotional states) and [soorat](https://crates.io/crates/soorat) (visible world):

- **Scale 3**: Planetary field → personality manifestation (via jyotish) — `PlanetaryField`
- **Scale 4**: Stellar influence → soul motivation layers (via tara) — `StellarField`
- **Scale 5**: Galactic structure → civilizational personality fields (via brahmanda) — `GalacticField`
- **Scale 6**: Cosmic expansion → manifestation intensity scalar — `bridge_scale_6()`
- **Scale 7**: Cosmic breath phase → unity/differentiation cycle — `bridge_scale_7()`

The fixed point at zero (Unity) emerges from the cosmological model: at maximum entropy, all fields converge to ground state, all manifestation intensity → 0.0.

Bridge functions are dependency-free (f64 primitives only) — see [ADR-003](docs/adr/003-dependency-free-bridges.md).

## Dependencies

2.0.0 depends on the Cyrius stdlib and on hisab 3.6.0, for complex arithmetic and RK4
([ADR 011](docs/adr/011-hisab-and-the-complex-record.md)).

## Documentation

- [Architecture overview](docs/architecture/overview.md): module map, data flow
- [Roadmap](docs/development/roadmap.md)
- [Port plan](docs/development/hisab-mimamsa-port-plan.md) and [state](docs/development/state.md): the move to Cyrius
- [Decision records](docs/adr/README.md)

## License

GPL-3.0-only

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.
