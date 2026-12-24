"""Shows that what gen.py makes does not depend on the machine that makes it.

    python3 -I -B scripts/oracle/portable.py --check         # every generated file, made with the C library's mathematics refused
    python3 -I -B scripts/oracle/portable.py --self-test     # each kind of use is refused, and what is exact is not

digests.txt is recorded on one machine and compared on others. The C library does not round exp, log, pow, cos and the like correctly, so an
argument that is drawn with one of them can have another last digit under another glibc, or on a processor without FMA. The gate passed here and
failed in CI for that on 2026-12-24: cosh, under glibc 2.44 and 2.43. So here, while the files are made,

- a function of `math` or `cmath` raises, but for those in EXACT, whose results IEEE 754 or their definition fixes; so do the ones that `random`
  took from `math` for its own (`gauss` and the like need them), and the backend of model/num.py that is the C library's on purpose;
- `x ** y` and `pow(x, y)` raise where the result is a float and not the exact power. 2.0 ** -52 is; 10.0 ** -3 and 1.1 ** 2 are not. The
  modules of scripts/oracle are read through a loader that sends each `**` here;
- `sum` raises where its floats, added one by one, give another number: Python compensates for their rounding from 3.12 on, and not before.

MPFR, integers, fractions, + − × ÷ and √ are the same everywhere.
"""
import ast
import builtins
import cmath
import ctypes
import functools
import importlib.machinery
import math
import operator
import random
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXACT = {"sqrt", "fabs", "floor", "ceil", "trunc", "fmod", "remainder", "copysign", "nextafter", "ulp", "ldexp", "frexp", "modf", "fma", "fsum", "isfinite",
         "isinf", "isnan", "isclose", "gcd", "lcm", "isqrt", "comb", "perm", "factorial", "prod", "degrees", "radians"}
RANDOMS_OWN = ("_acos", "_cos", "_exp", "_log", "_sin", *(("_lgamma", "_log2") if sys.version_info >= (3, 12) else ()))
powers = 0


class NotPortable(Exception):
    pass


def refused(name):
    def call(*args, **kwargs):
        raise NotPortable(f"{name}{args}: the C library's, whose last digit is not the same everywhere")
    return call


def power(x, y, *mod):
    """x ** y, if that is the same everywhere."""
    global powers
    z = _pow(x, y, *mod)
    if isinstance(z, complex):
        raise NotPortable(f"{x!r} ** {y!r}: a complex power")
    if isinstance(z, float) and math.isfinite(x) and math.isfinite(y):
        if y != int(y) or not math.isfinite(z) or abs(y) > 1074 and abs(x) not in (0, 1) or Fraction(x) ** int(y) != Fraction(z):
            raise NotPortable(f"{x!r} ** {y!r} is not exactly {z!r}: the C library's pow, whose last digit is not the same everywhere")
        powers += 1
    return z


def total(xs, start=0):
    """sum(xs), if that is the same in every Python."""
    xs = list(xs)
    z = _sum(xs, start)
    if isinstance(z, float) and z == z and z != functools.reduce(operator.add, xs, start):
        raise NotPortable(f"sum({xs}): Python 3.12 adds floats another way than 3.11, so take math.fsum")
    return z


def magnitude(x):
    """abs(x), but for a complex number, whose magnitude is the C library's hypot."""
    return refused("abs")(x) if isinstance(x, complex) else _abs(x)


_pow, _sum, _abs = builtins.pow, builtins.sum, builtins.abs


class Powers(ast.NodeTransformer):
    """x ** y as a call of `power`."""
    def visit_BinOp(self, node):
        self.generic_visit(node)
        if not isinstance(node.op, ast.Pow):
            return node
        return ast.copy_location(ast.Call(ast.Name("__power__", ast.Load()), [node.left, node.right], []), node)

    def visit_AugAssign(self, node):
        if isinstance(node.op, ast.Pow):
            raise NotPortable(f"line {node.lineno}: write x = x ** y, which can be looked at")
        return self.generic_visit(node)


def compiled(source, path):
    return compile(ast.fix_missing_locations(Powers().visit(ast.parse(source, path))), path, "exec", dont_inherit=True)


class Loader(importlib.machinery.SourceFileLoader):
    def get_code(self, fullname):                                   # from the source: a .pyc has its powers as they were
        path = self.get_filename(fullname)
        return compiled(self.get_data(path), path)


class Finder:
    @staticmethod
    def find_spec(name, path=None, target=None):
        spec = importlib.machinery.PathFinder.find_spec(name, path, target)
        if spec and spec.origin and Path(spec.origin).is_relative_to(HERE):
            spec.loader = Loader(spec.loader.name, spec.loader.path)
            return spec
        return None


def guard():
    """From here on, in this process."""
    for module in (math, cmath):
        for name in dir(module):
            if callable(getattr(module, name)) and not name.startswith("_") and (module is cmath or name not in EXACT):
                setattr(module, name, refused(f"{module.__name__}.{name}"))
    for name in RANDOMS_OWN:
        if not hasattr(random, name):
            raise NotPortable(f"random has no {name} any more: see what it calls now")
        setattr(random, name, refused(f"random's {name}"))
    random.Random.paretovariate = refused("random's paretovariate")          # its own `**`, which the loader does not read
    load = ctypes.CDLL

    def library(name, *args, **kwargs):
        if name and Path(name).name.startswith("libm.so"):
            raise NotPortable(f"{name} is the C library's mathematics")
        return load(name, *args, **kwargs)
    ctypes.CDLL, ctypes.cdll = library, ctypes.LibraryLoader(library)
    builtins.pow = builtins.__power__ = operator.pow = operator.__pow__ = operator.ipow = operator.__ipow__ = power
    builtins.sum, builtins.abs = total, magnitude
    sys.meta_path.insert(0, Finder)


def check():
    guard()
    sys.path.insert(0, str(HERE))
    import gen
    gen.committed()
    files = {p: text for p, text in gen.corpus().items() if p.endswith(".tsv")}
    want = (HERE / "digests.txt").read_text(encoding="utf-8")
    bad = [line.split()[1] for line in gen.digests(files).splitlines() if line not in want.splitlines()]
    for p in bad:
        print(f"  not as recorded: {p}")
    print(f"portable: {len(files)} golden files made without the C library's mathematics, {powers} powers and each exact, {len(bad)} not as recorded")
    return 1 if bad else 0


def self_test():
    """Each line alone, in a module read as the oracle's are."""
    guard()
    refuse = ("math.exp(1.0)", "math.log(10.0)", "math.pow(2.0, 3.0)", "math.cosh(1.0)", "math.hypot(3.0, 4.0)", "math.cbrt(8.0)", "cmath.sqrt(-1.0)", "10.0 ** -3",
              "10 ** -3", "1.1 ** 2", "2.0 ** 0.5", "2.0 ** -1075", "(-8.0) ** (1.0 / 3.0)", "pow(1.1, 2)", "random.Random(1).gauss(0.0, 1.0)", "random.Random(1).lognormvariate(0.0, 1.0)",
              "random.Random(1).expovariate(1.0)", "[x ** 3 for x in (0.5, 0.1)]", "(lambda x: x ** x)(1.5)", "ctypes.CDLL('libm.so.6')", "ctypes.cdll.LoadLibrary('libm.so.6')",
              "operator.pow(10.0, -3)", "abs(3.3 + 4.1j)", "random.Random(1).paretovariate(1.3)", "0.5 ** 1e300",
              "sum([0.1] * 10)" if sys.version_info >= (3, 12) else "math.exp(1.0)")
    allow = ("math.sqrt(2.0)", "math.nextafter(1.0, 2.0)", "2.0 ** -52", "2.0 ** -1074", "10 ** 40", "10.0 ** 3", "Fraction(1, 3) ** 5", "Fraction(1, 3) ** -5", "1.5 ** 2", "pow(3, 4, 5)",
             "math.inf ** 2", "random.Random(1).uniform(1.0, 2.0)", "random.Random(1).choice((1, 2, 3))", "sum((0.5, 0.25))", "sum([[1], [2]], [])",
             "sum((1, 2, 3))", "math.fsum([0.1] * 10)", "operator.pow(2.0, -52)", "abs(-1.5)", "math.prod((0.1, 0.7))", "1.0 ** 1e300")
    names = {"math": math, "cmath": cmath, "random": random, "ctypes": ctypes, "operator": operator, "Fraction": Fraction}
    wrong = []
    for text, want in [(t, True) for t in refuse] + [(t, False) for t in allow] + [("x = 1.1; x **= 2", True)]:
        try:
            exec(compiled(text, "<self-test>"), dict(names))
            got = False
        except NotPortable:
            got = True
        if got != want:
            wrong.append(text)
    for text in wrong:
        print(f"  wrong: {text}")
    print(f"portable --self-test: {len(refuse) + len(allow) + 1 - len(wrong)} of {len(refuse) + len(allow) + 1} cases right")
    return 1 if wrong else 0


if __name__ == "__main__":
    if sys.argv[1:] not in (["--check"], ["--self-test"]):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        sys.exit(2)
    sys.exit(check() if sys.argv[1] == "--check" else self_test())
