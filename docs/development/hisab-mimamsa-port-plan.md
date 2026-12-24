# hisab-mimamsa Rust → Cyrius port plan

> **Plan of record.** The maintainer accepted D1–D20 (§0.2) on 2026-12-20 ("Accept all").
> [ADR 006](../adr/006-cyrius-port-rust-spec-accuracy-reference.md) records them.
> **M0 to M7 are done (2026-12-22 to 2026-12-23), and `VERSION` is 2.0.0.** The tag is the maintainer's. M0 began on the maintainer's word
> ("Start M0"). Its start gate was a hisab release that meets §5: **hisab 3.6.0**, tagged 2026-12-20, checked here on 2026-12-22. The Rust
> tree is in `rust-old/`. How each part went is in [`state.md`](state.md).
>
> **The goal**, in the maintainer's words (2026-12-20): "Rust is taken as functionality and features - accuracy is the oracle.
> Moving away from Rust do not make oracles in that language. Bridges can be held until after primary port process."
>
> **hisab comes first.** The maintainer, the same day: "hisab will need to be update soon to catch all the updated match added to
> cyrius and ganita", and "I want the hisab update to be definitely a requirement to starting the port to avoid any excessives".
> *(Done: 3.6.0.)*
>
> **Two references, each with its own job:**
> - **Functionality** comes from Rust **1.0.1**, read as text. It says which functions, types, constants, defaults, guards, check
>   orders, messages and tests exist. Nothing compiles, runs, links or edits it.
> - **Correct values** come from accuracy. No golden value is what Rust printed. Where the two disagree, accuracy wins, the port
>   repairs it, and the divergence register records it.

| Thing | Value | Source |
|---|---|---|
| Rust source (spec) | hisab-mimamsa **1.0.1** (tag `1.0.1`, commit 9f28e14, which is `main`'s head; crates.io 2026-12-14)<br>• **2,177** library code lines (no tests, comments or blanks) in 22 files: `quantum_field` 672, `relativity` 467, `unified/scale_bridge` 393, `cosmology` 277, the rest of `unified` 213, and `error`, `logging`, `lib` and `constants` 155 together<br>• **108** public functions and methods, 15 public structs, 9 public enums (one carries data: `MimamsaError`, 9 variants), 18 public constants<br>• **23** serde types (15 structs, 8 enums)<br>• 5 features: `cosmology`, `qft`, `unified`, `logging`, `std` (and `full`) | `Cargo.toml`, `src/`; counted 2026-12-20 over the non-test part of each file |
| Rust tests | **360**: 222 unit, 129 in `tests/` (adversarial 74, invariants 34, serde 17, integration 4), 9 doc. 4 examples, 20 criterion benches | `#[test]` and doc-block counts. Not run for this plan |
| Rust's math | **f64 only; no f32 anywhere.** Call sites: `powi` 13, `sqrt` 12, `ln` 12, `log10` 5, `sin` 3, `exp` 2, and one each of `cos`, `sinh`, `ln_1p` and `rem_euclid`. From hisab 1.4.0: `Complex` and `num::rk4`, and nothing else | the same text |
| Rust's text | 21 `format!` calls: an f64 as `{}`, nine as `{:.3e}`, one as `{:e}`. 71 spans (58 trace, 13 debug, three of which record the result) and 61 events (59 warn, 2 error) | the same text |
| Cyrius toolchain | **6.7.24**, which is hisab 3.6.0's pin too (D20). It folds ganita 1.5.1, whose correctly rounded tier has every function in the row above **except `sinh`**. cyrius 6.8.0 was tagged on 2026-12-21 and folds the same ganita | `cyrius version`, `lib/ganita.cyr`, the 6.8.0 tag |
| AGNOS dependencies | **hisab 3.6.0**, and no other | `Cargo.toml`, §5 |
| Dependents | • crates.io: none<br>• **bhava** (3.1.3, Cyrius) names the scale bridge on its roadmap and imports nothing<br>• **brahmanda** and **jyotish** (both Cyrius 2.1.0 now) name it in their docs, and brahmanda leaves the Scale 5 bridge to it (§12)<br>• the zugot recipe still names 1.0.0 as a `rust-crate` | crates.io API, 2026-12-20; `~/Repos`, 2026-12-22 |
| Target | hisab-mimamsa **2.0.0** in Cyrius, f64 only | this document |

---

## 0. Decisions

### 0.1 Carried from the sibling ports (already the maintainer's rules)

- **Rust 1.0.1 is the last Rust release**, and the spec is frozen. A defect is fixed in the port, never in Rust.
- **No Rust in the tooling, from day one.** Generators, models, ledgers and probes are Python (standard library, and MPFR through
  ctypes) and C.
- **Everything ports.** A Rust item leaves the scope only for a reason written in the divergence register.
- **Correctly rounded primitives**, so x86_64 ELF, x86_64 PE and aarch64 give the same bits.
- **Three targets at every milestone**, run one at a time. **The range-edge sweep happens inside each milestone.**
- **Use only what the pin vendors.** Nothing is filed upstream before the target's issues and CHANGELOG are checked.
- **Performance is measured, not gated.** The Rust column is 1.0.1's recorded run.
- **The maintainer does all git.** Each verified part ends with a summary and a request to commit. `VERSION` changes only with the
  maintainer's word.

### 0.2 Accepted 2026-12-20 (the maintainer: "Accept all")

**D3, D4, D5 and D6 are the ones particular to this library.** The rest follow falak and tara.

| # | Question | Decision | Not chosen |
|---|---|---|---|
| D1 | Version and precision | **2.0.0, f64 only, one tier.** | An f32 tier: 1.0.1 has none to carry. |
| D2 | The golden corpus in git | **Generated, not committed.** Its sha256 digests are committed and gated. | Commit it. |
| D3 | **The start gate** (the maintainer's, 2026-12-20) | **M0 does not begin until hisab has a tagged release that meets §5.** No scaffold, no stand-ins and no local copies before then. **Met by 3.6.0** *(§5, checked 2026-12-22)*. | Start on hisab 3.5.0: built with 6.7.24 it gives 32 warnings (§5), its transcendentals are not the correctly rounded ones, and the port would be verified twice. |
| D4 | **hisab** | **A dependency, at that tag** *(3.6.0)*. The port uses its complex arithmetic and its RK4, and nothing of its own duplicates them. | Two hand-written copies here, as falak and tara carry no hisab. They would have to go again when Kerr, spinors and the tensor work arrive. |
| D5 | **The oracle** | **Two gates on every numeric function**, as falak's ADR 008.<br>• **Truth**: the exact mathematics in 256-bit MPFR on the same binary64 inputs. The error must stay within K = 16 times (1 ulp + the input spread).<br>• **Bits**: the binary64 model of the port's formula, with correctly rounded primitives, against the port at 0 ulp on three targets.<br>**Published values** are the check on both (§3.4). | tara's bits gate alone. It would pass a manifestation intensity of 0 where the exact value is not 0 (§3.3, R1). |
| D6 | **Bridges** | **Held until the primary port is done** (the maintainer). Two different things carry the name:<br>• **`unified/scale_bridge.rs`** is 1.0.1's own code: plain numbers in and out, no dependency. It ports as **M6, after the primary port (M1–M5)**, and is in 2.0.0.<br>• **Bridges to other libraries** (bhava, tara, jyotish, brahmanda) come after 2.0.0, its audit and its repairs (§12). | **2.0.0 without `scale_bridge`**, and 2.1.0 with it. 2.0.0 would then lack 13 of 1.0.1's 108 functions and 4 of its JSON types. |
| D7 | What "accuracy wins" covers | **Repaired in 2.0.0:** a formula that loses digits its inputs determine; a constant that is not its cited source's; a result outside the range its documentation promises; a success whose value is not finite, or is 0 where the exact value is an ordinary number.<br>**Ported as it is:** a model 1.0.1 documents as simplified (one-loop running at fixed n_f, weak-field deflection, the scalar part of the fermion propagator, the fixed quadrature rules). | Better models now: they are the roadmap's, and parity could no longer prove the port. |
| D8 | Names | `mimamsa_*` functions, `Mimamsa*` structs, `_mimamsa_*` private helpers, `MIMAMSA_*` constants. No Cyrius file under `~/Repos` uses any of the four (checked 2026-12-20). | `hm_*`: the stdlib's hash map has `_hm_*`. |
| D9 | Features → bundles | **One bundle**, `dist/hisab-mimamsa.cyr`. The features gate no dependency, and dead-code elimination drops what a program does not call. `logging` becomes `-D MIMAMSA_LOGGING`. | A bundle per feature. |
| D10 | Complex numbers | A typed inline record `MimamsaComplex { re, im: f64 }` at the public surface, passed by pointer, with hisab doing the arithmetic. | hisab's `HComplex` handle in the public API: an untyped pointer whose fields are words, so no f64 diagnostic sees a mistake. |
| D11 | JSON | **Hand-written codecs on bayan, byte-compatible with 1.x both ways**, for all 23 types: the nested lists of `TreeDiagram`, the fixed arrays of `PlanetaryField`, the `u8` fields with their range. | `#derive` JSON. |
| D12 | Errors | `MIMAMSA_ERR_*` codes, append-only: 1.0.1's nine variants in order, then the port's own (`OUT_OF_MEMORY`, `DESERIALIZE`, `BUFFER_TOO_SMALL`). A `MimamsaError` record holds the code, the message and the value. **Display text matches 1.0.1 byte for byte.** | Codes with no text. |
| D13 | Correctly rounded math | **ganita's `_cr` tier** through thin `_mimamsa_*` wrappers. `sinh`, at one call site, comes from hisab if its update has it, else by falak's `crmath_ext.cyr` method *(3.6.0 has none, so it is falak's method)*. `powi` is correctly rounded. | The plain builtins: the bits differ between x86_64 and aarch64. |
| D14 | Collections | `TreeDiagram`'s and `Vertex`'s lists are owned arrays with `_init`, `_drop` and `_clone`. A failed growth is a code. *A buffer's capacity counts bytes, not elements (§1.1).* | Abort on a failed allocation. |
| D15 | Integers | `usize` counts are i64. A negative one, or one past the Rust type's range, is refused. `n_f` and the archetype fields keep `u8`'s range. | — |
| D16 | Logging | sakshi under `#ifdef MIMAMSA_LOGGING`: the 71 spans and 61 events with their levels and texts. `HISAB_MIMAMSA_LOG` keeps its name, and the default stays `info`. | — |
| D17 | `Debug`, `PartialEq`, `Clone` | `_eq` for the types that derive it; struct copies, or `_clone` for owners. `Debug` is not carried: JSON is the text form. | — |
| D18 | Today's roadmap | **None of it folds into 2.0.0**: Kerr, Reissner–Nordström, loops, flavour thresholds, w(z) and the rest land in 2.x, each with its ADR and golden rows. | — |
| D19 | Freeze the spec's facts at M0 | `spec_facts.py` records every constant, signature, default, message and test name, so `rust-old/` can be deleted after 2.0. | — |
| D20 | Pin, ADRs, Rust users | **cyrius 6.7.24, or the pin of hisab's release if that is later** *(3.6.0 pins 6.7.24, so 6.7.24 it is; a move to 6.8.x is a step of its own)*. The ADRs move from `docs/architecture/adr/` to `docs/adr/`, and new ones continue at **006**. crates.io keeps 1.0.1. The zugot recipe moves to 1.0.1 now and to the bundle at 2.0.0. | — |

---

## 1. References and the language

### 1.1 Porting models

- **falak 2.1.1** is the template: on this pin, f64 only, with both gates. Its `scripts/oracle/`, `gates.sh`, `literals.py`,
  `surface_parity.py` and `rust_test_ledger.py`, and its `mathx`, `owned`, `error`, `json` and `logging` modules are copied and
  re-pointed. **`owned` must be 2.1.1's or later**: before it, a buffer that had held a text and was then filled with records was
  written past its end, a heap overflow. tara had the same fault until 2.1.2. `tests/buffers.tcyr` comes with it.
- **brahmanda 2.1.0**, the newest port (2.0.0 on 2026-12-22), and on hisab 3.6.0:
  - the manifest and the lock of a hisab dependency, and `scripts/probes/p1_quad.py`, which checks a hisab tag on three targets. For
    this, ushma and kimiya were named here; both are still on hisab 3.4.1;
  - the tools that read `rust-old/` (`rustsrc.py`, `spec_facts.py`). falak's read only recorded facts since its
    2.1.0 deleted `rust-old/`.
- **tara** for spans and events together, and for how bridges follow a release (its ADR 006).
- **jivanu** for stepped code: the same operation order, caps and step counts.
- **vidya** (`content/cyrius/field_notes/language/*.cyml`), read before each milestone's first module.

### 1.2 Language review: Cyrius 6.7.24 against this library's surface

Read on 2026-12-20. Rows marked † are run by probe P1 on three targets at M0.

| # | Needed | Cyrius | Handling |
|---|---|---|---|
| 1 | f64 parameters, fields, returns | typed; an operator takes its **left** operand's type | write `2.0 * x`; every float warning is an error in the gates |
| 2 | 17 exponent literals | no exponent form | positional, held to the spec's bits by `literals.py` |
| 3 | `[f64; 3]`, `[f64; 4]`, `[f64; 10]`, `[f64; 12]` | inline fixed-size array fields since 6.7.22 | `PlanetaryField`'s arrays as fields; slices as pointer and count † |
| 4 | closures into RK4 and the quadrature | a held callee takes a context word | RK4's right-hand side is a plain function with a context pointer. The quadrature's two weights become a flag † |
| 5 | an f64 through a function pointer | hisab's `num_rk4_steps` calls `f(ctx, t, y)` with words | typed at both ends: `fn beta(ctx: *Beta, t: f64, y: f64): f64` builds without a warning and gives the right bits on three targets (§5) † |
| 6 | `Vec<Vertex>` with a `Vec` inside | no owned generic list without abort | D14 |
| 7 | `{}`, `{:.3e}`, `{:e}` of an f64 | `bayan_f64_to_display`, `lib/float_text.cyr` | `{:e}` is checked by P7 |
| 8 | `rem_euclid`, `total_cmp`, `clamp`, `min`, `max`, `is_finite` | in `math.cyr` with Rust's rules, and `f64_fmod` for Rust's `%`: a bare `%` takes the bits' integer remainder | typed wrappers; ±0 and NaN pinned |

---

## 2. What is different about this library

- **Small and wide.** A third of tara's size, over four fields of physics. The oracle's cost is in its sources, not its lines.
- **Closed forms.** 52 formulas were probed for this plan and 48 hold as they are (§3.3).
- **Its own headline numbers are what fails.** The intensity near the fixed point, and the unity parameter far from it, are the two
  quantities `unified` exists for, and both lose all their digits.
- **Two rules with a step count**: Simpson in ln(1+z) and RK4. The method and its truncation error are the functionality.
- **A dependency.** falak and tara have none in the core; brahmanda has this same one. Here hisab's correctness is part of ours, so
  its functions are in the model and in the gates.

---

## 3. Accuracy

### 3.1 The gates

As falak's ADR 008, with K = 16 adopted and confirmed by P4, never raised for one function. **Stepped rules** (Simpson, the midpoint
rule of the position-space propagator, RK4) pass the bits gate at every step. Their distance from the exact integral is measured, and
held only to what 1.0.1's documentation claims.

### 3.2 Who wins

1. A published definition or constant, where 1.0.1 cites one.
2. The exact mathematics of what the function says it returns.
3. Rust 1.0.1, for everything else: signatures, guards, check order, defaults, messages and the choice of method.

### 3.3 The conflicts found so far

Measured 2026-12-20 by a scratch probe: 1.0.1's formulas as read from its text, in binary64 with correctly rounded transcendentals,
against the same mathematics in 256-bit MPFR. 1,500 rows for each of 52 closed forms, 20,000 for each repaired form, and wide-range and
boundary sweeps beside them. No Rust was run. "Figure" is the error in units of the gate's bound, whose limit is 16. **P4 repeats this
over every function at M0**, so the list can grow.

| # | Where | What 1.0.1 does | Measured | The accurate form |
|---|---|---|---|---|
| R1 | **`manifestation_intensity`** (and `FixedPointState`, `BridgeOutput`, Scales 6 and 7) | `1 − Ω_Λ/E²`, two nearly equal numbers as z → −1 | figure 3.7·10¹⁰. With Planck's parameters, at z = −0.999999 it gives **0**; the exact value is 4.6·10⁻¹⁹ | `(Ω_r a⁴ + Ω_m a³ + Ω_k a²)/E²`: figure 2.1 |
| R2 | **`unity_param`** in `FixedPointState` and `BridgeOutput` | `1 − (1 − ratio)` | figure 1.6·10¹⁵. At z = 1100 it is off by 2·10⁻⁸ of itself, at z = 10,000 by 7·10⁻⁵, and past z of about 6·10⁴ by percents to all of it | the entropy ratio itself, which is the same quantity: figure 2.3 |
| R3 | `convergence_rate`, \|dI/dz\| | 0 as soon as the rounded entropy ratio reaches 1 | figure 5.5·10¹⁰. At z = −0.999999 it gives **0** for 1.4·10⁻¹² | the formula without that early exit: figure 4.6 |
| R4 | `scalar_propagator_position_space`, the cutoff's logarithm | `ln((Λ − m)/(Λ + m))`, the logarithm of a number near 1 | at t = 0 and m = 1 the imaginary part is off by 2·10⁻⁹ of itself at Λ = 10⁸, by 2·10⁻⁵ at 10¹², and wholly at 10¹⁷ | `ln_1p(−2m/(Λ + m))`: figure 2.0 |
| R5 | `age_of_universe`, `lookback_time` and the distances, for many steps | each node from the one before, by a multiplication | the error stops falling at 5·10⁻¹⁴ for n = 10⁴ and **grows** to 1.1·10⁻¹² at n = 10⁵ | the node taken afresh from `exp` every 64 steps, and a compensated sum: 1·10⁻¹⁵ and 3·10⁻¹⁵. The rule and its step count stay |
| R6 | `scalar_propagator`, `gauge_boson_propagator`, `tree_level_amplitude` | hisab 1.4.0's complex division squares the divisor | above E of about 1.2·10⁷⁷ GeV it returns **0 with success**: 0 for 2.5·10⁻¹⁵⁵ at 2·10⁷⁷ | hisab 3.6.0's `cx_div_into`, which divides through by the larger part: 2.5·10⁻¹⁵⁵ at 2·10⁷⁷ and 10⁻²⁰⁰ at 10¹⁰⁰, each within half an ulp |
| R7 | Ends of the range, 11 functions | a power or a product overflows or underflows on the way to an ordinary result | • `bekenstein_hawking_entropy` and `cosmological_horizon_entropy` return 0 with success<br>• `evaporation_time` and `vacuum_energy_density_dimreg` refuse<br>• the Hawking temperature, both Casimir functions, the critical density, the Bekenstein and holographic bounds and the kinetic energy lose digits<br>None of it at a physical argument: the nearest are masses below 10⁻¹¹⁹ kg or above 10¹⁰² kg, separations below 10⁻⁷⁸ m, and field masses above 10⁷⁶ GeV | another order of the same factors, where it costs nothing; a refusal elsewhere |
| R8 | `velocity_addition` | `(u + v)/(1 + uv/c²)` | **a speed above c, by one ulp**, for some pairs that are both close to c (row A8 has a count). Given back to `velocity_addition`, it is refused as superluminal | held at ±c |
| R9 | the sign of a longitude, in `element_balance`, `modality_balance` and `house_emphasis` (M6) | `((x % 360) + 360) % 360`, which rounds | the neighbouring sign, up to 6·10⁻¹⁴ degrees from a boundary; a tiny negative longitude is in Aries, not Pisces | the index from the exact remainder: 0 wrong of 28,927 |
| R10 | Constants | • `HBAR` is CODATA's printed 10 digits, 1.054571817e-34, where the file calls ℏ exact: h/2π is 1.0545718176461565e-34<br>• `MPC_IN_KM` is cut at 10 digits<br>• `HBAR_C_SQ_*`, `M_ELECTRON_GEV`: good to the digits printed | −6.1·10⁻¹⁰ and −1.6·10⁻¹⁰ relative; the last two 5·10⁻¹² and 3·10⁻¹² | the exact expression, rounded once. Each gets a register row |
| R11 | **Settled** (§14): `omega_r` of `planck2018()`, 9.15·10⁻⁵ | no source is given | photons at 2.7255 K and 3.046 massless neutrinos give 9.21·10⁻⁵ at h = 0.674: **0.65 %** more | P3 opens Planck 2018's tables. The maintainer decides: it moves every early-universe number |
| R12 | **Settled** (§14): `scale_coupling_qed` (M6) | runs α from its value **at zero energy**, 1/137.036, as if it were the value at M_Z | measurements put α(M_Z) near 1/128, so every result near it is about **7 % low** | P3 opens the PDG's value. The maintainer decides: the function's documentation states what it does, so it may count as a documented simplification |
| R13 | **Settled** (§14): `ALPHA_S_MZ`, `M_Z_GEV` | PDG 2020, as documented | newer editions differ in the last digits | stay, unless the maintainer wants the current edition |
| R14 | `running_coupling_qed`, `running_coupling_qcd`: RK4's sum (found 2026-12-20, while hisab's update was scoped) | hisab 1.4.0's `rk4` folds its correction into the state and keeps it, so the same correction is added again at every step | **more steps make it worse**. From M_Z to 1 TeV at n_f = 5, against the closed form: 9·10⁻¹³ at n = 100, 8·10⁻¹² at 10⁴, 1·10⁻⁹ at 10⁵. Against RK4 without rounding: 12, 5·10⁴ and 6·10⁶ ulps. A plain sum is off by 107 ulps at 10⁵ | hisab 3.6.0's `num_rk4_steps` (H5): the correction kept apart and added once, at the end, and the rounding of h/6 carried too. **Measured on it 2026-12-22**, against RK4 without rounding: 28 runs, QCD from M_Z to 1 TeV, 2 GeV and 0.5 GeV and QED to 10¹⁶ GeV, n from 1 to 10⁵. 26 are within 0.53 ulp. The other two, 2.8 and 1.3, are 1 and 10 steps to 0.5 GeV, three quarters of the way to the Landau pole. Nothing grows with n. The method and its steps stay |

**P3 and P4 have settled the list** (2026-12-22; [records](port-parity.md)). R1 to R9 and R14 are confirmed, each a row of ADR 007 (A1 to A9, A14).
What P4 changed or added:

- **R5 takes its node afresh every 16 steps, not 64.** Repeating one rounded ratio 64 times costs up to 19.7 units, past K; 16 times costs 5.4.
  The position-space propagator's sum is compensated too: it was at 14.5 units at n = 4,096, and growing with n.
- **R7 is 30 functions, not 11.** They share one row with a table, since each is 1.0.1's formula with its factors in another order.
- **New, row A10**: `interval_type` calls any very small or very large vector lightlike, and the two conservation checks pass anything once their
  tolerance is ∞.
- **New, in R3's and R9's rows**: `entropy_ratio` refuses past z of 10⁷⁷, and an aspect's angle was rounded before it was compared with its orb.
- **Dropped**: a bound on the orbital speed, which never passed c, and `M_ELECTRON_GEV`, which is CODATA 2022's value as printed.
- **R10 to R13 are settled** by the maintainer on P3's evidence: §14.

**Measured and found good:** the other 48 closed forms, all with a figure under 8 (47 of them under 3, the thermal temperament at 7.9),
and RK4's method, whose truncation error is 9·10⁻¹³ at n = 100 (its sum is R14). Every accuracy that 1.0.1 documents for its
quadratures holds: the age to 1.7·10⁻⁹ and the comoving distance to 6.6·10⁻⁹ at n = 100 and z = 1100, where it claims 3·10⁻⁸ and 10⁻⁷.
The Lorentz factor, the kinetic energy and the boosts, which 1.0.1's audit repaired, need nothing more. *(P4: but for the kinetic energy at
the far end of the range, R7. 2.0.1: beside c the Lorentz factor, and the boost of light, were only as good as v's last place, and have every
digit now; ADR 007 row A16.)*

### 3.4 Published values

Each milestone's module is also held to numbers from outside this library, at pinned sources that P3 fetches: CODATA and the SI
definitions; the PDG's one-loop running and its constants; Hogg (1999) and Planck 2018 for distances and ages; the classic tests of
general relativity (1.75″ at the Sun's limb, the radar-echo delay, the last stable orbit at c/2); the Casimir pressure at 1 µm;
Page's figure for Hawking's temperature. *(2.0.1: this said "for evaporation". Page's rates are no check on `evaporation_time`, a black body's
estimate that they shorten by 1.6 to 14 times.)* Closed forms stand beside them: Mattig's distance, the Einstein–de Sitter age, e^(−im|t|)/2m.

---

## 4. Scope

### 4.1 Everything, by milestone

| Milestone | Rust modules | Code lines | Public functions | Unit tests |
|---|---|---|---|---|
| M1 | `constants`, `error`, `logging`, `lib` *(plus math, memory and JSON parts)* | 155 | 7 | 11 |
| M2 | `relativity`: `lorentz`, `metric`, `black_hole`, `geodesic`, `lensing` | 467 | 32 | 54 |
| M3 | `cosmology`: `friedmann`, `expansion` | 277 | 15 | 27 |
| M4 | `quantum_field`: the root, `propagator`, `coupling`, `vacuum`, `feynman` | 672 | 31 | 70 |
| M5 | `unified`: `holographic`, `fixed_point` | 213 | 10 | 21 |
| M6 | `unified::scale_bridge` (D6) | 393 | 13 | 39 |
| M7 | 4 examples, 9 doc tests, the release | — | — | — |
| **Total** | | **2,177** | **108** | **222** |

The 129 tests in `tests/` land with the modules they exercise. Each module's JSON, `_eq`, truth rows and range-edge rows land in that
module's part.

### 4.2 API changes (the seed of the register)

| # | Rust 1.0.1 | Cyrius 2.0.0 |
|---|---|---|
| 1 | `module::f`, methods, `new`, `Default` | `mimamsa_*` functions; constructors fill an out-pointer |
| 2 | `Result<T, MimamsaError>` | a `MIMAMSA_ERR_*` code, the result through an out-pointer, and `err`, which may be 0 |
| 3 | `hisab::Complex` in signatures | `*MimamsaComplex` (D10) |
| 4 | slices, `&[(f64, f64)]`, `Vec` | pointer and count; owned arrays |
| 5 | `#[non_exhaustive]` enums | append-only integers. A number that is no member is refused |
| 6 | `usize`, `u8` | a value outside the Rust type's range is refused |
| 7 | libm's functions and `powi` | correctly rounded |
| 8 | the §3.3 conflicts | repaired: one row each, with both values |
| 9 | the Cargo features | one bundle; `-D MIMAMSA_LOGGING` |
| 10 | the constants a module re-exports (`lorentz::C`, `metric::G`) | one name each |
| 11 | `Debug` text | not carried |

### 4.3 Not carried

Rust mechanics only: `#[inline]`, lifetimes, derives, `#![forbid(unsafe_code)]`, and serde, thiserror, tracing, tracing-subscriber and
criterion.

---

## 5. The start gate: hisab (met)

**M0 begins when hisab has a tagged release with every row marked "required".** hisab **3.6.0** is that release: tag `3.6.0`, commit
4b40cac, 2026-12-20, public. It pins cyrius 6.7.24 and names this plan's H4 and H5 in its CHANGELOG.

**Checked here on 2026-12-22**, not only read. A scratch program with `[deps.hisab]` at the tag, on 6.7.24, called what this port will
call, through a typed `{ re, im: f64 }` record. It ran on x86_64 ELF, aarch64 (qemu) and PE (wine), and its 64,043 lines of output are
the same on all three.

| # | What was required | hisab 3.6.0 | Checked here |
|---|---|---|---|
| H1 | the pin at 6.7.24 or later, `lib/` re-vendored, the suites green on three targets | cyrius 6.7.24, ganita 1.5.1, sakshi 2.7.1 | **Met.** Its eight suites, run here from the tag: 16,808 assertions on x86_64, 16,808 on aarch64 (qemu) and 16,787 on PE (wine, where a few tests that need a child process are skipped), 0 failed |
| H2 | a build without warnings (3.5.0 gave 32) | the two duplicates, `f64_fmod` and `f64_copysign`, are the stdlib's now. hisab read each of the 30 integers in f64 slots, found each a bit pattern meant as one, and wrote it `hisab_bits(…)` | **Met.** The scratch program builds with 0 warnings on each target |
| H3 | ganita's correctly rounded tier, for what this port calls | every sine, cosine, exp, ln, log2, pow, atan, atan2 and acos. `sinh`, `cosh` and 15 `hypot` calls stay plain | **Met.** What this port calls uses none of them |
| H4 | `_into` forms of at least `cx_mul`, `cx_div` and `cx_scale` | `cx_mul_into(out, a, b)`, `cx_div_into(out, a, b)`, `cx_scale_into(out, a, s)`; `out` may be an operand | **Met.** Over 8,000 operand sets the heap did not grow. Products and scalings have the plain formula's bits wherever it is finite. Quotients are within 2 ulps of the larger part |
| H5 | RK4 over n steps, with a right correction and a context word | `num_rk4_steps(f, ctx, t0, y0, t_end, n)`, which allocates nothing | **Met.** 0 ulp from a binary64 model of it over 28 runs. R14 has the accuracy |
| H6 | *wanted, not required*: `sinh`, correctly rounded | not there. ganita 1.5.1 has none, and cyrius 6.8.0 folds the same ganita | Open. D13 has the alternative: falak's `_falak_cr_sinh` |

**What the release settles for the port:**

- **The model of `cx_div_into` needs hisab's extended-exponent path** as well as Smith's formula. All 4,000 ordinary quotients had
  Smith's bits, but 94 of 4,000 drawn over the whole range did not. The range-edge rows will reach that path, and `cx_mul_into`'s.
- **`num_rk4_steps` answers a pair**, `var t, y = …`. It refuses n below 1 and a time or state that is not finite. 1.0.1's own guards
  come first, so its "RK4 failed" message has no way to be reached: a register row. An overflow inside a run still comes back as a value,
  so 1.0.1's check of the result stays.
- **Its Gauss–Legendre rule with a context word is not taken.** brahmanda's port gave up its Simpson helper for it, but there the number
  of panels was private. Here n is a public argument and 1.0.1 documents the accuracy it buys, so Simpson stays (D7, R5).
- **Its breaking changes do not touch this port**: four colour functions renamed, and a minimum of cyrius 6.7.23.

**A later hisab tag is taken on purpose**, with these checks repeated and the golden corpus, never by drift: `cyrius.lock` holds the commit.

---

## 6. M0: prep

**Part 1 is steps 0 to 3, done 2026-12-22. Part 2 is the oracle's core with P1, P2 and P7, done the same day. Part 3 is P3, the truth and the model, P4 to P6, and
`gates.sh`, done the same day.**

0. **The gate is checked** (§5, 2026-12-22). The scratch program is not kept: P2 repeats it in the repository.
1. **Scaffold.** `cargo clean` first: `target/` is 3.0 GB, and `cyrius port` would move it. Then `cyrius port .`. The dry run on
   2026-12-20 keeps `VERSION` and the roadmap and moves the Rust tree and both workflows to `rust-old/`. It does not list
   `BENCHMARKS.md` or the two scripts, so those move by hand. *(Done: 43 files, byte for byte the tag's.)*
2. **Documents.** A `CLAUDE.md` as falak's (there is none today). ADRs 001–005 move to `docs/adr/`. New ones: **006** the port and
   D1–D20; **007** the divergence register; **008** the two gates; **009** correct rounding; **010** JSON compatible with 1.x;
   **011** hisab and the complex record.
3. **`cyrius.cyml`**: the pin, `version = "${file:VERSION}"`, `dce = true`, one `[lib]` bundle *(it joins with the first module, M1:
   there is nothing to bundle yet)*, `[deps.hisab]` at tag **3.6.0** with `dist/hisab.cyr`, and the nine stdlib leaves its bundle needs:
   `alloc`, `math`, `vec`, `fnptr`, `ganita`, `result`, `str`, `fmt` and `string`.
4. **The oracle**: falak's core re-pointed, with `truth/`, the published sources, `spec_facts.txt` and `gates.sh`.
5. **Probes**, each a script with its result in `port-parity.md`:

   | # | Question |
   |---|---|
   | P1 | Do the forms marked † compile and give the same bits on three targets? *Yes: 91 checks, and the spec's 59 literals (2026-12-22)* |
   | P2 | Is every primitive correctly rounded over this library's arguments, `sinh` included? Do hisab's `cx_*_into` and `num_rk4_steps` equal their models, the extended path included? (§5 says yes for RK4 and for ordinary operands) *Yes: 0 of 2,728,179 arguments, 95,132 complex results and 1,410 RK4 runs differ on any target (2026-12-22)* |
   | P3 | Every constant against its published source. Settles R10 to R13, and ends with a list for the maintainer *14 pinned sources; the list is in §14, accepted (2026-12-22)* |
   | P4 | The conflict sweep over every function. Confirms or drops R1 to R9 and R14, and finds the rest *Every one confirmed, and K = 16 (2026-12-22)* |
   | P5 | Do 1.x's JSON documents read back and write the same bytes, for all 23 types? *Yes: 925 documents and 40,026 floats, 0 differ on any target (2026-12-22)* |
   | P6 | What will it cost? `scalar_propagator_position_space` is the one to watch: 8,192 sines a call *About 0.57 ms for the sines alone, 7 times Rust's whole call (2026-12-22)* |
   | P7 | Do `{}`, `{:.3e}` and `{:e}` match Rust's text? *Yes, and the examples' forms too: 0 of 23,909 values differ. `{:e}` is built from `float_text`'s digits (2026-12-22)* |

6. **Verify the scaffold** on three targets. `gates.sh` is green, and fails on planted faults.

**P3 and P4 report before any module is written.**

---

## 7. Milestones

**Every milestone ends with the full gate run**: build, `distlib --check`, `cyrius test` and `test --bounds` on three targets one at a
time, the truth and bits gates, literals, surface parity, the test ledger, `vet`, `lint`, `fmt --check`, `doc --check`, `audit`,
coverage, the fuzzers under `--poison`, planted faults, benches, the CHANGELOG and `state.md`.

| Milestone | Key work | Parts |
|---|---|---|
| **Gate** | hisab 3.6.0 (§5): **met** 2026-12-22 | — |
| **M0** | §6. **Done** 2026-12-22 | 3 |
| **M1 Foundation** | the wrappers, owned memory, errors with Rust's text, JSON parts, logging, the constants | 2 |
| **M2 Relativity** | four-vectors and boosts, Schwarzschild quantities, black holes, geodesics, lensing. R7, R8 | 2 |
| **M3 Cosmology** | the parameters and H(z), the quadrature, distances and ages. R5 | 1 |
| **M4 Quantum fields** | momenta, propagators on hisab's complex, couplings on its RK4, the vacuum, diagrams and their JSON. R4, R6, R14 | 2 |
| **M5 The fixed point** | entropy bounds, phases, the intensity. R1, R2, R3. **The primary port is complete** | 1 |
| **M6 The scale bridge** | Scales 3 to 7, as 1.0.1 has them, and no new ones. R9, R12 | 1 |
| **M7 Release 2.0.0** | the ledger at 360 of 360, 4 examples, 20 bench twins, the migration guide, the bundle, the zugot recipe and the agnosticos page. `VERSION` with the maintainer's word | 1 |

**Order.** M2, M3 and M4 need only M1. M5 needs M2 and M3. M6 needs M4 and M5. **Size:** 13 parts, against tara's 15 for twice the
lines and falak's 22 for more than twice.

---

## 8. Rust → Cyrius mapping

| Rust | Cyrius |
|---|---|
| `x: f64` | `x: f64`; bind a call's result to a typed local before an operator uses it |
| `Result<T>` | code, out-pointer, `err` |
| `x.ln()`, `.ln_1p()`, `.exp()`, `.sin()`, `.cos()`, `.log10()` | `_mimamsa_*`, over ganita's `_cr` tier |
| `x.powi(n)` | `_mimamsa_powi`; `x * x` at n = 2 |
| `a / b`, `a *= b`, `a *= s` on `Complex` | `cx_div_into(&out, &a, &b)`, `cx_mul_into(&a, &a, &b)`, `cx_scale_into(&a, &a, s)` |
| `hisab::num::rk4(f, t0, &[y0], t_end, n)` | `var t, y = num_rk4_steps(&f, ctx, t0, y0, t_end, n);` |
| `6.674_30e-11` | `0.0000000000667430`, held by `literals.py` |
| `impl Fn(f64) -> f64` in the quadrature | an integer flag: there are two weights |
| `#[instrument]`, `warn!` | `#ifdef MIMAMSA_LOGGING` spans and events |
| `#[test]`, criterion | a `.tcyr` row named by topic; a `.bcyr` twin |

---

## 9. Performance expectations

The siblings landed at about 2 to 24 times Rust's time. Most of this library's benches are 2 to 45 ns in Rust, so a call and its checks
will dominate. The three long ones: `scalar_propagator_position_space` (81 µs at n = 4096), `running_coupling_qcd_rk4` (4.5 µs at
n = 100) and the quadratures (0.37 µs at n = 100). R5's fix adds one `exp` in 16 steps *(P4)*. **P6's floors** (2026-12-23) are
in [`port-parity.md`](port-parity.md): 13 of the 20 benches call no transcendental, and the position-space propagator's 8,192 sines alone cost
about six times Rust's whole call. hisab records 6.4 µs for 100 steps of
`num_rk4_steps`, more than 1.0.1's whole function takes: that is the price of R14's repair. Its `cx_div_into` is 14 ns and its
`cx_mul_into` 10. Speed is never gated. *The twins, on a quiet machine, take 1.7 to 12 times Rust's record
([figures](../benchmarks-rust-v-cyrius.md), 2026-12-23); 2.0.1's take 1.7 to 7 times.*

---

## 10. Upstream ledger

| # | Upstream | Request | Existing issue | Status |
|---|---|---|---|---|
| L1 | hisab | H1 to H3: the update | none | **closed in 3.6.0**, checked 2026-12-22 |
| L2 | hisab | H4: complex arithmetic without an allocation | its roadmap's `D011` | **closed in 3.6.0**: `cx_mul_into`, `cx_div_into`, `cx_scale_into` |
| L3 | hisab | H5: RK4 over n steps, compensated, with a context | none | **closed in 3.6.0**: `num_rk4_steps` |
| L4 | ganita | H6: correctly rounded `sinh` | `2026-12-18-correctly-rounded-sinh-cosh-asinh-atanh`, filed by falak | open in ganita 1.5.1 (2026-12-22). Nothing waits for it |

---

## 11. Risks

| Risk | Handling |
|---|---|
| a later hisab release moves the bits of what this port calls | the tag and the lock hold 3.6.0, and the bits gate shows any change. §5 says how a new tag is taken |
| the truth and the port share a misreading of 1.0.1 | the truth is written from definitions and cited sources; the published values and the ported tests are independent |
| a repaired constant moves a pinned number | each is a register row with both values. `HBAR` moves the Hawking temperature by 6 parts in 10¹⁰ |
| hisab's bundle is 4.4 MB of source | On x86_64 ELF, dead-code elimination keeps it out of programs: §5's is 67 KB. **On aarch64 and PE it does not**: cyrius 6.7.24 blanks the dead code there and leaves it in the file, so §5's program is 2.3 MB on each, where one without hisab is under 0.5. The migration guide is to say so. It adds about 1.3 s to a build, and 4.4 MB to `lib/` |

---

## 12. After 2.0.0

1. **2.0.x, audit and repairs.** *(Done in 2.0.1, 2026-12-24: [the record](../audit/2026-12-24-audit.md).)* Then `rust-old/` goes, by the
   maintainer's word.
2. **2.1, bridges to other libraries**, each with its own ADR, golden rows and bundle, as tara's ADR 006 and falak's ADR 012 have it:
   - **bhava** (Cyrius 3.1.3): what Scales 3 to 7 feed;
   - **tara** (Cyrius 2.1.2): Scale 4 from a star instead of five numbers;
   - **jyotish** (Cyrius 2.1.0): Scale 3 from its positions;
   - **brahmanda** (Cyrius 2.1.0): Scale 5. Its ADR 008 leaves this bridge to this library, and bhava's roadmap asks for it.

   All four are Cyrius now, so no bridge waits for a port. ADR 003 says that `scale_bridge` imports nothing: it needs a line saying that
   these bundles stand beside it and do not change it.
3. **Today's roadmap**, in 2.2 and later, where hisab's tensors, Lie groups and differential geometry come in: Kerr,
   Reissner–Nordström, spinors, flavour thresholds and two loops, w(z), loop corrections, BAO, cyclic cosmology.

---

## 13. Tracking

`state.md` (each part's status and gate output), `port-parity.md` (probes and worst truth rows), `rust-test-ledger.md` (generated),
`docs/benchmarks-rust-v-cyrius.md`, and a 2.0.0 CHANGELOG entry built up by milestone with a **Breaking** section. All start at M0.

---

## 14. Decision record

- **2026-12-20**: the maintainer set the goal (quoted at the top). This draft followed, with the probe of §3.3.
- **2026-12-20**: the maintainer made hisab's update a requirement for starting (quoted at the top; D3, §5).
- **2026-12-20**: the maintainer accepted D1–D20 ("Accept all"). `scale_bridge` is M6 and ships in 2.0.0 (D6). R11, R12 and R13 stay open
  until P3 has opened their sources.
- **2026-12-22**: hisab 3.6.0 meets the start gate (D3, §5), checked on three targets. D4, D13 and D20 settle as written: hisab at 3.6.0,
  `sinh` by falak's method, cyrius 6.7.24. No decision changed. The siblings' facts in §1, §1.1 and §12 were read again the same day.
- **2026-12-22**: the maintainer started M0 ("Start M0"). Part 1 is done: the scaffold, the manifest with hisab 3.6.0, and ADRs 006–011.
- **2026-12-22**: M0 part 2 is done ("Start part 2"): the oracle's core, 1.0.1's facts, `sinh`, and P1, P2 and P7, which all answer yes
  ([records](port-parity.md)). No decision changed. P2 leaves P4 a warning: RK4's rows need enough steps.
- **2026-12-22**: M0 part 3 is done ("Start part 3"): P3, the truth and the model, P4 with K = 16, P5, P6, `gates.sh` and the ledgers.
  It ended with this list for the maintainer (the tables are in [port-parity](port-parity.md)):
  - **R10**, row A11: `HBAR`, `MPC_IN_KM`, `H0` and the two `HBAR_C_SQ_*` as their exact definitions, rounded once.
  - **R11**, row A13: `planck2018()`'s Ω_r as photons at 2.7255 K and 3.046 massless neutrinos, 9.2096·10⁻⁵ in place of 9.15·10⁻⁵.
  - **R12**, row A12: `scale_coupling_qed` from the PDG's 1/127.952 at M_Z, by a new constant `MIMAMSA_ALPHA_MZ`.
  - **R13**: `ALPHA_S_MZ` and `M_Z_GEV` stay PDG 2020's, as 1.0.1 documents.
- **2026-12-22**: the maintainer accepted R10 to R13 as proposed ("Accept all four"). M1 generates `src/constants.cyr` from them.
- **2026-12-22**: M1 part 1 is done ("Start M1"): the constants, the math wrappers, a number's text, the first bundle and the golden replay.
  Part 2 has owned memory, errors, the JSON parts and logging. No decision changed.
- **2026-12-23**: M1 part 2 is done ("Start part 2"), and with it M1: owned memory, errors, the JSON parts and logging. No decision changed.
  [ADR 007](../adr/007-port-divergences.md) has six more rows, 17 to 22. M2, M3 and M4 can each start now; M2 is next.
- **2026-12-23**: M2 part 1 is done ("Committed, start M2"): `lorentz` and `metric`, the first physics. Part 2 has `black_hole`, `geodesic` and
  `lensing`, and closes M2. No decision changed, and ADR 007 has no new row.
- **2026-12-23**: M2 part 2 is done ("Committed, go on"), and with it M2: `black_hole`, `geodesic` and `lensing`. No decision changed.
  [ADR 007](../adr/007-port-divergences.md) has one more row, 23: a function that 1.0.1 marks `ret` logs its result on a success only. M3 is next.
- **2026-12-23**: M3 is done ("Committed, go on"): `friedmann` and `expansion`, in one part. No decision changed, and ADR 007 has no new row.
  M4 is next, in two parts.
- **2026-12-23**: M4 part 1 is done ("Committed, start M4"): `quantum_field`'s momenta, `propagator` and `vacuum`. Part 2 has `coupling` and
  `feynman`, and closes M4. No decision changed, and ADR 007 has no new row.
- **2026-12-23**: M4 part 2 is done ("Committed, go on"), and with it M4: `coupling` and `feynman`. No decision changed.
  [ADR 007](../adr/007-port-divergences.md)'s row 15 is corrected: hisab 3.6.0 does not refuse a Runge-Kutta state that overflows. M5 is next.
- **2026-12-23**: M5 is done ("lets pickup where the last agent left off in the porting process"): `holographic` and `fixed_point`, in one part.
  With it the primary port is complete. No decision changed. [ADR 007](../adr/007-port-divergences.md) has one more row, A15: 1.0.1 gives a
  universe without matter the wrong phase at the largest redshifts. M6, the scale bridge, is next.
- **2026-12-23**: M6 is done ("Committed, go on"): `scale_bridge`, in one part. Every module of 1.0.1 is ported. No decision changed, and
  [ADR 007](../adr/007-port-divergences.md) has no new row. M7, the release, is next.
- **2026-12-23**: M7 is done but for `VERSION` ("Committed, go on"), which waits for the maintainer's word: the four examples, the nine doc tests, the
  guides, the benches on a quiet machine and the workflows. The test ledger, the surface and the literals are checked for completeness in
  every gate run now, and CI runs the whole gate in four parts. The zugot recipe and the agnosticos page wait for the published release,
  whose checksum and version they name. No decision changed, and ADR 007 has no new row.
- **2026-12-24**: the maintainer committed M7 (`61ae16d`) and gave the word for the version ("Committed, set 2.0.0"). `VERSION`, the bundle and
  the CHANGELOG's section are 2.0.0's. **The port is complete**; what follows is in §12.
- **2026-12-24**: the audit of 2.0.0 and its repairs are done, as 2.0.1 ("lets do 2.0.1; as a P(-1) code audit / hardening / bug sweep and repair;
  workflows are open"). [The record](../audit/2026-12-24-audit.md) has the findings. No decision changed, and no function's name or signature.
  [ADR 007](../adr/007-port-divergences.md) has eight more rows, A16 to A22 and 24. Two questions are the maintainer's: whether curvature belongs in
  the entropy ratio, and whether house cusps that go round more than once are to be refused.
