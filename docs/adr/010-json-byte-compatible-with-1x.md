# 010 — JSON byte-compatible with 1.x

**Status**: Accepted (D11). P5 verified the forms (2026-12-22).
**Date**: 2026-12-22

## Context

1.0.1 derives serde on 23 types, 15 structs and 8 enums, with no serde attribute on any of them. Stored documents may exist in 1.x's form.
Cyrius's `#derive(Serialize)` writes such records, but its reader gives 0 for a missing key, a value of another type and a name that is no
variant (language guide, 6.7.24), where serde refuses the document.

## Decision

Hand-written codecs on bayan's value tree, byte-compatible with 1.x's serde_json output in both directions:

- the eight unit enums as their variant names;
- the 15 structs with their field names, in the order they are declared, and no validation on read beyond the types, as in 1.x: a
  `CosmologicalParameters` with a negative `h0` reads, and the functions that take it refuse it;
- `TreeDiagram`'s nested lists (`vertices`, each with its `particles`; `internal_lines`; `external_lines`), into owned arrays;
- `PlanetaryField`'s fixed arrays of 4, 3 and 12 numbers. Another length is refused;
- the `u8` fields (`dominant_element`, `dominant_modality`, `spectral_archetype`, `web_environment`) from 0 to 255. Another number is refused;
- floats as their shortest round-trip text (`bayan_f64_to_json_serde`); a non-finite float writes `null`, which no number field takes.

`MimamsaError` and `Complex` have no JSON in 1.0.1 and get none.

**The versions that define 1.x's bytes**, from `rust-old/Cargo.lock`, recorded here so that they outlive it:

| Crate | Version | sha256 in the lockfile |
|---|---|---|
| serde | 1.0.230 | `8437a8b4601ee770ce0c773480d21c760ee62f8fd64acfa662c4ab70a984f7a9` |
| serde_json | 1.0.157 | `debc07d7854b58dfc9e9b75c1ed833dbc8fa7e5a1458fc0c7e33d217567eb9cc` |
| zmij (serde_json's float formatter) | 1.0.23 | `29666d0abbfad1e3dc4dcf6144730dd3a3ab225bbbdac83319345b1b44ccfc1b` |

serde_json is a dev-dependency of 1.0.1, so a consumer's own version wrote its documents. These are the ones 1.0.1 was tested with.

**P5's result** (`scripts/probes/p5_json.py`, 2026-12-22): 925 documents of the 23 types and 40,026 floats, parsed by bayan and written back leaf
by leaf as their declared types, are the same bytes on x86_64 ELF, aarch64 and PE. The nested and empty lists, the fixed arrays, the booleans
and the whole `u8` range are among them. The model's float text equals serde_json's on 15,046 recorded values. 160 damaged documents were all
refused: cut short, a leaf of another type, a leaf missing. None of the 23 types recomputes anything on reading, so a 1.x document that the
port reads and writes keeps its bytes. What P5 leaves to the codecs themselves is a missing or repeated key, a name that is no variant, an
array of another length and a `u8` of 256 (M2 to M6).

**M1 part 2's result** (2026-12-22): the parts that every codec is made of (`src/json.cyr`) are written, and what P5 left is tested on them
before the first type lands. `tests/json_types.cyr` writes out a codec of each of the 23 types from those parts; each type's own codec takes its
place with its module. 5,435 golden rows hold them: documents written, damaged, with a key missing or repeated, an array of another length, a
name that is no variant, and every kind of value in every field. What serde_json 1.0.157 and serde 1.0.230 do with each is transcribed in
`scripts/oracle/emit/jsonread.py`. Where the port refuses what they read is [ADR 007](007-port-divergences.md) row 18.

## Consequences

- **Positive** — 1.x documents read unchanged, and write back the same bytes.
- **Negative** — 23 codecs to write and test by hand; each needs a byte round-trip test and a fuzzed reader.
- **Neutral** — a document holds 1.x's computed values, and reading it does not recompute them. A `FixedPointState` stored by 1.x keeps 1.x's
  `unity_param`.

## Alternatives considered

- **`#derive` JSON.** Rejected for its reader: a `FourVector` without its `ct` would read as one with 0, with success.
