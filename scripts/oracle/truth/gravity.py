"""Relativity, black holes, lensing and the expanding universe, exactly (ADR 008).

Written from definitions and the sources published.py cites, by another route than 1.0.1's formula wherever there is one:
speeds add as rapidities, a black hole's entropy is ∫ c² dM / T and its lifetime comes from the Stefan-Boltzmann law. The constants
are the sources' exact values (constants.py), so that a constant's own rounding counts against the model.
"""
import functools

import constants as K

from . import real as T
from .real import Real, atanh, cosh, exp, expm1, log, log1p, pi, sinh, sin, sqrt


@functools.cache
def _constant(name, prec):
    return Real(next(c.exact for c in K.constants() if c.name == name))


MOVED = {}                          # a constant the gate moves by half an ulp, for a function that starts from it as from an argument


def const(name):
    return _constant(name, T.PREC) + MOVED[name] if name in MOVED else _constant(name, T.PREC)


def C(): return const("C")
def G(): return const("G")
def HBAR(): return const("HBAR")
def KB(): return const("K_B")


def fail(why):
    raise ArithmeticError(why)


# ── special relativity ──────────────────────────────────────────────────────────────────────────────────────────────

def rapidity(v):
    b = Real(v) / C()
    return atanh(b) if abs(b) < 1 else fail("not below c")


def lorentz_factor(v): return cosh(rapidity(v))
def beta(v): return Real(v) / C()
def time_dilation(t, v): return t * lorentz_factor(v)
def length_contraction(x, v): return x / lorentz_factor(v)


def kinetic_energy(m, v):
    """(cosh φ − 1) mc² = 2 sinh²(φ/2) mc²."""
    s = sinh(rapidity(v) / 2)
    return 2 * s * s * m * C() ** 2


def total_energy(m, v): return lorentz_factor(v) * m * C() ** 2
def rest_energy(m): return m * C() ** 2
def relativistic_momentum(m, v): return m * C() * sinh(rapidity(v))


def velocity_addition(u, v):
    u, v = Real(u), Real(v)
    if abs(u) == C() or abs(v) == C():
        return fail("opposite light speeds") if u == -v else u if abs(u) == C() else v
    return C() * T.tanh(rapidity(u) + rapidity(v))


def doppler_factor(v): return exp(-rapidity(v))


def interval(ct, x, y, z):
    ct, x, y, z = map(Real, (ct, x, y, z))
    return x * x + y * y + z * z - ct * ct


def interval_type(ct, x, y, z):
    s2 = interval(ct, x, y, z)
    band = Real("1e-12") * sum((Real(c) * c for c in (ct, x, y, z)), Real(0))
    return "Timelike" if s2 < -band else "Spacelike" if s2 > band else "Lightlike"


def boost_x(ct, x, y, z, v):
    f = rapidity(v)
    return cosh(f) * ct - sinh(f) * x, cosh(f) * x - sinh(f) * ct, Real(y), Real(z)


# ── Schwarzschild ───────────────────────────────────────────────────────────────────────────────────────────────────

def schwarzschild_radius(m): return 2 * G() * m / C() ** 2


def lapse2(m, r):
    f = 1 - schwarzschild_radius(m) / r
    return f if f > 0 else fail("at or inside the horizon")


def gravitational_time_dilation(m, r): return sqrt(lapse2(m, r))
def gravitational_redshift(m, r): return 1 / sqrt(lapse2(m, r))
def schwarzschild_isco(m): return 6 * G() * m / C() ** 2                    # where the potential's two extrema meet: self_checks
def photon_sphere_radius(m): return 3 * G() * m / C() ** 2                  # the null potential's maximum: self_checks


def schwarzschild_orbital_velocity(m, r):
    """r dφ/dτ of the static observer: dφ/dt = √(GM/r³), and its clock runs √f slow."""
    r = Real(r)
    return r * sqrt(G() * m / r ** 3) / sqrt(lapse2(m, r)) if r > photon_sphere_radius(m) else fail("no circular orbit")


def effective_potential(rs, r, l, epsilon):
    q = Real(l) / r
    return (1 - Real(rs) / r) * (epsilon + q * q)


def light_deflection(m, b): return 4 * G() * m / (C() ** 2 * b)
def shapiro_delay(m, r1, r2, b): return 4 * G() * m / C() ** 3 * log(4 * (Real(r1) / b) * (Real(r2) / b))


# ── black holes ─────────────────────────────────────────────────────────────────────────────────────────────────────

def surface_gravity(m): return C() ** 4 / (4 * G() * m)


def hawking_temperature(m):
    """T = ħκ/2πck_B (Page 2004: T = κ/2π)."""
    return HBAR() * surface_gravity(m) / (2 * pi() * C() * KB())


def bekenstein_hawking_entropy(m):
    """dS = c² dM/T with T ∝ 1/M: S = Mc²/2T."""
    return m * C() ** 2 / (2 * hawking_temperature(m))


def evaporation_time(m):
    """dM/dt = −P/c², P = σT⁴ · 4πr_s² with σ = π²k⁴/60ħ³c², which goes as M⁻²: t = Mc²/3P. A black body's, as 1.0.1's 5120π says:
    Page's emission rates (2004 Eq. 15) are 1.6 to 14 times as large."""
    sigma = pi() ** 2 * KB() ** 4 / (60 * HBAR() ** 3 * C() ** 2)
    power = sigma * hawking_temperature(m) ** 4 * 4 * pi() * schwarzschild_radius(m) ** 2
    return m * C() ** 2 / (3 * power)


def from_mass(m):
    m = Real(m)
    return m, schwarzschild_radius(m), hawking_temperature(m), bekenstein_hawking_entropy(m), evaporation_time(m), surface_gravity(m)


# ── lensing ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# In space that is flat and does not expand, where D_ls = D_s − D_l: 1.0.1's simplification, documented in src/lensing.cyr.

def einstein_ring_radius(m, dl, ds):
    """θ where a ray deflected by 4GM/c²(θD_l) comes from the lens's own direction: θD_s = α D_ls."""
    dl, ds = Real(dl), Real(ds)
    return sqrt(4 * G() * m / C() ** 2 * (ds - dl) / (dl * ds)) if 0 < dl and dl < ds else fail("geometry")


def point_lens_magnification(u):
    u = Real(u)
    return (u * u + 2) / (u * sqrt(u * u + 4)) if u > 0 else fail("aligned")


def two_images(u):
    """The same from the lens equation u = x − 1/x: |μ₊| + |μ₋|, each |x⁴/(x⁴ − 1)|."""
    u = Real(u)
    d = sqrt(u * u + 4)
    return sum((abs(x ** 4 / (x ** 4 - 1)) for x in ((u + d) / 2, (u - d) / 2)), Real(0))


def critical_surface_density(dl, ds):
    dl, ds = Real(dl), Real(ds)
    return C() ** 2 * ds / (4 * pi() * G() * dl * (ds - dl)) if 0 < dl and dl < ds else fail("geometry")


# ── the universe: h0, Ω_m, Ω_r, Ω_Λ, Ω_k ────────────────────────────────────────────────────────────────────────────

def e2(p, z1):
    """E² as a function of 1 + z (Hogg 1999 Eq. 14, with radiation)."""
    h0, om, orad, ol, ok = p
    return orad * z1 ** 4 + om * z1 ** 3 + ok * z1 ** 2 + ol


def _e2(p, z1):
    v = e2(p, z1)
    return v if v > 0 else fail("H² is not positive")


def h0_si(p): return Real(p[0]) / const("MPC_IN_KM")
def hubble_parameter(*a): return h0_si(a[:5]) * sqrt(_e2(a[:5], 1 + Real(a[5])))
def critical_density(h): return 3 * Real(h) ** 2 / (8 * pi() * G())
def deceleration_now(h0, om, orad, ol, ok): return Real(om) / 2 + orad - ol
def hubble_distance(*p): return C() / h0_si(p)


def curved(p, dc):
    """The transverse comoving distance (Hogg 1999 Eq. 16)."""
    ok = Real(p[4])
    if ok == 0:
        return dc
    dh, k = hubble_distance(*p), sqrt(abs(ok))
    x = k * dc / dh
    return dh / k * (sinh(x) if ok > 0 else sin(x))


def scale_factor(z): return 1 / (1 + Real(z)) if Real(z) > -1 else fail("a is infinite")
def redshift(a): return 1 / Real(a) - 1 if Real(a) > 0 else fail("a is not positive")
def cmb_temperature(z): return Real("2.7255") * (1 + Real(z))


def self_checks():
    """The truths against what they are derived from: extrema, the images' sum, the first law, the published numbers."""
    bad = []

    def near(what, a, b, tol="1e-50"):
        if not abs(a / b - 1) < Real(tol):
            bad.append(f"{what}: {float(a)!r} and {float(b)!r}")
    m, h = Real("1.989e30"), Real("1e-30")
    rs, ph, isco = schwarzschild_radius(m), photon_sphere_radius(m), schwarzschild_isco(m)

    def d(f, x):
        return (f(x * (1 + h)) - f(x * (1 - h))) / (2 * h * x)
    if not abs(d(lambda r: effective_potential(rs, r, rs, 0), ph)) * ph < Real("1e-40"):
        bad.append("the photon sphere is not the null potential's extremum")
    l2 = lambda r: rs * r ** 2 / (2 * r - 3 * rs)  # noqa: E731  ℓ² of the circular orbit at r, from V' = 0
    if not abs(d(l2, isco)) / isco < Real("1e-40"):
        bad.append("the last stable orbit is not where the circular orbits' ℓ is least")
    near("the orbital speed at the last stable orbit, c/2", schwarzschild_orbital_velocity(m, isco), C() / 2)
    near("dS/dM and c²/T", d(bekenstein_hawking_entropy, m), C() ** 2 / hawking_temperature(m), "1e-40")
    near("dt/dM and c²/P", d(evaporation_time, m), 3 * evaporation_time(m) / m, "1e-40")
    lp2 = HBAR() * G() / C() ** 3
    near("S and k_B A/4l_P²", bekenstein_hawking_entropy(m), KB() * 4 * pi() * rs ** 2 / (4 * lp2))
    near("T and ħc³/8πGMk_B", hawking_temperature(m), HBAR() * C() ** 3 / (8 * pi() * G() * m * KB()))
    near("the lifetime and 5120πG²M³/ħc⁴", evaporation_time(m), 5120 * pi() * G() ** 2 * m ** 3 / (HBAR() * C() ** 4))
    for u in ("0.01", "0.7", "1", "3"):
        near(f"the magnification and its two images, u = {u}", point_lens_magnification(Real(u)), two_images(Real(u)))
    near("the speeds' sum and Einstein's formula", velocity_addition(1e8, 2e8), Real(3e8) / (1 + Real(2e16) / C() ** 2))
    near("(γ − 1)mc²", kinetic_energy(m, 1e8), (lorentz_factor(1e8) - 1) * m * C() ** 2, "1e-40")
    return bad
