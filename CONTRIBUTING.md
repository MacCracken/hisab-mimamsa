# Contributing to Hisab-Mimamsa

Hisab-Mimamsa was ported from Rust to Cyrius ([port plan](docs/development/hisab-mimamsa-port-plan.md)). The Rust crate 1.0.1 is frozen in
`rust-old/` as the functional spec: it is read as text, never edited, compiled or run.

## Getting Started

```bash
git clone https://github.com/MacCracken/hisab-mimamsa.git
cd hisab-mimamsa
cyrius deps                             # vendors the pinned stdlib and hisab into lib/
cyrius build src/main.cyr build/hisab-mimamsa
python3 -I -B scripts/oracle/gen.py --write .    # writes tests/golden/, which the parity suite replays; needs MPFR
cyrius test
```

You need the Cyrius toolchain at the version pinned in `cyrius.cyml`. The reference tooling also needs Python 3.11 or later (3.14 in CI; standard
library only) and MPFR (`libmpfr.so.6`); the three-target runs need `qemu-aarch64` and `wine`. No Rust.

## Development Process

### P(-1): Scaffold Hardening

Run before any new features to establish a solid baseline.

0. Read the roadmap, the port plan, CHANGELOG, and open issues — know what was intended before auditing what was built
1. Test + benchmark sweep of existing code
2. Cleanliness check (see below)
3. Get baseline benchmarks
4. Internal deep review — gaps, optimizations, security, logging/errors, docs
5. External research — domain completeness, missing capabilities, best practices, world-class accuracy
6. Cleanliness check — must be clean after review
7. Additional tests/benchmarks from findings
8. Post-review benchmarks — prove the wins
9. Repeat if heavy

### Work Loop

1. Work phase — during the port, one part at a time in the plan's milestone order (§7)
2. Cleanliness check
3. Test + benchmark additions: truth rows, golden rows, range edges, invariants, JSON round trips, the Rust tests ported,
   bench twins
4. Run benchmarks, recorded against the Rust record (`docs/benchmarks-rust-v-cyrius.md`)
5. Internal review — performance, memory, security, throughput, correctness, and the surface against 1.0.1's
6. Cleanliness check — must be clean after review
7. Deeper tests/benchmarks from review observations
8. Run benchmarks again — prove the wins
9. If the review was heavy, return to step 5
10. Documentation — update CHANGELOG, `state.md`, roadmap, docs
11. Version check — `VERSION`, `cyrius.cyml` (`${file:VERSION}`) and the zugot recipe all in sync
12. Return to step 1

### Cleanliness Check

`bash scripts/gates.sh` runs all of these, the oracle's checks and the ledgers, on three targets. It repairs nothing, and names what it skips. Every
part of the port ends with it whole. CI runs its four parts at once, `reference`, `suites`, `foreign` and `last`, and each can be run by its name.
The single steps, for use while working:

```bash
cyrius fmt --check <files>
cyrius lint <files>                     # exits 0 with warnings: read its output
cyrius vet src/main.cyr
cyrius doc --check <files>              # every public fn documented
cyrius build src/main.cyr build/hisab-mimamsa
python3 -I -B scripts/oracle/gen.py --write .    # the golden corpus and the generated files; then read `git diff`
cyrius distlib                          # the bundle, after any change in src/
cyrius test                             # must be warning-free, not just passing
cyrius test --bounds
cyrius bench
cyrius deps --locked
cyrius audit                            # never pipe it: you would read the last command's exit status
bash scripts/probes/run.sh              # the gated probes; scripts/oracle/README.md has the oracle's own checks
```

The suites run on three targets, one at a time: x86_64 ELF, x86_64 PE (`cyrius test --win`, under wine) and aarch64
(`cyrius test --aarch64`, under qemu). Wine can lose output and still exit 0, so read the summary lines.

### Task Sizing

- **Low/Medium effort** — batch freely, multiple items per work loop cycle.
- **Large effort** — small bites only. Break into sub-tasks, verify each before moving on. Never batch large items together.
- **If unsure** — treat it as large. Smaller bites are always safer than overcommitting.

### Refactoring

- Refactor when the code tells you to — duplication, unclear boundaries, performance bottlenecks.
- Never refactor speculatively. Wait for the third instance before extracting an abstraction.
- Refactoring is part of the work loop, not a separate phase.
- Every refactor must pass the same cleanliness + benchmark gates as new code.

## Key Principles

- **Accuracy is the reference** (ADRs 006 and 008). Rust says what to port; the truth decides the value.
- **Never skip benchmarks.** Numbers don't lie. A claim of a speedup carries its numbers.
- **Tests + benchmarks are the way.** The suites run every public function, and the gate's coverage step requires it.
- **Own the stack.** Complex arithmetic and RK4 are hisab's (ADR 011): what it lacks is filed there, not written here.
- **No magic.** Every operation is measurable, auditable, traceable.
- **No abort path in library code.** Every fallible operation returns a code.
- **Enums are append-only**, and pure functions are `#must_use`.
- **Keep the dependency list lean.** A stdlib leaf joins with its first caller.

## DO NOTs

- Do not add unnecessary dependencies.
- Do not edit `rust-old/` or `lib/`.
- Do not add Rust to the tooling.
- Do not skip benchmarks before claiming performance improvements.
- Do not define a physical constant outside `src/constants.cyr`, or hardcode a cosmological parameter outside its preset.
- Physics functions must document their formula, its source and their units in their doc comments.

## Code Style

- `cyrius fmt` decides the format.
- Every public function has a doc comment, with units.
- A refusal that 1.0.1 traced, or that a new check of an argument's domain makes (row A18), logs once, where the error is made, at `warn` (`error` for
  a Runge-Kutta run that hisab refuses); an input or a result that is not finite logs nothing (ADR 007 row 23). Spans are 1.0.1's: `trace` for a
  computation, `debug` for a function that gathers several; none on one-liners or inside loops (D16).
- Use clear, imperative-mood commit messages:
  ```
  add the Kerr horizon radii
  fix the unity parameter at high redshift
  ```

## Testing

- All public API changes must include tests, in `.tcyr` suites named by topic, never by sequence.
- A test that ports Rust tests names them in its comment: `# rust src/relativity/lorentz.rs: test_lorentz_factor_zero, …`.
- Bug fixes require a regression test.
- Tests must validate against known physical values or the reference, not arbitrary numbers.

## Pull Request Process

1. **Fork and branch** — create a feature branch from `main`.
2. **Keep commits focused** — one logical change per commit.
3. **Write tests** — new features require tests; bug fixes require a regression test.
4. **Run the cleanliness check locally** before pushing.
5. **Open a PR** against `main` with a clear description of the change.
6. **Address review feedback** — maintainers may request changes before merging.

## License

By contributing you agree that your contributions will be licensed under GPL-3.0-only.
