# Benchmarks: Rust 1.0.1 against the Cyrius port

The Rust column is hisab-mimamsa 1.0.1's own record: 20 criterion benches, recorded 2026-12-14T07:56:11Z at commit `121213f` and copied as
text from `rust-old/bench-history.csv`. No Rust is built or run for this file ([ADR 006](adr/006-cyrius-port-rust-spec-accuracy-reference.md)).
Each Cyrius twin lands with its module (port plan §7). Speed is measured, never gated; a claim of a speedup carries its numbers here and in the
CHANGELOG.

**Method for the twins**: the minimum of three runs on one pinned core, with nothing else running, read against a floor (the same loop with no
call).

**The six of M2** (`tests/relativity.bcyr`, 2026-12-23, cyrius 6.7.24) did not have the machine to themselves: other work kept the
load near 88 on 16 cores. Each figure is the least of 45 windows of 65,536 calls, over three runs pinned to one core, and has the loop's floor of
9 ns in it. They are to be taken again on a quiet machine.

**The three of M3** (`tests/cosmology.bcyr`, 2026-12-23) were taken the same way at a load near 21: the least of 45 windows of 2,048 calls. Their
floor, 8 ns, is lost in them. Most of the time is the loop's: 200 values of the integrand, each with a root and a division.

**Four of M4's seven** (`tests/quantum_field.bcyr`, 2026-12-23) were taken the same way at a load near 27: the least of 45 windows, of 65,536
calls each, or of 32 for the propagator by time. The loop's floor of 8 ns is in them. That propagator calls 8,192 sines, which take nine tenths
of its time.

**The other three of M4** (the same file and day) were taken at a load near 52: the least of 45 windows, of 65,536 calls each, or of 2,048 for the
100 steps. The floor was 10 ns. Each closed form calls one correctly rounded `ln`, which takes half of its time.

**The three of M5** (`tests/unified.bcyr`, 2026-12-23) were taken at a load near 11: the least of 45 windows of 65,536 calls. The floor was 3 ns, so
the host was faster than for the others, and these are not to be compared with them. Each is a short formula behind the checks of its arguments.

**M6's one** (the same file and day) is the least of 15 windows of 65,536 calls, from the one run whose floor was 3 ns, as M5's was; that run gave
M5's three again to within 3 ns. With other work on the machine the floor was 7 ns, and the same twin took 421. It is four functions, each
behind the checks of its arguments: the intensity twice, as in 1.0.1, the ratio and the slope.

Figures are ns per call. The names are criterion's; `n100` is 100 steps, and `n4096` 4,096 points.

| Bench | Rust 1.0.1 | Cyrius |
|---|---:|---:|
| `lorentz_factor` | 9.5 | 44 |
| `schwarzschild_radius` | 2.3 | 37 |
| `hawking_temperature` | 2.4 | 60 |
| `light_deflection_weak_field` | 3.7 | 81 |
| `kinetic_energy` | 14.7 | 87 |
| `four_vector_boost_x` | 18.0 | 153 |
| `age_of_universe_z1100_n100` | 363 | 4,115 |
| `comoving_distance_z1_n100` | 369 | 4,258 |
| `luminosity_distance_curved_z1_n100` | 391 | 4,619 |
| `scalar_propagator` | 5.1 | 105 |
| `casimir_force_per_area` | 2.6 | 40 |
| `running_coupling_qed_analytic` | 10.5 | 154 |
| `running_coupling_qcd_analytic` | 12.3 | 169 |
| `running_coupling_qcd_rk4_n100` | 4,452 | 10,932 |
| `scalar_propagator_position_space_n4096` | 80,886 | 979,690 |
| `zero_point_energy_sum_n1e6` | 3.5 | 36 |
| `holographic_bound` | 2.4 | 30 |
| `entropy_ratio` | 7.4 | 42 |
| `manifestation_intensity` | 12.0 | 55 |
| `BridgeOutput::at_redshift` | 44.7 | 199 |
