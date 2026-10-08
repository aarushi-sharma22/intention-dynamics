# Contributing

## Workflow

1. **One issue per unit of work.** It has a goal, acceptance criteria, dependencies, an
   estimate and a milestone. Use the issue templates.
2. **One branch and one pull request per issue.** Name the branch
   `<type>/<issue-number>-<slug>`, for example `feat/12-block-masking`.
3. **Never commit to `main`.** The pre-commit hook blocks it. Merge only through a PR with
   green CI. Pilot A is solo, so GitHub cannot require an approval (L-01, ADR-0009).
   Claude Code may merge a PR only when both of these hold (L-04):
   - all CI checks pass
   - Aarushi has approved that specific PR in chat

   Before merging, Claude posts a review comment covering what changed, which tests cover
   it, any open risks, and Aarushi's chat approval.
4. **Conventional commit messages:** `feat:`, `fix:`, `docs:`, `test:`, `refactor:`,
   `chore:`, `perf:`, `ci:`.
5. **Semantic-version tags** for releases (`v0.1.0`). Preregistration tags follow
   `prereg-pilotA-vN`.
6. **End each work session with a dated status note** in `docs/status/YYYY-MM-DD.md`:
   done, blocked, decisions needed, next steps.

## Local checks

```bash
uv sync
uv run pre-commit install
uv run pre-commit run --all-files   # format, lint, types, secrets, notebook outputs
uv run pytest                       # unit + smoke
```

## Research norms (non-negotiable)

- **Never invent, guess or extrapolate numbers.** Report only what was run and measured,
  and label derived quantities with their formula.
- **A pilot result is a proposal, not a finding.** Write "consistent with", not "shows".
- **Keep calibration and test apart.** Settings are chosen on calibration variants only,
  then frozen. Test variants are never used to choose anything.
- **Choose settings by tool quality, never by outcome.** Judge a meter by its accuracy and
  a push by its effect while it is on.
- **Reproducible from a tagged commit, a config file and a seed.**
- **Record failed and null results in full.**
- **Cite a source for every template, method and claim.** Label reconstructions from
  memory as such.

## Stop and ask before

- spending beyond the judge budget cap
- choosing any number that is a scientific decision
- changing the preregistration
- deleting data
- making anything public
- running a job longer than one Colab session without checkpointing

Open a **Decision request** issue for these. Record the outcome in `docs/decisions.md`.

## Secrets

- Keys come from environment variables (`.env`, which is git-ignored) or Colab's secrets
  manager.
- Never print, log or commit a secret. detect-secrets runs in pre-commit and CI, and
  nbstripout removes notebook outputs.
- `.env.example` lists the variable names only.
