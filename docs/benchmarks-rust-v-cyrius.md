# Benchmarks: Rust 1.0.1 against the Cyrius port

The Rust column is hisab-mimamsa 1.0.1's own record: 20 criterion benches, recorded 2026-12-14T07:56:11Z at commit `121213f` and copied as
text from `rust-old/bench-history.csv`. No Rust is built or run for this file ([ADR 006](adr/006-cyrius-port-rust-spec-accuracy-reference.md)).
Each Cyrius twin lands with its module (port plan §7). Speed is measured, never gated; a claim of a speedup carries its numbers here and in the
CHANGELOG.

**The twins** (`tests/*.bcyr`, 2026-12-23, cyrius 6.7.24 on x86_64 Linux, an AMD Ryzen 7 5800H) were taken with nothing else running: three runs
pinned to one core, the load near 1.2. Each figure is the least of 45 windows, of 65,536 calls for the short ones, 2,048 for a hundred steps and 32
for the propagator by time. The three runs' minima are within 1.6 % of each other. The loop's own floor, 3 to 4 ns, is in every figure. The Rust
column has no record of its machine, so a ratio is a guide and not a measurement.

Where the time goes:

- **The checks.** 13 of the 20 call no transcendental function: a short formula that Rust inlines stands here behind a call, the checks of its
  arguments and of its result, and a write through a pointer.
- **Correct rounding.** Each closed form of a running coupling calls one `ln`, 39 ns of its 90. The propagator by time calls 8,192 sines, about nine
  tenths of its 0.56 ms.
- **The integrand.** The three distances and times evaluate 200 values of it, each with a root and a division.

Figures are ns per call. The names are criterion's; `n100` is 100 steps, and `n4096` 4,096 points.

| Bench | Rust 1.0.1 | Cyrius | Cyrius / Rust |
|---|---:|---:|---:|
| `lorentz_factor` | 9.5 | 22.6 | 2.4 |
| `schwarzschild_radius` | 2.3 | 15.3 | 6.7 |
| `hawking_temperature` | 2.4 | 24.9 | 10.4 |
| `light_deflection_weak_field` | 3.7 | 34.4 | 9.3 |
| `kinetic_energy` | 14.7 | 44.9 | 3.1 |
| `four_vector_boost_x` | 18.0 | 66.5 | 3.7 |
| `age_of_universe_z1100_n100` | 363 | 1,781 | 4.9 |
| `comoving_distance_z1_n100` | 369 | 1,840 | 5.0 |
| `luminosity_distance_curved_z1_n100` | 391 | 1,998 | 5.1 |
| `scalar_propagator` | 5.1 | 47.5 | 9.3 |
| `casimir_force_per_area` | 2.6 | 15.9 | 6.1 |
| `running_coupling_qed_analytic` | 10.5 | 87.5 | 8.3 |
| `running_coupling_qcd_analytic` | 12.3 | 96.1 | 7.8 |
| `running_coupling_qcd_rk4_n100` | 4,452 | 7,588 | 1.7 |
| `scalar_propagator_position_space_n4096` | 80,886 | 557,932 | 6.9 |
| `zero_point_energy_sum_n1e6` | 3.5 | 15.6 | 4.5 |
| `holographic_bound` | 2.4 | 28.3 | 11.8 |
| `entropy_ratio` | 7.4 | 38.6 | 5.2 |
| `manifestation_intensity` | 12.0 | 51.8 | 4.3 |
| `BridgeOutput::at_redshift` | 44.7 | 198 | 4.4 |
