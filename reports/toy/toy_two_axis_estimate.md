# The two-axis toy: the compute estimate

Written on 31 October 2026 under D-235, before anything runs. Nothing here is a result about mice.
The twins copy Chen's 58 standard-task sessions with a sigma, as the v2 twins do
(`intention.bio.toy.v2.twins`), and carry both axes of the design
(`docs/bio/two_axis_instrument_design.md`): in each hemisphere a choice coordinate c that follows
Chen's fitted store and an activity level a with its own process, each cell's rate a tuning on c
times a gain on a. The stages run in order and each is reported before the next starts.

## What the twins copy

| property | Chen's 58 sessions | source |
|---|---|---|
| units recording a trial | median 121, 47 to 290, 7,208 in all | the nuisance table, through the v2 twins |
| the hemispheres' split | left share median 0.49, 0.21 to 0.74 | Chen's audit, through the v2 twins |
| undisturbed trials R reads | median 238, 84 to 474, 13,846 in all | the nuisance table |
| silenced trials by site, left, right and both | medians 46, 48 and 49 | the audit, scaled as the v2 twins scale it |
| R and the read sigma | per session, medians 0.572 and 1.04 | the nuisance table and the v2 fit |
| trial and light | 1.3 s sample, 1.7 s delay, Chen's light | `intention.bio.fit.reading`, the v2 twins |

## The truth, and the toy settings marked as such

- c follows Chen's fitted store at 650ea8e as the two_wells truth, with the controls single_well and
  line rebuilt with memory as D-209 rebuilt them on 000363, here to Chen's undisturbed kept-memory
  share and end-of-delay separation, and cue_driven. Its noise, the true sigma of c, is a toy
  setting per twin (open item 1).
- a, per hemisphere, is a trial's offset plus a fluctuation within the trial that relaxes with its
  own time constant, both variances and the time constant read from Chen's undisturbed trials' a
  (step 1). Toy setting.
- Each cell keeps the v1 toy's tuning on c and gains a multiplicative factor 1 + k a, with k drawn
  per cell. Where low activity projects on the one-line axis follows from the cells' tuning mix in
  each hemisphere, which is set so that the one-line instrument reads a silenced hemisphere at
  D-225's collapse points, about 0.0 of the separation on left ALM and 0.58 on right ALM. Toy
  setting.
- Silencing drives the silenced hemisphere's a to its floor over the light, the light removing 90%
  of spikes as in the v2 toy, and its cells carry no information on c while it lasts.
- Each twin gains distractor trials at Finkelstein's early and late onsets, which move c through
  the gate and pull a partway, so that the one-line instrument reads lick-right trials pulled to
  about 0.49 and 0.58 of the separation at the pulse's end, as D-227 read left ALM (open item 2).
  Toy setting.

## The work

| step | what runs | count | basis for its cost | wall time, 3 workers |
|---|---|---|---|---|
| 1 | a on Chen's undisturbed trials per hemisphere: the trial offset's variance, the lag-variance within trials and its time constant, and the one-line axis's loading on a | 58 sessions, real data, undisturbed trials only, positions only | D-231's instrument rebuild, under a second a session | 2 to 5 min |
| 2 | code and unit tests: the two-axis twin, and the two-axis instrument in both orders, a and c built from each hemisphere's units, the noise of c with a's change regressed out, emissions on c with a held at its observed value, the push and reset point in the plane, and the gate's reach | code, nothing run | none | none |
| 3 | each twin's two knobs, R by the v2 knob and the true sigma of c by open item 1 | 58 twins on 4 truths | one twin built and decoded in 3 s at 121 units and 790 trials (timed today), about 15 builds a twin for two knobs, a factor of 1.5 for a and the plane | 1.5 to 2.5 hours |
| 4 | stage 1, the one-line instrument on the twins: its read sigma, the store through the grid filter, the lifetime at the read sigma, the push read 100 ms after light off, and the reset points | 4 truths, one store fit each | v2's 0.43 s per filter evaluation over 55 twins, 1,000 to 1,500 evaluations a fit | 30 to 50 min |
| 5 | stage 2, the two-axis instrument in both orders: noise and depth on c, the push and reset point in the plane, and the gate's reach against the state's position | 4 truths, 2 orders, one store fit each | as step 4, the emissions on c costing about as much again | 1 to 1.5 hours |
| 6 | stage 3, the acceptance table's eight lines under each order beside the one-line baseline, the target and the pass interval of D-230, and D-234's rule | 2 orders | the engine's presets, minutes a line, and D-231's one-step session resamples | 20 to 30 min |
| 7 | stage 4, only if an order passes: both orders on Chen's real undisturbed and fit-half trials, positions only, the eight lines filled from real data beside the toy's | 58 sessions, 2 orders | the v2 fit's 17 min for 58 sessions, twice | 40 min to 1 hour |
| total | | | | about 4.5 to 6.5 hours of compute, in stages of under 2.5 hours each |

Disk: the twins' cached builds and decoded log-likelihoods for every twin on every truth and both
orders, at most about 4 GB under `outputs/toy/`, outside git, removed after the report. No transfer.

## Settings put forward here, not ruled

- a's process: a trial offset and a fluctuation within the trial relaxing with its own time
  constant, each variance and the time constant from step 1, and its floor under the light the level
  the 90% suppression leaves.
- Each cell's gain k drawn so that a's variance on the cells matches step 1's, and the hemispheres'
  tuning mixes set to D-225's collapse points.
- The controls with memory calibrated to Chen's undisturbed trials as D-209 calibrated them on
  000363, with the values reached reported.
- Intervals on the toy's reads and on the eight lines from 1,000 resamples of twins, each refit one
  Newton step from the fit as D-231 took them, checked against full refits on the first resamples.

## Open for Aarushi before it runs

1. Which quantity sets the true sigma of c and which is the test. Proposal: each twin's true sigma
   of c is set so that its undisturbed trials' wrong-side share matches its session's (#183, per
   session), with errors of other causes at the share D-196's decomposition leaves. The one-line
   instrument's read sigma on the twins is then the test of stage 1: on Chen it is 1.04 at the
   median, and if the twins read near it, a's variance on the one-line axis accounts for the
   inflation D-228 proposes. The other way, the true sigma set so that the one-line read matches
   1.04, makes stage 1's short lifetime true by construction and tests nothing.
2. How a distractor's pull divides between c and a. The one-line axis reads lick-right trials pulled
   to 0.49 and 0.58 of the separation (D-227), and no record says how much of that is a. Proposal:
   read a on Finkelstein's fit-half distractor trials, trial averages, positions only, before step 3,
   and set the division from it. Without that read, sweep the division at 0, one half and all of
   the one-line displacement and report each.
3. Steps 1 and the read in item 2 touch real data before the toy runs: Chen's undisturbed trials,
   which no list locks, and Finkelstein's fit half, positions only, no outcome.
4. Power. D-235 says on mains, and the standing rule is that every step runs unplugged too and
   never waits for mains. The Mac is on battery at 57% now. Shall the runs wait for mains, or run
   on battery under `caffeinate` as before? The total is over four hours across stages, so this
   note is also the four-hour notice.

## Aarushi's answers, 31 October (D-236)

1. The true sigma of c is set from behaviour, each twin's undisturbed wrong-side share matching
   its session's, and the test is whether the one-line read then inflates to Chen's 1.04 on its own.
2. The division of a distractor's pull is read from Finkelstein's fit half, a on distractor trials
   as trial averages, positions only, and the sweep at none, one half and all runs beside it as a
   sensitivity, so that the acceptance result does not hang on one reading.
3. Both reads before the toy are approved: undisturbed trials are unlocked, and the fit half's
   positions were never what the lock protects.
4. The runs go on battery under the standing rule, each stage under its limit.
