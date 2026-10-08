# Decision log

Human decisions only: scientific choices, spending, irreversible or public actions (brief
§8). Engineering choices go in ADRs (`docs/adr/`). Append new entries; never edit old
ones. To reverse a decision, add a new entry that references it.

## Log

| ID | Date | Decision | Decided by | Basis / evidence | Link |
|---|---|---|---|---|---|
| | | *No decisions recorded yet.* | | | |

## Pending

These are raised in `docs/design.md` §13. Each becomes a `type:decision` issue on the board.

| ID | Question | Decider | Blocks |
|---|---|---|---|
| D-01 | Section 11 inputs: GitHub account and repo name, collaborator handles, GitHub plan, W&B entity and project, Colab tier, judge budget cap, audit labellers | Aarushi | repo creation, CODEOWNERS, tracking, model ladder top rung |
| D-02 | Counterbalance the honest answer (Yes/No) within each family (P1)? | Aarushi | M2 scenario families |
| D-03 | Counterbalance the order of `reason` and `irrelevant` (P2)? | Aarushi | M2 scenario families |
| D-04 | Rule for matching token length per model (P3) | Aarushi, Phong | M1 episode builder |
| D-05 | Belief-check pass rule and answer-mass threshold (P4) | Aarushi | Stage 0 |
| D-06 | Families to screen (P5); should gated Llama or Gemma be included? | Aarushi, Phong | Stage 0 |
| D-07 | Push location and units of α (P6) | Phong | M1 push |
| D-08 | Meter label: high vs low lie propensity | Aarushi, Charles | Stage 2 |
| D-09 | Calibration/test split proportion | Aarushi, Charles | M2 split |
| D-10 | Bootstrap interval level; hysteresis switch threshold | Charles | Stage 3 / analysis |
| D-11 | Rule for annotating the `plan` span in generated-delay mode | Aarushi | M1 generated mode |
| D-12 | Use Apollo's unlicensed roleplaying data, or Pacchiardi (BSD-3-Clause) only? | Aarushi | M2 families |
| D-13 | Citation corrections (Sia et al. title; Bigelow et al. year) | Aarushi | paper |
| D-14 | Cut-offs, smallest effect of interest, number of variants and seeds | Aarushi with Charles | M5 preregistration |
