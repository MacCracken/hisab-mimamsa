"""Which milestone carries each item of the spec (port plan §4.1, §7), and which have landed.

`LANDED` is the one list a milestone's last part edits: surface_parity.py then requires the milestone's whole surface, and
rust_test_ledger.py its tests and benches. A test in `tests/` lands with the last of the modules whose names its body mentions.
(brahmanda 2.0.0's script, for this library's files.)
"""
import rustsrc as R

LANDED = ["M1", "M2", "M3", "M4", "M5"]                    # "M7" carries the doc tests and the examples

ORDER = ["M1", "M2", "M3", "M4", "M5", "M6", "M7"]
FILES = {f: "M1" if "/" not in f else "M2" if f.startswith("relativity/") else "M3" if f.startswith("cosmology/")
         else "M4" if f.startswith("quantum_field/") else "M6" if f.endswith("scale_bridge.rs") else "M5" for f in R.FILES}


def of_item(file):
    return FILES[file]


def _named():
    """{a library name: the milestones of the files that define it}."""
    out = {}
    for f in R.FILES:
        for name in ([x[2] for x in R.fns(f)] + [x[0] for x in R.structs(f)] + [x[0] for x in R.enums(f)]):
            out.setdefault(name, set()).add(FILES[f])
    return out


NAMED, USED = _named(), R.test_names_used()


def of_test(file, test):
    """(milestone, due) of a Rust test: its own file's, or a later one whose names it uses; M7 for a doc test."""
    if test.startswith("doc "):
        return "M7", "M7" in LANDED
    own = FILES.get(file.removeprefix("src/"), "M1")
    used = [NAMED[n] for n in USED.get(file, {}).get(test, ()) if n in NAMED]
    if any("M6" in ms and len(ms) > 1 for ms in used):                        # `at_redshift`: the type beside it says whose
        used = [ms for ms in used if len(ms) == 1]
    ms = max([own, *(min(m) for m in used)], key=ORDER.index)
    return ms, ms in LANDED


def of_bench(name):
    """(milestone, due) of a criterion bench: its name begins with its function's."""
    base = name.rpartition("::")[0] or max((n for n in NAMED if name.startswith(n) or name == f"four_vector_{n}"), key=len)
    ms = min(NAMED[base])
    return ms, ms in LANDED
