# 006 — Port to Cyrius as 2.0.0: Rust 1.0.1 is the functional spec, accuracy is the reference

**Status**: Accepted. Supersedes [005](005-feature-gated-modules.md) for 2.0.0
**Date**: 2026-12-20 (the maintainer accepted the port plan's decisions D1–D20: "Accept all")

## Context

AGNOS libraries are moving from Rust to Cyrius. hisab-mimamsa 1.0.1, on crates.io since 2026-12-14, is the last Rust release. Its one AGNOS
dependency, hisab, is already Cyrius.

The maintainer's goal: "Rust is taken as functionality and features - accuracy is the oracle. Moving away from Rust do not make oracles
in that language. Bridges can be held until after primary port process."

## Decision

hisab-mimamsa 2.0.0 is a Cyrius library, and **everything ports**. The plan of record is
[`hisab-mimamsa-port-plan.md`](../development/hisab-mimamsa-port-plan.md).

- **Rust 1.0.1 is the functional spec.** It is in `rust-old/` as tagged and is read as text only: never compiled, run, linked or edited. The
  maintainer deletes it after 2.0.
- **Accuracy is the reference**, by two gates ([ADR 008](008-two-gates-truth-and-bits.md)). A golden value is never what Rust printed.
- **Where the two disagree, accuracy wins.** The port repairs it, and [ADR 007](007-port-divergences.md) records it. A model that 1.0.1
  documents as simplified is not a disagreement: it ports as it is (D7).
- **No Rust in the tooling, from day one.** Generators, models, ledgers and probes are Python (standard library, and MPFR through ctypes)
  and C.
- **Functional parity is gated without running Rust**: surface parity (every public item has a counterpart or an ADR 007 row) and the test
  ledger (360 of 360 at M7).
- **Bridges come last** (D6). `scale_bridge`, 1.0.1's own code, is M6, after the primary port. Bridges to other libraries come after 2.0.0, its
  audit and its repairs (plan §12).

The decisions, in short. The full text, and what was not chosen, are in plan §0.2.

| # | Decision |
|---|---|
| D1 | 2.0.0, f64 only, one tier |
| D2 | The golden corpus is generated, never committed; its sha256 digests are committed and gated |
| D3 | The start gate: no M0 before a hisab release that meets plan §5. Met by 3.6.0, checked 2026-12-22 |
| D4 | hisab is a dependency, for complex arithmetic and RK4 ([ADR 011](011-hisab-and-the-complex-record.md)) |
| D5 | Two gates on every numeric function, K = 16; published values check both |
| D6 | `scale_bridge` is M6 and in 2.0.0; bridges to other libraries wait |
| D7 | Repaired: a formula that loses digits its inputs determine, a constant that is not its cited source's, a result outside its documented range, a success that is not finite, or is 0 where the exact value is an ordinary number. Documented simplifications and fixed quadrature rules port as they are |
| D8 | `mimamsa_*`, `Mimamsa*`, `_mimamsa_*`, `MIMAMSA_*` |
| D9 | One bundle, `dist/hisab-mimamsa.cyr`; logging by `-D MIMAMSA_LOGGING` |
| D10 | `MimamsaComplex { re, im: f64 }` at the public surface ([ADR 011](011-hisab-and-the-complex-record.md)) |
| D11 | Hand-written JSON codecs, byte-compatible with 1.x, for all 23 types ([ADR 010](010-json-byte-compatible-with-1x.md)) |
| D12 | `MIMAMSA_ERR_*` codes with a `MimamsaError` record; Display text byte for byte |
| D13 | ganita's correctly rounded tier; `sinh` by falak's method ([ADR 009](009-correct-rounding-and-rust-float-semantics.md)) |
| D14 | Owned arrays with `_init`, `_drop` and `_clone`; a failed growth is a code |
| D15 | `usize` counts are i64; a value outside the Rust type's range is refused; `u8` fields keep their range |
| D16 | sakshi; 1.0.1's 71 spans and 61 events; `HISAB_MIMAMSA_LOG` keeps its name |
| D17 | `_eq`, struct copies and `_clone`; `Debug` is not carried |
| D18 | Nothing on the roadmap folds into 2.0.0 |
| D19 | The spec's facts are recorded at M0, so `rust-old/` can be deleted without breaking a script |
| D20 | The pin is 6.7.24, hisab 3.6.0's own; ADRs move to `docs/adr/` and continue at 006; crates.io keeps 1.0.1; the zugot recipe moves to 1.0.1 now and to the bundle at 2.0.0 |

**ADRs 001 to 004 stay in force** for 2.0.0. In 001, a `Result` becomes a code, and "never a non-finite success" holds as written.

## Consequences

- **Positive**
  - The project verifies itself with Cyrius, Python, MPFR and C. No Rust toolchain is pinned.
  - Values are the accurate ones, with the same bits on every target.
- **Negative**
  - Some results differ from 1.0.1's by more than the last digit, and some constants change. Each is a row in ADR 007 and in the migration
    guide.
  - Correctly rounded functions cost several times glibc's. Measured, not gated.
- **Neutral**
  - Nothing on crates.io depends on 1.0.1, and it stays there for whoever comes.

## Alternatives considered

- **A Rust oracle.** Rejected: it defines correct as what Rust printed, and the port exists to leave Rust.
- **Better physical models in the port** (Kerr, flavour thresholds, w(z)). Rejected (D18): parity with 1.0.1 could no longer prove the port.
- **Two hand-written copies of hisab's functions.** Rejected (D4): they would have to go again when Kerr, spinors and the tensor work arrive.
