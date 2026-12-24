"""Quantum fields, entropy bounds and the fixed point, exactly (ADR 008).

The one-loop running is the PDG's general b₀ = (11 C_A − 4 n_f T_R)/12π for any gauge group: SU(3) for QCD, and C_A = 0 with
one unit charge for QED. The vacuum sums and the bounds are written from their definitions.
"""
import published as P

from .gravity import C, G, HBAR, KB, const, e2, fail, schwarzschild_radius, bekenstein_hawking_entropy
from .real import Real, atanh, cos, log, log1p, pi, sin, sqrt


# ── momenta and propagators ─────────────────────────────────────────────────────────────────────────────────────────

def dot(e1, x1, y1, z1, e2_, x2, y2, z2):
    e1, x1, y1, z1 = map(Real, (e1, x1, y1, z1))
    return e1 * e2_ - x1 * x2 - y1 * y2 - z1 * z2


def mass_sq(*p): return dot(*p, *p)
def spatial_magnitude(e, x, y, z): return sqrt(Real(x) * x + Real(y) * y + Real(z) * z)
def mandelstam(sign, *a): return mass_sq(*(Real(p) + sign * Real(q) for p, q in zip(a[:4], a[4:])))


def scalar_propagator(e, x, y, z, m, eps):
    """i/(p² − m² + iε)."""
    a, eps = mass_sq(e, x, y, z) - Real(m) * m, Real(eps)
    d = a * a + eps * eps
    return eps / d, a / d


def gauge_propagator(e, x, y, z, eps):
    re, im = scalar_propagator(e, x, y, z, 0.0, eps)
    return -re, -im


def tree_level_amplitude(kinds, *a):
    """`kinds`: how many couplings, then a letter for each line (s: a scalar or fermion of 5 numbers, g: a photon of 4)."""
    n, lines = kinds
    out, a = (Real(1), Real(0)), list(a)
    for g in a[:n]:
        out = out[0] * g, out[1] * g
    a = a[n:]
    for k in lines:
        size = 5 if k == "s" else 4
        re, im = scalar_propagator(*a[:5], 1e-10) if k == "s" else gauge_propagator(*a[:4], 1e-10)
        out, a = (out[0] * re - out[1] * im, out[0] * im + out[1] * re), a[size:]
    return out


def position_space(m, t, big, n):
    """∫ dE/2π e^(−iEt) i/(E² − m² + i0) over |E| < Λ, the propagator of zero momentum, by 1.0.1's documented rule: the pole's cos(mt)/2m,
    and the principal value as n midpoints of the regular part on [0, Λ] plus the cutoff's logarithm."""
    m, t, big = map(Real, (m, t, big))
    if not (m > 0 and big > m):
        fail("the cutoff does not exceed the mass")
    step, total = big / n, Real(0)
    for k in range(n):
        e = (k + Real("0.5")) * step
        total = total + regular_part(m, t, e)
    pv = 2 * total * step - 2 * cos(m * t) * atanh(m / big) / m             # ln((Λ − m)/(Λ + m)), whose own quotient is 1 for a large Λ
    return cos(m * t) / (2 * m), pv / (2 * pi())


def regular_part(m, t, e):
    """(cos Et − cos mt)/(E² − m²), as the product of two sines, which keeps it for a small t and beside E = m."""
    x = e - m
    return -2 * sin((e + m) * t / 2) * (sin(x * t / 2) / x if not x == 0 else t / 2) / (e + m)


# ── one-loop running ────────────────────────────────────────────────────────────────────────────────────────────────

def twice_b0(ca, nf_tr):
    """2b₀, for dα/d ln μ: the PDG's b₀ is for ln μ²."""
    g = P.pdg2020_running()
    return 2 * (Real(g["C_A term"]) * ca - Real(g["n_f T_R term"]) * nf_tr) / (Real(g["over pi"]) * pi())


def qed(): return twice_b0(0, 1)
def qcd(n_f): return twice_b0(3, Real(n_f) / 2)
def beta(k, a): return -k * Real(a) ** 2


def running(k, a0, mu0, mu):
    """1/α(μ) = 1/α₀ + 2b₀ ln(μ/μ₀)."""
    inverse = 1 / Real(a0) + k * (log(Real(mu)) - log(Real(mu0)))
    return 1 / inverse if inverse > 0 else fail("past the Landau pole")


def running_rk4(k, a0, mu0, mu, n):
    """The classical Runge-Kutta rule for that equation, n steps in ln μ, without rounding. A coupling is above 0 short of the pole, so a
    rule that has stepped to 0 or below it has no result."""
    h, a = (log(Real(mu)) - log(Real(mu0))) / n, Real(a0)
    for _ in range(n):
        k1 = beta(k, a)
        k2 = beta(k, a + h / 2 * k1)
        k3 = beta(k, a + h / 2 * k2)
        k4 = beta(k, a + h * k3)
        a = a + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return a if a > 0 else fail("too few steps")


# ── vacuum energy ───────────────────────────────────────────────────────────────────────────────────────────────────

def zero_point_energy(omega): return HBAR() * omega / 2
def zero_point_energy_sum(size, n): return HBAR() * C() * pi() / (2 * Real(size)) * (n * (n + 1) // 2)
def casimir_force(d): return -pi() ** 2 * HBAR() * C() / (int(P.bordag01()["force"]) * Real(d) ** 4)
def casimir_energy(d): return -pi() ** 2 * HBAR() * C() / (int(P.bordag01()["energy"]) * Real(d) ** 3)


def cutoff_density(big):
    """½ ∫ d³k/(2π)³ |k| up to Λ = ½ · 4π/(2π)³ · Λ⁴/4."""
    return 4 * pi() / (2 * pi()) ** 3 * Real(big) ** 4 / 8


def dimreg_density(m, mu):
    m = Real(m)
    return m ** 4 / (64 * pi() ** 2) * (2 * (log(m) - log(Real(mu))) - Real("1.5"))


# ── scattering ──────────────────────────────────────────────────────────────────────────────────────────────────────

def differential_cross_section(m2, s): return Real(m2) / ((8 * pi()) ** 2 * Real(s))
def total_cross_section(m2, s): return 4 * pi() * differential_cross_section(m2, s)


def conserved(signs, *a):
    total, scale = [Real(0)] * 4, Real(0)
    for i, sign in enumerate(signs):
        for k in range(4):
            c = Real(a[4 * i + k])
            total[k], scale = total[k] + sign * c, scale + abs(c)
    return all(abs(t) <= Real("1e-9") * scale for t in total)


def mandelstam_identity(s, t, u, *masses):
    m2 = sum((Real(m) * m for m in masses), Real(0))
    s, t, u = map(Real, (s, t, u))
    return abs(s + t + u - m2) <= Real("1e-9") * (abs(s) + abs(t) + abs(u) + m2)


# ── entropy bounds ──────────────────────────────────────────────────────────────────────────────────────────────────

def planck_area(): return HBAR() * G() / C() ** 3
def bekenstein_bound(r, e): return 2 * pi() * KB() * Real(r) * e / (HBAR() * C())
def holographic_bound(a): return KB() * a / (4 * planck_area())
def information_bits(s): return Real(s) / (KB() * log(Real(2)))
def black_hole_bits(m): return information_bits(bekenstein_hawking_entropy(Real(m)))


def horizon_entropy(h):
    """A quarter of the area of the de Sitter horizon, c/H away."""
    return holographic_bound(4 * pi() * (C() / Real(h)) ** 2)


# ── the fixed point: h0, Ω_m, Ω_r, Ω_Λ, Ω_k and z ───────────────────────────────────────────────────────────────────

def _state(a):
    z1 = 1 + Real(a[5])
    if z1 < 0:
        fail("a is negative")
    total = e2(a[:5], z1)
    return a[:5], z1, total if total > 0 else fail("E² is not positive")


def held(x): return Real(0) if x < 0 else Real(1) if x > 1 else x


def cosmic_phase(*a):
    p, z1, _ = a[:5], 1 + Real(a[5]), None
    r, m, l = p[2] * z1 ** 4, p[1] * z1 ** 3, Real(p[3])
    return "RadiationDominated" if r >= m and r >= l else "MatterDominated" if m >= l else "DarkEnergyDominated"


def entropy_ratio(*a):
    p, _, total = _state(a)
    return held(Real(p[3]) / total)


def rest(p, z1):
    """E² − Ω_Λ, summed without Ω_Λ: no precision is enough to subtract one of any size."""
    return e2((*p[:3], 0, p[4]), z1)


def intensity(*a):
    """1 − Ω_Λ/E², the ratio held in [0, 1]."""
    p, z1, total = _state(a)
    return held(rest(p, z1) / total)


def slope(*a):
    """|d/dz (1 − Ω_Λ/E²)|, and 0 where the ratio is held at 0 or 1."""
    p, z1, total = _state(a)
    ratio = Real(p[3]) / total
    if ratio <= 0 or rest(p, z1) <= 0:
        return Real(0)
    return abs(ratio * (4 * p[2] * z1 ** 3 + 3 * p[1] * z1 ** 2 + 2 * p[4] * z1) / total)


def fixed_point(*a): return intensity(*a), entropy_ratio(*a), cosmic_phase(*a), entropy_ratio(*a)
def bridge(*a): return intensity(*a), intensity(*a), entropy_ratio(*a), slope(*a)


def scale_coupling_qed(mu): return running(qed(), const("ALPHA_MZ"), const("M_Z_GEV"), mu)
def scale_coupling_qcd(mu, n_f): return running(qcd(n_f), const("ALPHA_S_MZ"), const("M_Z_GEV"), mu)


def self_checks():
    bad = []

    def near(what, a, b, tol="1e-50"):
        if not abs(a / b - 1) < Real(tol):
            bad.append(f"{what}: {float(a)!r} and {float(b)!r}")
    h = Real("1e-30")
    near("QED's 2α²/3π", beta(qed(), Real("0.01")), 2 * Real("0.0001") / (3 * pi()))
    near("QCD's −(33 − 2n_f)α²/6π", beta(qcd(5), Real("0.1")), -23 * Real("0.01") / (6 * pi()))
    near("the running solves its equation", (running(qcd(5), 0.1, 91.0, Real(91) * (1 + h)) - running(qcd(5), 0.1, 91.0, Real(91) * (1 - h)))
         / (log1p(h) - log1p(-h)), beta(qcd(5), 0.1), "1e-28")
    near("the Casimir force and minus the energy's slope", casimir_force(Real("1e-6")),
         -(casimir_energy(Real("1e-6") * (1 + h)) - casimir_energy(Real("1e-6") * (1 - h))) / (2 * h * Real("1e-6")), "1e-28")
    near("Λ⁴/16π²", cutoff_density(Real(7)), Real(2401) / (16 * pi() ** 2))
    near("the regular part and the difference of cosines", regular_part(Real(1), Real("0.3"), Real(5)),
         (cos(Real("1.5")) - cos(Real("0.3"))) / 24)
    p = tuple(map(Real, ("67.4", "0.3", "0.001", "0.6", "0.099")))
    z = Real("0.7")
    near("the slope and the intensity's difference", slope(*p, z), (intensity(*p, z + h) - intensity(*p, z - h)) / (2 * h), "1e-28")
    near("πk_B c⁵/GħH²", horizon_entropy(Real("2e-18")), pi() * KB() * C() ** 5 / (G() * HBAR() * Real("2e-18") ** 2))
    near("the information of a hole and of its area", black_hole_bits(1e30),
         information_bits(holographic_bound(4 * pi() * schwarzschild_radius(Real(1e30)) ** 2)))
    return bad
