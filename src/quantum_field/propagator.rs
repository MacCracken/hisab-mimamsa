//! Free-field propagators in momentum and position space.
//!
//! Provides the Feynman propagator for scalar (Klein-Gordon), fermion (Dirac),
//! and gauge boson fields. All momentum-space propagators are algebraic expressions
//! in `hisab::Complex`.

use hisab::Complex;
use tracing::{instrument, warn};

use crate::error::{MimamsaError, ensure_finite_complex, require_finite};

use super::FourMomentum;

/// Default Feynman iε regulator (small positive number).
pub const DEFAULT_EPSILON: f64 = 1e-10;

/// Scalar (Klein-Gordon) propagator in momentum space.
///
/// Δ_F(p) = i / (p² - m² + iε)
///
/// # Arguments
/// * `p` — Four-momentum.
/// * `mass_gev` — Particle mass in GeV (natural units).
/// * `epsilon` — Feynman iε regulator (small positive, e.g. [`DEFAULT_EPSILON`]).
#[instrument(level = "trace", skip(p))]
#[inline]
pub fn scalar_propagator(
    p: &FourMomentum,
    mass_gev: f64,
    epsilon: f64,
) -> Result<Complex, MimamsaError> {
    require_finite(mass_gev, "scalar_propagator")?;
    require_finite(epsilon, "scalar_propagator")?;
    if epsilon <= 0.0 {
        warn!(epsilon, "scalar_propagator: epsilon must be positive");
        return Err(MimamsaError::Computation(
            "scalar_propagator: epsilon must be positive".to_string(),
        ));
    }
    let p2 = p.invariant_mass_sq()?;
    let denom = Complex::new(p2 - mass_gev * mass_gev, epsilon);
    let i = Complex::new(0.0, 1.0);
    ensure_finite_complex(i / denom, "scalar_propagator")
}

/// Fermion (Dirac) propagator scalar factor in momentum space.
///
/// Returns the scalar denominator factor i / (p² - m² + iε).
/// The full spinor structure S_F(p) = i(p̸ + m) / (p² - m² + iε) requires
/// gamma matrices; this returns the scalar piece. Multiply by (p̸ + m) in
/// spinor space for the complete propagator.
#[instrument(level = "trace", skip(p))]
#[inline]
pub fn fermion_propagator_scalar(
    p: &FourMomentum,
    mass_gev: f64,
    epsilon: f64,
) -> Result<Complex, MimamsaError> {
    // Scalar structure is identical to Klein-Gordon
    scalar_propagator(p, mass_gev, epsilon)
}

/// Gauge boson (photon) propagator in Feynman gauge.
///
/// D_F^μν(k) = -i g^μν / (k² + iε)
///
/// Returns the scalar factor -i / (k² + iε); the metric tensor g^μν is implicit.
/// Massless (m = 0).
#[instrument(level = "trace", skip(k))]
#[inline]
pub fn gauge_boson_propagator(k: &FourMomentum, epsilon: f64) -> Result<Complex, MimamsaError> {
    require_finite(epsilon, "gauge_boson_propagator")?;
    if epsilon <= 0.0 {
        warn!(epsilon, "gauge_boson_propagator: epsilon must be positive");
        return Err(MimamsaError::Computation(
            "gauge_boson_propagator: epsilon must be positive".to_string(),
        ));
    }
    let k2 = k.invariant_mass_sq()?;
    let denom = Complex::new(k2, epsilon);
    let neg_i = Complex::new(0.0, -1.0);
    ensure_finite_complex(neg_i / denom, "gauge_boson_propagator")
}

/// Scalar Feynman propagator at zero spatial separation, as a function of time.
///
/// Δ_F(t) = ∫_{−Λ}^{Λ} dE/(2π) · e^{−iEt} · i/(E² − m² + i0⁺)
///
/// with energy cutoff Λ = `e_max`. The iε limit is taken analytically
/// (Sokhotski–Plemelj): the on-shell poles at E = ±m give the real part
/// cos(mt)/(2m) exactly, and the principal value is computed as
///
/// PV∫ cos(Et)/(E² − m²) dE = ∫ [cos(Et) − cos(mt)]/(E² − m²) dE + cos(mt)·ln((Λ−m)/(Λ+m))/m,
///
/// whose first integrand is smooth (the pole is removed analytically, without
/// cancellation) and is integrated with an `n_points`-node midpoint rule on [0, Λ].
///
/// As Λ → ∞ the result tends to the exact e^{−im|t|}/(2m). The cutoff leaves an
/// error of O(1/(Λ²|t|)) in the imaginary part (−1/(πΛ) at t = 0); the
/// quadrature needs n_points ≫ Λ|t|.
///
/// Before 1.0.1 this was a Riemann sum with ε = 10⁻¹⁰, far below the grid
/// spacing, so the pole contribution was lost and the result was wrong at O(1)
/// (e.g. −2.66i instead of 0.4975 − 0.0499i for m = 1, t = 0.1, n = 256, Λ = 50).
///
/// # Arguments
/// * `mass_gev` — Particle mass in GeV (> 0).
/// * `time_separation` — Temporal separation in natural units (1/GeV).
/// * `n_points` — Number of quadrature nodes (≥ 1).
/// * `e_max` — Energy cutoff Λ in GeV (> `mass_gev`).
#[instrument(level = "debug")]
pub fn scalar_propagator_position_space(
    mass_gev: f64,
    time_separation: f64,
    n_points: usize,
    e_max: f64,
) -> Result<Complex, MimamsaError> {
    require_finite(mass_gev, "scalar_propagator_position_space")?;
    require_finite(time_separation, "scalar_propagator_position_space")?;
    require_finite(e_max, "scalar_propagator_position_space")?;

    if n_points == 0 {
        warn!("scalar_propagator_position_space: n_points must be at least 1");
        return Err(MimamsaError::Computation(
            "scalar_propagator_position_space: n_points must be at least 1".to_string(),
        ));
    }
    if mass_gev <= 0.0 {
        warn!(
            mass_gev,
            "scalar_propagator_position_space: mass must be positive"
        );
        return Err(MimamsaError::Computation(
            "scalar_propagator_position_space: mass must be positive \
             (the massless propagator diverges at zero separation)"
                .to_string(),
        ));
    }
    if e_max <= mass_gev {
        warn!(
            e_max,
            mass_gev, "scalar_propagator_position_space: e_max must exceed the mass"
        );
        return Err(MimamsaError::Computation(
            "scalar_propagator_position_space: e_max must exceed mass_gev".to_string(),
        ));
    }

    let m = mass_gev;
    let t = time_separation;
    let half_t = 0.5 * t;
    // sin(x t/2)/x, with its limit t/2 at x = 0.
    let sin_half_over = |x: f64| {
        if x == 0.0 {
            half_t
        } else {
            (x * half_t).sin() / x
        }
    };

    // [cos(Et) − cos(mt)]/(E² − m²) = −2 sin((E+m)t/2) sin((E−m)t/2) / ((E−m)(E+m)).
    let de = e_max / n_points as f64;
    let mut regular = 0.0;
    for k in 0..n_points {
        let e = (k as f64 + 0.5) * de;
        regular += -2.0 * ((e + m) * half_t).sin() * sin_half_over(e - m) / (e + m);
    }
    // Even integrand: ∫_{−Λ}^{Λ} = 2∫_0^Λ.
    let regular = 2.0 * regular * de;

    let cos_mt = (m * t).cos();
    let principal_value = regular + cos_mt * ((e_max - m) / (e_max + m)).ln() / m;
    let result = Complex::new(
        cos_mt / (2.0 * m),
        principal_value / (2.0 * std::f64::consts::PI),
    );
    ensure_finite_complex(result, "scalar_propagator_position_space")
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::constants::M_ELECTRON_GEV;

    #[test]
    fn test_scalar_propagator_on_shell_large() {
        // On-shell: p² ≈ m² → denominator ≈ iε → large magnitude
        let m = M_ELECTRON_GEV;
        let p = FourMomentum::new(m, 0.0, 0.0, 0.0).unwrap();
        let prop = scalar_propagator(&p, m, DEFAULT_EPSILON).unwrap();
        // |Δ| ≈ 1/ε = 1e10
        assert!(prop.abs() > 1e8);
    }

    #[test]
    fn test_scalar_propagator_off_shell_small() {
        // Far off-shell: p² >> m² → small propagator
        let m = M_ELECTRON_GEV;
        let p = FourMomentum::new(100.0, 0.0, 0.0, 0.0).unwrap();
        let prop = scalar_propagator(&p, m, DEFAULT_EPSILON).unwrap();
        // |Δ| ≈ 1/p² ≈ 1e-4
        assert!(prop.abs() < 0.01);
    }

    #[test]
    fn test_gauge_boson_propagator_massless() {
        // Photon propagator: -i/(k² + iε)
        let k = FourMomentum::new(10.0, 5.0, 0.0, 0.0).unwrap();
        let prop = gauge_boson_propagator(&k, DEFAULT_EPSILON).unwrap();
        // k² = 100 - 25 = 75, |D| ≈ 1/75
        assert!((prop.abs() - 1.0 / 75.0).abs() < 1e-4);
    }

    #[test]
    fn test_propagator_symmetry() {
        // Δ(p) = Δ(-p) for scalar field
        let m = 1.0;
        let p = FourMomentum::new(5.0, 3.0, 1.0, 2.0).unwrap();
        let neg_p = FourMomentum::new(-5.0, -3.0, -1.0, -2.0).unwrap();
        let d1 = scalar_propagator(&p, m, DEFAULT_EPSILON).unwrap();
        let d2 = scalar_propagator(&neg_p, m, DEFAULT_EPSILON).unwrap();
        assert!((d1.re - d2.re).abs() < 1e-12);
        assert!((d1.im - d2.im).abs() < 1e-12);
    }

    #[test]
    fn test_propagator_nan_rejected() {
        let p = FourMomentum::new(1.0, 0.0, 0.0, 0.0).unwrap();
        assert!(scalar_propagator(&p, f64::NAN, DEFAULT_EPSILON).is_err());
    }

    #[test]
    fn test_epsilon_zero_rejected() {
        let p = FourMomentum::new(1.0, 0.0, 0.0, 0.0).unwrap();
        assert!(scalar_propagator(&p, 0.5, 0.0).is_err());
        assert!(scalar_propagator(&p, 0.5, -1e-10).is_err());
    }

    #[test]
    fn test_gauge_epsilon_zero_rejected() {
        let k = FourMomentum::new(10.0, 5.0, 0.0, 0.0).unwrap();
        assert!(gauge_boson_propagator(&k, 0.0).is_err());
        assert!(gauge_boson_propagator(&k, -1.0).is_err());
    }

    #[test]
    fn test_position_space_propagator_runs() {
        let result = scalar_propagator_position_space(1.0, 0.1, 256, 50.0);
        assert!(result.is_ok());
        let val = result.unwrap();
        assert!(val.re.is_finite());
        assert!(val.im.is_finite());
    }

    #[test]
    fn test_position_space_bad_n_rejected() {
        assert!(scalar_propagator_position_space(1.0, 0.1, 0, 50.0).is_err());
        // Any n ≥ 1 is accepted (no FFT, so no power-of-two requirement).
        assert!(scalar_propagator_position_space(1.0, 0.1, 100, 50.0).is_ok());
    }

    #[test]
    fn test_position_space_bad_emax_rejected() {
        assert!(scalar_propagator_position_space(1.0, 0.1, 256, 0.0).is_err());
        assert!(scalar_propagator_position_space(1.0, 0.1, 256, -1.0).is_err());
        assert!(scalar_propagator_position_space(1.0, 0.1, 256, 1.0).is_err());
    }

    #[test]
    fn test_position_space_bad_mass_rejected() {
        assert!(scalar_propagator_position_space(0.0, 0.1, 256, 50.0).is_err());
        assert!(scalar_propagator_position_space(-1.0, 0.1, 256, 50.0).is_err());
    }

    #[test]
    fn test_position_space_converges_to_exact() {
        // Exact: Δ_F(t, x = 0) = e^{−im|t|}/(2m). Values from an independent
        // Python transcription of the same quadrature.
        let cases = [
            // (m, t, n, Λ, tolerance on |Δ − exact|)
            (1.0, 1.0, 4096, 50.0, 5e-5),
            (1.0, -1.0, 4096, 50.0, 5e-5),
            (0.5, 2.0, 1 << 16, 200.0, 5e-6),
            (2.0, 3.0, 1 << 14, 1000.0, 5e-8),
        ];
        for (m, t, n, cutoff, tol) in cases {
            let got = scalar_propagator_position_space(m, t, n, cutoff).unwrap();
            let exact = Complex::from_polar(1.0 / (2.0 * m), -m * f64::abs(t));
            let err = (got - exact).abs();
            assert!(err < tol, "m={m} t={t}: {got} vs {exact} (err {err:e})");
            // The real part is exact for any cutoff above the mass.
            assert!((got.re - exact.re).abs() < 1e-12);
        }
    }

    #[test]
    fn test_position_space_equal_time_limit() {
        // t = 0: Δ = 1/(2m) − i/(πΛ) + O(m²/Λ³) at finite cutoff.
        let got = scalar_propagator_position_space(1.0, 0.0, 16, 1e4).unwrap();
        assert!((got.re - 0.5).abs() < 1e-15);
        assert!((got.im + 1.0 / (std::f64::consts::PI * 1e4)).abs() < 1e-10);
    }

    #[test]
    fn test_position_space_grid_hits_pole() {
        // Λ = 3, n = 3 has nodes 0.5, 1.5, 2.5: one exactly on the pole m = 1.5,
        // where the removable singularity takes its limit value.
        let got = scalar_propagator_position_space(1.5, 0.7, 3, 3.0).unwrap();
        assert!(got.re.is_finite() && got.im.is_finite());
    }

    #[test]
    fn test_fermion_propagator_matches_scalar() {
        let m = M_ELECTRON_GEV;
        let p = FourMomentum::new(m, 0.0, 0.0, 0.0).unwrap();
        let scalar = scalar_propagator(&p, m, DEFAULT_EPSILON).unwrap();
        let fermion = fermion_propagator_scalar(&p, m, DEFAULT_EPSILON).unwrap();
        assert!((scalar.re - fermion.re).abs() < 1e-12);
        assert!((scalar.im - fermion.im).abs() < 1e-12);
    }
}
