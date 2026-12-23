"""The golden module `logging`: the level `init` and `init_with_level` take from the environment variable and from their default (D16,
ADR 007 row 20). Class A. Levels are Rust's numbers: 0 off, 1 error, 2 warn, 3 info, 4 debug, 5 trace."""
import itertools

import golden as G
from emit import logfilter as L

WORDS = ["trace", "debug", "info", "warn", "error", "off", "TRACE", "Debug", "iNFO", "0", "1", "2", "3", "4", "5", "05", "0000000000000000000005"]
REFUSED = ["6", "10", "15", "51", "hisab_mimamsa=12", "-1", "-0", "1.0", "99999999999999999999999", "+3", "+", " ", "\t", " debug", "debug ",
           "de bug", "debugg", "deb", "warning", "none", "all", "fatal", "Hisab_mimamsa", "hisab_mimams", "hisab_mimamsas",
           "hisab_mimamsa::relativity::metric", "hisab_mimamsa::relativity::metric=debug", "hisab_mimamsa::cosmology=off,hisab_mimamsa=debug",
           "hisab_mimamsas=debug", "other=debug", "debug,other=off", "hisab_mimamsa =debug", "hisab_mimamsa= debug", "hisab_mimamsa=debug ",
           "hisab_mimamsa==debug", "hisab_mimamsa=debug=info", "hisab_mimamsa=6", "hisab_mimamsa=+", "hisab_mimamsa=-1", "hisab_mimamsa=verbose",
           "=debug", "=", "hisab_mimamsa:debug", "hisab_mimamsa[span]=debug", "[span]=debug", "hisab_mimamsa{x}=debug", "debug;info", "debug info",
           "hisab_mimamsb", "hisab_mimamsb=debug", "hisab_mimamsaa", "hisab", "hisab=debug", "hisab-mimamsa=debug", "d\u00e9bug", "मीमांसा=debug",
           "debug,verbose", "verbose,debug", "\x00", "hisab_mimamsa=debug,hisab_mimamsa::unified=off"]
DEFAULTS = ["info", "debug", "trace", "warn", "off", "", ",", "verbose", "verbose,debug", "hisab_mimamsa=debug", "hisab_mimamsa=debug,trace",
            "info,hisab_mimamsa", "6", "INFO", "4", "hisab_mimamsa=9,warn", "hisab_mimamsa=debug,hisab_mimamsa=9", "warn,9",
            "9,warn,hisab_mimamsa=off,hisab_mimamsa=x"]


def emit():
    L.self_checks()
    m = G.Module("logging")
    items = WORDS + ["hisab_mimamsa", "hisab_mimamsa="] + ["hisab_mimamsa=" + w for w in WORDS] + ["hisab_mimamsa=+3", "hisab_mimamsa=+5"]
    few = ["", "debug", "error", "off", "hisab_mimamsa", "hisab_mimamsa=warn", "hisab_mimamsa=OFF", "hisab_mimamsa=+3"]
    values = ["", ",", ",,"] + items + [a + "," + b for a, b in itertools.product(few, few)] + [f"info,{a},{b}," for a, b in itertools.product(few, few)]
    for text in dict.fromkeys(values):
        if L.level(text) is None:
            raise ValueError(f"{text!r} should be read")
    for text in REFUSED:
        if L.level(text) is not None:
            raise ValueError(f"{text!r} should be refused")
    m.row("logging::init", "A", [G.NONE], [G.i(3)], "unset")
    for text in dict.fromkeys(values + REFUSED):
        lv = L.level(text)
        m.row("logging::init", "A", [G.s(text)], [G.i(3 if lv is None else lv)], "refused: the default" if lv is None else "")
    for default in dict.fromkeys(DEFAULTS + values + REFUSED):
        m.row("logging::init_with_level", "A", [G.s(default), G.NONE], [G.i(L.lenient(default))], "unset")
    for default, text in itertools.product(DEFAULTS, ["", "debug", "hisab_mimamsa=warn", "other=debug", "6"]):
        lv = L.level(text)
        m.row("logging::init_with_level", "A", [G.s(default), G.s(text)], [G.i(L.lenient(default) if lv is None else lv)], "refused" if lv is None else "")
    return m
