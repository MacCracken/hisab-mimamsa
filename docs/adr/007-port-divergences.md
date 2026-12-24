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
| 10 | the `logging` feature, and tracing's line format | `-D MIMAMSA_LOGGING`, and sakshi's line format (D16), on standard error, where 1.0.1 wrote to standard output. A span writes a line when it opens and one, with its time, when it closes, where 1.0.1 showed it only in front of an event's text; it has a name and no arguments, which 1.0.1's have but for what `skip` leaves out | each span's and event's level and name |
| 11 | the constants a module re-exports (`lorentz::C`, `metric::G`) | one name each | surface parity |
| 12 | `Clone` and `PartialEq` | struct copies and `_eq`; `_clone` for a vertex and a diagram, which own lists (D17). A `MimamsaError`, which was not `Clone`, is not to be copied | tests |
| 13 | `Debug` text on every type | not carried: JSON is the text form (D17) | — |
| 14 | messages are owned `String`s, and an allocation that fails aborts | a failed allocation gives `MIMAMSA_ERR_OUT_OF_MEMORY` | tests |
| 15 | `running_coupling_*` whose Runge-Kutta state overflows: "result is NaN", at an α₀ of 10²⁰⁰ | the same code. A state that falls has come below 0 first, and the text is row A20's *(2.0.0's was "result is -inf")*; at μ = μ₀ it is a NaN there too, and has 1.0.1's text. *(Until M4 this row said that hisab 3.6.0 refuses such a state, with "RK4 failed". It does not. That text and its event stand in both libraries, and no argument reaches them.)* | code |
| 16 | a float read from JSON can be off in the last place when serde_json is built without `float_roundtrip`, its default (measured by tara, its ADR 002 row 15) | correctly rounded, so every value written reads back to the bit | tests |
| 17 | an error's text always exists | an error whose text cannot be allocated keeps its code, and has an empty message | tests |
| 18 | serde_json passes over the value of a key that the type has not, however deep it nests, and does not look inside its strings | a document nested past 128 levels, or with half of a surrogate pair or a byte that is not UTF-8 in a string, is refused wherever that is | golden rows, and a test for the byte |
| 19 | a refused document's text is serde_json's: what it expected, the line and the column | the port's: `<field>: missing`, `<field>: expected a number`, or the parser's reason and the byte | code |
| 20 | `HISAB_MIMAMSA_LOG` is an `EnvFilter` list: a level for each module, any crate or span, by prefix | one level for the whole library: a list of levels and `hisab_mimamsa[=level]` items gives the level that Rust gives. Any other item, `hisab=debug` included, refuses the list with a warning, and the default stands. In `mimamsa_log_init_with_level`'s default such an item is passed over, and with none left the level is error, where Rust is off if the list named another target | golden rows |
| 21 | an event is a line that tracing-subscriber's formatter writes; without a subscriber it goes nowhere | the same target, message and fields after sakshi's own prefix, once `mimamsa_log_init` or `mimamsa_log_init_with_level` was called; before that, nothing, though the program has set up sakshi itself and gets the spans. That call sets the level of the whole process, where 1.0.1's `init` did not replace a subscriber. A line of sakshi's has 256 bytes: an event whose text is longer than 225, as a black hole's `return=Ok(…)` always is, goes as two, parted between two fields, each with the target | tests |
| 22 | `require_all_finite(&[f64], …)` | a pointer and a count. A negative count is `Computation` | tests |
| 23 | a function marked `ret` logs what it returns, `return=Ok(…)` or `return=Err(…)`, as `Debug` text | `return=Ok(…)` with the same text, on a success only. A refusal has its code, its message and, where 1.0.1 has one, its event | tests |
| 24 | `running_coupling_qcd_analytic`, and so `scale_coupling_qcd`, calls its Landau pole "infrared" whatever the number of flavours, in the error and in the event | "ultraviolet" for 17 flavours or more, whose pole lies above μ₀. The text for fewer is the same | golden rows |

### Accuracy

Values the port repairs (D7). P3 and P4 confirmed A1 to A14 on 2026-12-22, and the maintainer accepted the constants of A11 to A13 the same
day ([port-parity](../development/port-parity.md)); M5 found A15 on 2026-12-23, and the [audit of 2.0.0](../audit/2026-12-24-audit.md) A16 to A22
the day after. Those, and what another row says of 2.0.1, hold since 2.0.1. R*n* is the candidate in the
[port plan](../development/hisab-mimamsa-port-plan.md) §3.3. "Units" are the truth gate's ([ADR 008](008-two-gates-truth-and-bits.md)), whose
limit is 16. `truth_check.py --old` runs 1.0.1's formula of every row and requires it to fail somewhere, so no row is here without a reason.

| # | Where | Rust 1.0.1 | Cyrius 2.0.0 | Measured |
|---|---|---|---|---|
| A1 (R1) | `manifestation_intensity`; so `FixedPointState`, `BridgeOutput`, Scales 6 and 7 | `1 − Ω_Λ/E²`, two nearly equal numbers as z → −1 | `(E² − Ω_Λ)/E²` where the ratio is above ½, the first term summed without Ω_Λ | 3·10¹⁰ units against 1.9. At z = −0.999999, Planck's parameters: **0**, and exactly 4.599·10⁻¹⁹ |
| A2 (R2) | `unity_param` in `FixedPointState` and `BridgeOutput` | `1 − (1 − ratio)` | the entropy ratio itself, which is the same quantity. The fixed point's `at_redshift` does not call `unity_parameter`, so its trace has no span of that name. The scale bridge's has the spans of 1.0.1's *(2.0.0's had one of `entropy_ratio` more)* | 2·10¹⁵ units against 2.4. At z = 10⁵: 1.11·10⁻¹⁶, and exactly 7.19·10⁻¹⁷ |
| A3 (R3) | `manifestation_intensity_slope`, `convergence_rate`, `entropy_ratio` | the slope is 0 once the rounded ratio reaches 0 or 1, and E⁴ overflows. `entropy_ratio` is refused as NaN past z of about 10⁷⁷ without radiation, with matter or not | the slope as `(Ω_Λ/E²)·(E²′/E²)`, 0 only where the exact ratio is held; E² by Horner's rule, and a universe of Ω_Λ alone has a ratio of 1 at every z. Where E² is an infinity Ω_Λ is divided by its factors in turn (since 2.0.1: 2.0.0's ratio was 0, for one beside a small Ω_k alone past z of 10¹⁵⁴) | At z = −0.999999: **0**, and exactly 1.380·10⁻¹² |
| A4 (R4) | `scalar_propagator_position_space`, the cutoff's logarithm | `ln((Λ − m)/(Λ + m))`, the logarithm of a number near 1 | `ln_1p(−2m/(Λ + m))` from Λ = 3m on, where the quotient is ½; below, 1.0.1's, whose Λ − m is exact beside m. (2.0.0 had `ln_1p` there too: it lost digits as Λ → m, and for m = 1 it refused the next f64) | At t = 0, m = 1 the imaginary part is off by 2·10⁻⁵ of itself at Λ = 10¹², and is **0** at 10¹⁷ |
| A5 (R5) | `age_of_universe`, `lookback_time`, the four distances; `scalar_propagator_position_space`'s sum | each node from the one before by a multiplication, and a plain sum | the node afresh from `exp` every 16 steps, and a compensated sum. The rule and its step count stay | At n = 3,000: 103 to 391 units against 2 to 6. The lookback time to z = 3 is off by 1.3·10⁻¹³ of itself, against 7·10⁻¹⁶ |
| A6 (R9) | the sign of a longitude (`element_balance`, `modality_balance`), its house (`house_emphasis`), and an aspect's angle (`aspect_tension_harmony`) | the longitude is rounded into [0, 360) first | decided from the exact remainder | 58 of 415 longitudes on and beside a boundary had the next sign's index, 57 of 402 the wrong house. A tiny negative longitude was in Aries, not Pisces. An aspect of −82.00000000000001° was no square: tension 0, not 1 |
| A7 (R7) | the ends of binary64's range, 30 functions: the table below | a power or a product overflows or underflows on the way to an ordinary result | the same factors in another order, or scaled | 0 with success, digits lost, or a refusal |
| A8 (R8) | `velocity_addition` | `(u + v)/(1 + uv/c²)` | u or v itself where it is ±c, and held at ±c | **Above c**, by an ulp, for 30,147 of 400,000 pairs whose distances from c were drawn evenly in the logarithm from 10⁻¹⁶ to 10⁻⁶ of c: such a speed is refused when it is given back |
| A9 (R6) | `scalar_propagator`, `fermion_propagator_scalar`, `gauge_boson_propagator`, `tree_level_amplitude` | hisab 1.4.0's division, which squares the divisor | hisab 3.6.0's `cx_div_into` | At E = 2·10⁷⁷ GeV: **0 with success**, and exactly 2.5·10⁻¹⁵⁵ |
| A10 | `interval_type`; `check_momentum_conservation`, `verify_mandelstam_identity` | • squares that underflow or overflow make any vector `Lightlike`<br>• a tolerance of ∞ makes any lines conserve momentum | • the vector is scaled first: its class does not depend on its units<br>• refused, as not finite | • (10⁻²⁰⁰, 0, 0, 0) was `Lightlike`, and is timelike<br>• two lines of 1.5·10³⁰⁸ GeV in and one of 10³⁰⁸ out were conserved |
| A11 (R10) | `HBAR`, `MPC_IN_KM`, `H0`, `HBAR_C_SQ_GEV2_FM2`, `HBAR_C_SQ_GEV2_MB` | cut after ten or eleven digits | their exact definitions, rounded once. | +6.1·10⁻¹⁰, +1.6·10⁻¹⁰, −1.6·10⁻¹⁰, +4.8·10⁻¹², +4.8·10⁻¹² of themselves, and as much in everything they are a factor of |
| A12 (R12) | `scale_coupling_qed` | runs from M_Z with α's value at zero energy, 1/137.036 | runs from the PDG's α̂(M_Z) = 1/127.952, a new constant `MIMAMSA_ALPHA_MZ`. | at the Z's mass 1.0.1 was 6.6 % low, and it is 6.5 to 6.7 % under the port from 1 MeV to 1 TeV: α(1 TeV) is 0.007847, not 0.007325. Both run with the electron's loop alone, as 1.0.1's β-function documents, so below the Z's mass neither has the measured α: the port is 3.6 % high at the tau's (1/133.472, PDG 2020) and 5.0 % at the electron's (1/137.036), where 1.0.1 was 3.2 and 1.8 % low. Below 2.3 GeV 1.0.1's was the nearer |
| A13 (R11) | `planck2018()`'s Ω_r | 9.15·10⁻⁵, with no source; it belongs to h = 0.676 | photons at 2.7255 K and 3.046 massless neutrinos at h = 0.674: 9.209605450980756·10⁻⁵, and Ω_Λ closes with it. | +0.65 % |
| A14 (R14) | `running_coupling_qed`, `running_coupling_qcd` | hisab 1.4.0's `rk4` adds the same correction again at every step, so more steps make it worse | hisab 3.6.0's `num_rk4_steps` | 3.6·10⁴ units against 3.3. α_s from M_Z to 1 TeV in 10,000 steps: off by 8·10⁻¹², against an ulp |
| A15 | `cosmic_phase`; so `FixedPointState` | Ω_r(1 + z)⁴ against Ω_m(1 + z)³ and Ω_Λ. Past z of 5.6·10¹⁰² the cube is an infinity, and an Ω_m of 0 times it is NaN | the first two are compared without the (1 + z)³ that they share, and a density of 0 stays 0 | Ω_r = 10⁻⁴, Ω_Λ = 0.9999 and no matter, at z = 10¹⁰³: **`DarkEnergyDominated` with success**, and exactly `RadiationDominated` |
| A16 | `lorentz_factor`, so the times, lengths, energies, the momentum and the boosts that take γ; `doppler_factor`; `velocity_addition` of opposite speeds; `boost_x` of an event on or beside the light cone | 1 − β, 1 + uv/c² and ct − βx from the rounded v/c and uv/c² | 1 − v/c as (c − v)/c from c/2 on, where c − v is exact; there also ct − βx, where it is under ct/2, as (ct − x) + (1 − β)x, and x − βct alike; and 1 + uv/c² below ½ as a + b − ab, a and b being 1 − \|u\|/c and 1 − \|v\|/c | Within the gate's bound, whose input spread lets v's last place move; held since 2.0.1 to v as it is. γ at c − 1 m/s: 12243.2114961, and exactly 12243.2115578; an ulp below c it is 5 % low. A photon's energy at c − 1 m/s: 4.08389580622·10⁻⁵ of what it was, and exactly 4.08389578561·10⁻⁵ |
| A17 | `schwarzschild_effective_potential` | 1 − r_s/r, from the rounded r_s/r | (r − r_s)/r where r_s/r is above ½: the difference is exact there. So is \|ℓ\| − r where (ℓ/r)² − 1 of a spacelike geodesic is under ½, and it is taken as (\|ℓ\| − r)/r·(1 + \|ℓ\|/r) | Within the gate's bound, whose input spread lets the radii's last places move; held since 2.0.1 to the radii as they are. r_s = 2,953 m, r a micrometre more, ℓ = 5,000 m: 1.30948316·10⁻⁹, and exactly 1.30948300·10⁻⁹ |
| A18 | `age_of_universe`, `lookback_time`, the four distances | where a closed universe has bounced, H² < 0 on a stretch of z and there is no integral across it. A node there gives `Computation`, "result is NaN"; nodes that all step over it give a time or a distance to a redshift the universe never had | the least E² on the way is found first, and `InvalidCosmology` for every n where it is not above 0. An H² of 0 today or at z, "result is inf" in 1.0.1, is refused so too. It logs an event that 1.0.1 has not, "integration requires H² > 0 all the way" | H₀ = 70, Ω_m = 0.3, Ω_Λ = 1.72, Ω_k = −1.02, with H² < 0 from z = 1.1003 to 1.4252. Since z = 1100, by 10 steps **1.35·10¹⁸ s with success**, by 1,000 a NaN |
| A19 | `comoving_distance`, and the three distances made from it | past z of 1.3·10¹⁵⁴ E² is an infinity and the integrand 0, which is 1/√Ω_k in a universe of curvature, with Ω_Λ or without | (1 + z)² is taken out of the root there | Ω_k = 1 at z = 10³⁰⁰: **4.69·10²⁸ m with success**, and exactly 9.13·10²⁸ |
| A20 | `running_coupling_qed`, `running_coupling_qcd` | a coupling that falls comes to 0 or below where a step is too long for Runge and Kutta's method, 1/α growing by more than 1.74 times itself, and is returned, or refused as NaN once it has run off to −∞ | refused, `Computation`: "n_steps is too small: the coupling came to 0 or below". Enough steps give what they gave | α_s from M_Z to 10¹⁶ GeV with 6 flavours: **−10.7 with success** by one step and −0.59 by two, and at one loop 0.0225 |
| A21 | `running_coupling_qed`, `running_coupling_qcd` | steps from ln μ₀ to ln μ, each rounded by itself: their difference has lost the digits of a μ close to μ₀, the more so the farther the two are from 1 GeV | steps from 0 to ln(μ/μ₀), on which β does not depend | 106 units against 0.8, over every scale and number of flavours the functions take. α_s = 0.3319 at 9.36·10¹⁴ GeV with 176 flavours, run to 0.99999999 of that by 10 steps, is off by 4·10⁻¹⁵ of itself, against 2·10⁻¹⁶ |
| A22 | `redshift_from_scale_factor` | 1/a − 1, from the rounded 1/a | (1 − a)/a for a from ½ to 2, where 1 − a is exact | Within the gate's bound, whose input spread lets a's last place move; held since 2.0.1 to a as it is. a = 0.999999999999: 1.00008890058·10⁻¹², and exactly 9.99977878281·10⁻¹³ |

**A7's functions.** Each formula is 1.0.1's with its factors in another order, unless a cell says more.

| Function | 1.0.1 went wrong at | How |
|---|---|---|
| `kinetic_energy` | m = 10³⁰⁰ kg, v = 10⁻¹⁶⁰ m/s | β² underflows: 0 with success |
| `schwarzschild_orbital_velocity` (2.0.1) | GM/r or GM below 10⁻³⁰⁸: 1 kg at 10³⁰⁰ m, 10⁻³⁰ kg at 10²⁹⁰ m | digits lost, or 0 with success. √G·(√m/√r) there, and 1.0.1's formula everywhere else |
| `hawking_temperature` | m = 10⁻²⁸⁰ kg | the last four digits lost, and more below |
| `bekenstein_hawking_entropy`, `black_hole_information_bits` | m = 10⁻¹³⁰ kg: 0 with success, and exactly 3.66·10⁻²⁶⁷ J/K | r_s² underflows. The information is computed directly: its trace has the span of `schwarzschild_radius` alone, and a result past the largest double is always called `information_content_bits`, where 1.0.1 has `bekenstein_hawking_entropy` for the largest masses |
| `evaporation_time` | m = 5.4·10¹⁰⁴ kg | refused, and exactly 1.3·10²⁹⁸ s |
| `schwarzschild_effective_potential` | r and ℓ below 10⁻¹⁶² m or above 10¹⁵⁴ | refused as NaN, or 0. (ℓ/r)² is the square of the quotient. Since 2.0.1 also ℓ/r above 1.3·10¹⁵⁴ beside the horizon |
| `light_deflection_weak_field` | b = 10²⁹² m | 0 with success. *(2.0.0 refused an angle past 5·10²⁸¹ radians, which 1.0.1 gave and 2.0.1 gives.)* |
| `shapiro_delay` | b below 10⁻¹⁵⁴ m, or 4r₁r₂/b² past the largest double: b of 10⁻¹⁴³ m between points at 1 au | digits lost, or refused. The second is right since 2.0.1, by the logarithms' sum: 2.0.0 refused it too |
| `einstein_ring_radius`, `critical_surface_density` | distances whose product leaves the range | 0 with success, digits lost, or refused |
| `critical_density` | H below 10⁻¹⁵⁴ s⁻¹ | digits lost |
| `FourMomentum::spatial_magnitude` | components below 10⁻¹⁶² GeV or above 7.7·10¹⁵³ | 0 with success, or refused. Scaled by the largest component |
| `running_coupling_qed`, `running_coupling_qcd`, `running_coupling_qed_analytic`, `running_coupling_qcd_analytic`, `scale_coupling_qed`, and with 17 flavours or more `scale_coupling_qcd` | μ/μ₀ outside the range | a pole that is not there, or, from the closed forms, digits lost and 0 with success: ln μ − ln μ₀ |
| `zero_point_energy_sum`, `casimir_force_per_area`, `casimir_energy_per_area` | L = 10³⁰² m; d below 10⁻⁸⁰ and 10⁻¹⁰⁸ m | 0 with success for the sum; digits lost, then a refusal, for the plates |
| `regularized_vacuum_energy_density`, `vacuum_energy_density_dimreg` | Λ = 3·10⁷⁷ GeV; μ of 10⁻¹⁷⁰ or 10¹⁷⁰ GeV | refused, or digits lost |
| `differential_cross_section_2to2`, `total_cross_section_2to2_massless` | s = 4·10³⁰⁶ GeV² | 0 with success. *(2.0.0 refused a result within a factor of 632 and of 50 of the largest double, which 1.0.1 gave and 2.0.1 gives.)* |
| `bekenstein_bound`, `holographic_bound`, `cosmological_horizon_entropy` | R·E = 10⁻³⁰² J·m; A = 10⁻³⁰² m²; H = 10¹⁸³ s⁻¹ | 0 with success. *(2.0.0 refused Bekenstein's bound for every radius above 6.5·10³⁰⁴ m, however small the bound, which 1.0.1 gave and 2.0.1 gives.)* |
| `bridge_scale_5`'s filamentarity | eigenvalues whose range passes the largest double | **NaN with success**, or 0 |

**What stays**, measured and written down so that nobody repairs it unasked. It is as 1.0.1 has it, unless an entry says otherwise:

- **A lens's distances subtract**: `einstein_ring_radius` and `critical_surface_density` take d_ls as d_source − d_lens, which 1.0.1 says of its
  private helper alone. It holds in space that does not expand. `src/lensing.cyr` says what to give for a lens at a redshift.
- **`scalar_propagator_position_space` keeps its name and its refusal's text**, "the massless propagator diverges at zero separation". What it
  gives is the propagator of zero momentum, e^(−im|t|)/2m in GeV⁻¹. Between two events at one place it is (m/8π|t|)(Y₁(m|t|) + iJ₁(m|t|)) GeV².
- **A tree-level amplitude's regulator is 10⁻¹⁰ GeV²** whatever the momenta, so it is the diagram's only where each |p² − m²| is far above that:
  for a photon, 100 keV and more.
- **A closed universe's distances can be below 0**: past its far side the sine of Hogg's equation 16 is, and the image is inverted. The length is
  the distance's size.
- **A propagator loses digits where p² does**: momenta below about 10⁻¹⁴⁰ GeV. A tree-level amplitude loses them where a partial product of
  its couplings or of its lines is below 10⁻³⁰⁸, down to 0 with success, and is refused where one passes the largest double (R6 repairs the
  division, not this).
- **A mass above 1.34·10¹⁵⁴ GeV**, whose square is an infinity: `scalar_propagator` gives −0 − 0i, which is wrong only for an energy within about
  a tenth of the mass. This one is new: 1.0.1 refused every such mass, as NaN (row A9's division).
- **`scalar_propagator_position_space` at the ends of the range**: each term is divided by E² before it is multiplied by the step. For a mass below
  about 10⁻¹⁵⁴ GeV it is refused, except at t = 0 and at times far below 1/m. For one above about 10¹⁵⁵ GeV its imaginary part loses digits, all of
  them with a cutoff 10¹⁴ times the mass. For a mass under 10⁻³⁰⁸ of the cutoff 2m/(Λ + m) leaves the normal range, and the imaginary part at t = 0
  loses its digits, down to 0 with success. With a cutoff above about 10¹⁵⁴ GeV it loses digits at short times too.
- **The closed forms of the running couplings from an α₀ above about 10³⁰⁵** can be 0 with success: α₀ times its factors passes the largest double.
- **The two β-functions are refused** where the result is within a factor of the constant in front of the largest double.
- **The subnormal range has no digits to give**: a speed below about 10⁻²⁹⁰ m/s in a boost, or a radius below 10⁻³⁰⁰ m beside its horizon; and an h0
  below 6.9·10⁻²⁸⁹ km s⁻¹ Mpc⁻¹, whose value in s⁻¹ is subnormal, though H(z), a time or a distance made from it may not be.
- **Beside the mass shell** p² − m² is rounding noise. Where that noise is far above ε, no arithmetic can place the row beside its pole.
- **`thermal_temperament`** (Scale 4) is the difference of two logarithms near 2,400 K, at 7.93 units.
- **H(z) where E² or (1 + z)² passes the largest double** is refused, though H is an ordinary number: past z of about 1.2·10⁷⁸ in Planck's universe,
  5.6·10¹⁰² in one of matter alone, and 1.3·10¹⁵⁴ in one without matter or radiation. With Ω_Λ alone the integrals are refused there too. It is a
  refusal of an ordinary number, not a wrong one.
- **`cosmic_phase` past z of about 5.6·10¹⁰²**, where (1 + z)³ is an infinity: matter or radiation is given as the leader over every Ω_Λ, also over one
  above its density at that z, which is then more than 1.8·10³⁰⁸ times Ω_m, or Ω_r(1 + z). 1.0.1 was wrong there and, by row A15, elsewhere: 25,077
  times in 300,000 universes drawn to provoke it, and the port 10 times.
- **An Ω_Λ more than 10²⁹² times all else**, past z of 1.3·10¹⁵⁴: Ω_k is then counted alone, so a distance and a time are too long. Where Ω_k is
  10⁻³⁰⁸ of it that is up to 5 % along the line of sight, 14 % across it and 2·10⁻⁴ in time by 2,000 steps, and more by fewer. The entropy ratio can
  be refused. The intensity's slope is 0 wherever E² or (1 + z)² is an infinity, though for an Ω_Λ some 10¹⁵⁴ times Ω_k it is an ordinary number.
- **A distance where Ω_m or Ω_r is past about 10²⁷⁷, and a time where it is past 10²⁹³**, lose digits: E²/(1 + z)² passes the largest double at
  redshifts that still count. And past densities of about 10¹⁵⁴, or where none is above 10⁻¹⁵⁴, the least H² between two redshifts is not looked for
  (row A18), only that at the two.
- **A distance across curved space at a far redshift** is the sinh of about ln(1 + z), which counts that number's rounding ln(1 + z) times. In a
  universe without matter or radiation the transverse, luminosity and angular diameter distances pass 16 units from z of about 10⁹, and are at 230
  at 10¹⁵⁰. So does the distance in one of Ω_Λ alone, by its nodes: 33 units at 10³⁰. The truth gate samples both to 10⁴, where the worst seen is 9.
- **The orbital speed** never passed c in 120,000 radii just outside 1.5 r_s, so it keeps 1.0.1's formula wherever GM and GM/r are normal numbers
  (row A7). With its roots taken apart it is c itself at some of them.

## Consequences

- **Positive** — a consumer reads one table to migrate.
- **Negative** — the register has to be kept current in every part; the surface gate enforces the API half of it.

## Alternatives considered

- **Record differences in the CHANGELOG only.** Rejected: a gate cannot read prose.
