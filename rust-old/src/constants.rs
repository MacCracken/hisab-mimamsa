//! Fundamental physical constants used throughout hisab-mimamsa.
//!
//! SI constants in SI units; particle-physics constants in GeV (natural units).
//! Sources: CODATA 2022 (α, mₑ), CODATA 2018 (others), PDG 2020 (α_s, M_Z).
//! The SI-defining constants (c, ℏ, k_B, e) are exact.

/// Speed of light in vacuum (m/s).
pub const C: f64 = 299_792_458.0;

/// Speed of light squared (m²/s²).
pub const C2: f64 = C * C;

/// Gravitational constant G (m³ kg⁻¹ s⁻²).
pub const G: f64 = 6.674_30e-11;

/// Planck's reduced constant ℏ (J·s).
pub const HBAR: f64 = 1.054_571_817e-34;

/// Boltzmann constant k_B (J/K).
pub const K_B: f64 = 1.380_649e-23;

// ── QFT constants ────────────────────────────────────────────────────────

/// Fine structure constant α (dimensionless). CODATA 2022.
pub const ALPHA: f64 = 7.297_352_564_3e-3;

/// Strong coupling constant α_s at M_Z (dimensionless). PDG 2020.
pub const ALPHA_S_MZ: f64 = 0.1179;

/// Z boson mass (GeV/c²). PDG 2020.
pub const M_Z_GEV: f64 = 91.1876;

/// Electron mass (GeV/c²). CODATA 2022.
pub const M_ELECTRON_GEV: f64 = 0.000_510_998_950_69;

/// Muon mass (GeV/c²). CODATA 2018.
pub const M_MUON_GEV: f64 = 0.105_658_375_5;

/// Elementary charge (C). CODATA 2018.
pub const E_CHARGE: f64 = 1.602_176_634e-19;

/// Conversion factor: 1 GeV in Joules.
pub const GEV_TO_JOULES: f64 = 1.602_176_634e-10;

/// (ℏc)² in GeV²·fm² — converts a natural-unit cross-section (GeV⁻²) to fm².
///
/// Before 1.0.1 this held the GeV²·mb value (0.3894), ten times too large
/// for the documented unit; use [`HBAR_C_SQ_GEV2_MB`] for millibarns.
pub const HBAR_C_SQ_GEV2_FM2: f64 = 0.038_937_937_217;

/// (ℏc)² in GeV²·mb — converts a natural-unit cross-section (GeV⁻²) to millibarns.
pub const HBAR_C_SQ_GEV2_MB: f64 = 0.389_379_372_17;

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn hbar_c_squared_matches_exact_si_values() {
        // ℏc from the exact SI definitions of h, c and e: 0.197 326 980 459… GeV·fm.
        // (HBAR is CODATA's 10-digit rounding of h/2π, 6e-10 low.)
        let hbar_exact = 6.626_070_15e-34 / (2.0 * std::f64::consts::PI);
        assert!((HBAR / hbar_exact - 1.0).abs() < 1e-9);
        let hbar_c_gev_fm = hbar_exact * C / GEV_TO_JOULES * 1e15;
        let exact = hbar_c_gev_fm * hbar_c_gev_fm;
        assert!((HBAR_C_SQ_GEV2_FM2 / exact - 1.0).abs() < 1e-9);
        // 1 fm² = 10 mb.
        assert!((HBAR_C_SQ_GEV2_MB / (10.0 * exact) - 1.0).abs() < 1e-9);
    }

    #[test]
    fn gev_to_joules_is_elementary_charge_times_1e9() {
        assert!((GEV_TO_JOULES / (E_CHARGE * 1e9) - 1.0).abs() < 1e-15);
    }
}
