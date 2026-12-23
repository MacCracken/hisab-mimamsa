# 009 — Correct rounding, and Rust's float semantics

**Status**: Accepted (D13). P2 verified the functions on 2026-12-22; its result is at the end.
**Date**: 2026-12-22

## Context

1.0.1 calls the platform's libm, some of whose functions misround a small fraction of arguments, and compiler-builtins' `powi`, which rounds at
every multiply. Cyrius's builtin `exp`, `ln`, `sin` and `cos` are within 1 ulp but not correctly rounded, and their bits differ between x86_64 and
aarch64. The bits gate needs one answer for every function and argument.

## Decision

- **Every transcendental is correctly rounded in binary64**, through thin private wrappers (`_mimamsa_exp`, `_mimamsa_ln`, …), so a later swap
  is one file:
  - ganita's `_cr` tier for `exp`, `ln`, `log1p`, `log10`, `sin` and `cos`;
  - **`sinh`**, at one call site (the distance in an open universe), by the method of falak's `crmath_ext.cyr`. Neither ganita 1.5.1 nor hisab
    3.6.0 has a correctly rounded one, and falak has asked ganita for it (plan §10, L4). The copy is marked `UPSTREAM(L4)` and goes when ganita
    has its own.
- `sqrt` is the hardware's, already correctly rounded.
- **`powi(x, n)` is xⁿ, rounded once**: `x * x` at n = 2, and tara's integer form above it.
- **Rust's float rules hold**: `max` and `min` ignore a NaN on either side, `total_cmp` orders every bit pattern, and `rem_euclid` and `clamp`
  behave as Rust's. The stdlib's helpers do the same, behind typed wrappers.
- **Operation order is the spec's**, except where ADR 008's truth gate changes a formula.

## Consequences

- **Positive** — the same bits on the three targets, gated at 0 ulp.
- **Negative** — this library holds a copy of one function until ganita has it. `exp` and `ln` cost several times libm's; P6 measures it.
- **Neutral** — values differ from 1.0.1's in the last place on some rows (ADR 007 row 8).

## Alternatives considered

- **The plain builtins.** Rejected: the bits differ between x86_64 and aarch64.
- **Wait for ganita's `sinh`.** Rejected: upstream requests do not block the port. hisab was the one exception, by the maintainer's word (D3).

## P2's result (2026-12-22)

On 2,728,179 arguments on each of x86_64 ELF, aarch64 and PE, ganita's functions and `sinh` gave MPFR's value every time. The
[record](../development/port-parity.md) has the table. `sinh` is copied from falak 2.1.1 by `scripts/vendor_crmath.py` into
`src/crmath_ext.cyr`, and stands on ganita's private kernels.
