"""The quadratures of `cosmology`: 1.0.1's documented rule without rounding, and the exact integral it stands for.

The rule is Simpson's in x = ln(1 + z) with the caller's n steps; the truth gate holds the model to it (its rounding), and
`distances` measures how far the rule is from the integral, against what 1.0.1's documentation claims (ADR 008). Where H² is not
above 0 all the way there is no integral, wherever the nodes are.
"""
from .gravity import C, _e2, curved, e2, fail, h0_si, hubble_distance
from .real import Real, exp, log1p, sqrt


def least_e2(p, z):
    """The least E² between today and z. It is a polynomial in 1 + z, so that is at an end or where dE²/d(1 + z) is 0 between them."""
    ends, at = (Real(1), 1 + Real(z)), []
    _, om, orad, _, ok = map(Real, p)
    if orad == 0:
        at = [-2 * ok / (3 * om)] if om != 0 else []
    elif (d := 9 * om * om - 32 * orad * ok) >= 0:
        at = [(-3 * om + s * sqrt(d)) / (8 * orad) for s in (1, -1)]
    return min(e2(p, x) for x in (*ends, *(x for x in at if min(ends) < x and x < max(ends))))


def simpson(p, z, n, weight):
    """∫ w dz/((1 + z)H), w = 1 or 1 + z, by n steps in ln(1 + z)."""
    z = Real(z)
    if not z > -1:
        fail("z is not above −1")
    if not least_e2(p, z) > 0:
        fail("H² is not above 0 all the way")
    h = log1p(z) / n
    half, node, total = exp(h / 2), Real(1), Real(0)

    def f(z1):
        return (z1 if weight else 1) / sqrt(_e2(p, z1))
    left = f(node)
    for _ in range(n):
        mid = node * half
        node = mid * half
        right = f(node)
        total, left = total + left + 4 * f(mid) + right, right
    return total * h / 6 / h0_si(p)


def time(n, *a): return simpson(a[:5], a[5], n, 0)
def comoving(n, *a): return C() * simpson(a[:5], a[5], n, 1)
def transverse(n, *a): return curved(a[:5], comoving(n, *a))
def luminosity(n, *a): return (1 + Real(a[5])) * transverse(n, *a)
def angular(n, *a): return transverse(n, *a) / (1 + Real(a[5]))


def integral(p, z, weight, steps=256):
    """The exact integral, by Romberg's extrapolation of the rule: good to better than 1e-20 of itself for the presets."""
    rows = [simpson(p, z, steps << k, weight) for k in range(4)]
    for order in (4, 6, 8):
        rows = [b + (b - a) / (2 ** order - 1) for a, b in zip(rows, rows[1:])]
    return rows[-1]


def self_checks():
    """Closed forms: Einstein-de Sitter's time 2/3 (1 − (1+z)^(−3/2))/H₀ and distance, and Mattig's for Λ = 0 (Hogg 1999). And the least E²
    against 4,001 values of it."""
    bad = []

    def near(what, a, b, tol):
        if not abs(a / b - 1) < Real(tol):
            bad.append(f"{what}: off by {float(a / b - 1):.1e}")
    z = Real(3)
    eds = tuple(map(Real, (70, 1, 0, 0, 0)))
    near("Einstein-de Sitter's lookback time", integral(eds, z, 0), Real(2) / 3 * (1 - 1 / sqrt(Real(64))) / h0_si(eds), "1e-20")
    near("Einstein-de Sitter's distance", C() * integral(eds, z, 1), 2 * hubble_distance(*eds) * (1 - 1 / sqrt(Real(4))), "1e-20")
    for om in ("0.3", "1.7"):
        m = Real(om)
        p = (Real(70), m, Real(0), Real(0), 1 - m)
        mattig = hubble_distance(*p) * 2 * (2 - m * (1 - z) - (2 - m) * sqrt(1 + m * z)) / (m * m * (1 + z))
        near(f"Mattig's distance, Ω_m = {om}", curved(p, C() * integral(p, z, 1)), mattig, "1e-20")
    for om, orad, ol, z in (("0.3", 0, "1.72", 1100), (2, 0, "0.01", "-0.99"), ("-0.5", "0.01", 1, 1100), ("1.5", "-0.05", 1, 40), (0, "0.1", 2, 9), (1, 0, 1, 9)):
        om, orad, ol, end = map(Real, (om, orad, ol, z))
        p = (Real(70), om, orad, ol, 1 - om - orad - ol)
        near(f"the least E² to z = {z}, Ω_m = {float(om)}", min(e2(p, exp(log1p(end) * k / 4000)) for k in range(4001)), least_e2(p, z), "1e-3")
    return bad
