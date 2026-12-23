# hisab-mimamsa — Current State

> Refreshed every milestone part. `CLAUDE.md` is preferences, process and procedures (durable); this file is **state**
> (volatile).

## Version

**1.0.1** in `VERSION`, which stays there until the port's release milestone (M7) sets 2.0.0. The Rust crate 1.0.1 (tag
`1.0.1`, commit 9f28e14, crates.io 2026-12-14) is the last Rust release and the port's functional spec.

## Port progress

The plan of record is [`hisab-mimamsa-port-plan.md`](hisab-mimamsa-port-plan.md); its decisions D1–D20 are in
[ADR 006](../adr/006-cyrius-port-rust-spec-accuracy-reference.md).

| Part | Status |
|---|---|
| M0 step 0: the start gate, hisab 3.6.0 | passed 2026-12-22 (plan §5) |
| M0 part 1: the scaffold, the manifest, the documents, ADRs 006–011 | done 2026-12-22 (2b8a889) |
| M0 part 2: the oracle's core and the spec's facts; `sinh`; P1, P2, P7 | done 2026-12-22 (279642b) |
| M0 part 3: P3, every constant against its published source; the truth and the model, and the conflict sweep P4, which fixes K; P5, P6; `gates.sh` and the ledgers | done 2026-12-22, awaiting the maintainer's commit |
| M1 part 1 | next |
| M2–M7 | — |

**The constants are settled**: the maintainer accepted R10 to R13 on 2026-12-22 (plan §14). M1 generates `src/constants.cyr` from them.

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

## Toolchain

- **Cyrius pin**: 6.7.24 (`cyrius.cyml` `[package].cyrius`), hisab 3.6.0's own
- **Reference tooling**: Python 3.14 and MPFR 4.2.2 through ctypes. No model needs gcc. No Rust.

## Source

- **Rust spec**: 5,660 lines in `src/`, of which 2,177 are library code (plan §1), and 2,120 in `tests/`, `examples/` and `benches/`. Frozen
  at `rust-old/`.
- **Cyrius port**: `crmath_ext` (`sinh`), and the scaffold (`src/main.cyr` and the test, bench and fuzz stubs).

## Tests

71 assertions in 2 suites: 61 on `sinh`, 10 in the scaffold's. The [Rust test ledger](rust-test-ledger.md) stands at 0 of 360 (222 unit, 74 adversarial, 34 invariant, 17 serde, 4
integration, 9 doc), and the public surface at 0 of 366 items.

## Dependencies

- stdlib: string, fmt, alloc, vec, str, syscalls, io, math, ganita, fnptr, result; for tests, assert and bench
- **hisab 3.6.0** (commit 4b40cac), locked in `cyrius.lock`

A program that links hisab and calls none of it is 29 KB on x86_64 ELF and 2.3 MB on aarch64 and PE, where cyrius 6.7.24 blanks dead code and
leaves it in the file.

## Consumers

No project beside this one on the maintainer's machine names hisab-mimamsa in its manifest (checked 2026-12-22). The planned consumers are in
`CLAUDE.md`. Bridges to other libraries, and consumer work, wait until the port, its audit and the repairs are done (plan §12).

## Next

M1, the foundation, in two parts: the wrappers over the math functions, owned memory, errors with Rust's text, JSON parts, logging and the
constants (plan §7).

`rust-old/` is still needed: `spec_facts.py --check` compares the record with it.
