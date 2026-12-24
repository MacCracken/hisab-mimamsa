"""What the truth gate runs: for each function, its arguments, the model's call and the truth's (ADR 008).

A case's arguments are flat: floats are inputs whose half-ulp moves make the input spread; ints, strings and tuples are not
moved. `kinds` has one letter an output: r a real, cc a complex number compared as one, x a number that must be the exact one
rounded once, s a state that must be equal. What `size` draws is two times in three of a size the function is for, and one time anywhere in
binary64's range, so that a power or a product that leaves the range on the way to an ordinary result shows. A sampler with bounds of its own
(`pole`, `diagram`, `coupling`) stays inside them, and ADR 007 lists what is lost outside.
"""
import math
import sys
from typing import Callable, NamedTuple

import mpfr_ref as M
from model import bridge as B
from model import cosmology as CO
from model import quantum as QU
from model import relativity as RE
from model import unified as UN
from model import v101 as V
from model.consts import C
from model.num import MAX

from . import fields as F
from . import gravity as GR
from . import rules as RU
from . import signs as S
from .draws import lg


class Case(NamedTuple):
    name: str                       # module.function
    sample: Callable                # rng → arguments
    model: Callable                 # the port's formula
    truth: Callable
    kinds: str
    cost: int = 1                   # how much dearer a row is than the usual one
    edges: tuple = ()
    old: Callable = None            # 1.0.1's formula, where the port's differs
    holds: Callable = None          # (arguments, outputs) → what 1.0.1's documentation promises of a result, bit for bit
    refuses: Callable = None        # (arguments, exact outputs) → whether the port may refuse the row though the result is an ordinary number
    still: Callable = None          # the places of floats that are not moved: a class is decided from them, or they count as exact
    starts: tuple = ()              # constants the function starts from as from arguments, moved with them


# ── arguments ───────────────────────────────────────────────────────────────────────────────────────────────────────

def sgn(r):
    return r.choice((-1.0, 1.0))


def size(lo, hi):
    """A positive number: of these sizes, or of any."""
    return lambda r: lg(r, lo, hi) if r.random() < 0.67 else lg(r, 1e-307, 1e307)


def signed(draw):
    return lambda r: sgn(r) * draw(r)


def each(*draws):
    return lambda r: tuple(d(r) for d in draws)


mass, length, energy, time_ = size(1e-31, 1e42), size(1e-12, 1e27), size(1e-22, 1e60), size(1e-9, 1e18)


def speed(r):
    """Up to c, and down to 1e-290 m/s: far below that v/c has no digits left (ADR 007)."""
    return sgn(r) * r.choice((r.uniform(0.0, C), r.uniform(0.0, C), lg(r, 1e-3, 1e8), C * (1.0 - lg(r, 1.2e-16, 0.1)),
                              lg(r, 1e-290, 1.0)))


def slower(r):
    while True:
        v = speed(r)
        if abs(v) < C:
            return v


def two_speeds(r):
    u = slower(r)
    pick = r.randrange(5)
    if pick == 0:
        return u, -u * (1.0 - lg(r, 1e-16, 0.1))
    if pick == 1:
        s = sgn(r)
        return s * C * (1.0 - lg(r, 1.2e-16, 1e-6)), s * C * (1.0 - lg(r, 1.2e-16, 1e-6))
    if pick == 2:
        return sgn(r) * C, u
    return u, slower(r)


def event(r):
    """ct, x, y, z: anywhere, or on and beside the light cone, whatever the units."""
    k = r.choice((1.0, lg(r, 1e-3, 1e20), lg(r, 1e-300, 1e150)))
    a, b, c = r.choice(((3, 4, 0), (1, 2, 2), (2, 3, 6), (0, 0, 1)))
    if r.random() < 0.5:
        n = math.sqrt(a * a + b * b + c * c) * (1.0 + r.choice((0.0, sgn(r) * lg(r, 1e-9, 1.0))))
        return tuple(sgn(r) * k * x for x in (n, a, b, c))
    return tuple(sgn(r) * k * lg(r, 0.01, 10.0) for _ in range(4))


def light(r):
    """A photon along x, and a speed."""
    k = sgn(r) * lg(r, 1e-3, 1e20)
    return k, sgn(r) * k, 0.0, 0.0, slower(r)


def outside(least):
    """A mass and a radius outside `least` Schwarzschild radii, often just outside. A radius below 1e-300 m has no digits left (ADR 007)."""
    def draw(r):
        while True:
            m = mass(r)
            rs = RE.schwarzschild_radius(m)
            x = rs * least * (1.0 + r.choice((lg(r, 1e-15, 1.0), lg(r, 0.1, 1e12))))
            if rs > 1e-300 and x < 1e300:
                return m, x
    return draw


def orbit(r):
    """Outside 1.5 Schwarzschild radii; one time in four a mass and a radius of any size, far outside, where GM/r can leave the range."""
    if r.random() < 0.75:
        return outside(1.5)(r)
    while True:
        m, x = lg(r, 1e-307, 1e307), lg(r, 1e-307, 1e307)
        if x > 1e3 * RE.schwarzschild_radius(m):
            return m, x


def lens(r):
    ds = length(r)
    return ds * r.choice((r.uniform(0.01, 0.99), 1.0 - lg(r, 1e-12, 0.1), lg(r, 1e-9, 0.1))), ds


def potential(r):
    x = length(r)
    return (x * r.choice((lg(r, 1e-9, 1.0), r.uniform(0.0, 2.0), 1.0 + sgn(r) * lg(r, 1e-15, 0.1), 0.0)), x,
            sgn(r) * x * r.choice((lg(r, 1e-3, 1e3), lg(r, 1e-100, 1e100))))


def spacelike(r):
    """An |ℓ| close to r, where (ℓ/r)² − 1 is a small difference."""
    x = length(r)
    return x * r.uniform(0.0, 2.0), x, sgn(r) * x * (1.0 + sgn(r) * lg(r, 1e-15, 0.1))


def echo(r):
    b = length(r)
    r1, r2 = (min(b * r.choice((lg(r, 1.0, 1e6), lg(r, 1.0, 1e100), lg(r, 1.0, 1e300))), 1e307) for _ in range(2))
    return mass(r), max(r1, b), max(r2, b), b


def universe(r):
    """h0, Ω_m, Ω_r, Ω_Λ, Ω_k: Planck's, flat, curved, without Λ or matter or radiation, and not closed at all."""
    pick = r.randrange(6)
    if pick == 0:
        return tuple(CO.planck2018())
    h0, om, orad = lg(r, 1.0, 1000.0), r.choice((r.uniform(0.01, 2.0), 1.0, 0.0)), r.choice((lg(r, 1e-6, 1e-3), 0.0))
    ok = r.choice((0.0, 0.0, r.uniform(-0.5, 0.9), sgn(r) * lg(r, 1e-12, 0.1)))
    if pick == 1:
        ok = 1.0 - om - orad
        return h0, om, orad, 0.0, ok
    if pick == 2:
        return h0, om, orad, r.uniform(-0.5, 2.0), ok
    return h0, om, orad, 1.0 - om - orad - ok, ok


def redshift(r):
    return r.choice((r.uniform(0.0, 10.0), r.uniform(-0.99, 2.0), lg(r, 1e-12, 1.0), lg(r, 1.0, 1e4), -1.0 + lg(r, 1e-15, 0.1)))


def epoch(far):
    """A universe and a redshift it reaches; one time in six any redshift up to `far`."""
    def draw(r):
        while True:
            p, z = universe(r), redshift(r) if r.random() < 0.83 else lg(r, 1.0, far)
            z1, h0, om, orad, ol, ok = 1.0 + z, *p
            sq = z1 * z1
            terms = (orad * sq * sq if z1 < 1e76 else 0.0, om * z1 * sq if z1 < 1e76 else 0.0, ok * sq if z1 < 1e76 else 0.0, ol)
            if z1 >= 1e76 and om + orad > 0.0 and ok >= 0.0 or math.fsum(terms) > 1e-3 * max(map(abs, terms)):
                return (*p, z)
    return draw


def loitering(r):
    """A closed universe whose Ω_Λ is near the one past which it has bounced and had no beginning, on either side of it: 4Ω_m c³, where
    4c³ − 3c = (1 − Ω_m)/Ω_m (Carroll, Press and Turner 1992, equation 11, whose cos or cosh of a third of an angle is that c). c is what is
    drawn, so that Ω_m, of 0.05 to 1, comes from it by plain arithmetic."""
    h0, c = lg(r, 1.0, 1000.0), r.uniform(0.8661, 1.8292)
    om = 1.0 / (1.0 + c * (4.0 * c * c - 3.0))
    ol = 4.0 * om * c * c * c * (1.0 + sgn(r) * lg(r, 1e-9, 0.3))
    return h0, om, 0.0, ol, 1.0 - om - ol


def path(r):
    """n, a universe and a redshift, with H² well above 0 all the way; one time in six a universe that all but stops, or has bounced."""
    if r.randrange(6) == 0:
        return (r.choice((1, 2, 3, 10, r.randrange(1, 101), r.randrange(60, 200))), *loitering(r), lg(r, 1.0, 1e4))
    while True:
        p, z = universe(r), redshift(r)
        if all(CO.e2_at(CO.Params(*p), M.pow(1.0 + z, k / 16.0)) > 1e-2 for k in range(17)):
            return (r.choice((1, 2, 3, 10, r.randrange(1, 101), r.randrange(60, 200))), *p, z)


def far_path(r):
    """The same, and one time in six a redshift up to 1e300, where E² may pass the largest double. A universe of Ω_Λ alone is refused there, and
    the distance across curved space loses digits by its sinh (ADR 007), so neither is asked for one."""
    a = path(r)
    return (*a[:6], lg(r, 1e4, 1e300)) if r.randrange(6) == 0 and a[5] >= 0.0 and any((a[2], a[3], a[5])) else a


def momentum(r, least=1e-306, most=1e153):
    k = lg(r, 1e-4, 1e4) if r.random() < 0.67 else lg(r, least, most)
    return tuple(sgn(r) * k * lg(r, 0.01, 10.0) for _ in range(4))


def square_in_range(r):
    """For a propagator: above 1e-140 GeV, where p² keeps its digits (ADR 007 records what is lost below)."""
    return momentum(r, 1e-138)


def on_shell(r, momentum=square_in_range):
    """A momentum and a mass: free of each other, beside the shell, or on it exactly. A shell missed by rounding alone is not here:
    p² − m² is then noise far above ε, and no arithmetic can tell on which side of the pole the row is."""
    if r.random() < 0.2:
        k = 2.0 ** r.randrange(-60, 60)
        return 5.0 * k, 3.0 * k, 0.0, 0.0, 4.0 * k
    e, x, y, z = momentum(r)
    x, y, z = (0.3 * min(abs(q), abs(e)) for q in (x, y, z))
    m2 = e * e - x * x - y * y - z * z
    if r.random() < 0.5 and m2 > 0.0:
        return e, x, y, z, math.sqrt(m2) * (1.0 + sgn(r) * lg(r, 1e-12, 0.1))
    return e, x, y, z, r.choice((0.0, 0.000511, 0.1056, 91.1876, lg(r, 1e-6, 1e6)))


def regulator(r):
    return r.choice((1e-10, 1e-10, lg(r, 1e-15, 1.0)))


def coupling(r):
    return r.choice((lg(r, 1e-3, 1.0), 0.1179, 1.0 / 137.0, lg(r, 1e-150, 1e150)))


def flavours(r):
    """Two times in three under 17, where QCD is asymptotically free, and else any number that the port takes."""
    return r.randrange(17 if r.random() < 0.67 else 256)


MANY_FLAVOURS = ((1000.0, 17), (1000.0, 20), (2.0, 255))              # from 17 on α_s rises with μ, as α does: μ, n_f


def scales(r):
    mu0 = r.choice((91.1876, lg(r, 1e-3, 1e16), lg(r, 1e-290, 1e290)))
    return mu0, mu0 * r.choice((lg(r, 1e-3, 1e14), 1.0 + sgn(r) * lg(r, 1e-12, 0.1)))


def run_args(r):
    """α₀, μ₀, μ, for the closed forms: one time in six two scales whose quotient is anywhere, or nowhere, in range."""
    if r.random() < 0.17:
        return lg(r, 1e-3, 0.3), lg(r, 1e-300, 1e300), lg(r, 1e-300, 1e300)
    return (r.choice((0.1179, lg(r, 1e-4, 1.0), lg(r, 1e-150, 1.0))), *scales(r))


def rk4_args(qcd):
    """α₀, μ₀, μ, [n_f,] n, with steps short enough for the rule to follow the running: a step over which 1/α changes by more than
    itself is past what Runge-Kutta's method can do, whatever the arithmetic."""
    def draw(r):
        while True:
            a, (mu0, mu) = r.choice((0.1179, lg(r, 1e-3, 0.5))), scales(r)
            n, n_f = r.choice((1, 2, 3, 10, 100, r.randrange(1, 200))), flavours(r) if qcd else 0
            k = (33 - 2 * n_f) / (6 * math.pi) if qcd else -2 / (3 * math.pi)
            x = M.log(mu / mu0)
            if 1 + k * a * x > 0.05 and abs(k * a * x) / n < 0.5 * min(1.0, 1 + k * a * x):
                return (a, mu0, mu, n_f, n) if qcd else (a, mu0, mu, n)
    return draw


def pole(r):
    m = r.choice((1.0, 0.000511, lg(r, 1e-3, 1e3)))
    big = m * r.choice((lg(r, 1.1, 100.0), lg(r, 1.1, 100.0), lg(r, 1e3, 1e15), 1.0 + lg(r, 1e-9, 0.1)))
    n = r.choice((1, 16, 64, 256))
    return m, sgn(r) * r.choice((0.0, lg(r, 1e-4, 1.0) * n / big, lg(r, 1e-6, 10.0) / m)), big, n


def beside(r):
    """At t = 0 the logarithm is alone: a cutoff from the next f64 above the mass on, to both sides of where its form changes."""
    m = r.choice((1.0, 0.000511, 0.139, 125.0, lg(r, 1e-3, 1e3)))
    big = m * (1.0 + r.choice((lg(r, 1e-16, 1e-9), lg(r, 1e-9, 1.0), lg(r, 1.0, 10.0))))
    return m, 0.0, max(big, math.nextafter(m, math.inf)), 16


def diagram(r):
    """Couplings and up to three lines, whose propagators multiply inside binary64's range (ADR 007 records what is lost outside)."""
    n, lines = r.randrange(0, 4), "".join(r.choice("sg") for _ in range(r.randrange(0, 4)))
    out = [sgn(r) * lg(r, 1e-3, 1e2) for _ in range(n)]
    for k in lines:
        m = on_shell(r, lambda r: momentum(r, 1e-30, 1e30))
        out += m if k == "s" else m[:4]
    return ((n, lines), *out)


def tree_model(tree):
    def call(kinds, *a):
        n, lines = kinds
        found, rest = [], list(a[n:])
        for k in lines:
            p, rest = QU.FourMomentum(*rest[:4]), rest[4:]
            m = rest.pop(0) if k == "s" else 0.0
            found.append(QU.InternalLine("Scalar" if k == "s" else "Photon", p, m))
        return tree(a[:n], found)
    return call


def legs(r):
    """Two to four external lines, conserved to the last bits or off by some part."""
    n, signs, total, out = r.randrange(1, 3), [], [0.0] * 4, []
    for _ in range(n):
        p = momentum(r)
        signs.append(1)
        out += p
        total = [t + c for t, c in zip(total, p)]
    k = r.uniform(0.1, 0.9)
    off = 1.0 + r.choice((0.0, 0.0, lg(r, 1e-14, 1e-11), lg(r, 1e-7, 0.1)))
    first = [t * k for t in total]
    return ((*signs, -1, -1), *out, *first, *((t - f) * off for t, f in zip(total, first)))


def legs_model(check):
    return lambda signs, *a: check([QU.ExternalLine("Scalar", QU.FourMomentum(*a[4 * i:4 * i + 4]), s > 0) for i, s in enumerate(signs)])


def invariants(r):
    k = lg(r, 1e-6, 1e12) if r.random() < 0.67 else lg(r, 1e-290, 1e290)
    masses = [math.sqrt(k) * lg(r, 1e-3, 1.0) for _ in range(r.randrange(0, 5))]
    s, t = k * r.uniform(1.0, 5.0), -k * r.uniform(0.0, 1.0)
    u = math.fsum(m * m for m in masses) - s - t                          # sum() of floats adds otherwise before Python 3.12
    return (s, t, u * (1.0 + r.choice((0.0, 0.0, lg(r, 1e-14, 1e-11), lg(r, 1e-7, 0.1)))), *masses)


PARAMS = lambda f: lambda *a: f(CO.Params(*a[:5]), *a[5:])                     # noqa: E731
RULE = lambda f: lambda n, *a: f(CO.Params(*a[:5]), a[5], n)                   # noqa: E731
P4 = lambda f: lambda *a: f(QU.FourMomentum(*a[:4]), *a[4:])                   # noqa: E731
P44 = lambda f: lambda *a: f(QU.FourMomentum(*a[:4]), QU.FourMomentum(*a[4:]))  # noqa: E731
EV = lambda f: lambda *a: f(RE.FourVector(*a[:4]), *a[4:])                     # noqa: E731
PLANCK = tuple(CO.planck2018())
LAMBDA = (70.0, 1.0, 0.0, 1e80, 0.0, 0.0)              # an Ω_Λ whose difference from E² is past the truth's 256 bits
kind_of = lambda r: r.choice(("Timelike", "Null", "Spacelike"))                # noqa: E731
eps_of = lambda f: lambda rs, x, l, k: f(rs, x, l, {"Timelike": 1, "Null": 0, "Spacelike": -1}[k])  # noqa: E731
in_c = lambda a, out: abs(out[0]) <= C                                         # noqa: E731
first, second, both = lambda i: i == 0, lambda i: i == 1, lambda i: True       # speeds that are taken as they are (row A16)  # noqa: E731
unit_ = lambda *ks: lambda a, out: all(0.0 <= out[k] <= 1.0 for k in ks)       # noqa: E731
sizes = lambda xs: sum((abs(GR.Real(x)) for x in xs), GR.Real(0))              # noqa: E731


# ── the cases ───────────────────────────────────────────────────────────────────────────────────────────────────────

BESIDE_C = tuple((s * v,) for v in (0.5 * C, math.nextafter(0.5 * C, 0.0), C - 1000.0, C - 1.0, math.nextafter(C, 0.0)) for s in (1.0, -1.0))
RELATIVITY = [
    # A speed is not moved: c − v is exact beside c, so γ has all its digits there, and none is lost to v's own last place (row A16).
    Case("lorentz.lorentz_factor", each(slower), RE.lorentz_factor, GR.lorentz_factor, "r", old=V.lorentz_factor, still=first,
         edges=BESIDE_C),
    Case("lorentz.beta", each(signed(size(1e-3, 3e8))), RE.beta, GR.beta, "r"),
    Case("lorentz.time_dilation", each(signed(time_), slower), RE.time_dilation, GR.time_dilation, "r", still=second),
    Case("lorentz.length_contraction", each(signed(length), slower), RE.length_contraction, GR.length_contraction, "r", still=second),
    Case("lorentz.kinetic_energy", each(signed(mass), slower), RE.kinetic_energy, GR.kinetic_energy, "r", old=V.kinetic_energy, still=second,
         edges=((1e300, 1e-160), (1.0, 1.0), (1e-30, 1e-150))),
    Case("lorentz.total_energy", each(signed(mass), slower), RE.total_energy, GR.total_energy, "r", still=second),
    Case("lorentz.rest_energy", each(signed(mass)), RE.rest_energy, GR.rest_energy, "r"),
    Case("lorentz.relativistic_momentum", each(signed(mass), slower), RE.relativistic_momentum, GR.relativistic_momentum, "r", still=second),
    Case("lorentz.velocity_addition", two_speeds, RE.velocity_addition, GR.velocity_addition, "r", old=V.velocity_addition, holds=in_c,
         still=both, edges=((C, 0.0), (C, C), (C, -math.nextafter(C, 0.0)), (-C, math.nextafter(C, 0.0)), (0.0, 0.0), (0.5 * C, 0.5 * C),
                            (C - 1.0, 2.0 - C), (math.nextafter(C, 0.0), 1.0 - C))),
    Case("lorentz.doppler_factor", each(slower), RE.doppler_factor, GR.doppler_factor, "r", old=V.doppler_factor, still=first,
         edges=BESIDE_C),
    Case("lorentz.invariant_interval", event, EV(RE.invariant_interval), GR.interval, "r"),
    Case("lorentz.interval_type", event, EV(RE.interval_type), GR.interval_type, "s", old=EV(V.interval_type),
         edges=((5.0, 3.0, 4.0, 0.0), (1e-200, 0.0, 0.0, 0.0), (0.0, 1e200, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0), (1.7e308, 0.0, 1.0, 0.0))),
    Case("lorentz.boost_x", lambda r: (*event(r), slower(r)), EV(RE.boost_x), GR.boost_x, "rrrr", still=lambda i: i == 4,
         refuses=lambda a, out: max(map(abs, out)) > RE.MAX_COMPONENT),        # no four-vector is larger
    # Light as it is, ct = ±x, whose energy and momentum go by the Doppler factor: there the inputs' spread would excuse β's rounding.
    Case("lorentz.boost_x_of_light", light, EV(RE.boost_x), GR.boost_x, "rrrr", old=EV(V.boost_x), still=both,
         edges=tuple((1.0, way, 0.0, 0.0, v) for way in (1.0, -1.0) for (v,) in BESIDE_C)),
    Case("metric.schwarzschild_radius", each(mass), RE.schwarzschild_radius, GR.schwarzschild_radius, "r", edges=((0.0,),)),
    Case("metric.gravitational_time_dilation", outside(1.0), RE.gravitational_time_dilation, GR.gravitational_time_dilation, "r"),
    Case("metric.gravitational_redshift", outside(1.0), RE.gravitational_redshift, GR.gravitational_redshift, "r"),
    Case("metric.schwarzschild_isco", each(mass), RE.schwarzschild_isco, GR.schwarzschild_isco, "r"),
    Case("metric.photon_sphere_radius", each(mass), RE.photon_sphere_radius, GR.photon_sphere_radius, "r"),
    Case("metric.schwarzschild_orbital_velocity", orbit, RE.schwarzschild_orbital_velocity, GR.schwarzschild_orbital_velocity,
         "r", old=V.schwarzschild_orbital_velocity, holds=in_c, edges=((1.0, 1e300), (1e-30, 1e290), (1e-307, 1e-270))),
    Case("black_hole.hawking_temperature", each(mass), RE.hawking_temperature, GR.hawking_temperature, "r", old=V.hawking_temperature,
         edges=((1e-280,),)),
    Case("black_hole.bekenstein_hawking_entropy", each(mass), RE.bekenstein_hawking_entropy, GR.bekenstein_hawking_entropy, "r",
         old=V.bekenstein_hawking_entropy),
    Case("black_hole.evaporation_time", each(mass), RE.evaporation_time, GR.evaporation_time, "r", old=V.evaporation_time,
         edges=((1e105,),)),
    Case("black_hole.surface_gravity", each(mass), RE.surface_gravity, GR.surface_gravity, "r"),
    Case("black_hole.from_mass", each(lambda r: lg(r, 1e-60, 1e60)), RE.from_mass, GR.from_mass, "rrrrrr"),
    # The two radii are not moved: r − r_s is exact beside the horizon, so the potential has its digits there (row A17).
    Case("geodesic.schwarzschild_effective_potential", lambda r: (*potential(r), kind_of(r)), RE.schwarzschild_effective_potential,
         eps_of(GR.effective_potential), "r", old=V.schwarzschild_effective_potential, still=lambda i: i < 2,
         edges=((0.0, 1e155, 1e150, "Null"), (0.0, 1e-170, 1e-170, "Timelike"), (2953.0, 2953.000001, 5000.0, "Timelike"),
                *((1.0, 1.0 + 2.0 ** -52, 1e155, k) for k in ("Timelike", "Null", "Spacelike")), (1.0, 1.0, 1e155, "Timelike"))),
    Case("geodesic.spacelike_beside_its_zero", lambda r: (*spacelike(r), "Spacelike"), RE.schwarzschild_effective_potential,
         eps_of(GR.effective_potential), "r", old=V.schwarzschild_effective_potential, still=both),
    Case("geodesic.light_deflection_weak_field", each(mass, length), RE.light_deflection_weak_field, GR.light_deflection, "r",
         old=V.light_deflection_weak_field, edges=((1e300, 1e292), (1e300, 1e-10))),
    Case("geodesic.shapiro_delay", echo, RE.shapiro_delay, GR.shapiro_delay, "r", old=V.shapiro_delay,
         edges=((1.989e30, 1e300, 1e300, 1e-300), (1.989e30, 1.496e11, 1.496e11, 1e-143), (1.989e30, 1e26, 1e26, 1e-129))),
    Case("lensing.einstein_ring_radius", lambda r: (mass(r), *lens(r)), RE.einstein_ring_radius, GR.einstein_ring_radius, "r",
         old=V.einstein_ring_radius, edges=((0.0, 1.0, 2.0),)),
    Case("lensing.point_lens_magnification", each(size(1e-6, 1e4)), RE.point_lens_magnification, GR.point_lens_magnification, "r",
         edges=((1.0,), (math.nextafter(1.0, 0.0),))),
    Case("lensing.critical_surface_density", lens, RE.critical_surface_density, GR.critical_surface_density, "r",
         old=V.critical_surface_density),
]

def in_e2s_range(*a):
    """H(z), which the port refuses where E² or (1 + z)² passes the largest double: there, and nowhere else (ADR 007, what stays)."""
    z1 = 1 + GR.Real(a[5])
    return GR.fail("E² leaves the range") if max(z1 * z1, GR.e2(a[:5], z1)) > sys.float_info.max else GR.hubble_parameter(*a)


COSMOLOGY = [
    Case("friedmann.hubble_parameter", epoch(1e300), PARAMS(CO.hubble_parameter), in_e2s_range, "r",
         edges=tuple((*p, z) for p, at in ((PLANCK, 1.182e78), ((70.0, 1.0, 0.0, 0.0, 0.0), 5.643e102), ((70.0, 0.0, 0.0, 0.0, 1.0), 1.3407e154),
                                           ((70.0, 0.0, 0.0, 1.0, 0.0), 1.3407e154)) for z in (0.999 * at, 1.001 * at, 1e300))),
    Case("friedmann.critical_density", each(size(1e-19, 1e-10)), CO.critical_density, GR.critical_density, "r", old=V.critical_density,
         edges=((1e-158,),)),
    Case("friedmann.deceleration_parameter_now", universe, PARAMS(CO.deceleration_parameter_now), GR.deceleration_now, "r"),
    Case("friedmann.age_of_universe", far_path, RULE(CO.age_of_universe), RU.time, "r", 8, old=RULE(V.age_of_universe),
         # ... and H² < 0 for z of 0.5201 to 0.5642, by the one root of its slope with radiation, and of 0.7172 to 48.00, by the other,
         # which the one step goes over
         edges=((100, *PLANCK, 1100.0), (3000, *PLANCK, 1100.0), (1, 70.0, 0.1, 0.5, 3.01, -2.61, 9.0), (1, 70.0, -0.5, 0.01, 1.0, 0.49, 3000.0))),
    Case("expansion.lookback_time", far_path, RULE(CO.lookback_time), RU.time, "r", 8, old=RULE(V.lookback_time),
         edges=((3000, *PLANCK, 3.0),)),
    Case("expansion.comoving_distance", far_path, RULE(CO.comoving_distance), RU.comoving, "r", 8, old=RULE(V.comoving_distance),
         edges=((3000, *PLANCK, 1100.0), (100, 70.0, 0.0, 0.0, 0.0, 1.0, 1e300), (100, 70.0, 0.0, 0.0, 0.5, 0.5, 1e300))),
    Case("expansion.transverse_comoving_distance", path, RULE(CO.transverse_comoving_distance), RU.transverse, "r", 8,
         old=RULE(V.transverse_comoving_distance), edges=((3000, 70.0, 0.3, 1e-4, 0.5999, 0.1, 1100.0),)),
    Case("expansion.luminosity_distance", path, RULE(CO.luminosity_distance), RU.luminosity, "r", 8, old=RULE(V.luminosity_distance),
         edges=((3000, *PLANCK, 1100.0), (10, 70.0, 0.3, 0.0, 1.72, -1.02, 1100.0), (1, 70.0, 2.0, 0.0, 0.01, -1.01, -0.99))),
    Case("expansion.angular_diameter_distance", path, RULE(CO.angular_diameter_distance), RU.angular, "r", 8,
         old=RULE(V.angular_diameter_distance), edges=((3000, *PLANCK, 1100.0),)),
    Case("expansion.hubble_distance", lambda r: (size(1.0, 1e3)(r), *universe(r)[1:]), PARAMS(CO.hubble_distance), GR.hubble_distance, "r"),
    Case("expansion.scale_factor", each(redshift), CO.scale_factor, GR.scale_factor, "r"),
    # a is not moved: 1 − a is exact beside 1, so a small redshift has its digits (row A22).
    Case("expansion.redshift_from_scale_factor", each(lambda r: r.choice((lg(r, 1e-300, 1e300), lg(r, 1e-4, 10.0), 1.0 - lg(r, 1e-15, 0.1),
         1.0 + lg(r, 1e-15, 0.1)))), CO.redshift_from_scale_factor, GR.redshift, "r", old=V.redshift_from_scale_factor, still=first,
         edges=((0.999999999999,), (0.5,), (math.nextafter(0.5, 0.0),), (2.0,), (math.nextafter(2.0, 3.0),))),
    Case("expansion.cmb_temperature", each(redshift), CO.cmb_temperature, GR.cmb_temperature, "r"),
]

QUANTUM = [
    Case("quantum_field.invariant_mass_sq", momentum, P4(QU.invariant_mass_sq), F.mass_sq, "r"),
    Case("quantum_field.spatial_magnitude", momentum, P4(QU.spatial_magnitude), F.spatial_magnitude, "r", old=P4(V.spatial_magnitude),
         edges=((0.0, 0.0, 0.0, 0.0), (1.0, 1.3e154, 1.3e154, 1.3e154), (0.0, 5e-324, 0.0, 0.0))),
    Case("quantum_field.dot", lambda r: (*momentum(r), *momentum(r)), P44(QU.dot), F.dot, "r"),
    Case("propagator.scalar_propagator", lambda r: (*on_shell(r), regulator(r)), P4(QU.scalar_propagator), F.scalar_propagator, "rr",
         old=P4(V.scalar_propagator), edges=((2e77, 0.0, 0.0, 0.0, 1.0, 1e-10), (1e100, 0.0, 0.0, 0.0, 1.0, 1e-10))),
    Case("propagator.gauge_boson_propagator", lambda r: (*square_in_range(r), regulator(r)), P4(QU.gauge_boson_propagator), F.gauge_propagator,
         "rr", old=P4(V.gauge_boson_propagator), edges=((2e77, 0.0, 0.0, 0.0, 1e-10), (1.0, 1.0, 0.0, 0.0, 1e-10))),
    Case("propagator.scalar_propagator_position_space", pole, lambda m, t, big, n: QU.scalar_propagator_position_space(m, t, n, big),
         F.position_space, "rr", 10, old=lambda m, t, big, n: V.scalar_propagator_position_space(m, t, n, big),
         edges=((1.0, 0.0, 1e8, 16), (1.0, 0.0, 1e12, 16), (1.0, 0.0, 1e17, 16), (1.0, 0.0, 1e80, 16), (1.0, 0.1, 50.0, 4096))),
    # Λ − m is exact beside the mass, so what the spread would excuse there is the formula's own (row A4).
    Case("propagator.cutoff_beside_the_mass", beside, lambda m, t, big, n: QU.scalar_propagator_position_space(m, t, n, big),
         F.position_space, "rr", still=lambda i: True, edges=((1.0, 0.0, math.nextafter(1.0, 2.0), 16), (0.139, 0.0, 0.13900000001, 16))),
    Case("coupling.beta_qed_one_loop", each(signed(coupling)), QU.beta_qed_one_loop, lambda a: F.beta(F.qed(), a), "r"),
    Case("coupling.beta_qcd_one_loop", lambda r: (sgn(r) * coupling(r), r.randrange(256)), QU.beta_qcd_one_loop,
         lambda a, n_f: F.beta(F.qcd(n_f), a), "r"),
    Case("coupling.running_coupling_qed_analytic", run_args, QU.running_coupling_qed_analytic, lambda *a: F.running(F.qed(), *a), "r",
         old=V.running_coupling_qed_analytic, edges=((0.1, 1e200, 1e-200),)),
    Case("coupling.running_coupling_qcd_analytic", lambda r: (*run_args(r), flavours(r)), QU.running_coupling_qcd_analytic,
         lambda a, m0, m, n_f: F.running(F.qcd(n_f), a, m0, m), "r", old=V.running_coupling_qcd_analytic,
         edges=((0.1179, 1e-200, 1e200, 5), *((0.1179, 91.1876, mu, k) for mu, k in MANY_FLAVOURS))),
    Case("coupling.running_coupling_qed", rk4_args(False), QU.running_coupling_qed, lambda a, m0, m, n: F.running_rk4(F.qed(), a, m0, m, n),
         "r", 5, old=V.running_coupling_qed, edges=((1.0 / 137.0, 91.1876, 1e16, 10000), (1e200, 91.0, 1.0, 1), (1.0, 1e16, 0.001, 1))),
    Case("coupling.running_coupling_qcd", rk4_args(True), QU.running_coupling_qcd,
         lambda a, m0, m, n_f, n: F.running_rk4(F.qcd(n_f), a, m0, m, n), "r", 5, old=V.running_coupling_qcd,
         edges=((0.1179, 91.1876, 1000.0, 5, 100), (0.1179, 91.1876, 1000.0, 5, 10000), (0.1179, 91.1876, 0.5, 5, 100),
                (0.3318656394044514, 935831358794757.2, 935831346444266.2, 176, 10),
                (0.1179, 91.1876, 1e16, 6, 1), (0.1179, 91.1876, 1e16, 6, 2), (1.0, 1.0, 91.1876, 3, 3),
                *((0.1179, 91.1876, mu, k, 100) for mu, k in MANY_FLAVOURS))),
    Case("vacuum.zero_point_energy", each(size(1e3, 1e20)), QU.zero_point_energy, F.zero_point_energy, "r"),
    Case("vacuum.zero_point_energy_sum", lambda r: (length(r), r.choice((1, 10, r.randrange(1, 10 ** 6), int(lg(r, 1.0, 9e18))))),
         QU.zero_point_energy_sum, F.zero_point_energy_sum, "r", old=V.zero_point_energy_sum, edges=((1e300, 10 ** 18),)),
    Case("vacuum.casimir_force_per_area", each(size(1e-9, 1e-3)), QU.casimir_force_per_area, F.casimir_force, "r",
         old=V.casimir_force_per_area, edges=((1e-80,),)),
    Case("vacuum.casimir_energy_per_area", each(size(1e-9, 1e-3)), QU.casimir_energy_per_area, F.casimir_energy, "r",
         old=V.casimir_energy_per_area, edges=((1e-110,),)),
    Case("vacuum.regularized_vacuum_energy_density", each(size(1e-3, 1e19)), QU.regularized_vacuum_energy_density, F.cutoff_density, "r",
         old=V.regularized_vacuum_energy_density, edges=((3e77,),)),
    Case("vacuum.vacuum_energy_density_dimreg", lambda r: (lambda m: (m, m * r.choice((lg(r, 1e-6, 1e6), 1.0, M.exp(-0.75), lg(r, 1e-150, 1e150)))))
         (r.choice((lg(r, 1e-4, 1e4), lg(r, 1e-150, 1e76)))), QU.vacuum_energy_density_dimreg, F.dimreg_density, "r",
         old=V.vacuum_energy_density_dimreg, edges=((1.2e77, 1.2e77), (1.0, 1e-170), (1.0, 1e170))),
    Case("feynman.check_momentum_conservation", legs, legs_model(QU.check_momentum_conservation), F.conserved, "s",
         old=legs_model(V.check_momentum_conservation), refuses=lambda a, out: sizes(a[1:]) > MAX,
         edges=(((1, 1, -1), *(1.5e308, 0.0, 0.0, 0.0) * 2, 1e308, 0.0, 0.0, 0.0),)),
    Case("feynman.tree_level_amplitude", diagram, tree_model(QU.tree_level_amplitude), F.tree_level_amplitude, "cc",
         old=tree_model(V.tree_level_amplitude), edges=(((1, "g"), 1.0, 2e77, 0.0, 0.0, 0.0),)),
    Case("feynman.mandelstam_s", lambda r: (*momentum(r), *momentum(r)), P44(QU.mandelstam_s), lambda *a: F.mandelstam(1, *a), "r"),
    Case("feynman.mandelstam_t", lambda r: (*momentum(r), *momentum(r)), P44(QU.mandelstam_t), lambda *a: F.mandelstam(-1, *a), "r"),
    Case("feynman.verify_mandelstam_identity", invariants, lambda s, t, u, *m: QU.verify_mandelstam_identity(s, t, u, m),
         F.mandelstam_identity, "s", old=lambda s, t, u, *m: V.verify_mandelstam_identity(s, t, u, m),
         refuses=lambda a, out: sizes(a[:3]) + sizes(GR.Real(m) * m for m in a[3:]) > MAX, edges=((1.0, 0.0, 0.0, 1e160),)),
    Case("feynman.differential_cross_section_2to2", each(size(1e-6, 1e3), size(1e-6, 1e10)), QU.differential_cross_section_2to2,
         F.differential_cross_section, "r", old=V.differential_cross_section_2to2, edges=((1e300, 1e306), (1e300, 1e-10))),
    Case("feynman.total_cross_section_2to2_massless", each(size(1e-6, 1e3), size(1e-6, 1e10)), QU.total_cross_section_2to2_massless,
         F.total_cross_section, "r", old=V.total_cross_section_2to2_massless, edges=((1e300, 1e307), (1e300, 1e-9))),
]

UNIFIED = [
    Case("holographic.bekenstein_bound", each(length, energy), UN.bekenstein_bound, F.bekenstein_bound, "r", old=V.bekenstein_bound,
         edges=((6e305, 2e-303), (2e-303, 6e305), (1e306, 1e-10))),
    Case("holographic.holographic_bound", each(size(1e-70, 1e54)), UN.holographic_bound, F.holographic_bound, "r", old=V.holographic_bound),
    Case("holographic.information_content_bits", each(size(1e-23, 1e100)), UN.information_content_bits, F.information_bits, "r"),
    Case("holographic.black_hole_information_bits", each(mass), UN.black_hole_information_bits, F.black_hole_bits, "r",
         old=V.black_hole_information_bits),
    Case("holographic.cosmological_horizon_entropy", each(size(1e-19, 1e-10)), UN.cosmological_horizon_entropy, F.horizon_entropy, "r",
         old=V.cosmological_horizon_entropy),
    Case("fixed_point.cosmic_phase", epoch(1e300), PARAMS(UN.cosmic_phase), F.cosmic_phase, "s", old=PARAMS(V.cosmic_phase),
         edges=((70.0, 0.0, 1e-4, 0.9999, 0.0, 1e103), (70.0, 1.0, 1e-110, 0.0, 0.0, 1e104), (*PLANCK, -1.0))),
    Case("fixed_point.entropy_ratio", epoch(1e300), PARAMS(UN.entropy_ratio), F.entropy_ratio, "r", old=PARAMS(V.entropy_ratio),
         holds=unit_(0), edges=((*PLANCK, 1100.0), (70.0, 0.3, 0.0, 0.7, 0.0, 1e80), (70.0, 0.0, 0.0, 1.0, 0.0, 1e160),
                                (70.0, 0.0, 0.0, 1.0, 1e-10, 1e155))),
    Case("fixed_point.manifestation_intensity", epoch(1e300), PARAMS(UN.manifestation_intensity), F.intensity, "r",
         old=PARAMS(V.manifestation_intensity), holds=unit_(0), edges=((*PLANCK, -0.999999), (*PLANCK, -1.0), (*PLANCK, 0.0), LAMBDA)),
    Case("fixed_point.manifestation_intensity_slope", epoch(1e300), PARAMS(UN.manifestation_intensity_slope), F.slope, "r",
         old=PARAMS(V.manifestation_intensity_slope), edges=((*PLANCK, -0.999999), (*PLANCK, -1.0), (*PLANCK, 1e40), LAMBDA)),
    Case("fixed_point.unity_parameter", each(lambda r: r.choice((r.random(), lg(r, 1e-20, 1.0), 1.0 - lg(r, 1e-16, 0.1), 0.0, 1.0))),
         UN.unity_parameter, lambda x: 1 - GR.Real(x), "r"),
    Case("fixed_point.at_redshift", epoch(1e300), PARAMS(UN.fixed_point_at_redshift), F.fixed_point, "rrsr", old=PARAMS(V.fixed_point_at_redshift),
         holds=unit_(0, 1, 3), edges=((*PLANCK, 1100.0), (*PLANCK, 1e5), (70.0, 0.0, 0.0, 1.0, 1e-10, 1e155))),
]

BRIDGE = [
    Case("scale_bridge.at_redshift", epoch(1e300), PARAMS(B.bridge_at_redshift), F.bridge, "rrrr", old=PARAMS(V.bridge_at_redshift),
         holds=unit_(0, 1, 2), edges=((*PLANCK, 1100.0), (*PLANCK, 1e5), (70.0, 0.0, 0.0, 1.0, 1e-10, 1e155))),
    Case("scale_bridge.scale_coupling_qed", each(size(1e-3, 1e19)), B.scale_coupling_qed, F.scale_coupling_qed, "r", old=V.scale_coupling_qed,
         starts=("ALPHA_MZ", "M_Z_GEV")),
    Case("scale_bridge.scale_coupling_qcd", lambda r: (r.choice((lg(r, 1.0, 1e16), lg(r, 1.0, 1e300))), flavours(r)), B.scale_coupling_qcd,
         F.scale_coupling_qcd, "r", starts=("ALPHA_S_MZ", "M_Z_GEV"), edges=MANY_FLAVOURS),
    *S.cases(Case),
]

CASES = RELATIVITY + COSMOLOGY + QUANTUM + UNIFIED + BRIDGE
