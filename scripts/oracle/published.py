"""The published sources of hisab-mimamsa's constants and of its published checks (probe P3; port plan §3.4 and §6).

    python3 -I -B scripts/oracle/published.py --fetch .    # download the missing files to scripts/oracle/downloads/
    python3 -I -B scripts/oracle/published.py --check .    # read them again and compare with published.txt
    python3 -I -B scripts/oracle/published.py --freeze .   # write published.txt
    python3 -I -B scripts/oracle/published.py --list       # the files: what each is, where from, its hash

Each file is pinned by sha256 and never committed: the numbers taken from it are, in published.txt, as the source prints
them. Tools call the readers and get the recorded numbers, so constants.py and the truth need neither the files nor the
network. A reader finds its numbers by the text around them and raises when that text is not there exactly once.

The files are data. They are read in memory: nothing is unpacked to disk, run, or imported.

The design and the readers of the files the two crates share are brahmanda's scripts/oracle/published.py.
"""
import ast
import concurrent.futures
import functools
import gzip
import hashlib
import http.client
import io
import re
import sys
import tarfile
import time
import urllib.parse
import urllib.request
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOWNLOADS = HERE / "downloads"
RECORD = HERE / "published.txt"

_ARXIV = "arXiv's non-exclusive licence: cited, not redistributed"
_PDG = "the Particle Data Group, CC BY 4.0"

SOURCES = {
    "codata2018.txt": (
        "8c47c05db62c4d314a5244db51a47b4831616e55a8d357ced373a8620ff43be1",
        "https://physics.nist.gov/cuu/Constants/ArchiveASCII/allascii_2018.txt",
        "CODATA 2018 recommended values, NIST's ASCII table; US government work, public domain"),
    "codata2022.txt": (
        "77fb90e66c40db3e6eb16630bc9c88e4c7c8beddbe5e71be406f2f26e3f67e67",
        "https://physics.nist.gov/cuu/Constants/Table/allascii.txt",
        "CODATA 2022 recommended values, NIST's ASCII table; US government work, public domain"),
    "pdg2020_constants.pdf": (
        "329213bf60cf5f35d0d18dd9dc6c9d9138717517ca5d9d73eeba4fd8a3863552",
        "https://pdg.lbl.gov/2020/reviews/rpp2020-rev-phys-constants.pdf",
        f"Review of Particle Physics 2020, table 1, Physical constants; {_PDG}"),
    "pdg2020_electroweak.pdf": (
        "8388bfda027b05871382e20edb970ae7bb22a215323d86b2f64d13b9df960b0e",
        "https://pdg.lbl.gov/2020/reviews/rpp2020-rev-standard-model.pdf",
        f"Review of Particle Physics 2020, chapter 10, Electroweak model: alpha at the Z mass; {_PDG}"),
    "pdg2020_qcd.pdf": (
        "27886d3959d20206f086344e2110d97915d52c5796ffd717c73a4b7f08802a39",
        "https://pdg.lbl.gov/2020/reviews/rpp2020-rev-qcd.pdf",
        f"Review of Particle Physics 2020, chapter 9, Quantum chromodynamics: the one-loop running; {_PDG}"),
    "pdg2026_constants.pdf": (
        "f54f2e23ca28f945158a01649e199653ef443773337c3fb99e1482baa9ac23c1",
        "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-phys-constants.pdf",
        f"Review of Particle Physics 2026, table 1, Physical constants: the newest edition, for comparison; {_PDG}"),
    "planck18.gz": (
        "868a49562c9550e510d7446739aa36f9ece5c72a9d5e2f7248eb4772dd11e18b",
        "https://arxiv.org/e-print/1807.06209v4",
        f"Planck 2018 results VI, Cosmological parameters (A&A 641, A6): LaTeX source; {_ARXIV}"),
    "fixsen09.gz": (
        "9f7c93dee1c464d6257e78cd4326181a32202c4a0d64a664b9a7d2a594f09b99",
        "https://arxiv.org/e-print/0911.1955v2",
        f"Fixsen 2009, The temperature of the CMB (ApJ 707, 916): LaTeX source; {_ARXIV}"),
    "iau2012_b2.pdf": (
        "3489ebb1e51f7c278d56c9e0f9cb49c142e036ac34e21defc87414507afec984",
        "https://syrte.obspm.fr/IAU_resolutions/Res_IAU2012_B2.pdf",
        "IAU 2012 Resolution B2, the astronomical unit; a public resolution"),
    "iau2015_b2.gz": (
        "e720e00280712ca7a8b8ea8154604cecda3d5e0ae8d66b51e33d8659bce14a52",
        "https://arxiv.org/e-print/1510.06262v2",
        f"IAU 2015 Resolution B2, whose note 4 defines the parsec: LaTeX source; {_ARXIV}"),
    "hogg99.gz": (
        "9a3aaa34ff59c5f47084e064e2ee76e2dffa62fe311164eedcdc4b72bcb32f4f",
        "https://arxiv.org/e-print/astro-ph/9905116v4",
        f"Hogg 1999, Distance measures in cosmology: LaTeX source; {_ARXIV}"),
    "will14.gz": (
        "2f2200c643c53b79c6b5eaab2633cb6e34b2475874b972a84641d899fb99aa62",
        "https://arxiv.org/e-print/1403.7377v1",
        f"Will 2014, The confrontation between general relativity and experiment (Living Rev. Rel. 17, 4): LaTeX source; {_ARXIV}"),
    "page04.gz": (
        "33f9778430cbefda518c4e1eb83d61a07e61c1606db81e5a9dd29d11f544dd66",
        "https://arxiv.org/e-print/hep-th/0409024v3",
        f"Page 2004, Hawking radiation and black hole thermodynamics (New J. Phys. 7, 203): LaTeX source; {_ARXIV}"),
    "bordag01.gz": (
        "b0436bc1a0c8d3b67851f1636e321585091587b9e93a4a10f136b9df2c790368",
        "https://arxiv.org/e-print/quant-ph/0106045v1",
        f"Bordag, Mohideen & Mostepanenko 2001, New developments in the Casimir effect (Phys. Rep. 353, 1): LaTeX source; {_ARXIV}"),
}

HEADER = ("# The numbers taken from the published sources of hisab-mimamsa's constants and of its published checks, as printed.\n"
          "# GENERATED by scripts/oracle/published.py --freeze. Do not edit. One line a reader: <reader>()<TAB><a Python literal>.\n")


# ── the files ───────────────────────────────────────────────────────────────────────────────────────────────────────

def digest(data):
    return hashlib.sha256(data).hexdigest()


def have(*names):
    return all((DOWNLOADS / n).is_file() for n in names)


def _download(names):
    """One host's missing files, one request at a time and three seconds apart (arXiv asks for that); a dropped
    connection is tried three times."""
    failed = []
    for n, name in enumerate(names):
        if n:
            time.sleep(3)
        url, why = SOURCES[name][1], ""
        for _ in range(3):
            try:
                data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "generic-client"}),
                                              timeout=180).read()
            except (OSError, http.client.HTTPException) as e:
                why = e
                continue
            (DOWNLOADS / name).write_bytes(data)
            break
        else:
            failed.append(f"{name}: {why}")
    return failed


def fetch():
    """Downloads what is missing, the hosts side by side, and checks every hash."""
    DOWNLOADS.mkdir(exist_ok=True)
    hosts = {}
    for name, (_, url, _) in SOURCES.items():
        if not (DOWNLOADS / name).exists():
            hosts.setdefault(urllib.parse.urlsplit(url).netloc, []).append(name)
    with concurrent.futures.ThreadPoolExecutor(max(1, len(hosts))) as pool:
        bad = [line for lines in pool.map(_download, hosts.values()) for line in lines]
    for name, (want, *_) in SOURCES.items():
        if have(name):
            got = digest((DOWNLOADS / name).read_bytes())
            if got != want:
                bad.append(f"{name}: sha256 {got}, pinned {want}")
    for line in bad:
        print("  " + line)
    print(f"published --fetch: {len(SOURCES)} files, {len(bad)} missing or not as pinned")
    return 1 if bad else 0


# ── reading the files ───────────────────────────────────────────────────────────────────────────────────────────────

def _bytes(name):
    data = (DOWNLOADS / name).read_bytes()
    if digest(data) != SOURCES[name][0]:
        raise ValueError(f"{name} is not the pinned file")
    return data


def text(name):
    return _bytes(name).decode("utf-8", "replace")


@functools.cache
def tex(name):
    """An arXiv source's LaTeX, comments removed: its .tex files in name order, or the one gzipped file it is."""
    data = _bytes(name)
    try:
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            parts = [tar.extractfile(m).read() for m in sorted(tar.getmembers(), key=lambda m: m.name)
                     if m.isfile() and m.name.endswith(".tex")]
    except tarfile.ReadError:
        parts = [gzip.decompress(data)]
    src = "\n".join(p.decode("latin-1") for p in parts)
    return re.sub(r"(?<!\\)%[^\n]*", "", src)


@functools.cache
def pdf_text(name):
    """The text of a TeX-made PDF's content streams, in order: enough for numbers, not for layout. A TeX minus is chr(0)."""
    data, out = _bytes(name), []
    for m in re.finditer(rb"stream\r?\n", data):
        try:
            s = zlib.decompress(data[m.end():data.find(b"endstream", m.end())])
        except zlib.error:
            continue
        got = ""
        for t in re.finditer(rb"\[((?:[^\[\]\\]|\\.)*)\]\s*TJ|\(((?:[^()\\]|\\.)*)\)\s*Tj|(T\*|Td|TD|Tm)", s):
            if t[3]:
                got += " "
            else:
                got += b"".join(re.findall(rb"\(((?:[^()\\]|\\.)*)\)", t[1]) if t[1] is not None else [t[2]]).decode("latin1")
        out.append(re.sub(r"\\([0-7]{3})", lambda k: chr(int(k[1], 8)), got))
    return "\n".join(out)


def pdf_line(name):
    """pdf_text without its spacing and the backslashes before brackets; a decimal point is "." or ":" as drawn. A Greek
    letter is its font's character, and TeX's alpha is chr(11), which `\\s` would take for a space."""
    return re.sub(r"[ \n\r\t]+|\\(?=[()])", "", pdf_text(name))


def one(pattern, where, flags=0):
    """The only match of a pattern: its group or groups. None or two different ones raise."""
    hits = list(dict.fromkeys(re.findall(pattern, where, flags)))
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} different matches of {pattern!r}: {hits[:3]}")
    return hits[0]


def _squeeze(s):
    """LaTeX without its spacing: whitespace, `\\,` `\\;` `\\!` `\\:` `\\ ` and `~` removed; a line break `\\\\` kept."""
    return re.sub(r"(\\\\)|\\[,;!: ]|~|\s+", lambda m: m[1] or "", s)


_TEX_NUM = r"([-+]?(?:\d+\.?\d*|\.\d+)(?:\\times10\^(?:\{[-+]?\d+\}|\d))?)"


def _number(s):
    """`2.50\\times10^4` as `2.50e4`, `7.46\\times10^{-2}` as `7.46e-2`; a plus sign dropped."""
    m = re.fullmatch(r"([-+]?[\d.]+)(?:\\times10\^\{?([-+]?\d+)\}?)?", s)
    return m[1].lstrip("+") + (f"e{m[2]}" if m[2] else "")


def grab(template, name):
    """The numbers at the template's `#`s, as printed: the template is the LaTeX as written, spaces aside."""
    pattern = "".join(_TEX_NUM if ch == "#" else re.escape(ch) for ch in _squeeze(template))
    hits = list(dict.fromkeys(re.findall(pattern, _squeeze(tex(name)))))
    if len(hits) != 1:
        raise ValueError(f"{name}: {len(hits)} different matches of {template!r}")
    found = hits[0] if isinstance(hits[0], tuple) else (hits[0],)
    return [_number(x) for x in found]


def says(template, name):
    """That the source has this LaTeX, spaces aside: a formula the truth is written from."""
    if _squeeze(template) not in _squeeze(tex(name)):
        raise ValueError(f"{name}: {template!r} is not there")
    return _squeeze(template)


_readers = {}


def reader(fn):
    """Registers a reader; calling it gives the recorded answer."""
    _readers[fn.__name__] = fn

    def answer():
        return ast.literal_eval(recorded()[fn.__name__])
    answer.live = fn
    answer.__doc__ = fn.__doc__
    return answer


# ── constants ───────────────────────────────────────────────────────────────────────────────────────────────────────

_CODATA = ("Newtonian constant of gravitation", "speed of light in vacuum", "Boltzmann constant", "Planck constant",
           "reduced Planck constant", "elementary charge", "electron volt", "fine-structure constant",
           "electron mass energy equivalent in MeV", "muon mass energy equivalent in MeV",
           "reduced Planck constant times c in MeV fm")


def _codata(name):
    rows = {ln[:60].strip(): ln[60:85].replace(" ", "") for ln in text(name).splitlines()}
    return {k: rows[k] for k in _CODATA}


@reader
def codata2018():
    """{quantity: value}: the edition 1.0.1 names for all but α and mₑ. ħ is printed cut, with an ellipsis."""
    return _codata("codata2018.txt")


@reader
def codata2022():
    """{quantity: value}: the edition 1.0.1 names for α and mₑ."""
    return _codata("codata2022.txt")


def _pdg(name):
    t = pdf_line(name)
    return {"alpha_s": one(r"strongcouplingconstant.s\(mZ\)(0\.\d+)\(", t), "M_Z": one(r"Z0bosonmassmZ(\d+\.\d+)\(", t),
            "hbar_c_sq": one(r"conversionconstant\(~c\)2(0\.\d+):::GeV2mbarn", t),
            "inverse_alpha_mw": one(r"AtQ2.m2Wthevalueis.1/(\d+)\.", t)}


@reader
def pdg2020():
    """α_s(M_Z), M_Z in GeV, (ħc)² in GeV² mbarn (cut), and the table's note on 1/α near the W mass."""
    return _pdg("pdg2020_constants.pdf")


@reader
def pdg2026():
    """The same of the newest edition."""
    return _pdg("pdg2026_constants.pdf")


@reader
def pdg2020_alpha():
    """1/α̂⁽⁵⁾(M_Z), MS-bar with five quark flavours, and its uncertainty (chapter 10, below Eq. 10.8)."""
    v, dv = one(r"b.\(5\)\(MZ\).1=(\d+:\d+).(0:\d+)\.", pdf_line("pdg2020_electroweak.pdf"))
    return {"inverse": v.replace(":", "."), "uncertainty": dv.replace(":", ".")}


@reader
def pdg2020_running():
    """μ² dα_s/dμ² = −b₀α_s² with b₀ = (11 C_A − 4 n_f T_R)/(12π) = (33 − 2n_f)/(12π) (Eq. 9.3): the numbers."""
    g = one(r"b0=\((\d+)CA.(\d+)nfTR\)=\((\d+).\)=\((\d+).(\d+)nf\)=\((\d+).\)", pdf_line("pdg2020_qcd.pdf"))
    return dict(zip(("C_A term", "n_f T_R term", "over pi", "SU(3)", "n_f", "over pi again"), g))


@reader
def iau2012_b2():
    """The astronomical unit in metres, exact."""
    return re.sub(r"\D", "", one(r"equal to\s+([\d\s]+?)\s+m exactly", pdf_text("iau2012_b2.pdf")))


@reader
def iau2015_b2():
    """The parsec in au, as the resolution's note defines it (numerator and the divisor's name), and in metres as printed."""
    num, = grab(r"The parsec is defined as exactly (#/$\pi$) au", "iau2015_b2.gz")
    digits, power = grab(r"the parsec corresponds to #...$\times$10$^{#}$m.", "iau2015_b2.gz")
    return {"au": [num, "pi"], "metres": f"{digits}...e{power}"}


@reader
def fixsen09():
    """T₀ of the CMB in K."""
    return one(r"\\def\\tf\s*\{([\d.]+)\}", tex("fixsen09.gz"))


@reader
def planck18():
    """The abstract's values (H₀ in km/s/Mpc), the T₀ and N_eff the paper takes; and from Table 2's column of the same data
    (TT,TE,EE+lowE+lensing) the redshift of matter-radiation equality and the age in Gyr."""
    t = tex("planck18.gz")
    t = t[t.index("\\abstract{"):]
    t = t[:t.index("\\keywords")]
    vals = {k: grab(tpl, "planck18.gz")[0] for k, tpl in (
        ("omega_c_h2", r"dark matter density $\Omc h^2 = #\pm"), ("omega_b_h2", r"baryon density $\Omb h^2 = #\pm"),
        ("H0", r"Hubble constant $H_0 = (#\pm"), ("omega_m", r"matter density parameter $\Omm = #\pm"))}
    if any(_squeeze(f"{v}\\pm") not in _squeeze(t) for v in vals.values()):
        raise ValueError("planck18: a value read is not the abstract's")
    vals["T0"], = grab(r"\footnote{We take $T_0 = #{\rm K}$", "planck18.gz")
    vals["N_eff"], = grab(r"in agreement with the Standard Model prediction $\nnu = #$", "planck18.gz")
    table = tex("planck18.gz")
    table = table[table.index(r"\Omega_{\mathrm{b}} h^2&0.02212\pm"):]
    table = table[:table.index(r"k_{\mathrm{eq}}\,[")]
    for key, row in (("z_eq", r"z_{\mathrm{eq}}&"), ("age_gyr", r"Age}\,[\mathrm{Gyr}]&")):
        cells = table[table.index(row) + len(row):].split(r"\cr")[0].split("&")
        if len(cells) != 6:
            raise ValueError(f"planck18: {key} has {len(cells)} columns")
        vals[key], vals[key + "_uncertainty"] = cells[4].split(r"\pm ")
    return vals


# ── formulas and published checks ───────────────────────────────────────────────────────────────────────────────────

@reader
def hogg99():
    """E(z), the transverse comoving distance by curvature, the lookback time, and Mattig's closed form for Λ = 0."""
    return {
        "E": says(r"E(z)\equiv\sqrt{\Omega_{\rm M}\,(1+z)^3+\Omega_k\,(1+z)^2+\Omega_{\Lambda}}", "hogg99.gz"),
        "open": says(r"D_{\rm H}\,\frac{1}{\sqrt{\Omega_k}}\,\sinh\left[\sqrt{\Omega_k}\,D_{\rm C}/D_{\rm H}\right]", "hogg99.gz"),
        "closed": says(r"D_{\rm H}\,\frac{1}{\sqrt{|\Omega_k|}}\,\sin\left[\sqrt{|\Omega_k|}\,D_{\rm C}/D_{\rm H}\right]",
                       "hogg99.gz"),
        "lookback": says(r"t_{\rm L} = t_{\rm H}\,\int_0^z \frac{dz'}{(1+z')\,E(z')}", "hogg99.gz"),
        "mattig": says(r"D_{\rm M}=D_{\rm H}\,\frac{2\,[2-\Omega_{\rm M}\,(1-z)- (2-\Omega_{\rm M})\,\sqrt{1+\Omega_{\rm M}\,z}]}"
                       r"{\Omega_{\rm M}^2\,(1+z)}", "hogg99.gz")}


@reader
def will14():
    """Light at the Sun's limb is deflected by 1.7505″, and a radar echo past the Sun is delayed by 240 − 20 ln(d²/r) µs, d in
    solar radii and r in au (γ = 1)."""
    limb = one(r"\\delta\\theta\\approx\\frac\{1\}\{2\}\(1\+\\gamma\)(\d)\.''(\d+),", _squeeze(tex("will14.gz")))
    a, b = grab(r"\left [ # - # \ln \left ( \frac{d^2}{r} \right ) \right ]", "will14.gz")
    return {"limb_arcsec": ".".join(limb), "echo_us": [a, b]}


@reader
def page04():
    """The Schwarzschild black hole's temperature 1/(8πM) and T = κ/2π, in Planck units."""
    n, = grab(r"$T_{\mathrm{bh}} \ll 1/(#\pi M)$, the latter being the Schwarzschild value", "page04.gz")
    k, = grab(r"T_{\mathrm{bh}} = \kappa/(#\pi)$, the Hawking temperature", "page04.gz")
    return {"temperature": n, "kappa": k}


@reader
def bordag01():
    """The Casimir force −π²ħc/(240 a⁴) and energy −π²ħc/(720 a³) of two ideal plates, per area."""
    f, = grab(r"F(a)=-{\pa \Ern(a)\over \pa a}=-{\pi^{2}\over #}{\hbar c\over a^{4}}S", "bordag01.gz")
    e, = grab(r"-{c\hbar\pi^{2}\over #a^{3}}S", "bordag01.gz")
    return {"force": f, "energy": e}


# ── the record ──────────────────────────────────────────────────────────────────────────────────────────────────────

def live():
    out = {}
    for name, fn in sorted(_readers.items()):
        value = fn()
        line = repr(value)
        if ast.literal_eval(line) != value or "\t" in line or "\n" in line:
            raise TypeError(f"{name}: not a one-line literal")
        out[name] = line
    return out


@functools.cache
def recorded():
    lines = RECORD.read_text(encoding="utf-8").splitlines() if RECORD.exists() else []
    return {ln.split("()\t", 1)[0]: ln.split("()\t", 1)[1] for ln in lines if ln and not ln.startswith("#")}


def main(argv):
    if argv[1:] == ["--list"]:
        for name, (sha, url, what) in SOURCES.items():
            print(f"{name}\n    {what}\n    {url}\n    {sha}")
        return 0
    if len(argv) != 3 or argv[1] not in ("--fetch", "--check", "--freeze"):
        print(__doc__.split("\n\n")[1], file=sys.stderr)
        return 2
    if argv[1] == "--fetch":
        return fetch()
    rec = recorded()
    if not have(*SOURCES):
        same = rec.keys() == _readers.keys()
        print(f"published {argv[1]}: the files are not here (--fetch gets them); the record holds {len(rec)} of {len(_readers)} readers")
        return 0 if argv[1] == "--check" and same else 1
    got = live()
    bad = sorted(k for k in got.keys() | rec.keys() if got.get(k) != rec.get(k))
    if argv[1] == "--freeze":
        RECORD.write_text(HEADER + "".join(f"{k}()\t{v}\n" for k, v in got.items()), encoding="utf-8")
        print(f"published --freeze: {len(got)} readers recorded, {len(bad)} new or changed")
        return 0
    for k in bad:
        print(f"  {k} differs from the record")
    print(f"published --check: {len(got)} readers over {len(SOURCES)} pinned files, {len(bad)} differ from the record")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
