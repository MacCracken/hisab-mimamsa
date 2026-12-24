"""The binary64 model of `quantum_field`: mod.rs, propagator.rs, coupling.rs, vacuum.rs and feynman.rs. GeV, natural units.

1.0.1's formulas in 1.0.1's operation order, with its guards in its order and its messages. Where the truth gate found one
wanting, the port's formula is here, marked with its row of ADR 007, and 1.0.1's is in v101.py. Complex numbers are (re, im)
pairs, and their arithmetic and RK4 are hisab 3.6.0's (model/hisab.py).
"""
import math
from typing import NamedTuple

from . import hisab as H
from .consts import C, HBAR
from .num import (MIN_POSITIVE, PI, abs_, computation, cos, div, divergence, ensure_finite, ensure_finite_complex, ln, ln_1p, max_,
                  powi, require_all_finite, require_finite, sin, sqrt)
from .relativity import INTERVAL_LARGE, INTERVAL_SMALL

MAX_MOMENTUM_COMPONENT = 1.34e154
PARTICLES = ("Scalar", "Fermion", "Photon")                # 1.0.1's ParticleType
DEFAULT_EPSILON = 1e-10


# ── mod.rs ──────────────────────────────────────────────────────────────────────────────────────────────────────────

class FourMomentum(NamedTuple):
    e: float
    px: float
    py: float
    pz: float


def four_momentum_new(e, px, py, pz):
    require_all_finite((e, px, py, pz), "FourMomentum::new")
    for c in (e, px, py, pz):
        if abs_(c) > MAX_MOMENTUM_COMPONENT:
            raise computation("FourMomentum component magnitude too large")
    return FourMomentum(e, px, py, pz)


def invariant_mass_sq(p):
    return ensure_finite(p.e * p.e - p.px * p.px - p.py * p.py - p.pz * p.pz, "FourMomentum::invariant_mass_sq")


def spatial_magnitude(p):
    """Scaled by the largest component where the squares leave binary64's range (row A7)."""
    big = max_(max_(abs_(p.px), abs_(p.py)), abs_(p.pz))
    if INTERVAL_SMALL < big < INTERVAL_LARGE or big == 0.0 or big - big != 0.0:
        return ensure_finite(sqrt(p.px * p.px + p.py * p.py + p.pz * p.pz), "FourMomentum::spatial_magnitude")
    x, y, z = p.px / big, p.py / big, p.pz / big
    return ensure_finite(big * sqrt(x * x + y * y + z * z), "FourMomentum::spatial_magnitude")


def add(p, q):
    return four_momentum_new(p.e + q.e, p.px + q.px, p.py + q.py, p.pz + q.pz)


def sub(p, q):
    return four_momentum_new(p.e - q.e, p.px - q.px, p.py - q.py, p.pz - q.pz)


def dot(p, q):
    return ensure_finite(p.e * q.e - p.px * q.px - p.py * q.py - p.pz * q.pz, "FourMomentum::dot")


# ── propagator.rs ───────────────────────────────────────────────────────────────────────────────────────────────────

def scalar_propagator(p, mass_gev, epsilon):
    """On hisab 3.6.0's division, which does not square the divisor as 1.4.0's did (row A9)."""
    require_finite(mass_gev, "scalar_propagator")
    require_finite(epsilon, "scalar_propagator")
    if epsilon <= 0.0:
        raise computation("scalar_propagator: epsilon must be positive")
    p2 = invariant_mass_sq(p)
    return ensure_finite_complex(H.div((0.0, 1.0), (p2 - mass_gev * mass_gev, epsilon)), "scalar_propagator")


fermion_propagator_scalar = scalar_propagator


def gauge_boson_propagator(k, epsilon):
    """On hisab 3.6.0's division (row A9)."""
    require_finite(epsilon, "gauge_boson_propagator")
    if epsilon <= 0.0:
        raise computation("gauge_boson_propagator: epsilon must be positive")
    return ensure_finite_complex(H.div((0.0, -1.0), (invariant_mass_sq(k), epsilon)), "gauge_boson_propagator")


def position_space_guards(mass_gev, time_separation, n_points, e_max):
    context = "scalar_propagator_position_space"
    require_finite(mass_gev, context)
    require_finite(time_separation, context)
    require_finite(e_max, context)
    if n_points < 1:                                                                            # below 0 too: ADR 007 row 7
        raise computation(f"{context}: n_points must be at least 1")
    if mass_gev <= 0.0:
        raise computation(f"{context}: mass must be positive (the massless propagator diverges at zero separation)")
    if e_max <= mass_gev:
        raise computation(f"{context}: e_max must exceed mass_gev")


def regular_term(m, half_t, e):
    """[cos(Et) − cos(mt)]/(E² − m²)."""
    x = e - m
    s = half_t if x == 0.0 else sin(x * half_t) / x
    return -2.0 * sin((e + m) * half_t) * s / (e + m)


def cutoff_log(m, e_max):
    """ln((Λ − m)/(Λ + m)): of the quotient as it is below ½, where ln_1p would add 1 to a number near −1, and by ln_1p above, where the
    quotient is near 1 (row A4)."""
    q = (e_max - m) / (e_max + m)
    return ln(q) if q < 0.5 else ln_1p(-2.0 * m / (e_max + m))


def scalar_propagator_position_space(mass_gev, time_separation, n_points, e_max):
    """The cutoff's logarithm by the better of its two forms (row A4), and the sum Neumaier's (row A5)."""
    position_space_guards(mass_gev, time_separation, n_points, e_max)
    m, half_t = mass_gev, 0.5 * time_separation
    de = e_max / float(n_points)
    total = lost = 0.0
    for k in range(n_points):
        term = regular_term(m, half_t, (float(k) + 0.5) * de)
        t = total + term
        lost += (total - t) + term if abs_(total) >= abs_(term) else (term - t) + total
        total = t
    regular = 2.0 * (total + lost) * de
    cos_mt = cos(m * time_separation)
    pv = regular + cos_mt * cutoff_log(m, e_max) / m
    return ensure_finite_complex((div(cos_mt, 2.0 * m), pv / (2.0 * PI)), "scalar_propagator_position_space")


# ── coupling.rs ─────────────────────────────────────────────────────────────────────────────────────────────────────

def beta_qed_one_loop(alpha):
    require_finite(alpha, "beta_qed_one_loop")
    return ensure_finite(2.0 * alpha * alpha / (3.0 * PI), "beta_qed_one_loop")


def require_flavours(n_f, context):
    """Rust's `u8`, which the port's integer can leave (ADR 007 row 7)."""
    if not 0 <= n_f <= 255:
        raise computation(f"{context}: n_f must be from 0 to 255 (got {n_f})")


def beta_qcd_one_loop(alpha_s, n_f):
    require_finite(alpha_s, "beta_qcd_one_loop")
    require_flavours(n_f, "beta_qcd_one_loop")
    b0 = 33.0 - 2.0 * float(n_f)
    return ensure_finite(-b0 * alpha_s * alpha_s / (6.0 * PI), "beta_qcd_one_loop")


def is_asymptotically_free(n_f):
    """A number below 0 is no count of flavours: False."""
    return 0 <= n_f < 17


def log_ratio(mu, mu_0):
    """ln(μ/μ₀), also where the quotient leaves binary64's range (row A7)."""
    r = mu / mu_0
    return ln(r) if MIN_POSITIVE <= r < math.inf else ln(mu) - ln(mu_0)


def _running_guards(context, symbol, alpha_0, mu_0, mu):
    require_finite(alpha_0, context)
    require_finite(mu_0, context)
    require_finite(mu, context)
    if alpha_0 <= 0.0 or mu_0 <= 0.0 or mu <= 0.0:
        raise computation(f"{context}: {symbol}, mu_0, mu must be positive")


def _run_steps(n_steps, context):
    if n_steps < 1:                                                                             # below 0 too: ADR 007 row 7
        raise computation(f"{context}: n_steps must be at least 1")


def _run(context, rate, denominator, alpha_0, mu_0, mu, n_steps):
    """hisab 3.6.0's RK4, whose compensated sum 1.4.0 had wrong (row A14). One that has stepped to 0 or below it is no
    coupling (row A20), and may have run on to −∞, which hisab returns as it is (row 15). The slope does not depend on ln μ,
    so the run is from 0 to ln(μ/μ₀) (row A21)."""
    span = log_ratio(mu, mu_0)
    if denominator(span) <= 0.0:
        raise divergence(context, "one-loop Landau pole between mu_0 and mu")
    a = H.rk4_steps(lambda _t, a: rate(a), 0.0, alpha_0, span, n_steps)
    assert a is not None, "hisab refuses only what the checks above have refused"
    if a <= 0.0:                                                                                # −∞ too
        raise computation(f"{context}: n_steps is too small: the coupling came to 0 or below")
    return ensure_finite(a, context)


def running_coupling_qed(alpha_0, mu_0, mu, n_steps):
    _running_guards("running_coupling_qed", "alpha", alpha_0, mu_0, mu)
    _run_steps(n_steps, "running_coupling_qed")
    return _run("running_coupling_qed", lambda a: 2.0 * a * a / (3.0 * PI), lambda x: 1.0 - 2.0 * alpha_0 / (3.0 * PI) * x,
                alpha_0, mu_0, mu, n_steps)


def running_coupling_qcd(alpha_s_0, mu_0, mu, n_f, n_steps):
    _running_guards("running_coupling_qcd", "alpha_s", alpha_s_0, mu_0, mu)
    _run_steps(n_steps, "running_coupling_qcd")
    require_flavours(n_f, "running_coupling_qcd")
    b0 = 33.0 - 2.0 * float(n_f)
    return _run("running_coupling_qcd", lambda a: -b0 * a * a / (6.0 * PI), lambda x: 1.0 + b0 * alpha_s_0 * x / (6.0 * PI),
                alpha_s_0, mu_0, mu, n_steps)


def running_coupling_qed_analytic(alpha_0, mu_0, mu):
    context = "running_coupling_qed_analytic"
    _running_guards(context, "alpha", alpha_0, mu_0, mu)
    denom = 1.0 - 2.0 * alpha_0 / (3.0 * PI) * log_ratio(mu, mu_0)
    if denom <= 0.0:
        raise divergence(context, "Landau pole encountered")
    return ensure_finite(alpha_0 / denom, context)


def running_coupling_qcd_analytic(alpha_s_0, mu_0, mu, n_f):
    context = "running_coupling_qcd_analytic"
    _running_guards(context, "alpha_s", alpha_s_0, mu_0, mu)
    require_flavours(n_f, context)
    b0 = (33.0 - 2.0 * float(n_f)) / 3.0
    denom = 1.0 + b0 * alpha_s_0 * log_ratio(mu, mu_0) / (2.0 * PI)
    if denom <= 0.0:                                                         # below μ₀, or above it for 17 flavours and more: ADR 007 row 24
        raise divergence(context, f"{'infrared' if b0 > 0.0 else 'ultraviolet'} Landau pole encountered")
    return ensure_finite(alpha_s_0 / denom, context)


# ── vacuum.rs ───────────────────────────────────────────────────────────────────────────────────────────────────────

def zero_point_energy(omega):
    require_finite(omega, "zero_point_energy")
    if omega < 0.0:
        raise computation("zero_point_energy: omega must be non-negative")
    return ensure_finite(0.5 * HBAR * omega, "zero_point_energy")


def zero_point_energy_sum(box_size_m, n_max):
    context = "zero_point_energy_sum"
    require_finite(box_size_m, context)
    if box_size_m <= 0.0:
        raise computation(f"{context}: box_size must be positive")
    if n_max < 0:                                                                               # ADR 007 row 7
        raise computation(f"{context}: n_max must be non-negative")
    if n_max == 0:
        return 0.0
    n = float(n_max)
    return ensure_finite(0.5 * HBAR * C * PI * (0.5 * n * (n + 1.0)) / box_size_m, context)                    # row A7


def _plates(d, context):
    require_finite(d, context)
    if d <= 0.0:
        raise computation(f"{context}: plate separation must be positive")


def casimir_force_per_area(d):
    _plates(d, "casimir_force_per_area")
    d2 = d * d
    return ensure_finite(div(div(-PI * PI * HBAR * C / 240.0, d2), d2), "casimir_force_per_area")              # row A7


def casimir_energy_per_area(d):
    _plates(d, "casimir_energy_per_area")
    return ensure_finite(-PI * PI * HBAR * C / 720.0 / d / d / d, "casimir_energy_per_area")                   # row A7


def regularized_vacuum_energy_density(cutoff_gev):
    context = "regularized_vacuum_energy_density"
    require_finite(cutoff_gev, context)
    if cutoff_gev <= 0.0:
        raise computation(f"{context}: cutoff must be positive")
    l2 = cutoff_gev * cutoff_gev
    return ensure_finite(l2 / (16.0 * PI * PI) * l2, context)                                                  # row A7


def vacuum_energy_density_dimreg(mass_gev, mu_gev):
    context = "vacuum_energy_density_dimreg"
    require_finite(mass_gev, context)
    require_finite(mu_gev, context)
    if mass_gev <= 0.0 or mu_gev <= 0.0:
        raise computation(f"{context}: mass and scale must be positive")
    m2 = mass_gev * mass_gev
    return ensure_finite(m2 / (64.0 * PI * PI) * (2.0 * log_ratio(mass_gev, mu_gev) - 1.5) * m2, context)      # row A7


# ── feynman.rs ──────────────────────────────────────────────────────────────────────────────────────────────────────

class InternalLine(NamedTuple):
    particle_type: str
    momentum: FourMomentum
    mass_gev: float


class ExternalLine(NamedTuple):
    particle_type: str
    momentum: FourMomentum
    incoming: bool


def check_momentum_conservation(external_lines):
    """Refused where the sizes add up past the largest double, which no tolerance can be a part of (row A10)."""
    context = "check_momentum_conservation"
    total, scale = [0.0] * 4, 0.0
    for line in external_lines:
        sign = 1.0 if line.incoming else -1.0
        require_all_finite(line.momentum, context)
        for k, c in enumerate(line.momentum):
            total[k] += sign * c
            scale += abs_(c)
    tol = 1e-9 * ensure_finite(scale, context)
    return all(abs_(s) <= tol for s in total)


def tree_level_amplitude(couplings, internal_lines):
    """The propagators are row A9's; the product of the lines is 1.0.1's, in its order."""
    amplitude = (1.0, 0.0)
    for g in couplings:
        require_finite(g, "tree_level_amplitude")
        amplitude = H.scale(amplitude, g)
    for line in internal_lines:
        if line.particle_type not in PARTICLES:                                                 # the port's integers (ADR 007 row 6)
            raise computation(f"tree_level_amplitude: {line.particle_type} is no particle type")
        prop = (gauge_boson_propagator(line.momentum, DEFAULT_EPSILON) if line.particle_type == "Photon"
                else scalar_propagator(line.momentum, line.mass_gev, DEFAULT_EPSILON))
        amplitude = H.mul(amplitude, prop)
    return ensure_finite_complex(amplitude, "tree_level_amplitude")


def mandelstam_s(p1, p2):
    return invariant_mass_sq(add(p1, p2))


def mandelstam_t(p1, p3):
    return invariant_mass_sq(sub(p1, p3))


mandelstam_u = mandelstam_t


def verify_mandelstam_identity(s, t, u, masses_gev):
    """Refused where the scale passes the largest double (row A10)."""
    context = "verify_mandelstam_identity"
    require_finite(s, context)
    require_finite(t, context)
    require_finite(u, context)
    require_all_finite(masses_gev, context)
    sum_m2 = 0.0
    for m in masses_gev:
        sum_m2 += m * m
    lhs = s + t + u
    scale = ensure_finite(abs_(s) + abs_(t) + abs_(u) + sum_m2, context)
    return abs_(lhs - sum_m2) <= 1e-9 * scale


def _cross_section_guards(context, amplitude_sq, s):
    require_finite(amplitude_sq, context)
    require_finite(s, context)
    if amplitude_sq < 0.0:
        raise computation(f"{context}: |M|² must be non-negative")
    if s <= 0.0:
        raise computation(f"{context}: s must be positive")


def _cross_section(amplitude_sq, s, k):
    """|M|²/(k s): by s first, so that k s does not overflow, and by k first where |M|²/s would (row A7)."""
    sigma = amplitude_sq / s / k
    return sigma if sigma != math.inf else amplitude_sq / k / s


def differential_cross_section_2to2(amplitude_sq, s):
    _cross_section_guards("differential_cross_section_2to2", amplitude_sq, s)
    return ensure_finite(_cross_section(amplitude_sq, s, 64.0 * PI * PI), "differential_cross_section_2to2")


def total_cross_section_2to2_massless(amplitude_sq, s):
    _cross_section_guards("total_cross_section_2to2_massless", amplitude_sq, s)
    return ensure_finite(_cross_section(amplitude_sq, s, 16.0 * PI), "total_cross_section_2to2_massless")
