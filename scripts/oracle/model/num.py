"""The model's primitives: what Rust's f64 methods mean at the accuracy standard (ADR 009), and this library's error values.

Three backends, chosen per process with `use`:
- "cr" (the default, the reference): every transcendental correctly rounded by MPFR, `powi` as x^n rounded once;
- "libm": 1.0.1 as it ran on x86_64 Linux: glibc's functions, and compiler-builtins' square-and-multiply for `powi`.
  Measured, never gated;
- "count": "cr", counting the calls of each primitive in COUNTS (P6).

`max_`, `min_` and `clamp` follow Rust: max and min ignore a NaN operand, and of equal operands (±0 included) they give the
second. `div` gives the infinity or NaN that Python's `/` raises for. (falak 2.1.1's model/num.py, cut to what 1.0.1 calls.)
"""
import collections
import ctypes
import math

import golden as G
import mpfr_ref as M

PI, INFINITY, NAN, MIN_POSITIVE, MAX = math.pi, math.inf, math.nan, 2.0 ** -1022, (2.0 - 2.0 ** -52) * 2.0 ** 1023
COUNTS = collections.Counter()
NAMES = {"sin": "sin", "cos": "cos", "sinh": "sinh", "exp": "exp", "ln": "log", "ln_1p": "log1p", "log10": "log10"}
_impl = {}


def powidf2(x, n):
    """compiler-builtins' `__powidf2`, which is also LLVM's expansion of a constant exponent: square and multiply."""
    a, k, r = x, abs(n), 1.0
    while True:
        if k & 1:
            r *= a
        k >>= 1
        if not k:
            return div(1.0, r) if n < 0 else r
        a *= a


def use(backend):
    if backend == "libm":
        lib = ctypes.CDLL("libm.so.6")
        for name, c in NAMES.items():
            fn = getattr(lib, c)
            fn.argtypes, fn.restype = [ctypes.c_double], ctypes.c_double
            _impl[name] = fn
        _impl["powi"] = powidf2
        return
    for name, c in NAMES.items():
        _impl[name] = getattr(M, c)
    _impl["powi"] = M.powi
    if backend == "count":
        for name, fn in list(_impl.items()):
            def counted(*args, name=name, fn=fn):
                COUNTS[name] += 1
                return fn(*args)
            _impl[name] = counted


use("cr")


def sin(x): return _impl["sin"](x)
def cos(x): return _impl["cos"](x)
def sinh(x): return _impl["sinh"](x)
def exp(x): return _impl["exp"](x)
def ln(x): return _impl["ln"](x)
def ln_1p(x): return _impl["ln_1p"](x)
def log10(x): return _impl["log10"](x)
def powi(x, n): return _impl["powi"](x, n)


def sqrt(x):
    COUNTS["sqrt"] += 1
    return NAN if x != x or x < 0.0 else math.sqrt(x)


def div(a, b):
    if b != 0.0:
        return a / b
    if a == 0.0 or a != a or b != b:
        return NAN
    return math.copysign(INFINITY, math.copysign(1.0, a) * math.copysign(1.0, b))


def fmod(x, y):
    """Rust's `%` on f64."""
    return NAN if not math.isfinite(x) or y == 0.0 or y != y else math.fmod(x, y)


def rem_euclid(x, y):
    r = fmod(x, y)
    return r + math.fabs(y) if r < 0.0 else r


def abs_(x):
    return math.fabs(x)


def max_(a, b):
    return b if a != a else a if b != b or a > b else b


def min_(a, b):
    return b if a != a else a if b != b or a < b else b


def clamp(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


# ── errors (error.rs) ───────────────────────────────────────────────────────────────────────────────────────────────

TEXT = {"InvalidMetric": "invalid metric: {}", "Singularity": "coordinate singularity at {}: {}",
        "Superluminal": "superluminal velocity: {} > c", "NegativeEnergy": "negative energy density: {}",
        "Divergence": "divergence in {}: {}", "ConvergenceFailed": "convergence failure after {} iterations: {}",
        "InvalidCosmology": "invalid cosmological parameter: {}", "Computation": "computation error: {}",
        "NonFinite": "non-finite input in {}: {}"}


class MimamsaError(Exception):
    """An Err value: its variant and fields. `str()` is Display's text. `overflow` marks ensure_finite's: the only refusal that
    says nothing about the arguments, so the truth gate asks whether the exact result was an ordinary number."""

    def __init__(self, kind, *fields, overflow=False):
        super().__init__(TEXT[kind].format(*(shown(x) if isinstance(x, float) else x for x in fields)))
        self.kind, self.fields, self.overflow = kind, fields, overflow

    def __reduce__(self):                                # between processes: an error that cannot be sent hangs the pool
        return _error, (self.kind, self.fields, self.overflow)


def _error(kind, fields, overflow):
    return MimamsaError(kind, *fields, overflow=overflow)


def shown(x):
    """Rust's `{}` of an f64."""
    return G.rust_display(x)


def e3(x):
    """Rust's `{:.3e}`."""
    return G.rust_lower_exp(x, 3)


def computation(message, overflow=False):
    return MimamsaError("Computation", message, overflow=overflow)


def cosmology(message):
    return MimamsaError("InvalidCosmology", message)


def divergence(context, detail):
    return MimamsaError("Divergence", context, detail)


def singularity(location, detail):
    return MimamsaError("Singularity", location, detail)


def require_finite(value, context):
    if not math.isfinite(value):
        raise MimamsaError("NonFinite", context, value)


def require_all_finite(values, context):
    for v in values:
        require_finite(v, context)


def require_positive(value, name, context):
    require_finite(value, context)
    if not value > 0.0:
        raise computation(f"{context}: {name} must be positive (got {shown(value)})")


def require_non_negative(value, name, context):
    require_finite(value, context)
    if not value >= 0.0:
        raise computation(f"{context}: {name} must be non-negative (got {shown(value)})")


def ensure_finite(value, context):
    if math.isfinite(value):
        return value
    raise MimamsaError("Computation", f"{context}: result is {shown(value)}", overflow=True)


def require_finite_complex(z, context):
    for part in z:
        require_finite(part, context)


def shown_complex(z):
    """hisab::Complex's Display: `{re}+{im}i`, without the plus where the imaginary part is not >= 0 (a NaN too)."""
    return f"{shown(z[0])}{'+' if z[1] >= 0.0 else ''}{shown(z[1])}i"


def ensure_finite_complex(z, context):
    if math.isfinite(z[0]) and math.isfinite(z[1]):
        return z
    raise MimamsaError("Computation", f"{context}: result has non-finite component ({shown_complex(z)})", overflow=True)
