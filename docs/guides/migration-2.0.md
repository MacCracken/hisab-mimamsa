# Migrating from hisab-mimamsa 1.x (Rust) to 2.0 (Cyrius)

hisab-mimamsa 2.0 is the Cyrius port of the Rust crate 1.0.1. It has everything 1.0.1 has: all 369 items of its public surface, its 360 tests,
its 20 benchmarks and its four examples. [ADR 007](../adr/007-port-divergences.md) lists every deliberate difference, row by row, and the rows are
cited below. The Rust crate stays on crates.io at 1.0.1 and gets no further releases.

## Getting the library

Name the bundle in your `cyrius.cyml`. `cyrius deps` vendors it into `lib/` with hisab, whose complex arithmetic and Runge-Kutta steps it uses,
and the stdlib modules it needs. `cyrius build` puts it before your program, so no `include` is needed. It needs Cyrius 6.7.24 or later.

```toml
[build]
dce = true

[deps]
stdlib = ["alloc", "fmt", "string", "syscalls"]

[deps.hisab-mimamsa]
git = "https://github.com/MacCracken/hisab-mimamsa.git"
tag = "2.0.1"
modules = ["dist/hisab-mimamsa.cyr"]
```

```cyrius
fn main(): i64 {
    alloc_init();
    var planck: MimamsaCosmologicalParameters;
    mimamsa_cosmological_parameters_planck2018(&planck);
    var intensity: f64 = 0.0;
    if (mimamsa_manifestation_intensity(&intensity, &planck, 0.0, 0) != MIMAMSA_ERR_NONE) { return 1; }
    fmt_float(intensity, 4);                  # 0.3151
    println("");
    return 0;
}
```

With the program in `src/main.cyr`, build it by `cyrius build src/main.cyr build/first`.

`dce = true` leaves out of your program what it never calls. On x86_64 the [examples](../examples/) are 75 to 159 KB. **On aarch64 and Windows they
are 2.8 to 2.9 MB**, most of it hisab: Cyrius 6.7.24 does not yet shorten a program for those two targets.

| Cargo feature of 1.0.1 | In 2.0.0 (row 9, 10) |
|---|---|
| `logging` | build with `-D MIMAMSA_LOGGING`, and add `sakshi` to your own stdlib list |
| `cosmology`, `qft`, `unified` | always there: one bundle has everything |
| `std`, `full` | have no meaning in Cyrius |

The four examples are 1.0.1's: [relativity](../examples/relativity.cyr), [cosmology](../examples/cosmology.cyr), [qft](../examples/qft.cyr) and
[unified](../examples/unified.cyr).

## Names (rows 1, 11, 12)

| Rust | Cyrius |
|---|---|
| a module's function, `lorentz::lorentz_factor(…)`, `coupling::running_coupling_qed(…)` | `mimamsa_lorentz_factor(…)`, `mimamsa_running_coupling_qed(…)`: no module's name is in it |
| a type, `FourMomentum` | `MimamsaFourMomentum`, the same fields in the same order |
| `hisab::Complex` | `MimamsaComplex`, with `re` and `im` |
| `FourVector::new(…)`, `p.boost_x(v)` | `mimamsa_four_vector_new(&p, …, err)`, `mimamsa_four_vector_boost_x(&q, &p, v, err)` |
| `CosmologicalParameters::planck2018()`, `default()` | `mimamsa_cosmological_parameters_planck2018(&c)`, `mimamsa_cosmological_parameters_default(&c)` |
| `BlackHoleProperties::from_mass(m)` | `mimamsa_black_hole_properties_from_mass(&hole, m, err)` |
| `FixedPointState::at_redshift(&c, z)`, `BridgeOutput::at_redshift(&c, z)` | `mimamsa_fixed_point_state_at_redshift(&s, &c, z, err)`, `mimamsa_bridge_output_at_redshift(&b, &c, z, err)` |
| an enum's variant, `CosmicPhase::MatterDominated` | `MIMAMSA_COSMIC_PHASE_MATTER_DOMINATED` |
| a constant, `constants::HBAR`, `lorentz::C`, `propagator::DEFAULT_EPSILON` | `MIMAMSA_HBAR`, `MIMAMSA_C`, `MIMAMSA_DEFAULT_EPSILON`, each with one name |
| `==` of a four-vector or a four-momentum | `mimamsa_four_vector_eq`, `mimamsa_four_momentum_eq` |
| `clone()` of a vertex or a diagram | `mimamsa_vertex_clone`, `mimamsa_tree_diagram_clone` |
| `clone()` of anything else | `memcpy`, for a record that owns no memory. A `MimamsaBuf` and a `MimamsaError` own theirs, and a copy would share it: do not copy them |

Names starting with `_mimamsa_` are private to the library.

## Results and errors (rows 2, 3, 14, 17)

A function that can fail returns a code, `MIMAMSA_ERR_NONE` when it succeeded, and puts its result at its first argument. When it fails, that is as
it was. It takes an `err: *MimamsaError`, which may be 0, for the message. The functions that write text append it to their last argument, and
these, and those that copy a vertex or a diagram or add to one, give the code alone:

```cyrius
var why: MimamsaError;
var text: MimamsaBuf;
var gamma: f64 = 0.0;
mimamsa_error_init(&why, 0);
mimamsa_buf_init(&text, 0);
if (mimamsa_lorentz_factor(&gamma, 300000000.0, &why) != MIMAMSA_ERR_NONE) {
    # why.code is the code, MIMAMSA_ERR_SUPERLUMINAL, why.value the speed, and the text is 1.0.1's
    if (mimamsa_error_display(&why, &text) != MIMAMSA_ERR_NONE) { return 1; }
    print(text.ptr, text.len);
    println("");
}
mimamsa_buf_drop(&text);
mimamsa_error_drop(&why);
```

| Rust | Cyrius |
|---|---|
| `InvalidMetric(String)`, `Computation(String)` | `MIMAMSA_ERR_INVALID_METRIC`, `MIMAMSA_ERR_COMPUTATION` |
| `InvalidCosmology(String)` | `MIMAMSA_ERR_INVALID_COSMOLOGY` |
| `Singularity { location, detail }`, `Divergence { context, detail }` | `MIMAMSA_ERR_SINGULARITY`, `MIMAMSA_ERR_DIVERGENCE`: both parts are in the message, with ": " between them |
| `Superluminal { v }`, `NegativeEnergy { rho }` | `MIMAMSA_ERR_SUPERLUMINAL`, `MIMAMSA_ERR_NEGATIVE_ENERGY`, and `why.value` |
| `NonFinite { context, value }` | `MIMAMSA_ERR_NON_FINITE`, and `why.value` |
| `ConvergenceFailed { iterations, .. }` | `MIMAMSA_ERR_CONVERGENCE_FAILED`, and `why.iterations` |
| the process aborts when memory runs out | `MIMAMSA_ERR_OUT_OF_MEMORY` |
| serde's error | `MIMAMSA_ERR_DESERIALIZE` |

No library function aborts, and none computes a NaN or an infinity and returns `MIMAMSA_ERR_NONE`. `mimamsa_four_vector_new_unchecked` and the
copies keep what they are given.

## Arguments and results (rows 4 to 7, 22)

- **The parameters of a universe** go in by pointer, where they were: `hubble_parameter(&params, z)?` becomes
  `mimamsa_hubble_parameter(&h, &planck, z, err)`.
- **A slice**, `&[f64]`, is a pointer and a count. An array whose length its type fixed, as `&[f64; 10]`, is a pointer alone. **Aspects**,
  `&[(f64, f64)]`, are pairs of f64s one after another, an angle and a strength each.
- **A count**, `usize` or `u8` in Rust, is an integer. One outside the Rust type's range is refused.
- **A `bool` result** is 0 or 1. Where the function can fail, as `mimamsa_verify_mandelstam_identity`, it is at the first argument.
- **An enum** is an integer with a fixed `MIMAMSA_*` value, and new ones are only ever added at the end: match with a `_ =>` arm. An integer can hold
  a number that is no variant, and a function that takes an enum refuses one.

```cyrius
var longitudes: f64[10];                      # the Sun to Pluto, in degrees: here all at 5° of Aries
var k = 0;
while (k < 10) {
    longitudes[k] = 5.0;
    k = k + 1;
}
var share: f64[4];                            # fire, earth, air, water
if (mimamsa_element_balance(&share, &longitudes, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(share[0], 1);                       # 1.0
println("");

var aspects: f64[4];                          # a square of strength 1, and a trine of ½
aspects[0] = 90.0;
aspects[1] = 1.0;
aspects[2] = 120.0;
aspects[3] = 0.5;
var pull: f64[2];                             # tension, harmony
if (mimamsa_aspect_tension_harmony(&pull, &aspects, 2, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(pull[0], 3);                        # 0.667
println("");
```

A **vertex** and a **diagram** own lists. `init` a new one, add to it, and `drop` it when done. What you add is copied:

```cyrius
var diagram: MimamsaTreeDiagram;
var vertex: MimamsaVertex;
var line: MimamsaInternalLine;
var amplitude: MimamsaComplex;
mimamsa_tree_diagram_init(&diagram, 0);
mimamsa_vertex_init(&vertex, 0);
vertex.coupling = 0.3;                        # GeV, where three scalars meet: the amplitude is then a pure number
var e = mimamsa_vertex_add_particle(&vertex, MIMAMSA_PARTICLE_TYPE_SCALAR);

# Two such vertices, and a scalar of 1 GeV between them that carries 10 GeV
e = e | mimamsa_tree_diagram_add_vertex(&diagram, &vertex) | mimamsa_tree_diagram_add_vertex(&diagram, &vertex);
line.particle_type = MIMAMSA_PARTICLE_TYPE_SCALAR;
line.mass_gev = 1.0;
var at = &line;                               # untyped, so that adding to it steps bytes and not records
e = e | mimamsa_four_momentum_new(at + offsetof(MimamsaInternalLine, momentum), 10.0, 0.0, 0.0, 0.0, 0);
e = e | mimamsa_tree_diagram_add_internal_line(&diagram, &line);
if (e != MIMAMSA_ERR_NONE) { return 1; }
if (mimamsa_tree_level_amplitude(&amplitude, &diagram, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(amplitude.im, 6);                   # 0.000909
println("");
mimamsa_vertex_drop(&vertex);
mimamsa_tree_diagram_drop(&diagram);
```

## Text and JSON (rows 13, 16, 18, 19)

A `String` is a `MimamsaBuf`, whose `ptr` and `len` you may read. It and `MimamsaError` own memory: free each with its `_drop`. Every type that had
serde has `_to_json` and `_from_json`. They write 1.0.1's bytes and read its documents. Three things differ:

- A float reads back to the bit. 1.0.1 could read its own a unit in the last place off.
- A document nested past 128 levels, or with half of a surrogate pair or a byte that is not UTF-8 in a string, is refused even in a field that
  hisab-mimamsa does not have. The text of a refusal is the port's own.
- `Debug` text is gone. JSON is the text form of every type.

```cyrius
var planck: MimamsaCosmologicalParameters;
var back: MimamsaCosmologicalParameters;
var text: MimamsaBuf;
mimamsa_buf_init(&text, 0);
mimamsa_cosmological_parameters_planck2018(&planck);
if (mimamsa_cosmological_parameters_to_json(&planck, &text) != MIMAMSA_ERR_NONE) { return 1; }
if (mimamsa_cosmological_parameters_from_json(&back, text.ptr, text.len, 0) != MIMAMSA_ERR_NONE) { return 1; }
mimamsa_buf_drop(&text);
```

Parameters that 1.0.1 wrote read back as 1.0.1's, not as the new preset's.

## Logging (rows 10, 20, 21, 23)

`logging::init` is `mimamsa_log_init`, and `init_with_level` is `mimamsa_log_init_with_level`. Both return the level that the first call set. They read
`HISAB_MIMAMSA_LOG` as before: a level (`debug`), or `hisab_mimamsa=debug`. A directive for one module is refused with a warning. The spans are
1.0.1's, by the same names and at the same levels, and go through the stdlib's sakshi. A span has no arguments, which 1.0.1's had. A program built
with them calls hisab-mimamsa from one thread at a time.

The log goes to standard error, and 1.0.1's went to standard output: `sakshi_set_output_fd(1)` puts it there. Each span writes a line when it opens
and another when it closes, which 1.0.1's did not. An event too long for one of sakshi's lines, as the one that shows a black hole's properties, is
two of them.

A program that has set up sakshi itself gets the spans at its level, but the events only after `mimamsa_log_init` or `mimamsa_log_init_with_level`,
which sets the level of the whole process: call it first, and then `sakshi_set_level` with your own. 1.0.1's events went to any subscriber, and its
init did not replace one.

## What comes out different

**Past the last digits, every difference is a correction**, and the ADR has both values of each. If you pinned a number of 1.0.1's, look for its
cause here. 2.0.0's results are the same to the bit on every target, since every transcendental function is correctly rounded (row 8).

### The coupling α (row A12)

`mimamsa_scale_coupling_qed` starts at the Z boson's mass from the value measured there, 1/127.952, which has a name now, `MIMAMSA_ALPHA_MZ`. 1.0.1
started there from `ALPHA`, the value at zero energy, and was 6.6 % low there. If you call `running_coupling_qed` or its closed form
yourself from `M_Z_GEV`, as 1.0.1's example did, start from `MIMAMSA_ALPHA_MZ` too.

Both versions run with the electron's loop alone, so α falls too slowly below the Z's mass. At the electron's, 2.0 is 5.0 % above the measured value,
where 1.0.1 was 1.8 % below it, and under 2.3 GeV 1.0.1 was the nearer. For α at low energy take `MIMAMSA_ALPHA`.

### The constants and the preset (rows A11, A13)

They come from their published sources now.

| | 1.0.1 | 2.0.0 |
|---|---|---|
| `HBAR` | 1.054571817e-34 | 1.0545718176461565e-34 J·s |
| `MPC_IN_KM` | 3.085677581e19 | 3.085677581491367e19 km |
| `H0` | 2.1842852414333306e-18 | 2.184285241085502e-18 s⁻¹ |
| `HBAR_C_SQ_GEV2_FM2` | 0.038937937217 | 0.038937937217185935 |
| `HBAR_C_SQ_GEV2_MB` | 0.38937937217 | 0.38937937217185936 |

`planck2018()` has an Ω_r of 9.209605450980756e-5, the photons at 2.7255 K and 3.046 massless neutrinos, where 1.0.1 had 9.15e-5 without a source.
Its Ω_Λ closes the universe, and moves with it. The other parameters are the same.

What that makes of a result:

| | with `planck2018()` | with 1.0.1's parameters |
|---|---:|---:|
| `hawking_temperature` | +6.1e-10 | +6.1e-10 |
| `bekenstein_hawking_entropy` | −6.1e-10 | −6.1e-10 |
| `evaporation_time` | −6.1e-10 | −6.1e-10 |
| `cosmological_horizon_entropy` at H₀ | −2.9e-10 | −2.9e-10 |
| `casimir_force_per_area` at 1 µm | +6.1e-10 | +6.1e-10 |
| `age_of_universe` from z = 1100 | −2.5e-6 | +1.6e-10 |
| `comoving_distance` to z = 1 | −6.2e-7 | +1.6e-10 |
| `luminosity_distance` to z = 1100 | −3.0e-5 | +1.6e-10 |
| `hubble_parameter` at z = 1100 | +7.9e-4 | −1.6e-10 |
| `entropy_ratio` at z = 1100 | −1.6e-3 | 0 |
| `manifestation_intensity` today | +1.9e-6 | +2.2e-16 |
| `manifestation_intensity` at z = 10 | +3.5e-8 | 0 |
| `convergence_rate` today | +1.7e-6 | 0 |
| `scale_coupling_qed` at 1 TeV | +7.1e-2 | +7.1e-2 |
| `scale_coupling_qcd` at 1 TeV, 6 flavours | 0 | 0 |

These are relative changes, 2.0.0's value over 1.0.1's less 1, by `scripts/probes/m7_moved.py`. To compare with 1.0.1, or with a program that keeps
its numbers, use its universe:

```cyrius
# 1.0.1's planck2018()
var c: MimamsaCosmologicalParameters;
c.h0 = 67.4;
c.omega_m = 0.315;
c.omega_r = 0.0000915;
c.omega_lambda = 1.0 - 0.315 - 0.0000915;
c.omega_k = 0.0;
if (mimamsa_cosmological_parameters_is_flat(&c) == 0) { return 1; }
```

### Formulas (rows A1 to A10, A14 to A17, A19, A21, A22)

They lost digits, or went wrong near the ends of a double's range:

- **The end of the universe** (rows A1 to A3): as z → −1 the intensity and its rate of change go on falling, where 1.0.1 has 0 for both. At
  z = −0.999999 they are 4.599e-19 and 1.380e-12. The unity parameter is the entropy ratio itself, which matters at high z: at 10⁵ it is 7.19e-17, for
  1.11e-16.
- **Distances, times and the propagator by time** (row A5) keep their digits with many steps. The rules and their step counts are 1.0.1's.
- **The propagator by time with a cutoff far above the mass** (row A4) keeps its imaginary part. At t = 0 1.0.1's was off by 2e-5 with a cutoff of
  1e12 masses, and 0 with one of 1e17.
- **The running couplings by Runge-Kutta** (row A14) no longer get worse with more steps: α_s at 1 TeV by 10,000 steps was off by 8e-12.
- **A longitude at the edge of a sign or a house**, and an aspect at the edge of its orb (row A6), are decided exactly. A tiny negative longitude is
  in Pisces, where 1.0.1 had Aries.
- **Two speeds near c** never add up to more than c (row A8).
- **`interval_type`** does not depend on the vector's units (row A10).
- **`cosmic_phase`** is right past z of 5.6e102 in a universe without matter (row A15).
- **Beside a limit** every digit is there since 2.0.1: γ and what is made from it, the Doppler factor, the sum of opposite speeds and a boost of light
  beside c (row A16), the effective potential beside the horizon (row A17), and a scale factor's redshift beside a = 1 (row A22). γ at c − 1 m/s is
  12243.2115578, for 12243.2114961.
- **The distances past z of 1.3e154** in a universe of curvature (row A19), and **the running couplings to a μ close to μ₀** (row A21), keep their
  digits. Since 2.0.1.
- **30 functions at the ends of the range** (row A7, with a table of them), and the propagators far off their shell (row A9): 1.0.1 gave 0, lost
  digits or refused where the result is an ordinary number.

### What is refused now (rows 6, 7, A10, A18, A20)

- `mimamsa_tree_diagram_check_momentum_conservation` and `mimamsa_verify_mandelstam_identity`, where the sizes add up to more than the largest double:
  `MIMAMSA_ERR_COMPUTATION`. 1.0.1's tolerance was infinite there.
- A time or a distance across a stretch of redshifts where H² < 0, which a closed universe that has bounced never had: `MIMAMSA_ERR_INVALID_COSMOLOGY`
  for every number of steps. 1.0.1 gave a number where no node fell in the stretch, and `Computation` where one did.
- An integer that is no variant of its enum, and a count that Rust's type cannot hold: `MIMAMSA_ERR_COMPUTATION`.
- `mimamsa_running_coupling_qed` and `mimamsa_running_coupling_qcd` by so few steps that the coupling comes to 0 or below: `MIMAMSA_ERR_COMPUTATION`.
  1.0.1 returned it. Since 2.0.1.

## Speed

Correct rounding costs time, and so does a call that Rust inlines. The [benchmarks](../benchmarks-rust-v-cyrius.md) set all 20 beside 1.0.1's: they take
1.7 to 7 times as long. The short formulas are 10 to 80 ns each, a distance by 100 steps 1.9 µs, and the propagator by time at 4,096 points 0.58 ms.
