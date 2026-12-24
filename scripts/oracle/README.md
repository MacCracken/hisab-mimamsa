# scripts/oracle — hisab-mimamsa's reference

The reference is **accuracy**, by two gates ([ADR 008](../../docs/adr/008-two-gates-truth-and-bits.md)). Rust 1.0.1 says what to port and is
read as text; nothing here compiles or runs it. Python 3's standard library and MPFR through ctypes. The core is brahmanda's, and falak's
before it, re-pointed.

```sh
python3 -I -B scripts/oracle/mpfr_ref.py                   # the MPFR binding's self-checks
python3 -I -B scripts/oracle/golden.py                     # the row format's and the number texts' self-checks
python3 -I -B scripts/oracle/spec_facts.py --check .       # the record equals rust-old/, and rust-old/ is unedited
python3 -I -B scripts/oracle/gen.py --write .              # write tests/golden/ and the generated files
python3 -I -B scripts/oracle/gen.py --check .              # every generated file is current
python3 -I -B scripts/oracle/gen.py --digests .            # the corpus matches digests.txt
python3 -I -B scripts/oracle/portable.py --check           # ... and would on any machine: made with the C library's mathematics refused
python3 -I -B scripts/oracle/mpfr_ref.py --check .         # every single-primitive class-C row against MPFR
python3 -I -B scripts/oracle/published.py --check .        # the sources' numbers; --fetch gets the files again
python3 -I -B scripts/oracle/constants.py --check .        # P3: every constant and literal (--list, --self-test)
python3 -I -B scripts/oracle/truth_check.py                # the truth gate, on the model (--rows N, --only TEXT, --list)
python3 -I -B scripts/oracle/truth_check.py --old          # 1.0.1's own formulas: each has to fail somewhere
python3 -I -B scripts/oracle/truth_check.py --published    # published numbers, and 1.0.1's documented claims
python3 -I -B scripts/oracle/truth_check.py --salt TEXT    # ... on other rows than the gate's, for an audit
python3 -I -B scripts/oracle/sweep.py . --hostile 8         # ... and the bits: port against model on other and on hostile arguments
python3 -I -B scripts/oracle/cr_verify.py --quick          # P2: the math functions on three targets (the full run: no --quick)
python3 -I -B scripts/vendor_crmath.py --check ../falak    # src/crmath_ext.cyr is what falak 2.1.1 gives
python3 -I -B scripts/literals.py --complete .             # every float literal in src/ has the spec's value, and the other way round
bash scripts/probes/run.sh                                 # the gated probes: P1, P2's hisab half, P7
python3 -I -B scripts/probes/p5_json.py                    # P5: 1.x's JSON on three targets
python3 -I -B scripts/probes/m7_moved.py                   # how far results moved from 1.0.1's (--check: the migration guide's tables)
python3 -I -B scripts/doc_code.py .                        # the README's and the guides' code builds, runs and prints what it says
bash scripts/gates.sh                                      # all of it, and the suites, in four parts
```

| File | What it holds |
|---|---|
| `mpfr_ref.py` | the seven transcendentals 1.0.1 calls, `pow`, `powi` and decimal texts, each rounded once |
| `golden.py` | the golden row format (its docstring is the specification), and Rust's `{}`, `{:.N}`, `{:.Ne}`, `{:e}` and serde_json's text by exact arithmetic |
| `rustsrc.py` | the readers of `rust-old/`: a tokenizer and an item parser that raise on any form they do not know |
| `spec_facts.py`, `spec_facts.txt` | the readers' recorded answers (D19). Every tool reads the record, so deleting `rust-old/` breaks nothing |
| `gen.py`, `digests.txt` | the golden corpus, and the generated files `src/constants.cyr`, `tests/parity_const.cyr`, `tests/parity_fns.cyr` and `docs/examples/*.expected`; the corpus is never committed, its digests are |
| `portable.py` | the generator again, where a use of the C library's `exp`, `log`, `pow` and the like raises: their last digit is not the same everywhere, and the digests have to be |
| `model/hisab.py` | hisab's complex arithmetic and RK4, bit for bit, from their documented rules; the unbounded forms are exact rationals |
| `published.py`, `published.txt` | the published sources at pinned hashes, and the numbers read out of them. `downloads/` is not committed |
| `constants.py` | P3: each constant rounded once from its definition, against 1.0.1's |
| `truth/` | the exact mathematics: `real.py` (256-bit arithmetic), `gravity.py`, `fields.py`, `rules.py` (the stepped rules), `signs.py` (Scales 3 to 5, in rationals), and `cases.py`, which samples each function's domain, on the sizes of `draws.py` |
| `model/` (the rest) | the port's binary64 formulas, by module. `v101.py` has 1.0.1's own where they differ, `jsontext.py` its JSON text |
| `emit/physics.py` | the golden modules of the numeric functions: a table with each function's arguments, results and model. Its arguments are the truth gate's samples, and the branch points on both sides with every hostile value. It writes `tests/parity_fns.cyr`, which calls them |
| `emit/examples.py` | what the four examples print, transcribed from 1.0.1's on the models |
| `emit/` (the rest) | the golden modules that are not numbers: `error.py` (the text of each error, the checks of `error.rs`, a message's placeholders), `json.py` on `jsonread.py` (how serde_json reads a document, transcribed), and `logging.py` on `logfilter.py` (tracing-subscriber's `EnvFilter`, transcribed) |
| `truth_check.py` | the truth gate: the model against the truth, within K = 16 |
| `sweep.py` | the bits gate beyond the corpus, for an audit: the corpus drawn with other seeds, and hostile rows of every numeric function |
| `milestones.py` | which milestone brings which module; the ledgers read it |
| `cr_verify.py` | probe P2's first half: `src/mathx.cyr`'s wrappers against MPFR, ganita's functions over this library's arguments, `powi` for n from −4 to 42, and `sinh` over its whole domain |
| `targets.py` | builds a program and runs it on ELF, aarch64 and PE, side by side |

**To change a formula**, change `truth/` only from a definition or a cited source, never to agree with `model/`. Then run `truth_check.py --rows 2400`.
**To change a generated file**, change the generator: `--write`, read the diff, then `--record` and commit `digests.txt`.
**To read something new from the spec**, add a `@fact` reader to `rustsrc.py`, then `spec_facts.py --freeze .`.
**To take a new hisab tag**, change it in `cyrius.cyml`, run `scripts/probes/p2_hisab.py`, and compare the golden corpus.
**To take a new cyrius pin**, which brings its own ganita, run `cr_verify.py` in full.

## The golden corpus

A row's class says how its value was made: **A** exactly, by integer or rational arithmetic; **B** by IEEE operations alone, one or a
formula of them in the port's order; **C** with a correctly rounded operation of MPFR's, one or a formula that has some.

| Module | Rows | Class | What it is |
|---|---:|---|---|
| `constants` | 68 | A | every constant's bits: 1.0.1's 18, `MIMAMSA_ALPHA_MZ` and the fifteen private ones; and each cell of the three private tables, the signs' elements and modalities and the planets' weights |
| `math` | 5,080 | C, B, A | each primitive 1.0.1 calls, on specials, the ends of the kernels' branches and this library's ranges; and Rust's own float methods |
| `text` | 12,089 | A | the eleven forms in which 1.0.1, its examples and serde_json print an f64. P7 prints the same values on every target |
| `error` | 1,748 | A | each error's text, what each check of `error.rs` gives, and a message's placeholders |
| `json` | 5,435 | A | an f64 written; and for an f64 and each of the 23 types, a document's value as 1.x would write it back, or its refusal |
| `logging` | 560 | A | the level that a `HISAB_MIMAMSA_LOG` value and a default give. `tests/logging.tcyr` replays it |
| `lorentz` | 7,204 | B, A | the sixteen functions of `src/lorentz.cyr`. A row holds the value, or the refusal's code and text |
| `metric` | 2,046 | B | the six of `src/metric.cyr` |
| `black_hole` | 1,470 | C | the four of `src/black_hole.cyr`, and `from_mass`, whose rows hold all six values |
| `geodesic` | 3,776 | B, C | the three of `src/geodesic.cyr`; the potential also for two numbers that are no geodesic type |
| `lensing` | 1,322 | B | the three of `src/lensing.cyr` |
| `friedmann` | 6,669 | C, B, A | the seven numeric functions of `src/friedmann.cyr`: the preset twice, `is_flat`, and four that can refuse |
| `expansion` | 13,135 | C, B | the nine of `src/expansion.cyr`, with step counts about each 16th, where a node is taken afresh |
| `quantum_field` | 2,589 | B, A | the seven numeric functions of `src/quantum_field.cyr`, on momenta about the bound and with squares outside the range |
| `propagator` | 2,154 | B, C | the four of `src/propagator.cyr`: on the mass shell and beside it, and the one by time with a node on the pole |
| `vacuum` | 2,308 | B, C | the six of `src/vacuum.cyr`, with counts of modes up to the largest `i64` |
| `coupling` | 3,757 | C, B, A | the seven of `src/coupling.cyr`: both sides of each Landau pole, scales whose quotient leaves the range, and numbers of flavours that Rust's `u8` has not |
| `feynman` | 2,733 | B | the eight of `src/feynman.cyr`; `emit/diagrams.py` makes the rows of the three that take lists |
| `holographic` | 2,201 | B, C | the five of `src/holographic.cyr`, down to arguments whose products leave the range |
| `fixed_point` | 12,674 | B, C | the six of `src/fixed_point.cyr`: universes with a density missing, held ratios, and redshifts from −1 to 10³⁰⁰. A state's row holds all four values |
| `scale_bridge` | 14,392 | B, C | fifteen functions of `src/scale_bridge.cyr`, two of them private: longitudes on and beside each boundary, turns away, and a rounded 360 from a cusp; eigenvalues in every order and beside the equality's edge. `emit/planets.py` makes the rows of the three that take lists. |
