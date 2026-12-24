# Architecture Overview

> hisab-mimamsa — Theoretical physics engine for AGNOS

Hisab-Mimamsa is mid-port from Rust to Cyrius. This page gives the Cyrius library's planned modules, then the map of the Rust 1.0.1 crate they
are ported from. What has landed is in [`state.md`](../development/state.md).

## Module map: Cyrius 2.0.0 (planned)

One bundle, `dist/hisab-mimamsa.cyr`. The order is the dependency order in `cyrius.cyml` `[lib]`, and no `src/` file includes another.

| Module | Milestone | Content |
|---|---|---|
| `constants` | M1, landed | generated from the spec record, each value from its cited source |
| `mathx`, `crmath_ext` | M1, landed | correctly rounded transcendentals and Rust's float rules; `sinh` ([ADR 009](../adr/009-correct-rounding-and-rust-float-semantics.md)) |
| `numtext` | M1, landed | Rust's text of an f64: `{}`, `{:.3e}` and `{:e}` |
| `owned` | M1, landed | owned arrays and byte strings, and scratch memory given back at once |
| `error`, `logging`, `json` | M1, landed | `MIMAMSA_ERR_*` and `MimamsaError`; the JSON parts ([ADR 010](../adr/010-json-byte-compatible-with-1x.md)); spans and events under `-D MIMAMSA_LOGGING` |
| `lorentz`, `metric` | M2, landed | special relativity and four-vectors; Schwarzschild's radii, clocks and orbits |
| `black_hole`, `geodesic`, `lensing` | M2, landed | a black hole's thermodynamics; the effective potential, light's deflection and Shapiro's delay; a point mass as a lens |
| `friedmann`, `expansion` | M3, landed | the parameters, H(z) and Simpson's rule in ln(1+z); distances and times |
| `quantum_field`, `propagator`, `vacuum` | M4, landed | the momenta and the enums of `quantum_field/mod.rs`; then one per Rust module, on hisab's complex arithmetic ([ADR 011](../adr/011-hisab-and-the-complex-record.md)) |
| `coupling`, `feynman` | M4, landed | one per Rust module, the couplings on hisab's RK4; a vertex and a diagram own their lists |
| `holographic`, `fixed_point` | M5, landed | one per Rust module: bounds on entropy, and information; the phase, the entropy ratio and the intensity, on the parameters of `friedmann` |
| `scale_bridge` | M6, landed | the couplings by energy; Scale 3's parts and Scales 3 to 7, from plain numbers ([ADR 003](../adr/003-dependency-free-bridges.md)); each field a record |

# The functional spec: Rust 1.0.1 (`rust-old/src/`)

The rest of this page describes the Rust crate. Its physics, units, data flow and three layers of checks hold in both languages; its feature
flags do not (ADR 006, D9).

## System Diagram

```
                    ┌─────────────────────────────────────────┐
                    │           hisab (math foundation)        │
                    │  Complex, FFT, RK4, integration, linalg │
                    └──────────────────┬──────────────────────┘
                                       │
                    ┌──────────────────┴──────────────────────┐
                    │           hisab-mimamsa                  │
                    │       theoretical physics engine         │
                    ├─────────────────────────────────────────┤
                    │                                         │
                    │  ┌───────────┐   ┌──────────────┐      │
                    │  │ relativity│   │  cosmology    │      │
                    │  │  SR + GR  │   │  Friedmann +  │      │
                    │  │  BH thermo│   │  expansion    │      │
                    │  │  lensing  │   │  CMB          │      │
                    │  └─────┬─────┘   └──────┬───────┘      │
                    │        │                │               │
                    │  ┌─────┴─────┐          │               │
                    │  │quantum_   │          │               │
                    │  │field      │          │               │
                    │  │propagators│          │               │
                    │  │vacuum     │          │               │
                    │  │coupling   │          │               │
                    │  │feynman    │          │               │
                    │  └─────┬─────┘          │               │
                    │        │                │               │
                    │  ┌─────┴────────────────┴───────┐      │
                    │  │         unified               │      │
                    │  │  holographic  fixed_point      │      │
                    │  │  scale_bridge (Scales 3-7)     │      │
                    │  └──────────────┬────────────────┘      │
                    │                 │                        │
                    └─────────────────┼────────────────────────┘
                                      │
              ┌───────────────────────┼───────────────────────┐
              │                       │                       │
       ┌──────┴──────┐      ┌────────┴────────┐    ┌────────┴───────┐
       │   bodh      │      │     bhava       │    │    soorat      │
       │ (cognition) │      │ (emotion/       │    │ (visual world) │
       │             │      │  personality)   │    │                │
       └─────────────┘      └─────────────────┘    └────────────────┘
```

## Module Structure

### `relativity` (always available)

Special and general relativity. No feature gate — core to all physics.

| Submodule | Purpose | Key Types |
|-----------|---------|-----------|
| `lorentz` | SR: Lorentz transforms, four-vectors | `FourVector`, `IntervalType` |
| `metric` | Schwarzschild metric, time dilation | `MetricSignature`, `SpacetimeMetric` |
| `geodesic` | Geodesic paths, light deflection | `GeodesicPoint`, `GeodesicType` |
| `black_hole` | Hawking radiation, entropy | `BlackHoleProperties` |
| `lensing` | Einstein rings, magnification | — |

### `cosmology` (feature: `cosmology`)

Friedmann equations and cosmic expansion history.

| Submodule | Purpose | Key Types |
|-----------|---------|-----------|
| `friedmann` | H(z), critical density, age | `CosmologicalParameters` |
| `expansion` | Distances, scale factor, CMB | — |

### `quantum_field` (feature: `qft`)

QFT: propagators, vacuum energy, running couplings, Feynman diagrams.

| Submodule | Purpose | Key Types |
|-----------|---------|-----------|
| `propagator` | Klein-Gordon, Dirac, gauge boson | — |
| `vacuum` | Casimir effect, zero-point energy | — |
| `coupling` | Beta functions, RG running | `CouplingAnalysis` |
| `feynman` | Tree-level amplitudes, cross-sections | `TreeDiagram`, `ParticleType` |

Shared types: `FourMomentum`, `FieldType`, `GaugeChoice`

### `unified` (feature: `unified`, implies `cosmology` + `qft`)

GR+QFT bridge, holographic principle, bhava/soorat consciousness bridge.

| Submodule | Purpose | Key Types |
|-----------|---------|-----------|
| `holographic` | Entropy bounds, information content | — |
| `fixed_point` | Cosmic phase, manifestation intensity | `CosmicPhase`, `FixedPointState` |
| `scale_bridge` | Scales 3-7 bridge functions | `PlanetaryField`, `BridgeOutput` |

## Data Flow: Science → Consciousness

```
jyotish → planetary longitudes, aspects, houses (f64 primitives)
    ↓
unified::scale_bridge::bridge_scale_3() → PlanetaryField
    ↓
bodh/bhava consume PlanetaryField for personality modulation
soorat consumes PlanetaryField for field visualization

cosmology → H(z), a(z), Ω parameters
    ↓
unified::fixed_point::manifestation_intensity() → f64 [0,1]
unified::scale_bridge::bridge_scale_6/7() → BridgeOutput
    ↓
bodh/bhava consume for cosmic-scale consciousness modulation
```

**Bridge pattern**: All bridge functions are dependency-free — they take f64 primitives, not external crate types. The game engine orchestrates, calling science crates and bridge functions separately.

## Error Handling

Every public function returns `Result<T, MimamsaError>`. Three-layer validation:

1. **Input**: `require_finite()` / `require_all_finite()` — rejects NaN/Inf
2. **Domain**: Physics boundary checks with `tracing::warn!` (superluminal, singularity, Landau pole)
3. **Output**: `ensure_finite()` / `ensure_finite_complex()` — catches overflow, 0/0

## Observability

Structured tracing via the `tracing` crate at three levels:

| Level | Usage | Example |
|-------|-------|---------|
| `error!` | Computational failures (RK4 failure) | `error!(%e, "RK4 integration failed")` |
| `warn!` | Domain boundary violations (superluminal, singularity, Landau pole) | `warn!(v, "superluminal velocity rejected")` |
| `#[instrument]` | Span instrumentation on ~50 public functions | Entry/exit tracing with arguments |

Span levels: `trace` for individual computations, `debug` for higher-level aggregators (bridge outputs, integration results). Key aggregator functions (`BlackHoleProperties::from_mass`, `FixedPointState::at_redshift`, `BridgeOutput::at_redshift`) also log return values via `ret`.

Enable with the `logging` feature and `HISAB_MIMAMSA_LOG` env var (e.g., `HISAB_MIMAMSA_LOG=debug`).

## Constants

Centralized in `constants.rs`. SI units for GR/cosmology, natural units (GeV) for QFT.

Modules re-export relevant constants for backward compatibility (e.g., `lorentz::C`, `metric::G`).

## Feature Flags

| Feature | Default | Depends On | Description |
|---------|---------|------------|-------------|
| `std` | yes | — | Standard library support |
| `cosmology` | no | — | Friedmann + expansion |
| `qft` | no | — | Quantum field theory |
| `unified` | no | `cosmology`, `qft` | GR+QFT bridge, consciousness model |
| `full` | no | all | Everything |
| `logging` | no | — | Structured tracing (subscriber + env filter) |

## Consumers

- **bodh** — psychology engine: consumes Scale 3-7 bridge outputs for cognitive modeling
- **bhava** — emotion/personality: consumes bridge outputs for emotional state modulation
- **soorat** — visual engine: consumes bridge outputs for field visualization
- **kiran/joshua** — game engines: orchestrate science crate calls and bridge function invocations
