"""serde_json's text of 1.0.1's 23 serde types, from their recorded Rust declarations (ADR 010).

A value is built from Python data by Rust type text: an f64 as a float, a bool, a u8 as an int, a unit enum as a str, a struct as a
list of its fields in order, a `Vec<T>` or `[f64;N]` as a list. `text` gives the document and its tape: one letter a leaf in
document order, which says how the port's codec must print it back (f: f64, b: bool, u: u8, s: string, n: null, which is how
serde_json writes a NaN or an infinity). (brahmanda 2.0.0's model/jsontext.py, for this library's types.)
"""
import re

import golden as G
import rustsrc as R


def _serde(derives):
    return any(d.split("::")[-1] in ("Serialize", "Deserialize") for d in derives)


STRUCTS = {s[0]: [(f[0], f[2]) for f in s[4]] for f in R.FILES for s in R.structs(f) if _serde(s[2])}
ENUMS = {e[0]: [v[0] for v in e[4]] for f in R.FILES for e in R.enums(f) if _serde(e[2])}
TYPES = [*STRUCTS, *ENUMS]


def items(ty):
    """(the element's type, how many or None) of a `Vec<T>` or a `[T;N]`, else None."""
    m = re.fullmatch(r"Vec<(\w+)>|\[(\w+);(\d+)\]", ty)
    return m and ((m[1], None) if m[1] else (m[2], int(m[3])))


def text(ty, v):
    """(document, tape) of value `v` of Rust type `ty`."""
    if ty == "f64":
        t = G.serde_text(v)
        return t, "n" if t == "null" else "f"
    if ty == "bool":
        return "true" if v else "false", "b"
    if ty == "u8":
        return str(v), "u"
    if ty in STRUCTS:
        parts = [(name, text(t, x)) for (name, t), x in zip(STRUCTS[ty], v, strict=True)]
        return "{" + ",".join(f'"{n}":{d}' for n, (d, _) in parts) + "}", "".join(t for _, (_, t) in parts)
    if ty in ENUMS:
        if v not in ENUMS[ty]:
            raise ValueError(f"{ty} has no variant {v}")
        return f'"{v}"', "s"
    if items(ty):
        of, n = items(ty)
        if n is not None and len(v) != n:
            raise ValueError(f"{ty} of {len(v)}")
        parts = [text(of, x) for x in v]
        return "[" + ",".join(d for d, _ in parts) + "]", "".join(t for _, t in parts)
    raise ValueError(f"no serde form for {ty}")


def sample(ty, rng, f64):
    """A value of type `ty`: floats from `f64()`, the rest from `rng`."""
    if ty == "f64":
        return f64()
    if ty == "bool":
        return rng.random() < 0.5
    if ty == "u8":
        return rng.choice((0, 1, 9, 10, 99, 100, 255, rng.randrange(256)))
    if ty in STRUCTS:
        return [sample(t, rng, f64) for _, t in STRUCTS[ty]]
    if ty in ENUMS:
        return rng.choice(ENUMS[ty])
    of, n = items(ty)
    return [sample(of, rng, f64) for _ in range(rng.choice((0, 1, 2, 5)) if n is None else n)]
