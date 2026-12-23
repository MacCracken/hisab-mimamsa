# 011 — hisab for complex arithmetic and RK4, behind a typed complex record

**Status**: Accepted (D3, D4, D10). P2 verified hisab's functions on 2026-12-22; its result is at the end.
**Date**: 2026-12-22

## Context

1.0.1 takes two things from hisab 1.4.0: `Complex`, which is in the public signatures of the propagators and amplitudes, and `num::rk4`, which
runs the couplings. Both are wrong in part. The division squares its divisor, so a propagator above about 1.2·10⁷⁷ GeV is 0 with success, and
RK4 adds its running correction again at every step, so more steps make it worse (port plan §3.3, R6 and R14).

hisab is a Cyrius library now. The maintainer made its update a requirement for starting this port. hisab 3.6.0 meets it (plan §5).

## Decision

- **hisab is a dependency**, pinned at tag 3.6.0 in `cyrius.cyml` and by commit in `cyrius.lock`. This library calls `cx_mul_into`, `cx_div_into`,
  `cx_scale_into` and `num_rk4_steps`, and writes no complex arithmetic or integrator of its own.
- **The public type is ours**: `MimamsaComplex { re: f64; im: f64; }`, passed by pointer. hisab's `HComplex` has the same layout but untyped
  words for fields, so no f64 diagnostic would see a mistake. The `_into` forms take our record as it is.
- **RK4's right-hand side is a plain function** `f(ctx, t: f64, y: f64): f64`, internal, with a record for its context. No public function takes a
  callback.
- **hisab's functions are in the model** (ADR 008): Smith's division with hisab's extended-exponent path, and `num_rk4_steps` step by step.
- **A new hisab tag is taken on purpose**, with plan §5's checks repeated and the golden corpus.

3.6.0 passed those checks on 2026-12-22: no warning in a consumer, the same bits on three targets, no allocation, `num_rk4_steps` at 0 ulp from
its model over 28 runs, and its eight suites green on three targets.

## Consequences

- **Positive**
  - R6 and R14 are repaired by the dependency: a propagator at 2·10⁷⁷ GeV is 2.5·10⁻¹⁵⁵, and RK4's error no longer grows with the number of
    steps.
  - Kerr, spinors and tensors, on the roadmap, find hisab already here.
- **Negative**
  - `lib/` grows by 4.4 MB, and a build by about 1.3 s.
  - On aarch64 and PE, cyrius 6.7.24 blanks dead code but leaves it in the file, so a program there is about 1.9 MB larger. On x86_64 ELF it is
    removed.
- **Neutral** — hisab 3.6.0 also has a Gauss–Legendre rule with a context word. It is not used: 1.0.1's Simpson rule and its n are functionality
  (D7).

## Alternatives considered

- **hisab's `HComplex` handle in the public API.** Rejected (D10): see above.
- **Hand-written copies**, as falak and tara carry no hisab. Rejected (D4): they would have to go again when Kerr and spinors arrive.
- **Start on hisab 3.5.0.** Rejected (D3): the port would have been verified twice.

## P2's result (2026-12-22)

`scripts/probes/p2_hisab.py` holds the four functions to their model (`scripts/oracle/model/hisab.py`): 95,132 complex results and 1,410 RK4 runs on
each of three targets, 0 different, with nothing allocated. The extended-exponent path is modelled too, on exact rationals. The
[record](../development/port-parity.md) has the measured accuracy, and what RK4 at two or three steps means for P4. The probe is the first check
to run when a new hisab tag is taken.
