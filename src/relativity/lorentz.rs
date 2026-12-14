//! Special relativity — Lorentz transformations, four-vectors, invariants.

use serde::{Deserialize, Serialize};
use tracing::{instrument, warn};

use crate::error::{MimamsaError, ensure_finite, require_all_finite, require_finite};

// Re-export from centralized constants for backward compatibility.
pub use crate::constants::{C, C2};

/// Largest accepted four-vector component, √(f64::MAX)/2: the sum of three
/// squared components cannot overflow.
const MAX_COMPONENT: f64 = 6.7e153;

/// Lorentz factor γ = 1/√(1 - v²/c²).
///
/// Returns error if |v| ≥ c (superluminal).
#[instrument(level = "trace")]
#[inline]
pub fn lorentz_factor(v: f64) -> Result<f64, MimamsaError> {
    require_finite(v, "lorentz_factor")?;
    let beta = (v / C).abs();
    if beta >= 1.0 {
        warn!(v, beta, "superluminal velocity rejected");
        return Err(MimamsaError::Superluminal { v });
    }
    // (1 − β)(1 + β) keeps full precision as β → 1, where 1 − β² cancels.
    ensure_finite(1.0 / ((1.0 - beta) * (1.0 + beta)).sqrt(), "lorentz_factor")
}

/// Velocity parameter β = v/c.
#[inline]
pub fn beta(v: f64) -> Result<f64, MimamsaError> {
    require_finite(v, "beta")?;
    Ok(v / C)
}

/// Time dilation: Δt' = γΔt.
#[instrument(level = "trace")]
#[inline]
pub fn time_dilation(proper_time: f64, v: f64) -> Result<f64, MimamsaError> {
    require_all_finite(&[proper_time, v], "time_dilation")?;
    ensure_finite(proper_time * lorentz_factor(v)?, "time_dilation")
}

/// Length contraction: L' = L/γ.
#[instrument(level = "trace")]
#[inline]
pub fn length_contraction(proper_length: f64, v: f64) -> Result<f64, MimamsaError> {
    require_all_finite(&[proper_length, v], "length_contraction")?;
    ensure_finite(proper_length / lorentz_factor(v)?, "length_contraction")
}

/// Relativistic kinetic energy: E_k = (γ - 1)mc².
///
/// γ − 1 is evaluated as β²γ²/(γ + 1), which is exact algebra but avoids the
/// cancellation of γ − 1 at low speed (at v = 1 m/s, γ rounds to exactly 1).
/// E_k → ½mv² as v → 0.
#[instrument(level = "trace")]
#[inline]
pub fn kinetic_energy(mass_kg: f64, v: f64) -> Result<f64, MimamsaError> {
    require_all_finite(&[mass_kg, v], "kinetic_energy")?;
    let gamma = lorentz_factor(v)?;
    let beta = v / C;
    let gamma_minus_one = beta * beta * gamma * gamma / (gamma + 1.0);
    ensure_finite(gamma_minus_one * mass_kg * C2, "kinetic_energy")
}

/// Total relativistic energy: E = γmc².
#[instrument(level = "trace")]
#[inline]
pub fn total_energy(mass_kg: f64, v: f64) -> Result<f64, MimamsaError> {
    require_all_finite(&[mass_kg, v], "total_energy")?;
    ensure_finite(lorentz_factor(v)? * mass_kg * C2, "total_energy")
}

/// Rest energy: E₀ = mc².
#[inline]
pub fn rest_energy(mass_kg: f64) -> Result<f64, MimamsaError> {
    require_finite(mass_kg, "rest_energy")?;
    ensure_finite(mass_kg * C2, "rest_energy")
}

/// Relativistic momentum: p = γmv.
#[instrument(level = "trace")]
#[inline]
pub fn relativistic_momentum(mass_kg: f64, v: f64) -> Result<f64, MimamsaError> {
    require_all_finite(&[mass_kg, v], "relativistic_momentum")?;
    ensure_finite(lorentz_factor(v)? * mass_kg * v, "relativistic_momentum")
}

/// Relativistic velocity addition: u' = (u + v) / (1 + uv/c²).
///
/// Both speeds must satisfy |u|, |v| ≤ c; adding c to any subluminal speed
/// gives c. Opposite light speeds (u = −v = ±c) are undefined and return an error.
#[instrument(level = "trace")]
#[inline]
pub fn velocity_addition(u: f64, v: f64) -> Result<f64, MimamsaError> {
    require_all_finite(&[u, v], "velocity_addition")?;
    for w in [u, v] {
        if w.abs() > C {
            warn!(u, v, "superluminal input to velocity addition");
            return Err(MimamsaError::Superluminal { v: w });
        }
    }
    ensure_finite((u + v) / (1.0 + u * v / C2), "velocity_addition")
}

/// Relativistic Doppler factor for radial motion.
/// f_obs = f_src * √((1 - β) / (1 + β)) for recession (v > 0).
#[instrument(level = "trace")]
#[inline]
pub fn doppler_factor(v: f64) -> Result<f64, MimamsaError> {
    require_finite(v, "doppler_factor")?;
    let b = beta(v)?;
    if b.abs() >= 1.0 {
        warn!(v, beta = b, "superluminal velocity in Doppler calculation");
        return Err(MimamsaError::Superluminal { v });
    }
    ensure_finite(((1.0 - b) / (1.0 + b)).sqrt(), "doppler_factor")
}

/// Four-vector in Minkowski space (ct, x, y, z).
#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct FourVector {
    pub ct: f64,
    pub x: f64,
    pub y: f64,
    pub z: f64,
}

impl FourVector {
    /// Create a new four-vector with input validation.
    ///
    /// Rejects non-finite components and values whose magnitude would
    /// overflow in quadratic operations (|component| > √(f64::MAX)/2, so that
    /// the sum of three squares in [`Self::invariant_interval`] stays finite).
    pub fn new(ct: f64, x: f64, y: f64, z: f64) -> Result<Self, MimamsaError> {
        require_all_finite(&[ct, x, y, z], "FourVector::new")?;
        for &c in &[ct, x, y, z] {
            if c.abs() > MAX_COMPONENT {
                warn!(ct, x, y, z, "FourVector component magnitude too large");
                return Err(MimamsaError::Computation(
                    "FourVector component magnitude too large".to_string(),
                ));
            }
        }
        Ok(Self { ct, x, y, z })
    }

    /// Create a new four-vector without validation.
    #[must_use]
    pub fn new_unchecked(ct: f64, x: f64, y: f64, z: f64) -> Self {
        Self { ct, x, y, z }
    }

    /// Minkowski inner product: s² = -(ct)² + x² + y² + z² (signature -+++)
    #[must_use]
    #[inline]
    pub fn invariant_interval(&self) -> f64 {
        -self.ct * self.ct + self.x * self.x + self.y * self.y + self.z * self.z
    }

    /// Classify the interval: timelike (< 0), lightlike (= 0), spacelike (> 0).
    ///
    /// The lightlike band is relative: |s²| ≤ 10⁻¹² (ct² + x² + y² + z²), so the
    /// classification does not depend on the units of the components.
    #[must_use]
    pub fn interval_type(&self) -> IntervalType {
        let s2 = self.invariant_interval();
        let scale = self.ct * self.ct + self.x * self.x + self.y * self.y + self.z * self.z;
        let tol = 1e-12 * scale;
        if s2 < -tol {
            IntervalType::Timelike
        } else if s2 > tol {
            IntervalType::Spacelike
        } else {
            IntervalType::Lightlike
        }
    }

    /// Lorentz boost along x-axis.
    ///
    /// The boosted components go through [`Self::new`], so a boost that would
    /// overflow returns an error instead of a non-finite vector.
    #[instrument(level = "trace", skip(self))]
    pub fn boost_x(&self, v: f64) -> Result<Self, MimamsaError> {
        require_finite(v, "boost_x")?;
        let gamma = lorentz_factor(v)?;
        let b = beta(v)?;
        Self::new(
            gamma * (self.ct - b * self.x),
            gamma * (self.x - b * self.ct),
            self.y,
            self.z,
        )
    }
}

/// Classification of spacetime intervals.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[non_exhaustive]
pub enum IntervalType {
    /// Causally connected — inside the light cone.
    Timelike,
    /// On the light cone — null separation.
    Lightlike,
    /// Causally disconnected — outside the light cone.
    Spacelike,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_lorentz_factor_zero() {
        let gamma = lorentz_factor(0.0).unwrap();
        assert!((gamma - 1.0).abs() < 1e-12);
    }

    #[test]
    fn test_lorentz_factor_high_v() {
        // 0.866c → γ ≈ 2.0
        let v = 0.866 * C;
        let gamma = lorentz_factor(v).unwrap();
        assert!((gamma - 2.0).abs() < 0.01);
    }

    #[test]
    fn test_superluminal_rejected() {
        assert!(lorentz_factor(C * 1.01).is_err());
    }

    #[test]
    fn test_rest_energy_electron() {
        // Electron mass: 9.109e-31 kg → E₀ ≈ 8.187e-14 J ≈ 0.511 MeV
        let e0 = rest_energy(9.109e-31).unwrap();
        let mev = e0 / 1.602e-13;
        assert!((mev - 0.511).abs() < 0.001);
    }

    #[test]
    fn test_velocity_addition_subluminal() {
        // Two objects each at 0.9c → combined < c
        let u = velocity_addition(0.9 * C, 0.9 * C).unwrap();
        assert!(u < C);
        // Should be ~0.9945c
        assert!((u / C - 0.9945).abs() < 0.001);
    }

    #[test]
    fn test_four_vector_lightlike() {
        // Photon: travels 1 light-second in 1 second
        let photon = FourVector::new(C, C, 0.0, 0.0).unwrap();
        assert_eq!(photon.interval_type(), IntervalType::Lightlike);
    }

    #[test]
    fn test_four_vector_timelike() {
        // Massive particle: at rest
        let rest = FourVector::new(C, 0.0, 0.0, 0.0).unwrap();
        assert_eq!(rest.interval_type(), IntervalType::Timelike);
    }

    #[test]
    fn test_four_vector_overflow_rejected() {
        assert!(FourVector::new(1.5e154, 0.0, 0.0, 0.0).is_err());
    }

    #[test]
    fn test_boost_preserves_interval() {
        // Use natural units (ct, x in meters) for clean interval check
        let event = FourVector::new(3.0, 2.0, 0.0, 0.0).unwrap();
        let boosted = event.boost_x(0.5 * C).unwrap();
        let s2_orig = event.invariant_interval();
        let s2_boosted = boosted.invariant_interval();
        assert!((s2_orig - s2_boosted).abs() / s2_orig.abs() < 1e-10);
    }

    #[test]
    fn test_time_dilation_muon() {
        // Muon at 0.994c: γ ≈ 9.14, proper lifetime 2.2μs → observed ~20μs
        let v = 0.994 * C;
        let observed = time_dilation(2.2e-6, v).unwrap();
        assert!((observed / 2.2e-6 - 9.14).abs() < 0.1);
    }

    #[test]
    fn test_doppler_blueshift() {
        // Approaching: v < 0 → factor > 1 (blueshift)
        let f = doppler_factor(-0.5 * C).unwrap();
        assert!(f > 1.0);
    }

    #[test]
    fn test_lorentz_factor_symmetric_and_bounded() {
        // β = 0.6 → γ = 1.25, for either direction.
        assert!((lorentz_factor(0.6 * C).unwrap() - 1.25).abs() < 1e-14);
        assert!((lorentz_factor(-0.6 * C).unwrap() - 1.25).abs() < 1e-14);
        assert!(lorentz_factor(C).is_err());
        assert!(lorentz_factor(-C).is_err());
    }

    #[test]
    fn test_kinetic_energy_low_speed_matches_newtonian() {
        // 1 kg at 1 m/s: γ − 1 = 5.6e-18 rounds to 0 in naive form.
        let ke = kinetic_energy(1.0, 1.0).unwrap();
        assert!((ke - 0.5).abs() < 1e-15, "KE(1 kg, 1 m/s) = {ke}");
        // 30 m/s: ½mv²(1 + ¾β²) to 1e-14.
        let v = 30.0;
        let b2 = (v / C) * (v / C);
        let expected = 0.5 * v * v * (1.0 + 0.75 * b2);
        let ke = kinetic_energy(1.0, v).unwrap();
        assert!((ke / expected - 1.0).abs() < 1e-14);
    }

    #[test]
    fn test_kinetic_energy_relativistic() {
        // γ = 2 at β = √3/2: E_k = mc².
        let v = 3.0_f64.sqrt() / 2.0 * C;
        let ke = kinetic_energy(1.0, v).unwrap();
        assert!((ke / C2 - 1.0).abs() < 1e-12);
    }

    #[test]
    fn test_velocity_addition_rejects_superluminal_inputs() {
        assert!(matches!(
            velocity_addition(2.0 * C, 0.0),
            Err(MimamsaError::Superluminal { .. })
        ));
        assert!(velocity_addition(0.0, -1.5 * C).is_err());
        // u = c, v = −c: 0/0, undefined.
        assert!(velocity_addition(C, -C).is_err());
        assert!((velocity_addition(C, -0.5 * C).unwrap() / C - 1.0).abs() < 1e-15);
    }

    #[test]
    fn test_interval_type_is_scale_invariant() {
        // 3-4-5 light-like vector in SI-sized units: rounding can leave |s²|
        // far above an absolute 1e-12, but within the relative band.
        let k = C / 7.0;
        let v = FourVector::new(5.0 * k, 3.0 * k, 4.0 * k, 0.0).unwrap();
        assert_eq!(v.interval_type(), IntervalType::Lightlike);
        // Tiny timelike vector is still timelike.
        let small = FourVector::new(1e-7, 0.0, 0.0, 0.0).unwrap();
        assert_eq!(small.interval_type(), IntervalType::Timelike);
        let small_space = FourVector::new(0.0, 1e-9, 0.0, 0.0).unwrap();
        assert_eq!(small_space.interval_type(), IntervalType::Spacelike);
    }

    #[test]
    fn test_four_vector_max_component_interval_finite() {
        let m = MAX_COMPONENT;
        let v = FourVector::new(0.0, m, m, m).unwrap();
        assert!(v.invariant_interval().is_finite());
        assert!(FourVector::new(1.0e154, 0.0, 0.0, 0.0).is_err());
    }

    #[test]
    fn test_boost_overflow_is_error() {
        let v = FourVector::new(MAX_COMPONENT, -MAX_COMPONENT, 0.0, 0.0).unwrap();
        // γ ≈ 7e5 pushes the components past the bound.
        assert!(v.boost_x((1.0 - 1e-12) * C).is_err());
    }

    #[test]
    fn test_doppler_redshift() {
        // Receding: v > 0 → factor < 1 (redshift)
        let f = doppler_factor(0.5 * C).unwrap();
        assert!(f < 1.0);
    }
}
