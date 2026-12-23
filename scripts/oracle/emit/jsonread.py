"""How 1.0.1 reads JSON: serde_json 1.0.157's `from_str` into the serde types, by their recorded Rust declarations (ADR 010).

Transcribed from serde_json's src/de.rs and src/read.rs, serde's impls for integers, `Vec` and arrays, and serde_derive 1.0.230's
visitors, the versions ADR 010 records. Values are jsontext.py's: `text(ty, read(ty, doc)[0])` is the document 1.0.1 would write back. The
one difference is meant (ADR 007 row 16): a float is the correctly rounded value of its text, where serde_json, built without
`float_roundtrip`, can be off in the last place. (brahmanda 2.1.0's emit/jsonread.py, with this library's bools, u8s and lists.)
"""
import math
import re

import mpfr_ref as M
from model import jsontext as J

DEPTH = 128             # the open containers the port's parser allows (bayan's limit)
ESCAPES = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}


class Refused(Exception):
    """serde_json returns an error."""


class Reader:
    """`mapped` collects what serde_json passes over, in a member it ignores, and the port refuses (ADR 007 row 18)."""

    def __init__(self, doc):
        self.s, self.i, self.depth, self.mapped = doc, 0, 0, set()

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def next(self):
        c = self.peek()
        self.i += 1
        return c

    def blank(self):
        """parse_whitespace: skips blanks and peeks."""
        while self.peek() and self.peek() in " \n\t\r":
            self.i += 1
        return self.peek()

    def expect(self, c):
        if self.next() != c:
            raise Refused(f"expected {c!r} at {self.i - 1}")

    def word(self, w):
        for c in w:
            self.expect(c)

    # ── scalars ─────────────────────────────────────────────────────────────────────────────────────────────────────

    def number(self):
        """(kind, value, text): parse_integer and what follows it; kind is U64, I64 or F64."""
        start = self.i
        if self.peek() == "-":
            self.i += 1
        m = re.compile(r"(?:0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?", re.ASCII).match(self.s, self.i)
        if not m or (m[0] == "0" and self.s[m.end():m.end() + 1].isascii() and self.s[m.end():m.end() + 1].isdigit()):
            raise Refused(f"invalid number at {start}")
        self.i = m.end()
        if self.peek() in (".", "e", "E") and not m[2]:
            raise Refused(f"invalid number at {start}")
        t = self.s[start:self.i]
        if not m[1] and not m[2]:
            n = int(t)
            if t[0] != "-" and n < 2 ** 64:
                return "U64", n, t
            if t[0] == "-" and -2 ** 63 <= n < 0:
                return "I64", n, t
        return "F64", None, t

    def f64(self):
        if self.blank() not in tuple("-0123456789"):
            raise Refused("not a number")
        kind, n, t = self.number()
        x = M.from_decimal(t)
        if math.isinf(x):
            raise Refused("number out of range")
        return x

    def hex4(self):
        h = self.s[self.i:self.i + 4]
        if not re.fullmatch(r"[0-9a-fA-F]{4}", h, re.ASCII):
            raise Refused("invalid escape")
        self.i += 4
        return int(h, 16)

    def string(self, read=True):
        """parse_str, or with `read` off ignore_str, which takes any four hex digits."""
        self.expect('"')
        out = []
        while True:
            c = self.next()
            if c == '"':
                return "".join(out)
            if c == "" or c < " ":
                raise Refused("end of text or a control character in a string")
            if c != "\\":
                out.append(c)
                continue
            c = self.next()
            if c != "u":
                if c not in ESCAPES:
                    raise Refused("invalid escape")
                out.append(ESCAPES[c])
                continue
            n = self.hex4()
            if 0xD800 <= n <= 0xDBFF and self.s[self.i:self.i + 2] == "\\u":
                back = self.i
                self.i += 2
                low = self.hex4()
                if 0xDC00 <= low <= 0xDFFF:
                    out.append(chr(0x10000 + (n - 0xD800 << 10) + low - 0xDC00))
                    continue
                self.i = back
            if 0xD800 <= n <= 0xDFFF:
                if read:
                    raise Refused("lone surrogate")
                self.mapped.add("a lone surrogate escape")
                continue
            out.append(chr(n))

    def ignore(self):
        """ignore_value: any JSON value, its strings unread and its nesting unlimited."""
        c = self.blank()
        if c == '"':
            self.string(read=False)
        elif c in ("n", "t", "f"):
            self.word({"n": "null", "t": "true", "f": "false"}[c])
        elif c and c in "-0123456789":
            self.number()
        elif c in ("[", "{"):
            self.open(c)
            first = True
            while self.more("]" if c == "[" else "}", first):
                first = False
                if c == "{":
                    if self.blank() != '"':
                        raise Refused("a key must be a string")
                    self.string(read=False)
                    self.colon()
                self.ignore()
            self.depth -= 1
        else:
            raise Refused("expected a value")

    # ── containers ──────────────────────────────────────────────────────────────────────────────────────────────────

    def open(self, c):
        self.expect(c)
        self.depth += 1
        if self.depth > DEPTH:
            self.mapped.add(f"nesting past {DEPTH} levels")

    def colon(self):
        self.blank()
        self.expect(":")

    def more(self, close, first):
        """Whether another element or key follows; consumes the comma, or the closing bracket."""
        c = self.blank()
        if c == close:
            self.i += 1
            return False
        if not first:
            self.expect(",")
            if self.blank() == close:
                raise Refused("trailing comma")
        return True

    def struct(self, ty):
        """serde_derive's visitor: an object by name, or an array by position."""
        fields = J.STRUCTS[ty]
        c = self.blank()
        if c not in ("{", "["):
            raise Refused("neither an object nor an array")
        self.open(c)
        got, first = {}, True
        while self.more("}" if c == "{" else "]", first):
            first = False
            if c == "[":
                if len(got) == len(fields):
                    raise Refused("too many elements")
                name, t = fields[len(got)]
                got[name] = self.read(t)
                continue
            if self.blank() != '"':
                raise Refused("a key must be a string")
            name = self.string()
            if name in got:
                raise Refused(f"duplicate field {name}")
            self.colon()
            t = dict(fields).get(name)
            if t is None:
                self.ignore()
            else:
                got[name] = self.read(t)
        self.depth -= 1
        for name, _ in fields:
            if name not in got:
                raise Refused(f"missing field {name}")
        return [got[name] for name, _ in fields]

    def array(self, of, n):
        """A `Vec<of>`, or with `n` an `[of; n]`, whose visitor stops at n: what follows is an error of the sequence's end."""
        if self.blank() != "[":
            raise Refused("not an array")
        self.open("[")
        got = []
        while self.more("]", not got):
            if len(got) == n:
                raise Refused("too many elements")
            got.append(self.read(of))
        self.depth -= 1
        if n is not None and len(got) != n:
            raise Refused("too few elements")
        return got

    def bool_(self):
        c = self.blank()
        if c not in ("t", "f"):
            raise Refused("not a bool")
        self.word("true" if c == "t" else "false")
        return c == "t"

    def u8(self):
        """serde's u8: an integer that fits. `-0` is a float to serde_json, and no float is an integer."""
        if self.blank() not in tuple("-0123456789"):
            raise Refused("not a number")
        kind, n, _ = self.number()
        if kind == "F64" or not 0 <= n <= 255:
            raise Refused("not a u8")
        return n

    def enum(self, ty):
        c = self.blank()
        if c == '"':
            name = self.string()
        elif c == "{":
            self.open("{")
            if self.blank() != '"':
                raise Refused("a key must be a string")
            name = self.string()
            self.colon()
            self.blank()
            self.word("null")
            self.blank()
            self.expect("}")
            self.depth -= 1
        else:
            raise Refused("not an enum")
        if name not in J.ENUMS[ty]:
            raise Refused("unknown variant")
        return name

    def read(self, ty):
        if ty == "f64":
            return self.f64()
        if ty == "bool":
            return self.bool_()
        if ty == "u8":
            return self.u8()
        if ty in J.STRUCTS:
            return self.struct(ty)
        if ty in J.ENUMS:
            return self.enum(ty)
        if J.items(ty):
            return self.array(*J.items(ty))
        raise ValueError(f"no reader for {ty}")


def read(ty, doc):
    """(value, what the port refuses in it): the bytes `doc` as a Rust `ty`. Raises Refused as serde_json returns an error."""
    try:
        r = Reader(doc.decode())
    except UnicodeDecodeError:
        raise Refused("not UTF-8: no &str") from None
    v = r.read(ty)
    if r.blank():
        raise Refused("trailing characters")
    return v, r.mapped


def self_checks():
    point = '{"t":1.0,"r":2.0,"theta":3.0,"phi":4.0}'
    p4 = '{"e":1.0,"px":0.0,"py":0.0,"pz":1.0}'
    for ty, doc, want in (("f64", b" -0 ", "-0.0"), ("f64", b"1E5", "100000.0"), ("CosmicPhase", b'{"MatterDominated":null}', '"MatterDominated"'),
                          ("GeodesicPoint", b"[1,2,3,4]", point), ("GeodesicPoint", b'{"phi":4,"theta":3,"x":[{}],"r":2,"t":1}', point),
                          ("ExternalLine", b'["Photon",[1,0,0,1],true]', f'{{"particle_type":"Photon","momentum":{p4},"incoming":true}}'),
                          ("Vertex", b'{"particles":[],"coupling":1}', '{"coupling":1.0,"particles":[]}'),
                          ("TreeDiagram", b'[[[2,["Scalar"]]],[],[]]', '{"vertices":[{"coupling":2.0,"particles":["Scalar"]}],"internal_lines":[],"external_lines":[]}')):
        v, _ = read(ty, doc)
        assert J.text(ty, v)[0] == want, (ty, doc, v)
    star = b'{"lifecycle_fraction":0,"luminosity_intensity":0,"thermal_temperament":0,"compositional_complexity":0,"evolutionary_urgency":0,"spectral_archetype":%s}'
    assert read("StellarField", star % b"255")[0][-1] == 255
    for ty, doc in (("f64", b"01"), ("f64", b"1."), ("f64", b"1e400"), ("f64", b"null"), ("CosmicPhase", b'{"MatterDominated":1}'),
                    ("CosmicPhase", b'"matterDominated"'), ("GeodesicPoint", b"{}"), ("GeodesicPoint", b"[1,2,3]"), ("GeodesicPoint", b"[1,2,3,4,5]"),
                    ("GeodesicPoint", b'[1,2,3,"4"]'), ("GeodesicPoint", b'{"t":1,"t":1,"r":2,"theta":3,"phi":4}'), ("f64", b"1 2"), ("f64", b""),
                    ("Vertex", b'[1,{}]'), ("Vertex", b'[1,["Scalar",]]'), ("ExternalLine", b'["Photon",[1,0,0,1],1]'),
                    *(("StellarField", star % x) for x in (b"256", b"-1", b"-0", b"1.0", b"1e0", b'"1"', b"true", b"18446744073709551616"))):
        try:
            got = read(ty, doc)
        except Refused:
            continue
        raise AssertionError((ty, doc, got))
