# Architecture decision records

One file per significant choice, numbered in order. Statuses: Proposed, Accepted,
Superseded by NNNN, Rejected. Change a decision by adding a new ADR that supersedes the
old one; do not rewrite accepted ADRs.

| ADR | Title | Status |
|---|---|---|
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted |
| [0002](0002-repository-layout.md) | Repository layout and registries | Proposed |
| [0003](0003-python-tooling.md) | Python tooling, dependency management and Colab installs | Proposed |
| [0004](0004-configuration.md) | Configuration: pydantic-validated, composable YAML | Proposed |
| [0005](0005-run-identity-and-resumption.md) | Run identity, idempotency and resumption | Proposed |
| [0006](0006-storage-and-tracking.md) | Storage and experiment tracking | Proposed |
| [0007](0007-intervention-backend.md) | Intervention backend | Accepted: raw HF hooks (2026-10-09) |
| [0008](0008-judge-client.md) | Judge client and label cache | Proposed |
| [0009](0009-branch-protection.md) | Branch protection on a private, solo repo | Accepted (process rules: Free plan); amended by L-04 (merge rule) and L-05 (approval through a rebase) |
| [0010](0010-bio-package.md) | The bio package, its common trial format and its data rules | Proposed |
