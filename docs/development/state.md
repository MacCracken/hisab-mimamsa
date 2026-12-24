# hisab-mimamsa — Current State

> Refreshed every milestone part. `CLAUDE.md` is preferences, process and procedures (durable); this file is **state**
> (volatile).

## Version

**2.0.1** in `VERSION`, since 2026-12-24, on the maintainer's word: the audit of 2.0.0 and its repairs. The tag is the maintainer's too. 2.0.0 (tag
`2.0.0`, commit 420447a, published 2026-12-24) is the port. The Rust crate 1.0.1 (tag `1.0.1`, commit 9f28e14, crates.io 2026-12-14) is the last
Rust release and the port's functional spec.

## Port progress

The plan of record is [`hisab-mimamsa-port-plan.md`](hisab-mimamsa-port-plan.md); its decisions D1–D20 are in
[ADR 006](../adr/006-cyrius-port-rust-spec-accuracy-reference.md).

| Part | Status |
|---|---|
| M0 step 0: the start gate, hisab 3.6.0 | passed 2026-12-22 (plan §5) |
| M0 part 1: the scaffold, the manifest, the documents, ADRs 006–011 | done 2026-12-22 (2b8a889) |
| M0 part 2: the oracle's core and the spec's facts; `sinh`; P1, P2, P7 | done 2026-12-22 (279642b) |
| M0 part 3: P3, every constant against its published source; the truth and the model, and the conflict sweep P4, which fixes K; P5, P6; `gates.sh` and the ledgers | done 2026-12-22 (05cd3ed) |
| M1 part 1: the constants, the math wrappers, a number's text, the bundle, the golden replay | done 2026-12-22 (b4e9378) |
| M1 part 2: owned memory, errors, JSON parts, logging. It closes M1 | done 2026-12-23 (ff0b4e1) |
| M2 part 1: `lorentz` and `metric`, the first physics | done 2026-12-23 (5c550c8) |
| M2 part 2: `black_hole`, `geodesic`, `lensing`. It closes M2 | done 2026-12-23 (67dcd5c) |
| M3: `friedmann` and `expansion`, in one part | done 2026-12-23 (03e26eb) |
| M4 part 1: `quantum_field` (the momenta), `propagator`, `vacuum` | done 2026-12-23 (aeed2be) |
| M4 part 2: `coupling`, `feynman`. It closes M4 | done 2026-12-23 (9468c20) |
| M5: `holographic`, `fixed_point`, in one part. The primary port is complete with it | done 2026-12-23 (8911676) |
| M6: `scale_bridge`, Scales 3 to 7, in one part. Every module of 1.0.1 is ported with it | done 2026-12-23 (18f1eca) |
| M7: the release: the examples, the doc tests, the guides, the workflows | done 2026-12-23 (61ae16d); `VERSION` 2.0.0 on 2026-12-24. **The port is complete with it** |
| 2.0.1: the audit and its repairs | done 2026-12-24 (3afca2d). One step failed in CI, the corpus's digests; repaired after that commit |

**The constants are settled**: the maintainer accepted R10 to R13 on 2026-12-22 (plan §14). `src/constants.cyr` is generated from them.

### M0 part 1, 2026-12-22

- **The scaffold**
  - `cargo clean` removed 3.0 GiB of build output, then `cyrius port .` ran at 6.7.24. `BENCHMARKS.md` and the two Rust scripts were moved by
    hand.
  - **The spec is as tagged.** GitHub's tarball of tag `1.0.1` equals the local tag in all 58 files. The 43 of them that are now in
    `rust-old/` are byte for byte the tag's. One more file is there, `LINES_OF_SOURCE.txt`, which the scaffold writes. `Cargo.lock` stays
    tracked, as in 1.0.1; ADR 010 records the versions that define 1.x's JSON bytes.
- **The manifest** has hisab 3.6.0, its nine stdlib leaves, and `syscalls` and `io` for the scaffold. `[lib]` joins with the first module (M1).
- **The suite** holds the four hisab functions that the port calls to exact values. P2 does the thorough check.
- **The zugot recipe** (`marketplace/hisab-mimamsa.cyml`, D20) moved from 1.0.0 to 1.0.1, with the tag tarball's sha256 `e810a670…`. zugot's
  validator passes on all 572 recipes. It is uncommitted in that repo, and the recipe has not been built.
- **Checks**, at 6.7.24: `deps --locked`, `deps --verify`, `build`, `test` and `test --bounds` on x86_64 ELF; `build` and `test` on
  aarch64 (qemu) and PE (wine); `bench`, `fuzz --poison`, `fmt --check`, `lint`, `doc --check`, `vet` and `audit` pass with no warning. Every
  relative link in the documents resolves. The CI job's commands pass on a fresh copy of the files git would commit; the workflows themselves
  have not run, which needs a push.

### M0 part 2, 2026-12-22

The probes' records are in [`port-parity.md`](port-parity.md).

- **The spec's facts are frozen** (D19): 292 of them in `scripts/oracle/spec_facts.txt`, read from the text of `rust-old/`. Their totals are the
  plan's: 360 tests, 20 benches, 4 examples, 23 serde types, 71 spans and 61 events.
- **P1**: 91 language checks, and the spec's 59 float literals written without an exponent, on three targets. 0 differ.
- **P2**: 2,728,179 arguments on each target. ganita's functions and `sinh` are correctly rounded on all. hisab's complex arithmetic and RK4 equal
  their model on 95,132 results and 1,410 runs, the extended path included.
- **P7**: 23,909 values in 13 forms, 0 differ. `{:e}` is built from `lib/float_text.cyr`'s digits, which has every other form.
- **The first library file**: `src/crmath_ext.cyr`, copied from falak 2.1.1 by script. `[lib]` still waits for M1.
- **For part 3**: RK4 at two or three steps over 32 e-folds is 11 to 57 ulp from the same method without rounding, so P4 has to choose its
  step counts with care.
- **Checks**, at 6.7.24: `deps --locked` and `--verify`; `build` with no warning and `test` on x86_64 ELF (`--bounds` too), aarch64 (qemu) and PE
  (wine); `bench`, `fuzz --poison`, `vet` and `audit`; `fmt --check`, `lint` and `doc --check` on every Cyrius file. The corpus, its digests,
  the facts, the literals and the copy of `sinh` are current, and every relative link resolves.

### M0 part 3, 2026-12-22

The probes' records are in [`port-parity.md`](port-parity.md), and what the port repairs is in [ADR 007](../adr/007-port-divergences.md), rows A1
to A14.

- **P3**: 18 constants and 4 preset values against 14 pinned sources. 15 stand, 6 change and one constant is new, all accepted by the
  maintainer.
- **The truth and the model**: every numeric function of 1.0.1 twice, as an exact definition in MPFR and as the port's binary64 formula.
- **P4**: 206,507 rows, 0 outside K = 16, the worst at 7.93 units. 1.0.1's own formula fails in each of the 51 cases where the port's differs.
- **P5**: 1.x's JSON of all 23 types comes back byte for byte on three targets.
- **P6**: 13 of the 20 benches call no transcendental. The position-space propagator will take about seven times Rust's time.
- **`scripts/gates.sh`** runs everything, and **three ledgers** are generated or checked by it: 1.0.1's tests, its public surface, and the
  requests to upstream libraries.
- **No library file changed.** `src/` still holds `crmath_ext` and the scaffold.
- **Checks**, at 6.7.24: `gates.sh` is green, 41 steps in 70 to 140 seconds, by how busy the host is. It skips by name what M1 and M7 bring: the bundle, the
  examples, the guides' code blocks and the coverage. **13 faults planted in three copies of the repo are all reported**, each by the steps it
  breaks: a formula off by 10⁻⁷, a published number, a stale ledger, a broken link, an edited spec, a digest, an unformatted file, a wrong JSON
  text, a wrong expectation in a suite, an edited copy of `sinh` that gives the same results, RK4's sum in another order, a note naming no
  ledger row, and a changed `lib/`.

### M1 part 1, 2026-12-22

- **`src/constants.cyr`** is generated by `gen.py`: 19 public constants (1.0.1's 18, and `MIMAMSA_ALPHA_MZ`), and six private ones: π, the
  Planck preset's Ω_m and Ω_r, the two component guards and the aspects' orb. The guards are near 10¹⁵⁴, so they stand as bits.
- **`src/mathx.cyr`**: the correctly rounded functions, `powi` by tara's integer form, and Rust's `max`, `min`, `clamp`, `%`, `is_finite` and
  `total_cmp`. **`src/numtext.cyr`**: `{}`, `{:.3e}` and `{:e}`.
- **`dist/hisab-mimamsa.cyr`** exists, with four modules. A consumer that includes only it builds without a warning and runs on the three targets.
- **The golden replay**: 17,194 rows bit for bit on x86_64 ELF (`--bounds` too), aarch64 and PE. The corpus gained the constants, Rust's float
  methods, and the numbers with two equally short texts.
- **The functions again, through the wrappers**: 2,929,166 arguments on each target, 0 mismatches. `powi` is now held for every n from −4 to 42.
- **The fuzz harness**: 200,000 rounds of random bits. Each function keeps its symmetry, range and domain, and each shortest text reads back as
  its number.
- **21 faults planted in copies are all reported.** One was not at first, `{:e}` breaking a tie to even: no golden row held such a tie. 32 do now.
- **Two PE runs failed once**, when wine lost its server while the host was busy. The verifier reported them as failures, and both passed when run
  again. The cause is not known: 408 further starts in groups of six did not fail.
- **CI writes the golden corpus** before it runs the suites, with Python 3.14 and MPFR on the runner. Its commands pass on a fresh copy of the
  files git would commit; the workflow itself has not run, which needs a push. The whole gate goes to CI in M7.
- **Checks**, at 6.7.24: `gates.sh` is green, 48 steps. It skips by name the bundle with logging and the coverage (M1 part 2), the examples
  (M7), and the guides' code blocks (the first guide that shows a call).

### M1 part 2, 2026-12-23

- **`src/owned.cyr`**, `src/error.cyr`, `src/logging.cyr` and `src/json.cyr`: brahmanda 2.1.0's, for this library's errors, events and types. New
  here are an event with any number of fields, a message's placeholders written as Rust's own format strings, the checks on a complex number,
  and the JSON parts for a bool, a `u8`, a list, and a record of numbers read from its shape.
- **The public functions** are those of `error.rs` and `logging.rs`, and a buffer's and an error's `_init` and `_drop`. No module calls the JSON
  parts yet: the first types come in M2.
- **The golden corpus** gained 7,743 rows, all bit for bit or byte for byte on the three targets: 1,748 of `error`, 5,435 of `json`, 560 of `logging`.
- **`tests/json_types.cyr`** has a codec of each of 1.0.1's 23 serde types, written from the parts. The golden rows and the fuzz harness run
  through it, so every form a codec takes is tested before its type lands. A type's own codec takes its place with its module.
- **The fuzz harness** reads 60,000 damaged documents and as many damaged lists of levels, a quarter of the documents with memory that runs out.
  No block is left behind, and a document that is read is written and read again to the same bytes.
- **61 faults planted in copies are all reported**: 59 by the suites as they were, and two not at first. A region that copies too much into a
  smaller piece had no test, and has one now. A wrong name of the environment variable is reported by the gate's consumer, not by a suite.
- **Six more rows in [ADR 007](../adr/007-port-divergences.md)**, 17 to 22. The one a user meets first: `HISAB_MIMAMSA_LOG` takes one level for the
  whole library, not one for each module.
- **Checks**, at 6.7.24: `gates.sh` is green, 55 steps in 283 to 438 seconds, by how busy the host is. The bundle's consumer, with logging and without, and the
  coverage (14 of 14 public functions run by the suites) are among them for the first time. It skips by name the examples (M7) and the guides'
  code blocks.

### M2 part 1, 2026-12-23

- **`src/lorentz.cyr`**: 1.0.1's ten functions of special relativity, `MimamsaFourVector` with its interval, class and boosts, and
  `MIMAMSA_INTERVAL_TYPE_*`. **`src/metric.cyr`**: Schwarzschild's radii, a clock's rate, the redshift, a circular orbit's speed, and the two
  enums of names. Each has 1.0.1's spans and events, and each type its JSON functions.
- **The formulas are the model's**, which the truth gate has held to the exact values since M0 part 3. Nothing new differs from 1.0.1:
  [ADR 007](../adr/007-port-divergences.md) already had these in rows A7, A8 and A10.
- **`scripts/oracle/emit/physics.py`** makes the golden rows of a numeric function from one line of a table, and the Cyrius code that replays them.
  The later modules join it. 9,182 rows, bit for bit on the three targets. A refusal's code and text are part of its row. Each call is made again
  without a record for its error, and a boost again over its own argument.
- **57 of M2's 103 tests** are ported, and 4 of its 6 benches ([figures](../benchmarks-rust-v-cyrius.md)).
- **The fuzz harness** makes 40,000 calls on random bits, sizes, and speeds and radii beside the edges. Every success is finite and in the range of
  the exact function, and every refusal gives its reason and writes nothing.
- **66 faults planted in copies are all reported.** One was not at first: a span at `debug` in place of `trace`. The logging suite now looks for that.
- **Checks**, at 6.7.24: `gates.sh` is green, 55 steps in 441 seconds on a busy host. The suites run all 44 public functions. It skips by name the
  examples (M7) and the guides' code blocks. The CI job's commands pass on a fresh copy of the files git would commit; the workflow itself has
  not run, which needs a push.

### M2 part 2, 2026-12-23

- **`src/black_hole.cyr`**: the temperature, entropy, lifetime and surface gravity, and `MimamsaBlackHoleProperties`, which has them all for one
  mass. **`src/geodesic.cyr`**: the effective potential, light's deflection, Shapiro's delay, `MimamsaGeodesicPoint` and
  `MIMAMSA_GEODESIC_TYPE_*`. **`src/lensing.cyr`**: Einstein's ring, a point source's magnification and the critical surface density.
- **The formulas are the model's**, unchanged since M0 part 3; [ADR 007](../adr/007-port-divergences.md) has their differences from 1.0.1 in row A7.
- **One new row in ADR 007**, 23: 1.0.1 logs what `BlackHoleProperties::from_mass` returns, an error included. The port logs it on a success only.
  Two later functions, `at_redshift` in `fixed_point` and in `scale_bridge`, have the same mark. The surface parity now looks for all three.
- **6,492 golden rows**, bit for bit on the three targets.
- **M2 is closed**: its 103 tests, 6 benches and 105 public items are all there, and the gates now require them.
- **The three types' own codecs** took the place of the stand-ins in `tests/json_types.cyr`.
- **The fuzz harness** makes 80,000 calls, over 27 functions, with distances beside each other's edges too.
- **75 faults planted in copies are all reported.** Three planted at first change no result, whatever the input, and were replaced by ones that do.
- **Checks**, at 6.7.24: `gates.sh` is green, 55 steps in 924 seconds on a busy host. The suites run all 61 public functions. It skips by
  name the examples (M7) and the guides' code blocks. The CI job's commands pass on a fresh copy of the files git would commit; the workflow
  itself has not run, which needs a push.

### M3, 2026-12-23

- **`src/friedmann.cyr`**: `MimamsaCosmologicalParameters` with Planck 2018's values, H(z), the critical density, the deceleration today, and the
  age by Simpson's rule in ln(1 + z). **`src/expansion.cyr`**: the comoving, transverse, luminosity and angular diameter distances, the lookback
  time, Hubble's distance, the scale factor and its redshift, and the background's temperature.
- **The formulas are the model's**, and [ADR 007](../adr/007-port-divergences.md) has no new row: A5 has the rule's sum, A7 the critical density,
  A13 the preset's Ω_r. In the model one test changed, so that it refuses a negative step count as the port does (row 7), and one division, which
  raised Python's error where IEEE gives an infinity.
- **The error of the rule itself** at 100 steps, against 10,000: 1.7·10⁻⁹ of the age since z = 1100, 6.6·10⁻⁹ of the distance there, and 4.6·10⁻¹²
  of the distance to z = 1. 1.0.1's test value for the age, 13.790356 Gyr, belongs to its old Ω_r. The suite holds both, each with its own
  radiation.
- **19,090 golden rows**, bit for bit on the three targets.
- **M3 is closed**: its 50 tests, 3 benches and 36 public items are all there, and the gates now require them.
- **The integrand stands in the rule's loop**, not in a function of its own: that call took more than half of the time. The benches are still 11
  to 12 times Rust's ([figures](../benchmarks-rust-v-cyrius.md)).
- **A second numeric fuzz harness**, `tests/cosmology.fcyr`: 60,000 calls on random universes, redshifts beside −1, and up to 80 steps. The two
  share `tests/random.cyr`. It also holds what one function gives by another, such as d_L = (1 + z) d_M.
- **81 faults planted in copies are all reported**, at the first planting.
- **Checks**, at 6.7.24: `gates.sh` is green, 55 steps in 738 seconds on a busy host. The run before it failed one step, because `/tmp` was at
  its quota: `TMPDIR` on a disk avoids that. The suites run all 79 public functions. The gate skips by name the examples (M7) and the guides' code
  blocks. The CI job's commands pass on a fresh copy of the files git would commit; the workflow itself has not run, which needs a push.

### M4 part 1, 2026-12-23

- **`src/quantum_field.cyr`**: `MimamsaFourMomentum` with its sum, difference, product, p² and length in space, `MIMAMSA_FIELD_TYPE_*` and
  `MIMAMSA_GAUGE_CHOICE_FEYNMAN`. **`src/propagator.cyr`**: a scalar's propagator, a fermion's scalar factor and a gauge boson's by momentum, and
  the scalar's of zero momentum by time. **`src/vacuum.cyr`**: the zero-point energy of a mode and of a box, Casimir's force and energy, and the
  vacuum's energy density with a cutoff and in dimensional regularization.
- **The first module on hisab's complex arithmetic** (`cx_div_into`, [ADR 011](../adr/011-hisab-and-the-complex-record.md)). Above 10⁷⁷ GeV, where
  1.0.1's propagator is 0, this one keeps its digits.
- **The formulas are the model's**, and [ADR 007](../adr/007-port-divergences.md) has no new row: they are in A4, A5, A7 and A9. In the model two
  tests changed, so that it refuses a negative count of nodes or of modes as the port does (row 7).
- **7,044 golden rows**, bit for bit on the three targets.
- **56 of M4's 103 tests** are ported, 4 of its 7 benches ([figures](../benchmarks-rust-v-cyrius.md)) and 52 of its 111 public items.
- **The propagator by time takes 12 times as long as Rust's**: 0.98 ms at 4,096 nodes. Nine tenths of that are its 8,192 sines, correctly rounded
  ([ADR 009](../adr/009-correct-rounding-and-rust-float-semantics.md)). Writing the term inside the loop, which helped M3's integrals, gains
  nothing here.
- **A third numeric fuzz harness**, `tests/quantum_field.fcyr`: 80,000 calls on random momenta, masses beside their shell, and up to 60 nodes. It
  also holds what one function gives by another, such as p·p = p².
- **87 faults planted in copies are all reported.** One planted at first changes no result, whatever the input, and was replaced by one that does.
- **Checks**, at 6.7.24: `gates.sh` is green, 55 steps in 1,059 seconds on a busy host. The suites run all 102 public functions. It skips by name
  the examples (M7) and the guides' code blocks. The CI job's commands pass on a fresh copy of the files git would commit; the workflow itself has
  not run, which needs a push.

### M4 part 2, 2026-12-23

- **`src/coupling.cyr`**: the β-functions of QED and QCD at one loop, asymptotic freedom, and each coupling carried from one energy to another, by
  hisab's RK4 or in closed form, with the Landau poles refused; `MimamsaCouplingAnalysis`. **`src/feynman.cyr`**: `MIMAMSA_PARTICLE_TYPE_*`,
  vertices, lines and `MimamsaTreeDiagram`, whether a diagram keeps its momentum, its amplitude, Mandelstam's s, t and u with their identity, and
  the two cross sections. **It closes M4**: `LANDED` has M4, so the ledgers require all of its tests, benches and public items.
- **The first records that own lists** (D14). A vertex and a diagram have `_init`, `_drop` and `_clone`, functions that add a copy of a thing, and
  functions that give one by its number. A refused allocation leaves everything as it was, and a read of JSON takes its memory from the owner of
  the record that it fills. For this, a document being read (`src/json.cyr`) knows an owner.
- **[ADR 007](../adr/007-port-divergences.md)'s row 15 was wrong and is corrected.** It said that hisab 3.6.0 refuses a Runge-Kutta state that
  overflows. Measured, hisab returns the infinity, and this library's check of its result refuses it: the same code as 1.0.1, with "result is
  -inf" where 1.0.1 has "result is NaN". No argument reaches hisab's own refusal, in either library. The model said the same as the row and is
  corrected with it. No row is new. `n_f` outside Rust's `u8` and fewer than one step are refused (row 7), and so is a particle that is none (row
  6).
- **6,474 golden rows**, bit for bit on the three targets: 3,741 of `coupling` and 2,733 of `feynman`, of which 764 have lists.
- **M4's 103 tests are all ported**, as are its 7 benches ([figures](../benchmarks-rust-v-cyrius.md)) and its 111 public items. The six types of
  this part left the stand-ins of `tests/json_types.cyr` for the library's own JSON functions.
- **The three new benches are slower than Rust's**: 154 and 169 ns against 10.5 and 12.3 for the closed forms, half of it their one correctly
  rounded `ln`, and 10.9 µs against 4.5 for 100 steps of RK4.
- **Fuzzing**: `tests/quantum_field.fcyr` now makes 135,000 calls over 27 functions, and a new harness, `tests/diagrams.fcyr`, builds, copies,
  writes, reads and drops 12,000 diagrams, a third of them with memory that runs out.
- **104 faults planted in copies are all reported.** The first run missed five. Two of them change no result, whatever the input, and one showed a
  branch in the source that did nothing; it is gone. The other two were gaps in the `feynman` suite, which now has the checks.
- **Checks**, at 6.7.24: `gates.sh` is green, 55 steps in 1,031 seconds on a busy host. The suites run all 142 public functions. It skips by name
  the examples (M7) and the guides' code blocks. The CI job's commands pass on a fresh copy of the files git would commit; the workflow itself has
  not run, which needs a push.

### M5, 2026-12-23

- **`src/holographic.cyr`**: Bekenstein's bound, the holographic bound, an entropy in bits, a black hole's information, and the entropy of the
  universe's horizon. **`src/fixed_point.cyr`**: `MIMAMSA_COSMIC_PHASE_*`, the entropy ratio, the manifestation intensity and its slope, the unity
  parameter, and `MimamsaFixedPointState`. **The primary port is complete**: only `scale_bridge` (M6) is left of 1.0.1's modules.
- **One new row in [ADR 007](../adr/007-port-divergences.md)**, A15. The truth gate now samples these functions to z = 10³⁰⁰, and there 1.0.1's
  `cosmic_phase` says that dark energy leads a universe which has radiation and no matter: 0 times an infinity is NaN, and NaN is larger than
  nothing. The model had the same fault and is repaired. So is a second one, in row A3: a universe of Ω_Λ alone was refused past z = 1.3·10¹⁵⁴.
- **What stays**: `hubble_parameter` and the integrals of M3 still refuse that universe there, as 1.0.1 does.
- **14,695 golden rows**, bit for bit on the three targets: 2,201 of `holographic` and 12,494 of `fixed_point`.
- **M5's 35 tests are all ported**, as are its 3 benches ([figures](../benchmarks-rust-v-cyrius.md)) and its 40 public items, and the gates now
  require them. Its two types left the stand-ins of `tests/json_types.cyr`; only `scale_bridge`'s remain there.
- **A new fuzz harness**, `tests/unified.fcyr`: 110,000 calls over 11 functions. It also holds what one function gives by another, such as a phase
  that has the largest density. It shares its random universes with `tests/cosmology.fcyr` by `tests/universe.cyr`.
- **340 faults planted in copies, by script this time**: 319 are reported. The other 21 change nothing that a caller can see: ten levels of a
  span's exit, which sakshi takes from its entry, six start values that are always written over, and five on ways that no argument reaches. The
  first eight had shown a gap in the `logging` suite, which now looks for a span at `debug` in place of `trace` here too.
- **Checks**, at 6.7.24: all 55 steps of `gates.sh` are green. Its sections ran at the same time, each in its own copy of the repo, and the benches
  alone; that took two minutes in place of seventeen. The script itself is as it was, and was not run whole. The suites run all 156 public
  functions. It skips by name the examples (M7) and the guides' code blocks. The CI job's commands pass on a fresh copy of the files git would
  commit; the workflow itself has not run, which needs a push.

### M6, 2026-12-23

- **`src/scale_bridge.cyr`**: the couplings by energy; the shares of the elements, the modalities and the houses, the aspects' tension and harmony,
  and the share of planets that go backwards; and Scales 3 to 7, with four records for their fields. It takes plain numbers alone
  ([ADR 003](../adr/003-dependency-free-bridges.md)). **Every module of 1.0.1 is ported with it.**
- **No new row in [ADR 007](../adr/007-port-divergences.md)**: A1 to A3, A6, A7 and A12 have its differences. The truth gate now samples
  `at_redshift` to z = 10³⁰⁰, as it does those of `fixed_point`, and found nothing more. Row A2 now says that its trace has one more span.
- **A branch is gone from the model and the port**: the sign of a longitude was corrected upwards where a rounded quotient fell short of it, which
  a correctly rounded division never does. The planted faults showed it.
- **Three refusals that no argument reaches** stand as in 1.0.1, "zero total weight": ten planets always weigh 12. Their events and texts are tested.
- **The three tables**, the signs' elements and modalities and the planets' weights, are generated into `src/constants.cyr` with the constants.
- **14,284 golden rows**, bit for bit on the three targets.
- **M6's 49 tests are all ported**, as are its bench ([figures](../benchmarks-rust-v-cyrius.md)) and its 44 public items, and the gates now require
  them. The stand-ins of `tests/json_types.cyr` are gone: all 23 types go through the library's own JSON functions.
- **A new fuzz harness**, `tests/bridge.fcyr`: 120,000 calls over 12 functions, on longitudes on and beside each boundary. It finds each sign and
  house again in another way, and holds a whole to its parts.
- **750 faults planted in copies, by script**: 36 do not compile, and 656 of the other 714 are reported. The first run had shown gaps, which now
  have checks: the exact order of two longitudes a rounded turn apart, the edge at which two eigenvalues are equal, three texts, and reads past an
  array's end. The 58 that are left change nothing that a caller can see: twelve levels of a span's exit, 13 on the three refusals above, 14 sizes
  one larger than an array on the stack, seven values that are written over or never read, and 12 that give the same result for every
  argument.
- **Checks**, at 6.7.24: all 55 steps of `gates.sh` are green, its sections at the same time in copies of the repo, as for M5; the script itself was
  not run whole. The suites run all 177 public functions. It skips by name the examples (M7) and the guides' code blocks. The CI job's commands
  pass on a fresh copy of the files git would commit; the workflow itself has not run, which needs a push.

### M7, 2026-12-23: the release

- **The four examples**, `docs/examples/`: relativity, cosmology, qft and unified, 1.0.1's. Each prints its `.expected`, which `gen.py` writes from
  the models (`scripts/oracle/emit/examples.py`), on all three targets. The one of quantum fields differs from 1.0.1's in substance: that
  called α's value at zero energy α(M_Z), and ran the coupling from it (row A12).
- **The nine doc tests**, in `tests/documentation.tcyr` on the bundle, by public names alone. **The ledger is at 384 of 384**: 360 tests, 20 benches
  and 4 examples. No library code changed in M7.
- **The guides**: the [migration guide](../guides/migration-2.0.md), a new [getting-started guide](../guides/getting-started.md), and the README.
  `scripts/doc_code.py` builds and runs their eleven pieces of Cyrius, and holds a number in a comment to what is printed. A project made
  from the migration guide's manifest and first program, on a local copy tagged 2.0.0, builds and runs on the three targets, and with logging.
- **How far results move** from 1.0.1's: `scripts/probes/m7_moved.py`, 21 values. The gate holds the guide's two tables to it.
- **The benches again, on a quiet machine**: [figures](../benchmarks-rust-v-cyrius.md), 1.7 to 12 times Rust's record. P6 too.
- **The gate asks for completeness** now: every test accounted for, every public item carried, and every literal of 1.0.1's in the port or in
  `scripts/literals.py`'s table of the three replaced. A missing example, guide checker or bundle fails, where it was skipped while the port was
  under way. It has four parts, and fails if CI does not name them all.
- **The workflows**: CI runs `scripts/gates.sh` whole, each part on a runner of its own. A release publishes the source, the bundle with its sidecar,
  and their checksums, and is refused without a CHANGELOG section. Neither has run on GitHub yet, which needs a push.
- **Checks**, at 6.7.24: all 95 steps of `gates.sh` are green on this tree, with nothing skipped. Its four parts ran at the same time, each in its own
  copy of the repo, in about two minutes; the script was not run whole in one go. The 27 suites pass on x86_64 ELF, on aarch64 under qemu and as
  PE under wine, and run all 177 public functions. The CI job's commands pass on a fresh copy of the files git would commit, where four
  steps skip what a runner does not have: the published sources, and the checkouts of the sibling libraries. The release job's steps pass
  on a local copy set to 2.0.0, but for the two that need GitHub: installing the toolchain, and publishing.

### 2.0.1, 2026-12-24: the audit

The record is [`docs/audit/2026-12-24-audit.md`](../audit/2026-12-24-audit.md), and what each repair changes in a result is in
[ADR 007](../adr/007-port-divergences.md), rows A16 to A22 and 24.

- **Three rounds of review**: nine readers and eight sceptics on 2.0.0, nine reviewers on the repairs, and five more with four sceptics on what those
  changed. The last found nothing above low.
- **No ordinary result of 2.0.0 was wrong.** The repairs that move a value are beside c, in a closed universe that has bounced, in a coupling run by one
  or two steps, and at the ends of an f64's range. What a user could meet on an ordinary day was in the words: a lens's distances, the unit of an
  amplitude, a record copied with `memcpy`.
- **The corpus** has 1,175 rows more than 2.0.0's, and `scripts/oracle/sweep.py` goes beyond it: some 753,000 rows of 2.0.1, 0 differ.
- **The corpus is the same on every machine** (`scripts/oracle/portable.py`): tried under glibc 2.36, 2.39, 2.43 and 2.44, musl, and emulated aarch64.
- **The truth gate**: 98 cases, for 95. It judges each refusal by itself, and holds the truth to twice its precision.
- **The speed**: the short formulas take 0.45 to 0.84 of 2.0.0's time, and the distances and times by steps 1 to 5 % more
  ([figures](../benchmarks-rust-v-cyrius.md)).
- **Checks**, at 6.7.24: the four parts of `gates.sh` are green on this tree, 100 steps, with nothing skipped. They ran at the same time, each in its own
  copy of the repo; the script was not run whole in one go, which is 90 steps, since the parts have some in common. The 27 suites pass on x86_64 ELF, on
  aarch64 under qemu and as PE under wine, and run all 177 public functions. The CI job's commands pass on a fresh copy of the files git would commit,
  where a runner's four checks without their files are skipped or done in part. **In CI itself 3afca2d failed one step**, `gen-digests`: the corpus was
  drawn with the C library's mathematics, whose `cosh` differs in the last digit between glibc 2.44 here and 2.43 there. It is drawn without it now, and
  `portable.py` holds it to that; the reference part passes in a container of the runner's Ubuntu 26.04 too. The release job's steps pass on a local copy
  tagged 2.0.1, but for the publishing itself, which needs GitHub.

## Toolchain

- **Cyrius pin**: 6.7.24 (`cyrius.cyml` `[package].cyrius`), hisab 3.6.0's own
- **Reference tooling**: Python 3.14 and MPFR 4.2.2 through ctypes. No model needs gcc. No Rust.

## Source

- **Rust spec**: 5,660 lines in `src/`, of which 2,177 are library code (plan §1), and 2,120 in `tests/`, `examples/` and `benches/`. Frozen
  at `rust-old/`.
- **Cyrius port**: `constants`, `crmath_ext`, `mathx`, `numtext`, `owned`, `error`, `logging`, `json`, `lorentz`,
  `metric`, `black_hole`, `geodesic`, `lensing`,
  `friedmann`, `expansion`, `quantum_field`, `propagator`, `vacuum`, `coupling`, `feynman`, `holographic`, `fixed_point` and `scale_bridge`, 5,357
  lines by `cyrius distlib`'s count (the bundle's file has 5,435, with its headings), and the scaffold's binary, `src/main.cyr`.

## Tests

2,309 assertions in 27 suites: `logging` 772, `mathx` 393, `scale_bridge` 134, `feynman` 89, `foundation` 85, `adversarial` 74, `lorentz` 72,
`coupling` 63, `crmath` 61, `fixed_point` 56, `invariants` 53, `friedmann` 49, `serde_roundtrip` 44, `buffers` 39, `geodesic` 38, `propagator` 36,
`expansion` 31, `quantum_field` 31, `metric` 30, `vacuum` 27, `black_hole` 25, `holographic` 24, `lensing` 21, `constants` 17, `documentation` 11,
`hisab` 10 and `parity` 24, which replays the corpus (102,850 rows; `logging` replays its own 560). `adversarial`, `documentation`, `invariants` and
`serde_roundtrip` run on the bundle, as a consumer takes it. The [Rust test
ledger](rust-test-ledger.md) stands at 360 of 360 (222 unit, 74 adversarial, 34 invariant, 17 serde, 4 integration, 9 doc), with all 20 benches and 4
examples, and the public surface at 369 of 369 items.

## Dependencies

- stdlib: string, fmt, alloc, vec, str, syscalls, io, math, ganita, fnptr, result, float_text, freelist, bayan; sakshi under
  `-D MIMAMSA_LOGGING`; for tests, assert and bench
- **hisab 3.6.0** (commit 4b40cac), locked in `cyrius.lock`

A program that links hisab and calls none of it is 29 KB on x86_64 ELF and 2.3 MB on aarch64 and PE, where cyrius 6.7.24 blanks dead code and
leaves it in the file. The four examples are 75 to 159 KB, and 2.8 to 2.9 MB.

## Consumers

No project beside this one on the maintainer's machine names hisab-mimamsa in its manifest (checked 2026-12-22). The planned consumers are in
`CLAUDE.md`. Bridges to other libraries, and consumer work, wait until the port, its audit and the repairs are done (plan §12).

## Next

1. **The tag 2.0.1**, which is the maintainer's, once CI has passed on the commit. The release workflow does the rest.
2. **What names a published release**, after it: zugot's recipe (`marketplace/hisab-mimamsa.cyml`), which needs the source tarball's checksum and
   takes brahmanda's shape, a `native-binary` with no Rust; and the agnosticos registry, whose page (`docs/applications/libs/hisab-mimamsa.md`) and
   version column still say Rust and 1.0.1.
3. **What the audit leaves to the maintainer**: whether curvature belongs in the entropy ratio (it needs an ADR), and whether house cusps that go
   round more than once are to be refused.

After that: `rust-old/` goes by the maintainer's word, and then the bridges and consumers (plan §12).

`rust-old/` is still needed: `spec_facts.py --check` compares the record with it.
