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
| M0 part 1: the scaffold, the manifest, the documents, ADRs 006–011 | done 2026-12-22, awaiting the maintainer's commit |
| M0 part 2: the oracle's core and the spec's facts; P1, P2, P7 | next |
| M0 part 3: P3, every constant against its published source; the truth and the model, and the conflict sweep P4, which fixes K; P5, P6; `gates.sh` and the ledgers | — |
| M1–M7 | — |

**P3 and P4 report to the maintainer before any module is written** (plan §6).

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

## Toolchain

- **Cyrius pin**: 6.7.24 (`cyrius.cyml` `[package].cyrius`), hisab 3.6.0's own
- **Reference tooling** (from M0 part 2): Python 3, MPFR through ctypes, and gcc. No Rust.

## Source

- **Rust spec**: 5,660 lines in `src/`, of which 2,177 are library code (plan §1), and 2,120 in `tests/`, `examples/` and `benches/`. Frozen
  at `rust-old/`.
- **Cyrius port**: the scaffold only (`src/main.cyr` and the test, bench and fuzz stubs).

## Tests

The scaffold's suite has 10 assertions. The Rust test ledger stands at 0 of 360 (222 unit, 74 adversarial, 34 invariant, 17 serde, 4
integration, 9 doc).

## Dependencies

- stdlib: string, fmt, alloc, vec, str, syscalls, io, math, ganita, fnptr, result; for tests, assert and bench
- **hisab 3.6.0** (commit 4b40cac), locked in `cyrius.lock`

A program that links hisab and calls none of it is 29 KB on x86_64 ELF and 2.3 MB on aarch64 and PE, where cyrius 6.7.24 blanks dead code and
leaves it in the file.

## Consumers

No project beside this one on the maintainer's machine names hisab-mimamsa in its manifest (checked 2026-12-22). The planned consumers are in
`CLAUDE.md`. Bridges to other libraries, and consumer work, wait until the port, its audit and the repairs are done (plan §12).

## Next

M0 part 2: the oracle's core (`mpfr_ref`, `golden`, `rustsrc`, `spec_facts`, `gen`, `literals`, `cr_verify`), then P1 (the language forms on
three targets), P2 (the math functions and hisab's, over this library's arguments) and P7 (Rust's number text).
