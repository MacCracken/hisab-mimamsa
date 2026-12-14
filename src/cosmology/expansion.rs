//! Cosmic expansion — scale factor, distances, horizons.

use super::friedmann::{
    CosmologicalParameters, MPC_IN_KM, integrate_ln1pz, require_physical_redshift,
};

use crate::error::{MimamsaError, ensure_finite, require_finite};
use tracing::{instrument, warn};

/// Comoving (line-of-sight) distance to redshift z, in metres.
/// d_C = c ∫₀ᶻ dz'/H(z')
///
/// Composite Simpson in ln(1+z) with `n ≥ 1` steps; n = 100 is accurate to
/// ~10⁻⁷ up to z = 1100. Returns an error for n = 0 or z ≤ −1.
#[instrument(level = "debug", skip(params))]
pub fn comoving_distance(
    params: &CosmologicalParameters,
    z: f64,
    n: usize,
) -> Result<f64, MimamsaError> {
    let integral = integrate_ln1pz(params, z, n, |one_plus_z| one_plus_z, "comoving_distance")?;
    ensure_finite(crate::constants::C * integral, "comoving_distance")
}

/// Transverse comoving distance d_M to redshift z, in metres (Hogg 1999, Eq. 16).
///
/// With d_H = c/H₀ and the line-of-sight distance d_C:
/// - Ω_k > 0: d_M = d_H/√Ω_k · sinh(√Ω_k d_C/d_H)
/// - Ω_k = 0: d_M = d_C
/// - Ω_k < 0: d_M = d_H/√|Ω_k| · sin(√|Ω_k| d_C/d_H)
///
/// Equal to [`comoving_distance`] in a flat universe.
#[instrument(level = "debug", skip(params))]
pub fn transverse_comoving_distance(
    params: &CosmologicalParameters,
    z: f64,
    n: usize,
) -> Result<f64, MimamsaError> {
    let d_c = comoving_distance(params, z, n)?;
    let ok = params.omega_k;
    if ok == 0.0 {
        return Ok(d_c);
    }
    let d_h = hubble_distance(params)?;
    let k = ok.abs().sqrt();
    let x = k * d_c / d_h;
    let d_m = if ok > 0.0 {
        d_h / k * x.sinh()
    } else {
        d_h / k * x.sin()
    };
    ensure_finite(d_m, "transverse_comoving_distance")
}

/// Luminosity distance: d_L = (1+z) d_M, in metres.
///
/// Uses the transverse comoving distance, so curvature (Ω_k ≠ 0) is included.
#[instrument(level = "debug", skip(params))]
pub fn luminosity_distance(
    params: &CosmologicalParameters,
    z: f64,
    n: usize,
) -> Result<f64, MimamsaError> {
    require_finite(z, "luminosity_distance")?;
    ensure_finite(
        (1.0 + z) * transverse_comoving_distance(params, z, n)?,
        "luminosity_distance",
    )
}

/// Angular diameter distance: d_A = d_M / (1+z), in metres.
///
/// Uses the transverse comoving distance, so curvature (Ω_k ≠ 0) is included.
#[instrument(level = "debug", skip(params))]
pub fn angular_diameter_distance(
    params: &CosmologicalParameters,
    z: f64,
    n: usize,
) -> Result<f64, MimamsaError> {
    require_finite(z, "angular_diameter_distance")?;
    ensure_finite(
        transverse_comoving_distance(params, z, n)? / (1.0 + z),
        "angular_diameter_distance",
    )
}

/// Lookback time to redshift z, in seconds.
/// t_lb = ∫₀ᶻ dz'/((1+z')H(z'))
///
/// Composite Simpson in ln(1+z) with `n ≥ 1` steps. Returns an error for
/// n = 0 or z ≤ −1.
#[instrument(level = "debug", skip(params))]
pub fn lookback_time(
    params: &CosmologicalParameters,
    z: f64,
    n: usize,
) -> Result<f64, MimamsaError> {
    integrate_ln1pz(params, z, n, |_| 1.0, "lookback_time")
}

/// Hubble distance: d_H = c/H₀, in metres. Requires h0 > 0.
#[inline]
pub fn hubble_distance(params: &CosmologicalParameters) -> Result<f64, MimamsaError> {
    require_finite(params.h0, "hubble_distance")?;
    params.validate("hubble_distance")?;
    let c = crate::constants::C;
    let h0_si = params.h0 / MPC_IN_KM;
    ensure_finite(c / h0_si, "hubble_distance")
}

/// Scale factor a(z) = 1/(1+z), for z > −1.
#[inline]
pub fn scale_factor(z: f64) -> Result<f64, MimamsaError> {
    require_physical_redshift(z, "scale_factor")?;
    ensure_finite(1.0 / (1.0 + z), "scale_factor")
}

/// Redshift from scale factor: z = 1/a - 1, for a > 0.
#[inline]
pub fn redshift_from_scale_factor(a: f64) -> Result<f64, MimamsaError> {
    require_finite(a, "redshift_from_scale_factor")?;
    if a <= 0.0 {
        warn!(
            a,
            "redshift_from_scale_factor: scale factor must be positive"
        );
        return Err(MimamsaError::InvalidCosmology(format!(
            "redshift_from_scale_factor: scale factor must be positive (got {a})"
        )));
    }
    ensure_finite(1.0 / a - 1.0, "redshift_from_scale_factor")
}

/// CMB temperature at redshift z ≥ −1: T(z) = T₀(1+z).
/// T₀ = 2.7255 K (COBE/FIRAS).
#[inline]
pub fn cmb_temperature(z: f64) -> Result<f64, MimamsaError> {
    require_physical_redshift(z, "cmb_temperature")?;
    ensure_finite(2.7255 * (1.0 + z), "cmb_temperature")
}

#[cfg(test)]
mod tests {
    use super::*;

    const GYR_S: f64 = 365.25 * 24.0 * 3600.0 * 1e9;
    const MPC_M: f64 = 3.085_677_581e22;
    /// 1 Gpc in meters (1 Gpc = 1e3 Mpc).
    const GPC_M: f64 = 1e3 * MPC_M;

    #[test]
    fn test_scale_factor_now() {
        assert!((scale_factor(0.0).unwrap() - 1.0).abs() < 1e-15);
    }

    #[test]
    fn test_scale_factor_cmb() {
        // CMB at z ≈ 1100: a ≈ 9.1e-4
        let a = scale_factor(1100.0).unwrap();
        assert!(a > 8e-4 && a < 1e-3);
    }

    #[test]
    fn test_cmb_temperature_now() {
        assert!((cmb_temperature(0.0).unwrap() - 2.7255).abs() < 1e-4);
    }

    #[test]
    fn test_cmb_temperature_decoupling() {
        // At z ≈ 1100: T ≈ 3000 K
        let t = cmb_temperature(1100.0).unwrap();
        assert!(t > 2900.0 && t < 3100.0);
    }

    #[test]
    fn test_comoving_distance_z1() {
        let params = CosmologicalParameters::planck2018();
        let d = comoving_distance(&params, 1.0, 1000).unwrap();
        let d_gpc = d / (GPC_M);
        // z=1: ~3.3 Gpc comoving
        assert!(d_gpc > 3.0 && d_gpc < 3.6);
    }

    #[test]
    fn test_angular_diameter_distance_turnover() {
        // Angular diameter distance has a maximum around z ≈ 1.6
        let params = CosmologicalParameters::planck2018();
        let d1 = angular_diameter_distance(&params, 1.0, 1000).unwrap();
        let d2 = angular_diameter_distance(&params, 1.6, 1000).unwrap();
        let d3 = angular_diameter_distance(&params, 3.0, 1000).unwrap();
        // d2 near maximum: exceeds both d1 (pre-peak) and d3 (post-peak)
        assert!(d2 > d1);
        assert!(d2 > d3);
    }

    #[test]
    fn test_hubble_distance() {
        let params = CosmologicalParameters::planck2018();
        let dh = hubble_distance(&params).unwrap();
        let dh_gpc = dh / (GPC_M);
        // d_H ≈ 4.4 Gpc
        assert!(dh_gpc > 4.0 && dh_gpc < 5.0);
    }

    #[test]
    fn test_lookback_time_z1() {
        let params = CosmologicalParameters::planck2018();
        let t = lookback_time(&params, 1.0, 1000).unwrap();
        let t_gyr = t / GYR_S;
        // z=1: lookback ≈ 7.9 Gyr
        assert!(t_gyr > 7.0 && t_gyr < 8.5);
    }

    #[test]
    fn test_comoving_distance_reference_value() {
        // Independent stdlib-Python quadrature: χ(z=1) = 3400.94 Mpc (Planck 2018).
        let params = CosmologicalParameters::planck2018();
        let d = comoving_distance(&params, 1.0, 100).unwrap() / MPC_M;
        assert!((d - 3400.938).abs() < 1e-2, "χ(1) = {d} Mpc");
    }

    #[test]
    fn test_open_universe_matches_mattig() {
        // Ω_m = 0.3, Ω_k = 0.7, Λ = 0: Mattig's closed form
        // d_L = (d_H/q₀²)[q₀z + (q₀ − 1)(√(1 + 2q₀z) − 1)], q₀ = Ω_m/2.
        let p = CosmologicalParameters {
            h0: 70.0,
            omega_m: 0.3,
            omega_r: 0.0,
            omega_lambda: 0.0,
            omega_k: 0.7,
        };
        let d_h = hubble_distance(&p).unwrap();
        for z in [0.5, 2.0, 10.0] {
            let q0: f64 = 0.15;
            let mattig =
                d_h / (q0 * q0) * (q0 * z + (q0 - 1.0) * ((1.0 + 2.0 * q0 * z).sqrt() - 1.0));
            let d_l = luminosity_distance(&p, z, 400).unwrap();
            assert!(
                (d_l / mattig - 1.0).abs() < 1e-9,
                "z={z}: {d_l} vs {mattig}"
            );
            // d_C alone (the 1.0.0 result) is wrong by several percent here.
            let d_c = comoving_distance(&p, z, 400).unwrap();
            assert!(((1.0 + z) * d_c / mattig - 1.0).abs() > 1e-3);
        }
    }

    #[test]
    fn test_closed_universe_transverse_shorter() {
        let p = CosmologicalParameters {
            h0: 70.0,
            omega_m: 1.3,
            omega_r: 0.0,
            omega_lambda: 0.0,
            omega_k: -0.3,
        };
        let d_c = comoving_distance(&p, 2.0, 200).unwrap();
        let d_m = transverse_comoving_distance(&p, 2.0, 200).unwrap();
        assert!(d_m < d_c);
        let flat = CosmologicalParameters::planck2018();
        assert_eq!(
            transverse_comoving_distance(&flat, 2.0, 200).unwrap(),
            comoving_distance(&flat, 2.0, 200).unwrap()
        );
    }

    #[test]
    fn test_unphysical_inputs_rejected() {
        let params = CosmologicalParameters::planck2018();
        assert!(comoving_distance(&params, 1.0, 0).is_err());
        assert!(lookback_time(&params, 1.0, 0).is_err());
        assert!(comoving_distance(&params, -1.0, 10).is_err());
        assert!(scale_factor(-2.0).is_err());
        assert!(scale_factor(-1.0).is_err());
        assert!(redshift_from_scale_factor(0.0).is_err());
        assert!(redshift_from_scale_factor(-0.5).is_err());
        assert!(cmb_temperature(-1.5).is_err());
        let mut p = params;
        p.h0 = 0.0;
        assert!(hubble_distance(&p).is_err());
    }

    #[test]
    fn test_roundtrip_scale_factor_redshift() {
        let z = 2.5;
        let a = scale_factor(z).unwrap();
        let z2 = redshift_from_scale_factor(a).unwrap();
        assert!((z - z2).abs() < 1e-12);
    }
}
