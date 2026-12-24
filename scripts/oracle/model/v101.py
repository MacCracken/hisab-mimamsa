"""1.0.1's own formulas, where the port's differ: what the truth gate measures with --old, and never what the port does.

Each keeps 1.0.1's operation order and takes the port's constants, so that a figure here is the formula's and not a constant's
(constants.py measures those). The names are the ones the model has. Guards are not repeated: a row reaches these only with
arguments the port's formula takes.
"""
import math

from . import bridge as B
from . import cosmology as CO
from . import hisab as H
from . import quantum as QU
from . import relativity as RE
from . import unified as UN
from .consts import ALPHA, C, C2, G, HBAR, K_B, M_Z_GEV
from .num import (PI, abs_, clamp, computation, cos, div, divergence, ensure_finite, ensure_finite_complex, exp, fmod, ln, ln_1p,
                  max_, powi, rem_euclid, sin, sinh, sqrt)


# ── relativity ──────────────────────────────────────────────────────────────────────────────────────────────────────

def lorentz_factor(v):
    b = abs_(v / C)
    return ensure_finite(div(1.0, sqrt((1.0 - b) * (1.0 + b))), "lorentz_factor")


def doppler_factor(v):
    b = v / C
    return ensure_finite(sqrt((1.0 - b) / (1.0 + b)), "doppler_factor")


def kinetic_energy(mass_kg, v):
    gamma, b = lorentz_factor(v), v / C
    return ensure_finite(b * b * gamma * gamma / (gamma + 1.0) * mass_kg * C2, "kinetic_energy")


def velocity_addition(u, v):
    return ensure_finite(div(u + v, 1.0 + u * v / C2), "velocity_addition")


def boost_x(p, v):
    gamma, b = lorentz_factor(v), v / C
    return gamma * (p.ct - b * p.x), gamma * (p.x - b * p.ct), p.y, p.z


def interval_type(p):
    s2 = RE.invariant_interval(p)
    tol = 1e-12 * (p.ct * p.ct + p.x * p.x + p.y * p.y + p.z * p.z)
    return "Timelike" if s2 < -tol else "Spacelike" if s2 > tol else "Lightlike"


def schwarzschild_orbital_velocity(mass_kg, r):
    return ensure_finite(sqrt(G * mass_kg / r) / sqrt(1.0 - RE.schwarzschild_radius(mass_kg) / r), "schwarzschild_orbital_velocity")


def hawking_temperature(mass_kg):
    return ensure_finite(div(HBAR * powi(C, 3), 8.0 * PI * G * mass_kg * K_B), "hawking_temperature")


def bekenstein_hawking_entropy(mass_kg):
    rs = RE.schwarzschild_radius(mass_kg)
    area = 4.0 * PI * rs * rs
    return ensure_finite(K_B * area / (4.0 * (HBAR * G / powi(C, 3))), "bekenstein_hawking_entropy")


def evaporation_time(mass_kg):
    return ensure_finite(5120.0 * PI * G * G * powi(mass_kg, 3) / (HBAR * powi(C, 4)), "evaporation_time")


def schwarzschild_effective_potential(rs, r, angular_momentum, geodesic_type):
    factor, l2 = 1.0 - rs / r, angular_momentum * angular_momentum
    if geodesic_type == "Null":
        return ensure_finite(div(factor * l2, r * r), "schwarzschild_effective_potential")
    return ensure_finite(factor * (RE.EPSILON_OF[geodesic_type] + div(l2, r * r)), "schwarzschild_effective_potential")


def light_deflection_weak_field(mass_kg, b):
    return ensure_finite(div(4.0 * G * mass_kg, b * C * C), "light_deflection_weak_field")


def shapiro_delay(mass_kg, r1, r2, b):
    prefactor = 4.0 * G * mass_kg / powi(C, 3)
    return ensure_finite(prefactor * ln(div(4.0 * r1 * r2, b * b)), "shapiro_delay")


def einstein_ring_radius(mass_kg, d_lens, d_source):
    d_ls = RE.validate_lensing_geometry(d_lens, d_source)
    return ensure_finite(sqrt(div(4.0 * G * mass_kg * d_ls, C * C * d_lens * d_source)), "einstein_ring_radius")


def critical_surface_density(d_lens, d_source):
    d_ls = RE.validate_lensing_geometry(d_lens, d_source)
    return ensure_finite(div(C * C * d_source, 4.0 * PI * G * d_lens * d_ls), "critical_surface_density")


# ── cosmology ───────────────────────────────────────────────────────────────────────────────────────────────────────

def redshift_from_scale_factor(a):
    return ensure_finite(1.0 / a - 1.0, "redshift_from_scale_factor")


def integrate_ln1pz(p, z, n, weight, context):
    h = ln_1p(z) / float(n)

    def integrand(z1):
        return div(z1 if weight else 1.0, sqrt(CO.e2_at(p, z1)))
    ratio, half_ratio = exp(h), exp(0.5 * h)
    left, total, f_left = 1.0, 0.0, integrand(1.0)
    for i in range(n):
        right = 1.0 + z if i + 1 == n else left * ratio
        f_mid, f_right = integrand(left * half_ratio), integrand(right)
        total += f_left + 4.0 * f_mid + f_right
        f_left, left = f_right, right
    return ensure_finite(total * h / 6.0 / CO.h0_si(p), context)


def age_of_universe(p, z, n):
    return integrate_ln1pz(p, z, n, 0, "age_of_universe")


def lookback_time(p, z, n):
    return integrate_ln1pz(p, z, n, 0, "lookback_time")


def comoving_distance(p, z, n):
    return ensure_finite(C * integrate_ln1pz(p, z, n, 1, "comoving_distance"), "comoving_distance")


def transverse_comoving_distance(p, z, n):
    d_c = comoving_distance(p, z, n)
    if p.omega_k == 0.0:
        return d_c
    d_h, k = CO.hubble_distance(p), sqrt(abs_(p.omega_k))
    x = k * d_c / d_h
    return ensure_finite(d_h / k * (sinh(x) if p.omega_k > 0.0 else sin(x)), "transverse_comoving_distance")


def luminosity_distance(p, z, n):
    return ensure_finite((1.0 + z) * transverse_comoving_distance(p, z, n), "luminosity_distance")


def angular_diameter_distance(p, z, n):
    return ensure_finite(div(transverse_comoving_distance(p, z, n), 1.0 + z), "angular_diameter_distance")


def critical_density(h):
    return ensure_finite(3.0 * h * h / (8.0 * PI * G), "critical_density")


# ── quantum_field ───────────────────────────────────────────────────────────────────────────────────────────────────

def spatial_magnitude(p):
    return ensure_finite(sqrt(p.px * p.px + p.py * p.py + p.pz * p.pz), "FourMomentum::spatial_magnitude")


def complex_div(a, b):
    """hisab 1.4.0's: over the squared modulus of the divisor."""
    d = b[0] * b[0] + b[1] * b[1]
    return div(a[0] * b[0] + a[1] * b[1], d), div(a[1] * b[0] - a[0] * b[1], d)


def scalar_propagator(p, mass_gev, epsilon):
    return ensure_finite_complex(complex_div((0.0, 1.0), (QU.invariant_mass_sq(p) - mass_gev * mass_gev, epsilon)), "scalar_propagator")


def gauge_boson_propagator(k, epsilon):
    return ensure_finite_complex(complex_div((0.0, -1.0), (QU.invariant_mass_sq(k), epsilon)), "gauge_boson_propagator")


def tree_level_amplitude(couplings, internal_lines):
    amplitude = (1.0, 0.0)
    for g in couplings:
        amplitude = (amplitude[0] * g, amplitude[1] * g)
    for line in internal_lines:
        c, d = (gauge_boson_propagator(line.momentum, QU.DEFAULT_EPSILON) if line.particle_type == "Photon"
                else scalar_propagator(line.momentum, line.mass_gev, QU.DEFAULT_EPSILON))
        a, b = amplitude
        amplitude = (a * c - b * d, a * d + b * c)
    return ensure_finite_complex(amplitude, "tree_level_amplitude")


def scalar_propagator_position_space(mass_gev, time_separation, n_points, e_max):
    m, half_t, de, regular = mass_gev, 0.5 * time_separation, e_max / float(n_points), 0.0
    for k in range(n_points):
        regular += QU.regular_term(m, half_t, (float(k) + 0.5) * de)
    regular = 2.0 * regular * de
    cos_mt = cos(m * time_separation)
    pv = regular + cos_mt * ln((e_max - m) / (e_max + m)) / m
    return ensure_finite_complex((div(cos_mt, 2.0 * m), pv / (2.0 * PI)), "scalar_propagator_position_space")


def _ln(x):
    return ln(x) if x > 0.0 else -math.inf


def rk4(f, y, h, n):
    """hisab 1.4.0's: the correction is folded into the state at every step, and kept."""
    comp = 0.0
    for _ in range(n):
        k1 = f(y)
        k2 = f(y + 0.5 * h * k1)
        k3 = f(y + 0.5 * h * k2)
        k4 = f(y + h * k3)
        inc = h / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        s = y + inc
        comp += (y - s) + inc if abs_(y) >= abs_(inc) else (inc - s) + y
        y = s + comp
    return y


def running_coupling_qed(alpha_0, mu_0, mu, n_steps):
    if 1.0 - 2.0 * alpha_0 / (3.0 * PI) * _ln(mu / mu_0) <= 0.0:
        raise divergence("running_coupling_qed", "one-loop Landau pole between mu_0 and mu")
    h = (ln(mu) - ln(mu_0)) / float(n_steps)
    return ensure_finite(rk4(lambda a: 2.0 * a * a / (3.0 * PI), alpha_0, h, n_steps), "running_coupling_qed")


def running_coupling_qcd(alpha_s_0, mu_0, mu, n_f, n_steps):
    b0 = 33.0 - 2.0 * float(n_f)
    if 1.0 + b0 * alpha_s_0 * _ln(mu / mu_0) / (6.0 * PI) <= 0.0:
        raise divergence("running_coupling_qcd", "one-loop Landau pole between mu_0 and mu")
    h = (ln(mu) - ln(mu_0)) / float(n_steps)
    return ensure_finite(rk4(lambda a: -b0 * a * a / (6.0 * PI), alpha_s_0, h, n_steps), "running_coupling_qcd")


def running_coupling_qed_analytic(alpha_0, mu_0, mu):
    denom = 1.0 - 2.0 * alpha_0 / (3.0 * PI) * _ln(mu / mu_0)
    if denom <= 0.0:
        raise divergence("running_coupling_qed_analytic", "Landau pole encountered")
    return ensure_finite(alpha_0 / denom, "running_coupling_qed_analytic")


def running_coupling_qcd_analytic(alpha_s_0, mu_0, mu, n_f):
    b0 = (33.0 - 2.0 * float(n_f)) / 3.0
    denom = 1.0 + b0 * alpha_s_0 * _ln(mu / mu_0) / (2.0 * PI)
    if denom <= 0.0:
        raise divergence("running_coupling_qcd_analytic", "infrared Landau pole encountered")
    return ensure_finite(alpha_s_0 / denom, "running_coupling_qcd_analytic")


def zero_point_energy_sum(box_size_m, n_max):
    n = float(n_max)
    return ensure_finite(0.5 * HBAR * C * PI / box_size_m * (0.5 * n * (n + 1.0)), "zero_point_energy_sum")


def casimir_force_per_area(d):
    return ensure_finite(div(-PI * PI * HBAR * C, 240.0 * powi(d, 4)), "casimir_force_per_area")


def casimir_energy_per_area(d):
    return ensure_finite(div(-PI * PI * HBAR * C, 720.0 * powi(d, 3)), "casimir_energy_per_area")


def regularized_vacuum_energy_density(cutoff_gev):
    return ensure_finite(powi(cutoff_gev, 4) / (16.0 * PI * PI), "regularized_vacuum_energy_density")


def vacuum_energy_density_dimreg(mass_gev, mu_gev):
    m2, mu2 = mass_gev * mass_gev, mu_gev * mu_gev
    return ensure_finite(m2 * m2 / (64.0 * PI * PI) * (_ln(div(m2, mu2)) - 1.5), "vacuum_energy_density_dimreg")


def check_momentum_conservation(external_lines):
    total, scale = [0.0] * 4, 0.0
    for line in external_lines:
        for k, c in enumerate(line.momentum):
            total[k] += (1.0 if line.incoming else -1.0) * c
            scale += abs_(c)
    return all(abs_(s) <= 1e-9 * scale for s in total)


def verify_mandelstam_identity(s, t, u, masses_gev):
    sum_m2 = 0.0
    for m in masses_gev:
        sum_m2 += m * m
    return abs_(s + t + u - sum_m2) <= 1e-9 * (abs_(s) + abs_(t) + abs_(u) + sum_m2)


def differential_cross_section_2to2(amplitude_sq, s):
    return ensure_finite(div(amplitude_sq, 64.0 * PI * PI * s), "differential_cross_section_2to2")


def total_cross_section_2to2_massless(amplitude_sq, s):
    return ensure_finite(div(amplitude_sq, 16.0 * PI * s), "total_cross_section_2to2_massless")


# ── unified ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def bekenstein_bound(radius_m, energy_j):
    return ensure_finite(2.0 * PI * K_B * radius_m * energy_j / (HBAR * C), "bekenstein_bound")


def holographic_bound(area_m2):
    return ensure_finite(K_B * area_m2 / (4.0 * (HBAR * G / powi(C, 3))), "holographic_bound")


def black_hole_information_bits(mass_kg):
    return UN.information_content_bits(bekenstein_hawking_entropy(mass_kg))


def cosmological_horizon_entropy(h):
    return ensure_finite(div(PI * K_B * powi(C, 5), G * HBAR * (h * h)), "cosmological_horizon_entropy")


def cosmic_phase(p, z):
    z1 = 1.0 + z
    rho_r, rho_m = p.omega_r * powi(z1, 4), p.omega_m * powi(z1, 3)
    if rho_r >= rho_m and rho_r >= p.omega_lambda:
        return "RadiationDominated"
    return "MatterDominated" if rho_m >= p.omega_lambda else "DarkEnergyDominated"


def entropy_ratio(p, z):
    z1 = 1.0 + z
    z2 = z1 * z1
    z3 = z2 * z1
    z4 = z3 * z1
    denom = p.omega_r * z4 + p.omega_m * z3 + p.omega_k * z2 + p.omega_lambda
    if denom <= 0.0:
        raise computation("entropy_ratio: density sum non-positive")
    return ensure_finite(clamp(p.omega_lambda / denom, 0.0, 1.0), "entropy_ratio")


def manifestation_intensity(p, z):
    return ensure_finite(1.0 - entropy_ratio(p, z), "manifestation_intensity")


def manifestation_intensity_slope(p, z):
    ratio = entropy_ratio(p, z)
    if ratio <= 0.0 or ratio >= 1.0:
        return 0.0
    z1 = 1.0 + z
    e2 = CO.e2_at(p, z1)
    de2_dz = ((4.0 * p.omega_r * z1 + 3.0 * p.omega_m) * z1 + 2.0 * p.omega_k) * z1
    return ensure_finite(abs_(div(p.omega_lambda * de2_dz, e2 * e2)), "manifestation_intensity_slope")


def fixed_point_at_redshift(p, z):
    i = manifestation_intensity(p, z)
    return UN.FixedPointState(i, 1.0 - i, cosmic_phase(p, z), entropy_ratio(p, z))


def bridge_at_redshift(p, z):
    i = manifestation_intensity(p, z)
    return B.BridgeOutput(i, i, 1.0 - i, manifestation_intensity_slope(p, z))


# ── unified::scale_bridge ───────────────────────────────────────────────────────────────────────────────────────────

def scale_coupling_qed(mu_gev):
    return QU.running_coupling_qed_analytic(ALPHA, M_Z_GEV, mu_gev)


def normalized(x):
    return fmod(fmod(x, 360.0) + 360.0, 360.0)


def sign_index(longitude_deg):
    return int(normalized(longitude_deg) / 30.0) % 12


def angular_separation(angle_deg):
    a = rem_euclid(angle_deg, 360.0)
    return 360.0 - a if a > 180.0 else a


def house_of(lon, cusps):
    p = normalized(lon)
    for h in range(12):
        start, end = normalized(cusps[h]), normalized(cusps[(h + 1) % 12])
        if start < end and start <= p < end or start > end and (p >= start or p < end):
            return h
    return 0


def filamentarity(l1, l2, l3):
    eigen_range = l1 - l3
    if eigen_range > 1e-12 * max_(abs_(l1), abs_(l3)):
        return clamp(div(l2 - l3, eigen_range), 0.0, 1.0)
    return 0.5
