"""P6 (port plan §6, M0): what the library will cost in Cyrius: a floor for each of 1.0.1's 20 benches, before any module exists.

    python3 -I -B scripts/probes/p6_cost.py            # count, time the primitives, predict (run it alone on the host)
    python3 -I -B scripts/probes/p6_cost.py --counts   # the counts alone

The model counts every transcendental a bench's call makes, in the port's form of each function (the repairs of P4 included). A
power of a constant is a constant and is not counted; nor are √ and ÷, which are instructions. Each primitive is then timed in
Cyrius on x86_64 ELF over 1,024 arguments of the size this library passes: ganita's functions and `src/crmath_ext.cyr`'s sinh. The
figure is the least of 7 processes on one pinned core, each the least of 51 rounds that alternate the primitives, less the loop's
own floor. The prediction is counts × cost: arithmetic, calls and branches come on top, so a twin cannot beat it without fewer
calls. The run prints the host's load before and after, and says so when the host was not quiet. (brahmanda 2.0.0's script,
re-pointed.)
"""
import array
import os
import random
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "oracle"))

import mpfr_ref as M  # noqa: E402
from model import bridge as MB, consts as K, cosmology as MC, num, quantum as MQ, relativity as MR, unified as MU  # noqa: E402

WORK = ROOT / "build" / "p6"
QUIET = 1.5                                 # the 1-minute load average above which the timings are an order and not figures
# primitive → (the Cyrius call, how its arguments are drawn)
PRIMS = {
    "exp": ("ganita_f64_exp_cr(x)", lambda r: r.uniform(0.0, 7.0)),
    "ln": ("ganita_f64_ln_cr(x)", lambda r: r.uniform(1e-3, 1e3)),
    "ln_1p": ("ganita_f64_log1p_cr(x)", lambda r: r.uniform(-0.1, 10.0)),
    "log10": ("ganita_f64_log10_cr(x)", lambda r: r.uniform(0.01, 1e6)),
    "sin": ("ganita_f64_sin_cr(x)", lambda r: r.uniform(-30.0, 30.0)),
    "cos": ("ganita_f64_cos_cr(x)", lambda r: r.uniform(-30.0, 30.0)),
    "sinh": ("_mimamsa_cr_sinh(x)", lambda r: r.uniform(0.0, 3.0))}


def benches():
    """[(criterion name, the call)] with benches/benchmarks.rs's inputs."""
    p, sun, c = MC.planck2018(), 1.989e30, K.C
    curved = p._replace(omega_k=0.05, omega_lambda=p.omega_lambda - 0.05)
    area = 4.0 * num.PI * MR.schwarzschild_radius(sun) ** 2
    return [
        ("lorentz_factor", lambda: MR.lorentz_factor(0.866 * c)),
        ("schwarzschild_radius", lambda: MR.schwarzschild_radius(sun)),
        ("hawking_temperature", lambda: MR.hawking_temperature(sun)),
        ("light_deflection_weak_field", lambda: MR.light_deflection_weak_field(sun, 6.957e8)),
        ("kinetic_energy", lambda: MR.kinetic_energy(1.0, 0.5 * c)),
        ("four_vector_boost_x", lambda: MR.boost_x(MR.FourVector(3.0 * c, 2.0 * c, 0.0, 0.0), 0.5 * c)),
        ("age_of_universe_z1100_n100", lambda: MC.age_of_universe(p, 1100.0, 100)),
        ("comoving_distance_z1_n100", lambda: MC.comoving_distance(p, 1.0, 100)),
        ("luminosity_distance_curved_z1_n100", lambda: MC.luminosity_distance(curved, 1.0, 100)),
        ("scalar_propagator", lambda: MQ.scalar_propagator(MQ.FourMomentum(100.0, 50.0, 30.0, 10.0), 0.511e-3, 1e-10)),
        ("casimir_force_per_area", lambda: MQ.casimir_force_per_area(1e-6)),
        ("running_coupling_qed_analytic", lambda: MQ.running_coupling_qed_analytic(K.ALPHA, K.M_Z_GEV, 1000.0)),
        ("running_coupling_qcd_analytic", lambda: MQ.running_coupling_qcd_analytic(K.ALPHA_S_MZ, K.M_Z_GEV, 1000.0, 6)),
        ("running_coupling_qcd_rk4_n100", lambda: MQ.running_coupling_qcd(K.ALPHA_S_MZ, K.M_Z_GEV, 1000.0, 5, 100)),
        ("scalar_propagator_position_space_n4096", lambda: MQ.scalar_propagator_position_space(1.0, 1.0, 4096, 50.0)),
        ("zero_point_energy_sum_n1e6", lambda: MQ.zero_point_energy_sum(1e-6, 1_000_000)),
        ("holographic_bound", lambda: MU.holographic_bound(area)),
        ("entropy_ratio", lambda: MU.entropy_ratio(p, 0.0)),
        ("manifestation_intensity", lambda: MU.manifestation_intensity(p, 0.0)),
        ("BridgeOutput::at_redshift", lambda: MB.bridge_at_redshift(p, 0.0))]


def rust_record():
    """{bench: 1.0.1's ns}, from the benchmarks document."""
    out = {}
    for line in (ROOT / "docs" / "benchmarks-rust-v-cyrius.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.split("|")]
        if len(c) > 3 and c[1].startswith("`"):
            out[c[1].strip("`")] = float(c[2].replace(",", ""))
    return out


def count_one(k):
    """{primitive: calls} of the k-th bench, in a process of its own."""
    name, call = benches()[k]
    num.use("count")
    plain, powers = num._impl["powi"], []

    def counted(x, n):
        powers.extend([n] if x != K.C and n > 2 else [])
        return plain(x, n)
    num._impl["powi"] = counted
    num.COUNTS.clear()
    call()
    if powers:
        raise SystemExit(f"p6_cost: {name} takes x^{powers[0]}, which has no timing")
    return name, {k: v for k, v in num.COUNTS.items() if v and k not in ("powi", "sqrt")}


def counts():
    """[(bench, {primitive: calls})], the benches side by side."""
    n = len(benches())
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as pool:
        return list(pool.map(count_one, range(n)))


DRIVER = """# GENERATED by scripts/probes/p6_cost.py; the script rewrites it on every run.
# job.bin: for each form, 1,024 pairs of f64 (x, y). Prints each form's least round in picoseconds a call.
include "lib/chrono.cyr"
include "lib/ganita.cyr"
include "src/crmath_ext.cyr"

const N = 1024;
const REPS = 4;
const ROUNDS = 51;
const FORMS = @FORMS@;

# One round of one form: (nanoseconds, the results' xor, so no call is dropped).
fn round_of(form, p): (i64, i64) {
    var seen = 0;
    var rep = 0;
    var r: f64 = 0.0;
    var t0 = clock_now_ns();
    while (rep < REPS) {
        var i = 0;
        while (i < N) {
            var x: f64 = load64(p + i * 16);
            var y: f64 = load64(p + i * 16 + 8);
            if (form == 0) { r = floor_fn(x, y); }
@CASES@
            seen = seen ^ load64(&r);
            i = i + 1;
        }
        rep = rep + 1;
    }
    var t1 = clock_now_ns();
    return (t1 - t0, seen);
}

# The loop's own cost: a call that returns its argument.
fn floor_fn(x: f64, y: f64): f64 { return x; }

fn main(): i64 {
    alloc_init();
    var size = 0;
    var job = file_read_whole("job.bin", &size);
    if (job <= 0 || size != FORMS * N * 16) { return 2; }
    var best: i64[FORMS];
    var form = 0;
    var round = 0;
    var mix = 0;
    while (round < ROUNDS) {
        form = 0;
        while (form < FORMS) {
            var ns, seen = round_of(form, job + form * N * 16);
            if (round == 0 || ns < best[form]) { best[form] = ns; }
            mix = mix ^ seen;
            form = form + 1;
        }
        round = round + 1;
    }
    form = 0;
    while (form < FORMS) {
        print_num(best[form] * 1000 / (N * REPS));
        println("");
        form = form + 1;
    }
    if (mix == 1) { println("mix"); }
    return 0;
}

var p6_status = main();
sys_exit_group(p6_status);
"""


def timed():
    """{primitive: ns a call}, less the floor; the spread of the processes' minima; the floor."""
    WORK.mkdir(parents=True, exist_ok=True)
    rng, rows, cases = random.Random(606), [[(1.0, 1.0)] * 1024], []
    for k, (name, (call, draw)) in enumerate(PRIMS.items(), 1):
        cases.append(f"            if (form == {k}) {{ r = {call}; }}")
        rows.append([(draw(rng), draw(rng)) for _ in range(1024)])
    driver = DRIVER.replace("@FORMS@", str(len(rows))).replace("@CASES@", "\n".join(cases))
    (WORK / "p6.cyr").write_text(driver, encoding="utf-8")
    (WORK / "job.bin").write_bytes(array.array("Q", (M.bits(v) for form in rows for a in form for v in a)).tobytes())
    b = subprocess.run(["cyrius", "build", "--locked", "build/p6/p6.cyr", "build/p6/p6"], cwd=ROOT, capture_output=True, text=True)
    if b.returncode or "warning" in (b.stdout + b.stderr).lower():
        raise SystemExit(b.stdout + b.stderr + "p6_cost: the driver did not build cleanly")
    runs = []
    for _ in range(7):
        r = subprocess.run(["taskset", "-c", "10", str(WORK / "p6")], cwd=WORK, capture_output=True, text=True, check=True)
        runs.append([int(x) / 1000 for x in r.stdout.split()])
    low, high = [min(c) for c in zip(*runs)], [max(c) for c in zip(*runs)]
    names = list(PRIMS)
    cost = {p: max(low[k + 1] - low[0], 0.0) for k, p in enumerate(names)}
    return cost, {p: high[k + 1] / low[k + 1] - 1 for k, p in enumerate(names)}, low[0]


def main(argv):
    rust = rust_record()
    if {n for n, _ in benches()} != set(rust):
        raise SystemExit(f"p6_cost: the benches are not the record's: {({n for n, _ in benches()} ^ set(rust))}")
    table = counts()
    if not {p for _, n in table for p in n} <= set(PRIMS):
        raise SystemExit(f"p6_cost: a primitive with no timing: {({p for _, n in table for p in n} - set(PRIMS))}")
    if argv[1:] == ["--counts"]:
        for name, n in table:
            print(f"  {name:46} " + "  ".join(f"{p} {c}" for p, c in sorted(n.items())))
        return 0
    before = os.getloadavg()[0]
    cost, wobble, floor = timed()
    after = os.getloadavg()[0]
    print(f"load average before and after: {before:.1f}, {after:.1f}"
          + ("" if max(before, after) <= QUIET else f"  (the host was not quiet, above {QUIET}: the figures below are an order)"))
    print(f"ns a call, less the {floor:.1f} ns floor (spread of 7 processes' minima):")
    print("  " + ", ".join(f"{p} {cost[p]:.0f} ({wobble[p]:.0%})" for p in PRIMS))
    print("\n| Bench | Rust 1.0.1, ns | Calls | floor in Cyrius, ns | floor / Rust |\n|---|---:|---|---:|---:|")
    for name, n in table:
        t = sum(c * cost[p] for p, c in n.items())
        calls = ", ".join(f"{c:,} {p}" for p, c in sorted(n.items(), key=lambda x: -x[1] * cost[x[0]])) or "none"
        print(f"| `{name}` | {rust[name]:,.1f} | {calls} | {t:,.0f} | {t / rust[name]:.1f}× |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
