# ADR-0009: Branch protection on a private, solo repo

- Status: Accepted (process rules; see Outcome)
- Date: 2026-10-08

## Context

Brief §1a asks that `main` require pull requests, passing CI and one approving review.
Two facts change how that can be met.

**GitHub plan limits (verified 2026-10-08).** Protected branches and rulesets are
available for private repos only on paid plans (Pro, Team, Enterprise). GitHub Education
gives verified students "Free GitHub Pro while you are a student". The account's plan
cannot be read with the current token scopes, so the script tries to apply protection and
interprets the reply.

**Solo pilot (decision L-01).** Pilot A is run solo. GitHub never lets the author of a
pull request approve it. Claude Code opens pull requests from the owner's account, so a
rule requiring one approving review would block every merge.

## Decision

**Protection settings.** `scripts/setup_branch_protection.sh` asks for the following.
Approvals default to 0; set `REQUIRED_REVIEWS=1` once a second reviewer exists.

- a pull request
- the CI checks `lint`, `secrets`, `typecheck`, `unit (3.11)`, `unit (3.13)` and `smoke`,
  on an up-to-date branch
- resolved conversations
- linear history
- no force-push and no deletion
- `enforce_admins`

**Human review by process.** Claude Code never merges its own pull requests. Aarushi
reads the diff and merges. Claude stops after opening a pull request at every stop point
in brief §8.

**If the plan has no protection.** The script changes nothing. The same rules then apply
by process only:

- Never push to `main`. The local pre-commit hook `no-commit-to-branch` blocks commits on
  `main`.
- Merge only through a pull request with green CI.

## Consequences

- **Solo approval is by process, not by GitHub.** There is no second approval. The
  owner's review before merging is the control, and the pull-request template's checklist
  makes it explicit.
- **Free-plan bypass.** On a free plan, the local hook can be bypassed with `--no-verify`.
  The rules then depend on discipline. GitHub Pro (free through GitHub Education) removes
  this gap.

## Outcome

On 2026-10-08, `scripts/setup_branch_protection.sh aarushi-sharma22/intention-dynamics`
made no change. GitHub's reply to `GET repos/aarushi-sharma22/intention-dynamics/branches/main/protection`:

> "Upgrade to GitHub Pro or make this repository public to enable this feature." (HTTP 403)

The repo stays private, so the **process rules above apply**. If the account moves to Pro
(free for verified students through GitHub Education), re-run the script; it is
idempotent.

## Amendment (2026-10-08, decision L-04)

L-04 amends L-01's "Claude never merges" rule. The sections above are kept as originally
accepted; where they conflict with this amendment, the amendment wins.

**Claude Code may merge a pull request once both conditions hold:**

1. All CI checks pass on the PR's head commit.
2. Aarushi has approved **that specific PR** in chat. An approval of one PR does not carry
   over to another.

**Before merging, Claude posts a review comment on the PR** that records:

- what changed
- which tests cover it
- any open risks
- Aarushi's chat approval: the date, and her words

Everything else above still applies. `main` changes only through PRs with green CI. On the
Free plan, these rules are enforced by process.

## Amendment (2026-11-26, decision L-05)

L-05 amends L-04 for a pull request whose head changes by a rebase after Aarushi approved it,
as a stacked pull request's head does when the one beneath it merges.

An approval holds through a rebase when every file at the new head is identical to the approved
head, or differs only by the content of an already approved pull request beneath it. The check is
made file by file, and its result is reported before the merge, in the review comment L-04
requires. Any other difference brings the pull request back for approval at its new head.
