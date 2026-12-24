# hisab-mimamsa

> **Hisab** (Arabic: حساب — calculation) + **Mimamsa** (Sanskrit: मीमांसा — critical inquiry into the nature of things)

**Theoretical physics engine** — general relativity, quantum field theory, cosmology, and unified field models. Built on the [hisab](https://github.com/MacCracken/hisab) math foundation.

[![License: GPL-3.0-only](https://img.shields.io/badge/license-GPL--3.0--only-blue.svg)](LICENSE)

## Status

**2.0 is the port of the Rust crate 1.0.1 to Cyrius.** It has every public item, test, benchmark and example of 1.0.1. Where 1.0.1 was not
accurate, 2.0 is: [ADR 007](docs/adr/007-port-divergences.md) lists every difference, with both values. Every transcendental function is
correctly rounded, so results are the same to the bit on x86_64, aarch64 and Windows.

2.0.1 is the [audit](docs/audit/2026-12-24-audit.md) of 2.0.0 and its repairs: take it for 2.0.0.

1.0.1 is the final Rust release. It stays on crates.io and receives no new features.

## Use it

```toml
[deps.hisab-mimamsa]
git = "https://github.com/MacCracken/hisab-mimamsa.git"
tag = "2.0.1"
modules = ["dist/hisab-mimamsa.cyr"]
```

- [Getting started](docs/guides/getting-started.md), and four runnable [examples](docs/examples/)
- [Migrating from 1.x](docs/guides/migration-2.0.md), with what each part of the Rust crate became

A function that can fail returns a code, `MIMAMSA_ERR_NONE` (0) when it did not, and puts its result at its first argument; one that writes
text appends it to its last.

### A black hole of one solar mass

```cyrius
var hole: MimamsaBlackHoleProperties;
var m_sun: f64 = 1989000000000000000000000000000.0;
if (mimamsa_black_hole_properties_from_mass(&hole, m_sun, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(hole.radius_m, 1);                              # 2954.1
println(" m to its horizon");
fmt_float(hole.temperature_k * 1000000000.0, 2);          # 61.68
println(" nK, by Hawking's formula");
```

### How far the universe is from its end

```cyrius
var planck: MimamsaCosmologicalParameters;
mimamsa_cosmological_parameters_planck2018(&planck);
var now: MimamsaBridgeOutput;
if (mimamsa_bridge_output_at_redshift(&now, &planck, 0.0, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(now.intensity, 4);                              # 0.3151
println(" is its manifestation intensity, Scale 6");
fmt_float(now.unity_param, 4);                            # 0.6849
println(" is its share of the most entropy it can have");
```

## Modules

### Relativity (`relativity`)

**Special relativity** — Lorentz transformations, four-vectors, boosts, time dilation, length contraction, relativistic energy/momentum, velocity addition, Doppler effect.

**General relativity** — Schwarzschild metric (event horizon, ISCO, photon sphere), gravitational time dilation, redshift, geodesics (effective potential, light deflection, Shapiro delay), black hole thermodynamics (Hawking temperature, Bekenstein-Hawking entropy, evaporation time), gravitational lensing (Einstein rings, magnification, critical density).

### Cosmology (`cosmology`)

**Friedmann equations** — Hubble parameter H(z), critical density, deceleration parameter, age of universe. Planck 2018 ΛCDM parameters (H₀=67.4 km/s/Mpc, Ω_m=0.315, Ω_Λ=0.685).

**Cosmic expansion** — comoving, transverse comoving, luminosity, and angular diameter distances (curvature included), lookback time, Hubble distance, scale factor, CMB temperature evolution. Distance and time integrals use composite Simpson in ln(1+z), accurate to ~10⁻⁷ with 100 steps up to z = 1100 in Planck's universe and those like it.

### Quantum Field Theory (`quantum_field`)

**Propagators** — scalar (Klein-Gordon), fermion (Dirac scalar part), gauge boson (Feynman gauge), and the scalar's of zero momentum by time (iε limit taken analytically; converges to e^{−im|t|}/2m).

**Vacuum energy** — zero-point energy, Casimir force/energy, regularized vacuum density, dimensional regularization.

**Running couplings** — QED/QCD one-loop β-functions (both as dα/d ln μ), numerical (RK4) and analytic running with Landau-pole detection, asymptotic freedom detection.

**Feynman diagrams** — tree-level amplitude evaluation, Mandelstam variables (s, t, u), differential and total cross-sections.

### Unified Field (`unified`)

**Holographic principle** — Bekenstein bound, holographic entropy bound, information content, black hole information bits, cosmological horizon entropy.

**Fixed point convergence** — cosmic phase classification, entropy ratio, manifestation intensity scalar, unity parameter.

**Scale bridge** — Scales 3–7 bridge functions for bhava/soorat: planetary field (Scale 3), stellar field (Scale 4), galactic field (Scale 5), manifestation intensity (Scale 6), cosmic breath phase (Scale 7).

One bundle holds everything, and a program built with `dce = true` carries only what it calls on x86_64. On aarch64 and Windows it is
[about 2.8 MB](docs/guides/migration-2.0.md#getting-the-library), most of it hisab.

### Errors and logging (`error`, `logging`)

Codes, and `MimamsaError` for the message of one. With `-D MIMAMSA_LOGGING`, a refusal that 1.0.1 traced logs at `warn`: an argument outside its
physical domain, a Landau pole, a parameter of the universe that is not finite, a sum without a step. So does a time or a distance across a bounce.
Any other, such as a NaN, a result that overflows or a JSON document, gives its code alone. Functions have spans, by way of the stdlib's sakshi. Add
`sakshi` to your stdlib list and call `mimamsa_log_init()` first, which takes the level from `HISAB_MIMAMSA_LOG`: before that call the library logs no
event, and a span only if you have set sakshi's level yourself.

## Building

```sh
cyrius deps                                     # vendors the pinned stdlib and hisab into lib/
python3 -I -B scripts/oracle/gen.py --write .   # the golden corpus that tests/parity.tcyr replays (never committed)
cyrius test                                     # run the suites
bash scripts/gates.sh                           # every gate, on three targets
```

## Validated Physics

Checks against known results, all of them 1.0.1's tests, which the port holds at least as tightly:

| Test | Expected | Verified |
|------|----------|----------|
| Electron rest energy | 0.511 MeV | 0.511 MeV |
| Schwarzschild radius of 1.989·10³⁰ kg | ~2953 m | 2954 m |
| Solar light deflection (Eddington) | 1.75 arcsec | 1.75 arcsec |
| Velocity addition (0.9c + 0.9c) | < c (~0.9945c) | 0.9945c |
| Age of universe since z = 1100 (Planck ΛCDM) | 13.790321 Gyr (13.790356 with 1.0.1's radiation) | to 10⁻⁸ with 100 steps |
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
| Scalar propagator of zero momentum, by time | e^{−im\|t\|}/(2m) | converges with cutoff |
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

- **Scale 3**: planetary field → personality manifestation (via jyotish): `mimamsa_bridge_scale_3`, a `MimamsaPlanetaryField`
- **Scale 4**: stellar influence → soul motivation layers (via tara): `mimamsa_bridge_scale_4`, a `MimamsaStellarField`
- **Scale 5**: galactic structure → civilizational personality fields (via brahmanda): `mimamsa_bridge_scale_5`, a `MimamsaGalacticField`
- **Scale 6**: cosmic expansion → manifestation intensity scalar: `mimamsa_bridge_scale_6`
- **Scale 7**: cosmic breath phase → unity/differentiation cycle: `mimamsa_bridge_scale_7`

The fixed point at zero (Unity) emerges from the cosmological model: at maximum entropy, all fields converge to ground state, all manifestation intensity → 0.0.

The bridge functions take plain numbers and no other library's types: see [ADR 003](docs/adr/003-dependency-free-bridges.md).

## Dependencies

2.0 depends on the Cyrius stdlib and on hisab 3.6.0, for complex arithmetic and RK4
([ADR 011](docs/adr/011-hisab-and-the-complex-record.md)).

## Documentation

- [Architecture overview](docs/architecture/overview.md): module map, data flow
- [Benchmarks](docs/benchmarks-rust-v-cyrius.md) beside 1.0.1's
- [Roadmap](docs/development/roadmap.md)
- [Port plan](docs/development/hisab-mimamsa-port-plan.md) and [state](docs/development/state.md): the move to Cyrius
- [Decision records](docs/adr/README.md)

## License

GPL-3.0-only

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.
