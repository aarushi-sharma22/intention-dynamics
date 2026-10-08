# ADR-0009: Branch protection on a private repo

- Status: Proposed (pending the GitHub plan check, D-01)
- Date: 2026-10-08

## Context
Brief §1a asks for `main` to require pull requests, passing CI and one approving review.
Verified 2026-10-08: GitHub offers protected branches and rulesets for private repos only
on paid plans (Pro, Team, Enterprise). GitHub Education gives verified students
"Free GitHub Pro while you are a student".

## Decision
- **On Pro or above:** apply protection with `scripts/setup_branch_protection.sh`. It
  requires a PR, the CI checks (`lint`, `secrets`, `typecheck`, `unit (3.11)`,
  `unit (3.13)`, `smoke`) and one approving review. It dismisses stale reviews, requires
  linear history, blocks force-pushes and deletion, and applies to admins.
- **On Free:** the script changes nothing, and the same rules are enforced by process:
  - Never push to `main`. The local pre-commit hook `no-commit-to-branch` blocks commits
    on `main`.
  - Merge only through a PR with green CI and one approval from someone other than the
    author.
  - Record any exception in `docs/decisions.md`.

## Consequences
- **PRs need a second person to approve.** Claude Code opens PRs from the owner's account,
  and GitHub does not let authors approve their own PRs. So one of the collaborators must
  approve each PR.
- **Free plan: process only.** The local hook can be bypassed with `--no-verify`, so on
  Free the rules depend on discipline. Upgrading to Pro through GitHub Education removes
  this risk.
