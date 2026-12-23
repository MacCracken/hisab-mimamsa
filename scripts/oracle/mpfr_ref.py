"""Correctly rounded results from the system MPFR library: the primitives of the bits gate (ADR 008, ADR 009).

    python3 -I -B scripts/oracle/mpfr_ref.py               # the self-checks
    python3 -I -B scripts/oracle/mpfr_ref.py --check .     # every class-C golden row of a single primitive against MPFR

MPFR (libmpfr.so.6, 4.x) is called through ctypes, so no Python package is needed. It runs at 53 bits with binary64's
exponent range (emin = -1073, emax = 1024) and `mpfr_subnormalize`, so subnormal results, overflow and exact ties round
once, exactly as IEEE round-to-nearest-even does. The binding is falak's scripts/oracle/mpfr_ref.py, cut to what
hisab-mimamsa 1.0.1 calls. No Rust anywhere.

Interface (binary64 in, binary64 out):
- `exp`, `log`, `log1p`, `log10`, `sin`, `cos`, `sinh`, and `pow(x, y)`;
- `powi(x, n)`: x^n for an integer n, rounded once (D13);
- `from_decimal(text)`: a decimal text's nearest binary64, as rustc rounds a float literal;
- `round_exact(q)`: the nearest binary64 of an exact rational;
- `bits`, `from_bits`, `same` (bit-identical, or both NaN), `VERSION`.
"""
import ctypes
import ctypes.util
import math
import pathlib
import re
import struct
import sys
from decimal import Decimal, localcontext
from fractions import Fraction

_m = ctypes.CDLL(ctypes.util.find_library("mpfr") or "libmpfr.so.6")

# mpfr_t on LP64: _mpfr_prec (long), _mpfr_sign (int, padded), _mpfr_exp (long), _mpfr_d (limb *).
_T = ctypes.c_byte * 32
_P = ctypes.c_void_p
_RNDN = 0

ONE_ARG = ("exp", "log", "log1p", "log10", "sin", "cos", "sinh")
TWO_ARG = ("pow",)

_m.mpfr_get_version.restype = ctypes.c_char_p
_m.mpfr_set_emin.argtypes = [ctypes.c_long]
_m.mpfr_set_emax.argtypes = [ctypes.c_long]
_m.mpfr_init2.argtypes = [_P, ctypes.c_long]
_m.mpfr_set_d.argtypes = [_P, ctypes.c_double, ctypes.c_int]
_m.mpfr_get_d.argtypes = [_P, ctypes.c_int]
_m.mpfr_get_d.restype = ctypes.c_double
_m.mpfr_subnormalize.argtypes = [_P, ctypes.c_int, ctypes.c_int]
_m.mpfr_subnormalize.restype = ctypes.c_int
# mpfr_strtofr returns the ternary value mpfr_subnormalize needs to round a subnormal text once.
_m.mpfr_strtofr.argtypes = [_P, ctypes.c_char_p, _P, ctypes.c_int, ctypes.c_int]
_m.mpfr_strtofr.restype = ctypes.c_int
for _n in ONE_ARG:
    getattr(_m, "mpfr_" + _n).argtypes = [_P, _P, ctypes.c_int]
    getattr(_m, "mpfr_" + _n).restype = ctypes.c_int
for _n in TWO_ARG:
    getattr(_m, "mpfr_" + _n).argtypes = [_P, _P, _P, ctypes.c_int]
    getattr(_m, "mpfr_" + _n).restype = ctypes.c_int

_a, _b, _r = _T(), _T(), _T()
for _v in (_a, _b, _r):
    _m.mpfr_init2(ctypes.byref(_v), 53)
PREC, EMIN, EMAX = 53, -1073, 1024
_m.mpfr_set_emin(EMIN)
_m.mpfr_set_emax(EMAX)

VERSION = _m.mpfr_get_version().decode()


def bits(x):
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def from_bits(b):
    return struct.unpack("<d", struct.pack("<Q", b))[0]


def same(x, y):
    """Bit-identical, or both NaN (a NaN's payload is not a rounding)."""
    return (x != x and y != y) or bits(x) == bits(y)


def _one(name):
    fn, pa, pr = getattr(_m, "mpfr_" + name), ctypes.byref(_a), ctypes.byref(_r)

    def call(x):
        _m.mpfr_set_d(pa, x, _RNDN)
        _m.mpfr_subnormalize(pr, fn(pr, pa, _RNDN), _RNDN)
        return _m.mpfr_get_d(pr, _RNDN)
    call.__name__ = name
    return call


def _two(name):
    fn, pa, pb, pr = getattr(_m, "mpfr_" + name), ctypes.byref(_a), ctypes.byref(_b), ctypes.byref(_r)

    def call(x, y):
        _m.mpfr_set_d(pa, x, _RNDN)
        _m.mpfr_set_d(pb, y, _RNDN)
        _m.mpfr_subnormalize(pr, fn(pr, pa, pb, _RNDN), _RNDN)
        return _m.mpfr_get_d(pr, _RNDN)
    call.__name__ = name
    return call


for _n in ONE_ARG:
    globals()[_n] = _one(_n)
for _n in TWO_ARG:
    globals()[_n] = _two(_n)


def powi(x, n):
    """Rust's `x.powi(n)` at the accuracy standard (D13): x^n rounded once, for an i32 n."""
    if not isinstance(n, int) or not -(2 ** 31) <= n < 2 ** 31:
        raise ValueError(f"powi: {n!r} is not an i32")
    return pow(x, float(n))


_DECIMAL = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")


def from_decimal(text):
    if not _DECIMAL.fullmatch(text):
        raise ValueError(f"from_decimal: {text!r} is not a decimal text")
    p = ctypes.byref(_r)
    _m.mpfr_subnormalize(p, _m.mpfr_strtofr(p, text.encode(), None, 10, _RNDN), _RNDN)
    return _m.mpfr_get_d(p, _RNDN)


# ── an independent reference for the self-checks: exact rationals, and series in exact arithmetic ────────────────────

def round_exact(q):
    """The nearest binary64 to the exact rational q, ties to even, subnormals and overflow included."""
    if q == 0:
        return 0.0
    a = abs(q)
    e = a.numerator.bit_length() - a.denominator.bit_length()
    while Fraction(2) ** e > a:
        e -= 1
    while Fraction(2) ** (e + 1) <= a:
        e += 1
    unit = Fraction(2) ** (max(e + 1, EMIN + PREC - 1) - PREC)
    n, rem = divmod(a, unit)
    if rem * 2 > unit or (rem * 2 == unit and n % 2 == 1):
        n += 1
    v = n * unit
    v = math.inf if v >= Fraction(2) ** EMAX else float(v)
    return -v if q < 0 else v


def _dec_ref(fn, x, digits=90):
    """fn(x) in Decimal from exp, ln and log10 alone, rounded exactly; refuses a value too close to a boundary."""
    with localcontext() as ctx:
        ctx.prec, ctx.Emax, ctx.Emin = digits + 40, 999999, -999999
        d = Decimal(x)
        v = {"exp": lambda: d.exp(), "log": lambda: d.ln(), "log1p": lambda: (1 + d).ln(), "log10": lambda: d.log10(),
             "sinh": lambda: (d.exp() - (-d).exp()) / 2}[fn]()
    q = Fraction(v)
    slack = abs(q) * Fraction(1, 10 ** (digits - 25)) + Fraction(1, 10 ** digits)
    lo, hi = round_exact(q - slack), round_exact(q + slack)
    if lo != hi:
        raise AssertionError(f"_dec_ref: {fn}({x}) lies too close to a rounding boundary")
    return lo


def _taylor_ref(fn, x):
    """sin or cos of a moderate x by its series in exact rationals; rounded exactly."""
    q = Fraction(x)
    k = 1 if fn == "sin" else 0
    s, t = Fraction(0), q if k else Fraction(1)
    while abs(t) > Fraction(1, 10 ** 60):
        s, t, k = s + t, -t * q * q / ((k + 1) * (k + 2)), k + 2
    slack = Fraction(1, 10 ** 58)
    lo, hi = round_exact(s - slack), round_exact(s + slack)
    if lo != hi:
        raise AssertionError(f"_taylor_ref: {fn}({x}) lies too close to a rounding boundary")
    return lo


POWI_N = (3, 4, 5)          # the exponents 1.0.1 passes to powi (rustsrc.powi_exponents; cr_verify.py compares)


def self_checks():
    g = globals()
    inf, nan = math.inf, math.nan
    # Exact ties round to even; subnormal, overflow and −1 ends.
    assert bits(pow(3 * 2.0 ** -215, 5.0)) == 122 and pow(0.5, 1075.0) == 0.0 and bits(pow(0.5, 1074.0)) == 1
    assert bits(exp(-745.1332191019411)) == 1 and exp(-745.2) == 0.0 and exp(709.78) < inf and exp(709.8) == inf
    assert sinh(710.4758600739439) < inf and sinh(710.476) == inf and sinh(5e-324) == 5e-324 and sinh(2.0 ** -27) == 2.0 ** -27
    # Specials (C99 Annex F, as glibc's).
    for fn, x, want in (("log", 1.0, 0.0), ("log", 0.0, -inf), ("log", -0.0, -inf), ("log", -1.0, nan), ("log1p", -1.0, -inf),
                        ("log1p", -0.0, -0.0), ("exp", -inf, 0.0), ("exp", nan, nan), ("sin", -0.0, -0.0), ("sin", inf, nan),
                        ("cos", inf, nan), ("cos", 0.0, 1.0), ("log10", 1000.0, 3.0), ("log10", 0.0, -inf), ("log10", -1.0, nan),
                        ("sinh", -0.0, -0.0), ("sinh", -inf, -inf), ("sinh", nan, nan)):
        assert same(g[fn](x), want), (fn, x, g[fn](x))
    for x, y, want in ((-1.0, inf, 1.0), (nan, 0.0, 1.0), (-0.0, 3.0, -0.0), (-1.0, 0.5, nan), (0.0, 2.0, 0.0)):
        assert same(pow(x, y), want), (x, y)
    # powi against exact rational arithmetic; n = 2 is x·x.
    for x in (0.3, 1.1, 1.0092592592592593, 1e-30, -2.7, 1.0 + 2.0 ** -52, 2.0 ** -200 / 3.0):
        for n in (2, *POWI_N):
            assert same(powi(x, n), round_exact(Fraction(x) ** n)), (x, n)
        assert same(powi(x, 2), x * x), x
    # The transcendentals against Decimal built from exp, ln and sqrt, and against exact series.
    for x in (1e-9, 0.001, 0.1, 0.37, -0.37, 0.7, 0.999, 1.0 - 2.0 ** -40):
        for fn in ("exp", "log1p", "sinh"):
            assert g[fn](x) == _dec_ref(fn, x), (fn, x)
    for x in (1.5, -3.7, 24.9, 300.0, 709.0):
        for fn in ("exp", "sinh"):
            assert g[fn](x) == _dec_ref(fn, x), (fn, x)
    for x in (1e-300, 0.37, 1.5, 24.9, 1e12, 2.72e77):
        for fn in ("log", "log10"):
            assert g[fn](x) == _dec_ref(fn, x), (fn, x)
    for x in (2.0 ** -30, 0.1, 0.5, -0.55):
        for fn in ("sin", "cos"):
            assert g[fn](x) == _taylor_ref(fn, x), (fn, x)
    for x in (3.0, -10.0, 22.0):
        for fn in ("sin", "cos"):
            assert g[fn](x) == _taylor_ref(fn, x), (fn, x)
    # A decimal text rounds once: just above and below the midpoint 5·2^-1075.
    assert from_decimal("1.2351641146031164e-323") == 3 * 5e-324
    assert from_decimal("1.2351641146031163e-323") == 2 * 5e-324
    assert from_decimal("1.8e308") == inf and bits(from_decimal("-0.0")) == 1 << 63
    for bad in ("1_000.0", "1.0f64", "", "0x10", "1e"):
        try:
            from_decimal(bad)
        except ValueError:
            continue
        raise AssertionError(f"from_decimal accepted {bad!r}")


# ── the golden corpus's class-C rows ────────────────────────────────────────────────────────────────────────────────

# Golden function name → its model: one call of one primitive.
CR_FN = {**{f"f64::{n}": globals()[n] for n in ONE_ARG if n not in ("log", "log1p")},
         "f64::ln": log, "f64::ln_1p": log1p, "f64::powi": powi}


def check(root):
    """Every class-C row of a single primitive, recomputed here. Rows of other functions are counted, not judged: their
    models are gen.py's. Returns the number of failures."""
    golden = pathlib.Path(root) / "tests" / "golden"
    if not golden.is_dir():
        raise SystemExit(f"mpfr_ref: no {golden} (write it first: scripts/oracle/gen.py --write .)")
    rows = bad = other = 0
    for path in sorted(golden.glob("*.tsv")):
        for n, line in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
            if not line or line.startswith("#"):
                continue
            fn, cls, ins, outs, _ = line.split("\t", 4)
            if cls != "C":
                continue
            if fn not in CR_FN:
                other += 1
                continue
            rows += 1
            args = [int(t[2:]) if t[0] == "i" else from_bits(int(t[2:], 16)) for t in ins.split(" ")]
            if not same(CR_FN[fn](*args), from_bits(int(outs[2:], 16))):
                bad += 1
                print(f"FAILED {path.name}:{n}: {fn}{tuple(args)}")
    print(f"mpfr_ref --check: {rows} single-primitive class C rows, {bad} failed; {other} others (MPFR {VERSION})")
    return bad


def main(argv):
    self_checks()
    if argv[1:2] == ["--check"]:
        return 1 if check(argv[2] if len(argv) > 2 else ".") else 0
    if argv[1:]:
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    print(f"mpfr_ref: self-checks pass (MPFR {VERSION})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
