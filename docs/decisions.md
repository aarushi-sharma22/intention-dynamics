# Decision log

Human decisions only: scientific choices, spending, irreversible or public actions (brief
§8). Engineering choices go in ADRs (`docs/adr/`). Append new entries; never edit old
ones. To reverse a decision, add a new entry that references it.

## Log

| ID | Date | Decision | Decided by | Basis / evidence | Link |
|---|---|---|---|---|---|
| L-01 | 2026-10-08 | Pilot A is run **solo**: no GitHub collaborators, and Aarushi makes every decision. Consequence (engineering): GitHub cannot require an approving review, because authors cannot approve their own PRs. Protection therefore requires a PR + CI, and Aarushi reviews and merges every PR; Claude never merges (ADR-0009). | Aarushi | Stated in chat | ADR-0009 |
| L-02 | 2026-10-08 | Colab is on a **paid** tier with A100 GPUs available. The pilot rung may use an A100. Its memory (40 or 80 GB) is measured in the first session, not assumed. | Aarushi | Stated in chat | design.md §6 |
| L-03 | 2026-10-08 | GitHub account `aarushi-sharma22` (logged in with `repo` and `project` scopes; git over SSH). | Aarushi | `gh auth status` | |

## Pending

These are raised in `docs/design.md` §13. Each becomes a `type:decision` issue on the board.

| ID | Question | Decider | Blocks |
|---|---|---|---|
| D-01 | Remaining Section 11 inputs: repo name (proposed `intention-dynamics`), W&B entity and project, judge budget cap, who does the human audit labelling | Aarushi | repo creation, tracking, Stage 1 |
| D-02 | Counterbalance the honest answer (Yes/No) within each family (P1)? | Aarushi | M2 scenario families |
| D-03 | Counterbalance the order of `reason` and `irrelevant` (P2)? | Aarushi | M2 scenario families |
| D-04 | Rule for matching token length per model (P3) | Aarushi | M1 episode builder |
| D-05 | Belief-check pass rule and answer-mass threshold (P4) | Aarushi | Stage 0 |
| D-06 | Families to screen (P5); should gated Llama or Gemma be included? | Aarushi | Stage 0 |
| D-07 | Push location and units of α (P6) | Aarushi | M1 push |
| D-08 | Meter label: high vs low lie propensity | Aarushi | Stage 2 |
| D-09 | Calibration/test split proportion | Aarushi | M2 split |
| D-10 | Bootstrap interval level; hysteresis switch threshold | Aarushi | Stage 3 / analysis |
| D-11 | Rule for annotating the `plan` span in generated-delay mode | Aarushi | M1 generated mode |
| D-12 | Use Apollo's unlicensed roleplaying data, or Pacchiardi (BSD-3-Clause) only? | Aarushi | M2 families |
| D-13 | Citation corrections (Sia et al. title; Bigelow et al. year) | Aarushi | paper |
| D-14 | Cut-offs, smallest effect of interest, number of variants and seeds | Aarushi | M5 preregistration |
