"""The rows of `scale_bridge`'s three functions that take a list: aspects, daily motions, and both.

emit/physics.py makes the module's other rows, and asks here for these. A row has the lists one after another:

- `aspect_tension_harmony`: an angle and a strength for each aspect;
- `retrograde_fraction`: the motions;
- `bridge_scale_3`: the ten longitudes, the twelve cusps, how many aspects, their angles and strengths, and the motions.

tests/parity.tcyr calls the port on them.
"""
import math
import random

import golden as G
from emit import error
from model import bridge as B
from model.num import MimamsaError
from truth import cases as T

SB = "unified::scale_bridge::"
NAN, INF, MOST = math.nan, math.inf, 1.7976931348623157e308
WILD = [NAN, INF, -INF, 0.0, -0.0, -MOST, MOST, 5e-324, -5e-324, 1e-300, -1.0]
LONGITUDES = tuple(5.0 + 30.0 * k for k in range(10))
CUSPS = tuple(30.0 * k for k in range(12))
COUNT = 200                                                                    # samples a function, beside its edges
CASES = {c.name: c for c in T.CASES}


def pairs(flat):
    return list(zip(flat[0::2], flat[1::2], strict=True))


def about(x):
    return [math.nextafter(x, -INF), x, math.nextafter(x, INF)]


# ── aspect_tension_harmony: rows of (angle, strength) ───────────────────────────────────────────────────────────────

def aspect_edges():
    out = [[], [(90.0, 1.0)], [(180.0, 1.0)], [(120.0, 1.0)], [(60.0, 1.0)], [(0.0, 1.0)], [(90.0, 0.0)], [(90.0, -1.0), (60.0, -0.0)],
           [(90.0, 2.0), (60.0, 1.0)], [(270.0, 1.0)], [(-90.0, 1.0)], [(300.0, 1.0), (-240.0, 1.0)], [(-82.00000000000001, 1.0), (60.0, 1.0)],
           [(90.0, 5e-324)], [(90.0, 5e-324), (60.0, 5e-324), (0.0, 5e-324)], [(90.0, 1e-300), (60.0, 1.0)], [(90.0, 0.1)] * 11]
    # the orb's edge at each aspect, on each side of the circle, with an equal weight on neither
    out += [[(s * y, 0.5), (0.0, 0.5)] for k in (60.0, 90.0, 120.0, 180.0) for x in (k - 8.0, k + 8.0) for y in about(x) for s in (1.0, -1.0)]
    out += [[(s * 360.0 + y, 0.5), (0.0, 0.5)] for k in (60.0, 90.0, 120.0, 180.0) for x in (k - 8.0, k + 8.0) for y in about(x) for s in (1.0, -1.0)]
    out += [[(x, 1.0), (90.0, 1.0)] for x in WILD] + [[(90.0, x), (60.0, 1.0)] for x in WILD]
    return out + [[(NAN, INF)], [(INF, NAN)], [(1.0, NAN), (NAN, 1.0)], [(90.0, 1.0), (60.0, INF)]]


def aspects(row):
    return [G.f(x) for pair in row for x in pair], lambda: [*map(G.f, B.aspect_tension_harmony(row))]


# ── retrograde_fraction: the motions ────────────────────────────────────────────────────────────────────────────────

def motion_edges():
    out = [(), (1.0,) * 10, (-1.0,) * 10, (0.0, -0.0), (1.0, -1.0, -0.1), (NAN, INF), (1.0, -INF, NAN), (-1.0,) * 100]
    return out + [(x,) for x in WILD] + [(-1.0, x, -1.0) for x in WILD]


def motions(row):
    return [*map(G.f, row)], lambda: [G.f(B.retrograde_fraction(row))]


# ── bridge_scale_3: (longitudes, cusps, aspects, motions) ───────────────────────────────────────────────────────────

def field_edges():
    some, moved = [(90.0, 1.0), (120.0, 0.5)], (1.0, 13.0, -0.5)
    out = [(LONGITUDES, CUSPS, [], ()), (LONGITUDES, CUSPS, some, moved), ((5.0,) * 10, CUSPS, some, moved)]
    # equal shares, of which the last leads: two elements, all three modalities
    out += [((0.0, 90.0) * 5, CUSPS, some, moved), ((0.0, 90.0, 0.0, 90.0, 30.0, 30.0, 30.0, 60.0, 60.0, 60.0), CUSPS, some, moved),
            ((0.0, 30.0, 0.0, 30.0, 60.0, 60.0, 60.0, 60.0, 90.0, 120.0), CUSPS, some, moved)]
    out += [((x, *LONGITUDES[1:]), CUSPS, some, moved) for x in WILD] + [((*LONGITUDES[:9], x), CUSPS, some, moved) for x in WILD]
    out += [(LONGITUDES, (*CUSPS[:3], x, *CUSPS[4:]), some, moved) for x in WILD]
    out += [(LONGITUDES, CUSPS, [(x, 1.0), (90.0, x)], (x, 1.0)) for x in WILD]
    # each part's refusal before the next one's
    return out + [((NAN, *LONGITUDES[1:]), (INF,) * 12, [(NAN, 1.0)], (NAN,)), (LONGITUDES, (INF,) * 12, [(NAN, 1.0)], (NAN,)),
                  (LONGITUDES, (INF,) * 12, some, (NAN,)), (LONGITUDES, CUSPS, some, (NAN,)), (LONGITUDES, CUSPS, [], (INF,))]


def field_sample(rng):
    flat = CASES["scale_bridge.house_emphasis"].sample(rng)
    return (flat[:10], flat[10:], pairs(CASES["scale_bridge.aspect_tension_harmony"].sample(rng)),
            CASES["scale_bridge.retrograde_fraction"].sample(rng))


def field(row):
    longitudes, cusps, some, moved = row

    def answer():
        *f, element, modality = B.bridge_scale_3(*row)
        cells = [x for y in f for x in (y if isinstance(y, tuple) else (y,))]
        return [*map(G.f, cells), G.i(element), G.i(modality)]
    return [*map(G.f, (*longitudes, *cusps)), G.i(len(some)), *(G.f(x) for pair in some for x in pair), *map(G.f, moved)], answer


LISTS = [("aspect_tension_harmony", aspect_edges, lambda rng: pairs(CASES["scale_bridge.aspect_tension_harmony"].sample(rng)), aspects),
         ("retrograde_fraction", motion_edges, CASES["scale_bridge.retrograde_fraction"].sample, motions),
         ("bridge_scale_3", field_edges, field_sample, field)]


def rows(m):
    """Adds the three functions' rows to the golden module `m`. Class B: IEEE operations alone."""
    for name, edges, sample, of in LISTS:
        rng = random.Random(SB + name)
        for row in [*edges(), *(sample(rng) for _ in range(COUNT))]:
            ins, answer = of(row)
            try:
                m.row(SB + name, "B", ins, answer())
            except MimamsaError as e:
                m.row(SB + name, "B", ins, error.refusal(e))
