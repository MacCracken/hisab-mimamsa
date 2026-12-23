# 008 — Two gates: the truth and the bits

**Status**: Accepted (D5, D7). P4 confirmed K = 16 over the whole library (2026-12-22).
**Date**: 2026-12-22

## Context

tara's port holds each function to a binary64 model of its formula. That proves the port and says nothing about the formula. Here the formulas
are what fails: measured on 2026-12-20 (port plan §3.3), 1.0.1's `manifestation_intensity` gives 0 near z = −1 where the exact value is not 0,
and its unity parameter loses all its digits far from today. Both would pass tara's gate. falak's two-gate oracle (its ADR 008) catches them.

## Decision

Every numeric function passes two gates.

1. **Truth**, on the model. The exact mathematics that the function's documentation states, on the same binary64 inputs, in 256-bit MPFR. It is
   written from definitions and cited sources, never from Rust's formula. The model's error must be at most

   `K · (1 ulp of the exact result + the input spread)`, with **K = 16**

   where the input spread is how far the exact result moves when an input moves by half an ulp. An ill-conditioned question is then not
   blamed on the formula, and an unstable formula is not excused by it.
2. **Bits**, on the port. The model is the binary64 formula the port uses, every `+ − × ÷ √` IEEE-rounded and every transcendental correctly
   rounded ([ADR 009](009-correct-rounding-and-rust-float-semantics.md)). The port equals it at 0 ulp on x86_64 ELF, x86_64 PE and aarch64.

- **K is falak's, and P4 has confirmed it** from the measured distribution (below). It is never raised for one function.
- **Out of binary64's normal range**, a refusal or a 0 is right where the exact result is no normal number, and wrong where it is one. A success
  where there is no exact result is wrong.
- **A constant's own rounding counts against the model**, except where a function starts from the constant as from an argument
  (`scale_coupling_*`): beside the Landau pole its half ulp is the question's conditioning, not the formula's.
- **A row outside the bound is a conflict, and accuracy wins**: the model's formula changes, then the port's, and
  [ADR 007](007-port-divergences.md) gets a row. Otherwise the formula is 1.0.1's, in 1.0.1's operation order.
- **Stepped rules** (Simpson in ln(1+z), the midpoint rule of the position-space propagator, RK4) keep 1.0.1's method and its step count,
  which is a public argument. They pass the bits gate at every step. Their distance from the exact integral is measured, and held only to
  what 1.0.1's documentation claims (D7).
- **hisab's functions are in the model too** ([ADR 011](011-hisab-and-the-complex-record.md)): its correctness is part of ours.
- **Published values are the check on both** (plan §3.4). They are never a golden value's source.

Who wins, in order: a published definition or constant that 1.0.1 cites; the exact mathematics of what the function says it returns; then Rust
1.0.1, for everything else.

## P4's result

`truth_check.py` on 2026-12-22, over all of 1.0.1's numeric functions: 95 cases and 206,507 rows, 0 outside the bound. The worst row is at 7.93
units, 80 cases stay within 2, and 92 within 4. **K = 16 stands.** On the 51 cases where the port's formula is not 1.0.1's, 1.0.1's fails each.
322 planted faults are all reported. The worst rows are published in [port-parity](../development/port-parity.md).

## Consequences

- **Positive** — the port is right as well as reproducible, and the claim is checked rather than argued.
- **Negative** — every function is written three times: truth, model, port. The worst rows have to be published whether they pass or not, or a
  loose K could hide a weak formula.

## Alternatives considered

- **The bits gate alone**, as tara. Rejected: it would pass a manifestation intensity of 0 where the exact value is not 0.
- **Converged quadrature**, as brahmanda (its ADR 007). Rejected (D7): there the number of panels was private. Here n is the caller's, and
  1.0.1 documents the accuracy it buys.
- **A fixed ulp bound.** Rejected: subtracting nearly equal inputs loses digits that no formula can recover.
