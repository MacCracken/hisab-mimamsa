# Roadmap

> Open work only, by release window. What shipped is in the [CHANGELOG](../../CHANGELOG.md), and how each part was checked in
> [`state.md`](state.md). A finished item leaves this file.

| Window | Theme | Stands on |
|---|---|---|
| [2.1.x](#21x--bridges) | Bridges to tara, brahmanda, jyotish and bhava | — |
| [2.2.x](#22x--distances-ages-and-dark-energy) | Distances, ages and dark energy | — |
| [2.3.x](#23x--amplitudes-and-propagators) | Amplitudes and propagators | J₁ and Y₁, for one item of three |
| [2.4.x](#24x--running-couplings) | Running couplings | — |
| [2.5.x](#25x--richer-scales) | Richer Scales 4 and 7 | 2.1: the bridge to tara |
| [2.6.x](#26x--charged-and-rotating-black-holes) | Charged and rotating black holes | — |
| [2.7.x](#27x--spinors) | Spinors | 2.3: the amplitude's factors |
| [2.8.x](#28x--loops) | Loop corrections | 2.3; 2.4: the β-functions; 2.7: traces; a Gamma function |
| [2.x.x](#2xx--not-yet-scheduled) | Not yet scheduled | other libraries |

2.1.x comes first ([port plan](hisab-mimamsa-port-plan.md) §12). 2.2, 2.4 and 2.6 stand on nothing open, nor do the amplitudes of 2.3, so any of them can
move up.

## What every release keeps

- **A window is one minor line.** 2.y.0 brings its theme, in parts that each end for the maintainer to commit. 2.y.1 and later repair it, or make it
  faster with every bit the same.
- **Nothing here breaks 2.x**: no function goes away or is called differently. What needs another argument is a new function beside the old one, and
  enums are append-only.
- **Each item lands with its own ADR, golden rows and benchmark numbers.** Its truth and its model are written first, from cited sources, and K stays 16
  ([ADR 008](../adr/008-two-gates-truth-and-bits.md)). A result that changes on purpose also gets a migration note.
- **JSON written by any earlier version still reads.** When a record gains a field, its ADR says what a document without it means
  ([ADR 010](../adr/010-json-byte-compatible-with-1x.md)).

## Upkeep — with whichever release comes next

- The maintainer deletes `rust-old/`. The gate's steps stand on the recorded facts without it (tried 2026-12-24), but for `spec_facts.py --check`, which
  compares the record with it and is then skipped by name. The documents that speak of it follow.
- The move to cyrius 6.8.x is a step of its own (D20).
- When ganita has a correctly rounded `sinh` (port plan §10, L4), it can take the place of the one copied from falak.

## 2.1.x — Bridges

Each bridge has its own ADR and its own bundle, as in [tara](https://github.com/MacCracken/tara) and [falak](https://github.com/MacCracken/falak).
They stand beside `scale_bridge`, which goes on taking plain numbers and importing nothing ([ADR 003](../adr/003-dependency-free-bridges.md)). All four
libraries are in Cyrius, so none waits for a port. An ADR on how bridges are built comes first.

- **tara**, Scale 4: the field of a star, from its record instead of five numbers
- **brahmanda**, Scale 5: the field of a galaxy, from its halo, growth, star formation and tides. Its ADR 008 leaves this bridge to this library
- **jyotish**, Scale 3: the field of a chart, from its positions, houses and aspects
- **bhava**: what Scales 3 to 7 feed. Its roadmap asks for Scales 4 and 5, so it comes after those two
- **To decide, with jyotish's**: whether house cusps that go round more than once are refused. Today they are taken, and house 1 can have every planet

## 2.2.x — Distances, ages and dark energy

- The distance between two redshifts, in curved space too; and a second `einstein_ring_radius` and `critical_surface_density` that take d_ls itself.
  Today d_ls is d_source − d_lens, and a caller who makes it of two comoving distances is exact in flat space alone
- The age of the universe without an upper redshift: the time before z_max in closed form, from radiation and matter
- Dark energy with an equation of state w(z). A cosmological constant stays the default, with every bit the same. brahmanda has w₀ and w_a already,
  and the two should agree
- **To decide**: whether curvature belongs in the entropy ratio. If it does, the horizon is the apparent one, c/√(H² + kc²/a²), and the intensity of a
  curved universe changes ([ADR 004](../adr/004-manifestation-intensity-model.md))

## 2.3.x — Amplitudes and propagators

- A tree-level amplitude with the caller's ε, which is 10⁻¹⁰ GeV² today and too large for a photon below 100 keV
- The same with each vertex's −i, so that diagrams with different numbers of vertices can be added
- The propagator between two events at one place, (m/8π|t|)(Y₁(m|t|) + iJ₁(m|t|)). Today's function gives the one of zero momentum, and keeps its name.
  It needs the Bessel functions J₁ and Y₁, which neither ganita nor hisab has

## 2.4.x — Running couplings

- Flavour thresholds for α_s: n_f is fixed today
- The two-loop β-function for α_s
- The other charged fermions in α's running, with their thresholds. The electron's loop runs alone today, so α taken from the Z's mass down comes out
  3.6 % high at the tau's and 5 % at the electron's (ADR 007 row A12)

## 2.5.x — Richer scales

- Scale 4: the profile of a star's spectral lines and its region of the HR diagram, both of which tara has
- Scale 7: a cyclic cosmology, for the phase of the cosmic breath. The model to follow, and its source, are chosen first

## 2.6.x — Charged and rotating black holes

Beside what Schwarzschild's has: horizons, time dilation, the innermost orbit and the photon's, temperature and entropy.

- Reissner–Nordström, charged. It is still a sphere, so it comes first
- Kerr, rotating. If it is to trace a path, that is the library's first: hisab's `geodesic_rk4` holds the connection fixed along it, so the steps would
  be `num_rk4_steps`'

## 2.7.x — Spinors

- The full Dirac propagator, (p̸ + m)/(p² − m² + iε), for which `fermion_propagator_scalar` gives the scalar factor. hisab has the γ matrices
- The spinors of external lines, and the traces that make a cross section of an amplitude: the caller's work today

## 2.8.x — Loops

- One-loop corrections by dimensional regularization. They need a correctly rounded Gamma function, which neither ganita nor hisab has

## 2.x.x — Not yet scheduled

Each gets a window when what it stands on is there:

- Scale 3 with nakshatras, dasas and yogas. jyotish has none of them; the nakshatras are a candidate on its roadmap
- Scale 4 with binary stars, after tara's 2.6 (detached binaries) and 2.7 (mass transfer)
- Baryon acoustic oscillations in the power spectrum. This library has no power spectrum. brahmanda has one, and the transfer function with the wiggles,
  so this is likely brahmanda's to do
