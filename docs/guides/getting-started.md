# Getting started with hisab-mimamsa

## Use it

Add the bundle to your `cyrius.cyml` and call it. The [migration guide](migration-2.0.md#getting-the-library) has the manifest and a first
program, and says what each part of the Rust crate became.

```cyrius
var x: f64 = 0.0;
if (mimamsa_lorentz_factor(&x, 0.994 * MIMAMSA_C, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(x, 2);                              # 9.14
println(" times slower: the clock of a muon near c");

if (mimamsa_schwarzschild_radius(&x, 1989000000000000000000000000000.0, 0) != MIMAMSA_ERR_NONE) { return 1; }
fmt_float(x / 1000.0, 3);                     # 2.954
println(" km: the horizon of a black hole of one solar mass");
```

Every function of cosmology takes the parameters of a universe. There is a preset, Planck's of 2018, and a record of your own is five numbers:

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

Two couplings, from the values measured at the Z boson's mass to 1 TeV:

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

**Units.** Relativity, cosmology and the Casimir functions are in SI: metres, seconds, kilograms, kelvins and joules, with H₀ alone in km/s/Mpc.
Quantum fields are in natural units, GeV ([ADR 002](../adr/002-natural-units-in-qft.md)). Angles in the scale bridge are in degrees. A parameter's
name or its function's comment in `src/` says which.

**Steps.** A function with an `n` integrates by that many steps, and the error is yours to choose. 100 steps of a distance or an age are accurate to
about 10⁻⁷ up to z = 1100.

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
