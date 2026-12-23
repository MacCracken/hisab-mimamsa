# Port parity: the probes' records

What was measured, how, and what it decided. The plan's probe list is [§6 step 5](hisab-mimamsa-port-plan.md). The worst truth rows join as
modules land.

## P1 — the language forms (2026-12-22, cyrius 6.7.24, hisab 3.6.0)

**Forms** (`scripts/probes/p1_lang.cyr`): 91 checks on raw bits, 0 failed, with the same output on x86_64 ELF, aarch64 (qemu) and PE (wine). All
three rows marked † in plan §1.2 hold:
- **Arrays in a record**: `f64[4]`, `f64[3]` and `f64[12]` as `PlanetaryField` has them. A struct copy copies them, and an array field is handed
  on as a pointer and a count. A list of pairs is a pointer to records and a count.
- **A closure's place**: RK4's slope is a plain function with a typed record for its context; the quadrature's two weights are a flag.
- **An f64 through a function pointer** keeps its bits, called by the probe and by hisab.

Also checked, for D10, D12, D14 and D15: a typed complex record handed to hisab, with the result over its own operand; an error record that may
be 0; an enum with a `_ =>` arm; `u8`'s range; and a list of records that own lists, where each of the six allocations of a copy was made to
fail in turn, and every one gave a code, kept nothing and left the original whole.

**Literals** (`scripts/probes/p1_literals.py`): the spec's 59 distinct float literals, their negatives and the constants' neighbours, 156 in
all, written without an exponent. 0 differ from MPFR's rounding on any target, 1.34e154's 155 digits included.

**Facts that shape the modules:**
- **`%` on two f64s is the integer remainder of their bits**, with a warning. Rust's `%` is `f64_fmod`, which is exact.
- **The stdlib's f64 helpers return an untyped word.** `f64_fmod(x, y) / 30.0` is an integer division with a warning; the result goes into a
  `: f64` local first.
- **A field's address is not `&r.field`** (an error) and not `p + offsetof(…)` on a `*T`, which steps by records without a word. It is
  `var a = p; a + offsetof(T, field)`.
- **`fl_live_count()` is 0 unless `fl_poison_enable()` was called.** A leak check without it passes whatever happens.
- **Rust's `max_by` keeps the last of equals**: a tie between elements goes to the later one (`dominant_element`, M6).
- R9 is confirmed on IEEE arithmetic alone: up to eight doubles below a sign's boundary get the next sign, and 0 of 400,000 random
  longitudes do.

**Planted faults**: a literal with a zero dropped, and a wrong expectation, are both reported.

## P2 — the math functions (2026-12-22, ganita 1.5.1 in cyrius 6.7.24, falak 2.1.1, MPFR 4.2.2)

`scripts/oracle/cr_verify.py`, the full run: **2,728,179 arguments on each of the three targets, 0 mismatches**, and the same bits on every
target.

| Whose | Function | Arguments a target | Result |
|---|---|---:|---|
| falak | `sinh` | 1,033,657 | correctly rounded, over the whole domain. The fast path declined 151; the accurate path was forced on 133,657, and is within 2^-149 before its rounding (claimed: 2^-144) |
| ganita | `exp` | 186,091 | correctly rounded |
| ganita | `ln` | 201,022 | correctly rounded |
| ganita | `log1p` | 200,622 | correctly rounded |
| ganita | `log10` | 202,752 | correctly rounded |
| ganita | `sin` | 200,622 | correctly rounded |
| ganita | `cos` | 200,622 | correctly rounded |
| ganita | `sincos` | 200,622 | correctly rounded |
| ganita | `pow` | 302,169 | correctly rounded at 1.0.1's three `powi` exponents, 3, 4 and 5 |

- **`sinh` is copied by a script** (`scripts/vendor_crmath.py`): nine functions from falak's tag, at a pinned hash, on ganita's kernels.
- **Planted faults**: 13 in the copy. The suite and the verifier catch nine. The other four cannot be seen in a result: three narrow a proven error
  bound that the fast path's real error stays far below (0 mismatches in 1,033,657 arguments), and one widens it, which only sends more
  arguments to the accurate path. The file's recorded hash catches all 13.
- The self-test (`--tamper`) reports one flipped bit and exits 1.

## P2 — hisab's complex arithmetic and RK4 (2026-12-22, hisab 3.6.0)

`scripts/probes/p2_hisab.py`: **95,132 complex results and 1,410 RK4 runs on each target, 0 differ from the model**
(`scripts/oracle/model/hisab.py`), and nothing is allocated. The complex operands are propagators up to 10^150 GeV, amplitudes, every combination of 13
special values, and random parts at ordinary sizes, over the whole range and at both of its ends. The slopes are 1.0.1's two β-functions and
two exact ones, with 1 to 100,000 steps, forwards, backwards, over neighbouring ends, and over spans below 2^-900 and above DBL_MAX.

- **The extended path has a model now**, which §5 had left open. It is Smith's formula on exact rationals, so it shares no method with hisab's.
- **Every rule of the model is held by some row**: each of its 17 was taken out in turn, and rows moved every time. The first version of the probe
  held 16: its tiny spans gave results of 0 whatever the rule did.
- **Accuracy**, in ulps of the larger part of the exact result: products within 1.33, quotients within 1.89, and the propagators' within 1.13.
- **A NaN's sign is the processor's**: negative on x86, positive on aarch64. No function returns one with success (ADR 001), and the
  comparison counts two NaNs as equal.
- **For P4**: RK4 is within 4 ulp of the same method without rounding on 172 of 176 couplings, and within one on 157. The other four are QCD from
  M_Z to 10^16 GeV in two or three steps, at 11 to 57 ulp. There the method itself gives a coupling that is negative or far off, by cancellation.
  A truth row at so few steps would test the method's conditioning and not the port, so P4 has to choose its step counts with that in
  mind, not raise K.

## P7 — Rust's text of an f64 (2026-12-22, `float_text` and bayan in cyrius 6.7.24)

`scripts/probes/p7_text.py`: **23,909 values in 13 forms on each target, 0 differ** from `golden.py`'s exact arithmetic. The forms are `{}` and
serde_json's by both libraries, `{:e}`, `{:.N}` at N = 0, 2, 4 and 10, and `{:.Ne}` at N = 0, 2, 3 and 4.
- **`lib/float_text.cyr` has no shortest `{:e}`.** `src/numtext.cyr` builds it from `fmt_float_digits_buf`, with ties up (`tie_even` 0), as the
  probe does. Ties to even, which is serde_json's rule, is wrong on 21 of these values, and the self-test (`--tamper`) reports them.
- So M1 takes numbers' text from `float_text` alone, and bayan stays for the JSON tree.
