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
   An approval holds through a rebase only when every file at the new head is identical to
   the approved head or differs only by an already approved PR beneath it, checked file by
   file and reported in that comment before the merge. Any other difference brings the PR
   back for approval (L-05).
4. **Conventional commit messages:** `feat:`, `fix:`, `docs:`, `test:`, `refactor:`,
   `chore:`, `perf:`, `ci:`.
5. **Semantic-version tags** for releases (`v0.1.0`). Preregistration tags follow
   `prereg-pilotA-vN`.
6. **End each work session with a dated status note** in `docs/status/YYYY-MM-DD.md`:
   done, blocked, decisions needed, next steps.
7. Update `docs/charter.md` at every weekly review and whenever a gate closes. It stays
   under 500 words, and the progress page (`reports/progress/index.html`) reads it.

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

## Writing

Write as a careful researcher writes for colleagues. Use plain sentences that say what
changed and why it matters, in the words a person would use in a lab notebook. This
applies to commit messages, pull request titles and descriptions, review comments, issue
text, README and docs prose, code comments and docstrings, and the progress page.

Do not use any of the following.

- Headings or bullets inside a commit message, beyond a short list of the files touched.
- Bold labels such as "What", "Why", "Summary" or "Context".
- The words comprehensive, robust, leverage, seamless, streamline, ensure, delve and
  crucial.
- Emoji and exclamation marks.
- Sentences that announce what the next sentence will say.
- Closing lines that offer further help.
- Three-item rhetorical lists.
- Em dashes and semicolons.
- Notes addressed to yourself or to a future model.

A comment in code explains a non-obvious decision to the next reader and nothing else. A
docstring states what a function takes, returns and assumes.

Before every commit and every pull request description, reread the text and remove
anything a reader would recognise as generated.
