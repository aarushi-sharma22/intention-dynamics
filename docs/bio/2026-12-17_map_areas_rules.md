# DANDI 000363: does ALM with other areas predict the lick better than ALM alone

Status: rules written on 17 December 2026 under D-449 item 4 and approved as written at 9496897
under D-450. Since then only this status, the preprint's record and the list at the end have
changed. The numbers under "What the simulation says" come from simulated data.

The test has stopped at its first gate. On ALM alone the ratio of predicted to measured strength is
3.08, where the rule asks for 0.9 to 1.1. No unit outside ALM was read. The result and a proposed
change are in `2026-12-17_map_areas_split_half.md`.

## The question

In Chen 2021 the plan coordinate read from ALM at the end of the wait is only weakly tied to the
lick. Its weight is 1.17 where the two-well model gives about 4.6. One possible cause is that ALM
holds only part of the state, and the rest is in other areas that were not recorded.

In DANDI 000363, ALM was recorded together with the striatum, thalamus, midbrain and medulla. The
question is whether a coordinate read from ALM and those areas together predicts the lick more
strongly than ALM alone, on the read half.

## What is known already

Chen et al. 2024, the paper of this dataset, reports that the choice coordinate fluctuates together
across areas on single trials: "In many area pairs, especially during the late delay epoch, pCD
choice was highly correlated across brain areas"
([10.1016/j.cell.2023.12.035](https://doi.org/10.1016/j.cell.2023.12.035)). Finding such a
correlation would not be new. The paper compares areas one at a time, at equal numbers of units. A
comparison of ALM alone with ALM and the other areas together was not found in it.

Pereira-Obilinovic et al. 2025
([10.1101/2025.11.20.689599](https://doi.org/10.1101/2025.11.20.689599)) fit a network model to the
same recordings, from ALM and two motor nuclei of the thalamus. They ask which directions of
activity change the choice when they are pushed in the model. A comparison of how well ALM alone and
ALM with the thalamus predict the lick was not found in it.

The preprint that D-436 item 4 asks for is Yang 2026, "Form, Timing, and Behavioral Matching of the
Population Response to ALM Photoinhibition"
([10.21203/rs.3.rs-11447300/v1](https://doi.org/10.21203/rs.3.rs-11447300/v1)), Research Square,
posted on 22 October 2026 under CC BY 4.0 and not peer reviewed. It reanalyses these recordings in
the same five areas. It asks how the population responds to the light on ALM, with the choice axis
fitted on control trials. It does not ask whether ALM with the other areas predicts the lick better
than ALM alone. Only its abstract and record were read.

## Why the plain comparison is not enough

More units give a cleaner coordinate, and a cleaner coordinate predicts the lick better. In the
simulation, adding outside units raises the strength in every case, also where ALM and the other
areas carry exactly the same state. The plain comparison is reported, since it is the question as
asked, but it decides nothing.

The test therefore compares what each coordinate would reach with unlimited units. If the areas
share one state, ALM alone then reaches the same strength as all of them together. If the other
areas hold something that ALM does not, ALM alone stays below.

## The rules

### Trials

The trials are those that ALM's coordinate already uses: the fit half, no light, no early lick, a
correct or an incorrect lick. That is 12,419 trials in 80 sessions of 25 mice. The trials that train
a coordinate are the same for every coordinate in a session. The score half and every silenced trial
stay closed.

### Units

1. ALM units follow D-203: good units in the secondary motor area on a probe aimed at ALM.
2. Outside units are good units in the same session whose atlas label lies in the striatum, the
   thalamus, the midbrain or the medulla.
3. Other units on the ALM probes are in neither set, such as those in orbital cortex. They lie next
   to ALM, and an error in the label would put ALM units among the outside ones.
4. A session enters when at least 40 outside units record on its trials, the limit already used for
   ALM. The test is not read with fewer than 15 mice.

### Coordinates

1. The ALM coordinate is the one already in use. The outside coordinate is built from the outside
   units by the same steps.
2. The joint coordinate is a weighted mean of the two, with one weight per session. Each coordinate
   counts by the inverse of its scatter within a side at the end of the wait. The scatter comes from
   the training trials: the axis is fitted on half of them and the scatter measured on the other
   half, both ways round.
3. Every coordinate is scaled so that the training trials of the two sides end at 1 and minus 1.

### Strength

1. The strength is the weight on the end position in D-448's regression. The lick to the instructed
   side is explained by the position in the last fifth of the wait, the position in the first fifth,
   and the session's own rate of correct licks on that side.
2. The strength is measured with all units and with random halves of the units, 20 splits. The
   inverse of the strength falls in a straight line with one over the number of units, so the value
   for unlimited units is one over (2 / strength with all units, less 1 / strength with half).
3. For the joint coordinate, both sets are halved at the same time and the weights are kept.

### Readings

A is ALM's strength at unlimited units as a share of the joint one. B is the same for the outside
units. Intervals are 95% over mice, leaving out one mouse at a time.

| A | B | reading |
|---|---|---|
| wholly below 0.8 | wholly below 0.8 | the lick follows something that ALM and the other areas hold between them |
| wholly below 0.8 | wholly above 0.8 | the lick follows the other areas' coordinate, and ALM adds little to it |
| wholly below 0.8 | across 0.8 | the other areas hold something that ALM lacks, and whether ALM adds to it is open |
| wholly above 0.8 | anything | ALM already carries what the other areas carry |
| anything else | anything | not settled |

The medulla is close to the motor output for the tongue, so it may predict the lick without taking
part in the hold. The test is run a second time without it. A reading from the first three rows
counts for a state held across areas only if A stays wholly below 0.8 without the medulla.

This is one test. Whatever it gives is reported, and no second version follows it.

### What must hold first

1. The straight line in rule 2 of "Strength" is checked on ALM alone, with data already on disk and
   before any outside unit is read. The strength with all units is predicted from halves and
   quarters. The ratio of predicted to measured must lie between 0.9 and 1.1, or the test stops.
2. The strength of ALM alone must have an interval above zero, or the shares mean nothing and the
   test stops.
3. The simulation below is repeated with the sessions and unit counts that the files turn out to
   have. The first two cases in its table must give their own reading in at least 80% of runs. At
   most 5% of runs may read "held between them" when one state was planted, or "ALM already carries
   it" when two were.

## What the simulation says

The simulated state follows the two-well form at Chen 2021's values. The sessions, trial counts and
reading noise are those of 000363's ALM coordinate. "One state" means that ALM and the other areas
carry the same state. "Two states" means that each has its own, the two agree only through the
instruction, and the lick follows both. Each case has 200 runs with 25 mice, or 100 with the 15 mice
that have the most trials.

| planted case | ALM alone, joint, as recorded | A | reading with 25 mice | with 15 mice |
|---|---|---|---|---|
| one state, all areas read equally well | 0.57, 0.73 | 1.01 | ALM already carries it, 99% | 99% |
| two states, all areas read equally well | 0.81, 1.88 | 0.37 | held between them, 100% | 100% |
| one state, other areas read worse | 0.57, 0.64 | 1.01 | ALM already carries it, 100% | 100% |
| one state, other areas read four times better | 0.58, 0.87 | 1.01 | ALM already carries it, 98% | not run |
| one state, weak tie to the lick | 0.26, 0.33 | 0.99 | ALM already carries it, 97% | not run |
| one state, slow noise of its own in each area | 0.53, 0.69 | 0.95 | ALM already carries it, 94%, not settled 6% | 90%, 10% |
| two states, other areas read four times better | 0.80, 1.84 | 0.59 | held between them, 98% | 90% |
| two states, noisier lick | 0.48, 0.97 | 0.48 | held between them, 100% | 99% |
| two states, other areas read worse | 0.81, 1.29 | 0.53 | held between them, 49%, ALM lacks something, 51% | 30%, 70% |
| two states, other areas with a third of the drive | 0.90, 1.12 | 0.81 | not settled, 97% | 96% |
| one state, ALM a poor copy, all areas recorded equally well | 0.43, 0.64 | 0.83 | not settled, 84%, ALM already carries it, 16% | 80%, 20% |
| one state, ALM a poor copy, other areas four times better | 0.43, 0.84 | 0.75 | not settled, 86%, follows the others, 14% | 91%, 9% |

1. With one state the joint coordinate is stronger as recorded in every row. A still comes out at 1,
   or just below it when ALM has slow noise of its own. This is why the plain comparison decides
   nothing.
2. With one state, no run said that the lick follows something held between the areas. With two
   states, at most 2% of runs said that ALM already carries it.
3. The test finds a large part held outside ALM. It misses a small one. When the other areas carry a
   third of the drive it ends as not settled. When ALM holds a poor copy of a state that the others
   hold well, most runs end as not settled too, and up to 20% say that ALM already carries it. A
   result of "ALM already carries it" therefore means to within a fifth, and no closer.
4. An earlier draft had one reading for every B that was not wholly below 0.8. When the other areas
   were read worse it gave the wrong one in 51% of runs, so that row was split in two.
5. Noise is added to each coordinate here, and units are not simulated. The straight line over the
   number of units is therefore checked on real ALM units first.

## What it cannot show

1. The test says where the lick can be predicted from, not what causes it.
2. Small movements of the jaw or tongue during the wait could reach the other areas before ALM. The
   files hold video tracking, and this test does not use it.
3. The delay here is 1.2 s, and these are not Chen 2021's mice. A result here makes the explanation
   of Chen's weak link more or less likely. It does not settle it.
4. It gives no value for q, the share of the goal held outside ALM. How readings from several areas
   would combine into q still needs its own rule (section 8 of the model spec).

## The proposal behind the question

Recorded as a proposal and not as a finding (D-449): three results share one cause, a state held
across areas. They are the drive share of about half, the own-choice share below the model's, and
the weak link from the end position to the lick. This test bears on the third alone. "ALM already
carries what the other areas carry" would count against the proposal for these four areas. The first
reading in the table would support it, and the third would support it in part.

## Description beside the test

As D-436 item 4 asks, the same pass gives the units in each area, the coordinate for each area, and
the frame's rows for each area. They are description and carry no reading.

## Time, transfer and disk

| step | reads | time |
|---|---|---|
| check on ALM alone | files on disk | about 5 minutes |
| unit counts for each area | about 0.25 GB streamed, no spikes | about 5 minutes |
| spikes of the outside units | 4 to 8 GB streamed | 1 to 2 hours, on mains |
| the test and its second run | the binned counts | about 10 minutes |

The estimate for the spikes uses the earlier ALM pass, which read 1.27 GB in 18 minutes, and the
paper's median of 393 good units a session. The unit counts replace it before any spike is read. The
files are not saved. What is kept is the spike counts in 50 ms bins, less than 0.3 GB. Free space on
17 December is 8.8 GB.

D-436 asks that the smoke test's arrays leave the Mac before new data is taken, and that a data card
and a census row come before anything is read beyond file structure and counts. Both apply here. The
card for 000363 gains a section on the other areas after the unit counts.

## Settled by D-450

1. The 0.8 in the readings is a convention. It was set from the simulations before the data were
   opened.
2. The outside set is the striatum, the thalamus, the midbrain and the medulla. The neighbours of
   ALM on its probes are left out, and the medulla is tested both ways.
3. The spikes are streamed on mains, with no file saved and less than 0.3 GB kept.
4. The data card's section on the other areas is written after the unit counts and before any spike
   is read.
