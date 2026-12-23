# Getting started with hisab-mimamsa

Hisab-Mimamsa is mid-port from Rust to Cyrius. The bundle, `dist/hisab-mimamsa.cyr`, holds the constants, the errors,
all of `relativity` and `cosmology`, and the momenta, propagators and vacuum of `quantum_field` so far. This guide covers building the tree and
adding a module to it.

## Build

```sh
cyrius deps                                      # resolve dependencies (vendors lib/, hisab included)
cyrius build src/main.cyr build/hisab-mimamsa    # compile
python3 -I -B scripts/oracle/gen.py --write .    # write the golden corpus that tests/parity.tcyr replays
cyrius test                                      # run tests/*.tcyr
cyrius distlib                                   # write the bundle
bash scripts/gates.sh                            # every check, on three targets
```

## Layout

- `src/main.cyr` — the scaffold binary; it links no library module.
- `src/<module>.cyr` — library modules, listed in dependency order in `cyrius.cyml` `[lib]`. No `src/` file includes another.
- `tests/` — suites (`.tcyr`), benchmarks (`.bcyr`) and fuzz harnesses (`.fcyr`).
- `rust-old/` — the frozen Rust 1.0.1 crate: the functional spec, read as text. It says what to port. It is not the oracle:
  correct values come from the two accuracy gates ([ADR 008](../adr/008-two-gates-truth-and-bits.md)).

## Adding a module

1. Write its truth from definitions and cited sources, and its Python model from the Rust text, before any Cyrius.
2. Run the truth gate on the model. A conflict changes the model's formula and gets a row in
   [ADR 007](../adr/007-port-divergences.md).
3. Write `src/<module>.cyr` from the model and append it to `[lib]`.
4. Port its Rust tests and benches. Add its functions to the table in `scripts/oracle/emit/physics.py`, with the edges of their
   branches, which gives the golden rows; and put its types' own codecs into `tests/json_types.cyr`.
5. Run the cleanliness check in [CONTRIBUTING.md](../../CONTRIBUTING.md), then update `state.md` and the CHANGELOG.
