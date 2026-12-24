# Getting started with hisab-mimamsa

## Use it

Add the bundle to your `cyrius.cyml` and call it. The [migration guide](migration-2.0.md#getting-the-library) has the manifest and a first
program, and says what each part of the Rust crate became. How to get the
[message of a refusal](migration-2.0.md#results-and-errors-rows-2-3-14-17), [JSON](migration-2.0.md#text-and-json-rows-13-16-18-19) and the
[log](migration-2.0.md#logging-rows-10-20-21-23) is there too.

```cyrius
var x: f64 = 0.0;
if (mimamsa_lorentz_factor(&x, 0.994 * MIMAMSA_C, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(x, 2);                              # 9.14
println(" times slower: the clock of a muon near c");

if (mimamsa_schwarzschild_radius(&x, 1989000000000000000000000000000.0, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(x / 1000.0, 3);                     # 2.954
println(" km: the horizon of a black hole of one solar mass");
```

A function of cosmology whose result depends on the universe takes its parameters. There is a preset, Planck's of 2018, and a record of your own is
five numbers:

```cyrius
var planck: MimamsaCosmologicalParameters;
mimamsa_cosmological_parameters_planck2018(&planck);

var t: f64 = 0.0;
if (mimamsa_age_of_universe(&t, &planck, 1100.0, 1000, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(t / (365.25 * 86400.0 * 1000000000.0), 2);     # 13.79
println(" Gyr since z = 1100, by 1,000 steps");

# H₀ (km/s/Mpc), Ω_m, Ω_r, Ω_Λ, Ω_k: an open universe with no dark energy
var open: MimamsaCosmologicalParameters;
open.h0 = 70.0;
open.omega_m = 0.3;
open.omega_r = 0.0;
open.omega_lambda = 0.0;
open.omega_k = 0.7;
var d: f64 = 0.0;
if (mimamsa_luminosity_distance(&d, &open, 1.0, 1000, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(d / (1000.0 * MIMAMSA_MPC_IN_KM), 0);          # 5872.0
println(" Mpc to z = 1");
```

A lens takes the distance from the lens to the source as the difference of the other two, which angular diameter distances do not allow. For a
lens at a redshift in a flat universe, give it both comoving distances over 1 + z of the lens:

```cyrius
var planck: MimamsaCosmologicalParameters;
mimamsa_cosmological_parameters_planck2018(&planck);
var lens: f64 = 0.0;
var source: f64 = 0.0;
if (mimamsa_comoving_distance(&lens, &planck, 0.5, 1000, 0) != MIMAMSA_ERR_NONE) { return 1; }
if (mimamsa_comoving_distance(&source, &planck, 2.0, 1000, 0) != MIMAMSA_ERR_NONE) { return 1; }
var density: f64 = 0.0;
if (mimamsa_critical_surface_density(&density, lens / 1.5, source / 1.5, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(density, 2);                        # 4.22
println(" kg/m² bends a source at z = 2 into several images, at z = 0.5");
```

Two couplings, from the values measured at the Z boson's mass to 1 TeV, at one loop: α with the electron's loop alone, and α_s with the number of
flavours you give.

```cyrius
var a: f64 = 0.0;
if (mimamsa_scale_coupling_qed(&a, 1000.0, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(a, 6);                              # 0.007847
println("");
if (mimamsa_scale_coupling_qcd(&a, 1000.0, 6, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(a, 4);                              # 0.0897
println("");
```

The four [examples](../examples/) run as they are from the root of this repository. Each prints its `.expected`, which comes from the accurate model,
and the gates compare the two on three targets:

```sh
cyrius build docs/examples/cosmology.cyr build/cosmology && ./build/cosmology
```

**Units.** Relativity, cosmology, the entropies, and of the vacuum the zero-point energies and the Casimir functions are in SI: metres, seconds,
kilograms, kelvins and joules. The `h0` of a universe alone is in km/s/Mpc, as `MIMAMSA_H0_KM_S_MPC` is: `MIMAMSA_H0`, and every H that a function
takes or gives, is in s⁻¹. The rest of quantum fields is in natural units, GeV
([ADR 002](../adr/002-natural-units-in-qft.md)). Angles in the scale bridge are in degrees. A parameter's name or its function's comment in `src/`
says which.

**Steps.** A function with an `n` integrates by that many steps, and the error is yours to choose. 100 steps of a distance or an age are accurate to
about 10⁻⁷ up to z = 1100 in Planck's universe and those like it. A closed one that all but stopped on the way takes more: with Ω_m = 0.3 and
Ω_Λ = 1.71, 100 steps are off by almost 10⁻³ in the age and the comoving distance and by 6·10⁻³ in the other three, and 400 by 4·10⁻¹⁰ at most.
Double `n` until the result holds. A coupling run by steps needs ten times |β(α)/α · ln(μ/μ₀)| of them for 2·10⁻⁶, with the larger of the two ends for
α: with 5 flavours, α_s from the Z boson's mass takes 47 to 10¹⁶ GeV, and 19 down to 1 GeV. Its closed form needs none. A count is an integer:
`1000.0` for `1000` is 4.7·10¹⁸ steps, and Cyrius does not warn.

## Work on it

```sh
cyrius deps                                     # resolve dependencies (vendors lib/, hisab included)
python3 -I -B scripts/oracle/gen.py --write .   # write the golden corpus that the tests replay
cyrius test                                     # run tests/*.tcyr
cyrius distlib                                  # write the bundle
bash scripts/gates.sh                           # every gate, on three targets: what CI runs
```

- `src/<module>.cyr`: the library's modules, in dependency order in `cyrius.cyml` `[lib]`. No `src/` file includes another. `src/main.cyr` is a
  binary that links none of them.
- `tests/`: suites (`.tcyr`), benchmarks (`.bcyr`) and fuzz harnesses (`.fcyr`).
- `scripts/oracle/`: the reference, in Python and MPFR.
- `rust-old/`: the Rust crate 1.0.1, which says what the port had to carry. It is not the reference: correct values come from the two accuracy
  gates ([ADR 008](../adr/008-two-gates-truth-and-bits.md)).

To add a module:

1. Write its truth from definitions and cited sources, and its Python model, before any Cyrius.
2. Run the truth gate on the model. A formula that loses digits is changed there, with a row in [ADR 007](../adr/007-port-divergences.md) where 1.0.1
   had it.
3. Write `src/<module>.cyr` from the model and append it to `[lib]`.
4. Add its tests and benches; its functions to the table in `scripts/oracle/emit/physics.py`, with the edges of their branches, which gives the
   golden rows; and its types' JSON round trips to `tests/json_types.cyr`.
5. Run the cleanliness check in [CONTRIBUTING.md](../../CONTRIBUTING.md), then update `state.md` and the CHANGELOG.
