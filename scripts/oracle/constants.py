"""Probe P3: every constant, preset value and float literal of hisab-mimamsa 1.0.1 against its published source (port plan §6).

    python3 -I -B scripts/oracle/constants.py --check .     # the audit: nothing differs but the listed changes
    python3 -I -B scripts/oracle/constants.py --list        # the same as Markdown tables, for port-parity.md
    python3 -I -B scripts/oracle/constants.py --self-test   # one digit changed in any audited number is reported

1.0.1's numbers come from spec_facts.txt and the sources' from published.txt, so this needs neither rust-old/ nor the
network. Each constant and preset value has one source and one exact value, an expression in what the source prints. The
port's value is that exact value rounded once to binary64 (`value(name)`), which gen.py writes from M1 on. Where 1.0.1's
bits differ, the row says why and names 1.0.1's text. A difference without a reason fails, and so does a reason without a
difference. A row whose change the maintainer has not yet accepted is a proposal, and --list marks it so.

Every other float literal of the library is accounted for too: a guard (a threshold, a tolerance, a range or a scale that
1.0.1 chose and documents, which has no source and is ported, or P4 repairs it), or a formula's number, which the truth gate
derives again in P4.

The design and the exact mathematics are brahmanda's scripts/oracle/constants.py.
"""
import ast
import functools
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import mpfr_ref as M  # noqa: E402
import published as P  # noqa: E402
import rustsrc as R  # noqa: E402

DIGITS = 80
FRIEDMANN, BRIDGE = "cosmology/friedmann.rs", "unified/scale_bridge.rs"


# ── exact mathematics ───────────────────────────────────────────────────────────────────────────────────────────────

def _atan_inverse(n):
    x = term = Q(1, n)
    total, k = Q(0), 0
    while term > Q(1, 10 ** 100):
        total += (-1) ** k * term / (2 * k + 1)
        term, k = term * x * x, k + 1
    return total


PI = 4 * (4 * _atan_inverse(5) - _atan_inverse(239))          # Machin; the error is below 1e-99


def dec(q):
    """A rational as a Decimal of DIGITS digits."""
    with localcontext() as ctx:
        ctx.prec = DIGITS
        return D(q.numerator) / D(q.denominator)


def near(d):
    """A Decimal good to DIGITS − 2 digits as an exact rational, refused if it lies too near a binary64 rounding boundary
    for that accuracy to decide the rounding."""
    q = Q(d)
    r = M.round_exact(q)
    for neighbour in (M.from_bits(M.bits(r) - 1), M.from_bits(M.bits(r) + 1)):
        edge = (Q(r) + Q(neighbour)) / 2
        if abs(q - edge) < abs(q) * Q(1, 10 ** (DIGITS - 10)):
            raise ArithmeticError(f"{float(q)!r} is too near a rounding boundary to round from {DIGITS} digits")
    return q


def powd(x, y):
    """x^y for rationals x > 0 and y, to DIGITS digits."""
    with localcontext() as ctx:
        ctx.prec = DIGITS + 10
        return (dec(x).ln() * dec(y)).exp()


def parsec_m():
    num, name = P.iau2015_b2()["au"]
    if name != "pi":
        raise ValueError("the parsec's divisor")
    return Q(num) / PI * Q(P.iau2012_b2())


def hbar():
    return Q(P.codata2018()["Planck constant"]) / (2 * PI)


def hbar_c_gev_fm():
    """ħc in GeV fm: joules over e are electronvolts."""
    c = P.codata2018()
    return hbar() * Q(c["speed of light in vacuum"]) / Q(c["elementary charge"]) / 10 ** 9 * 10 ** 15


def omega_r_h2(t0, n_eff):
    """Ω_r h²: photons at T₀ (aT⁴/c², a = π²k⁴/15ħ³c³) and n_eff massless neutrino species at (4/11)^(1/3) T₀, over the
    critical density 3H₀²/8πG at 100 km/s/Mpc: the radiation of E(z), which has no massive-neutrino term."""
    c = P.codata2018()
    g, cl, k = (Q(c[n]) for n in ("Newtonian constant of gravitation", "speed of light in vacuum", "Boltzmann constant"))
    h100 = Q(100000) / (Q(10 ** 6) * parsec_m())
    photons = 8 * PI * g * PI ** 2 * k ** 4 * Q(t0) ** 4 / (45 * hbar() ** 3 * cl ** 5 * h100 ** 2)
    with localcontext() as ctx:
        ctx.prec = DIGITS + 10
        nu = dec(Q(7, 8) * Q(n_eff)) * powd(Q(4, 11), Q(4, 3))
        return dec(photons) * (1 + nu)


def omega_r(t0, n_eff, little_h):
    with localcontext() as ctx:
        ctx.prec = DIGITS + 10
        return omega_r_h2(t0, n_eff) / dec(little_h ** 2)


# ── the constants ───────────────────────────────────────────────────────────────────────────────────────────────────

class Const(NamedTuple):
    file: str            # "" for a constant 1.0.1 does not have
    name: str
    exact: Q             # the value the port rounds
    how: str             # the expression, in the source's terms
    source: str
    was: str = ""        # 1.0.1's text, when the port's value differs
    why: str = ""
    port: str = ""       # and the port's value, as reviewed: a slip in the source's record or in `exact` then shows
    proposed: bool = False   # a change the maintainer has not yet accepted


@functools.cache
def constants():
    old, new = P.codata2018(), P.codata2022()
    c, g, k, e = (Q(old[n]) for n in ("speed of light in vacuum", "Newtonian constant of gravitation", "Boltzmann constant",
                                      "elementary charge"))
    pc, hc = parsec_m(), hbar_c_gev_fm()
    kms = Q(P.planck18()["H0"])
    si = "CODATA 2018 (and 2022), exact"
    return [
        Const("constants.rs", "C", c, "c", si),
        Const("constants.rs", "C2", c ** 2, "c²", si),
        Const("constants.rs", "G", g, "G", "CODATA 2018; 2022 has the same value"),
        Const("constants.rs", "HBAR", hbar(), "h/2π", si, "1.054571817e-34",
              "cut after ten digits; h is exact, so ħ = h/2π is", "1.0545718176461565e-34"),
        Const("constants.rs", "K_B", k, "k", si),
        Const("constants.rs", "ALPHA", Q(new["fine-structure constant"]), "α", "CODATA 2022"),
        Const("constants.rs", "ALPHA_S_MZ", Q(P.pdg2020()["alpha_s"]), "α_s(M_Z)", "PDG 2020"),
        Const("constants.rs", "M_Z_GEV", Q(P.pdg2020()["M_Z"]), "M_Z", "PDG 2020"),
        Const("constants.rs", "M_ELECTRON_GEV", Q(new["electron mass energy equivalent in MeV"]) / 1000, "mₑc² in MeV / 1000",
              "CODATA 2022"),
        Const("constants.rs", "M_MUON_GEV", Q(old["muon mass energy equivalent in MeV"]) / 1000, "m_μc² in MeV / 1000",
              "CODATA 2018; 2022 has the same value"),
        Const("constants.rs", "E_CHARGE", e, "e", si),
        Const("constants.rs", "GEV_TO_JOULES", e * 10 ** 9, "10⁹ e", si),
        Const("constants.rs", "HBAR_C_SQ_GEV2_FM2", hc ** 2, "(ħc/e)² in GeV² fm²", si, "0.038937937217",
              "cut after eleven digits; h, c and e are exact, so (ħc)² is", "0.038937937217185935"),
        Const("constants.rs", "HBAR_C_SQ_GEV2_MB", hc ** 2 * 10, "(ħc/e)² in GeV² mb, 1 fm² = 10 mb", si, "0.38937937217",
              "the same", "0.38937937217185936"),
        Const(FRIEDMANN, "H0_KM_S_MPC", kms, "H₀", "Planck 2018 VI, the abstract"),
        Const(FRIEDMANN, "MPC_IN_KM", 1000 * pc, "10⁶ × 648000/π au, in km", "IAU 2015 B2; IAU 2012 B2, exact",
              "3.085677581e19", "cut after ten digits", "3.085677581491367e+19"),
        Const(FRIEDMANN, "H0", kms / (1000 * pc), "H₀ over the megaparsec", "Planck 2018 VI; IAU 2015 B2", "",
              "derived from `MPC_IN_KM`, which moves", "2.184285241085502e-18"),
        Const("", "ALPHA_MZ", 1 / Q(P.pdg2020_alpha()["inverse"]), "1/127.952, α̂⁽⁵⁾(M_Z)",
              "PDG 2020, chapter 10: MS-bar, five quark flavours", "",
              "new: `scale_coupling_qed` starts at M_Z with α(0) (R12)", "0.007815430786544954"),
    ]


@functools.cache
def derived():
    """{name: exact value} of the port's private constants that 1.0.1 works out at each call, from its constants or its literals alone:
    the powers of c, ln 2, and the ends of Scale 4's range of heat. Each is rounded once, as the call it stands for would be."""
    c = Q(P.codata2018()["speed of light in vacuum"])
    with localcontext() as ctx:
        ctx.prec = DIGITS + 10
        logs = {"LN_2": D(2).ln(), "LOG10_2400": D(2400).log10(), "LOG10_50000": D(50000).log10()}
    return {**{f"C{n}": c ** n for n in (3, 4, 5)}, **{name: near(x) for name, x in logs.items()}}


# The consts with no published source: guards, and the bridge's own tables.
GUARDS = {
    "relativity/lorentz.rs": "MAX_COMPONENT",                    # half the root of f64::MAX, documented
    "quantum_field/mod.rs": "MAX_MOMENTUM_COMPONENT",            # the root of f64::MAX: P4 checks what it lets through
    "quantum_field/propagator.rs": "DEFAULT_EPSILON",            # the iε regulator, documented
    BRIDGE: "SIGN_ELEMENT SIGN_MODALITY PLANET_WEIGHTS ASPECT_ORB",   # the zodiac's order; the weights and the orb documented
}


# ── the preset ──────────────────────────────────────────────────────────────────────────────────────────────────────

class Field(NamedTuple):
    index: int           # which literal of `planck2018` it is
    exact: Q
    how: str
    was: str = ""
    why: str = ""
    port: str = ""
    proposed: bool = False


PRESET_FN = "CosmologicalParameters::planck2018"
PRESET_SOURCE = "Planck 2018 VI, the abstract's values (TT,TE,EE+lowE+lensing); T₀ and N_eff as the paper takes them"


@functools.cache
def preset():
    pl = P.planck18()
    h = Q(pl["H0"]) / 100
    return {
        "omega_m": Field(0, Q(pl["omega_m"]), "Ω_m"),
        "omega_r": Field(1, near(omega_r(pl["T0"], pl["N_eff"], h)), "photons and 3.046 massless ν at 2.7255 K", "9.15e-5",
                         "no source given; Ω_r h² = 4.18e-5 over 9.15e-5 is h = 0.676, not the 0.674 beside it",
                         "9.209605450980756e-05"),
        "h0": Field(3, Q(pl["H0"]), "H₀"),
        "omega_k": Field(4, Q(0), "flat"),
    }


# ── every other literal ─────────────────────────────────────────────────────────────────────────────────────────────

TRIVIAL = {Q(x) for x in ("0", "0.5", "1", "2", "3", "4")}
# (file, fn) → its literals 1.0.1 chose (thresholds, tolerances, scales); and its formula's numbers. A fn whose literals are
# all of TRIVIAL needs no row.
REST = {
    ("cosmology/expansion.rs", "cmb_temperature"): ("", "2.7255"),                        # T₀, checked against its source below
    (FRIEDMANN, "CosmologicalParameters::is_flat"): ("1e-6", ""),
    (FRIEDMANN, "integrate_ln1pz"): ("", "6.0"),                                          # Simpson's rule
    (FRIEDMANN, "critical_density"): ("", "8.0"),                                         # 3H²/8πG
    ("quantum_field/coupling.rs", "beta_qcd_one_loop"): ("", "33.0 6.0"),                 # PDG 2020 Eq. 9.3, over ln μ
    ("quantum_field/coupling.rs", "running_coupling_qcd"): ("", "33.0 6.0"),
    ("quantum_field/coupling.rs", "running_coupling_qcd_analytic"): ("", "33.0"),
    ("quantum_field/feynman.rs", "TreeDiagram::check_momentum_conservation"): ("1e-9", ""),
    ("quantum_field/feynman.rs", "verify_mandelstam_identity"): ("1e-9", ""),
    ("quantum_field/feynman.rs", "differential_cross_section_2to2"): ("", "64.0"),
    ("quantum_field/feynman.rs", "total_cross_section_2to2_massless"): ("", "16.0"),
    ("quantum_field/vacuum.rs", "casimir_force_per_area"): ("", "240.0"),                 # Bordag et al. 2001
    ("quantum_field/vacuum.rs", "casimir_energy_per_area"): ("", "720.0"),
    ("quantum_field/vacuum.rs", "regularized_vacuum_energy_density"): ("", "16.0"),
    ("quantum_field/vacuum.rs", "vacuum_energy_density_dimreg"): ("", "64.0 1.5"),
    ("relativity/black_hole.rs", "hawking_temperature"): ("", "8.0"),                     # Page 2004: 1/8πM
    ("relativity/black_hole.rs", "evaporation_time"): ("", "5120.0"),                     # Stefan–Boltzmann at T_H: the truth's
    ("relativity/lorentz.rs", "FourVector::interval_type"): ("1e-12", ""),
    ("relativity/metric.rs", "photon_sphere_radius"): ("", "1.5"),
    ("relativity/metric.rs", "schwarzschild_orbital_velocity"): ("", "1.5"),
    (BRIDGE, "sign_index"): ("", "360.0 30.0"),
    (BRIDGE, "aspect_tension_harmony"): ("60.0 90.0 120.0 180.0", ""),                    # the four aspects it documents
    (BRIDGE, "angular_separation"): ("", "360.0 180.0"),
    (BRIDGE, "house_emphasis"): ("", "360.0"),
    (BRIDGE, "spectral_archetype_from_temperature"): ("30000.0 10000.0 7500.0 6000.0 5200.0 3700.0", ""),  # OBAFGKM's bounds
    (BRIDGE, "bridge_scale_4"): ("0.01 8.0 2400.0 50000.0 2.5", ""),                      # its documented scales
    (BRIDGE, "bridge_scale_5"): ("17.0 0.1 7.5 1.8 1e-12", ""),                           # the same; 1e-12 is isotropy
}


def unaccounted():
    """(problems, how many literals): the literals of library fns that neither the preset nor a REST row accounts for."""
    problems, count, used = [], 0, set()
    for file in R.FILES:
        for fn, texts in R.float_literals(file).items():
            count += len(texts)
            if (file, fn) == (FRIEDMANN, PRESET_FN):
                continue
            guards, formula = REST.get((file, fn), ("", ""))
            known = {Q(x) for x in (guards + " " + formula).split()}
            if (file, fn) in REST:
                used.add((file, fn))
            seen = {Q(x) for x in texts} - TRIVIAL
            problems += [f"{file} {fn}: the literal {float(x)!r} has no source, guard or formula" for x in sorted(seen - known)]
            problems += [f"{file} {fn}: {float(x)!r} is listed and not there" for x in sorted(known - seen)]
    problems += [f"{f} {fn}: listed, and 1.0.1 has no such fn" for f, fn in REST.keys() - used]
    return problems, count


# ── the audit ───────────────────────────────────────────────────────────────────────────────────────────────────────

def spec_values():
    """{(file, name): (value, literal texts)} of every const of the library."""
    return {(f, f"{owner}.{name}" if owner else name): (value, texts)
            for f in R.FILES for owner, name, _, _, value, texts in R.consts(f)}


def value(name):
    """The port's constant: the exact value rounded once."""
    return M.round_exact(next(c.exact for c in constants() if c.name == name))


def preset_value(field):
    """The port's preset value: the source's, rounded once."""
    return M.round_exact(preset()[field].exact)


def was(name):
    """1.0.1's value of a constant, for the old forms the truth gate measures."""
    return next(v for (_, n), (v, _) in spec_values().items() if n == name)


def _rel(new, old):
    return float((Q(new) - Q(old)) / Q(old)) if old else 0.0


def audit():
    """(problems, rows): a row is (where, 1.0.1's number, the port's, relative change, why, source, how, proposed)."""
    problems, rows, spec = [], [], spec_values()
    left = set(spec) - {(f, n) for f, names in GUARDS.items() for n in names.split()}
    for c in constants():
        want = M.round_exact(c.exact)
        if c.port and repr(want) != c.port:
            problems.append(f"{c.name}: the source gives {want!r}, and the reviewed value is {c.port}")
        if not c.file:
            rows.append((f"`{c.name}`", None, want, 0.0, c.why, c.source, c.how, c.proposed))
            continue
        key = (c.file, c.name)
        if key not in spec:
            problems.append(f"{c.file} {c.name}: 1.0.1 has no such const")
            continue
        left.discard(key)
        got, texts = spec[key]
        differs = M.bits(got) != M.bits(want)
        if differs != bool(c.why) or texts and c.was and texts != [c.was]:
            problems.append(f"{c.file} {c.name}: 1.0.1 has {texts or got!r}, the source gives {want!r}; listed as "
                            f"{'changed from ' + (c.was or 'a derived value') if c.why else 'unchanged'}")
        rows.append((f"`{c.name}`", got, want, _rel(want, got), c.why, c.source, c.how, c.proposed))
    problems += [f"{f} {n}: a const with no source and no guard" for f, n in sorted(left)]
    texts = R.float_literals(FRIEDMANN)[PRESET_FN]
    if len(texts) != 5 or Q(texts[2]) != 1:                    # Ω_Λ = 1 − Ω_m − Ω_r is the third
        problems.append(f"planck2018: the literals are {texts}")
    for name, f in preset().items():
        got, want = M.from_decimal(texts[f.index]), M.round_exact(f.exact)
        if (M.bits(got) != M.bits(want)) != bool(f.why) or f.why and texts[f.index] != f.was:
            problems.append(f"planck2018.{name}: 1.0.1 has {texts[f.index]}, the source gives {want!r}; listed as "
                            f"{'changed from ' + f.was if f.why else 'unchanged'}")
        if f.why and repr(want) != f.port:
            problems.append(f"planck2018.{name}: the source gives {want!r}, and the reviewed value is {f.port}")
        rows.append((f"`planck2018` {name}", got, want, _rel(want, got), f.why, PRESET_SOURCE, f.how, f.proposed and bool(f.why)))
    more, count = unaccounted()
    return problems + more + sources_agree(), rows, count


def sources_agree():
    """The same number from two sources, or a printed number and the mathematics it comes from: what one transcription got
    wrong the other would show."""
    problems = []

    def same(what, a, b):
        if a != b:
            problems.append(f"two sources differ: {what}: {a} and {b}")

    def printed(what, q, text):
        """That a number printed cut, with an ellipsis or a cut table entry, is where the exact one starts."""
        digits = re.sub(r"\D", "", text.split("...")[0]).lstrip("0")
        same(what, re.sub(r"\D", "", f"{dec(q):.60e}")[:len(digits)], digits)

    old, new = P.codata2018(), P.codata2022()
    for k in ("Newtonian constant of gravitation", "speed of light in vacuum", "Boltzmann constant", "Planck constant",
              "elementary charge", "electron volt", "muon mass energy equivalent in MeV", "reduced Planck constant",
              "reduced Planck constant times c in MeV fm"):
        same(f"CODATA 2018's and 2022's {k}", old[k], new[k])
    same("the electronvolt and the elementary charge", old["electron volt"], old["elementary charge"])
    same("1.0.1's H0, and its H₀ over its megaparsec", was("H0"), was("H0_KM_S_MPC") / was("MPC_IN_KM"))
    printed("the parsec in metres, as the IAU note prints it", parsec_m(), P.iau2015_b2()["metres"])
    printed("ħ as NIST prints it, and h/2π", hbar(), old["reduced Planck constant"])
    printed("ħc in MeV fm as NIST prints it", hbar_c_gev_fm() * 1000, old["reduced Planck constant times c in MeV fm"])
    printed("(ħc)² in GeV² mb as the PDG prints it", hbar_c_gev_fm() ** 2 * 10, P.pdg2020()["hbar_c_sq"])
    b = {k: Q(v) for k, v in P.pdg2020_running().items()}
    same("b₀ of SU(3): 11 C_A and 33", b["C_A term"] * 3, b["SU(3)"])
    same("b₀'s 4 T_R n_f with T_R = 1/2, and 2 n_f", b["n_f T_R term"] / 2, b["n_f"])
    pl = P.planck18()
    same("the CMB's temperature that Planck takes, and Fixsen's rounded", Q(pl["T0"]), round(Q(P.fixsen09()), 4))
    same("cmb_temperature's literal", R.float_literals("cosmology/expansion.rs")["cmb_temperature"][0], pl["T0"])
    # Ω_r a second way: at z_eq the matter that was cold then, Ω_c + Ω_b, equals the radiation.
    z_eq, dz = Q(pl["z_eq"]), Q(pl["z_eq_uncertainty"])
    ours = (Q(pl["omega_c_h2"]) + Q(pl["omega_b_h2"])) / Q(omega_r_h2(pl["T0"], pl["N_eff"])) - 1
    if abs(ours - z_eq) > dz:
        problems.append(f"two sources differ: z_eq from Ω_r is {float(ours):.0f}, and Planck's Table 2 has {pl['z_eq']}")
    inverse = Q(P.pdg2020_alpha()["inverse"])
    if round(inverse) != Q(P.pdg2020()["inverse_alpha_mw"]):
        problems.append("two sources differ: 1/α near M_Z in the PDG's chapter 10 and its table 1")
    return problems


# ── the maintainer's list ───────────────────────────────────────────────────────────────────────────────────────────

def _sci(x, digits=3):
    """1.23e-5, not 1.23e-05."""
    m, e = f"{x:.{digits - 1}e}".split("e")
    return f"{m}e{int(e)}"


def decisions():
    """[(what, what P3 found, what the maintainer accepted on 2026-12-22)], its numbers computed here."""
    pl, inverse, now = P.planck18(), P.pdg2020_alpha()["inverse"], P.pdg2026()
    omr = float(preset()["omega_r"].exact)
    h_of = (float(omega_r_h2(pl["T0"], pl["N_eff"])) / 9.15e-5) ** 0.5
    z_eq = float((Q(pl["omega_c_h2"]) + Q(pl["omega_b_h2"])) / Q(omega_r_h2(pl["T0"], pl["N_eff"])) - 1)
    ratio = float(Q(P.codata2022()["fine-structure constant"]) * Q(inverse) - 1)
    return [
        ("R10: `HBAR`, `MPC_IN_KM`, `H0`, `HBAR_C_SQ_GEV2_FM2`, `HBAR_C_SQ_GEV2_MB`",
         "cut after ten or eleven digits, and their definitions are exact", "the definitions, rounded once"),
        ("R11: `planck2018()` Ω_r", f"9.15e-5 has no source. Photons at {pl['T0']} K and {pl['N_eff']} massless neutrinos, over"
         f" h² = 0.674², give {_sci(omr, 4)}; 9.15e-5 belongs to h = {h_of:.3f}. Planck's own Table 2 agrees: its z_eq ="
         f" {pl['z_eq']} ± {pl['z_eq_uncertainty']}, and this radiation gives {z_eq:.0f}. brahmanda 2.0.0 took the same step",
         f"{omr!r}, documented as E(z)'s simplification (all neutrinos massless)"),
        ("R12: `scale_coupling_qed`", f"it runs from M_Z with α(0) = 1/137.036. The PDG's value there is 1/{inverse}, so a"
         f" result near it is {-ratio * 100:.1f} % low. Its QCD twin does start from the value at M_Z",
         "a new constant `ALPHA_MZ` = 1/127.952, and the function starts from it"),
        ("R13: `ALPHA_S_MZ`, `M_Z_GEV`", f"they are PDG 2020's, as documented. The newest edition (2026) has {now['alpha_s']} and"
         f" {now['M_Z']}: changes of {_sci(float(Q(now['alpha_s']) / Q(P.pdg2020()['alpha_s']) - 1), 2)} and"
         f" {_sci(float(Q(now['M_Z']) / Q(P.pdg2020()['M_Z']) - 1), 2)}, each within a seventh of its uncertainty",
         "keep PDG 2020, the edition 1.0.1 documents and the one ALPHA_MZ comes from"),
    ]


# ── the self-test ───────────────────────────────────────────────────────────────────────────────────────────────────

def _bump(x):
    """A decimal text with its last digit one higher; past 15 significant digits, the fifteenth."""
    mantissa = x.split("e")[0]
    places = [i for i, ch in enumerate(mantissa) if ch.isdigit()]
    places = places[next((n for n, i in enumerate(places) if mantissa[i] != "0"), 0):]
    k = places[min(len(places), 15) - 1]
    return x[:k] + str((int(x[k]) + 1) % 10) + x[k + 1:]


def _clear():
    constants.cache_clear()
    preset.cache_clear()


def _tampered(job):
    """Whether the audit reports one changed number: a literal of a fn, a const's literal, or a number of the sources."""
    kind, a, b, k = job
    real = {"literals": R.float_literals, "consts": R.consts, "source": P.recorded}
    try:
        if kind == "literals":
            base = real[kind](a)
            new = {**base, b: base[b][:k] + [_bump(base[b][k])] + base[b][k + 1:]}
            R.float_literals = lambda f: new if f == a else real["literals"](f)
        elif kind == "consts":
            rows = list(real[kind](a))
            owner, name, vis, ty, val, texts = rows[b]
            if texts:
                texts = texts[:k] + [_bump(texts[k])] + texts[k + 1:]
                val = M.from_decimal(texts[0])
            else:
                val = M.from_bits(M.bits(val) + 1)
            rows[b] = (owner, name, vis, ty, val, texts)
            R.consts = lambda f: rows if f == a else real["consts"](f)
        else:
            _clear()
            line = real[kind]()[a]
            m = list(re.finditer(_NUMBER, line))[k]
            new = {**real[kind](), a: line[:m.start(1)] + _bump(m[1]) + line[m.end(1):]}
            P.recorded = lambda: new
        return job, bool(audit()[0])
    except (ArithmeticError, ValueError, ZeroDivisionError, KeyError):
        return job, True                                # the change broke a reading: reported too
    finally:
        R.float_literals, R.consts, P.recorded = real["literals"], real["consts"], real["source"]
        _clear()


# Numbers a reader records that no constant depends on: the published checks' (the truth's: truth_check.py --published), the
# newest PDG's, kept for the maintainer's list, CODATA 2018's α and mₑ (1.0.1 takes 2022's), and Fixsen's T₀, which is
# compared as Planck rounds it.
UNREAD = {"codata2018": {"fine-structure constant", "electron mass energy equivalent in MeV"}, "fixsen09": {"*"},
          "bordag01": {"*"}, "hogg99": {"*"}, "page04": {"*"}, "will14": {"*"}, "pdg2026": {"*"},
          "pdg2020_alpha": {"uncertainty"}, "pdg2020_running": {"over pi", "over pi again"},
          "planck18": {"age_gyr", "age_gyr_uncertainty", "z_eq", "z_eq_uncertainty", "omega_c_h2", "omega_b_h2"}}
_NUMBER = r"'(-?\d[\d.e+-]*)'"


def _source_jobs():
    jobs = []
    for name, line in P.recorded().items():
        skip, value_ = UNREAD.get(name, set()), ast.literal_eval(line)
        labels = []
        for key, v in (value_.items() if isinstance(value_, dict) else [("", value_)]):
            labels += [key] * len(re.findall(_NUMBER, repr(v)))
        if len(labels) != len(re.findall(_NUMBER, line)):
            raise ValueError(f"{name}: the record's numbers and their labels")
        jobs += [("source", name, "", k) for k, key in enumerate(labels) if "*" not in skip and key not in skip]
    return jobs


def self_test():
    """Each audited number of 1.0.1, and each number of a source that the audit reads, gets its last digit changed."""
    jobs = [("literals", FRIEDMANN, PRESET_FN, k) for k in range(len(R.float_literals(FRIEDMANN)[PRESET_FN]))]
    jobs += [("literals", f, fn, k) for f, fn in REST for k, t in enumerate(R.float_literals(f)[fn]) if Q(t) not in TRIVIAL]
    for f in R.FILES:
        for n, (owner, name, _, _, val, texts) in enumerate(R.consts(f)):
            if name not in GUARDS.get(f, "").split():
                jobs += [("consts", f, n, k) for k in range(len(texts or [0]))]
    jobs += _source_jobs()
    with ProcessPoolExecutor(8) as pool:
        missed = [job for job, seen in pool.map(_tampered, jobs, chunksize=8) if not seen]
    for m in missed[:60]:
        print(f"  not reported: {m}")
    print(f"constants --self-test: {len(jobs)} numbers changed one at a time, {len(missed)} not reported")
    return 1 if missed else 0


def main(argv):
    if argv[1:] == ["--self-test"]:
        return self_test()
    if argv[1:] != ["--list"] and (len(argv) != 3 or argv[1] != "--check"):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    problems, rows, count = audit()
    for p in problems:
        print("  " + p)
    changed = [r for r in rows if r[4]]
    if argv[1] == "--list":
        print("| 1.0.1 | has | the source's | change | why | source |\n|---|---:|---:|---:|---|---|")
        for where, got, want, rel, why, source, how, proposed in changed:
            was_ = "—" if got is None else f"{got!r}"
            print(f"| {where} | {was_} | {want!r} | {'—' if got is None else f'{rel:+.1e}'} | {why}"
                  f"{' (proposed)' if proposed else ''} | {how}, {source} |")
        print("\n| Unchanged | value | source |\n|---|---:|---|")
        for where, got, _, _, why, source, how, _ in rows:
            if not why:
                print(f"| {where} | {got!r} | {how}, {source} |")
        print("\n| Decided | what P3 found | accepted 2026-12-22 |\n|---|---|---|")
        for what, found, proposal in decisions():
            print(f"| {what} | {found} | {proposal} |")
        print()
    print(f"constants: {len(constants())} constants and {len(preset())} preset values against their sources, {count} literals"
          f" accounted for: {len(changed)} changed ({sum(1 for r in changed if r[7])} proposed), {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
