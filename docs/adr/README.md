# Architecture Decision Records

Decisions about hisab-mimamsa: what we chose, the context, and the consequences we accept.

- **Filename**: `NNN-kebab-case-title.md`, zero-padded to three digits. Never renumber.
- **One decision per ADR.** A later decision gets a new ADR, and the old one's status becomes `Superseded by NNN`.
- Accepted records are amended, never rewritten. Start from [`template.md`](template.md).

| ADR | Title | Status |
|---|---|---|
| [001](001-input-output-validation.md) | Input and output validation on all public functions | Accepted |
| [002](002-natural-units-in-qft.md) | Natural units (GeV) in the quantum field module | Accepted |
| [003](003-dependency-free-bridges.md) | Dependency-free bridge functions | Accepted |
| [004](004-manifestation-intensity-model.md) | Manifestation intensity as an entropy ratio | Accepted |
| [005](005-feature-gated-modules.md) | Feature-gated physics modules | Accepted for the Rust crate; superseded by 006 for 2.0.0 |
| [006](006-cyrius-port-rust-spec-accuracy-reference.md) | Port to Cyrius as 2.0.0: Rust 1.0.1 is the functional spec, accuracy is the reference | Accepted |
| [007](007-port-divergences.md) | The divergence register from Rust 1.0.1 | Accepted (rows appended as the port finds them) |
| [008](008-two-gates-truth-and-bits.md) | Two gates: the truth and the bits | Accepted (P4 confirmed K = 16) |
| [009](009-correct-rounding-and-rust-float-semantics.md) | Correct rounding, and Rust's float semantics | Accepted (P2 verified) |
| [010](010-json-byte-compatible-with-1x.md) | JSON byte-compatible with 1.x | Accepted (P5 verified) |
| [011](011-hisab-and-the-complex-record.md) | hisab for complex arithmetic and RK4, behind a typed complex record | Accepted (P2 verified) |

001 to 005 were written for the Rust crate and moved here from `docs/architecture/adr/`. The plan of record is the
[port plan](../development/hisab-mimamsa-port-plan.md). Why a decision was made lives here; what is non-obvious about the code lives in
[`../architecture/`](../architecture/); how to do something lives in [`../guides/`](../guides/).
