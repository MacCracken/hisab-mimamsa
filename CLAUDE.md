# Hisab-Mimamsa — Claude Code Instructions

> **Core rule**: this file is **preferences, process, and procedures** — durable rules that change rarely. Volatile state
> (current version, port progress, test counts, consumers) lives in
> [`docs/development/state.md`](docs/development/state.md). Do not inline state here.

## Project Identity

**Hisab-Mimamsa** (Arabic: حساب — calculation; Sanskrit: मीमांसा — critical inquiry) — Theoretical physics for AGNOS

- **Type**: Flat library (Cyrius), being ported from the Rust crate 1.0.1 as 2.0.0
- **License**: GPL-3.0-only
- **Language**: Cyrius. The toolchain is pinned in `cyrius.cyml` `[package].cyrius`
- **Version**: `VERSION` at the project root is the source of truth. Don't inline the number here
- **Functional spec**: hisab-mimamsa 1.0.1 (tag `1.0.1`), frozen at `rust-old/`. It says *what* to port. It is read as text: never
  compiled or run, never edited, never re-released. The maintainer deletes it after 2.0
- **Reference**: accuracy, by two gates (ADR 008). The truth is the exact mathematics in MPFR; the bits are the model's, with
  correctly rounded primitives. A golden value is never what any implementation printed
- **Precision**: f64 only
- **Plan of record**: [`docs/development/hisab-mimamsa-port-plan.md`](docs/development/hisab-mimamsa-port-plan.md), with the ADRs in
  [`docs/adr/`](docs/adr/)

## Consumers

bhava and bodh (the scale bridge's fields), soorat (the same, to draw), kiran/joshua (they call the science libraries and the bridge).
The current list and pins are in `state.md`. **Bridges to other libraries, and consumer work, wait** until the port, its audit and the
repairs are done (port plan §12).

**Depends on**: the Cyrius stdlib, and hisab for complex arithmetic and RK4 (ADR 011). Nothing else.

## Development Reference

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development process, the cleanliness check and coding standards, and
[`docs/architecture/`](docs/architecture/) for technical details.

## Key Design Decisions

- **Units** (ADR 002): SI for relativity, cosmology and the Casimir functions; natural units (GeV) for quantum fields. A parameter's name
  or its comment says which
- **Physical constants live in `src/constants.cyr`**, generated; cosmological parameters live in the parameter record
- **Complex arithmetic and RK4 are hisab's** (`cx_*_into`, `num_rk4_steps`). This library writes none of its own
- **Stepped rules keep 1.0.1's method and step count** (Simpson, the midpoint rule, RK4): n is the caller's (ADR 008)
- **`scale_bridge` takes plain numbers** and imports no sibling library (ADR 003)
- **Manifestation intensity is 1 − the entropy ratio** (ADR 004), and the unity parameter is that ratio

## Porting rules

- **Everything ports.** Every Rust module, feature, test, benchmark and example gets a Cyrius counterpart or an ADR 007 row. Nothing on
  the roadmap folds into 2.0.0 (D18)
- **Accuracy wins a conflict** (D7). Where 1.0.1 loses digits, returns a success that is not finite or is 0 for an ordinary number, or has
  a constant that is not its cited source's, the port does it right, and an ADR 007 row records both values. A documented
  simplification ports as it is
- **The truth and the model come first.** Both are written in Python *before* the Cyrius twin. The truth comes from definitions and
  cited sources, never from Rust's formula
- **Transcribe stepped code exactly**: same operation order, brackets, caps and step counts. An algebraically equal rewrite is not a
  transcription; a change of formula needs the truth gate's evidence
- **Never raise K**, and never raise it for one function, to make a row pass
- **Constants and tables are generated**, never typed by hand
- **One part at a time**, in the plan's milestone order (§7). Each verified part ends with a summary and a request to commit
  before the next part starts

## Cyrius rules

- **Enums are append-only** `MIMAMSA_*` integers, never renumbered, matched with an `_ =>` arm
- **`#must_use`** on all pure functions
- **No abort path in library code**: no `+?` / `-?` / `*?`, `assert_fatal`, `panic`, `unwrap` or `vec_push` in `src/`
- **Fallible functions** return a `MIMAMSA_ERR_*` code (`MIMAMSA_ERR_NONE` is 0), write results through out-pointers, and take
  `err: *MimamsaError`, which may be 0, for the message
- **A success is finite numbers** (ADR 001): no function returns an infinity or a NaN with `MIMAMSA_ERR_NONE`
- **Names** (D8): `mimamsa_*` functions, `Mimamsa*` structs, `_mimamsa_*` private helpers, `MIMAMSA_*` constants
- No `src/` file includes another; the order is `[lib] modules` in `cyrius.cyml`
- A stdlib leaf joins the manifest with its first caller
- **On a `*T`, `p + n` steps n records, not n bytes**, silently. Take a field's address from an untyped copy:
  `var a = p; a + offsetof(T, field)`

### f64 hygiene

- The **left** operand types the operator: write `2.0 * x`, never `2 * x`
- Bind every call result to a `: f64` local before using it in an operator or comparison
- Rust's `%` on f64 is `_mimamsa_rem`; a bare `%` is the integer remainder of the bits
- Wherever Rust writes `-x`, write unary minus on a typed f64, never `0.0 - x`: the two differ in a zero's sign
- Never test an f64 for truth (`if (x)`): it tests bits, so −0.0 is true
- No exponent form in literals; write them positionally
- Transcendentals go through `src/mathx.cyr`'s `_mimamsa_*` wrappers, never the builtins (ADR 009)
- Every f64 type diagnostic is a warning, not an error, and each one is a bug

## DO NOT

- **Do not commit or push** — the user handles all git operations (commit, push, tag); this includes `git add`, `git mv` and
  anything that stages
- **NEVER use `gh` CLI** — use `curl` to GitHub API only
- **Do not touch `rust-old/`** — it is frozen, read as text, and the maintainer's to delete
- **Do not add Rust to the tooling** — no cargo step, crate or binary in `scripts/` or the gates
- **Do not commit `tests/golden/`** (generated; its digests are committed), `build/`, or the published sources
- Do not modify `lib/` (vendored by `cyrius deps`), `src/crmath_ext.cyr` (generated by `scripts/vendor_crmath.py`), or hisab's code:
  file issues in its `docs/development/issues/`
- **Do not run two plain `cyrius` builds at once**: each writes `lib/` again. `--locked` ones only read it, and may run together
- Do not add unnecessary dependencies — keep it lean
- Do not skip benchmarks before claiming performance improvements
- **Do not update VERSION without explicit user permission**

## Documentation Structure

```
Root files (required):
  README.md          — status, modules, consumers, license
  CHANGELOG.md       — per-version changes (Added/Changed/Fixed/Removed)
  CLAUDE.md          — this file (Claude Code behavior constraints)
  CONTRIBUTING.md    — development process, principles, PR workflow
  SECURITY.md        — supported versions, reporting
  CODE_OF_CONDUCT.md — Contributor Covenant
  LICENSE            — GPL-3.0

docs/:
  development/hisab-mimamsa-port-plan.md — the port plan of record
  development/state.md                   — live state: each part's status and checks
  development/roadmap.md                 — the port's milestones, backlog, future
  development/port-parity.md             — the probes' records and the worst rows
  benchmarks-rust-v-cyrius.md            — the Rust record and the Cyrius twins
  architecture/overview.md               — module map, data flow, consumers
  adr/NNN-title.md                       — architectural decision records
  guides/                                — task-oriented how-tos
  examples/                              — runnable Cyrius examples, each with the output it must print (from the model)
rust-old/ — the Rust 1.0.1 crate: the functional spec, read as text
```

ADRs follow [`docs/adr/template.md`](docs/adr/template.md).

## CHANGELOG Format

Follow [Keep a Changelog](https://keepachangelog.com/): `Added`, `Changed`, `Fixed`, `Removed`, `Security`, `Performance`.

- Every PR/commit that changes behavior gets a CHANGELOG entry
- Performance claims MUST include benchmark numbers
- Breaking changes get a **Breaking** section with migration guide
- Group by module when multiple changes in one release
- Link to ADR if a change was driven by an architectural decision
