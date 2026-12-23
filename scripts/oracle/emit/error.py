"""The golden module `error`: MimamsaError's Display text, the checks of error.rs, and a message's placeholders (D12). Class A, bytes.

The Display forms are read from the spec's own `#[error("…")]` attributes, and the checks are the model's (model/num.py).
(brahmanda 2.1.0's emit/error.py, for this library's variants.)
"""
import math
import random
import re

import golden as G
import mpfr_ref as M
import rustsrc as R
from model import num as N

TEXTS = ["", "comoving_distance", "r=1.234e3", "u = 0 (perfect alignment): magnification diverges", "H²(z) < 0 at z = -0.5", "tab\tand newline\n",
         "{} {i} {s} {:e} braces", "quote \" and \\ slash", "a" * 300]
VALUES = [-1.0, 0.0, -0.0, math.nan, math.inf, -math.inf, 1e-7, 1e300, -5e-324, 1.7976931348623157e308, 0.1 + 0.2, 1e21, 299792458.0, 3e8]
TEXTED = {"InvalidMetric", "InvalidCosmology", "Computation"}          # one string each; the others by their fields' names


def shapes():
    """{variant: its Display form}, from the spec."""
    variants = next(e for e in R.enums("error.rs") if e[0] == "MimamsaError")[4]
    return {name: next(a for a in attrs if a.startswith("error("))[7:-2] for name, _, attrs in variants}


FORMS = shapes()


def display(kind, fields):
    """Rust's `{}` of the variant: its attribute's text with each `{field}` replaced. The model's own form must give the same."""
    names = re.findall(r"\{(\w+)\}", FORMS[kind])
    text = re.sub(r"\{(\w+)\}", lambda m: G.rust_display(fields[m[1]]) if isinstance(fields[m[1]], float) else str(fields[m[1]]), FORMS[kind])
    model = str(N.MimamsaError(kind, *(fields[n] for n in names)))
    if text != model:
        raise ValueError(f"{kind}: the spec's {text!r} is not the model's {model!r}")
    return text


def debug_str(t):
    """Rust's `{:?}` of a &str whose other characters are printable: tests/logging.tcyr has the events that use it."""
    named = {'"': '\\"', "\\": "\\\\", "\t": "\\t", "\r": "\\r", "\n": "\\n"}
    return '"' + "".join(named.get(c) or (f"\\u{{{ord(c):x}}}" if ord(c) < 32 or ord(c) == 127 else c) for c in t) + '"'


def debug_f64(x):
    """Rust's `{:?}` of an f64: `{}` with a point, and the shortest exponent form below 1e-4 and from 1e16."""
    if not math.isfinite(x):
        return G.rust_display(x)
    if x and not 1e-4 <= abs(x) < 1e16:
        return G.rust_shortest_exp(x)
    t = G.rust_display(x)
    return t if "." in t else t + ".0"


HOW = {"{}": G.rust_display, "{:e}": G.rust_shortest_exp, "{:.3e}": lambda x: G.rust_lower_exp(x, 3), "{:?}": debug_f64,
       "{i}": str, "{s}": str, "{q}": debug_str}
KINDS = {"{i}": "i", "{s}": "s", "{q}": "s"}
PLACE = re.compile("|".join(map(re.escape, HOW)))


def formatted(text, args):
    """The text of src/error.cyr's placeholders, each taking the next argument while there is one: f64s, ints and strs."""
    rest = list(args)
    return PLACE.sub(lambda m: HOW[m[0]](rest.pop(0)) if rest else m[0], text)


def refusal(e):
    """The tokens of an error: its variant and its Display text."""
    names = re.findall(r"\{(\w+)\}", FORMS[e.kind])
    return [G.err(e.kind), G.s(display(e.kind, dict(zip(names, e.fields, strict=True))))]


def outcome(fn, *args):
    """What a check answers: the tokens of its Ok, or its error's."""
    try:
        got = fn(*args)
    except N.MimamsaError as e:
        return refusal(e)
    return [G.i(0)] if got is None else [G.f(x) for x in (got if isinstance(got, tuple) else (got,))]


def display_rows(m, rng):
    """Every variant: the row's inputs are its two texts, its count and its value, whichever it has."""
    for name, form in FORMS.items():
        names = set(re.findall(r"\{(\w+)\}", form))
        texts = [(t, "") for t in TEXTS] if len(names - {"iterations", "value", "v", "rho"}) < 2 else \
            [(a, b) for a in TEXTS for b in TEXTS[:4] + [rng.choice(TEXTS)]]
        for a, b in texts if names - {"v", "rho"} else [("", "")]:
            for n in (0, 1, 100, 2 ** 63 - 1) if "iterations" in names else (0,):
                for x in VALUES if names & {"value", "v", "rho"} else (0.0,):
                    detail = b if len(texts) > len(TEXTS) else a
                    fields = {"0": a, "location": a, "context": a, "detail": detail, "iterations": n, "value": x, "v": x, "rho": x}
                    m.row("MimamsaError::to_string", "A", [G.e("MimamsaError", name), G.s(a), G.s(b), G.i(n), G.f(x)], [G.s(display(name, fields))])


def check_rows(m, rng):
    values = VALUES + [M.from_bits(rng.getrandbits(64)) for _ in range(40)] + [M.from_bits(0xFFF8000000000001), 5e-324, 1.0]
    for x in values:
        for c in ("beta", "comoving_distance"):
            m.row("error::require_finite", "A", [G.f(x), G.s(c)], outcome(N.require_finite, x, c))
            m.row("error::ensure_finite", "A", [G.f(x), G.s(c)], outcome(N.ensure_finite, x, c))
            for fn in (N.require_positive, N.require_non_negative):
                m.row(f"error::{fn.__name__}", "A", [G.f(x), G.s("mass_kg"), G.s(c)], outcome(fn, x, "mass_kg", c))
    nonfinite = [x for x in values if not math.isfinite(x)]
    lists = [[], [1.0], [math.nan], [1.0, 2.0, math.inf], [-math.inf, 1.0], [1.0, math.nan, 2.0]]
    lists += [[rng.uniform(-1e7, 1e7) for _ in range(k)] + [x] for k in (1, 2, 5) for x in nonfinite]                # the last alone
    for _ in range(80):
        v = [rng.choice(values) if rng.random() < 0.3 else rng.uniform(-1e7, 1e7) for _ in range(rng.randrange(5))]
        lists.append(v + [rng.choice(values) for _ in range(rng.randrange(3))])
    for v in lists:
        m.row("error::require_all_finite", "A", [G.s("tree_level_amplitude")] + [G.f(x) for x in v], outcome(N.require_all_finite, v, "tree_level_amplitude"))
    pairs = [(a, b) for a in VALUES for b in VALUES] + [(rng.choice(values), rng.choice(values)) for _ in range(120)]
    for z in pairs:
        for fn in (N.require_finite_complex, N.ensure_finite_complex):
            m.row(f"error::{fn.__name__}", "A", [G.f(z[0]), G.f(z[1]), G.s("scalar_propagator")], outcome(fn, z, "scalar_propagator"))


# 1.0.1's messages in their own forms, then what is no placeholder, or has no word left.
FORMATS = ["{s}: {s} is {}", "{s}: z must be > -1 (got {})", "{s}: {s} must be {s} (got {})", "r={:.3e}: inside event horizon (r_s={:.3e})",
           "point_lens_magnification: u = {:e} is too small: magnification overflows", "invalid lensing geometry: d_lens={:.3e}, d_source={:.3e}",
           "value={:?} name={q} context={q}", "alpha_s_0={:?} mu_0_gev={:?} n_f={i} denom={:?}", "{s}: result is {}", "{}{}{}{}", "{i}{s}", "{q}", "{i}", "a{}b"]
PLAIN = ["", "no placeholder", "{", "}{", "{x} {i", "{", "{:", "{:e", "{:.3e", "{:.3f}", "{:.3}", "{s", "{q {", "{{}}", "{ }", "é{"]


def format_rows(m, rng):
    values = VALUES + [M.from_bits(rng.getrandbits(64)) for _ in range(40)] + [1e-4, 9.999e-5, 1e16, 9999999999999998.0, 9.9995, 5e22, -1.5]
    draw = {"i": lambda: rng.choice((0, 7, -7, 5, 2 ** 63 - 1, -2 ** 63)), "f": lambda: rng.choice(values),
            "s": lambda: rng.choice(("ctx::fn", "", "ü{}", "say \"no\"\\", "\t\r\n\x01\x1f\x7f", "|M|²"))}
    for text in FORMATS + PLAIN:
        kinds = [KINDS.get(p, "f") for p in PLACE.findall(text)][:4]
        for _ in range(16 if kinds else 1):
            args = [draw[k]() for k in kinds]
            m.row("format!", "A", [G.s(text)] + [{"f": G.f, "i": G.i, "s": G.s}[k](a) for k, a in zip(kinds, args)], [G.s(formatted(text, args))])


def emit():
    m = G.Module("error")
    rng = random.Random(4102)
    display_rows(m, rng)
    check_rows(m, rng)
    format_rows(m, rng)
    return m
