# Benchmarks: Rust 1.0.1 against the Cyrius port

The Rust column is hisab-mimamsa 1.0.1's own record: 20 criterion benches, recorded 2026-12-14T07:56:11Z at commit `121213f` and copied as
text from `rust-old/bench-history.csv`. That record's times are in ns whatever its last column says: the column keeps criterion's unit from before the
conversion, µs on two rows. No Rust is built or run for this file ([ADR 006](adr/006-cyrius-port-rust-spec-accuracy-reference.md)).
Each Cyrius twin lands with its module (port plan §7). Speed is measured, never gated; a claim of a speedup carries its numbers here and in the
CHANGELOG.

**The twins** (`tests/*.bcyr`, 2026-12-24, cyrius 6.7.24 on x86_64 Linux, an AMD Ryzen 7 5800H) were taken with nothing else running: 2.0.0 and 2.0.1 in
turn, six runs of each, pinned to one core, the load 0.5 to 1.2. Each figure is the least of 90 windows, of 65,536 calls for the short ones, 2,048 for a
hundred steps and 32 for the propagator by time. The minima of the six runs are within 4 % of each other for 2.0.0 and 1.5 % for 2.0.1. The loop's own
floor, 3 to 4 ns, is in every figure. The Rust column has no record of its machine, so a ratio to it is a guide and not a measurement.

Where the time goes:

- **The call.** 13 of the 20 call no transcendental function: a short formula that Rust inlines stands here behind a call, the checks of its
  arguments and of its result, and a write through a pointer. Since 2.0.1 the checks are inlined into the function, which is most of what it gains.
- **Correct rounding.** Each closed form of a running coupling calls one `ln`, 39 ns of its 72 or 80. The propagator by time calls 8,192 sines, about nine
  tenths of its 0.58 ms.
- **The integrand.** The three distances and times evaluate 201 values of it, each with a root and a division. 2.0.1 also looks for a bounce, and at each
  step whether E² is an infinity: 1 to 5 % more.

Figures are ns per call. The names are criterion's; `n100` is 100 steps, and `n4096` 4,096 points.

| Bench | Rust 1.0.1 | 2.0.0 | 2.0.1 | 2.0.1 / Rust | 2.0.1 / 2.0.0 |
|---|---:|---:|---:|---:|---:|
| `lorentz_factor` | 9.5 | 22.6 | 16.5 | 1.7 | 0.73 |
| `schwarzschild_radius` | 2.3 | 15.3 | 10.0 | 4.3 | 0.65 |
| `hawking_temperature` | 2.4 | 24.9 | 11.2 | 4.7 | 0.45 |
| `light_deflection_weak_field` | 3.7 | 34.4 | 17.2 | 4.6 | 0.50 |
| `kinetic_energy` | 14.7 | 45.0 | 32.5 | 2.2 | 0.72 |
| `four_vector_boost_x` | 18.0 | 65.9 | 40.8 | 2.3 | 0.62 |
| `age_of_universe_z1100_n100` | 363 | 1,768 | 1,851 | 5.1 | 1.05 |
| `comoving_distance_z1_n100` | 369 | 1,830 | 1,863 | 5.0 | 1.02 |
| `luminosity_distance_curved_z1_n100` | 391 | 1,988 | 2,005 | 5.1 | 1.01 |
| `scalar_propagator` | 5.1 | 47.2 | 34.1 | 6.7 | 0.72 |
| `casimir_force_per_area` | 2.6 | 15.8 | 11.8 | 4.5 | 0.75 |
| `running_coupling_qed_analytic` | 10.5 | 86.8 | 72.2 | 6.9 | 0.83 |
| `running_coupling_qcd_analytic` | 12.3 | 96.1 | 80.4 | 6.5 | 0.84 |
| `running_coupling_qcd_rk4_n100` | 4,452 | 7,553 | 7,493 | 1.7 | 0.99 |
| `scalar_propagator_position_space_n4096` | 80,886 | 555,951 | 575,496 | 7.1 | 1.04 |
| `zero_point_energy_sum_n1e6` | 3.5 | 15.5 | 11.0 | 3.1 | 0.71 |
| `holographic_bound` | 2.4 | 28.1 | 12.6 | 5.2 | 0.45 |
| `entropy_ratio` | 7.4 | 38.5 | 26.4 | 3.6 | 0.69 |
| `manifestation_intensity` | 12.0 | 51.3 | 38.4 | 3.2 | 0.75 |
| `BridgeOutput::at_redshift` | 44.7 | 197 | 135 | 3.0 | 0.69 |
