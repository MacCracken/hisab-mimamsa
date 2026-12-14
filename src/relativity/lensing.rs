//! Gravitational lensing — Einstein rings, magnification, image distortion.

use tracing::{instrument, warn};

use crate::constants::{C, G};
use crate::error::{MimamsaError, ensure_finite, require_all_finite, require_non_negative};

/// Validate lensing geometry: d_lens > 0, d_source > 0, d_source > d_lens.
/// Returns d_ls = d_source - d_lens on success.
fn validate_lensing_geometry(
    d_lens: f64,
    d_source: f64,
    context: &str,
) -> Result<f64, MimamsaError> {
    let d_ls = d_source - d_lens;
    if d_lens <= 0.0 || d_source <= 0.0 || d_ls <= 0.0 {
        warn!(
            d_lens,
            d_source, d_ls, "invalid lensing geometry for {context}"
        );
        return Err(MimamsaError::Computation(format!(
            "invalid lensing geometry: d_lens={d_lens:.3e}, d_source={d_source:.3e}"
        )));
    }
    Ok(d_ls)
}

/// Einstein ring angular radius (radians).
/// θ_E = √(4GM * D_ls / (c² * D_l * D_s))
/// where D_l = lens distance, D_s = source distance, D_ls = lens-source distance.
#[instrument(level = "trace")]
#[inline]
pub fn einstein_ring_radius(mass_kg: f64, d_lens: f64, d_source: f64) -> Result<f64, MimamsaError> {
    require_all_finite(&[mass_kg, d_lens, d_source], "einstein_ring_radius")?;
    require_non_negative(mass_kg, "mass_kg", "einstein_ring_radius")?;
    let d_ls = validate_lensing_geometry(d_lens, d_source, "Einstein ring")?;
    ensure_finite(
        (4.0 * G * mass_kg * d_ls / (C * C * d_lens * d_source)).sqrt(),
        "einstein_ring_radius",
    )
}

/// Point-source magnification for a point lens.
/// μ = (u² + 2) / (u * √(u² + 4))
/// where u = angular separation / θ_E ≥ 0.
///
/// μ ≈ 1/u as u → 0: perfect alignment (u = 0) diverges and returns
/// [`MimamsaError::Divergence`], as does any u small enough to overflow.
/// A negative separation is rejected. For large u, μ → 1 + 2/u⁴.
#[instrument(level = "trace")]
#[inline]
pub fn point_lens_magnification(u: f64) -> Result<f64, MimamsaError> {
    require_non_negative(u, "u", "point_lens_magnification")?;
    if u == 0.0 {
        warn!("point_lens_magnification: perfect alignment, magnification diverges");
        return Err(MimamsaError::Divergence {
            context: "point_lens_magnification".to_string(),
            detail: "u = 0 (perfect alignment): point-source magnification diverges".to_string(),
        });
    }
    let mu = if u < 1.0 {
        let u2 = u * u;
        (u2 + 2.0) / (u * (u2 + 4.0).sqrt())
    } else {
        // Same expression in w = 1/u², which cannot overflow for large u.
        let w = 1.0 / (u * u);
        (1.0 + 2.0 * w) / (1.0 + 4.0 * w).sqrt()
    };
    if !mu.is_finite() {
        warn!(u, "point_lens_magnification: magnification overflows");
        return Err(MimamsaError::Divergence {
            context: "point_lens_magnification".to_string(),
            detail: format!("u = {u:e} is too small: magnification overflows"),
        });
    }
    Ok(mu)
}

/// Critical surface density for lensing (kg/m²).
/// Σ_cr = c²D_s / (4πGD_lD_ls)
#[instrument(level = "trace")]
#[inline]
pub fn critical_surface_density(d_lens: f64, d_source: f64) -> Result<f64, MimamsaError> {
    require_all_finite(&[d_lens, d_source], "critical_surface_density")?;
    let d_ls = validate_lensing_geometry(d_lens, d_source, "critical density")?;
    ensure_finite(
        C * C * d_source / (4.0 * std::f64::consts::PI * G * d_lens * d_ls),
        "critical_surface_density",
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    const M_SUN: f64 = 1.989e30;
    const KPC: f64 = 3.086e19; // kiloparsec in meters

    #[test]
    fn test_einstein_ring_positive() {
        let theta = einstein_ring_radius(M_SUN, 10.0 * KPC, 20.0 * KPC).unwrap();
        assert!(theta > 0.0);
    }

    #[test]
    fn test_einstein_ring_invalid_geometry() {
        // Source behind lens → error
        assert!(einstein_ring_radius(M_SUN, 20.0 * KPC, 10.0 * KPC).is_err());
        // Negative distance → error
        assert!(einstein_ring_radius(M_SUN, -1.0, 20.0 * KPC).is_err());
    }

    #[test]
    fn test_magnification_far_from_lens() {
        // Far from lens (u >> 1): magnification → 1
        let mu = point_lens_magnification(100.0).unwrap();
        assert!((mu - 1.0).abs() < 0.01);
    }

    #[test]
    fn test_magnification_near_einstein_ring() {
        // At u = 1 (on Einstein ring): μ = 3/√5 ≈ 1.342
        let mu = point_lens_magnification(1.0).unwrap();
        assert!((mu - 3.0 / 5.0_f64.sqrt()).abs() < 0.001);
    }

    #[test]
    fn test_magnification_branches_agree_and_limits() {
        // Both forms meet continuously at u = 1.
        let below = point_lens_magnification(1.0 - 1e-12).unwrap();
        let at = point_lens_magnification(1.0).unwrap();
        assert!((below - at).abs() < 1e-11);
        // Huge u: μ → 1 without overflow (u² would overflow).
        assert_eq!(point_lens_magnification(f64::MAX).unwrap(), 1.0);
        // Small u: μ ≈ 1/u.
        let mu = point_lens_magnification(1e-10).unwrap();
        assert!((mu * 1e-10 - 1.0).abs() < 1e-12);
    }

    #[test]
    fn test_magnification_invalid_rejected() {
        assert!(matches!(
            point_lens_magnification(0.0),
            Err(MimamsaError::Divergence { .. })
        ));
        assert!(point_lens_magnification(-0.5).is_err());
        assert!(point_lens_magnification(1e-320).is_err());
    }

    #[test]
    fn test_einstein_ring_negative_mass_rejected() {
        assert!(einstein_ring_radius(-M_SUN, 10.0 * KPC, 20.0 * KPC).is_err());
    }

    #[test]
    fn test_critical_density_positive() {
        let sigma = critical_surface_density(10.0 * KPC, 20.0 * KPC).unwrap();
        assert!(sigma > 0.0);
    }

    #[test]
    fn test_critical_density_invalid_geometry() {
        assert!(critical_surface_density(20.0 * KPC, 10.0 * KPC).is_err());
    }
}
