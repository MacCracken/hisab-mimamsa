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
| 15 | `running_coupling_*`'s "RK4 failed" message and its event, for an error from hisab | not carried: 1.0.1's own guards refuse every input that hisab would, before the call, so neither can be reached in either language (plan §5) | the guards' tests |
| 16 | a float read from JSON can be off in the last place when serde_json is built without `float_roundtrip`, its default (measured by tara, its ADR 002 row 15) | correctly rounded, so every value written reads back to the bit | tests |

### Accuracy

Values the port repairs (D7). The candidates are R1–R14 in the [port plan](../development/hisab-mimamsa-port-plan.md) §3.3. **A row is added
here when probe P3 or P4 confirms its candidate**, with 1.0.1's value or formula, the accurate one and the measured difference. None is
confirmed yet.

## Consequences

- **Positive** — a consumer reads one table to migrate.
- **Negative** — the register has to be kept current in every part; the surface gate enforces the API half of it.

## Alternatives considered

- **Record differences in the CHANGELOG only.** Rejected: a gate cannot read prose.
