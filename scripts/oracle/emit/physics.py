"""The golden modules of the numeric functions, one a Cyrius file, and the dispatcher that replays them (tests/parity_fns.cyr).

A function is one line of `FNS`: its Rust name, the port's, its golden module (the Cyrius file it is in), what it takes and gives,
its class (README.md) and its model. `ins` has a letter an argument: f an f64, i an integer, and a capital a record, which RECORDS
gives (V, a four-vector's four cells). `outs` has a letter a value of the result, f or i, after how it is given: nothing for a returned
value, `>` for an out-pointer, and `!` for an out-pointer of a function that can fail, which returns a code; a refusal's row holds the
error's variant and its Display text.

The arguments are the truth gate's own samples (truth/cases.py), so the formula that a row holds the port to has been held to the
exact value on arguments like it; and `EDGES`, the branch points on both sides, with what no formula makes. (brahmanda 2.1.0's
emit/physics.py.)
"""
import itertools
import math
import random
from typing import Callable, NamedTuple

import golden as G
from emit import error
from emit import jsonread as JR
from model import cosmology as CO
from model import relativity as RE
from model.consts import C
from model.num import MimamsaError
from truth import cases as T


class Fn(NamedTuple):
    rust: str
    port: str
    module: str
    ins: str
    outs: str
    cls: str
    model: Callable
    draw: str = ""                          # whose arguments the samples are, where the truth gate has no case of the name


def member(enum, fn):
    """The model's answer, a variant's name, as the port's integer: its place in 1.0.1's declaration."""
    return lambda *a: JR.J.ENUMS[enum].index(fn(*a))


def same(a, b):
    """1.0.1's derived PartialEq of a record of f64s."""
    return int(all(x == y for x, y in zip(a, b)))


SR = "relativity::lorentz::"
GR = "relativity::metric::"
BH = "relativity::black_hole::"
GE = "relativity::geodesic::"
LE = "relativity::lensing::"
FR = "cosmology::friedmann::"
EX = "cosmology::expansion::"
FNS = [
    Fn(SR + "lorentz_factor", "mimamsa_lorentz_factor", "lorentz", "f", "!f", "B", RE.lorentz_factor),
    Fn(SR + "beta", "mimamsa_beta", "lorentz", "f", "!f", "B", RE.beta),
    Fn(SR + "time_dilation", "mimamsa_time_dilation", "lorentz", "ff", "!f", "B", RE.time_dilation),
    Fn(SR + "length_contraction", "mimamsa_length_contraction", "lorentz", "ff", "!f", "B", RE.length_contraction),
    Fn(SR + "kinetic_energy", "mimamsa_kinetic_energy", "lorentz", "ff", "!f", "B", RE.kinetic_energy),
    Fn(SR + "total_energy", "mimamsa_total_energy", "lorentz", "ff", "!f", "B", RE.total_energy),
    Fn(SR + "rest_energy", "mimamsa_rest_energy", "lorentz", "f", "!f", "B", RE.rest_energy),
    Fn(SR + "relativistic_momentum", "mimamsa_relativistic_momentum", "lorentz", "ff", "!f", "B", RE.relativistic_momentum),
    Fn(SR + "velocity_addition", "mimamsa_velocity_addition", "lorentz", "ff", "!f", "B", RE.velocity_addition),
    Fn(SR + "doppler_factor", "mimamsa_doppler_factor", "lorentz", "f", "!f", "B", RE.doppler_factor),
    Fn(SR + "FourVector::new", "mimamsa_four_vector_new", "lorentz", "ffff", "!ffff", "A", RE.four_vector_new, "lorentz.invariant_interval"),
    Fn(SR + "FourVector::new_unchecked", "mimamsa_four_vector_new_unchecked", "lorentz", "ffff", ">ffff", "A", RE.FourVector,
       "lorentz.invariant_interval"),
    Fn(SR + "FourVector::eq", "mimamsa_four_vector_eq", "lorentz", "VV", "i", "A", same, "pair"),
    Fn(SR + "FourVector::invariant_interval", "mimamsa_four_vector_invariant_interval", "lorentz", "V", "f", "B", RE.invariant_interval),
    Fn(SR + "FourVector::interval_type", "mimamsa_four_vector_interval_type", "lorentz", "V", "i", "B",
       member("IntervalType", RE.interval_type)),
    Fn(SR + "FourVector::boost_x", "mimamsa_four_vector_boost_x", "lorentz", "Vf", "!ffff", "B", RE.boost_x),
    Fn(GR + "schwarzschild_radius", "mimamsa_schwarzschild_radius", "metric", "f", "!f", "B", RE.schwarzschild_radius),
    Fn(GR + "gravitational_time_dilation", "mimamsa_gravitational_time_dilation", "metric", "ff", "!f", "B", RE.gravitational_time_dilation),
    Fn(GR + "gravitational_redshift", "mimamsa_gravitational_redshift", "metric", "ff", "!f", "B", RE.gravitational_redshift),
    Fn(GR + "schwarzschild_isco", "mimamsa_schwarzschild_isco", "metric", "f", "!f", "B", RE.schwarzschild_isco),
    Fn(GR + "photon_sphere_radius", "mimamsa_photon_sphere_radius", "metric", "f", "!f", "B", RE.photon_sphere_radius),
    Fn(GR + "schwarzschild_orbital_velocity", "mimamsa_schwarzschild_orbital_velocity", "metric", "ff", "!f", "B",
       RE.schwarzschild_orbital_velocity),
    Fn(BH + "hawking_temperature", "mimamsa_hawking_temperature", "black_hole", "f", "!f", "C", RE.hawking_temperature),
    Fn(BH + "bekenstein_hawking_entropy", "mimamsa_bekenstein_hawking_entropy", "black_hole", "f", "!f", "C", RE.bekenstein_hawking_entropy),
    Fn(BH + "evaporation_time", "mimamsa_evaporation_time", "black_hole", "f", "!f", "C", RE.evaporation_time),
    Fn(BH + "surface_gravity", "mimamsa_surface_gravity", "black_hole", "f", "!f", "C", RE.surface_gravity),
    Fn(BH + "BlackHoleProperties::from_mass", "mimamsa_black_hole_properties_from_mass", "black_hole", "f", "!ffffff", "C", RE.from_mass,
       "black_hole.from_mass"),
    Fn(GE + "schwarzschild_effective_potential", "mimamsa_schwarzschild_effective_potential", "geodesic", "fffi", "!f", "B",
       lambda rs, r, l, k: RE.schwarzschild_effective_potential(rs, r, l, KINDS[k] if 0 <= k < len(KINDS) else k)),
    Fn(GE + "light_deflection_weak_field", "mimamsa_light_deflection_weak_field", "geodesic", "ff", "!f", "B", RE.light_deflection_weak_field),
    Fn(GE + "shapiro_delay", "mimamsa_shapiro_delay", "geodesic", "ffff", "!f", "C", RE.shapiro_delay),
    Fn(LE + "einstein_ring_radius", "mimamsa_einstein_ring_radius", "lensing", "fff", "!f", "B", RE.einstein_ring_radius),
    Fn(LE + "point_lens_magnification", "mimamsa_point_lens_magnification", "lensing", "f", "!f", "B", RE.point_lens_magnification),
    Fn(LE + "critical_surface_density", "mimamsa_critical_surface_density", "lensing", "ff", "!f", "B", RE.critical_surface_density),
    Fn(FR + "CosmologicalParameters::planck2018", "mimamsa_cosmological_parameters_planck2018", "friedmann", "", ">fffff", "A", CO.planck2018),
    Fn(FR + "CosmologicalParameters::default", "mimamsa_cosmological_parameters_default", "friedmann", "", ">fffff", "A", CO.planck2018),
    Fn(FR + "CosmologicalParameters::is_flat", "mimamsa_cosmological_parameters_is_flat", "friedmann", "P", "i", "B",
       lambda p: int(CO.is_flat(p)), "friedmann.deceleration_parameter_now"),
    Fn(FR + "hubble_parameter", "mimamsa_hubble_parameter", "friedmann", "Pf", "!f", "B", CO.hubble_parameter),
    Fn(FR + "critical_density", "mimamsa_critical_density", "friedmann", "f", "!f", "B", CO.critical_density),
    Fn(FR + "deceleration_parameter_now", "mimamsa_deceleration_parameter_now", "friedmann", "P", "!f", "B", CO.deceleration_parameter_now),
    Fn(FR + "age_of_universe", "mimamsa_age_of_universe", "friedmann", "Pfi", "!f", "C", CO.age_of_universe),
    Fn(EX + "comoving_distance", "mimamsa_comoving_distance", "expansion", "Pfi", "!f", "C", CO.comoving_distance),
    Fn(EX + "transverse_comoving_distance", "mimamsa_transverse_comoving_distance", "expansion", "Pfi", "!f", "C", CO.transverse_comoving_distance),
    Fn(EX + "luminosity_distance", "mimamsa_luminosity_distance", "expansion", "Pfi", "!f", "C", CO.luminosity_distance),
    Fn(EX + "angular_diameter_distance", "mimamsa_angular_diameter_distance", "expansion", "Pfi", "!f", "C", CO.angular_diameter_distance),
    Fn(EX + "lookback_time", "mimamsa_lookback_time", "expansion", "Pfi", "!f", "C", CO.lookback_time),
    Fn(EX + "hubble_distance", "mimamsa_hubble_distance", "expansion", "P", "!f", "B", CO.hubble_distance),
    Fn(EX + "scale_factor", "mimamsa_scale_factor", "expansion", "f", "!f", "B", CO.scale_factor),
    Fn(EX + "redshift_from_scale_factor", "mimamsa_redshift_from_scale_factor", "expansion", "f", "!f", "B", CO.redshift_from_scale_factor),
    Fn(EX + "cmb_temperature", "mimamsa_cmb_temperature", "expansion", "f", "!f", "B", CO.cmb_temperature),
]
KINDS = JR.J.ENUMS["GeodesicType"]
# a record argument: its cells, the model's type and the port's
RECORDS = {"V": (4, RE.FourVector, "MimamsaFourVector"), "P": (5, CO.Params, "MimamsaCosmologicalParameters")}


# ── arguments ───────────────────────────────────────────────────────────────────────────────────────────────────────

NAN, INF, TINY, MOST = math.nan, math.inf, 5e-324, 1.7976931348623157e308
# 1.0.1's tests/adversarial.rs: HOSTILE.
HOSTILE = [NAN, INF, -INF, 0.0, -0.0, -MOST, MOST, 2.0 ** -52, -1.0, 1e-300]
WILD = [*HOSTILE, TINY, -TINY, 2.0 ** -1022, 1.0]
M_SUN = 1.989e30


def about(x):
    """x and the doubles on either side."""
    return [math.nextafter(x, -INF), x, math.nextafter(x, INF)]


def product(*values):
    return list(itertools.product(*values))


SPEEDS = [*WILD, *about(C), *about(-C), 0.6 * C, -0.6 * C, 0.5 * C, 0.866 * C, 299792457.0, 2.0 * C, 30.0]
RS = RE.schwarzschild_radius(M_SUN)


def vectors():
    """Each component wild, on both sides of the bound, and the classes' edges in several units."""
    big, k = RE.MAX_COMPONENT, C / 7.0
    out = [tuple(x if j == i else 1.0 for j in range(4)) for i in range(4) for x in [*WILD, *about(big), *about(-big)]]
    out += [(big, -big, 0.0, 0.0), (0.0, big, big, big), (big,) * 4, (NAN, INF, 1.0, MOST), (5.0 * k, 3.0 * k, 4.0 * k, 0.0), (C, C, 0.0, 0.0)]
    # |s²| beside 1e-12 of the squares: ct² = x²(1 + 2e-12), a few ulps to each side
    for sign in (1.0, -1.0):
        edge = math.sqrt(1.0 + sign * 2e-12)
        out += [(edge * (1.0 + j * 2.0 ** -50) * u, u, 0.0, 0.0) for j in range(-8, 9) for u in (1.0, 1e-200, 1e200)]
    for size in (RE.INTERVAL_LARGE, RE.INTERVAL_SMALL):
        out += [(x, s * x * t, 0.0, x * z) for x in about(size) for s in (1.0, -1.0) for t in (0.5, 1.0, 2.0) for z in (0.0, 1e-7)]
    return out


def orbits(*multiples):
    """A mass and radii at and beside these multiples of its r_s, and each argument wild."""
    out = product(WILD, WILD) + [(M_SUN, x) for x in WILD] + [(x, 1e9) for x in WILD]
    return out + [(m, r) for m in (M_SUN, 5.972e24, 1.0, 1e-30) for k in multiples for r in about(k * RE.schwarzschild_radius(m))]


def each_wild(base, *others):
    """`base` with each argument in turn wild, one of `others`' values, or both of two neighbours wild."""
    out = [(*base[:i], x, *base[i + 1:]) for i in range(len(base)) for x in [*WILD, *others]]
    return out + [(*base[:i], x, y, *base[i + 2:]) for i in range(len(base) - 1) for x in WILD for y in WILD]


def kinds(rows):
    """Each row with each GeodesicType after it, and two numbers that are none."""
    return [(*row, k) for row in rows for k in range(-1, len(KINDS) + 1)]


PLANCK, BOUNCE = tuple(CO.planck2018()), (70.0, 0.01, 0.0, 1.79, -0.8)                            # H² < 0 for z of 0.7 to 72
# Planck's universe with each parameter wild; sums that overflow and refuse nothing, or h0 alone; and other universes.
UNIVERSES = [*each_wild(PLANCK), (67.4, MOST, MOST, 0.0, 0.0), (67.4, MOST, MOST, -MOST, 1.0), (0.0, MOST, MOST, 0.0, 0.0), (-67.4, MOST, MOST, 0.0, 0.0),
             (67.4, INF, -INF, 0.0, 0.0), (70.0, 1.0, 0.0, 0.0, 0.0), (70.0, 0.3, 0.0, 0.0, 0.7), (70.0, 1.3, 0.0, 0.0, -0.3), (70.0, 2.0, 0.0, 0.0, -1.0),
             (70.0, 0.0, 0.0, 1.0, 0.0), (70.0, 0.0, 1.0, 0.0, 0.0), (70.0, 0.0, 0.0, 0.0, 1.0), (70.0, 0.0, 0.0, 0.0, 0.0), BOUNCE,
             (70.0, 0.3, 0.0, 0.6, 0.1), *((70.0, 0.3, 0.0, 0.7 + s * 1e-6, 0.0) for s in (-1.5, -1.0, 1.0, 1.5)),
             *((70.0, 0.3, 0.0, 0.7, x) for x in [*about(1e-6), *about(-1e-6)])]
REDSHIFTS = [*WILD, *about(-1.0), -0.5, -0.999, 1e-9, 0.5, 2.0, 10.0, 1100.0, 1e75, 1e78, 1e155, -2.0]
STEPS = [-2 ** 63, -1, 0, 1, 2, 3, 15, 16, 17, 31, 32, 33, 48, 49, 100, 1000]                       # about the 16 after which a node is afresh
PATHS = [*((*p, z, 20) for p in UNIVERSES for z in (1.0, 1100.0)), *((*PLANCK, z, 10) for z in REDSHIFTS),
         *((*p, z, n) for p in (PLANCK, (70.0, 0.3, 0.0, 0.0, 0.7), (70.0, 1.3, 0.0, 0.0, -0.3)) for z in (1100.0, 1.0, -0.5) for n in STEPS),
         *((*p, z, n) for p in (BOUNCE, (NAN, 1.0, 1.0, 1.0, 1.0), (0.0, 1.0, 0.0, 0.0, 0.0)) for z in (NAN, -1.0, 2.0, 100.0) for n in (0, 10)),
         (*PLANCK, 1100.0, 10000)]
MASSES = product([*WILD, M_SUN, *(10.0 ** k for k in range(-320, 309, 8))])
KPC, AU = 3.086e19, 1.496e11
PAIRS = product(WILD, SPEEDS)
EDGES = {
    "lorentz_factor": product(SPEEDS), "beta": product(SPEEDS), "doppler_factor": product(SPEEDS), "rest_energy": product(WILD),
    **{f: PAIRS for f in ("time_dilation", "length_contraction", "total_energy", "relativistic_momentum")},
    "kinetic_energy": PAIRS + [(1.0, 1.0), (1.0, 30.0), (1e300, 1e-160), (1e-30, 1e-150)],
    "velocity_addition": product(SPEEDS, SPEEDS),
    "FourVector::new": vectors(), "FourVector::new_unchecked": vectors(), "FourVector::invariant_interval": vectors(),
    "FourVector::interval_type": vectors(),
    "FourVector::eq": [(*a, *b) for a in ((1.0, 2.0, 3.0, 4.0), (0.0, -0.0, NAN, 1.0), (0.0, 0.0, 0.0, 0.0), (NAN,) * 4, (INF, -INF, 1.0, 1.0))
                       for b in ((1.0, 2.0, 3.0, 4.0), (0.0, -0.0, NAN, 1.0), (-0.0,) * 4, (INF, -INF, 1.0, 1.0), (INF, INF, 1.0, 1.0))],
    "FourVector::boost_x": [(*p, v) for p in ((1.0, 1.0, 0.0, 0.0), (3.0, 2.0, -0.0, 5.0), (RE.MAX_COMPONENT, -RE.MAX_COMPONENT, 0.0, 0.0),
                                              (NAN, 1.0, 1.0, 1.0), (1.0, 1.0, INF, 1.0), (MOST, MOST, 0.0, 0.0)) for v in SPEEDS],
    "schwarzschild_radius": product([*WILD, M_SUN]), "schwarzschild_isco": product([*WILD, M_SUN]),
    "photon_sphere_radius": product([*WILD, M_SUN]),
    "gravitational_time_dilation": orbits(1.0, 1.5, 3.0), "gravitational_redshift": orbits(1.0, 1.5, 3.0),
    "schwarzschild_orbital_velocity": orbits(1.0, 1.2, 1.5, 3.0),
    **{f: MASSES for f in ("hawking_temperature", "bekenstein_hawking_entropy", "evaporation_time", "surface_gravity",
                           "BlackHoleProperties::from_mass")},
    "schwarzschild_effective_potential": kinds([*each_wild((2953.0, 1e10, 1e5)), *((2953.0, r, 1e4) for k in (1.0, 1.5) for r in about(k * 2953.0)),
                                                (0.0, 1e155, 1e150), (0.0, 1e-170, 1e-170), (1.0, 1e-200, 1e200), (0.0, 7.0, 7.0)]),
    "light_deflection_weak_field": [*each_wild((M_SUN, 6.957e8)), (1e300, 1e292), (M_SUN, -6.957e8), (-M_SUN, 6.957e8)],
    "shapiro_delay": [*each_wild((M_SUN, AU, AU, 6.957e8)), *((M_SUN, a, b, x) for a, b in ((1e9, 1e12), (1e12, 1e9)) for x in about(1e9)),
                      (M_SUN, 1e300, 1e300, 1e-300), (M_SUN, 1e9, 1e12, 5e9), (M_SUN, 1e-200, 1e-200, 1e-200)],
    "einstein_ring_radius": [*each_wild((M_SUN, 10.0 * KPC, 20.0 * KPC), *about(10.0 * KPC), *about(20.0 * KPC)),
                             (M_SUN, 20.0 * KPC, 10.0 * KPC), (1.0, 1e300, 1.5e300), (1.0, 1e-300, 1.5e-300)],
    "point_lens_magnification": product([*WILD, *about(1.0), *about(1.0 / MOST), 1e-320, 1e-309, 1e-160, 1e155, 1e200, 100.0, 1e-10, -0.5]),
    "critical_surface_density": [*each_wild((10.0 * KPC, 20.0 * KPC), *about(10.0 * KPC), *about(20.0 * KPC)), (20.0 * KPC, 10.0 * KPC),
                                 (1e300, 1.5e300), (1e-300, 1.5e-300)],
    "CosmologicalParameters::planck2018": [()], "CosmologicalParameters::default": [()], "CosmologicalParameters::is_flat": UNIVERSES,
    "hubble_parameter": [*((*p, z) for p in UNIVERSES for z in (0.0, 1.0)), *((*p, z) for p in (PLANCK, BOUNCE) for z in REDSHIFTS), (NAN, 1.0, 0.0, 0.0, 0.0, -2.0)],
    "critical_density": product([*WILD, 2.2e-18, 1e-158, 1e-170, 1e160]), "deceleration_parameter_now": UNIVERSES, "hubble_distance": UNIVERSES,
    **{f: PATHS for f in ("age_of_universe", "comoving_distance", "transverse_comoving_distance", "luminosity_distance", "angular_diameter_distance",
                          "lookback_time")},
    "scale_factor": product(REDSHIFTS), "cmb_temperature": product(REDSHIFTS), "redshift_from_scale_factor": product([*REDSHIFTS, *about(1.0), 1e-309]),
}


def pair(rng):
    """Two four-vectors: the same, or one component apart."""
    a = list(T.event(rng))
    b = list(a)
    k = rng.randrange(4)
    b[k] = rng.choice((a[k], math.nextafter(a[k], INF), -a[k], NAN))
    return (*a, *b)


CASES = {c.name: c for c in T.CASES}
SAMPLES = {"pair": pair}


def sample(fn, rng):
    """One set of flat arguments as the truth gate draws them."""
    name = fn.draw or ".".join(fn.rust.split("::")[1:]).replace("FourVector.", "")
    x = SAMPLES[name](rng) if name in SAMPLES else CASES[name].sample(rng)
    if fn.ins == "Pfi":                                                               # the truth gate has the step count first
        x = (*x[1:], x[0])
    return tuple(KINDS.index(y) if isinstance(y, str) else y for y in (x if isinstance(x, tuple) else (x,)))


# ── rows ────────────────────────────────────────────────────────────────────────────────────────────────────────────

def call(fn, flat):
    """The model's answer to flat arguments, as a list of cells."""
    args, k = [], 0
    for kind in fn.ins:
        width, make = RECORDS.get(kind, (1, None))[:2]
        args.append(make(*flat[k:k + width]) if make else flat[k])
        k += width
    assert k == len(flat), (fn.rust, flat)
    return spread(fn.model(*args))


def spread(x):
    return [c for y in x for c in spread(y)] if isinstance(x, (tuple, list)) else [x]


def token(kind, x):
    return G.i(x) if kind == "i" else G.f(x)


COUNT = 200                                 # samples a function, beside its edges


def module(name):
    """The golden module of one Cyrius file."""
    m = G.Module(name)
    for fn in (f for f in FNS if f.module == name):
        rng = random.Random(fn.rust)
        kinds = "".join("f" * RECORDS[k][0] if k in RECORDS else k for k in fn.ins)
        outs = fn.outs.lstrip("!>")
        for flat in [*EDGES[fn.rust.split("::", 2)[2]], *(sample(fn, rng) for _ in range(COUNT if fn.ins else 0))]:
            ins = [token(k, x) for k, x in zip(kinds, flat, strict=True)]
            try:
                got = call(fn, flat)
            except MimamsaError as e:
                if fn.outs[0] != "!":
                    raise
                m.row(fn.rust, fn.cls, ins, error.refusal(e))
                continue
            m.row(fn.rust, fn.cls, ins, [token(k, x) for k, x in zip(outs, got, strict=True)])
    return m


MODULES = [lambda name=name: module(name) for name in dict.fromkeys(f.module for f in FNS)]


# ── tests/parity_fns.cyr ────────────────────────────────────────────────────────────────────────────────────────────

def parity_fns(mark):
    most = 0                                                                         # the cells an f64 argument comes from
    for f in FNS:
        k = 0
        for kind in f.ins:
            k += RECORDS.get(kind, (1,))[0]
            most = max(most, k) if kind == "f" else most
    cells = max(len(f.outs.lstrip("!>")) for f in FNS)
    lines = [mark, "#", "# The replay's calls of the numeric functions (scripts/oracle/emit/physics.py), for tests/parity.tcyr.", "",
             "# Calls the function that the `n` bytes at `p` name on the row's inputs and records what it gives: 1, or 0 for no such",
             "# function. One that can fail starts with 7.0 in each cell of its output, which a refusal has to leave, and refuses the",
             "# same without a record for its error. One that fills a record is called again with that record laid over its argument.",
             "fn _par_fn(p, n, err: *MimamsaError, text: *MimamsaBuf): i64 {", f"    var out: f64[{cells}];", f"    var again: f64[{cells}];",
             "    var in_at = _par_in_val;", "    var k = 0;", f"    while (k < {cells}) {{", "        out[k] = 7.0;", "        again[k] = 7.0;",
             "        k = k + 1;", "    }", *(f"    var x{k}: f64 = load64(in_at + {8 * k});" for k in range(most))]
    for f in FNS:
        args, records, k = [], [], 0
        for kind in f.ins:
            if kind in RECORDS:
                records.append((k, kind))
                args.append(f"&r{k}")
            else:
                args.append(f"x{k}" if kind == "f" else f"load64(in_at + {8 * k})")
            k += RECORDS.get(kind, (1,))[0]
        lines.append(f'    if (_par_eq(p, n, "{f.rust}") == 1) {{')
        for r, kind in records:
            lines += [f"        var r{r}: {RECORDS[kind][2]};", f"        memcpy(&r{r}, in_at + {8 * r}, {8 * RECORDS[kind][0]});"]
        given = "".join(", " + a for a in args)
        if f.outs[0] in "!>":
            kinds = f.outs[1:]
            lines.append(f"        var code = {f.port}(&out{given}{', err' if f.outs[0] == '!' else ''});")
            if f.outs[0] == "!":
                lines.append(f"        _par_silent(code, {f.port}(&again{given}, 0), &out, &again, {len(kinds)});")
            for r, kind in records:
                if len(kinds) == RECORDS[kind][0]:
                    lines += [f"        var placed = {f.port}(&r{r}{given}{', 0' if f.outs[0] == '!' else ''});",
                              f"        _par_in_place(code, placed, &out, &r{r}, in_at + {8 * r}, {len(kinds)});"]
            lines.append(f'        return 1 + _par_got_code(code, &out, "{kinds}", err, text);')
        else:
            lines.append(f"        return 1 + {'_par_got(105, ' if f.outs == 'i' else '_par_got_f('}{f.port}({', '.join(args)}));")
        lines.append("    }")
    return "\n".join([y for x in lines for y in wrapped(x)] + ["    return 0;", "}"]) + "\n"


def wrapped(line):
    """A line of code in pieces of at most 120 columns, broken after a comma and indented as `cyrius fmt` has it."""
    if len(line) <= 120:
        return [line]
    cut = line.rindex(", ", 0, 119) + 1
    return [line[:cut], " " * (len(line) - len(line.lstrip()) + 2) + line[cut + 1:]]
