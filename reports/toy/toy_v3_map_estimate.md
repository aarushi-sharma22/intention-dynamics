# The v3 toy twins of DANDI 000363: the compute estimate

Written on 29 October 2026 under D-205, before anything runs. Nothing here is a result about mice.
The twins copy the model-based set of 000363, the 23 VGAT sessions with a sigma from 7 mice
(D-205), at their measured properties (`reports/bio/map2024_nuisance.md`), on Chen's fitted store
as the two_wells truth (D-183), with single_well, cue_driven and line as the controls (D-199,
D-201). No network is used: the toy reads only committed records and the processed sessions'
counts.

## What the twins copy

| property | the model-based set | source |
|---|---|---|
| sessions and mice | 23 from 7 | D-205 |
| units recording a trial | median 79, 44 to 152 | the nuisance table |
| R and sigma | per session, medians 0.794 and 1.23 over the 28 with a sigma | the nuisance table |
| fit-half silenced trials | 1,329, median 52 a session | the processed sessions and the v3 list |
| score-half silenced trials | 1,244, median 54 a session | the same |
| fit-half undisturbed trials R reads | 4,103, median 176 a session | the nuisance table |
| light | at the delay's start for 0.5 s, off 0.7 s before the go cue, at left, right or both ALM, 5.5 mW | the data card |
| trial | 0.65 s sample, 1.2 s delay | `intention.bio.fit.reading` |

SC011's session of 23 February is in the set and flagged, with every model-based result also
reported without it (D-119, D-205).

## The work

| step | what runs | count | basis for its cost | wall time, 3 workers |
|---|---|---|---|---|
| 1 | twin code for 000363's timing and sites, a loader of its nuisance record | code, nothing run | none | none |
| 2 | each twin's R knob calibrated to its session's R, read sigma equal to model sigma (D-184) | 23 twins on 4 truths | the Finkelstein calibration, about 13 min for 49 twins on one landscape | 25 to 40 min |
| 3 | the push of the early light fitted on two_wells (section 9, item 1) | 1 fit | v2's push stage | 5 to 15 min |
| 4 | A1, the store and single_well fitted through the grid filter on the fit halves and scored on the score halves, the count rule then finalised so that line fails (D-199) | 4 truths, nested draws of 8, 16 and 23 twins in one seeded order, 2 forms each: 24 fits | v2's 0.43 s per evaluation over 55 twins of about 2,900 pairs each, so about 0.17 s at 23 twins, and 1,000 to 1,500 evaluations for the store's 10 coefficients | 30 to 60 min |
| 5 | C2, the flip share by site predicted from the fit half with starts drawn from the filter's posterior, 200 draws at 1 ms steps, the light-off gate first, and the width condition (D-200, D-201) | 4 truths, 3 sizes | D-192's 200 draws, seconds a twin | 10 to 20 min |
| 6 | the pooled tests A2, B2 and C1 on twins cut to 10, 20 and 40 ALM units, with 1,000 hierarchical or session resamples each | 4 truths, 3 unit counts | the Chen development run, 32 s for 58 sessions | 10 to 20 min |
| 7 | the size curve's table, the pooled tests' unit floor and the report | none | none | 5 min |
| total | | | | about 1.5 to 2.5 hours |

On battery under `caffeinate`, three at once, under four hours. Disk: the twins' cached builds,
the decoded log-likelihoods of every twin on every truth, at most about 2 GB under `outputs/toy/`,
outside git, removed after the report. No transfer.

Not run, with the reason in the design: B1 needs reversed tasks, which 000363 does not hold, and D1
needs more than one delay, which it does not hold (D-200). Both stay exploratory cells.

## Settings put forward here, not ruled

- The size curve's draws: nested draws of 8, 16 and 23 twins from each truth's sessions in one
  seeded order, as D-185 drew Finkelstein's.
- The pooled tests' twins at 10, 20 and 40 units are each calibrated twin with its units drawn at
  random down to that count, so their R follows from the units kept and is reported, not matched.
- B2's twins make errors two ways: the store's switches, and errors of other causes at the share
  that leaves the decomposition's p, 0.60 to 0.65 on Finkelstein and Chen (D-196), both ends run.

## Open for Aarushi before it runs

1. The early light's push has no published target. The Cell paper and its preprint state only the
   late light (T-M03), and every silenced trial's outcome is locked, the fit half's included, by
   my setting in D-204. Proposal: the toy's push is set so that its decoded displacement at light
   off matches the fit half's silenced trials' decoded positions at light off, positions only,
   on the 23 sessions. The alternatives are unlocking the fit half's silenced outcomes, which
   D-204 locked as a setting and not a ruling, or a push swept with no target.
2. The late set. The late-push flip share's twins would need the 122 late sessions' R and sigma,
   which needs their own spike pass first. At the early pass's rate, 7.8 MB a session in all
   (`reports/bio/map2024/process.json.gz`), that pass would transfer about 0.95 GB and store about
   0.43 GB compressed, 1.6 GB at most before compression, with its own estimate pass first.
   Proposal: the late set's toy waits until that pass is ruled, and this run covers the early set's
   tests alone.
