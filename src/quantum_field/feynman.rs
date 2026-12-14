//! Feynman diagrams — tree-level amplitudes, Mandelstam variables, cross-sections.
//!
//! Provides types for representing Feynman diagrams at tree level and functions
//! for computing amplitudes, Mandelstam invariants, and differential/total
//! cross-sections for 2→2 scattering.
//!
//! All energies/momenta in GeV (natural units, ℏ = c = 1).

use std::f64::consts::PI;

use hisab::Complex;
use serde::{Deserialize, Serialize};

use tracing::{instrument, warn};

use crate::error::{
    MimamsaError, ensure_finite, ensure_finite_complex, require_all_finite, require_finite,
};

use super::FourMomentum;
use super::propagator;

/// Classification of particles in a Feynman diagram.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[non_exhaustive]
pub enum ParticleType {
    /// Spin-0 scalar.
    Scalar,
    /// Spin-½ fermion.
    Fermion,
    /// Spin-1 photon (massless gauge boson).
    Photon,
}

/// A vertex in a Feynman diagram.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Vertex {
    /// Coupling constant at this vertex.
    pub coupling: f64,
    /// Particle types meeting at this vertex.
    pub particles: Vec<ParticleType>,
}

/// An internal line (propagator) connecting two vertices.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct InternalLine {
    /// Type of particle on this line.
    pub particle_type: ParticleType,
    /// Four-momentum flowing through the line.
    pub momentum: FourMomentum,
    /// Mass in GeV (0 for photons).
    pub mass_gev: f64,
}

/// An external line (incoming or outgoing particle).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExternalLine {
    /// Type of particle.
    pub particle_type: ParticleType,
    /// Four-momentum.
    pub momentum: FourMomentum,
    /// True if incoming, false if outgoing.
    pub incoming: bool,
}

/// A tree-level Feynman diagram (no loops).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TreeDiagram {
    /// Interaction vertices.
    pub vertices: Vec<Vertex>,
    /// Internal propagator lines.
    pub internal_lines: Vec<InternalLine>,
    /// External particle lines.
    pub external_lines: Vec<ExternalLine>,
}

impl TreeDiagram {
    /// Check four-momentum conservation: Σ p_in = Σ p_out.
    ///
    /// Returns true if every component balances to within 10⁻⁹ of the total
    /// Σ(|E| + |p_x| + |p_y| + |p_z|) over the external lines, so the check
    /// works at any energy scale (1.0.0 used an absolute 10⁻⁸ GeV). Returns an
    /// error if a momentum component is not finite.
    pub fn check_momentum_conservation(&self) -> Result<bool, MimamsaError> {
        let mut sum = [0.0_f64; 4];
        let mut scale = 0.0_f64;

        for line in &self.external_lines {
            let sign = if line.incoming { 1.0 } else { -1.0 };
            let p = &line.momentum;
            let components = [p.e, p.px, p.py, p.pz];
            require_all_finite(&components, "check_momentum_conservation")?;
            for (acc, c) in sum.iter_mut().zip(components) {
                *acc += sign * c;
                scale += c.abs();
            }
        }

        let tol = 1e-9 * scale;
        Ok(sum.iter().all(|s| s.abs() <= tol))
    }
}

/// Evaluate tree-level amplitude for a diagram.
///
/// M = (∏ vertex couplings) × (∏ propagators for internal lines).
///
/// This is a simplified evaluator: it multiplies all vertex coupling factors
/// and all internal propagators (scalar factors). For full spinor/tensor
/// structure, the caller must handle gamma matrices and polarization sums.
#[instrument(level = "trace", skip(diagram))]
pub fn tree_level_amplitude(diagram: &TreeDiagram) -> Result<Complex, MimamsaError> {
    let mut amplitude = Complex::new(1.0, 0.0);

    // Multiply vertex coupling factors
    for vertex in &diagram.vertices {
        require_finite(vertex.coupling, "tree_level_amplitude")?;
        amplitude *= vertex.coupling;
    }

    // Multiply propagators for each internal line
    for line in &diagram.internal_lines {
        let prop = match line.particle_type {
            ParticleType::Scalar | ParticleType::Fermion => propagator::scalar_propagator(
                &line.momentum,
                line.mass_gev,
                propagator::DEFAULT_EPSILON,
            )?,
            ParticleType::Photon => {
                propagator::gauge_boson_propagator(&line.momentum, propagator::DEFAULT_EPSILON)?
            }
        };
        amplitude *= prop;
    }

    ensure_finite_complex(amplitude, "tree_level_amplitude")
}

/// Mandelstam variable s = (p₁ + p₂)².
#[inline]
pub fn mandelstam_s(p1: &FourMomentum, p2: &FourMomentum) -> Result<f64, MimamsaError> {
    let total = p1.add(p2)?;
    total.invariant_mass_sq()
}

/// Mandelstam variable t = (p₁ - p₃)².
#[inline]
pub fn mandelstam_t(p1: &FourMomentum, p3: &FourMomentum) -> Result<f64, MimamsaError> {
    let diff = p1.sub(p3)?;
    diff.invariant_mass_sq()
}

/// Mandelstam variable u = (p₁ - p₄)².
#[inline]
pub fn mandelstam_u(p1: &FourMomentum, p4: &FourMomentum) -> Result<f64, MimamsaError> {
    let diff = p1.sub(p4)?;
    diff.invariant_mass_sq()
}

/// Verify the Mandelstam identity: s + t + u = Σ mᵢ².
///
/// Returns true if |s + t + u − Σm²| ≤ 10⁻⁹ (|s| + |t| + |u| + Σm²), a
/// tolerance relative to the size of the invariants (1.0.0 used
/// 10⁻⁶ (Σm² + 1), which rejected correct kinematics above s ~ 10¹⁰ GeV² and
/// accepted violations below s ~ 10⁻⁶ GeV²).
pub fn verify_mandelstam_identity(
    s: f64,
    t: f64,
    u: f64,
    masses_gev: &[f64],
) -> Result<bool, MimamsaError> {
    require_finite(s, "verify_mandelstam_identity")?;
    require_finite(t, "verify_mandelstam_identity")?;
    require_finite(u, "verify_mandelstam_identity")?;
    require_all_finite(masses_gev, "verify_mandelstam_identity")?;
    let sum_m2: f64 = masses_gev.iter().map(|m| m * m).sum();
    let lhs = s + t + u;
    let scale = s.abs() + t.abs() + u.abs() + sum_m2;
    Ok((lhs - sum_m2).abs() <= 1e-9 * scale)
}

/// Differential cross-section for 2→2 scattering.
///
/// dσ/dΩ = |M|² / (64π²s) (natural units, GeV⁻²).
///
/// Centre-of-mass frame, with equal initial and final momenta |p_f| = |p_i|
/// (elastic or massless kinematics); in general multiply by |p_f|/|p_i|.
///
/// # Arguments
/// * `amplitude_sq` — |M|² (squared matrix element).
/// * `s_mandelstam` — Center-of-mass energy squared (GeV²).
#[instrument(level = "trace")]
#[inline]
pub fn differential_cross_section_2to2(
    amplitude_sq: f64,
    s_mandelstam: f64,
) -> Result<f64, MimamsaError> {
    require_finite(amplitude_sq, "differential_cross_section_2to2")?;
    require_finite(s_mandelstam, "differential_cross_section_2to2")?;
    if amplitude_sq < 0.0 {
        warn!(amplitude_sq, "|M|² must be non-negative");
        return Err(MimamsaError::Computation(
            "differential_cross_section_2to2: |M|² must be non-negative".to_string(),
        ));
    }
    if s_mandelstam <= 0.0 {
        warn!(
            s_mandelstam,
            "differential_cross_section_2to2: s must be positive"
        );
        return Err(MimamsaError::Computation(
            "differential_cross_section_2to2: s must be positive".to_string(),
        ));
    }
    ensure_finite(
        amplitude_sq / (64.0 * PI * PI * s_mandelstam),
        "differential_cross_section_2to2",
    )
}

/// Total cross-section for 2→2 scattering with massless final state and isotropic |M|².
///
/// σ = |M|² / (16πs) (natural units, GeV⁻²).
#[instrument(level = "trace")]
#[inline]
pub fn total_cross_section_2to2_massless(
    amplitude_sq: f64,
    s_mandelstam: f64,
) -> Result<f64, MimamsaError> {
    require_finite(amplitude_sq, "total_cross_section_2to2_massless")?;
    require_finite(s_mandelstam, "total_cross_section_2to2_massless")?;
    if amplitude_sq < 0.0 {
        warn!(amplitude_sq, "|M|² must be non-negative");
        return Err(MimamsaError::Computation(
            "total_cross_section_2to2_massless: |M|² must be non-negative".to_string(),
        ));
    }
    if s_mandelstam <= 0.0 {
        warn!(
            s_mandelstam,
            "total_cross_section_2to2_massless: s must be positive"
        );
        return Err(MimamsaError::Computation(
            "total_cross_section_2to2_massless: s must be positive".to_string(),
        ));
    }
    ensure_finite(
        amplitude_sq / (16.0 * PI * s_mandelstam),
        "total_cross_section_2to2_massless",
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    fn make_2to2_momenta() -> (FourMomentum, FourMomentum, FourMomentum, FourMomentum) {
        // e+e- → μ+μ- at √s = 10 GeV, massless approximation
        let e = 5.0;
        let p1 = FourMomentum::new(e, 0.0, 0.0, e).unwrap(); // e- along z
        let p2 = FourMomentum::new(e, 0.0, 0.0, -e).unwrap(); // e+ along -z
        let p3 = FourMomentum::new(e, e, 0.0, 0.0).unwrap(); // μ- along x
        let p4 = FourMomentum::new(e, -e, 0.0, 0.0).unwrap(); // μ+ along -x
        (p1, p2, p3, p4)
    }

    #[test]
    fn test_mandelstam_s() {
        let (p1, p2, _, _) = make_2to2_momenta();
        let s = mandelstam_s(&p1, &p2).unwrap();
        // s = (2E)² = 100
        assert!((s - 100.0).abs() < 1e-8);
    }

    #[test]
    fn test_mandelstam_identity_massless() {
        let (p1, p2, p3, p4) = make_2to2_momenta();
        let s = mandelstam_s(&p1, &p2).unwrap();
        let t = mandelstam_t(&p1, &p3).unwrap();
        let u = mandelstam_u(&p1, &p4).unwrap();
        // For massless particles: s + t + u = 0
        let ok = verify_mandelstam_identity(s, t, u, &[0.0, 0.0, 0.0, 0.0]).unwrap();
        assert!(ok, "s+t+u = {}, expected 0", s + t + u);
    }

    #[test]
    fn test_momentum_conservation() {
        let (p1, p2, p3, p4) = make_2to2_momenta();
        let diagram = TreeDiagram {
            vertices: vec![],
            internal_lines: vec![],
            external_lines: vec![
                ExternalLine {
                    particle_type: ParticleType::Fermion,
                    momentum: p1,
                    incoming: true,
                },
                ExternalLine {
                    particle_type: ParticleType::Fermion,
                    momentum: p2,
                    incoming: true,
                },
                ExternalLine {
                    particle_type: ParticleType::Fermion,
                    momentum: p3,
                    incoming: false,
                },
                ExternalLine {
                    particle_type: ParticleType::Fermion,
                    momentum: p4,
                    incoming: false,
                },
            ],
        };
        assert!(diagram.check_momentum_conservation().unwrap());
    }

    #[test]
    fn test_momentum_conservation_scale_invariant() {
        // From 1 keV to 10⁶ TeV beams. At E = 1e-6 GeV a 1e-6 relative energy
        // imbalance is 1e-12 GeV, which the old absolute 1e-8 GeV tolerance
        // accepted as conserved.
        for e in [1e-6, 1.0, 5e3, 1e9] {
            let p1 = FourMomentum::new(e, 0.0, 0.0, e).unwrap();
            let p2 = FourMomentum::new(e, 0.0, 0.0, -e).unwrap();
            let c = e / 3.0_f64.sqrt();
            let p3 = FourMomentum::new(e, c, c, c).unwrap();
            let p4 = FourMomentum::new(e, -c, -c, -c).unwrap();
            let line = |momentum, incoming| ExternalLine {
                particle_type: ParticleType::Fermion,
                momentum,
                incoming,
            };
            let ok = TreeDiagram {
                vertices: vec![],
                internal_lines: vec![],
                external_lines: vec![
                    line(p1, true),
                    line(p2, true),
                    line(p3, false),
                    line(p4, false),
                ],
            };
            assert!(ok.check_momentum_conservation().unwrap(), "E = {e}");
            // A 1e-6 relative energy imbalance is a violation at every scale.
            let p4_bad = FourMomentum::new(e * (1.0 + 1e-6), -c, -c, -c).unwrap();
            let bad = TreeDiagram {
                external_lines: vec![
                    line(p1, true),
                    line(p2, true),
                    line(p3, false),
                    line(p4_bad, false),
                ],
                ..ok
            };
            assert!(!bad.check_momentum_conservation().unwrap(), "E = {e}");
        }
    }

    #[test]
    fn test_momentum_conservation_non_finite_is_error() {
        let p = FourMomentum {
            e: f64::NAN,
            px: 0.0,
            py: 0.0,
            pz: 0.0,
        };
        let d = TreeDiagram {
            vertices: vec![],
            internal_lines: vec![],
            external_lines: vec![ExternalLine {
                particle_type: ParticleType::Scalar,
                momentum: p,
                incoming: true,
            }],
        };
        assert!(d.check_momentum_conservation().is_err());
    }

    #[test]
    fn test_mandelstam_identity_scale_invariant() {
        // Massive 2→2 at s = 1e12 GeV² and at s = 1e-8 GeV².
        for s in [1e12_f64, 1e-8] {
            let m = 0.1 * s.sqrt();
            let t = -0.3 * s;
            let u = 4.0 * m * m - s - t;
            assert!(verify_mandelstam_identity(s, t, u, &[m, m, m, m]).unwrap());
            // Off by 1e-6 of s: violation.
            assert!(!verify_mandelstam_identity(s, t, u + 1e-6 * s, &[m, m, m, m]).unwrap());
        }
        assert!(verify_mandelstam_identity(1.0, -0.5, -0.5, &[f64::NAN]).is_err());
    }

    #[test]
    fn test_tree_level_amplitude_single_propagator() {
        // Single internal photon line at k² = 50
        let k = FourMomentum::new(10.0, 5.0, 3.0, 0.0).unwrap();
        let diagram = TreeDiagram {
            vertices: vec![
                Vertex {
                    coupling: 0.3,
                    particles: vec![
                        ParticleType::Fermion,
                        ParticleType::Fermion,
                        ParticleType::Photon,
                    ],
                },
                Vertex {
                    coupling: 0.3,
                    particles: vec![
                        ParticleType::Fermion,
                        ParticleType::Fermion,
                        ParticleType::Photon,
                    ],
                },
            ],
            internal_lines: vec![InternalLine {
                particle_type: ParticleType::Photon,
                momentum: k,
                mass_gev: 0.0,
            }],
            external_lines: vec![],
        };
        let amp = tree_level_amplitude(&diagram).unwrap();
        assert!(amp.abs() > 0.0);
    }

    #[test]
    fn test_cross_section_positive() {
        let sigma = total_cross_section_2to2_massless(1.0, 100.0).unwrap();
        assert!(sigma > 0.0);
    }

    #[test]
    fn test_cross_section_negative_s_rejected() {
        assert!(total_cross_section_2to2_massless(1.0, -1.0).is_err());
        assert!(total_cross_section_2to2_massless(1.0, 0.0).is_err());
    }

    #[test]
    fn test_differential_cross_section_negative_s_rejected() {
        assert!(differential_cross_section_2to2(1.0, -1.0).is_err());
        assert!(differential_cross_section_2to2(1.0, 0.0).is_err());
    }

    #[test]
    fn test_cross_section_negative_amplitude_sq_rejected() {
        assert!(total_cross_section_2to2_massless(-1.0, 100.0).is_err());
        assert!(differential_cross_section_2to2(-0.5, 100.0).is_err());
    }

    #[test]
    fn test_differential_vs_total() {
        // For isotropic |M|², total = differential × 4π
        let m2 = 1.0;
        let s = 100.0;
        let diff = differential_cross_section_2to2(m2, s).unwrap();
        let total = total_cross_section_2to2_massless(m2, s).unwrap();
        let ratio = total / diff;
        // total / diff = 64π²/(16π) = 4π
        assert!((ratio - 4.0 * PI).abs() < 1e-8);
    }
}
