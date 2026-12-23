"""Scales 3 to 5 of the bridge, exactly: longitudes as rationals, and the documented scales as 1.0.1's documentation has them.

An index, a class or a house is a state: it must be the exact longitude's, not a rounded one's. So these work in rationals, where a
binary64 number is what it is, and nothing is rounded before it is compared.
"""
import math
from fractions import Fraction as Q

from model import bridge as B
from model import v101 as V

from .real import Real, log10

ORB = 8


def longitude(x):
    """In [0, 360)."""
    return Q(x) % 360


def sign(x): return int(longitude(x) // 30)


def separation(x):
    a = longitude(x)
    return min(a, 360 - a)


def separation_real(x): return Real(separation(x))


def aspect(x):
    """(hard, soft): a square or an opposition; a sextile or a trine."""
    a = separation(x)
    return any(abs(a - k) < ORB for k in (90, 180)), any(abs(a - k) < ORB for k in (60, 120))


def shares(longitudes, group, size):
    out = [Q(0)] * size
    for i, x in enumerate(longitudes):
        out[group(x)] += 2 if i < 2 else 1
    return [Real(c / 12) for c in out]


def house(x, cusps):
    """The house whose cusps hold x going forward round the circle."""
    for h in range(12):
        a, b = longitude(cusps[h]), longitude(cusps[(h + 1) % 12])
        if a != b and (longitude(x) - a) % 360 < (b - a) % 360:
            return h
    return 0


def tension(*a):
    """(tension, harmony) of angle and strength pairs, each strength held to [0, 1]."""
    strengths = [held(Real(s)) for s in a[1::2]]
    total = sum(strengths, Real(0))
    if not total > 0:
        return Real(0), Real(0)
    kinds = [aspect(x) for x in a[0::2]]
    return tuple(sum((s for s, k in zip(strengths, kinds) if k[j]), Real(0)) / total for j in (0, 1))


def held(x): return Real(0) if x < 0 else Real(1) if x > 1 else x


def archetype(t):
    return next((k for k, b in enumerate((30000, 10000, 7500, 6000, 5200, 3700)) if Real(t) >= b), 6)


def stellar(t, l, age, life, feh):
    tau = held(Real(age) / life)
    lum = held((log10(max(Real(l), Real("0.01"))) + 2) / 8)
    heat = held(log10(Real(t) / 2400) / log10(Real(50000) / 2400))
    return tau, lum, heat, held((Real(feh) + 2) / Real("2.5")), tau ** 3


def galactic(c, delta, growth, sfr, oh, l1, l2, l3):
    ratio = 1 + Real(delta)
    ratio = ratio if ratio > 0 else Real(0)
    a, b, c3 = sorted(map(Real, (l1, l2, l3)), key=float, reverse=True)
    for _ in range(2):                                  # equal as doubles, not as reals: put right
        a, b = (b, a) if b > a else (a, b)
        b, c3 = (c3, b) if c3 > b else (b, c3)
    wide = a - c3 > Real("1e-12") * max(abs(a), abs(c3))
    return (held((Real(c) - 3) / 17), ratio / (1 + ratio), held(Real(growth)), held(Real(sfr) / Real("0.1")),
            held((Real(oh) - Real("7.5")) / Real("1.8")), held((b - c3) / (a - c3)) if wide else Real("0.5"))


# ── arguments ───────────────────────────────────────────────────────────────────────────────────────────────────────

def cases(Case):
    def lg(r, lo, hi):
        return math.exp(r.uniform(math.log(lo), math.log(hi)))

    def beside(r, x):
        for _ in range(r.randrange(4)):
            x = math.nextafter(x, r.choice((-math.inf, math.inf)))
        return x

    def angle(r):
        """A longitude in degrees: anywhere, several turns away, or on and within a few doubles of a boundary."""
        return r.choice((r.uniform(0.0, 360.0), r.uniform(-1e4, 1e4), beside(r, 30.0 * r.randrange(-24, 25)), beside(r, 30.0 * r.randrange(-12, 13)),
                         r.choice((-1.0, 1.0)) * lg(r, 1e-300, 1e-3), r.uniform(-1e15, 1e15)))

    def facing(r):
        k = r.choice((60, 90, 120, 180)) + r.choice((-ORB, ORB, 0))
        return r.choice((angle(r), r.uniform(-720.0, 720.0), beside(r, float(r.choice((k, -k, 360 - k, k - 360, 360 + k, 720 - k))))))

    def ten(r):
        return tuple(angle(r) for _ in range(10))

    def with_houses(r):
        first, turns = angle(r), sorted(r.uniform(0.0, 360.0) for _ in range(11))
        cusps = r.choice(([first % 360.0 + t for t in (0.0, *turns)], [30.0 * k for k in range(12)], [30.0 * k - 180.0 for k in range(12)]))
        x = r.choice((angle(r), beside(r, r.choice(cusps)), beside(r, r.choice(cusps) - 360.0)))
        return (x, *cusps)

    def aspects(r):
        out = []
        for _ in range(r.randrange(1, 12)):
            out += [facing(r), r.choice((r.random(), r.uniform(-0.5, 1.5), lg(r, 1e-6, 1.0)))]
        return tuple(out)

    def star(r):
        t = r.choice((lg(r, 2000.0, 60000.0), lg(r, 2000.0, 60000.0), 2400.0 * (1.0 + lg(r, 1e-9, 0.1)), 50000.0 * (1.0 - lg(r, 1e-9, 0.1))))
        life = lg(r, 1e6, 1e12)
        return t, r.choice((lg(r, 1e-4, 1e7), 0.01 * (1.0 + lg(r, 1e-9, 0.1)))), life * r.uniform(-0.1, 1.2), life, r.uniform(-3.0, 1.0)

    def galaxy(r):
        k = r.choice((1.0, 1.0, lg(r, 1e-3, 1e3), lg(r, 1e-300, 1e300), 1.7e308))
        eigen = [k * r.uniform(-1.0, 1.0) for _ in range(3)]
        if r.random() < 0.2:
            eigen[1] = eigen[0]
        return (r.uniform(0.0, 25.0), r.choice((r.uniform(-1.0, 10.0), -1.0 + lg(r, 1e-12, 0.1), lg(r, 1.0, 1e300))), r.uniform(-0.1, 1.1),
                r.choice((lg(r, 1e-6, 1.0), 0.0)), r.uniform(7.0, 9.5), *eigen)

    def star_model(*a):
        return B.bridge_scale_4(*a)[:5]

    def galaxy_model(*a):
        return B.bridge_scale_5(*a[:5], a[5:], 0.0)[:6]

    def old_galaxy(*a):
        x = sorted(a[5:], reverse=True)
        return (*galaxy_model(*a)[:5], V.filamentarity(*x))

    def web(r):
        return (*(r.uniform(-1.0, 1.0) for _ in range(3)), r.choice((0.0, 0.1, r.uniform(-0.5, 0.5))))

    def dominant(r):
        return tuple(r.choice((0.0, 30.0, 60.0, 90.0, 120.0, 330.0)) for _ in range(10))

    def largest(xs):
        """The last of the largest, as Rust's max_by."""
        return max(range(len(xs)), key=lambda k: (Q(xs[k]), k))
    edges = tuple((x,) for x in (0.0, -0.0, 360.0, -360.0, 5e-324, -5e-324, -1e-20, 1e300, -1e300, 30.0, math.nextafter(30.0, 0.0),
                                 math.nextafter(360.0, 0.0), -math.nextafter(30.0, 0.0), -330.0, math.nextafter(-330.0, 0.0)))
    element, modality = (lambda x: sign(x) % 4), (lambda x: sign(x) % 3)
    flat_aspects = lambda f: lambda *a: f(list(zip(a[0::2], a[1::2])))  # noqa: E731

    def old_aspects(pairs):
        real, B.angular_separation = B.angular_separation, V.angular_separation
        try:
            return B.aspect_tension_harmony(pairs)
        finally:
            B.angular_separation = real
    return [
        Case("scale_bridge.sign_index", lambda r: (angle(r),), B.sign_index, sign, "s", edges=edges, old=V.sign_index),
        Case("scale_bridge.angular_separation", lambda r: (angle(r),), B.angular_separation, separation_exact, "s", edges=edges,
             old=V.angular_separation),
        Case("scale_bridge.element_balance", ten, lambda *a: B.element_balance(a), lambda *a: shares(a, element, 4), "x" * 4),
        Case("scale_bridge.modality_balance", ten, lambda *a: B.modality_balance(a), lambda *a: shares(a, modality, 3), "x" * 3),
        Case("scale_bridge.aspect_tension_harmony", aspects, flat_aspects(B.aspect_tension_harmony), tension, "rr", 2, old=flat_aspects(old_aspects),
             still=lambda i: i % 2 == 0,
             edges=((-82.00000000000001, 1.0), (82.0, 1.0), (270.0, 0.5, -90.0, 0.5))),
        Case("scale_bridge.house_of", with_houses, lambda x, *c: B.house_of(x, c), lambda x, *c: house(x, c), "s",
             old=lambda x, *c: V.house_of(x, c), edges=((-1e-20, *(30.0 * k for k in range(12))), (5.0, *[10.0] * 12))),
        Case("scale_bridge.house_emphasis", lambda r: (*ten(r), *with_houses(r)[1:]), lambda *a: B.house_emphasis(a[:10], a[10:]),
             lambda *a: shares(a[:10], lambda x: house(x, a[10:]), 12), "x" * 12, 4),
        Case("scale_bridge.retrograde_fraction", lambda r: tuple(r.choice((r.uniform(-1.0, 1.0), 0.0, -0.0)) for _ in range(r.randrange(1, 14))),
             lambda *a: B.retrograde_fraction(a), lambda *a: Real(Q(sum(Q(x) < 0 for x in a), len(a))), "x"),
        Case("scale_bridge.dominant", dominant, lambda *a: B.bridge_scale_3(a, [30.0 * k for k in range(12)], [], [])[-2:],
             lambda *a: (largest(B.element_balance(a)), largest(B.modality_balance(a))), "ss"),
        Case("scale_bridge.bridge_scale_4", star, star_model, stellar, "rrrrr"),
        Case("scale_bridge.spectral_archetype", lambda r: (beside(r, r.choice((30000.0, 10000.0, 7500.0, 6000.0, 5200.0, 3700.0, lg(r, 1.0, 1e5)))),),
             B.spectral_archetype_from_temperature, archetype, "s"),
        Case("scale_bridge.bridge_scale_5", galaxy, galaxy_model, galactic, "rrrrrr", old=old_galaxy,
             edges=((10.0, 0.0, 1.0, 0.1, 9.0, 1.7e308, 0.0, -1.7e308),)),
        Case("scale_bridge.web_environment", web, lambda *a: B.bridge_scale_5(3.0, 0.0, 0.0, 0.0, 8.0, a[:3], a[3]).web_environment,
             lambda *a: sum(Q(x) > Q(a[3]) for x in a[:3]), "s"),
    ]


def separation_exact(x):
    """As a double: the fold is exact, so the port's result must be this number itself."""
    a = separation(x)
    return float(a) if Q(float(a)) == a else a
