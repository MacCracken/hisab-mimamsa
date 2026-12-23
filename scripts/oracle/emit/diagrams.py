"""The rows of `feynman`'s three functions that take a list: a diagram's external lines, its couplings and internal lines, and masses.

emit/physics.py makes the module's other rows, and asks here for these. A row has the lists one after another:

- `TreeDiagram::check_momentum_conservation`: six tokens a line, its particle, E, px, py, pz, and 1 when it comes in;
- `tree_level_amplitude`: how many couplings, the couplings, and six tokens a line, its particle, E, px, py, pz and its mass;
- `verify_mandelstam_identity`: s, t, u and the masses.

A particle is its place in 1.0.1's ParticleType, or a number that is none. tests/parity.tcyr builds the lists and calls the port.
"""
import math
import random

import golden as G
from emit import error
from model import quantum as QU
from model.num import MimamsaError
from truth import cases as T

FE = "quantum_field::feynman::"
NAN, INF, MOST = math.nan, math.inf, 1.7976931348623157e308
SCALAR, FERMION, PHOTON = range(3)
STILL = (0.0, 0.0, 0.0, 0.0)
COUNT = 200                                                                    # samples a function, beside its edges


def near(x, n=3):
    """x and the n doubles on either side."""
    up = down = x
    out = [x]
    for _ in range(n):
        up, down = math.nextafter(up, INF), math.nextafter(down, -INF)
        out += [up, down]
    return out


def particle(k):
    """The model's particle: a name, or the port's integer that has none."""
    return QU.PARTICLES[k] if 0 <= k < len(QU.PARTICLES) else k


def rest(e):
    return (e, 0.0, 0.0, 0.0)


# ── check_momentum_conservation: rows of (particle, momentum, incoming) ─────────────────────────────────────────────

def beams(e, slip=0.0):
    """Two massless beams of energy e that meet head on, and what leaves at 45° to every axis, the last off by a part `slip`."""
    c = e / math.sqrt(3.0)
    return [(FERMION, (e, 0.0, 0.0, e), 1), (FERMION, (e, 0.0, 0.0, -e), 1), (FERMION, (e, c, c, c), 0),
            (FERMION, (e * (1.0 + slip), -c, -c, -c), 0)]


def leg_edges():
    out = [[], *(beams(e, s) for e in (1e-300, 1e-6, 1.0, 5e3, 1e9, 1e300) for s in (0.0, 1e-6, 1e-12))]
    # |1 − x| beside 1e-9 (1 + x)
    out += [[(SCALAR, rest(1.0), 1), (SCALAR, rest(x), 0)] for x in near((1.0 - 1e-9) / (1.0 + 1e-9), 6)]
    out += [[(SCALAR, tuple(x if j == i else 1.0 for j in range(4)), 1), (PHOTON, (1.0,) * 4, 0)] for i in range(4) for x in (NAN, INF, -INF, MOST, -1.0, -0.0)]
    out += [[(SCALAR, rest(1.5e308), 1), (SCALAR, rest(1.5e308), 1), (SCALAR, rest(1e308), 0)], [(SCALAR, rest(MOST), 1)], [(SCALAR, STILL, 1)],
            [(SCALAR, STILL, 0)], [(SCALAR, rest(8e307), 1), (SCALAR, rest(8e307), 0)], [(SCALAR, rest(NAN), 1), (SCALAR, rest(INF), 0)],
            [(SCALAR, rest(MOST), 1), (SCALAR, rest(MOST), 0), (SCALAR, rest(NAN), 0)], [(-1, rest(1.0), 1), (7, rest(1.0), 0)],
            [(SCALAR, (5e-324, 0.0, 0.0, 0.0), 1)]]
    return out


def leg_sample(rng):
    signs, *flat = T.legs(rng)
    return [(rng.randrange(3), tuple(flat[4 * i:4 * i + 4]), int(s > 0)) for i, s in enumerate(signs)]


def legs(lines):
    ins = [t for k, p, inward in lines for t in (G.i(k), *map(G.f, p), G.i(inward))]
    return ins, lambda: [G.i(int(QU.check_momentum_conservation([QU.ExternalLine(particle(k), QU.FourMomentum(*p), i != 0) for k, p, i in lines])))]


# ── tree_level_amplitude: ([couplings], rows of (particle, momentum, mass)) ─────────────────────────────────────────

def tree_edges():
    k, on_shell = (10.0, 5.0, 3.0, 0.0), (0.00051099895069, 0.0, 0.0, 0.0)
    photon, scalar = (PHOTON, k, 0.0), (SCALAR, k, 1.0)
    out = [([], []), ([0.3, 0.3], [photon]), ([0.3, 0.3], [scalar]), ([0.3, -0.3], [(FERMION, k, 1.0)]), ([1.0], [(PHOTON, k, 1.0)]),
           ([1.0], [(PHOTON, k, NAN)]), ([1.0], [(PHOTON, rest(2e77), 0.0)]), ([], [photon, scalar, (FERMION, on_shell, on_shell[0])]),
           ([], [(SCALAR, on_shell, on_shell[0])] * 20), ([1e200], [(SCALAR, on_shell, on_shell[0])] * 20), ([1e-300, 1e300], [photon]), ([1e300, 1e300, 0.0], []), ([1e-200, 1e-200, 1e200, 1e200], []),
           ([-0.0], [photon]), ([-1.0], []), ([MOST, 2.0], [photon])]
    out += [([1.0, x], [photon]) for x in (NAN, INF, -INF, MOST, 5e-324, 0.0)] + [([], [photon, (x, k, 1.0)]) for x in (-2 ** 63, -1, 3, 2 ** 63 - 1)]
    out += [([NAN], [(3, k, 1.0)]), ([], [(3, rest(NAN), 1.0)]), ([], [(SCALAR, rest(NAN), 1.0), (3, k, 1.0)]), ([1.0], [(SCALAR, k, NAN)]),
            ([1.0], [(SCALAR, k, MOST)]), ([1.0], [(PHOTON, rest(1e200), 0.0)]), ([1.0], [(PHOTON, STILL, 0.0)]), ([1e300], [(PHOTON, STILL, 0.0)] * 2)]
    return out


def tree_sample(rng):
    (n, kinds), *flat = T.diagram(rng)
    couplings, rest_, lines = flat[:n], flat[n:], []
    for kind in kinds:
        p, rest_ = tuple(rest_[:4]), rest_[4:]
        lines.append((rng.choice((SCALAR, FERMION)), p, rest_.pop(0)) if kind == "s" else (PHOTON, p, 0.0))
    return couplings, lines


def tree(row):
    couplings, lines = row
    ins = [G.i(len(couplings)), *map(G.f, couplings), *(t for k, p, m in lines for t in (G.i(k), *map(G.f, p), G.f(m)))]
    return ins, lambda: [*map(G.f, QU.tree_level_amplitude(couplings, [QU.InternalLine(particle(k), QU.FourMomentum(*p), m) for k, p, m in lines]))]


# ── verify_mandelstam_identity: (s, t, u, *masses) ──────────────────────────────────────────────────────────────────

def identity_edges():
    out = [(0.0, 0.0, 0.0), (100.0, -50.0, -50.0), (100.0, -50.0, -50.0, 0.0, 0.0, 0.0, 0.0), (100.0, -50.0, -49.0), (1.0, 0.0, 0.0, 1.0),
           (1.0, 0.0, 0.0, 1e160), (MOST, -MOST, 0.0), (MOST, MOST, -MOST), (1.0, -0.5, -0.5, NAN), (1.0, -0.5, -0.5, 0.0, INF), (1.0, -1.0, 0.0, 1e-200)]
    out += [tuple(x if j == i else 1.0 for j in range(3)) for i in range(3) for x in (NAN, INF, -INF, -2.0, -0.0)]
    out += [(NAN, INF, 1.0, NAN), (1.0, 1.0, 1.0, INF, NAN)]
    for s in (1e12, 1e-8, 1e-300, 1e300):
        m = 0.1 * math.sqrt(s)
        u = 4.0 * m * m - s + 0.3 * s
        out += [(s, -0.3 * s, u * (1.0 + d), m, m, m, m) for d in (0.0, 1e-6, -1e-6, 1e-9, 3e-9, -3e-9)]
    # |s + t| beside 1e-9 (|s| + |t|)
    out += [(1.0, -x, 0.0) for x in near((1.0 - 1e-9) / (1.0 + 1e-9), 6)]
    return out


def identity(row):
    return [*map(G.f, row)], lambda: [G.i(int(QU.verify_mandelstam_identity(*row[:3], row[3:])))]


LISTS = [("TreeDiagram::check_momentum_conservation", leg_edges, leg_sample, legs), ("tree_level_amplitude", tree_edges, tree_sample, tree),
         ("verify_mandelstam_identity", identity_edges, T.invariants, identity)]


def rows(m):
    """Adds the three functions' rows to the golden module `m`. Class B: IEEE operations alone, hisab's division and product among them."""
    for name, edges, sample, of in LISTS:
        rng = random.Random(FE + name)
        for row in [*edges(), *(sample(rng) for _ in range(COUNT))]:
            ins, answer = of(row)
            try:
                m.row(FE + name, "B", ins, answer())
            except MimamsaError as e:
                m.row(FE + name, "B", ins, error.refusal(e))
