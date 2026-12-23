# Benchmarks: Rust 1.0.1 against the Cyrius port

The Rust column is hisab-mimamsa 1.0.1's own record: 20 criterion benches, recorded 2026-12-14T07:56:11Z at commit `121213f` and copied as
text from `rust-old/bench-history.csv`. No Rust is built or run for this file ([ADR 006](adr/006-cyrius-port-rust-spec-accuracy-reference.md)).
Each Cyrius twin lands with its module (port plan §7). Speed is measured, never gated; a claim of a speedup carries its numbers here and in the
CHANGELOG.

**Method for the twins**: the minimum of three runs on one pinned core, with nothing else running, read against a floor (the same loop with no
call).

**The four of M2 part 1** (`tests/relativity.bcyr`, 2026-12-23, cyrius 6.7.24) did not have the machine to themselves: other work kept the
load near 74 on 16 cores. Each figure is the least of 45 windows of 65,536 calls, over three runs pinned to one core, and has the loop's floor of
9 ns in it. They are to be taken again on a quiet machine.

Figures are ns per call. "—" is a twin not yet landed. The names are criterion's; `n100` is 100 steps, and `n4096` 4,096 points.

| Bench | Rust 1.0.1 | Cyrius |
|---|---:|---:|
| `lorentz_factor` | 9.5 | 44 |
| `schwarzschild_radius` | 2.3 | 35 |
| `hawking_temperature` | 2.4 | — |
| `light_deflection_weak_field` | 3.7 | — |
| `kinetic_energy` | 14.7 | 88 |
| `four_vector_boost_x` | 18.0 | 144 |
| `age_of_universe_z1100_n100` | 363 | — |
| `comoving_distance_z1_n100` | 369 | — |
| `luminosity_distance_curved_z1_n100` | 391 | — |
| `scalar_propagator` | 5.1 | — |
| `casimir_force_per_area` | 2.6 | — |
| `running_coupling_qed_analytic` | 10.5 | — |
| `running_coupling_qcd_analytic` | 12.3 | — |
| `running_coupling_qcd_rk4_n100` | 4,452 | — |
| `scalar_propagator_position_space_n4096` | 80,886 | — |
| `zero_point_energy_sum_n1e6` | 3.5 | — |
| `holographic_bound` | 2.4 | — |
| `entropy_ratio` | 7.4 | — |
| `manifestation_intensity` | 12.0 | — |
| `BridgeOutput::at_redshift` | 44.7 | — |
