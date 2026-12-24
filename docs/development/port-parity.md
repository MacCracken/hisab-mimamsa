# Port parity: the probes' records

What was measured, how, and what it decided. The plan's probe list is [§6 step 5](hisab-mimamsa-port-plan.md).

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

**Again in M1, through `src/mathx.cyr`'s wrappers** (2026-12-22): 2,929,166 arguments on each target, 0 mismatches. `powi` has 503,156 of them,
for every n from −4 to 42: tara's integer form decides from 3 to 40, and ganita's `pow` near a tie and everywhere else. The other rows are as
above.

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

## P3 — the constants against their sources (2026-12-22)

`scripts/oracle/published.py` fetches 14 files, each at a pinned hash, and reads the numbers out of their text: CODATA 2018 and 2022, the PDG's
2020 and 2026 tables and its 2020 review of α and of the running, IAU 2012 B2 and 2015 B2, Planck 2018 VI, Fixsen, Hogg, Will, Page and
Bordag. The files are not committed; the numbers are, in `published.txt`. `scripts/oracle/constants.py` rounds each definition once from
those numbers and compares it with 1.0.1's. It also accounts for all 286 float literals in 1.0.1's library code.

| 1.0.1 | has | the source's | change | why | source |
|---|---:|---:|---:|---|---|
| `HBAR` | 1.054571817e-34 | 1.0545718176461565e-34 | +6.1e-10 | cut after ten digits; h is exact, so ħ = h/2π is | h/2π, CODATA 2018 (and 2022), exact |
| `HBAR_C_SQ_GEV2_FM2` | 0.038937937217 | 0.038937937217185935 | +4.8e-12 | cut after eleven digits; h, c and e are exact, so (ħc)² is | (ħc/e)² in GeV² fm², CODATA 2018 (and 2022), exact |
| `HBAR_C_SQ_GEV2_MB` | 0.38937937217 | 0.38937937217185936 | +4.8e-12 | the same | (ħc/e)² in GeV² mb, 1 fm² = 10 mb, CODATA 2018 (and 2022), exact |
| `MPC_IN_KM` | 3.085677581e+19 | 3.085677581491367e+19 | +1.6e-10 | cut after ten digits | 10⁶ × 648000/π au, in km, IAU 2015 B2; IAU 2012 B2, exact |
| `H0` | 2.1842852414333306e-18 | 2.184285241085502e-18 | -1.6e-10 | derived from `MPC_IN_KM`, which moves | H₀ over the megaparsec, Planck 2018 VI; IAU 2015 B2 |
| `ALPHA_MZ` | — | 0.007815430786544954 | — | new: `scale_coupling_qed` starts at M_Z with α(0) (R12) | 1/127.952, α̂⁽⁵⁾(M_Z), PDG 2020, chapter 10: MS-bar, five quark flavours |
| `planck2018` omega_r | 9.15e-05 | 9.209605450980756e-05 | +6.5e-03 | no source given; Ω_r h² = 4.18e-5 over 9.15e-5 is h = 0.676, not the 0.674 beside it | photons and 3.046 massless ν at 2.7255 K, Planck 2018 VI, the abstract's values (TT,TE,EE+lowE+lensing); T₀ and N_eff as the paper takes them |

The maintainer accepted all seven on 2026-12-22, and that `ALPHA_S_MZ` and `M_Z_GEV` stay PDG 2020's (port plan §14). The model had them already.

| Unchanged | value | source |
|---|---:|---|
| `C` | 299792458.0 | c, CODATA 2018 (and 2022), exact |
| `C2` | 8.987551787368176e+16 | c², CODATA 2018 (and 2022), exact |
| `G` | 6.6743e-11 | G, CODATA 2018; 2022 has the same value |
| `K_B` | 1.380649e-23 | k, CODATA 2018 (and 2022), exact |
| `ALPHA` | 0.0072973525643 | α, CODATA 2022 |
| `ALPHA_S_MZ` | 0.1179 | α_s(M_Z), PDG 2020 |
| `M_Z_GEV` | 91.1876 | M_Z, PDG 2020 |
| `M_ELECTRON_GEV` | 0.00051099895069 | mₑc² in MeV / 1000, CODATA 2022 |
| `M_MUON_GEV` | 0.1056583755 | m_μc² in MeV / 1000, CODATA 2018; 2022 has the same value |
| `E_CHARGE` | 1.602176634e-19 | e, CODATA 2018 (and 2022), exact |
| `GEV_TO_JOULES` | 1.602176634e-10 | 10⁹ e, CODATA 2018 (and 2022), exact |
| `H0_KM_S_MPC` | 67.4 | H₀, Planck 2018 VI, the abstract |
| `planck2018` omega_m | 0.315 | Ω_m, Planck 2018 VI, the abstract's values (TT,TE,EE+lowE+lensing); T₀ and N_eff as the paper takes them |
| `planck2018` h0 | 67.4 | H₀, Planck 2018 VI, the abstract's values (TT,TE,EE+lowE+lensing); T₀ and N_eff as the paper takes them |
| `planck2018` omega_k | 0.0 | flat, Planck 2018 VI, the abstract's values (TT,TE,EE+lowE+lensing); T₀ and N_eff as the paper takes them |

- **Ω_r**: with 1.0.1's 9.15·10⁻⁵, 1 + z at equality is 3,443. The port's value gives 3,420, and Planck's own table 3,403 ± 26.
- **PDG 2026** has α_s(M_Z) = 0.1180 and M_Z = 91.1879: each within a seventh of its uncertainty from 2020's.
- **Planted faults**: 120 changed numbers, all reported.

## P4 — the conflict sweep (2026-12-22, MPFR 4.2.2)

`scripts/oracle/truth_check.py`: every numeric function of 1.0.1 as an exact definition (`truth/`) and as the port's binary64 formula (`model/`).
The sweep is of the model. It was taken before any Cyrius module existed, and again on 2026-12-23 for M5 and for M6, whose cases of
`fixed_point` and `scale_bridge` now reach z = 10³⁰⁰; and on 2026-12-24 for the audit's repairs. The table has that last run, of 2.0.1.

| Run | Cases | Rows | Result |
|---|---:|---:|---|
| the port's formulas, the record (`--rows 2400`) | 98 | 213,817 | 0 problems; the worst row is 7.93 units, and K = 16 |
| 1.0.1's formulas, where the port's differ (`--old`) | 58 | 20,097 | each of the 58 fails somewhere |
| planted faults (`--self-test`) | — | 1,025 | 0 not reported |
| published numbers (`--published`) | — | 10 | 0 problems |

**K = 16 stands.** 79 of the 98 cases stay within 2 units, 94 within 4. The twelve worst:

| Function | Rows | Worst, units |
|---|---:|---:|
| `scale_bridge.bridge_scale_4` | 2,400 | 7.93 |
| `expansion.angular_diameter_distance` | 301 | 5.39 |
| `friedmann.age_of_universe` | 304 | 4.44 |
| `expansion.lookback_time` | 301 | 4.24 |
| `expansion.comoving_distance` | 303 | 3.34 |
| `expansion.transverse_comoving_distance` | 301 | 3.29 |
| `lorentz.kinetic_energy` | 2,403 | 2.82 |
| `geodesic.spacelike_beside_its_zero` | 2,400 | 2.74 |
| `propagator.cutoff_beside_the_mass` | 2,402 | 2.72 |
| `scale_bridge.scale_coupling_qcd` | 2,403 | 2.71 |
| `holographic.black_hole_information_bits` | 2,400 | 2.61 |
| `fixed_point.manifestation_intensity_slope` | 2,404 | 2.5 |

`bridge_scale_4`'s is the thermal temperament, a difference of two logarithms near 2,400 K. The distances' is the quadrature's node, repeated
from one rounded ratio for 16 steps.

What 1.0.1 has wrong, with values, is [ADR 007](../adr/007-port-divergences.md)'s rows A1 to A22. Seen on the way:

- **Repeating the node 64 times is too many.** The plan's repair for R5 cost 19.7 units; 32 times 10.6, 16 times 5.4, 8 times 2.9. The port takes 16.
- **RK4 at few steps** (P2's warning) is sampled where the method itself is well conditioned.
- **The first record run found 13 rows outside K**, at 400 rows a case none. All were in the subnormal range: a radius below 10⁻³⁰⁰ m beside its
  horizon, whose quotient has no digits left, and an entropy ratio of 0 where the exact one is below the smallest normal number. A separate search
  found the same in a boost at a speed below 10⁻²⁹⁰ m/s. The samples stop at those radii and speeds now, ADR 007 lists both, and the gate counts
  a 0 as right only where the exact result is no normal number.

**Against published numbers:**

| What | This library | Published |
|---|---:|---:|
| the deflection at the Sun's limb | 1.75119″ | 1.7505″ (Will 2014) |
| the radar echo's delay, Earth to Mars | 247.19 µs | 248.37 µs, from his formula |
| the speed at the last stable orbit | 0.5 c | 0.5 c |
| the Casimir pressure at 1 µm | −1.30013 mPa | −1.3001 mPa |
| the age now | 13.7907 Gyr | 13.797 ± 0.023 Gyr (Planck 2018) |
| Ω_Λ | 0.68491 | 0.685 ± 0.0073 |
| 1/α̂(M_Z) | 127.952 | 127.952 ± 0.009 (PDG 2020) |

**The stepped rules, from the exact integral**, which ADR 008 holds only to 1.0.1's claims:

| Rule | Distance | 1.0.1 claims |
|---|---:|---:|
| `age_of_universe`, z = 1100, n = 100 | 1.7·10⁻⁹ | 3·10⁻⁸ |
| `comoving_distance`, z = 1100, n = 100 | 6.6·10⁻⁹ | 10⁻⁷ |
| `lookback_time`, z = 3, n = 100 | 1.0·10⁻¹¹ | — |
| `running_coupling_qcd`, M_Z to 1 TeV, n = 100 | 8.6·10⁻¹³ | — |
| the position-space propagator from e^(−im\|t\|)/2m, t = 1, Λ = 50 and 500, n = 4,096 | 7.6·10⁻⁵, 1.2·10⁻⁶ | converges |

## P5 — 1.x's JSON (2026-12-22, bayan in cyrius 6.7.24)

`scripts/probes/p5_json.py`: **925 documents of the 23 types, 40,026 floats, 0 differ on any of the three targets**, and all 160 damaged ones
are refused. The model's float text is serde_json's on 15,046 recorded values. [ADR 010](../adr/010-json-byte-compatible-with-1x.md) has the rest.

## P6 — the cost of correct rounding (2026-12-23, x86_64 ELF)

`scripts/probes/p6_cost.py` times ganita's functions and counts how often each of the 20 benches calls them. That is a floor for the Cyrius
twin, not a forecast. Taken again in M7 on a quiet host (load 1.1); M0's figures, at a load of 10 to 14, were 10 to 13 % higher.

- **A call**: `exp` 23 ns, `ln` 39, `ln_1p` 56, `log10` 48, `sin` 60, `cos` 61, `sinh` 93.
- **13 of the 20 benches call none.**
- **The position-space propagator is the one where the sines are the cost**: at n = 4,096 its 8,192 take about 0.50 ms of the twin's 0.56, where
  Rust's whole call took 0.081.
- The two analytic couplings call one `ln`, three to four times Rust's 10 to 12 ns. The quadratures' 8 `exp` and one `ln_1p` are 0.6 to 0.9 of
  Rust's whole call.

The twins themselves are in [benchmarks-rust-v-cyrius.md](../benchmarks-rust-v-cyrius.md).
