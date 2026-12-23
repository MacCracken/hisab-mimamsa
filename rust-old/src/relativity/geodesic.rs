//! Geodesics — paths through curved spacetime.
//!
//! Geodesics are the "straightest possible" paths in curved geometry.
//! In GR, freely falling objects follow geodesics.

use serde::{Deserialize, Serialize};

use crate::error::{
    MimamsaError, ensure_finite, require_all_finite, require_non_negative, require_positive,
};
use tracing::{instrument, warn};

/// A point in spacetime with position and four-velocity.
#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
pub struct GeodesicPoint {
    /// Coordinate time.
    pub t: f64,
    /// Radial coordinate.
    pub r: f64,
    /// Polar angle (radians).
    pub theta: f64,
    /// Azimuthal angle (radians).
    pub phi: f64,
}

/// Classification of geodesics.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[non_exhaustive]
pub enum GeodesicType {
    /// Massive particle (timelike).
    Timelike,
    /// Photon (null/lightlike).
    Null,
    /// Tachyonic (spacelike) — theoretical only.
    Spacelike,
}

/// Effective potential for radial motion in Schwarzschild geometry.
///
/// V_eff(r) = (1 − r_s/r)(ε + ℓ²/r²), with ε = 1 (timelike), 0 (null), −1 (spacelike).
///
/// `angular_momentum` is ℓ in metres: the specific angular momentum divided by
/// c (ℓ = L/(mc)) for timelike geodesics, or any length-valued ℓ for null
/// geodesics, whose potential scale is arbitrary. V_eff is dimensionless for
/// timelike geodesics, so V → 1 as r → ∞. Requires r_s ≥ 0 and r > 0.
#[instrument(level = "trace")]
#[inline]
pub fn schwarzschild_effective_potential(
    rs: f64,
    r: f64,
    angular_momentum: f64,
    geodesic_type: GeodesicType,
) -> Result<f64, MimamsaError> {
    require_all_finite(
        &[rs, r, angular_momentum],
        "schwarzschild_effective_potential",
    )?;
    require_non_negative(rs, "rs", "schwarzschild_effective_potential")?;
    require_positive(r, "r", "schwarzschild_effective_potential")?;
    let factor = 1.0 - rs / r;
    ensure_finite(
        match geodesic_type {
            GeodesicType::Timelike => {
                let l2 = angular_momentum * angular_momentum;
                factor * (1.0 + l2 / (r * r))
            }
            GeodesicType::Null => {
                let l2 = angular_momentum * angular_momentum;
                factor * l2 / (r * r)
            }
            GeodesicType::Spacelike => {
                // Theoretical
                let l2 = angular_momentum * angular_momentum;
                factor * (-1.0 + l2 / (r * r))
            }
        },
        "schwarzschild_effective_potential",
    )
}

/// Deflection angle for light passing mass M at impact parameter b.
/// Δφ ≈ 4GM/(bc²) (weak field, first order; valid for b ≫ r_s).
///
/// Requires M ≥ 0 and b > 0.
#[instrument(level = "trace")]
#[inline]
pub fn light_deflection_weak_field(
    mass_kg: f64,
    impact_parameter: f64,
) -> Result<f64, MimamsaError> {
    use crate::constants::{C, G};
    require_all_finite(&[mass_kg, impact_parameter], "light_deflection_weak_field")?;
    require_non_negative(mass_kg, "mass_kg", "light_deflection_weak_field")?;
    require_positive(
        impact_parameter,
        "impact_parameter",
        "light_deflection_weak_field",
    )?;
    ensure_finite(
        4.0 * G * mass_kg / (impact_parameter * C * C),
        "light_deflection_weak_field",
    )
}

/// Round-trip (radar-echo) Shapiro time delay for a signal passing mass M.
///
/// Δt ≈ (4GM/c³) ln(4r₁r₂/b²)
///
/// r₁ and r₂ are the distances of the transmitter and the reflector from the
/// mass, and b is the impact parameter (closest approach). The one-way delay
/// between two points is half this value. The approximation needs b ≪ r₁, r₂;
/// requires M ≥ 0 and 0 < b ≤ min(r₁, r₂) (a straight path passing the mass
/// cannot come closer than its endpoints).
#[instrument(level = "trace")]
pub fn shapiro_delay(
    mass_kg: f64,
    r1: f64,
    r2: f64,
    impact_parameter: f64,
) -> Result<f64, MimamsaError> {
    use crate::constants::{C, G};
    require_all_finite(&[mass_kg, r1, r2, impact_parameter], "shapiro_delay")?;
    require_non_negative(mass_kg, "mass_kg", "shapiro_delay")?;
    require_positive(impact_parameter, "impact_parameter", "shapiro_delay")?;
    if impact_parameter > r1.min(r2) {
        warn!(
            r1,
            r2, impact_parameter, "shapiro_delay: impact parameter exceeds endpoint distance"
        );
        return Err(MimamsaError::Computation(format!(
            "shapiro_delay: impact parameter ({impact_parameter:.3e}) must not exceed \
             min(r1, r2) ({:.3e})",
            r1.min(r2)
        )));
    }
    let c3 = C.powi(3);
    let prefactor = 4.0 * G * mass_kg / c3;
    ensure_finite(
        prefactor * (4.0 * r1 * r2 / (impact_parameter * impact_parameter)).ln(),
        "shapiro_delay",
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::f64::consts::PI;

    const M_SUN: f64 = 1.989e30;
    const AU: f64 = 1.496e11; // meters

    #[test]
    fn test_light_deflection_sun() {
        // Sun deflects starlight by ~1.75 arcseconds
        let r_sun = 6.957e8; // solar radius in meters
        let deflection_rad = light_deflection_weak_field(M_SUN, r_sun).unwrap();
        let deflection_arcsec = deflection_rad * 180.0 / PI * 3600.0;
        assert!((deflection_arcsec - 1.75).abs() < 0.02);
    }

    #[test]
    fn test_effective_potential_at_infinity() {
        // At large r, V_eff → 1 for timelike geodesics
        let rs = 2953.0; // Sun's Schwarzschild radius
        let v = schwarzschild_effective_potential(rs, 1e15, 1.0, GeodesicType::Timelike).unwrap();
        assert!((v - 1.0).abs() < 1e-6);
    }

    #[test]
    fn test_shapiro_delay_positive() {
        let delay = shapiro_delay(M_SUN, AU, AU, 6.957e8).unwrap();
        assert!(delay > 0.0);
        // Should be on the order of ~200 microseconds for Sun
        assert!(delay > 1e-5 && delay < 1e-3);
    }

    #[test]
    fn test_shapiro_delay_reference_value() {
        // 4GM_sun/c³ · ln(4 AU² / R_sun²) ≈ 239 µs (classic radar-echo value).
        use crate::constants::{C, G};
        let r_sun = 6.957e8;
        let expected = 4.0 * G * M_SUN / C.powi(3) * (4.0 * AU * AU / (r_sun * r_sun)).ln();
        let delay = shapiro_delay(M_SUN, AU, AU, r_sun).unwrap();
        assert!((delay / expected - 1.0).abs() < 1e-14);
        assert!(delay > 2.3e-4 && delay < 2.5e-4, "delay = {delay}");
    }

    #[test]
    fn test_shapiro_delay_invalid_geometry_rejected() {
        // b larger than an endpoint distance: ln(4r₁r₂/b²) could go negative.
        assert!(shapiro_delay(M_SUN, 1e9, 1e12, 5e9).is_err());
        assert!(shapiro_delay(M_SUN, AU, AU, 0.0).is_err());
        assert!(shapiro_delay(M_SUN, -AU, AU, 7e8).is_err());
        assert!(shapiro_delay(-M_SUN, AU, AU, 7e8).is_err());
    }

    #[test]
    fn test_light_deflection_invalid_rejected() {
        assert!(light_deflection_weak_field(M_SUN, 0.0).is_err());
        assert!(light_deflection_weak_field(M_SUN, -6.957e8).is_err());
        assert!(light_deflection_weak_field(-M_SUN, 6.957e8).is_err());
    }

    #[test]
    fn test_effective_potential_invalid_radius_rejected() {
        assert!(
            schwarzschild_effective_potential(2953.0, 0.0, 1.0, GeodesicType::Timelike).is_err()
        );
        assert!(
            schwarzschild_effective_potential(2953.0, -1e10, 1.0, GeodesicType::Timelike).is_err()
        );
        assert!(schwarzschild_effective_potential(-1.0, 1e10, 1.0, GeodesicType::Null).is_err());
    }

    #[test]
    fn test_effective_potential_photon_sphere_peak() {
        // The null potential (1 − r_s/r)/r² peaks at the photon sphere r = 1.5 r_s.
        let rs = 1.0;
        let v = |r: f64| schwarzschild_effective_potential(rs, r, 1.0, GeodesicType::Null).unwrap();
        assert!(v(1.5) > v(1.49) && v(1.5) > v(1.51));
    }

    #[test]
    fn test_effective_potential_null_geodesic() {
        let rs = 2953.0;
        let v = schwarzschild_effective_potential(rs, 1e10, 1e5, GeodesicType::Null).unwrap();
        assert!(v > 0.0);
    }

    #[test]
    fn test_effective_potential_spacelike_geodesic() {
        let rs = 2953.0;
        let v = schwarzschild_effective_potential(rs, 1e10, 1e8, GeodesicType::Spacelike).unwrap();
        assert!(v.is_finite());
    }
}
