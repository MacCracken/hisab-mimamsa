#!/usr/bin/env python3
"""The truth gate (ADR 008): the model's result beside the exact one, for every function, at sizes it is for and at any.

    python3 -I scripts/oracle/truth_check.py [--rows N] [--only TEXT] [--salt TEXT] [--list]    the port's formulas: 0 problems, or exit 1
    python3 -I scripts/oracle/truth_check.py --old                                1.0.1's, where they differ: each must fail
    python3 -I scripts/oracle/truth_check.py --published                          the published numbers and documented claims
    python3 -I scripts/oracle/truth_check.py --self-test                          planted faults: each must be reported

A result may be off by K units of (1 ulp of the exact result + how far the exact result moves when each input moves by half an
ulp). A refusal is a problem where the exact result is an ordinary number, one of binary64's normal ones, and so is a 0 there, but for
the rows for which a case's `refuses` holds; a success is a problem where there is no exact result.
"""
import argparse
import math
import multiprocessing
import pathlib
import random
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import constants as K_                                      # noqa: E402
import published as P                                       # noqa: E402
import rustsrc as RS                                        # noqa: E402
from model import num as N                                  # noqa: E402
from truth import cases as CS                               # noqa: E402
from truth import fields, gravity, real as T, rules         # noqa: E402
from truth.real import Real                                 # noqa: E402

K = 16
ROWS = 400
TINY, HUGE = 2.0 ** -1022, sys.float_info.max


CASE_OF = {                                    # a public function whose case has another name
    "quantum_field.add": "feynman.mandelstam_s", "quantum_field.sub": "feynman.mandelstam_t", "feynman.mandelstam_u": "feynman.mandelstam_t",
    "propagator.fermion_propagator_scalar": "propagator.scalar_propagator",
    "scale_bridge.bridge_scale_3": "scale_bridge.dominant", "scale_bridge.bridge_scale_6": "fixed_point.manifestation_intensity",
    "scale_bridge.bridge_scale_7": "fixed_point.manifestation_intensity",
}
NO_NUMBER = {                                  # a public function with nothing for this gate to measure
    "friedmann.planck2018": "constants.py checks the preset", "friedmann.is_flat": "1.0.1's own band of 1e-6 is its definition",
    "coupling.is_asymptotically_free": "a comparison of integers", "logging.init": "logging", "logging.init_with_level": "logging",
    **{f"error.{n}": "a guard: it passes its argument on or refuses it" for n in (
        "require_finite", "require_all_finite", "ensure_finite", "require_finite_complex", "ensure_finite_complex")},
    "quantum_field.new": "keeps its arguments", "lorentz.new": "keeps its arguments", "lorentz.new_unchecked": "keeps its arguments",
}


def coverage():
    """Every public function of 1.0.1 has a case, or a reason here for having none."""
    cases, bad, seen = {c.name for c in CS.CASES}, [], set()
    for path in RS.FILES:
        stem = path.split("/")[-2 if path.endswith("/mod.rs") else -1].removesuffix(".rs")
        for _, trait, name, vis, *_ in RS.fns(path):
            full = f"{stem}.{name}"
            if vis != "pub" or trait:
                continue
            seen.add(full)
            if CASE_OF.get(full, full) not in cases and full not in NO_NUMBER:
                bad.append(f"{full}: no case, and no reason for having none")
    bad += [f"{n}: named in truth_check.py, and not a public function of 1.0.1" for n in {**CASE_OF, **NO_NUMBER} if n not in seen]
    for b in bad:
        print(b)
    print(f"{len(seen)} public functions, {len(NO_NUMBER)} with nothing to measure, {len(bad)} unaccounted for")
    return len(bad)


class Row:
    """One row's outcome: the worst error in units, or a problem."""
    __slots__ = ("args", "units", "problem", "refused")

    def __init__(self, args, units=0.0, problem="", refused=False):
        self.args, self.units, self.problem, self.refused = args, units, problem, refused


def flat(x):
    return tuple(x) if isinstance(x, (tuple, list)) else (x,)


def moves(args, still, halves):
    """The arguments with one float moved by so many half ulps, for each float: up, and down where up has no exact result."""
    for i, a in enumerate(args):
        if type(a) is float and a != 0.0 and not (still and still(i)):
            half = Real(T.ulp(a)) / 2 * halves
            yield [(*args[:i], Real(a) + sign * half, *args[i + 1:]) for sign in (1, -1)]


def exact(case, args):
    """The exact outputs, or None where there is no such number: an infinity, as of an infinite argument, is none."""
    try:
        out = flat(case.truth(*args))
    except (ArithmeticError, ZeroDivisionError):
        return None
    return out if all(x - x == 0 for x in out if type(x) is Real) else None


def ordinary(kinds, want):
    """No output past the largest double, and one at least that is 0 or a normal number: one below those excuses no refusal of the rest."""
    return (all(k == "s" or abs(x) <= Real(HUGE) for k, x in zip(kinds, want))
            and any(k == "s" or x == 0 or abs(x) >= Real(TINY) for k, x in zip(kinds, want)))


def spreads(case, args, want):
    """How far each output moves, all inputs' moves added."""
    out = [Real(0)] * len(want)
    if "r" not in case.kinds and "c" not in case.kinds:
        return out
    found = [next((m for m in (exact(case, a) for a in pair) if m is not None), None) for pair in moves(args, case.still, 1)]
    for name in case.starts:
        gravity.MOVED[name] = Real(T.ulp(K_.value(name))) / 2
        found.append(exact(case, args))
        gravity.MOVED.clear()
    for moved in found:
        if moved is not None:
            for j, k in enumerate(case.kinds):
                if k in "rc":
                    out[j] = out[j] + abs(moved[j] - want[j])
    return out


def exists(case, args):
    return exact(case, args) is not None


def owed(case, args):
    """Whether a refusal is wrong here: the exact result is an ordinary number, and the case's reason to refuse one does not hold."""
    want = exact(case, args)
    return want is not None and ordinary(case.kinds, want) and not (case.refuses and case.refuses(args, want))


def at_the_edge(case, args, holds):
    """Whether a move of some input by K half ulps changes whether `holds`, which is `exists` or `owed`."""
    if not set(case.kinds) & set("rc"):
        return False
    now = holds(case, args)
    return any(holds(case, a) != now for pair in moves(args, case.still, K) for a in pair)


def judge(case, args, call):
    """The row's outcome with `call` as the model."""
    try:
        got, refusal = flat(call(*args)), None
    except N.MimamsaError as e:
        got, refusal = None, e
    with T.wide_range():
        want = exact(case, args)
        if want is None:
            if got is not None and not at_the_edge(case, args, exists):
                return Row(args, problem=f"gives {got!r} where there is no exact result")
            return Row(args, refused=got is None)
        if got is None:
            if not owed(case, args) or at_the_edge(case, args, owed):
                return Row(args, refused=True)
            return Row(args, problem=f"refuses ({refusal}) where the exact result is {tuple(float(x) if type(x) is Real else x for x in want)}")
        if len(got) != len(want) or len(want) != len(case.kinds):
            return Row(args, problem=f"{len(got)} outputs, {len(want)} exact ones and {len(case.kinds)} kinds")
        spread, worst, bad = spreads(case, args, want), 0.0, ""
        pair = [j for j, k in enumerate(case.kinds) if k == "c"]
        for j, (k, g, w) in enumerate(zip(case.kinds, got, want)):
            if k == "s":
                if g != w or type(g) is not type(w) and not isinstance(g, (int, float)):
                    bad = f"output {j} is {g!r} and exactly {w!r}"
            elif not math.isfinite(g):
                bad = f"output {j} is {g!r} in a success"
            elif k == "x":
                if g != float(w):
                    bad = f"output {j} is {g!r} and the exact one rounded is {float(w)!r}"
            elif k == "r" and not (g == 0 and abs(w) < Real(TINY)):
                worst = max(worst, float(abs(Real(g) - w) / (Real(T.ulp(float(w))) + spread[j])))
        if pair and not bad:
            size = T.norm([want[j] for j in pair])
            worst = float(T.norm([Real(got[j]) - want[j] for j in pair]) / (Real(T.ulp(float(size))) + T.norm([spread[j] for j in pair])))
        if not bad and case.holds and not case.holds(args, got):
            bad = f"{got!r} is outside what is documented"
        return Row(args, worst, bad)


def rows_of(case, rows, salt=""):
    r = random.Random(salt + case.name)
    out = list(case.edges)
    for _ in range(max(rows // case.cost, 10)):
        a = case.sample(r)
        out.append(tuple(a) if isinstance(a, (tuple, list)) else (a,))
    return out


def run(job):
    index, rows, old, part, parts, salt = job
    case = CS.CASES[index]
    return [judge(case, a, case.old if old else case.model) for a in rows_of(case, rows, salt)[part::parts]]


def sweep(chosen, rows, old, jobs, salt=""):
    """Every chosen case's rows, the dear ones first and cut into parts, a process each."""
    work = [(i, rows, old, part, parts, salt) for i in sorted(chosen, key=lambda i: -CS.CASES[i].cost)
            for parts in (16 if CS.CASES[i].cost >= 5 else 1,) for part in range(parts)]
    out = {i: [] for i in chosen}
    with multiprocessing.get_context("fork").Pool(jobs) as pool:
        for job, found in zip(work, pool.imap(run, work, chunksize=1)):
            out[job[0]] += found
    return out


def shown(args):
    return "(" + ", ".join(repr(a) for a in args) + ")"


def report(results, old, verbose):
    problems, total = 0, 0
    for i in sorted(results):
        case, rows = CS.CASES[i], results[i]
        over = [r for r in rows if r.problem or r.units > K]
        worst, refused = max(rows, key=lambda r: r.units), sum(r.refused for r in rows)
        total += len(rows)
        line = f"{case.name:48} {len(rows):6} rows {refused:4} refused  worst {worst.units:10.3g}"
        if old:
            units = [r for r in rows if r.units > K and not r.problem]
            print(f"{line}  {len(units)} past K, {len(over) - len(units)} otherwise wrong")
            problems += not over
            if not over:
                print("    1.0.1's formula passes: the port has no reason for its own")
        else:
            print(line)
            problems += len(over)
        for r in ([worst] if verbose else []) + over[:6 if verbose else 0 if old else 3]:
            print(f"    {r.units:.4g} {r.problem} at {shown(r.args)}")
        if old and not verbose and over:
            r = next((r for r in over if r.problem), None)
            print(f"    {worst.units:.4g} units at {shown(worst.args)}" if worst.units > K else "", end="\n" if worst.units > K else "")
            if r:
                print(f"    {r.problem} at {shown(r.args)}")
    print(f"truth gate{' on 1.0.1' if old else ''}: {len(results)} cases, {total} rows, K = {K}, {problems} problems")
    return problems


def steady(case, args):
    """Whether twice the precision gives the same truth, to a part in 2^150: a difference taken at too few bits does not."""
    want = exact(case, args)
    with T.at(2 * T.PREC):
        more = exact(case, args)
        if want is None or more is None:
            return want is more
        return all(x == y if k == "s" else abs(x - y) <= abs(y) * Real(2) ** -150 for k, x, y in zip(case.kinds, want, more))


def self_checks():
    with T.wide_range():
        bad = [f"{m.__name__}: {b}" for m in (gravity, fields, rules) for b in m.self_checks()]
        bad += [f"{c.name}: {T.PREC} bits are too few at {shown(a)}" for c in CS.CASES
                for a in rows_of(c, 40) if not steady(c, a)]
    for b in bad:
        print("the truths themselves:", b)
    return len(bad)


def published():
    """The numbers of port plan §3.4, from the model, and 1.0.1's documented claims for its stepped rules."""
    from model import cosmology as CO, quantum as QU, relativity as RE, unified as UN
    from model.consts import ALPHA_MZ, C, G
    bad = 0

    def held(what, got, want, within):
        nonlocal bad
        ok = abs(got - want) <= within
        bad += not ok
        print(f"{'  ' if ok else '! '}{what:78} {got:.10g}  against {want:.10g} ± {within:.2g}")
    will, planck, page = P.will14(), P.planck18(), P.page04()
    sun, solar_radius, au, year = 1.32712440018e20 / G, 6.957e8, float(P.iau2012_b2()), 365.25 * 86400.0
    rs = RE.schwarzschild_radius(sun)
    # The solar radii in use differ by 4e-4 of themselves; this is the IAU's nominal one.
    held("the deflection at the Sun's limb, arc seconds (Will 2014)", RE.light_deflection_weak_field(sun, solar_radius) * 648000.0 / math.pi,
         float(will["limb_arcsec"]), 1e-3)
    a, b = (float(x) for x in will["echo_us"])
    d, r = solar_radius, 1.52 * au
    # His 240 and 20 are 239.1 and 19.7, rounded to ten and to one: 1.2 µs here. A factor of 2 lost under the logarithm is 13.7.
    held("the round trip's delay at superior conjunction, Earth to Mars, µs (Will 2014)", 2e6 * RE.shapiro_delay(sun, au, r, d) / 2.0,
         a - b * math.log((d / solar_radius) ** 2 / (r / au)), 2.0)
    held("the speed at the last stable orbit, in c", RE.schwarzschild_orbital_velocity(sun, RE.schwarzschild_isco(sun)) / C, 0.5, 1e-15)
    held("kT · 8πM in ħc³/G (Page 2004)", RE.hawking_temperature(sun) * float(page["temperature"]) * math.pi * sun
         / (float(K_.hbar()) * C ** 3 / (G * K_.value("K_B"))), 1.0, 1e-14)
    held("the Casimir pressure at 1 µm, mPa (Bordag 2001: π²ħc/240a⁴)", 1e3 * QU.casimir_force_per_area(1e-6), -1.3001, 1e-3)
    p = CO.planck2018()
    held("the age now, Gyr (Planck 2018)", CO.age_of_universe(p, 1e12, 2000) / year / 1e9, float(planck["age_gyr"]), float(planck["age_gyr_uncertainty"]))
    held("1 + z where matter and radiation are equal (Planck 2018)", p.omega_m / p.omega_r, 1.0 + float(planck["z_eq"]), float(planck["z_eq_uncertainty"]))
    held("Ω_Λ (Planck 2018)", p.omega_lambda, 0.685, 0.0073)
    held("1/α̂(M_Z), from which scale_coupling_qed starts (PDG 2020)", 1.0 / ALPHA_MZ, float(P.pdg2020_alpha()["inverse"]), 1e-12)
    held("cosmic horizon entropy now, 10¹²² k_B", UN.cosmological_horizon_entropy(CO.h0_si(p)) / K_.value("K_B") / 1e122, 2.27, 0.03)
    print("the stepped rules, from the exact integral (ADR 008 holds each to what 1.0.1's documentation claims):")
    with T.wide_range():
        q = tuple(map(Real, p))
        for what, weight, z, claim in (("age_of_universe, z = 1100, n = 100", 0, 1100, 3e-8), ("comoving_distance, z = 1100, n = 100", 1, 1100, 1e-7),
                                       ("lookback_time, z = 3, n = 100", 0, 3, None), ("comoving_distance, z = 3, n = 100", 1, 3, None)):
            off = abs(float(rules.simpson(q, z, 100, weight) / rules.integral(q, z, weight) - 1))
            bad += claim is not None and off > claim
            print(f"  {what:42} {off:.2g}" + (f", documented as {claim:g}" if claim else ""))
        for n in (100, 1000):
            rule, sol = (f(fields.qcd(5), 0.1179, 91.1876, 1000.0, *a) for f, a in ((fields.running_rk4, (n,)), (fields.running, ())))
            print(f"  {f'running_coupling_qcd, M_Z to 1 TeV, n = {n}':42} {abs(float(rule / sol - 1)):.2g}")
        for m, t, n, big in ((1.0, 0.1, 4096, 50.0), (1.0, 1.0, 4096, 50.0), (1.0, 1.0, 4096, 500.0)):
            re, im = fields.position_space(m, t, big, n)
            x, y = T.cos(Real(m * t)) / (2 * m), -T.sin(Real(m * t)) / (2 * m)
            print(f"  {f'position space, m = {m:g}, t = {t:g}, Λ = {big:g}, n = {n}':42} {float(T.norm([re - x, im - y]) * 2 * m):.2g}, from e^(-im|t|)/2m")
    print(f"published numbers and documented claims: {bad} problems")
    return bad


def moved(x):
    if isinstance(x, bool):
        return not x
    if isinstance(x, float):
        return x * (1.0 + 1e-12) if x else 1e-3
    return x + 1 if isinstance(x, int) else x + "?"


def one(call, j):
    """`call` with its output j changed."""
    def f(*a):
        out = flat(call(*a))
        return (*out[:j], moved(out[j]), *out[j + 1:])
    return f


def refuse(*_):
    raise N.computation("planted")


def plant(index):
    """The faults planted in one case, and those no row reports."""
    case = CS.CASES[index]
    rows = rows_of(case, 40)[:16 if case.cost < 5 else 6]
    faults = [(f"output {j} moved", one(case.model, j)) for j in range(len(case.kinds))]
    faults += [("a NaN", lambda *a: (math.nan,) * len(case.kinds)), ("a refusal", refuse)]
    return len(faults), [f"not reported: {case.name}, {what}" for what, call in faults
                         if not any(r.problem or r.units > K for r in (judge(case, a, call) for a in rows))]


def refused(call, args):
    try:
        call(*args)
    except N.MimamsaError:
        return True
    return False


def answer(index):
    """A number planted on each row that the model refuses, and those not reported."""
    case = CS.CASES[index]
    rows = [a for a in rows_of(case, ROWS if case.cost < 5 else 40) if refused(case.model, a)]
    found = [judge(case, a, lambda *_: (42.0,) * len(case.kinds)) for a in rows]
    return len(rows), [f"not reported: {case.name}, a number at {shown(r.args)}" for r in found if not r.problem and r.units <= K]


def self_test(jobs):
    """Each case with a fault planted in its model: a number moved by a part in 1e12, a state changed, a refusal, a NaN, and a number
    on each row that the model refuses."""
    missed = planted = 0
    with multiprocessing.get_context("fork").Pool(jobs) as pool:
        for kind in (plant, answer):
            for n, lines in pool.imap(kind, range(len(CS.CASES)), chunksize=1):
                planted, missed = planted + n, missed + len(lines)
                print(*lines, sep="\n", end="\n" if lines else "")
    print(f"truth gate self-test: {planted} faults planted, {missed} not reported")
    return missed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, default=ROWS)
    ap.add_argument("--only", default="")
    ap.add_argument("--salt", default="", help="other rows than the gate's, for an audit")
    ap.add_argument("--jobs", type=int, default=max((multiprocessing.cpu_count() or 2) // 2, 1))
    for flag in ("old", "published", "self-test", "list"):
        ap.add_argument(f"--{flag}", action="store_true")
    o, start = ap.parse_args(), time.time()
    if o.published:
        sys.exit(bool(self_checks() + published()))
    if o.self_test:
        sys.exit(bool(self_test(o.jobs)))
    chosen = [i for i, c in enumerate(CS.CASES) if o.only in c.name and (c.old or not o.old)]
    bad = (0 if o.only else self_checks() + coverage()) + report(sweep(chosen, o.rows, o.old, o.jobs, o.salt), o.old, o.list)
    print(f"{time.time() - start:.0f} s")
    sys.exit(bool(bad) or not chosen)


if __name__ == "__main__":
    main()
