"""Surface parity (port plan §7): every public item of hisab-mimamsa 1.0.1 has its Cyrius name, or an ADR 007 row.

    python3 -I -B scripts/surface_parity.py .             # the gate: every landed milestone's items
    python3 -I -B scripts/surface_parity.py . --complete  # M7: a milestone that has not landed fails too
    python3 -I -B scripts/surface_parity.py --list        # every item and the name it gets
    python3 -I -B scripts/surface_parity.py --self-test

The spec is read from its recorded facts, so this runs without rust-old/. D8's names:

- `pub fn f`                              -> `fn mimamsa_f(`
- `impl T { pub fn m }`, `impl Default`   -> `fn mimamsa_<t>_m(`, `fn mimamsa_<t>_default(`
- `pub struct T`                          -> `struct MimamsaT `
- `pub enum T`                            -> `enum MimamsaT `, its members `MIMAMSA_<T>_<VARIANT>`, integers compared with `==`
- `MimamsaError`                          -> `MIMAMSA_ERR_<VARIANT>` codes, `struct MimamsaError` and its display (D12)
- `PartialEq` on a record                 -> `fn mimamsa_<t>_eq(` (D17)
- `Clone` on a record that owns memory    -> `fn mimamsa_<t>_clone(` (D14, D17)
- `Serialize` / `Deserialize`             -> `fn mimamsa_<t>_to_json(` / `fn mimamsa_<t>_from_json(` (D11)
- `pub const X`                           -> `MIMAMSA_X`
- an `#[instrument]` span                 -> `_mimamsa_span(SK_TRACE, "hisab_mimamsa::relativity::lorentz::beta");` (D16), with
                                             1.0.1's module path, and on the next line the `defer` that closes it
- its `ret`                               -> an event at the span's level, `SK_DEBUG, "hisab_mimamsa::…", "return=Ok(…`, on a
                                             success (ADR 007 row 23)
- a tracing event                         -> the same level, target and message: `SK_WARN, "hisab_mimamsa::error", "…"`; a message
                                             with a field in it, up to the field

RENAMED gives the names these rules do not, and NOT_CARRIED the items an ADR row drops; an entry that matches nothing is an error.
Milestones and the landed ones are scripts/oracle/milestones.py's. (brahmanda 2.0.0's script, for this library's surface.)
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "oracle"))

import milestones as MS  # noqa: E402
import rustsrc as R  # noqa: E402

RENAMED = {"fn logging.rs::init": "fn mimamsa_log_init(", "fn logging.rs::init_with_level": "fn mimamsa_log_init_with_level("}
NOT_CARRIED = {}
OWNERS = {"Vertex", "TreeDiagram"}                                              # the records with a Vec: the rest are copied


def snake(name):
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name).lower()


def items():
    """[(what, spec file, owner for the milestone, the Cyrius text wanted)] of the whole public surface."""
    out = []
    for f in R.FILES:
        types = {}
        for name, vis, derives, _, _ in R.structs(f):
            if vis == "pub":
                types[name] = derives
                out.append((f"struct {name}", f, name, f"struct Mimamsa{name} "))
        for name, vis, derives, _, variants in R.enums(f):
            if vis != "pub":
                continue
            types[name] = derives
            if name == "MimamsaError":
                out.append((f"enum {name}", f, name, "struct MimamsaError "))
                out += [(f"{name}::{v}", f, name, f"MIMAMSA_ERR_{snake(v).upper()} ") for v, *_ in variants]
                out.append((f"{name}'s Display", f, name, "fn mimamsa_error_display("))
                continue
            out.append((f"enum {name}", f, name, f"enum Mimamsa{name} "))
            out += [(f"{name}::{v}", f, name, f"MIMAMSA_{snake(name).upper()}_{snake(v).upper()} ") for v, *_ in variants]
        for name, derives in types.items():
            plain = {x.rpartition("::")[2] for x in derives}
            records = {x[0] for x in R.structs(f)}
            for d, suffix in (("PartialEq", "eq"), ("Clone", "clone"), ("Serialize", "to_json"), ("Deserialize", "from_json")):
                if d in plain and (d != "PartialEq" or name in records) and (d != "Clone" or name in OWNERS):
                    out.append((f"derive {d} for {name}", f, name, f"fn mimamsa_{snake(name)}_{suffix}("))
        for owner, trait, name, vis, *_ in R.fns(f):
            if trait:
                what = f"impl {trait} for {owner}"
                want = {"Default": f"fn mimamsa_{snake(owner)}_default("}.get(trait, "no rule")
                if owner in types:
                    out.append((what, f, owner, want))
            elif vis == "pub" and owner in types:
                out.append((f"{owner}::{name}", f, f"{owner}::{name}", f"fn mimamsa_{snake(owner)}_{name}("))
            elif vis == "pub" and not owner:
                out.append((f"fn {f}::{name}", f, name, f"fn mimamsa_{name}("))
        out += [(f"type {f}::{a[0]}", f, a[0], "no rule") for a in R.aliases(f) if a[1] == "pub"]
        out += [(f"const {f}::{c[1]}", f, c[1], f"MIMAMSA_{c[1]} ") for c in R.consts(f) if c[0] == "" and c[2] == "pub"]
        target = "hisab_mimamsa::" + f.removesuffix(".rs").removesuffix("/mod").replace("/", "::")
        out += [(f"span {f}::{fn}", f, fn, f'_mimamsa_span(SK_{level.upper()}, "{target}::{fn.rpartition("::")[2]}");')
                for fn, level, *_ in R.spans(f)]
        out += [(f"return of {f}::{fn}", f, fn, f'SK_{level.upper()}, "{target}", "return=Ok({fn.partition("::")[0]} {{')
                for fn, level, _, ret in R.spans(f) if ret]
        out += [(f"event {f}::{fn}: {msg}", f, fn, f'SK_{level.upper()}, "{target}", "{msg.split("{")[0]}' + ("" if "{" in msg else '"')) for fn, level, msg, *_ in R.events(f)]
    return [(what, f, owner, None if what in NOT_CARRIED else RENAMED.get(what, want)) for what, f, owner, want in out]


def check(src, landed, complete=False):
    """(problems, {milestone: [carried, all]}) against the Cyrius text `src`, for the landed milestones."""
    problems, tally, taken = [], {}, {}
    every = items()
    code = re.sub(r"(?m)^\s*#.*$", "", src)                  # an example in a comment is no span
    flat = re.sub(r"\s+", " ", code)

    def has(what, want):
        if not what.startswith(("event ", "span ", "return ")):
            return re.search(r"(?m)^\s*(?:public |pub )?(?:const )?" + re.escape(want.rstrip(" (")) + r"(?=[\s(<{=;])", src)
        taken[want] = taken.get(want, 0) + 1                # two spans of one name each need their own
        return flat.count(want) >= taken[want]
    for what, f, owner, want in every:
        ms = MS.of_item(f)
        t = tally.setdefault(ms, [0, 0])
        t[1] += 1
        if want is None:                                    # an ADR row
            t[0] += 1
        elif want == "no rule":
            problems.append(f"UNKNOWN: {what}: no naming rule covers it")
        elif has(what, want):
            t[0] += 1
        elif landed(ms):
            problems.append(f"MISSING: {what}: no `{want.strip()}` in src/")
        elif complete:
            problems.append(f"NOT LANDED ({ms}): {what}")
    # sakshi holds 16 open spans, so one that is never closed takes a place for good
    for m in re.finditer(r'_mimamsa_span\((SK_\w+), "([^"]*)"\);(.*\n\s*)(.*)', code):
        if m[4].strip() != f"defer {{ sakshi_span_exit_at({m[1]}); }}":
            problems.append(f"NOT CLOSED: the span {m[2]} has no `defer {{ sakshi_span_exit_at({m[1]}); }}` on the next line")
    whats = {w for w, *_ in every}
    problems += [f"STALE: {k} names no item of the spec" for k in (*RENAMED, *NOT_CARRIED) if k not in whats]
    names = [w for what, _, _, w in every if w and not what.startswith(("event ", "span ", "return "))]
    problems += [f"CLASH: two items want `{n.strip()}`" for n in sorted({n for n in names if names.count(n) > 1})]
    return problems, tally


def self_test():
    """The gate on made-up libraries: all of it, one name short, and nothing landed."""
    close = {f"_mimamsa_span({lv}": f"\n    defer {{ sakshi_span_exit_at({lv}); }}" for lv in ("SK_TRACE", "SK_DEBUG")}
    full = "\n".join(w + close[w.split(",")[0]] if w.startswith("_mimamsa_span(")
                     else f"{w} x" if not w.endswith("(") else f"{w})" for _, _, _, w in items() if w)
    assert check(full, lambda m: True, complete=True)[0] == [], check(full, lambda m: True)[0][:5]
    cases = 1
    for drop in ("fn mimamsa_comoving_distance(", "MIMAMSA_SPACETIME_METRIC_REISSNER_NORDSTROM ", "fn mimamsa_tree_diagram_from_json(",
                 "fn mimamsa_tree_diagram_clone(", "MIMAMSA_HBAR ", "MIMAMSA_ERR_NON_FINITE ", "fn mimamsa_log_init(",
                 "fn mimamsa_black_hole_properties_from_mass(", "fn mimamsa_cosmological_parameters_default(", "fn mimamsa_four_vector_eq(",
                 '_mimamsa_span(SK_DEBUG, "hisab_mimamsa::unified::fixed_point::at_redshift");',
                 'SK_WARN, "hisab_mimamsa::relativity::lensing", "invalid lensing geometry for ',
                 'SK_WARN, "hisab_mimamsa::quantum_field", "FourMomentum component magnitude too large"',
                 'SK_DEBUG, "hisab_mimamsa::relativity::black_hole", "return=Ok(BlackHoleProperties {'):
        assert drop in full, drop
        line = next(ln for ln in full.split("\n") if ln.startswith(drop))
        got = check(full.replace(line + "\n", "", 1), lambda m: True)[0]
        assert len(got) == 1 and got[0].startswith("MISSING"), (drop, got)
        cases += 1
    one = '_mimamsa_span(SK_TRACE, "hisab_mimamsa::relativity::lorentz::lorentz_factor");\n    '
    for wrong in (one + "return 0;", one + "defer { sakshi_span_exit_at(SK_DEBUG); }",
                  one + "# defer { sakshi_span_exit_at(SK_TRACE); }"):
        got = check(wrong + "\n", lambda m: False)[0]
        assert len(got) == 1 and got[0].startswith("NOT CLOSED"), (wrong, got)
        cases += 1
    assert check("", lambda m: False)[0] == []
    assert len(check("", lambda m: m == "M4")[0]) == sum(MS.of_item(f) == "M4" and w is not None for _, f, o, w in items())
    every = items()
    spans, events = (sum(w.startswith(k) for w, *_ in every) for k in ("span ", "event "))
    fns = sum(w.startswith("fn ") or re.match(r"\w+::[a-z]", w) is not None for w, *_ in every)
    consts = sum(w.startswith("const ") for w, *_ in every)
    assert (spans, events, fns, consts) == (71, 61, 108, 18), (spans, events, fns, consts)
    print(f"surface_parity --self-test: ok ({cases + 3} cases; {fns} functions and methods, {consts} constants, {spans} spans, {events} events)")
    return 0


def main(argv):
    if argv[1:] == ["--self-test"]:
        return self_test()
    if argv[1:] == ["--list"]:
        for what, f, owner, want in items():
            print(f"{MS.of_item(f)}  {what:60} {'— ' + NOT_CARRIED[what] if want is None else want.strip(' (')}")
        return 0
    if not argv[1:] or argv[1].startswith("-") or argv[2:] not in ([], ["--complete"]):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    src = "\n".join(p.read_text(encoding="utf-8") for p in sorted((Path(argv[1]) / "src").rglob("*.cyr")))
    problems, tally = check(src, lambda m: m in MS.LANDED, complete=argv[2:] == ["--complete"])
    for p in problems:
        print("  " + p)
    parts = ", ".join(f"{m} {tally[m][0]}/{tally[m][1]}" for m in sorted(tally))
    print(f"surface parity: {sum(t[0] for t in tally.values())} of {sum(t[1] for t in tally.values())} items carried ({parts}); "
          f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
