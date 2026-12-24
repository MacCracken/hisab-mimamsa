# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.1] — 2026-12-24

The [audit](docs/audit/2026-12-24-audit.md) of 2.0.0, and its repairs. No ordinary result of 2.0.0 was wrong; what was wrong lies beside c, in a closed universe that has bounced, in a run by one or two steps, and at the ends of an f64's range. Two to know of: **an age or a distance to a redshift that a closed universe never had is refused now**, where some step counts gave one, and **the comments and the guide say how to give a lens its distances at a redshift**, which the difference of two angular diameter distances is not. No name or signature has changed.

### Fixed

In 1.x too, and what each moves is in [ADR 007](docs/adr/007-port-divergences.md):

- **friedmann, expansion** — `mimamsa_age_of_universe`, `mimamsa_lookback_time` and the four distances refuse a redshift on the far side of a bounce, `MIMAMSA_ERR_INVALID_COSMOLOGY`, for every `n`. With H₀ = 70, Ω_m = 0.3 and Ω_Λ = 1.72, 10 steps gave an age from z = 1100, and 1,000 "result is NaN" (row A18).
- **expansion** — `mimamsa_comoving_distance` and the three distances made from it were too short, with success, past z of 1.3·10¹⁵⁴ in a curved universe without matter (row A19). `mimamsa_redshift_from_scale_factor` keeps its digits beside a = 1 (row A22).
- **lorentz** — γ, and all that takes it, and `mimamsa_doppler_factor` keep their digits beside c: γ was 5·10⁻⁹ off at c − 1 m/s and 5 % an ulp below c. So do `mimamsa_velocity_addition` for two opposite speeds, and `mimamsa_four_vector_boost_x` for light and what is close to it: a photon's energy was 5·10⁻⁹ off at c − 1 m/s (row A16).
- **metric, geodesic** — `mimamsa_schwarzschild_orbital_velocity` was 0 with success, or had lost digits, where GM or GM/r is below 10⁻³⁰⁸ (row A7). `mimamsa_schwarzschild_effective_potential` keeps its digits just outside the horizon, and for a spacelike geodesic where r is close to |ℓ| (row A17). `mimamsa_shapiro_delay` was refused where 4r₁r₂/b² passes the largest f64, though its logarithm is an ordinary number: 2.0.0's entry below said it was not (row A7).
- **coupling** — `mimamsa_running_coupling_qed` and `mimamsa_running_coupling_qcd` refuse a number of steps so small that the coupling came to 0 or below: α_s from the Z's mass to 10¹⁶ GeV was −10.7 by one step (row A20). They take their steps in ln(μ/μ₀), so a run between two close scales keeps its digits (row A21). The Landau pole of 17 flavours or more is called ultraviolet, which it is (row 24).
- **the comments and the guide** — what a caller has to know, and 1.0.1 did not say or said wrongly: which distances a lens takes; that `mimamsa_scalar_propagator_position_space` gives the propagator of zero momentum; that a tree-level amplitude has a regulator of 10⁻¹⁰ GeV² and leaves out each vertex's −i; that a total cross section counts two different particles; the unit of a diagram's coupling and amplitude, whose external spinors are the caller's; that `mimamsa_scale_coupling_qed` runs with the electron's loop alone, for scales near the Z's mass, and `mimamsa_scale_coupling_qcd` by one loop with one n_f, 16 % low at the tau's mass; that Casimir's plates conduct perfectly, where metal ones have half the force at 0.1 µm; that an evaporation time is an estimate, 1.6 to 14 times that of Page's rates; that distances past a closed universe's far side are below 0; and that cusps have to go round the circle once.

In 2.0.0 and not in 1.x:

- **holographic, geodesic, feynman** — `mimamsa_bekenstein_bound` refused every radius above 6.5·10³⁰⁴ m, however small the bound, `mimamsa_light_deflection_weak_field` an angle past 5·10²⁸¹, and the two cross sections a result within a factor of 632 and 50 of the largest f64.
- **propagator** — `mimamsa_scalar_propagator_position_space` lost digits for a cutoff just above the mass, and refused the next f64 above a mass of 1 (row A4).
- **fixed_point** — `mimamsa_entropy_ratio` was 0 past z of 1.3·10¹⁵⁴ beside a small curvature alone (row A3).
- **logging** — an event longer than a line of sakshi's lost its end, as the one that shows a black hole's properties always did. It goes as two (row 21). `mimamsa_bridge_output_at_redshift` opens 1.0.1's eight spans, and no ninth.
- **feynman** — `mimamsa_vertex_clone` and `mimamsa_tree_diagram_clone` of a record onto itself lost what it held.
- **the guides and the README** — the migration guide said to copy any other record with `memcpy`, which gives a `MimamsaBuf` or a `MimamsaError` two owners. The README's way to turn logging on left out `mimamsa_log_init` and sakshi. The first guide now says that `MIMAMSA_H0` and every H are in s⁻¹, how many steps a run needs, and that a count of `1000.0` is 4.7·10¹⁸ steps.

### Performance

2.0.0 and 2.0.1 in turn on one core of a quiet Ryzen 7 5800H, the least of 90 windows each ([figures](docs/benchmarks-rust-v-cyrius.md)):

- **The short formulas take 0.45 to 0.84 of 2.0.0's time.** The checks of an argument and of a result are inlined, products of constants are generated once, and the scale bridge works the entropy ratio out once. `mimamsa_hawking_temperature` 24.9 → 11.2 ns, `mimamsa_light_deflection_weak_field` 34.4 → 17.2, `mimamsa_lorentz_factor` 22.6 → 16.5, `mimamsa_four_vector_boost_x` 65.9 → 40.8, `mimamsa_entropy_ratio` 38.5 → 26.4, `mimamsa_bridge_output_at_redshift` 197 → 135.
- **Four are slower**: an age by 100 steps by 5 % (1.77 → 1.85 µs) and two distances by 1 and 2 %, for the looks at a bounce and at an E² past the largest f64; and the propagator by time by 4 % (556 → 575 µs), though its loop has not changed.

### Added

- **the truth gate** judges a refusal by the result that is refused, where a case's excuse covered every row; a finite answer to a result past the largest f64; and holds the truth itself to its value at twice the precision. It has 98 cases, for 95, and plants 1,024 faults in them, for 322.
- **the golden corpus** is the same on every machine. Some arguments were drawn with the C library's `exp`, `log` and `pow`, whose last digit is not the same in every glibc and on every processor, so the recorded digests held only where the library agreed. They are drawn with MPFR or by plain arithmetic, and `scripts/oracle/portable.py`, two steps of the gate, refuses the C library's mathematics while the corpus is made.
- `truth_check.py --salt` draws other rows, and `scripts/oracle/sweep.py` takes the bits gate beyond the corpus, with hostile arguments.
- **the tests** have 2,309 assertions, for 2,167: a repair of a result that is taken out again fails a suite, and not the golden rows alone.
- **the gate** has the number of suites, fuzzers and benches written in it, asks that every public function run, holds `src/crmath_ext.cyr` to its recorded hash where falak is not at hand, and holds `HISAB_MIMAMSA_LOG` with a list it does not understand to the default on three targets.
- **six private constants**, generated: c³, c⁴, c⁵, ln 2, and the logarithms of the stellar field's two ends.

### Changed

- **release workflow** — nothing is fetched and run where the token can write: the CI gate has checked the lock and the bundle at the same commit. CI takes the installer of the pinned toolchain, not the newest.

## [2.0.0] — 2026-12-24

The port of the Rust crate 1.0.1 to Cyrius ([port plan](docs/development/hisab-mimamsa-port-plan.md)): every public item, test, benchmark and example, correct by two accuracy gates, and the same to the bit on x86_64, aarch64 and Windows.

### Breaking

- **hisab-mimamsa is a Cyrius library.** The Rust crate ends at 1.0.1, on crates.io. Names, results and errors are written another way, and corrections move values: the [migration guide](docs/guides/migration-2.0.md) takes them one by one, and [ADR 007](docs/adr/007-port-divergences.md) has both values of each. `scale_coupling_qed` moves the most: 7.1% higher at 1 TeV, since α now starts from its value at the Z boson's mass. With Planck's parameters H(z) at z = 1100 is 0.08% higher, by a corrected radiation density.

### Added

- **M0 part 1, the scaffold** (`cyrius port`, toolchain 6.7.24): `cyrius.cyml` and its lock, the stdlib leaves and hisab 3.6.0 vendored in `lib/`, the scaffold binary, a suite that holds the four hisab functions the port will call to exact values, bench and fuzz stubs (M1 replaced them), and Cyrius CI and release workflows.
- ADRs 006–011: the port and its decisions, the divergence register, the two accuracy gates, correct rounding, JSON compatibility, and hisab behind a typed complex record. 006 supersedes ADR 005 for 2.0.0.
- **M0 part 2, the oracle's core** (`scripts/oracle/`): MPFR's correctly rounded functions, the golden row format, 1.0.1's facts frozen from its text, the corpus generator, a bit-exact model of hisab's complex arithmetic and RK4, and the verifier of the math functions.
- **crmath_ext** — `sinh`, correctly rounded, copied from falak 2.1.1 by script ([ADR 009](docs/adr/009-correct-rounding-and-rust-float-semantics.md)).
- Probes P1, P2 and P7, with their records in `docs/development/port-parity.md`.
- **M0 part 3, the truth gate and the conflict sweep**: every numeric function of 1.0.1 as an exact definition in MPFR and as the binary64 formula the port will use (`scripts/oracle/truth/`, `model/`). 206,507 rows, all within K = 16 ([ADR 008](docs/adr/008-two-gates-truth-and-bits.md)). Every place where 2.0.0 will differ from 1.0.1's values is listed in [ADR 007](docs/adr/007-port-divergences.md), rows A1 to A14.
- Probe P3, every constant against 14 pinned published sources, and probes P5 (1.x's JSON) and P6 (the cost of correct rounding).
- `scripts/gates.sh`, the whole check in one command; the ledgers of 1.0.1's tests, its public surface and the requests to upstream libraries; a link checker for the documents.
- **M1 part 1, the first library modules**, and the bundle `dist/hisab-mimamsa.cyr` that holds them.
- **constants** — every physical constant of 1.0.1, generated from its cited source and rounded once, and `MIMAMSA_ALPHA_MZ`, the fine-structure constant at the Z boson's mass. `MIMAMSA_HBAR`, `MIMAMSA_MPC_IN_KM`, `MIMAMSA_H0` and the two `MIMAMSA_HBAR_C_SQ_*` are no longer cut after ten or eleven digits ([ADR 007](docs/adr/007-port-divergences.md), rows A11 to A13).
- **mathx**, **numtext** — private: the correctly rounded functions and Rust's float rules behind one file, and Rust's text of a number.
- `tests/parity.tcyr` replays the golden corpus, 17,194 rows, bit for bit on three targets; a benchmark of each math function; and a fuzz harness over random bits. CI writes the corpus before it runs the suites.
- **M1 part 2, the rest of the foundation**: the library has its first functions to call, those of 1.0.1's `error.rs` and `logging.rs`.
- **owned** — buffers whose memory a program gives back (`MimamsaBuf`, `mimamsa_buf_init`, `mimamsa_buf_drop`). A refused allocation is an error code, where Rust aborts.
- **error** — `MIMAMSA_ERR_*` and `MimamsaError`, with 1.0.1's nine variants and their text to the byte; `mimamsa_require_finite`, `mimamsa_require_all_finite`, `mimamsa_ensure_finite`, and the two for a complex number, now `MimamsaComplex` ([ADR 007](docs/adr/007-port-divergences.md), rows 2 to 5, 17 and 22).
- **logging** — under `-D MIMAMSA_LOGGING`: `mimamsa_log_init` and `mimamsa_log_init_with_level`, which read `HISAB_MIMAMSA_LOG`, and the events of 1.0.1's `error.rs`. Each later module brings its own spans and events. The variable now takes one level for the whole library, not one for each module ([ADR 007](docs/adr/007-port-divergences.md), rows 10, 20 and 21).
- **json** — private: the parts of which every type's JSON functions will be made, byte-compatible with 1.x in both directions ([ADR 010](docs/adr/010-json-byte-compatible-with-1x.md), and ADR 007's rows 16, 18 and 19).
- 7,743 golden rows for the errors, the JSON and the log levels, and a fuzz harness that damages JSON documents and lists of levels.
- **M2 part 1, the first physics.** Every function returns a `MIMAMSA_ERR_*` code and writes its result through a pointer.
- **lorentz** — the Lorentz factor, time dilation, length contraction, energies, momentum, velocity addition and the Doppler factor; `MimamsaFourVector` with its interval and boosts, and `MIMAMSA_INTERVAL_TYPE_*`. Three functions are more accurate than 1.0.1's ([ADR 007](docs/adr/007-port-divergences.md), rows A7, A8 and A10): a kinetic energy no longer underflows to 0 on the way, no sum of two speeds passes c, and a four-vector's class does not depend on its units.
- **metric** — Schwarzschild's radius, the innermost stable orbit and the photon sphere, a clock's rate, the redshift and a circular orbit's speed; `MIMAMSA_METRIC_SIGNATURE_*` and `MIMAMSA_SPACETIME_METRIC_*`.
- JSON functions for `FourVector`, `IntervalType`, `MetricSignature` and `SpacetimeMetric`, and 1.0.1's spans and events for both modules under `-D MIMAMSA_LOGGING`.
- 9,182 golden rows for these functions, 57 of 1.0.1's tests, a fuzz harness, and the twins of four of its benchmarks.
- **M2 part 2, which closes M2.**
- **black_hole** — the Hawking temperature, the Bekenstein-Hawking entropy, the evaporation time, the surface gravity, and `MimamsaBlackHoleProperties` with all of them for one mass.
- **geodesic** — Schwarzschild's effective potential for the three `MIMAMSA_GEODESIC_TYPE_*`, light's deflection, Shapiro's delay, and `MimamsaGeodesicPoint`.
- **lensing** — the Einstein ring's radius, a point source's magnification and the critical surface density.
- In all three no product overflows or underflows on the way to an ordinary result ([ADR 007](docs/adr/007-port-divergences.md), row A7). `mimamsa_black_hole_properties_from_mass` logs what it returns at `debug`, on a success only (row 23).
- JSON functions for `BlackHoleProperties`, `GeodesicPoint` and `GeodesicType`; 6,492 golden rows, the other 46 of M2's tests, and the last two of its benchmarks.
- **M3, cosmology.**
- **friedmann** — `MimamsaCosmologicalParameters` with Planck 2018's values, H(z), the critical density, the deceleration parameter today and the age of the universe. The preset's Ω_r is now that of photons at 2.7255 K and 3.046 massless neutrinos ([ADR 007](docs/adr/007-port-divergences.md), row A13), which makes the age 13.790321 Gyr where 1.0.1 gives 13.790356.
- **expansion** — the comoving, transverse comoving, luminosity and angular diameter distances, the lookback time, the Hubble distance, the scale factor and its redshift, and the temperature of the microwave background.
- The integrals keep 1.0.1's rule and its step count, which is now an `i64`: 0 or fewer is refused. More steps no longer cost digits (row A5).
- JSON functions for `CosmologicalParameters`; 19,090 golden rows, M3's 50 tests and 3 benchmarks, and a fuzz harness over random universes.
- **M4 part 1, the first quantum fields.**
- **quantum_field** — `MimamsaFourMomentum` with its invariant mass squared, length in space, sum, difference and product; `MIMAMSA_FIELD_TYPE_*` and `MIMAMSA_GAUGE_CHOICE_FEYNMAN`. A length no longer loses its digits when the squares leave the range ([ADR 007](docs/adr/007-port-divergences.md), row A7).
- **propagator** — a scalar's propagator, a fermion's scalar factor and a gauge boson's propagator by momentum, and the scalar's by time at one place. They write a `MimamsaComplex`. Above 10⁷⁷ GeV they are no longer 0 (row A9), and at a large cutoff the last one keeps its imaginary part (row A4).
- **vacuum** — the zero-point energy of a mode and of a box, Casimir's force and energy per area, and the vacuum's energy density with a cutoff and in dimensional regularization.
- JSON functions for `FourMomentum`, `FieldType` and `GaugeChoice`; 7,044 golden rows, 56 of M4's 103 tests, four of its benchmarks, and a fuzz harness over random momenta.
- **M4 part 2, which closes M4.**
- **coupling** — the β-functions of QED and QCD at one loop, `mimamsa_is_asymptotically_free`, each coupling run from one energy to another by Runge and Kutta's method or in closed form, and `MimamsaCouplingAnalysis`. A run across a Landau pole is `MIMAMSA_ERR_DIVERGENCE`. The runs no longer fail where μ/μ₀ leaves the range ([ADR 007](docs/adr/007-port-divergences.md), row A7), and more steps no longer cost digits (row A14).
- **feynman** — `MimamsaVertex`, `MimamsaInternalLine`, `MimamsaExternalLine`, `MimamsaTreeDiagram` and `MIMAMSA_PARTICLE_TYPE_*`; a diagram's momentum balance and amplitude, Mandelstam's s, t and u with their identity, and the differential and total cross sections of two particles into two. A vertex and a diagram own their lists: make one with `_init`, fill it with `_add_*`, and give its memory back with `_drop`. Sums whose size leaves the range are refused, where 1.0.1 called them balanced (row A10).
- JSON functions for `ParticleType`, `Vertex`, `InternalLine`, `ExternalLine`, `TreeDiagram` and `CouplingAnalysis`; 6,474 golden rows, the other 47 of M4's tests and three of its benchmarks, and a fuzz harness over random diagrams.
- **M5, the fixed point. With it every module of the primary port is there**; the scale bridge (M6) is left.
- **holographic** — Bekenstein's bound, the holographic bound, an entropy as information, the information of a black hole, and the entropy of the universe's horizon. None is 0 any more for a small argument whose result is an ordinary number ([ADR 007](docs/adr/007-port-divergences.md), row A7).
- **fixed_point** — `MIMAMSA_COSMIC_PHASE_*`, the entropy ratio, the manifestation intensity, the unity parameter, and `MimamsaFixedPointState` with all of them at one redshift. The intensity keeps its digits as z → −1 (row A1) and the state's unity parameter keeps them at large z (row A2). A universe with radiation and no matter is led by radiation at every large z, where 1.0.1 said dark energy past z = 5.6·10¹⁰² (row A15, new). `mimamsa_fixed_point_state_at_redshift` logs what it returns at `debug`, on a success only (row 23).
- JSON functions for `CosmicPhase` and `FixedPointState`; 14,695 golden rows, M5's 35 tests and 3 benchmarks, and a fuzz harness.
- **M6, the scale bridge. With it every module of 1.0.1 is there.**
- **scale_bridge** — the couplings α(μ) and α_s(μ); the shares of the elements, the modalities and the houses, the aspects' tension and harmony, and the share of planets that go backwards; and the fields of Scales 3 to 7, as `MimamsaPlanetaryField`, `MimamsaStellarField`, `MimamsaGalacticField` and `MimamsaBridgeOutput`. `mimamsa_bridge_output_at_redshift` logs what it returns at `debug`, on a success only ([ADR 007](docs/adr/007-port-divergences.md), row 23).
- α starts from its measured value at the Z boson's mass, 1/127.952, where 1.0.1 started there from its value at zero energy: α(1 TeV) is 0.007847, not 0.007325 (row A12). A longitude on or beside a boundary is in its own sign and house, decided exactly (row A6). A galaxy's filamentarity is no longer NaN for the largest eigenvalues (row A7). The intensity and the convergence rate keep their digits as z → −1, and the unity parameter at large z (rows A1 to A3).
- JSON functions for `PlanetaryField`, `StellarField`, `GalacticField` and `BridgeOutput`; 14,284 golden rows, M6's 49 tests and its benchmark, and a fuzz harness.
- **M7, the release**: the nine tests in 1.0.1's documentation, in `tests/documentation.tcyr`, with which all 360 tests, 20 benches and 4 examples are accounted for; the four [examples](docs/examples/), whose output the gates compare with the accurate model's on three targets; the [migration guide](docs/guides/migration-2.0.md) and a new [getting-started guide](docs/guides/getting-started.md); `scripts/doc_code.py`, which builds and runs the code in the README and the guides; and `scripts/probes/m7_moved.py`, which measures how far results move from 1.0.1's and holds the guide's tables to it.
- `docs/benchmarks-rust-v-cyrius.md`, 1.0.1's recorded 20 benchmarks beside their twins, taken on a quiet machine: 1.7 to 12 times Rust's time. And `CLAUDE.md`.

### Changed

- The Rust 1.0.1 crate moved to `rust-old/`, unchanged. It is the port's functional spec, read as text and never built.
- ADRs 001–005 moved from `docs/architecture/adr/` to `docs/adr/`.
- `CONTRIBUTING.md`, the README, the roadmap and the architecture overview describe the port.
- **release workflow** — a release publishes the source tarball, the bundle with its dependency sidecar, and their checksums, in place of a built binary. A tag with no section in this file is refused.
- CI runs `scripts/gates.sh` whole, on the three targets, in four parts at once, each on a runner of its own.

## [1.0.1] — 2026-12-14

P(-1) audit release: toolchain and dependency refresh, and a physics bug sweep. No public signature changed; one function and one constant were added. Several numerical results change because the functions computing them were wrong; see **Fixed**. Inputs that used to produce unphysical `Ok` values are now rejected; see **Changed**.

Each fix is pinned by a regression test against an independent value. Some come from a stdlib-Python transcription: QCD running, the age, the comoving distance and the position-space propagator. Others are closed forms: the Einstein–de Sitter age, Mattig's open-universe distance, the ISCO speed c/2, e^{−im|t|}/2m and ½mv².

### Fixed

- **QCD running coupling** (`running_coupling_qcd_analytic`, `running_coupling_qcd`, `beta_qcd_one_loop`, and `scale_coupling_qcd` through them):
  - The β-function was the d/d ln μ² form, −(33 − 2n_f)α_s²/(12π), but the RK4 and the analytic formula both integrated it over ln μ, so α_s ran at half the correct rate.
  - From α_s(M_Z) = 0.1179 with n_f = 6, α_s(1 TeV) was 0.1019 and is now 0.0897; α_s(10 GeV) was 0.1379 and is now 0.1661.
  - `beta_qcd_one_loop` now returns dα_s/d ln μ = −(33 − 2n_f)α_s²/(6π), the same convention as `beta_qed_one_loop`, so the two are comparable.
- **Position-space propagator** (`scalar_propagator_position_space`):
  - It summed i/(E² − m² + iε) on a grid with ε = 10⁻¹⁰, far below the grid spacing. The on-shell pole contribution, the whole real part, was lost, and the result was wrong at O(1): −2.66i instead of 0.4975 − 0.0499i for m = 1, t = 0.1 (n = 256, Λ = 50).
  - The iε limit is now taken analytically (Sokhotski–Plemelj). The real part cos(mt)/2m is exact. The principal value integrand has the pole removed in closed form, without cancellation.
  - The result converges to e^{−im|t|}/(2m) as the cutoff grows. The FFT, which only computed a plain sum, is gone.
- **Age, lookback time and comoving distance** (`age_of_universe`, `lookback_time`, `comoving_distance`, and the distances built on it):
  - The trapezoid rule on a linear z grid put almost no points at low z. `age_of_universe(z_max = 1100, n = 10 000)` was 0.15% high (13.812 instead of 13.790 Gyr), and at n = 100 it was off by a factor of 5.8.
  - They now use composite Simpson in ln(1+z), with 2n + 1 evaluations of H (1.0.0 used 2n). At n = 100 the age is accurate to 3×10⁻⁸ and the comoving distance to 10⁻⁷, up to z = 1100.
- **Luminosity and angular-diameter distances** ignored curvature: they used the line-of-sight comoving distance for any Ω_k. They now use the transverse comoving distance (Hogg 1999, Eq. 16), which matches Mattig's closed form to 10⁻⁹. For flat cosmologies, including `planck2018()`, values change only through the quadrature fix.
- **`CosmologicalParameters::is_flat`** only checked the closure relation, so a consistent open universe (Ω_m = 0.3, Ω_Λ = 0.6, Ω_k = 0.1) reported flat. It now requires Ω_k ≈ 0 and Ω_m + Ω_r + Ω_Λ ≈ 1.
- **Kinetic energy** (`kinetic_energy`): (γ − 1)mc² cancels at low speed. It gave 0 J for 1 kg at 1 m/s and was 2% high at 30 m/s. γ − 1 is now evaluated as β²γ²/(γ + 1), which matches ½mv² to 10⁻¹⁵.
- **Orbital velocity** (`schwarzschild_orbital_velocity`) returned speeds above c between the horizon and the photon sphere (1 < r/r_s ≤ 1.5), where no circular orbit exists. Those radii now return `Singularity`. The docs state that orbits are stable only for r ≥ r_isco.
- **`HBAR_C_SQ_GEV2_FM2`** held the GeV²·mb value, 0.3894, ten times too large for its name and doc. It is now 0.038 937 937 GeV²·fm². The new `HBAR_C_SQ_GEV2_MB` holds 0.3894 for millibarns.
- **Point-lens magnification** (`point_lens_magnification`) returned `Ok(∞)` at u = 0, against ADR-001, and a negative magnification for u < 0. u = 0 now returns `Divergence` and u < 0 is rejected. Large u uses an overflow-free form, so μ → 1 instead of an error above u ≈ 10¹⁵⁴.
- **Shapiro delay** (`shapiro_delay`): the docs called r₁ and r₂ emitter and receiver distances, but the formula is the round-trip radar-echo delay. The docs now say so (one way is half). An impact parameter larger than an endpoint distance gave a negative or meaningless delay and is now rejected.
- **Effective potential** (`schwarzschild_effective_potential`): the docs gave L²/(r²c²) for the timelike case while the code used ℓ²/r². The docs now define ℓ = L/(mc) in metres and give the ε = 1, 0, −1 form.
- **Interval classification** (`FourVector::interval_type`) used an absolute 10⁻¹² band, so in SI units rounding alone could make a lightlike vector timelike or spacelike. The band is now relative to ct² + |x|².
- **`FourVector` bound**: components up to √(f64::MAX) let `invariant_interval` overflow to ∞, because it sums three squares. The bound is now √(f64::MAX)/2. `boost_x` validates its output instead of returning non-finite vectors.
- **Momentum conservation and Mandelstam checks** used absolute tolerances (10⁻⁸ GeV; 10⁻⁶(Σm² + 1)). They accepted a 10⁻⁶ energy imbalance at keV scales and rejected correct kinematics above s ~ 10¹⁰ GeV². Both tolerances are now 10⁻⁹ relative to the size of the momenta. `check_momentum_conservation` errors on non-finite components, and `verify_mandelstam_identity` on non-finite masses.
- **`zero_point_energy_sum`** looped n_max times, so with n_max near `usize::MAX` it never returned. It now uses the closed form n(n+1)/2.
- **Scale 5 density pressure** (`bridge_scale_5`): the documented anchors are δ = −1 → 0 and δ = 0 → 0.5, but the logistic of δ gave 0.27 for an empty void, so the field never covered [0, 1]. It is now ρ/(ρ + ρ̄) = (1 + δ)/(2 + δ), a logistic in ln(1 + δ). δ = 5 now gives 0.857 (was 0.993) and δ = −0.8 gives 0.167 (was 0.31).
- **Scale 5 filamentarity** assumed sorted tidal eigenvalues and returned clamped garbage otherwise; they are now sorted. The isotropy test is relative to the eigenvalue scale (was an absolute 10⁻¹⁵). The docs now describe the actual mapping: 0 sheet-like, 1 filament-like, 0.5 isotropic.
- **Aspect tension and harmony** (`aspect_tension_harmony`) only recognised separations given in [0°, 180°], so 270° and −90° were not squares. Angles are now folded to [0°, 180°] first.
- **House emphasis** (`house_emphasis`): a house with equal cusps took the wrap-around branch and captured every planet. Zero-width houses are now empty.
- **`BridgeOutput::convergence_rate`** was a forward difference with Δz = 0.01: 0.05% off at z = 0 and 0.7% at z = 1. It is now the analytic |dI/dz| = Ω_Λ(dE²/dz)/E⁴.
- `bench-history.sh` converted units with `bc`, which is often not installed; µs and ms results were then written to `time_ns` unconverted. It now uses `awk`. No recorded rows were affected, because all were in ns.

### Changed

- **MSRV raised to 1.100** (edition 2024 remains the latest edition). The toolchain is stable 1.100.1, and CI's MSRV job runs on 1.100.
- Dependencies set to their latest releases: serde 1.0.230, thiserror 2.0.21, tracing 0.1.44, tracing-subscriber 0.3.23. Dev-dependencies: criterion 0.8.2, serde_json 1.0.157. Cargo.lock refreshed.
- `hisab` 1.4.0 is now built with `default-features = false, features = ["num"]`. Only `Complex` and RK4 are used, so consumers no longer compile hisab's transforms, geometry and calculus modules.
- Constants: α and mₑ updated to CODATA 2022 (relative changes 7×10⁻¹⁰ and 1.4×10⁻⁹). α_s(M_Z) and M_Z stay at their PDG 2020 values.
- **Input validation.** ADR-001 promises that an `Ok` value is physically meaningful, so these inputs now return errors:
  - Negative masses, in `schwarzschild_radius` (M = 0 still gives 0) and everything built on it. Black-hole thermodynamics requires M > 0.
  - b ≤ 0 or r ≤ 0 in `light_deflection_weak_field`, `shapiro_delay` and `schwarzschild_effective_potential`, and negative mass in `einstein_ring_radius`.
  - |u| or |v| > c in `velocity_addition`, with `Superluminal`. |v| = c is still accepted.
  - Non-finite cosmological parameters and h0 ≤ 0, with `InvalidCosmology`. `cosmic_phase` used to classify NaN parameters as dark-energy dominated.
  - z < −1 (a < 0) in `hubble_parameter`, `scale_factor` and `cmb_temperature`. z = −1 (a → ∞) remains valid where the result is finite, e.g. H → H₀√Ω_Λ. `redshift_from_scale_factor` rejects a ≤ 0, and `hubble_parameter` rejects redshifts where H² < 0.
  - n = 0 steps in `age_of_universe`, `comoving_distance`, `lookback_time`, `running_coupling_qed` and `running_coupling_qcd`. They used to return 0, or α₀ unchanged at any μ.
  - A run across the one-loop Landau pole in the numerical `running_coupling_qed` and `running_coupling_qcd`, with `Divergence`, as the analytic versions already did.
  - mass ≤ 0 or e_max ≤ mass in `scalar_propagator_position_space`. `n_points` may now be any n ≥ 1; it no longer needs to be a power of two.
- New: `expansion::transverse_comoving_distance` and `constants::HBAR_C_SQ_GEV2_MB`.
- Docs: module docs no longer claim Kerr or FLRW metrics or Penrose diagrams. The README lists Scale 4 and 5 as implemented, not stubs. Convention notes on β-functions (dα/d ln μ), cross-section kinematics (|p_f| = |p_i|) and the age (time since z_max).
- CI: actions updated to `checkout` v7, `codecov-action` v7, `upload-artifact` v7, `download-artifact` v8 and `action-gh-release` v3. Added `Swatinem/rust-cache`, `llvm-tools-preview` for coverage and `fail-fast: false` on the test matrix. The release job checks Cargo.toml as well as VERSION against the tag.
- cargo-deny: `unused-allowed-license = "allow"`, so the allow-list no longer warns for licenses no current dependency uses.
- Removed the redundant `package.homepage`, which cargo 1.100 warns about because it equals `repository`.
- SECURITY.md lists 1.0.x as supported (it still listed only 0.1.x).

### Added

- Regression tests for every fix above. With all features there are 360 tests (290 in 1.0.0): 222 unit, 74 adversarial, 34 invariant, 17 serde, 4 integration and 9 doc tests.
- Adversarial fuzzing now also covers:
  - hostile values in every `CosmologicalParameters` field;
  - the numerical couplings and the position-space propagator;
  - the Scale 3, 4 and 5 bridges and `BridgeOutput`;
  - `zero_point_energy_sum` with `usize::MAX`.
- New invariants: kinetic + rest energy = total energy, Etherington reciprocity with curvature, one-loop running composes (M_Z → 10 GeV → 1 TeV equals M_Z → 1 TeV), and |Δ_F(t)| = 1/2m.
- Benchmarks for kinetic energy, the age, the comoving and curved luminosity distances, RK4 QCD running, the position-space propagator and the zero-point sum, in a new cosmology group (there was none). The 1.0.1 baseline is recorded in `bench-history.csv` and `BENCHMARKS.md`.

### Performance

Measured as an A/B within one binary that links the published `hisab-mimamsa` 1.0.0 and this release, so both run under the same compiler (rustc 1.100.1) and criterion 0.8.2. Medians:

| Benchmark | 1.0.0 | 1.0.1 | Change |
|---|---:|---:|---|
| `zero_point_energy_sum` (n_max = 10⁶) | 721 µs | 8.2 ns | −100%: closed form instead of a loop |
| `age_of_universe` (z = 1100, n = 10 000) | 75.0 µs | 32.8 µs | −56% |
| `age_of_universe` (z = 1100, n = 100) | 768 ns | 370 ns | −52%; error 3×10⁻⁸ (1.0.0: ×5.8 off) |
| `comoving_distance` (z = 1, n = 100) | 733 ns | 375 ns | −49% |
| `luminosity_distance` (z = 1, n = 100) | 740 ns | 385 ns | −48% |
| `scalar_propagator_position_space` (n = 4096) | 128 µs | 80.7 µs | −37%: no FFT |
| `point_lens_magnification` | 8.8 ns | 7.6 ns | −15% |
| `bridge_scale_5` | 15.4 ns | 14.9 ns | −3% |
| `BridgeOutput::at_redshift` | 45.5 ns | 45.1 ns | −1%: analytic slope replaces a second intensity evaluation |
| `running_coupling_qcd` (RK4, 100 steps) | 4.46 µs | 4.48 µs | 0% |
| `lorentz_factor` | 8.7 ns | 8.8 ns | +2% |
| `hubble_parameter` | 8.6 ns | 8.8 ns | +3%: parameter validation |
| `kinetic_energy` | 14.0 ns | 16.3 ns | +17%: cancellation-free γ − 1 |
| `FourVector::boost_x` | 13.4 ns | 17.4 ns | +29%: the boosted vector is validated |

The distance and time integrals do 2n + 1 evaluations of E(z) instead of 2n, and step through the geometric nodes in 1 + z by multiplication, so each evaluation is cheaper than in 1.0.0 (no repeated validation, no exp). At equal accuracy the gain is much larger: 1.0.0 needed n ≫ 10⁴ to reach the 3×10⁻⁸ that n = 100 now gives.

## [1.0.0] — 2026-03-31

### Added

#### Relativity (always available)
- Special relativity: Lorentz factor, time dilation, length contraction, relativistic energy/momentum, velocity addition, Doppler effect
- Four-vectors with Lorentz boosts, interval classification (timelike/lightlike/spacelike)
- Schwarzschild metric: event horizon, ISCO, photon sphere, orbital velocity
- Gravitational time dilation and redshift
- Geodesics: effective potential (timelike/null/spacelike), weak-field light deflection, Shapiro delay
- Black hole thermodynamics: Hawking temperature, Bekenstein-Hawking entropy, evaporation time, surface gravity, `BlackHoleProperties` bundle
- Gravitational lensing: Einstein ring radius, point-source magnification, critical surface density

#### Cosmology (feature: `cosmology`)
- Friedmann equations: Hubble parameter H(z), critical density, deceleration parameter, age of universe
- Planck 2018 ΛCDM parameters (H₀=67.4, Ω_m=0.315, Ω_Λ=0.685)
- Cosmic expansion: comoving, luminosity, angular-diameter distances, lookback time, Hubble distance
- Scale factor, redshift ↔ scale factor conversion, CMB temperature evolution

#### Quantum Field Theory (feature: `qft`)
- Momentum-space propagators: scalar (Klein-Gordon), fermion (Dirac scalar part), gauge boson (Feynman gauge)
- Position-space propagator via numerical FFT
- Vacuum energy: zero-point energy, Casimir force/energy per area, regularized density, dimensional regularization
- Running coupling constants: QED/QCD one-loop β-functions, numerical (RK4) and analytic running
- Asymptotic freedom detection
- Feynman diagrams: `TreeDiagram`, tree-level amplitude evaluation, Mandelstam variables (s, t, u)
- Cross-sections: differential and total for 2→2 scattering
- `FourMomentum` type with Minkowski inner product, addition, subtraction

#### Unified Field (feature: `unified`)
- Holographic principle: Bekenstein bound, holographic entropy bound, information content (bits), black hole information, cosmological horizon entropy (Gibbons-Hawking)
- Fixed point convergence: cosmic phase classification (radiation/matter/dark energy), entropy ratio, manifestation intensity ∈ [0,1], unity parameter
- `FixedPointState` and `BridgeOutput` bundles
- Scale bridge: Scales 3-7 dependency-free bridge functions for bhava/soorat
- Scale 3: `PlanetaryField` — element/modality balance, aspect tension/harmony, house emphasis, retrograde fraction (from jyotish f64 primitives)
- Scale 4-5: stubs for tara (stellar) and brahmanda (galactic)
- Scale 6: manifestation intensity from cosmological entropy ratio
- Scale 7: cosmic breath phase (ΛCDM, extensible to cyclic cosmology)
- RG coupling wrappers: `scale_coupling_qed`, `scale_coupling_qcd`

#### Foundation
- Centralized physical constants (`constants.rs`): SI (C, G, ℏ, k_B) + QFT natural units (α, α_s, M_Z, particle masses, conversion factors)
- Error handling (`error.rs`): `MimamsaError` with 10 variants including `NonFinite`
- Input validation: `require_finite`, `require_all_finite` on all public function inputs
- Output validation: `ensure_finite`, `ensure_finite_complex` on all computed results
- Structured tracing: `warn!` on domain boundary violations, `error!` on computational failures (RK4, FFT), `#[instrument]` spans on ~50 public functions (`trace`/`debug` levels with argument capture and `ret` on key aggregators)
- Optional logging feature with `HISAB_MIMAMSA_LOG` env var (tracing-subscriber with env-filter)

#### Testing & Quality
- 279 tests across 6 test suites: unit (155), adversarial fuzzing (65), integration (4), physical invariants (29), serde roundtrip (17), doc tests (9)
- 92% line coverage with CI enforcement at 85% threshold
- Adversarial fuzzing with [NaN, ±Inf, ±0, f64::MIN, f64::MAX, f64::EPSILON, -1, 1e-300] on every public function
- Physical invariant tests: Lorentz boost interval preservation, Mandelstam identity, thermodynamic scaling laws, Etherington reciprocity, entropy monotonicity
- Serde roundtrip tests for all public types
- 14 criterion 0.8 benchmarks with CSV history tracking
- 4 runnable examples (relativity, cosmology, qft, unified)
- Zero `unsafe`, zero `println!`, zero clippy warnings

#### Documentation
- Architecture overview with system diagram and data flow
- Development roadmap with versioned milestones
- 5 Architecture Decision Records (input validation, natural units, dependency-free bridges, manifestation intensity model, feature gates)
- CHANGELOG, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT
- CI/CD workflows (ci.yml, release.yml) with coverage gate
- Makefile with standard targets
- deny.toml for license and advisory compliance
