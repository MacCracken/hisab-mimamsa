"""M7's record: how far 2.0.0's values are from 1.0.1's, for its Planck parameters and with 1.0.1's own (docs/guides/migration-2.0.md).

    python3 -I -B scripts/probes/m7_moved.py             # every row
    python3 -I -B scripts/probes/m7_moved.py --check     # the guide's two tables are what this gives (scripts/gates.sh)

1.0.1's side is its formulas (model/v101.py, and the model where the port kept the formula), its constants and its preset, on
binary64 with libm's functions. 2.0.0's is the model, whose bits the library has. Each line has 1.0.1's value, 2.0.0's, the relative
change, and the change with 1.0.1's five parameters given to 2.0.0. No Rust is run. (brahmanda 2.0.1's script, for this library.)
"""
import re
import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "oracle"))
GUIDE = ROOT / "docs/guides/migration-2.0.md"

import constants as K  # noqa: E402

M_SUN, NEAR_END = 1.989e30, -0.999999
OLD_PLANCK = {"h0": 67.4, "omega_m": 0.315, "omega_r": 9.15e-5}        # 1.0.1's planck2018(), whose Ω_Λ closes the universe
# The guide's name of a row → this script's.
ROWS = {
    "`hawking_temperature`": "hawking_temperature, a solar mass", "`bekenstein_hawking_entropy`": "bekenstein_hawking_entropy, a solar mass",
    "`evaporation_time`": "evaporation_time, a solar mass", "`cosmological_horizon_entropy` at H₀": "cosmological_horizon_entropy, H0",
    "`casimir_force_per_area` at 1 µm": "casimir_force_per_area, 1 um", "`age_of_universe` from z = 1100": "age_of_universe, z = 1100",
    "`comoving_distance` to z = 1": "comoving_distance, z = 1", "`luminosity_distance` to z = 1100": "luminosity_distance, z = 1100",
    "`hubble_parameter` at z = 1100": "hubble_parameter, z = 1100", "`manifestation_intensity` today": "manifestation_intensity, z = 0",
    "`manifestation_intensity` at z = 10": "manifestation_intensity, z = 10", "`entropy_ratio` at z = 1100": "entropy_ratio, z = 1100",
    "`convergence_rate` today": "convergence_rate, z = 0", "`scale_coupling_qed` at 1 TeV": "scale_coupling_qed, 1 TeV",
    "`scale_coupling_qcd` at 1 TeV, 6 flavours": "scale_coupling_qcd, 1 TeV",
}
CONSTANTS = ("HBAR", "MPC_IN_KM", "H0", "HBAR_C_SQ_GEV2_FM2", "HBAR_C_SQ_GEV2_MB")


def side(which):
    """One side's values, in a process of its own: 1.0.1's sets the models' constants before they are read."""
    old = which == "1.0.1"
    if old:
        now, was = K.value, {n: v for (_, n), (v, _) in K.spec_values().items()}
        K.value = lambda name: was[name] if name in was else now(name)
    if which != "2.0.0":
        K.preset_value = lambda field: OLD_PLANCK[field]
    from model import bridge as MB, consts as C, cosmology as MC, num as N, quantum as MQ, relativity as MR, unified as MU, v101 as V
    N.use("libm" if old else "cr")
    p, h0 = MC.planck2018(), C.H0 if which == "2.0.0" else 67.4 / C.MPC_IN_KM

    def f(module, name):
        return getattr(V, name) if old and hasattr(V, name) else getattr(module, name)
    return {
        "schwarzschild_radius, a solar mass": f(MR, "schwarzschild_radius")(M_SUN),
        "hawking_temperature, a solar mass": f(MR, "hawking_temperature")(M_SUN),
        "bekenstein_hawking_entropy, a solar mass": f(MR, "bekenstein_hawking_entropy")(M_SUN),
        "evaporation_time, a solar mass": f(MR, "evaporation_time")(M_SUN),
        "cosmological_horizon_entropy, H0": f(MU, "cosmological_horizon_entropy")(h0),
        "casimir_force_per_area, 1 um": f(MQ, "casimir_force_per_area")(1e-6),
        "age_of_universe, z = 1100": f(MC, "age_of_universe")(p, 1100.0, 10000),
        "lookback_time, z = 1": f(MC, "lookback_time")(p, 1.0, 1000),
        "comoving_distance, z = 1": f(MC, "comoving_distance")(p, 1.0, 1000),
        "luminosity_distance, z = 1100": f(MC, "luminosity_distance")(p, 1100.0, 1000),
        "hubble_parameter, z = 0": f(MC, "hubble_parameter")(p, 0.0),
        "hubble_parameter, z = 1100": f(MC, "hubble_parameter")(p, 1100.0),
        "entropy_ratio, z = 1100": f(MU, "entropy_ratio")(p, 1100.0),
        "manifestation_intensity, z = 0": f(MU, "manifestation_intensity")(p, 0.0),
        "manifestation_intensity, z = 10": f(MU, "manifestation_intensity")(p, 10.0),
        "manifestation_intensity, near the end": f(MU, "manifestation_intensity")(p, NEAR_END),
        "convergence_rate, z = 0": f(MB, "bridge_at_redshift")(p, 0.0).convergence_rate,
        "convergence_rate, near the end": f(MB, "bridge_at_redshift")(p, NEAR_END).convergence_rate,
        "scale_coupling_qed, 1 TeV": f(MB, "scale_coupling_qed")(1000.0),
        "scale_coupling_qcd, 1 TeV": f(MB, "scale_coupling_qcd")(1000.0, 6),
        "total_cross_section_2to2_massless": f(MQ, "total_cross_section_2to2_massless")(1.0, 100.0)}


def told(x):
    """A relative change as the guide writes it: two digits, or 0 where the bits are the same."""
    text = re.sub(r"e([+-])0?(\d+)", lambda m: "e" + m[1].replace("+", "") + m[2], f"{x:+.1e}")
    return "0" if x == 0.0 else re.sub("^-", "−", text)


def check(was, now, same):
    """The guide's two tables against these: how many rows differ."""
    text = GUIDE.read_text(encoding="utf-8")
    table = {m[0]: m[1:] for m in re.findall(r"^\| (`.+?) \| ([+−]\S+|0) \| ([+−]\S+|0) \|$", text, re.M)}
    bad = [f"{name}: only in the {'guide' if name in table else 'script'}" for name in sorted(ROWS.keys() ^ table.keys())]
    for name in ROWS.keys() & table.keys():
        what = ROWS[name]
        made = tuple(told(x[what] / was[what] - 1.0) for x in (now, same))
        if made != table[name]:
            bad.append(f"{name}: the guide has {table[name]}, this gives {made}")
    consts = {n: (K.was(n), K.value(n)) for n in CONSTANTS}
    rows = {m[0]: (float(m[1]), float(m[2])) for m in re.findall(r"^\| `(\w+)`[^|]* \| ([\d.e-]+)[^|]* \| ([\d.e-]+)[^|]* \|$", text, re.M)}
    bad += [f"{n}: the guide has {rows.get(n)}, and the constants are {consts[n]}" for n in CONSTANTS if rows.get(n) != consts[n]]
    for b in bad:
        print(f"  {b}")
    print(f"m7_moved --check: {len(ROWS) + len(CONSTANTS)} rows of the guide's tables, {len(bad)} differ")
    return 1 if bad else 0


def main(argv):
    if argv[1:] not in ([], ["--check"]):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    with Pool(3, maxtasksperchild=1) as pool:
        was, now, same = pool.map(side, ("1.0.1", "2.0.0", "2.0.0 with 1.0.1's parameters"), chunksize=1)
    if argv[1:]:
        return check(was, now, same)
    print("1.0.1, 2.0.0, the change, and the change with 1.0.1's parameters")
    for what in was:
        change = [f"{x[what] / was[what] - 1.0:+.1e}" if was[what] else "from 0" for x in (now, same)]
        print(f"  {what:42s} {was[what]:<22.16g} {now[what]:<22.16g} {change[0]:9s} {change[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
