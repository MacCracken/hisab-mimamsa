"""The binary64 model of `relativity`: lorentz.rs, metric.rs, black_hole.rs, geodesic.rs and lensing.rs.

1.0.1's formulas in 1.0.1's operation order, with its guards in its order and its messages. Where the truth gate found one
wanting, the port's formula is here, marked with its row of ADR 007, and 1.0.1's is in v101.py.
"""
import math
from typing import NamedTuple

from .consts import C, C2, G, HBAR, K_B
from .num import (MIN_POSITIVE, MimamsaError, PI, abs_, computation, div, divergence, e3, ensure_finite, ln, max_, min_, powi, require_all_finite,
                  require_finite, require_non_negative, require_positive, singularity, sqrt)
import golden as GD

MAX_COMPONENT = 6.7e153
INTERVAL_LARGE, INTERVAL_SMALL, INTERVAL_SCALE = 1e150, 1e-140, 2.0 ** 600         # interval_type's own (row A10)


# ── lorentz.rs ──────────────────────────────────────────────────────────────────────────────────────────────────────

def superluminal(v):
    return MimamsaError("Superluminal", v)


def less_beta(v):
    """1 − v/c, for |v| of c at most. From c/2 on c − v is exact, where v/c has a rounding that is a large part of what is left (row A16)."""
    b = v / C
    return 1.0 - b if b < 0.5 else (C - v) / C


def lorentz_factor(v):
    require_finite(v, "lorentz_factor")
    if abs_(v / C) >= 1.0:
        raise superluminal(v)
    return ensure_finite(div(1.0, sqrt(less_beta(v) * less_beta(-v))), "lorentz_factor")


def beta(v):
    require_finite(v, "beta")
    return v / C


def time_dilation(proper_time, v):
    require_all_finite((proper_time, v), "time_dilation")
    return ensure_finite(proper_time * lorentz_factor(v), "time_dilation")


def length_contraction(proper_length, v):
    require_all_finite((proper_length, v), "length_contraction")
    return ensure_finite(proper_length / lorentz_factor(v), "length_contraction")


def kinetic_energy(mass_kg, v):
    """m (γv)²/(γ + 1), in the order that neither overflows nor underflows on the way (row A7)."""
    require_all_finite((mass_kg, v), "kinetic_energy")
    gamma = lorentz_factor(v)
    w = gamma * v
    return ensure_finite(mass_kg * (w / (gamma + 1.0)) * w, "kinetic_energy")


def total_energy(mass_kg, v):
    require_all_finite((mass_kg, v), "total_energy")
    return ensure_finite(lorentz_factor(v) * mass_kg * C2, "total_energy")


def rest_energy(mass_kg):
    require_finite(mass_kg, "rest_energy")
    return ensure_finite(mass_kg * C2, "rest_energy")


def relativistic_momentum(mass_kg, v):
    require_all_finite((mass_kg, v), "relativistic_momentum")
    return ensure_finite(lorentz_factor(v) * mass_kg * v, "relativistic_momentum")


def velocity_addition(u, v):
    """Light plus anything is light, exactly; no sum passes ±c (row A8); and 1 + uv/c² is not formed where it is a small difference (A16)."""
    require_all_finite((u, v), "velocity_addition")
    for w in (u, v):
        if abs_(w) > C:
            raise superluminal(w)
    if u != -v:
        if abs_(u) == C:
            return u
        if abs_(v) == C:
            return v
    share = u * v / C2
    below = 1.0 + share
    if share < -0.5:
        a, b = less_beta(abs_(u)), less_beta(abs_(v))
        below = a + b - a * b
    s = ensure_finite(div(u + v, below), "velocity_addition")
    return max_(min_(s, C), -C)


def doppler_factor(v):
    require_finite(v, "doppler_factor")
    if abs_(beta(v)) >= 1.0:
        raise superluminal(v)
    return ensure_finite(sqrt(less_beta(v) / less_beta(-v)), "doppler_factor")


class FourVector(NamedTuple):
    ct: float
    x: float
    y: float
    z: float


def four_vector_new(ct, x, y, z):
    require_all_finite((ct, x, y, z), "FourVector::new")
    for c in (ct, x, y, z):
        if abs_(c) > MAX_COMPONENT:
            raise computation("FourVector component magnitude too large")
    return FourVector(ct, x, y, z)


def invariant_interval(p):
    return -p.ct * p.ct + p.x * p.x + p.y * p.y + p.z * p.z


def interval_type(p):
    """The class does not depend on the vector's units, so one whose squares leave binary64's range is scaled first (row A10)."""
    big = max(abs_(c) for c in p)
    if big > INTERVAL_LARGE:
        p = FourVector(*(c / INTERVAL_SCALE for c in p))
    elif big < INTERVAL_SMALL:
        p = FourVector(*(c * INTERVAL_SCALE for c in p))
    s2 = invariant_interval(p)
    tol = 1e-12 * (p.ct * p.ct + p.x * p.x + p.y * p.y + p.z * p.z)
    return "Timelike" if s2 < -tol else "Spacelike" if s2 > tol else "Lightlike"


def less_share(a, b, v):
    """a − βb. Where that is a small difference beside c, as it is for light, it is a − b and (1 − β)b, which keep their digits (row A16)."""
    rest = a - beta(v) * b
    if abs_(beta(v)) > 0.5 and abs_(rest) < 0.5 * abs_(a):
        along = -b if v < 0.0 else b
        rest = a - along + less_beta(abs_(v)) * along
    return rest


def boost_x(p, v):
    require_finite(v, "boost_x")
    gamma = lorentz_factor(v)
    return four_vector_new(gamma * less_share(p.ct, p.x, v), gamma * less_share(p.x, p.ct, v), p.y, p.z)


# ── metric.rs ───────────────────────────────────────────────────────────────────────────────────────────────────────

def schwarzschild_radius(mass_kg):
    require_non_negative(mass_kg, "mass_kg", "schwarzschild_radius")
    return ensure_finite(2.0 * G * mass_kg / (C * C), "schwarzschild_radius")


def gravitational_time_dilation(mass_kg, r):
    require_all_finite((mass_kg, r), "gravitational_time_dilation")
    rs = schwarzschild_radius(mass_kg)
    if r <= rs:
        raise singularity(f"r={e3(r)}", f"inside event horizon (r_s={e3(rs)})")
    return ensure_finite(sqrt(1.0 - div(rs, r)), "gravitational_time_dilation")


def gravitational_redshift(mass_kg, r_emit):
    require_all_finite((mass_kg, r_emit), "gravitational_redshift")
    return ensure_finite(div(1.0, gravitational_time_dilation(mass_kg, r_emit)), "gravitational_redshift")


def schwarzschild_isco(mass_kg):
    require_finite(mass_kg, "schwarzschild_isco")
    return ensure_finite(3.0 * schwarzschild_radius(mass_kg), "schwarzschild_isco")


def photon_sphere_radius(mass_kg):
    require_finite(mass_kg, "photon_sphere_radius")
    return ensure_finite(1.5 * schwarzschild_radius(mass_kg), "photon_sphere_radius")


def schwarzschild_orbital_velocity(mass_kg, r):
    """Below c, as 1.0.1's documentation promises: the truth gate holds every row to it. The roots are taken apart only where GM or GM/r
    is no normal number (row A7): beside 1.5 r_s they can give c itself."""
    require_all_finite((mass_kg, r), "schwarzschild_orbital_velocity")
    rs = schwarzschild_radius(mass_kg)
    r_ph = 1.5 * rs
    if r <= rs:
        raise singularity(f"r={e3(r)}", "inside event horizon")
    if r <= r_ph:
        raise singularity(f"r={e3(r)}", f"no timelike circular orbit at or inside the photon sphere (r_ph={e3(r_ph)})")
    gm = G * mass_kg
    newton = sqrt(gm / r) if min_(gm, gm / r) >= MIN_POSITIVE else sqrt(G) * (sqrt(mass_kg) / sqrt(r))
    return ensure_finite(newton / sqrt(1.0 - div(rs, r)), "schwarzschild_orbital_velocity")


# ── black_hole.rs ───────────────────────────────────────────────────────────────────────────────────────────────────

def hawking_temperature(mass_kg):
    require_positive(mass_kg, "mass_kg", "hawking_temperature")
    return ensure_finite(HBAR * powi(C, 3) / (8.0 * PI * G * K_B) / mass_kg, "hawking_temperature")           # row A7


def entropy_per_rs2():
    """π k_B/l_P²: a horizon's entropy over its radius squared."""
    lp2 = HBAR * G / powi(C, 3)
    return PI * K_B / lp2


def bekenstein_hawking_entropy(mass_kg):
    require_positive(mass_kg, "mass_kg", "bekenstein_hawking_entropy")
    rs = schwarzschild_radius(mass_kg)
    return ensure_finite(entropy_per_rs2() * rs * rs, "bekenstein_hawking_entropy")                            # row A7


def evaporation_time(mass_kg):
    require_positive(mass_kg, "mass_kg", "evaporation_time")
    k = 5120.0 * PI * G * G / (HBAR * powi(C, 4))
    return ensure_finite(k * mass_kg * mass_kg * mass_kg, "evaporation_time")                                  # row A7


def surface_gravity(mass_kg):
    require_positive(mass_kg, "mass_kg", "surface_gravity")
    return ensure_finite(div(powi(C, 4), 4.0 * G * mass_kg), "surface_gravity")


class BlackHoleProperties(NamedTuple):
    mass_kg: float
    radius_m: float
    temperature_k: float
    entropy_j_per_k: float
    evaporation_time_s: float
    surface_gravity_m_s2: float


def from_mass(mass_kg):
    require_positive(mass_kg, "mass_kg", "BlackHoleProperties::from_mass")
    return BlackHoleProperties(mass_kg, schwarzschild_radius(mass_kg), hawking_temperature(mass_kg), bekenstein_hawking_entropy(mass_kg),
                               evaporation_time(mass_kg), surface_gravity(mass_kg))


# ── geodesic.rs ─────────────────────────────────────────────────────────────────────────────────────────────────────

EPSILON_OF = {"Timelike": 1.0, "Null": 0.0, "Spacelike": -1.0}


def schwarzschild_effective_potential(rs, r, angular_momentum, geodesic_type):
    """(ℓ/r)² as the square of a quotient, not ℓ² over r², and ε left out beside a square past the largest double (row A7);
    1 − r_s/r as (r − r_s)/r near the horizon, where r − r_s is exact, and (ℓ/r)² − 1 by |ℓ| − r alike (row A17)."""
    context = "schwarzschild_effective_potential"
    require_all_finite((rs, r, angular_momentum), context)
    require_non_negative(rs, "rs", context)
    require_positive(r, "r", context)
    factor = (r - rs) / r if rs / r > 0.5 else 1.0 - rs / r
    q = angular_momentum / r
    if geodesic_type not in EPSILON_OF:                                                   # the port's integers (ADR 007 row 6)
        raise computation(f"{context}: {geodesic_type} is no geodesic type")
    if geodesic_type == "Null" or q * q - q * q != 0.0:
        return ensure_finite(factor * q * q, context)
    rest = EPSILON_OF[geodesic_type] + q * q
    if geodesic_type == "Spacelike" and abs_(rest) < 0.5:                                                          # row A17
        rest = (abs_(angular_momentum) - r) / r * (1.0 + abs_(q))
    return ensure_finite(factor * rest, context)


def light_deflection_weak_field(mass_kg, impact_parameter):
    context = "light_deflection_weak_field"
    require_all_finite((mass_kg, impact_parameter), context)
    require_non_negative(mass_kg, "mass_kg", context)
    require_positive(impact_parameter, "impact_parameter", context)
    k = 4.0 * G / (C * C)
    angle = k * (mass_kg / impact_parameter)                                                                  # row A7
    if angle == math.inf:                                                                 # the quotient alone is enough for that
        angle = k * mass_kg / impact_parameter
    return ensure_finite(angle, context)


def shapiro_delay(mass_kg, r1, r2, impact_parameter):
    context, b = "shapiro_delay", impact_parameter
    require_all_finite((mass_kg, r1, r2, b), context)
    require_non_negative(mass_kg, "mass_kg", context)
    require_positive(b, "impact_parameter", context)
    if b > min_(r1, r2):
        raise computation(f"shapiro_delay: impact parameter ({e3(b)}) must not exceed min(r1, r2) ({e3(min_(r1, r2))})")
    ratio = 4.0 * (r1 / b) * (r2 / b)                                                                                   # row A7
    log = ln(ratio) if ratio - ratio == 0.0 else ln(4.0) + (ln(r1) - ln(b)) + (ln(r2) - ln(b))
    return ensure_finite(4.0 * G * mass_kg * log / powi(C, 3), context)


# ── lensing.rs ──────────────────────────────────────────────────────────────────────────────────────────────────────

def validate_lensing_geometry(d_lens, d_source):
    d_ls = d_source - d_lens
    if d_lens <= 0.0 or d_source <= 0.0 or d_ls <= 0.0:
        raise computation(f"invalid lensing geometry: d_lens={e3(d_lens)}, d_source={e3(d_source)}")
    return d_ls


def einstein_ring_radius(mass_kg, d_lens, d_source):
    require_all_finite((mass_kg, d_lens, d_source), "einstein_ring_radius")
    require_non_negative(mass_kg, "mass_kg", "einstein_ring_radius")
    d_ls = validate_lensing_geometry(d_lens, d_source)
    return ensure_finite(sqrt(4.0 * G) / C * (sqrt(mass_kg) / sqrt(d_lens)) * sqrt(d_ls / d_source), "einstein_ring_radius")   # row A7


def point_lens_magnification(u):
    context = "point_lens_magnification"
    require_non_negative(u, "u", context)
    if u == 0.0:
        raise divergence(context, "u = 0 (perfect alignment): point-source magnification diverges")
    if u < 1.0:
        u2 = u * u
        mu = div(u2 + 2.0, u * sqrt(u2 + 4.0))
    else:
        w = 1.0 / (u * u)
        mu = (1.0 + 2.0 * w) / sqrt(1.0 + 4.0 * w)
    if mu - mu != 0.0:
        raise divergence(context, f"u = {GD.rust_shortest_exp(u)} is too small: magnification overflows")
    return mu


def critical_surface_density(d_lens, d_source):
    require_all_finite((d_lens, d_source), "critical_surface_density")
    d_ls = validate_lensing_geometry(d_lens, d_source)
    return ensure_finite(C * C / (4.0 * PI * G) * (d_source / d_ls) / d_lens, "critical_surface_density")       # row A7
