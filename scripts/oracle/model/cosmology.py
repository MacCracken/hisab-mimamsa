"""The binary64 model of `cosmology`: friedmann.rs and expansion.rs.

1.0.1's formulas in 1.0.1's operation order, with its guards in its order and its messages. Where the truth gate found one
wanting, the port's formula is here, marked with its row of ADR 007, and 1.0.1's is in v101.py.
"""
import math
from typing import NamedTuple

import constants as K

from .consts import C, G, MPC_IN_KM
from .num import (PI, abs_, computation, cosmology, div, ensure_finite, exp, ln_1p, max_, min_, require_finite, shown, sin, sinh, sqrt)

ANCHOR = 16                              # a Simpson node is taken from exp again after this many steps: P4 measured 64 past K


class Params(NamedTuple):
    h0: float
    omega_m: float
    omega_r: float
    omega_lambda: float
    omega_k: float


def planck2018():
    m, r = K.preset_value("omega_m"), K.preset_value("omega_r")
    return Params(K.preset_value("h0"), m, r, 1.0 - m - r, 0.0)


def is_flat(p):
    return abs_(p.omega_k) < 1e-6 and abs_(p.omega_m + p.omega_r + p.omega_lambda - 1.0) < 1e-6


def validate(p, context):
    for name, value in zip(p._fields, p):
        if not math.isfinite(value):
            raise cosmology(f"{context}: {name} is {shown(value)}")
    if p.h0 <= 0.0:
        raise cosmology(f"{context}: h0 must be positive (got {shown(p.h0)})")


def e2_at(p, z1):
    return ((p.omega_r * z1 + p.omega_m) * z1 + p.omega_k) * (z1 * z1) + p.omega_lambda


def h0_si(p):
    return p.h0 / MPC_IN_KM


def require_physical_redshift(z, context):
    require_finite(z, context)
    if z < -1.0:
        raise cosmology(f"{context}: z < -1 is unphysical (got {shown(z)})")


def hubble_parameter(p, z):
    require_physical_redshift(z, "hubble_parameter")
    validate(p, "hubble_parameter")
    e2 = e2_at(p, 1.0 + z)
    if e2 < 0.0:
        raise cosmology(f"hubble_parameter: H²(z) < 0 at z = {shown(z)}")
    return ensure_finite(h0_si(p) * sqrt(e2), "hubble_parameter")


def expands_from(p, z1):
    """Whether E² is above 0 from 1 + z = z1 to today: at both, and where its slope is 0 between them (row A18)."""
    if e2_at(p, 1.0) <= 0.0 or e2_at(p, z1) <= 0.0:
        return False
    if p.omega_r >= 0.0 and p.omega_m >= 0.0 and p.omega_k >= 0.0:
        return True
    b = 3.0 * p.omega_m
    root = sqrt(b * b - 32.0 * p.omega_r * p.omega_k)
    s = b - root if b < 0.0 else b + root
    lo, hi = min_(1.0, z1), max_(1.0, z1)
    return not any(lo < x < hi and e2_at(p, x) <= 0.0 for x in (div(-4.0 * p.omega_k, s), div(-s, 8.0 * p.omega_r)))


def integrate_ln1pz(p, z, n, weight, context):
    """Simpson's rule in x = ln(1 + z) with n steps. A node comes from the one before, and afresh from exp every ANCHOR steps, and
    the sum is Neumaier's (row A5)."""
    require_finite(z, context)
    validate(p, context)
    if n < 1:                                                                                   # below 0 too: ADR 007 row 7
        raise computation(f"{context}: n must be at least 1")
    if z <= -1.0:
        raise cosmology(f"{context}: z must be > -1 (got {shown(z)})")
    if not expands_from(p, 1.0 + z):
        raise cosmology(f"{context}: H² is not above 0 all the way to z = {shown(z)}")
    h = ln_1p(z) / float(n)

    def integrand(z1):
        return div(z1 if weight else 1.0, sqrt(e2_at(p, z1)))

    def far_integrand(z1):
        """Where E² is an infinity: (1 + z)² comes out of the root (row A19)."""
        f = div(1.0, sqrt((p.omega_r * z1 + p.omega_m) * z1 + p.omega_k))
        return f if weight else f / z1
    ratio, half_ratio = exp(h), exp(0.5 * h)
    left, total, lost, f_left = 1.0, 0.0, 0.0, integrand(1.0)
    for i in range(n):
        if i + 1 == n:
            right = 1.0 + z
        elif (i + 1) % ANCHOR == 0:
            right = exp(float(i + 1) * h)
        else:
            right = left * ratio
        mid = left * half_ratio
        f_mid, f_right = integrand(mid), integrand(right)
        if f_right == 0.0:
            f_mid, f_right = far_integrand(mid) if f_mid == 0.0 else f_mid, far_integrand(right)
        term = f_left + 4.0 * f_mid + f_right
        t = total + term
        lost += (total - t) + term if abs_(total) >= abs_(term) else (term - t) + total
        total, f_left, left = t, f_right, right
    return ensure_finite(div((total + lost) * h / 6.0, h0_si(p)), context)


def critical_density(h):
    require_finite(h, "critical_density")
    return ensure_finite(3.0 / (8.0 * PI * G) * h * h, "critical_density")                                     # row A7


def deceleration_parameter_now(p):
    validate(p, "deceleration_parameter_now")
    return ensure_finite(p.omega_m / 2.0 + p.omega_r - p.omega_lambda, "deceleration_parameter_now")


def age_of_universe(p, z_max, n):
    return integrate_ln1pz(p, z_max, n, 0, "age_of_universe")


# ── expansion.rs ────────────────────────────────────────────────────────────────────────────────────────────────────

def comoving_distance(p, z, n):
    return ensure_finite(C * integrate_ln1pz(p, z, n, 1, "comoving_distance"), "comoving_distance")


def transverse_comoving_distance(p, z, n):
    d_c = comoving_distance(p, z, n)
    if p.omega_k == 0.0:
        return d_c
    d_h = hubble_distance(p)
    k = sqrt(abs_(p.omega_k))
    x = k * d_c / d_h
    return ensure_finite(d_h / k * (sinh(x) if p.omega_k > 0.0 else sin(x)), "transverse_comoving_distance")


def luminosity_distance(p, z, n):
    require_finite(z, "luminosity_distance")
    return ensure_finite((1.0 + z) * transverse_comoving_distance(p, z, n), "luminosity_distance")


def angular_diameter_distance(p, z, n):
    require_finite(z, "angular_diameter_distance")
    return ensure_finite(div(transverse_comoving_distance(p, z, n), 1.0 + z), "angular_diameter_distance")


def lookback_time(p, z, n):
    return integrate_ln1pz(p, z, n, 0, "lookback_time")


def hubble_distance(p):
    require_finite(p.h0, "hubble_distance")
    validate(p, "hubble_distance")
    return ensure_finite(div(C, h0_si(p)), "hubble_distance")


def scale_factor(z):
    require_physical_redshift(z, "scale_factor")
    return ensure_finite(div(1.0, 1.0 + z), "scale_factor")


def redshift_from_scale_factor(a):
    require_finite(a, "redshift_from_scale_factor")
    if a <= 0.0:
        raise cosmology(f"redshift_from_scale_factor: scale factor must be positive (got {shown(a)})")
    if 0.5 <= a <= 2.0:                                                                              # 1 − a is exact here (row A22)
        return ensure_finite((1.0 - a) / a, "redshift_from_scale_factor")
    return ensure_finite(1.0 / a - 1.0, "redshift_from_scale_factor")


def cmb_temperature(z):
    require_physical_redshift(z, "cmb_temperature")
    return ensure_finite(2.7255 * (1.0 + z), "cmb_temperature")
