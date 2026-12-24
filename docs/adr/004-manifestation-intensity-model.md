# ADR-004: Manifestation Intensity as Entropy Ratio

**Status**: Accepted  
**Date**: 2026-03-31

## Context

The unified module needs a scalar ∈ [0, 1] representing "how far the universe is from heat death" — the **manifestation intensity** that drives bhava's Scale 6 consciousness modulation. Multiple formulations were considered:

1. Raw deceleration parameter q(z) — unbounded, non-intuitive mapping
2. Dark energy fraction Ω_Λ(z) — approaches 1 monotonically but isn't bounded in early universe
3. Entropy ratio S(z)/S_max — naturally ∈ [0, 1], physically motivated, monotonic

*(Corrected in 2.0.1, 2026-12-24: 2 and 3 are one number. By definition Ω_Λ(z) = ρ_Λ/ρ_crit(z) = Ω_Λ/E²(z), which is the ratio of the decision
below, and it goes to 0 in the early universe. What was chosen is to read it as a share of entropy.)*

## Decision

**Manifestation intensity = 1 − entropy_ratio**, where:

```
entropy_ratio(z) = Ω_Λ / (Ω_r(1+z)⁴ + Ω_m(1+z)³ + Ω_k(1+z)² + Ω_Λ)
```

This simplification arises because the cosmological horizon entropy S ∝ 1/H², and the ratio S(z)/S_max has constant prefactors that cancel. The denominator is the full Friedmann energy budget.

## Properties

- At z = 0 (now): intensity ≈ 0.315 (matter + radiation fraction of energy budget)
- At z → ∞ (Big Bang): intensity → 1.0 (all energy in radiation/matter, far from equilibrium)
- At z → −1 (heat death): intensity → 0.0 (pure dark energy, maximum entropy, Unity)
- Monotonically decreasing with cosmic time (increases with z)

*(Added in 2.0.1, 2026-12-24.)* These hold in flat space with Ω_Λ above 0, as in Planck's universe:

- S ∝ 1/H² is the entropy of the sphere of the radius c/H. It is the apparent horizon only in flat space: with curvature that has the radius
  c/√(H² + kc²/a²).
- With curvature the intensity counts Ω_k(1+z)², with its sign, beside matter and radiation.
- In a closed universe E² is below Ω_Λ wherever 1 + z is below about |Ω_k|/Ω_m. The ratio would pass 1 there, and is held at 1. With Ω_m = 0.3,
  Ω_Λ = 1.2 and Ω_k = −0.5 the intensity is 0 at every z below 0.667, today included.
- Without Ω_Λ, or with one below 0, the ratio is 0 and the intensity 1 at every z.

By the apparent horizon the ratio would be Ω_Λ/(Ω_r(1+z)⁴ + Ω_m(1+z)³ + Ω_Λ), which needs no bound where no density is below 0. That is
another model, for another ADR: it moves the result of every universe that is not flat.

## Consequences

- Simple, fast computation (no integration required)
- Physically transparent: measures thermodynamic disequilibrium
- Unity parameter = 1 − intensity = entropy_ratio (fixed-point attractor)
- Scale 7 (cosmic breath phase) currently equals Scale 6 for ΛCDM; will diverge for cyclic cosmology
