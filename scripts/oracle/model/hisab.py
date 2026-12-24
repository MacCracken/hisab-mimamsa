"""hisab 3.6.0's complex arithmetic and RK4, bit for bit (ADR 011): the model of what this library calls and does not write.

    mul(a, b), div(a, b), scale(a, s)      cx_mul_into, cx_div_into, cx_scale_into, on (re, im) pairs
    rk4_steps(f, t0, y0, t_end, n)         num_rk4_steps, f(t, y) in binary64

Written from hisab's documented contract, not from its code, where the contract is enough:
- **a product** is the plain formula. A part that is not finite over four finite operands is the same formula with an unbounded exponent,
  each operation rounded to 53 bits, then put into place (past DBL_MAX, an infinity);
- **a quotient** is Smith's: divide through by the larger part of b. Where a sum would overflow, the operands are scaled by 1/4 first. Where
  the ratio, the denominator or a numerator underflows, it is Smith's formula with an unbounded exponent, each operation rounded to 53
  bits, and each part of the quotient rounded once into place.
The unbounded forms are exact rationals here (`_X`), so they share no code or method with hisab's.

`rk4_steps` follows hisab's comments step by step: the state is a double and a running correction, h/6 carries its own rounding error,
and every time is formed from t0. Python's floats are IEEE binary64 with ties to even, so + − × ÷ need no library.
"""
import math
from fractions import Fraction

import mpfr_ref as M

INF, NAN = math.inf, math.nan
DBL_MIN = 2.0 ** -1022


# ── numbers with an unbounded exponent ──────────────────────────────────────────────────────────────────────────────

class _X:
    """A 53-bit number of any size: an exact rational, and the sign that a zero has."""
    __slots__ = ("q", "neg")

    def __init__(self, q, neg):
        self.q, self.neg = q, neg

    @staticmethod
    def of(x):
        return _X(Fraction(x), math.copysign(1.0, x) < 0)

    @staticmethod
    def rounded(q, zero_neg):
        """q to 53 significant bits, ties to even; `zero_neg` is the sign if q is 0."""
        if q == 0:
            return _X(q, zero_neg)
        a = abs(q)
        e = a.numerator.bit_length() - a.denominator.bit_length()
        if Fraction(2) ** e > a:
            e -= 1
        unit = Fraction(2) ** (e - 52)
        n, rem = divmod(a, unit)
        n += rem * 2 > unit or (rem * 2 == unit and n % 2 == 1)
        return _X(n * unit if q > 0 else -n * unit, q < 0)

    def __mul__(self, o):
        return _X.rounded(self.q * o.q, self.neg != o.neg)

    def __truediv__(self, o):
        return _X.rounded(self.q / o.q, self.neg != o.neg)

    def __add__(self, o):
        return _X.rounded(self.q + o.q, self.neg and o.neg)             # −0 only from two of them; x − x is +0

    def __neg__(self):
        return _X(-self.q, not self.neg)

    def __sub__(self, o):
        return self + -o


def _place(q, neg):
    """An exact number as a double, rounded once."""
    return M.round_exact(q) if q else (-0.0 if neg else 0.0)


# ── complex arithmetic ──────────────────────────────────────────────────────────────────────────────────────────────

def _finite(*xs):
    return all(map(math.isfinite, xs))


def _over(n, d):
    """IEEE n / d, where Python raises for d = 0."""
    if d:
        return n / d
    if n != n or n == 0 or d != d:
        return NAN
    return math.copysign(INF, n) * math.copysign(1.0, d)


def mul(a, b):
    (ar, ai), (br, bi) = a, b
    re, im = ar * br - ai * bi, ar * bi + ai * br
    if _finite(ar, ai, br, bi) and not _finite(re, im):
        xr, xi, yr, yi = map(_X.of, (ar, ai, br, bi))
        if not math.isfinite(re):
            p = xr * yr - xi * yi
            re = _place(p.q, p.neg)
        if not math.isfinite(im):
            p = xr * yi + xi * yr
            im = _place(p.q, p.neg)
    return re, im


def scale(a, s):
    return a[0] * s, a[1] * s


def _smith(ar, ai, br, bi, over=_over):
    """Smith's quotient: (ratio, denominator, the two numerators)."""
    if abs(bi) < abs(br):
        r = over(bi, br)
        return r, br + bi * r, ar + ai * r, ai - ar * r
    r = over(br, bi)
    return r, br * r + bi, ar * r + ai, ai * r - ar


def _small(x):
    """Zero or subnormal."""
    return abs(x) < DBL_MIN


def _lost(n, plain, other):
    """Whether the numerator n = plain ± other · ratio may have lost bits below the range: a subnormal one has; a zero one has only
    where its plain term is itself zero or subnormal and the other part is not zero."""
    return n != 0 and _small(n) or n == 0 and _small(plain) and other != 0


def _div_extended(ar, ai, br, bi):
    xr, xi, yr, yi = map(_X.of, (ar, ai, br, bi))
    if abs(bi) < abs(br):
        r = yi / yr
        d, nr, ni = yr + yi * r, xr + xi * r, xi - xr * r
    else:
        r = yr / yi
        d, nr, ni = yr * r + yi, xr * r + xi, xi * r - xr
    return tuple(_place(n.q / d.q, n.neg != d.neg) for n in (nr, ni))


def _div_rescued(q, ar, ai, br, bi):
    """The quotient where Smith's sums passed DBL_MAX or an operand was not finite; q is what they gave."""
    if _finite(br, bi):
        ar, ai = 0.25 * ar, 0.25 * ai
        if max(abs(br), abs(bi)) >= 2.0 ** 1021:
            _, d, nr, ni = _smith(ar, ai, 0.25 * br, 0.25 * bi)
            return _over(nr, d), _over(ni, d)
        _, d, nr, ni = _smith(ar, ai, br, bi)
        return 4.0 * _over(nr, d), 4.0 * _over(ni, d)
    if math.inf in (abs(br), abs(bi)) and (q[0] != q[0] or q[1] != q[1]):              # C99 G.5.1: a finite a over it is 0
        c, d = (math.copysign(1.0 if math.isinf(p) else 0.0, p) for p in (br, bi))
        return 0.0 * (ar * c + ai * d), 0.0 * (ai * c - ar * d)
    return q


def div(a, b):
    (ar, ai), (br, bi) = a, b
    if br == 0 and bi == 0:                                                            # C99 G.5.1: a's direction, turned by b's sign
        return tuple(NAN if p != p or p == 0 else math.copysign(INF, p) * math.copysign(1.0, br) for p in a)
    r, d, nr, ni = _smith(ar, ai, br, bi)
    q = _over(nr, d), _over(ni, d)
    if not _finite(d, nr, ni):
        return _div_rescued(q, ar, ai, br, bi)
    swap = not abs(bi) < abs(br)
    lost = _lost(nr, ai, ar) or _lost(ni, ar, ai) if swap else _lost(nr, ar, ai) or _lost(ni, ai, ar)
    if (br if swap else bi) != 0 and (_small(r) or _small(d) or lost):
        return _div_extended(ar, ai, br, bi)
    return q


# ── RK4 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────

def _high(x):
    """x with its low 27 bits cleared, so that products of halves are exact or nearly."""
    return M.from_bits(M.bits(x) & 0xFFFFFFFFF8000000)


def _quotient_error(p, pe, q, m):
    """What q = p / m lost to rounding, with p short by pe: ((p − q m) + pe) / m, the product taken on halves."""
    qh, mh = _high(q), _high(m)
    ql, ml = q - qh, m - mh
    r = ((p - qh * mh) - qh * ml - ql * mh) - ql * ml
    return (r + pe) / m


def rk4_steps(f, t0, y0, t_end, n):
    """y(t_end), or None where hisab refuses: n below 1, or a t0, y0 or t_end that is not finite. A state that overflows on the
    way is no refusal: hisab returns the infinity or NaN it becomes."""
    if n < 1 or not _finite(t0, y0, t_end):
        return None
    u, ru, span = 1.0, 1.0, abs(t_end - t0)
    if not span < INF:                                   # times in units of 1/u, slopes in units of u
        u, ru = 0.5, 2.0
    elif span < 2.0 ** -900:
        u, ru = 2.0 ** 128, 2.0 ** -128
    ta, tb = t0 * u, t_end * u
    m2 = 2.0 * float(n)
    p = tb - ta
    pv = p - tb
    pe = (tb - (p - pv)) - (ta + pv)
    m6 = m2 * 3.0
    hh, h6 = p / m2, p / m6
    h6e = _quotient_error(p, pe, h6, m6)
    s, c, t = y0, 0.0, t0
    for i in range(n):
        y = s + c
        th = (ta + float(2 * i + 1) * hh) * ru
        tf = (ta + float(2 * i + 2) * hh) * ru if i + 1 < n else t_end
        k1 = f(t, y) * ru
        k2 = f(th, y + hh * k1) * ru
        k3 = f(th, y + hh * k2) * ru
        k4 = f(tf, y + 2.0 * (hh * k3)) * ru
        total = (k1 + k4) + 2.0 * (k2 + k3)
        d = h6 * total
        sn = s + d
        if abs(sn) < INF:
            e = (d - sn) + s if abs(s) < abs(d) else (s - sn) + d
            c = c + (e + h6e * total)
        else:
            c = 0.0
        s, t = sn, tf
    return s + c


# ── the exact values, for the measured distance of each from the truth ──────────────────────────────────────────────

def exact_mul(a, b):
    (ar, ai), (br, bi) = (map(Fraction, p) for p in (a, b))
    return ar * br - ai * bi, ar * bi + ai * br


def exact_div(a, b):
    (ar, ai), (br, bi) = (map(Fraction, p) for p in (a, b))
    n = br * br + bi * bi
    return (ar * br + ai * bi) / n, (ai * br - ar * bi) / n


def self_checks():
    assert div((1.0, 2.0), (3.0, 4.0)) == (0.44, 0.08) and mul((1.0, 2.0), (3.0, 4.0)) == (-5.0, 10.0)
    assert div((0.0, 1.0), (4e154, 1e-10)) == (6.25e-320, 2.5e-155)                    # R6's propagator, and its real part once
    top = 2.0 ** 1023
    assert mul((top, top), (2.0, 2.0)) == (0.0, INF)                                   # ∞ − ∞ in the plain formula
    assert div((top, 0.0), (top, top)) == (0.5, -0.5)
    assert div((1.0, 1.0), (INF, 0.0)) == (0.0, 0.0) and div((1.0, 0.0), (-0.0, 0.0))[0] == -INF
    assert div((0.0, 2.0 ** 1000), (2.0 ** 100, 2.0 ** -1000)) == (2.0 ** -200, 2.0 ** 900)
    for x in (1.1, 3e-320, 7.5e300):                                                   # an ordinary _X is the double operation
        assert _place((_X.of(x) * _X.of(0.3)).q, False) == x * 0.3 or _small(x * 0.3)
        assert _place((_X.of(x) + _X.of(0.3)).q, False) == x + 0.3
    assert rk4_steps(lambda t, y: 2.0 * t, 0.0, 0.0, 3.0, 4) == 9.0 and rk4_steps(lambda t, y: y, 0.0, 1.0, 1.0, 0) is None
    assert abs(rk4_steps(lambda t, y: -y, 0.0, 1.0, 1.0, 1000) - 0.36787944117144233) < 1e-13                         # 1/e


if __name__ == "__main__":
    self_checks()
    print("model/hisab: self-checks pass")
