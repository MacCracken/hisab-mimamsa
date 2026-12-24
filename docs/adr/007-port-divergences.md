# 007 — The divergence register from Rust 1.0.1

**Status**: Accepted (rows are appended as the port finds them, never renumbered)
**Date**: 2026-12-22

## Context

The port carries every 1.0.1 function and feature ([ADR 006](006-cyrius-port-rust-spec-accuracy-reference.md)), but Cyrius is not Rust, and
accuracy rather than 1.0.1 decides values. Consumers moving from 1.x need one list of what differs.

## Decision

Every observable difference from 1.0.1 has a row here. An item of 1.0.1's public surface with neither a Cyrius counterpart nor a row fails
the surface gate. `docs/guides/migration-2.0.md` (M7) is written from this register.

### The API

| # | Rust 1.0.1 | Cyrius 2.0.0 | Compared by |
|---|---|---|---|
| 1 | `module::f`, methods, `new`, `Default`, `planck2018` | `mimamsa_*` functions; constructors fill an out-pointer | per function |
| 2 | `Result<T, MimamsaError>` | the function returns a `MIMAMSA_ERR_*` code, `MIMAMSA_ERR_NONE` on success, fills its result through an out-pointer, and takes an `err: *MimamsaError`, which may be 0, for the message | code and text |
| 3 | `MimamsaError`'s nine variants, six of them with owned strings | one record with the code, the message and the value (D12). The codes are the variants in order, then the port's own: `OUT_OF_MEMORY`, `DESERIALIZE`, `BUFFER_TOO_SMALL` | code and text |
| 4 | `hisab::Complex` in signatures | `*MimamsaComplex` (D10, [ADR 011](011-hisab-and-the-complex-record.md)) | bits |
| 5 | slices, `&[(f64, f64)]`, `Vec` | a pointer and a count; owned arrays (D14) | element-wise |
| 6 | the eight public unit enums, all `#[non_exhaustive]` | integer `MIMAMSA_*` members, append-only, matched with an `_ =>` arm. A number that is no member is refused | tests |
| 7 | `usize`, `u8` | i64: a value outside the Rust type's range is refused (D15) | tests |
| 8 | libm's functions, and `powi` by repeated multiplication | correctly rounded ([ADR 009](009-correct-rounding-and-rust-float-semantics.md)) | listed, where the last digit moves |
| 9 | `cosmology`, `qft`, `unified`, `std` and `full` | no meaning in Cyrius: one bundle holds everything (D9) | — |
| 10 | the `logging` feature, and tracing's line format | `-D MIMAMSA_LOGGING`, and sakshi's line format (D16) | each span's and event's level and name |
| 11 | the constants a module re-exports (`lorentz::C`, `metric::G`) | one name each | surface parity |
| 12 | `Clone` and `PartialEq` | struct copies and `_eq`; `_clone` for the records that own memory (D17) | tests |
| 13 | `Debug` text on every type | not carried: JSON is the text form (D17) | — |
| 14 | messages are owned `String`s, and an allocation that fails aborts | a failed allocation gives `MIMAMSA_ERR_OUT_OF_MEMORY` | tests |
| 15 | `running_coupling_*` whose Runge-Kutta state overflows: "result is NaN", at an α₀ of 10²⁰⁰ | the same code, from the same check of the result, whose text has the infinity that hisab 3.6.0 returns: "result is -inf". *(Until M4 this row said that hisab 3.6.0 refuses such a state, with "RK4 failed". It does not. That text and its event stand in both libraries, and no argument reaches them.)* | code |
| 16 | a float read from JSON can be off in the last place when serde_json is built without `float_roundtrip`, its default (measured by tara, its ADR 002 row 15) | correctly rounded, so every value written reads back to the bit | tests |
| 17 | an error's text always exists | an error whose text cannot be allocated keeps its code, and has an empty message | tests |
| 18 | serde_json passes over the value of a key that the type has not, however deep it nests, and does not look inside its strings | a document nested past 128 levels, or with half of a surrogate pair, is refused wherever that is | golden rows |
| 19 | a refused document's text is serde_json's: what it expected, the line and the column | the port's: `<field>: missing`, `<field>: expected a number`, or the parser's reason and the byte | code |
| 20 | `HISAB_MIMAMSA_LOG` is an `EnvFilter` list: a level for each module, any crate or span, by prefix | one level for the whole library: a list of levels and `hisab_mimamsa[=level]` items gives the level that Rust gives. Any other item, `hisab=debug` included, refuses the list with a warning, and the default stands. In `mimamsa_log_init_with_level`'s default such an item is passed over, and with none left the level is error, where Rust is off if the list named another target | golden rows |
| 21 | an event is a line that tracing-subscriber's formatter writes; without a subscriber it goes nowhere | the same target, message and fields after sakshi's own prefix, once `mimamsa_log_init` or `mimamsa_log_init_with_level` was called; before that, nothing | tests |
| 22 | `require_all_finite(&[f64], …)` | a pointer and a count. A negative count is `Computation` | tests |
| 23 | a function marked `ret` logs what it returns, `return=Ok(…)` or `return=Err(…)`, as `Debug` text | `return=Ok(…)` with the same text, on a success only. A refusal has its code, its message and, where 1.0.1 has one, its event | tests |

### Accuracy

Values the port repairs (D7). P3 and P4 confirmed A1 to A14 on 2026-12-22, and the maintainer accepted the constants of A11 to A13 the same day ([port-parity](../development/port-parity.md)); M5 found A15 on 2026-12-23. R*n* is the candidate in
the [port plan](../development/hisab-mimamsa-port-plan.md) §3.3. "Units" are the truth gate's ([ADR 008](008-two-gates-truth-and-bits.md)), whose
limit is 16. `truth_check.py --old` runs 1.0.1's formula of every row and requires it to fail somewhere, so no row is here without a reason.

| # | Where | Rust 1.0.1 | Cyrius 2.0.0 | Measured |
|---|---|---|---|---|
| A1 (R1) | `manifestation_intensity`; so `FixedPointState`, `BridgeOutput`, Scales 6 and 7 | `1 − Ω_Λ/E²`, two nearly equal numbers as z → −1 | `(E² − Ω_Λ)/E²` where the ratio is above ½, the first term summed without Ω_Λ | 3·10¹⁰ units against 1.9. At z = −0.999999, Planck's parameters: **0**, and exactly 4.599·10⁻¹⁹ |
| A2 (R2) | `unity_param` in `FixedPointState` and `BridgeOutput` | `1 − (1 − ratio)` | the entropy ratio itself, which is the same quantity. The fixed point's `at_redshift` does not call `unity_parameter`, so its trace has no span of that name; the scale bridge's calls `entropy_ratio` once more, so its trace has one span of that name that 1.0.1's has not | 2·10¹⁵ units against 2.4. At z = 10⁵: 1.11·10⁻¹⁶, and exactly 7.19·10⁻¹⁷ |
| A3 (R3) | `manifestation_intensity_slope`, `convergence_rate`, `entropy_ratio` | the slope is 0 once the rounded ratio reaches 0 or 1, and E⁴ overflows. `entropy_ratio` is refused as NaN past z of about 10⁷⁷ without radiation, with matter or not | the slope as `(Ω_Λ/E²)·(E²′/E²)`, 0 only where the exact ratio is held; E² by Horner's rule, and a universe of Ω_Λ alone has a ratio of 1 at every z | At z = −0.999999: **0**, and exactly 1.380·10⁻¹² |
| A4 (R4) | `scalar_propagator_position_space`, the cutoff's logarithm | `ln((Λ − m)/(Λ + m))`, the logarithm of a number near 1 | `ln_1p(−2m/(Λ + m))` | At t = 0, m = 1 the imaginary part is off by 2·10⁻⁵ of itself at Λ = 10¹², and is **0** at 10¹⁷ |
| A5 (R5) | `age_of_universe`, `lookback_time`, the four distances; `scalar_propagator_position_space`'s sum | each node from the one before by a multiplication, and a plain sum | the node afresh from `exp` every 16 steps, and a compensated sum. The rule and its step count stay | At n = 3,000: 103 to 391 units against 2 to 6. The lookback time to z = 3 is off by 1.3·10⁻¹³ of itself, against 7·10⁻¹⁶ |
| A6 (R9) | the sign of a longitude (`element_balance`, `modality_balance`), its house (`house_emphasis`), and an aspect's angle (`aspect_tension_harmony`) | the longitude is rounded into [0, 360) first | decided from the exact remainder | 58 of 415 longitudes on and beside a boundary had the next sign's index, 57 of 402 the wrong house. A tiny negative longitude was in Aries, not Pisces. An aspect of −82.00000000000001° was no square: tension 0, not 1 |
| A7 (R7) | the ends of binary64's range, 26 functions: the table below | a power or a product overflows or underflows on the way to an ordinary result | the same factors in another order, or scaled | 0 with success, digits lost, or a refusal |
| A8 (R8) | `velocity_addition` | `(u + v)/(1 + uv/c²)` | u or v itself where it is ±c, and held at ±c | **Above c** for 30,147 of 400,000 pairs within 10⁻⁶ of c, by an ulp: such a speed is refused when it is given back |
| A9 (R6) | `scalar_propagator`, `fermion_propagator_scalar`, `gauge_boson_propagator`, `tree_level_amplitude` | hisab 1.4.0's division, which squares the divisor | hisab 3.6.0's `cx_div_into` | At E = 2·10⁷⁷ GeV: **0 with success**, and exactly 2.5·10⁻¹⁵⁵ |
| A10 | `interval_type`; `check_momentum_conservation`, `verify_mandelstam_identity` | • squares that underflow or overflow make any vector `Lightlike`<br>• a tolerance of ∞ makes any lines conserve momentum | • the vector is scaled first: its class does not depend on its units<br>• refused, as not finite | • (10⁻²⁰⁰, 0, 0, 0) was `Lightlike`, and is timelike<br>• two lines of 1.5·10³⁰⁸ GeV in and one of 10³⁰⁸ out were conserved |
| A11 (R10) | `HBAR`, `MPC_IN_KM`, `H0`, `HBAR_C_SQ_GEV2_FM2`, `HBAR_C_SQ_GEV2_MB` | cut after ten or eleven digits | their exact definitions, rounded once. | +6.1·10⁻¹⁰, +1.6·10⁻¹⁰, −1.6·10⁻¹⁰, +4.8·10⁻¹², +4.8·10⁻¹² of themselves, and as much in everything they are a factor of |
| A12 (R12) | `scale_coupling_qed` | runs from M_Z with α's value at zero energy, 1/137.036 | runs from the PDG's α̂(M_Z) = 1/127.952, a new constant `MIMAMSA_ALPHA_MZ`. | every result was 6.6 % low: α(1 TeV) is 0.007847, not 0.007325 |
| A13 (R11) | `planck2018()`'s Ω_r | 9.15·10⁻⁵, with no source; it belongs to h = 0.676 | photons at 2.7255 K and 3.046 massless neutrinos at h = 0.674: 9.209605450980756·10⁻⁵, and Ω_Λ closes with it. | +0.65 % |
| A14 (R14) | `running_coupling_qed`, `running_coupling_qcd` | hisab 1.4.0's `rk4` adds the same correction again at every step, so more steps make it worse | hisab 3.6.0's `num_rk4_steps` | 3.6·10⁴ units against 3.3. α_s from M_Z to 1 TeV in 10,000 steps: off by 8·10⁻¹², against an ulp |
| A15 | `cosmic_phase`; so `FixedPointState` | Ω_r(1 + z)⁴ against Ω_m(1 + z)³ and Ω_Λ. Past z of 5.6·10¹⁰² the cube is an infinity, and an Ω_m of 0 times it is NaN | the first two are compared without the (1 + z)³ that they share, and a density of 0 stays 0 | Ω_r = 10⁻⁴, Ω_Λ = 0.9999 and no matter, at z = 10¹⁰³: **`DarkEnergyDominated` with success**, and exactly `RadiationDominated` |

**A7's functions.** Each formula is 1.0.1's with its factors in another order, unless a cell says more.

| Function | 1.0.1 went wrong at | How |
|---|---|---|
| `kinetic_energy` | m = 10³⁰⁰ kg, v = 10⁻¹⁶⁰ m/s | β² underflows: 0 with success |
| `hawking_temperature` | m = 10⁻²⁸⁰ kg | the last four digits lost, and more below |
| `bekenstein_hawking_entropy`, `black_hole_information_bits` | m = 10⁻¹³⁰ kg: 0 with success, and exactly 3.66·10⁻²⁶⁷ J/K | r_s² underflows. The information is computed directly: its trace has the span of `schwarzschild_radius` alone, and a result past the largest double is always called `information_content_bits`, where 1.0.1 has `bekenstein_hawking_entropy` for the largest masses |
| `evaporation_time` | m = 5.4·10¹⁰⁴ kg | refused, and exactly 1.3·10²⁹⁸ s |
| `schwarzschild_effective_potential` | r and ℓ below 10⁻¹⁶² m or above 10¹⁵⁴ | refused as NaN, or 0. (ℓ/r)² is the square of the quotient |
| `light_deflection_weak_field` | b = 10²⁹² m | 0 with success |
| `shapiro_delay` | b below 10⁻¹⁵⁴ m | digits lost, or refused |
| `einstein_ring_radius`, `critical_surface_density` | distances whose product leaves the range | 0 with success, digits lost, or refused |
| `critical_density` | H below 10⁻¹⁵⁴ s⁻¹ | digits lost |
| `FourMomentum::spatial_magnitude` | components below 10⁻¹⁶² GeV or above 7.7·10¹⁵³ | 0 with success, or refused. Scaled by the largest component |
| `running_coupling_qed_analytic`, `running_coupling_qcd_analytic`, `scale_coupling_qed` | μ/μ₀ outside the range | 0 with success, or a pole that is not there: ln μ − ln μ₀ |
| `zero_point_energy_sum`, `casimir_force_per_area`, `casimir_energy_per_area` | L = 10³⁰² m; d below 10⁻⁸⁰ and 10⁻¹⁰⁸ m | 0 with success for the sum; digits lost, then a refusal, for the plates |
| `regularized_vacuum_energy_density`, `vacuum_energy_density_dimreg` | Λ = 3·10⁷⁷ GeV; μ of 10⁻¹⁷⁰ or 10¹⁷⁰ GeV | refused, or digits lost |
| `differential_cross_section_2to2`, `total_cross_section_2to2_massless` | s = 10³⁰⁶ GeV² | 0 with success |
| `bekenstein_bound`, `holographic_bound`, `cosmological_horizon_entropy` | R·E = 10⁻³⁰² J·m; A = 10⁻³⁰² m²; H = 10¹⁸³ s⁻¹ | 0 with success |
| `bridge_scale_5`'s filamentarity | eigenvalues whose range passes the largest double | **NaN with success**, or 0 |

**What stays as 1.0.1 has it**, measured and written down so that nobody repairs it unasked:

- **A propagator loses digits where p² does**: momenta below about 10⁻¹⁴⁰ GeV. A tree-level amplitude loses them where a partial product of
  its lines is below 10⁻³⁰⁸ (R6 repairs the division, not this).
- **The subnormal range has no digits to give**: a speed below about 10⁻²⁹⁰ m/s in a boost, or a radius below 10⁻³⁰⁰ m beside its horizon.
- **Beside the mass shell** p² − m² is rounding noise. Where that noise is far above ε, no arithmetic can place the row beside its pole.
- **A result within a factor of the constant in front of the largest double can still be refused**: the dimensional regularisation, the
  Bekenstein bound and the cross sections. So can a weak-field angle past 10²⁸¹ radians.
- **`thermal_temperament`** (Scale 4) is the difference of two logarithms near 2,400 K, at 7.8 units.
- **H(z) in a universe of Ω_Λ alone** is refused as NaN past z of about 1.3·10¹⁵⁴, where (1 + z)² is an infinity, and so are the integrals over it.
  It is a refusal of an ordinary number, not a wrong one.
- **`cosmic_phase` where a density leaves the range**: an Ω_Λ above 10¹⁷³ against another density below 10⁻¹⁷⁵ can be given the wrong phase, 10 times
  in 300,000 universes drawn to provoke it. 1.0.1 was wrong 25,077 times on the same ones.
- **The orbital speed** never passed c in 120,000 radii just outside 1.5 r_s, so it keeps 1.0.1's formula.

## Consequences

- **Positive** — a consumer reads one table to migrate.
- **Negative** — the register has to be kept current in every part; the surface gate enforces the API half of it.

## Alternatives considered

- **Record differences in the CHANGELOG only.** Rejected: a gate cannot read prose.
