"""The binary64 model of `unified`: holographic.rs and fixed_point.rs.

1.0.1's formulas in 1.0.1's operation order, with its guards in its order and its messages. Where the truth gate found one
wanting, the port's formula is here, marked with its row of ADR 007, and 1.0.1's is in v101.py.
"""
import math
from typing import NamedTuple

from . import cosmology as CO
from . import relativity as RE
from .consts import C, G, HBAR, K_B
from .num import PI, abs_, clamp, computation, cosmology, div, ensure_finite, ln, powi, require_finite


# ── holographic.rs ──────────────────────────────────────────────────────────────────────────────────────────────────

def bekenstein_bound(radius_m, energy_j):
    require_finite(radius_m, "bekenstein_bound")
    require_finite(energy_j, "bekenstein_bound")
    if radius_m <= 0.0:
        raise computation("bekenstein_bound: radius must be positive")
    if energy_j <= 0.0:
        raise computation("bekenstein_bound: energy must be positive")
    k = 2.0 * PI * K_B / (HBAR * C)
    bound = k * radius_m * energy_j                                                                            # row A7
    if bound == math.inf:                               # the radius by itself is enough for that, above 6.5e304 m
        bound = k * energy_j * radius_m
    return ensure_finite(bound, "bekenstein_bound")


def holographic_bound(area_m2):
    require_finite(area_m2, "holographic_bound")
    if area_m2 <= 0.0:
        raise computation("holographic_bound: area must be positive")
    lp2 = HBAR * G / powi(C, 3)
    return ensure_finite(K_B / (4.0 * lp2) * area_m2, "holographic_bound")                                     # row A7


def information_content_bits(entropy_j_per_k):
    require_finite(entropy_j_per_k, "information_content_bits")
    if entropy_j_per_k < 0.0:
        raise computation("information_content_bits: entropy must be non-negative")
    return ensure_finite(entropy_j_per_k / (K_B * ln(2.0)), "information_content_bits")


def black_hole_information_bits(mass_kg):
    """π r_s²/(l_P² ln 2): the entropy itself, on the way to it, can be below the smallest double (row A7)."""
    require_finite(mass_kg, "black_hole_information_bits")
    if mass_kg <= 0.0:
        raise computation("black_hole_information_bits: mass must be positive")
    rs = RE.schwarzschild_radius(mass_kg)
    lp2 = HBAR * G / powi(C, 3)
    return ensure_finite(PI / (lp2 * ln(2.0)) * rs * rs, "information_content_bits")


def cosmological_horizon_entropy(hubble_param_si):
    require_finite(hubble_param_si, "cosmological_horizon_entropy")
    if hubble_param_si <= 0.0:
        raise computation("cosmological_horizon_entropy: H must be positive")
    k = PI * K_B * powi(C, 5) / (G * HBAR)
    return ensure_finite(k / hubble_param_si / hubble_param_si, "cosmological_horizon_entropy")                # row A7


# ── fixed_point.rs ──────────────────────────────────────────────────────────────────────────────────────────────────

class FixedPointState(NamedTuple):
    intensity: float
    unity_param: float
    phase: str
    entropy_ratio: float


def cosmic_phase(p, z):
    """Radiation and matter are compared without the (1 + z)³ that they share, which is infinite past z of 10¹⁰²: 1.0.1's 0 · ∞ is no
    number, and compares as less than anything (row A15)."""
    require_finite(z, "cosmic_phase")
    CO.validate(p, "cosmic_phase")
    if z < -1.0:
        raise cosmology("z < -1 is unphysical")
    z1 = 1.0 + z
    first = p.omega_r * z1
    radiation = z1 == 0.0 or first >= p.omega_m
    lead = first if radiation else p.omega_m
    rho = 0.0 if lead == 0.0 else lead * powi(z1, 3)
    if rho < p.omega_lambda:
        return "DarkEnergyDominated"
    return "RadiationDominated" if radiation else "MatterDominated"


def _expansion(p, z):
    """(E² − Ω_Λ, E²), checked: the matter, radiation and curvature part apart from Λ's."""
    require_finite(z, "entropy_ratio")
    CO.validate(p, "entropy_ratio")
    if z < -1.0:
        raise cosmology("entropy_ratio: z < -1 is unphysical")
    z1 = 1.0 + z
    rest = (p.omega_r * z1 + p.omega_m) * z1 + p.omega_k
    if rest != 0.0:                                                     # with Λ alone, 0 · ∞ past z of 10¹⁵⁴ (row A3)
        rest = rest * (z1 * z1)
    e2 = rest + p.omega_lambda
    if e2 <= 0.0:
        raise computation("entropy_ratio: density sum non-positive")
    return rest, e2


def _ratio(p, z, rest, e2):
    """Ω_Λ/E², not yet held to [0, 1]. Where the rest of E² is an infinity it is q/(1 + q), and q is Ω_Λ divided by the rest's factors in
    turn: an ordinary number beside a small curvature alone, past z of 10¹⁵⁴ (row A3)."""
    if not math.isinf(rest):
        return p.omega_lambda / e2
    z1 = 1.0 + z
    q = p.omega_lambda / ((p.omega_r * z1 + p.omega_m) * z1 + p.omega_k) / z1 / z1
    return div(q, 1.0 + q)


def entropy_ratio(p, z):
    """E² as cosmology's e2 has it: 1.0.1's own sum is 0 · ∞ past z of about 1e77 without radiation (row A3)."""
    rest, e2 = _expansion(p, z)
    return ensure_finite(clamp(_ratio(p, z, rest, e2), 0.0, 1.0), "entropy_ratio")


def manifestation_intensity(p, z):
    """1 − Ω_Λ/E² is (E² − Ω_Λ)/E², which has no two nearly equal numbers in it as z → −1 (row A1)."""
    ratio = entropy_ratio(p, z)
    if ratio <= 0.5:
        return ensure_finite(1.0 - ratio, "manifestation_intensity")
    rest, e2 = _expansion(p, z)
    return ensure_finite(clamp(rest / e2, 0.0, 1.0), "manifestation_intensity")


def manifestation_intensity_slope(p, z):
    """|dI/dz| = (Ω_Λ/E²)(dE²/dz)/E², zero where the exact ratio is clamped (row A3), and where E² is an infinity: with densities of
    any ordinary size it is then below the smallest normal double."""
    ratio = entropy_ratio(p, z)
    rest, e2 = _expansion(p, z)
    if ratio <= 0.0 or rest <= 0.0 or math.isinf(rest):
        return 0.0
    z1 = 1.0 + z
    de2_dz = ((4.0 * p.omega_r * z1 + 3.0 * p.omega_m) * z1 + 2.0 * p.omega_k) * z1
    return ensure_finite(abs_(ratio * (de2_dz / e2)), "manifestation_intensity_slope")


def unity_parameter(intensity):
    require_finite(intensity, "unity_parameter")
    if not 0.0 <= intensity <= 1.0:
        raise computation("unity_parameter: intensity must be in [0, 1]")
    return ensure_finite(1.0 - intensity, "unity_parameter")


def fixed_point_at_redshift(p, z):
    """The unity parameter is the entropy ratio itself, not 1 − (1 − it) (row A2)."""
    phase, ratio = cosmic_phase(p, z), entropy_ratio(p, z)
    return FixedPointState(manifestation_intensity(p, z), ratio, phase, ratio)
