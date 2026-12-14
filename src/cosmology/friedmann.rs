//! Friedmann equations — the dynamical equations of an expanding universe.

use serde::{Deserialize, Serialize};

use crate::error::{MimamsaError, ensure_finite, require_finite};
use tracing::{instrument, warn};

/// Hubble constant H₀ in km/s/Mpc (Planck 2018).
pub const H0_KM_S_MPC: f64 = 67.4;
/// One megaparsec in km.
pub const MPC_IN_KM: f64 = 3.085_677_581e19;
/// H₀ in s⁻¹.
pub const H0: f64 = H0_KM_S_MPC / MPC_IN_KM;

/// Cosmological density parameters and Hubble constant (FLRW with Λ).
///
/// [`CosmologicalParameters::planck2018`] gives the Planck 2018 ΛCDM best fit.
/// The parameters are public; functions that take them reject non-finite
/// values and h0 ≤ 0 with [`MimamsaError::InvalidCosmology`]. For H(0) = H₀
/// the closure relation Ω_m + Ω_r + Ω_Λ + Ω_k = 1 must hold.
#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
pub struct CosmologicalParameters {
    /// Hubble constant (km/s/Mpc).
    pub h0: f64,
    /// Matter density parameter (baryonic + dark).
    pub omega_m: f64,
    /// Radiation density parameter.
    pub omega_r: f64,
    /// Dark energy density parameter (cosmological constant).
    pub omega_lambda: f64,
    /// Curvature density parameter (1 - Ω_m - Ω_r - Ω_Λ).
    pub omega_k: f64,
}

impl CosmologicalParameters {
    /// Planck 2018 ΛCDM best fit.
    #[must_use]
    pub fn planck2018() -> Self {
        let omega_m = 0.315;
        let omega_r = 9.15e-5;
        // Derive Ω_Λ so density parameters sum exactly to 1 (flat universe).
        let omega_lambda = 1.0 - omega_m - omega_r;
        Self {
            h0: 67.4,
            omega_m,
            omega_r,
            omega_lambda,
            omega_k: 0.0,
        }
    }

    /// True if the parameters describe a spatially flat universe: Ω_k ≈ 0 and
    /// Ω_m + Ω_r + Ω_Λ ≈ 1 (each within 10⁻⁶).
    ///
    /// Before 1.0.1 this only checked the closure relation, so a consistent
    /// curved universe (e.g. Ω_m = 0.3, Ω_Λ = 0.6, Ω_k = 0.1) reported flat.
    #[must_use]
    pub fn is_flat(&self) -> bool {
        self.omega_k.abs() < 1e-6
            && (self.omega_m + self.omega_r + self.omega_lambda - 1.0).abs() < 1e-6
    }

    /// Reject non-finite parameters and h0 ≤ 0.
    #[inline]
    pub(crate) fn validate(&self, context: &'static str) -> Result<(), MimamsaError> {
        // Fast path: the sum is finite only if every term is (a NaN or ±∞ term
        // makes it NaN or ±∞). An overflowing sum of finite terms falls through
        // to the per-field check, which then passes.
        let sum = self.h0 + self.omega_m + self.omega_r + self.omega_lambda + self.omega_k;
        if sum.is_finite() && self.h0 > 0.0 {
            return Ok(());
        }
        self.validate_slow(context)
    }

    #[cold]
    fn validate_slow(&self, context: &'static str) -> Result<(), MimamsaError> {
        let fields = [
            ("h0", self.h0),
            ("omega_m", self.omega_m),
            ("omega_r", self.omega_r),
            ("omega_lambda", self.omega_lambda),
            ("omega_k", self.omega_k),
        ];
        for (name, value) in fields {
            if !value.is_finite() {
                warn!(name, value, context, "non-finite cosmological parameter");
                return Err(MimamsaError::InvalidCosmology(format!(
                    "{context}: {name} is {value}"
                )));
            }
        }
        if self.h0 <= 0.0 {
            warn!(h0 = self.h0, context, "h0 must be positive");
            return Err(MimamsaError::InvalidCosmology(format!(
                "{context}: h0 must be positive (got {})",
                self.h0
            )));
        }
        Ok(())
    }

    /// E²(z) = H²(z)/H₀² without validation.
    #[inline]
    pub(crate) fn e2(&self, z: f64) -> f64 {
        self.e2_at(1.0 + z)
    }

    /// E² as a function of 1 + z.
    #[inline]
    fn e2_at(&self, z1: f64) -> f64 {
        let z2 = z1 * z1;
        ((self.omega_r * z1 + self.omega_m) * z1 + self.omega_k) * z2 + self.omega_lambda
    }

    /// H₀ in s⁻¹.
    #[inline]
    pub(crate) fn h0_si(&self) -> f64 {
        self.h0 / MPC_IN_KM
    }
}

/// Reject z < −1 (a < 0). z = −1 is a → ∞, the far future.
#[inline]
pub(crate) fn require_physical_redshift(z: f64, context: &'static str) -> Result<(), MimamsaError> {
    require_finite(z, context)?;
    if z < -1.0 {
        warn!(z, context, "z < -1 is unphysical");
        return Err(MimamsaError::InvalidCosmology(format!(
            "{context}: z < -1 is unphysical (got {z})"
        )));
    }
    Ok(())
}

impl Default for CosmologicalParameters {
    fn default() -> Self {
        Self::planck2018()
    }
}

/// Hubble parameter H(z) in s⁻¹ as a function of redshift z ≥ −1.
/// H(z) = H₀ √(Ω_r(1+z)⁴ + Ω_m(1+z)³ + Ω_k(1+z)² + Ω_Λ)
///
/// Returns [`MimamsaError::InvalidCosmology`] for z < −1, invalid parameters,
/// or a redshift where H² < 0 (no expanding solution reaches it).
#[inline]
pub fn hubble_parameter(params: &CosmologicalParameters, z: f64) -> Result<f64, MimamsaError> {
    require_physical_redshift(z, "hubble_parameter")?;
    params.validate("hubble_parameter")?;
    let e2 = params.e2(z);
    if e2 < 0.0 {
        warn!(z, e2, "hubble_parameter: H² < 0");
        return Err(MimamsaError::InvalidCosmology(format!(
            "hubble_parameter: H²(z) < 0 at z = {z}"
        )));
    }
    ensure_finite(params.h0_si() * e2.sqrt(), "hubble_parameter")
}

/// ∫ w(z) dz / ((1+z) H(z)) from 0 to `z`, by composite Simpson in x = ln(1+z)
/// with `n` steps (2n + 1 evaluations of H). `weight` is w(1+z).
///
/// In x the integrand dx/H is smooth over the whole expansion history, so the
/// rule converges like n⁻⁴ even for z ~ 1000, where a linear grid in z puts
/// almost no points at low z.
pub(crate) fn integrate_ln1pz(
    params: &CosmologicalParameters,
    z: f64,
    n: usize,
    weight: impl Fn(f64) -> f64,
    context: &'static str,
) -> Result<f64, MimamsaError> {
    require_finite(z, context)?;
    params.validate(context)?;
    if n == 0 {
        warn!(context, "integration needs at least one step");
        return Err(MimamsaError::Computation(format!(
            "{context}: n must be at least 1"
        )));
    }
    if z <= -1.0 {
        warn!(z, context, "integration requires z > -1");
        return Err(MimamsaError::InvalidCosmology(format!(
            "{context}: z must be > -1 (got {z})"
        )));
    }
    let x_end = z.ln_1p();
    let h = x_end / n as f64;
    let integrand = |one_plus_z: f64| weight(one_plus_z) / params.e2_at(one_plus_z).sqrt();
    // The nodes are geometric in 1 + z: e^{ih} = rⁱ, midpoints rⁱ√r. Stepping
    // by multiplication avoids an exp per node; the drift is ~n ulp, and the
    // last node is set to 1 + z exactly.
    let ratio = h.exp();
    let half_ratio = (0.5 * h).exp();
    let mut left = 1.0;
    let mut sum = 0.0;
    let mut f_left = integrand(left);
    for i in 0..n {
        let right = if i + 1 == n { 1.0 + z } else { left * ratio };
        let f_mid = integrand(left * half_ratio);
        let f_right = integrand(right);
        sum += f_left + 4.0 * f_mid + f_right;
        f_left = f_right;
        left = right;
    }
    ensure_finite(sum * h / 6.0 / params.h0_si(), context)
}

/// Critical density ρ_c = 3H²/(8πG) in kg/m³, for H in s⁻¹.
#[inline]
pub fn critical_density(h: f64) -> Result<f64, MimamsaError> {
    require_finite(h, "critical_density")?;
    ensure_finite(
        3.0 * h * h / (8.0 * std::f64::consts::PI * crate::constants::G),
        "critical_density",
    )
}

/// Deceleration parameter q(z) = -1 - Ḣ/H².
/// At z=0: q₀ = Ω_m/2 + Ω_r - Ω_Λ.
#[instrument(level = "trace", skip(params))]
#[inline]
pub fn deceleration_parameter_now(params: &CosmologicalParameters) -> Result<f64, MimamsaError> {
    params.validate("deceleration_parameter_now")?;
    ensure_finite(
        params.omega_m / 2.0 + params.omega_r - params.omega_lambda,
        "deceleration_parameter_now",
    )
}

/// Age of the universe in seconds: t = ∫₀^{z_max} dz / ((1+z) H(z)).
///
/// This is the time elapsed since redshift `z_max`, so it approaches the age
/// as z_max → ∞; the time before z_max = 1100 is < 0.4 Myr (3×10⁻⁵ of the age)
/// for Planck 2018. Composite Simpson in ln(1+z) with `n ≥ 1` steps:
/// n = 100 is accurate to 3×10⁻⁸ for z_max = 1100.
///
/// Returns an error for n = 0 or z_max ≤ −1.
#[instrument(level = "debug", skip(params))]
pub fn age_of_universe(
    params: &CosmologicalParameters,
    z_max: f64,
    n: usize,
) -> Result<f64, MimamsaError> {
    integrate_ln1pz(params, z_max, n, |_| 1.0, "age_of_universe")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_planck_is_flat() {
        assert!(CosmologicalParameters::planck2018().is_flat());
    }

    #[test]
    fn test_non_flat_universe() {
        let mut params = CosmologicalParameters::planck2018();
        params.omega_k = 0.1;
        assert!(!params.is_flat());
    }

    #[test]
    fn test_hubble_at_z0() {
        let params = CosmologicalParameters::planck2018();
        let h = hubble_parameter(&params, 0.0).unwrap();
        let h0_si = params.h0 / MPC_IN_KM;
        // At z=0, H(0) should ≈ H₀ (within numerical precision of density sum)
        assert!((h - h0_si).abs() / h0_si < 0.01);
    }

    #[test]
    fn test_hubble_increases_with_z() {
        let params = CosmologicalParameters::planck2018();
        let h0 = hubble_parameter(&params, 0.0).unwrap();
        let h1 = hubble_parameter(&params, 1.0).unwrap();
        let h10 = hubble_parameter(&params, 10.0).unwrap();
        assert!(h1 > h0);
        assert!(h10 > h1);
    }

    #[test]
    fn test_deceleration_parameter() {
        let params = CosmologicalParameters::planck2018();
        let q = deceleration_parameter_now(&params).unwrap();
        // q₀ < 0 means accelerating expansion (dark energy dominated)
        assert!(q < 0.0);
    }

    #[test]
    fn test_age_of_universe() {
        let params = CosmologicalParameters::planck2018();
        let age_s = age_of_universe(&params, 1100.0, 10000).unwrap();
        let age_gyr = age_s / GYR_S;
        // Should be ~13.8 Gyr
        assert!(age_gyr > 13.0 && age_gyr < 14.5);
    }

    const GYR_S: f64 = 365.25 * 24.0 * 3600.0 * 1e9;

    #[test]
    fn test_age_reference_value() {
        // Independent stdlib-Python quadrature: 13.790356 Gyr since z = 1100
        // (13.79072 Gyr from the Big Bang). The 1.0.0 linear-z trapezoid gave
        // 13.8119 Gyr at n = 10 000.
        let params = CosmologicalParameters::planck2018();
        let age = age_of_universe(&params, 1100.0, 10_000).unwrap() / GYR_S;
        assert!((age - 13.790_356).abs() < 1e-5, "age = {age} Gyr");
        // Linear-z trapezoid at n = 100 was off by a factor ~5.8; Simpson in
        // ln(1+z) is converged to 1e-7 already.
        let coarse = age_of_universe(&params, 1100.0, 100).unwrap() / GYR_S;
        assert!((coarse / age - 1.0).abs() < 1e-7, "coarse = {coarse}");
    }

    #[test]
    fn test_age_matter_only_closed_form() {
        // Einstein-de Sitter: t = (2/3H₀)(1 − (1+z)^(-3/2)).
        let eds = CosmologicalParameters {
            h0: 70.0,
            omega_m: 1.0,
            omega_r: 0.0,
            omega_lambda: 0.0,
            omega_k: 0.0,
        };
        let z: f64 = 1000.0;
        let h0 = 70.0 / MPC_IN_KM;
        let exact = 2.0 / (3.0 * h0) * (1.0 - (1.0 + z).powf(-1.5));
        let t = age_of_universe(&eds, z, 2000).unwrap();
        assert!((t / exact - 1.0).abs() < 1e-10, "{t} vs {exact}");
    }

    #[test]
    fn test_age_zero_steps_and_unphysical_z_rejected() {
        let params = CosmologicalParameters::planck2018();
        assert!(age_of_universe(&params, 1100.0, 0).is_err());
        assert!(age_of_universe(&params, -1.0, 10).is_err());
        assert!(age_of_universe(&params, -2.0, 10).is_err());
        assert_eq!(age_of_universe(&params, 0.0, 10).unwrap(), 0.0);
    }

    #[test]
    fn test_is_flat_detects_consistent_curvature() {
        let open = CosmologicalParameters {
            h0: 70.0,
            omega_m: 0.3,
            omega_r: 0.0,
            omega_lambda: 0.6,
            omega_k: 0.1,
        };
        assert!(!open.is_flat());
        let flat = CosmologicalParameters {
            omega_k: 0.0,
            omega_lambda: 0.7,
            ..open
        };
        assert!(flat.is_flat());
    }

    #[test]
    fn test_invalid_parameters_rejected() {
        let mut p = CosmologicalParameters::planck2018();
        p.omega_m = f64::NAN;
        assert!(matches!(
            hubble_parameter(&p, 0.0),
            Err(MimamsaError::InvalidCosmology(_))
        ));
        let mut p = CosmologicalParameters::planck2018();
        p.h0 = -67.4;
        assert!(hubble_parameter(&p, 0.0).is_err());
        assert!(deceleration_parameter_now(&p).is_err());
        assert!(hubble_parameter(&CosmologicalParameters::planck2018(), -1.5).is_err());
    }

    #[test]
    fn test_hubble_parameter_de_sitter_limit() {
        // z = −1 (a → ∞): H → H₀√Ω_Λ.
        let p = CosmologicalParameters::planck2018();
        let h = hubble_parameter(&p, -1.0).unwrap();
        assert!((h / (p.h0 / MPC_IN_KM * p.omega_lambda.sqrt()) - 1.0).abs() < 1e-14);
    }

    #[test]
    fn test_hubble_parameter_bounce_rejected() {
        // Closed, Λ-dominated universe: E² < 0 in a range of z.
        let p = CosmologicalParameters {
            h0: 70.0,
            omega_m: 0.01,
            omega_r: 0.0,
            omega_lambda: 1.79,
            omega_k: -0.8,
        };
        assert!(hubble_parameter(&p, 2.0).is_err());
    }

    #[test]
    fn test_critical_density_today() {
        let h0_si = H0_KM_S_MPC / MPC_IN_KM;
        let rho_c = critical_density(h0_si).unwrap();
        // ρ_c ≈ 9.47e-27 kg/m³
        assert!(rho_c > 8e-27 && rho_c < 1.1e-26);
    }
}
