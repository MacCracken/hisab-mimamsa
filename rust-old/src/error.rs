//! Error types for hisab-mimamsa.

use thiserror::Error;

/// Errors that can occur in theoretical physics computations.
#[derive(Debug, Error)]
#[non_exhaustive]
pub enum MimamsaError {
    /// Invalid metric signature or degenerate metric tensor.
    #[error("invalid metric: {0}")]
    InvalidMetric(String),

    /// Coordinate singularity encountered (e.g., r = 0, r = r_s).
    #[error("coordinate singularity at {location}: {detail}")]
    Singularity { location: String, detail: String },

    /// Velocity exceeds speed of light.
    #[error("superluminal velocity: {v} > c")]
    Superluminal { v: f64 },

    /// Negative energy density in classical regime.
    #[error("negative energy density: {rho}")]
    NegativeEnergy { rho: f64 },

    /// Divergent computation (renormalization needed or failed).
    #[error("divergence in {context}: {detail}")]
    Divergence { context: String, detail: String },

    /// Numerical computation failed to converge.
    #[error("convergence failure after {iterations} iterations: {detail}")]
    ConvergenceFailed { iterations: usize, detail: String },

    /// Invalid cosmological parameters.
    #[error("invalid cosmological parameter: {0}")]
    InvalidCosmology(String),

    /// Generic computation error.
    #[error("computation error: {0}")]
    Computation(String),

    /// Non-finite input (NaN or ±Infinity).
    #[error("non-finite input in {context}: {value}")]
    NonFinite { context: &'static str, value: f64 },
}

/// Validate that a single f64 input is finite. Returns `NonFinite` error if not.
#[inline]
pub fn require_finite(value: f64, context: &'static str) -> Result<(), MimamsaError> {
    if value.is_finite() {
        Ok(())
    } else {
        Err(MimamsaError::NonFinite { context, value })
    }
}

/// Validate that all f64 inputs are finite.
#[inline]
pub fn require_all_finite(values: &[f64], context: &'static str) -> Result<(), MimamsaError> {
    for &v in values {
        require_finite(v, context)?;
    }
    Ok(())
}

/// Validate that an input is finite and strictly positive.
///
/// `name` is the parameter name used in the error message.
#[inline]
pub(crate) fn require_positive(
    value: f64,
    name: &'static str,
    context: &'static str,
) -> Result<(), MimamsaError> {
    require_finite(value, context)?;
    if value > 0.0 {
        Ok(())
    } else {
        Err(domain_error(value, name, "positive", context))
    }
}

/// Validate that an input is finite and non-negative.
///
/// `name` is the parameter name used in the error message.
#[inline]
pub(crate) fn require_non_negative(
    value: f64,
    name: &'static str,
    context: &'static str,
) -> Result<(), MimamsaError> {
    require_finite(value, context)?;
    if value >= 0.0 {
        Ok(())
    } else {
        Err(domain_error(value, name, "non-negative", context))
    }
}

#[cold]
fn domain_error(
    value: f64,
    name: &'static str,
    requirement: &'static str,
    context: &'static str,
) -> MimamsaError {
    tracing::warn!(value, name, context, "input must be {requirement}");
    MimamsaError::Computation(format!(
        "{context}: {name} must be {requirement} (got {value})"
    ))
}

/// Validate that a computed result is finite (catches overflow, 0/0, etc.).
#[inline]
pub fn ensure_finite(value: f64, context: &'static str) -> Result<f64, MimamsaError> {
    if value.is_finite() {
        Ok(value)
    } else {
        Err(MimamsaError::Computation(format!(
            "{context}: result is {value}"
        )))
    }
}

/// Validate that a Complex input has finite real and imaginary parts.
#[inline]
pub fn require_finite_complex(
    z: &hisab::Complex,
    context: &'static str,
) -> Result<(), MimamsaError> {
    if z.re.is_finite() && z.im.is_finite() {
        Ok(())
    } else {
        let bad = if !z.re.is_finite() { z.re } else { z.im };
        Err(MimamsaError::NonFinite {
            context,
            value: bad,
        })
    }
}

/// Validate that a computed Complex result has finite components.
#[inline]
pub fn ensure_finite_complex(
    z: hisab::Complex,
    context: &'static str,
) -> Result<hisab::Complex, MimamsaError> {
    if z.re.is_finite() && z.im.is_finite() {
        Ok(z)
    } else {
        Err(MimamsaError::Computation(format!(
            "{context}: result has non-finite component ({z})"
        )))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_ensure_finite_nan() {
        assert!(ensure_finite(f64::NAN, "test").is_err());
    }

    #[test]
    fn test_ensure_finite_inf() {
        assert!(ensure_finite(f64::INFINITY, "test").is_err());
    }

    #[test]
    fn test_require_finite_complex_nan_re() {
        let z = hisab::Complex::new(f64::NAN, 1.0);
        assert!(require_finite_complex(&z, "test").is_err());
    }

    #[test]
    fn test_require_finite_complex_nan_im() {
        let z = hisab::Complex::new(1.0, f64::INFINITY);
        assert!(require_finite_complex(&z, "test").is_err());
    }

    #[test]
    fn test_require_positive() {
        assert!(require_positive(1.0, "x", "test").is_ok());
        assert!(require_positive(0.0, "x", "test").is_err());
        assert!(require_positive(-0.0, "x", "test").is_err());
        assert!(require_positive(-1.0, "x", "test").is_err());
        assert!(matches!(
            require_positive(f64::NAN, "x", "test"),
            Err(MimamsaError::NonFinite { .. })
        ));
        let msg = require_positive(-2.0, "mass_kg", "ctx")
            .unwrap_err()
            .to_string();
        assert!(msg.contains("mass_kg must be positive"), "{msg}");
    }

    #[test]
    fn test_require_non_negative() {
        assert!(require_non_negative(0.0, "x", "test").is_ok());
        assert!(require_non_negative(-0.0, "x", "test").is_ok());
        assert!(require_non_negative(2.0, "x", "test").is_ok());
        assert!(require_non_negative(-1e-300, "x", "test").is_err());
        assert!(require_non_negative(f64::INFINITY, "x", "test").is_err());
    }

    #[test]
    fn test_ensure_finite_complex_nan() {
        let z = hisab::Complex::new(f64::NAN, 0.0);
        assert!(ensure_finite_complex(z, "test").is_err());
    }
}
