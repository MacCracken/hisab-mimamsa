"""More rows than the gate has, for an audit: the golden corpus drawn with other seeds, and every numeric function on extreme and random
arguments, the port against the model bit for bit.

    python3 -I -B scripts/oracle/sweep.py . --fresh 2 --hostile 6       # so many corpora of each; --salt moves them all; --workers 4

A fresh corpus is gen.py's with other draws. A hostile one takes each function's own samples and edges and makes one to all of their f64s a
special, the neighbour of one, random bits, or up to 2^600 times as large or as small, and their integers the ends of the machine types; a step
count stays small, since both sides take every step. The rows are built under build/sweep/ and replayed by tests/parity.tcyr on x86_64, so a
refusal is held to its text, to the cells it must leave, and to the blocks it must give back. The model's answers are held to "a success is
finite numbers" besides. A row whose formula raises in Python, where IEEE 754 has an infinity or a NaN, has nothing to be held to: it is left out
and counted, with an example. `truth_check.py --salt` does for the truth gate what this does for the bits. (brahmanda 2.0.1's sweep.py.)
"""
import argparse
import math
import random
import re
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import gen  # noqa: E402
import golden as G  # noqa: E402
from emit import error  # noqa: E402
from emit import physics as P  # noqa: E402
from model import num as N  # noqa: E402

SPECIAL = [0.0, -0.0, math.inf, -math.inf, math.nan, 5e-324, -5e-324, 2.2250738585072014e-308, 1.7976931348623157e308, -1.7976931348623157e308, 1.0, -1.0,
           math.nextafter(1.0, 0), math.nextafter(1.0, 2), math.nextafter(-1.0, 0), 1e-300, 1e300, 1e155, 1e-155, 1e16, -1e16, 1e-9, 0.1, 0.5, 4.0, -3.0, 1e4]
WHOLE = [0, 1, -1, 2, 3, 5, 12, 255, 256, 2 ** 31, 2 ** 32 - 1, 2 ** 32, -2 ** 63, 2 ** 63 - 1]
STEPPED = {**{f: 6 for f in                                        # the place of the step count among the cells
               ("age_of_universe", "comoving_distance", "transverse_comoving_distance", "luminosity_distance", "angular_diameter_distance",
                             "lookback_time")}, "scalar_propagator_position_space": 2, "running_coupling_qed": 3, "running_coupling_qcd": 4}
STEPS = [-2 ** 63, -1, 0, 1, 2, 3, 7, 16, 17, 40]
MANY, SOME = 400, 120                                           # a function's rows in a hostile corpus: of a closed form, and of a stepped rule
FINITE = {"f": lambda c: (int(c[2:], 16) >> 52) & 2047 != 2047, "i": lambda c: True}


def last(fn):
    return fn.rust.split("::", 1 if fn.rust.startswith(P.QF) else 2)[-1]


def evil(r, x, kind, steps):
    if kind == "i":
        return r.choice(STEPS if steps else [x, *WHOLE])
    c = r.random()
    if c < 0.45:
        return r.choice(SPECIAL)
    if c < 0.65:
        return struct.unpack("<d", struct.pack("<Q", r.getrandbits(64)))[0]
    if c < 0.85:
        return x * 2.0 ** r.randrange(-600, 600) if math.isfinite(x) else x
    return math.nextafter(x, r.choice((-math.inf, math.inf))) if r.random() < 0.5 else -x


def hostile(salt):
    """({path: text} of the hostile modules, {(function, what is odd): [how many, an example]})."""
    mods, odd = {}, {}
    for fn in P.FNS:
        if not fn.ins:
            continue
        m, r = mods.setdefault(fn.module, G.Module(fn.module)), random.Random(f"{salt}:{fn.rust}")
        kinds = "".join("f" * P.RECORDS[k][0] if k in P.RECORDS else k for k in fn.ins)
        place = STEPPED.get(last(fn))
        edges = P.EDGES[last(fn)]
        for _ in range(MANY if place is None else SOME):
            flat = list(r.choice(edges) if r.random() < 0.3 else P.sample(fn, r))
            for k in r.sample(range(len(flat)), min(len(flat), r.choice((1, 1, 1, 1, 2, 2, 3, len(flat))))):
                flat[k] = evil(r, flat[k], kinds[k], k == place)
            if place is not None:
                flat[place] = min(flat[place], 200)
            ins = [P.token(k, x) for k, x in zip(kinds, flat, strict=True)]
            try:
                got = [P.token(k, x) for k, x in zip(fn.outs.lstrip("!>"), P.call(fn, flat), strict=True)]
            except N.MimamsaError as e:
                if fn.outs[0] != "!":
                    note(odd, fn, "REFUSED by a function that cannot", flat)
                    continue
                m.row(fn.rust, fn.cls, ins, error.refusal(e))
                continue
            except (ArithmeticError, ValueError) as e:
                note(odd, fn, f"left out: {type(e).__name__}: {e}", flat)
                continue
            if fn.outs[0] == "!" and not all(FINITE[c[0]](c) for c in got):
                note(odd, fn, "NOT FINITE, with success", flat)
            m.row(fn.rust, fn.cls, ins, got)
    files = {f"tests/golden/{n}.tsv": m.render() for n, m in mods.items()}
    return {**files, "tests/golden/modules.txt": "".join(f"{n}\n" for n in mods)}, odd


def note(odd, fn, what, flat):
    odd.setdefault((fn.rust, what), [0, flat])[0] += 1


def fresh(salt):
    base = random.Random

    class Salted(base):
        def __init__(self, seed=None):
            super().__init__(f"{salt}:{seed}")
    random.Random = Salted
    try:
        return gen.corpus(), {}
    finally:
        random.Random = base


def replayed(program, here):
    """(what it says of its rows, whether every one was right, its output): one replay of the corpus in `here`."""
    try:
        r = subprocess.run([str(program)], cwd=here, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600)     # FAIL is on stderr
    except subprocess.TimeoutExpired:
        return "the port did not come back within ten minutes", False, ""
    said = re.search(r"parity summary: (\d+) rows, (\d+) ok, 0 failing", r.stdout)
    fails = [x for x in r.stdout.split("\n") if "FAIL" in x and "modules.txt lists" not in x]            # a hostile corpus has fewer modules
    good = bool(said) and said[1] == said[2] != "0" and not fails and r.returncode in (0, 1)              # 1 where the only FAIL is that one
    return said[0] if said and good else f"exit {r.returncode}, {r.stdout[-600:]}", good, r.stdout


def one(job):
    root, kind, salt = job
    N.use("cr")
    files, odd = (hostile if kind == "hostile" else fresh)(salt)
    here = root / "build" / "sweep" / f"{kind}-{salt}"
    shutil.rmtree(here, ignore_errors=True)
    for p, t in files.items():
        (here / p).parent.mkdir(parents=True, exist_ok=True)
        (here / p).write_text(t, encoding="utf-8")
    said, good, log = replayed(root / "build/sweep/parity", here)
    (here / "log").write_text(log, encoding="utf-8")
    return kind, salt, said, odd, good


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("root")
    p.add_argument("--fresh", type=int, default=2)
    p.add_argument("--hostile", type=int, default=6)
    p.add_argument("--salt", default="sweep")
    p.add_argument("--workers", type=int, default=4)
    a = p.parse_args(argv[1:])
    root = Path(a.root).resolve()
    (root / "build" / "sweep").mkdir(parents=True, exist_ok=True)
    (root / "build/sweep/parity.cyr").write_text('include "lib/assert.cyr"\ninclude "tests/parity.tcyr"\n', encoding="utf-8")
    made = subprocess.run(["cyrius", "build", "--locked", "build/sweep/parity.cyr", "build/sweep/parity"], cwd=root, capture_output=True, text=True)
    if made.returncode:
        print(made.stdout + made.stderr)
        return 2
    jobs = [(root, "fresh", f"{a.salt}{k}") for k in range(a.fresh)] + [(root, "hostile", f"{a.salt}{k}") for k in range(a.hostile)]
    bad, out = 0, {}
    with ProcessPoolExecutor(a.workers, mp_context=get_context("fork")) as pool:
        for kind, salt, said, odd, good in pool.map(one, jobs):
            print(f"{kind} {salt}: {said}", flush=True)
            bad += not good
            for k, (n, ex) in odd.items():
                out[k] = [out.get(k, [0])[0] + n, ex]
    for (name, what), (n, ex) in sorted(out.items()):
        print(f"  {name}: {n} rows {what}, as at {ex}")
    print(f"sweep: {len(jobs)} corpora, {bad} with a difference (the rows and logs are in build/sweep/)")
    return 1 if bad or any(w.startswith(("NOT", "REFUSED")) for _, w in out) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
