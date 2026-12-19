# The forward model, a specification

Written on 15 December 2026 under ruling D-436 item 2, and revised the same day under D-437, which
approved the build and ruled in a fifth parameter. It is for a reader who cannot open the project's
repository. No data file was opened to write it. Section 8 says which choices D-437 settled and
which readings of it are Claude's. Decisions are cited by their number in the project's decision
ledger, and the datasets are those of the census and the common frame of 14 December 2026. On 17
December, under Aarushi's request for D-457, the word goal was replaced by persistent state or
state. No number, form or rule changed, and the fly's goal cells keep their name. On 18 December,
under D-465 and D-466, section 8 gained a row for a language model on the depth axis.

The model is layer 2 of the paper's structure (the direction document, section 2). The law says what
a stable set does for a persistent state. The model turns that into numbers for a given task form.
The data then say whether the numbers are right.

## 1. The model

The state is the plan coordinate x, in option-spacing units, where the two options sit at -1 and +1.
Over the wait it moves by a drift f(x), set by the task form, and by noise of size s:

    dx = f(x) dt + s dW

What is read from the recording in each 50 ms bin is y = x + r e, with e a standard normal draw,
independent from bin to bin. The subject's report is the option whose stable point the state x is
nearest to at the end of the wait.

### The three task forms

The task sets the form, and no fit chooses it.

| form | state | drift | stable points | used for |
|---|---|---|---|---|
| two options | x on a line | f(x) = (k/2)(x-x^3) | -1 and +1, each with slope -k, and a ridge at 0 | the mouse sets and the language models |
| ring | angle a and radius u, resting radius 1 | none along a, -k(u-1) across | every angle at radius 1 | the fly sets |
| eight points | angle a and radius u, resting radius 1 | -(k/8) sin(8a) along a, -k(u-1) across | eight angles 45 degrees apart, each with slope -k | Panichello 2024 |
| four points | angle a and radius u, resting radius 1 | -(k/4) sin(4a) along a, -k(u-1) across | four angles 90 degrees apart, each with slope -k | Soldado-Magraner 2025 |

Angles are in radians in the drift. The same s acts along and across the ring. In code the ring and
the point forms are simulated in the plane, with noise of size s in every direction. At radius 1
this is the table's form. Near the centre the angle moves faster for the same noise, which the table
does not say.

### The five parameters

| parameter | meaning | unit as fitted | unit as reported |
|---|---|---|---|
| k | return rate, one over the time constant | per second, per token, or per layer | the same |
| s | state noise | option spacing per root second | noise units per root second |
| r | read-out noise in one bin | option spacing | noise units |
| T | length of the wait | seconds, or tokens | the same |
| q | outside share, the part of the persistent state held outside the silenced node that restores the state when the light ends | a share from 0 to 1 | the same |

T is taken from the task and is never fitted. A value in option spacing becomes noise units when it
is divided by the spread along the coordinate at the end of the wait, the unit of the direction
document's section 4. That spread is measured, so the change of unit adds no parameter.

The first version of this document had four parameters and found that a full removal then gives a
drive share of 1, which no both-sides cell reaches. D-437 takes that as a finding about where the
state is held, and rules in q. Three rules hold for it.

1. q is never fitted to the drive share, or to any behaviour.
2. Its estimate comes from the circuit: how much of the state can still be read in the thalamus, the
   cerebellar nuclei and the other areas of 000363 while the anterior lateral motor cortex (ALM) is
   silenced.
3. Until that estimate exists, every drive-share prediction is reported as a curve over q from 0 to
   1, and the both-sides hits are not called misses.

### Interventions

Both are the same operations in every form.

1. A push adds a displacement of stated size at a stated time. The size is an input. It comes from
   the design where the design fixes it, such as the angle to a lit site. Otherwise it is the
   displacement read in the recording at the push's end, on the read half. It never comes from
   behaviour.
2. A removal takes away the silenced node's part of the state at the light's start and leaves the
   outside share. In the first version, centre, the state sits at q times its value before the light
   until the light ends, and is then released. In the second, pure noise, it starts from the same
   place and moves by noise alone while the light is on. With q at 0 both are the ruling's removal.
   On the ring and the point forms the same holds for the radius, with the angle kept. Where the
   radius is 0 the state leaves the centre at a random angle.
3. Where the light runs to the end of the wait, the report is read from the state at that moment.
   The centre version then gives no loss for any q above 0, however small, which says more about the
   version than about the animal. The pure-noise version is therefore the main one and the centre
   version is given beside it.
4. A removal of one side takes half of what both sides take. The silenced node's part is 1-q, each
   side holds half of it, and light on one side leaves q+(1-q)/2. No new number enters, so the
   one-sided cells are predicted by the same q as the both-sides cells.

## 2. What the model gives

Every output is a simulation of 100,000 trials an option, at a step of 2 ms or 0.01/k, whichever is
shorter. Where a formula exists it is given, and the simulation is checked against it.

| output | recipe |
|---|---|
| own-choice share | On undisturbed trials whose report differs from the instruction, the mean of x over the last 0.4 s of the wait, rescaled so the correct trials' mean is 0 at the instructed option and 1 at the reported one. This is the measured share's own definition (D-390). |
| drive share | (P0-P1)/(P0-1/n), with P0 the correct share undisturbed, P1 the correct share under removal and n the number of options. Given as a curve over q, for both sides and for one side. |
| return time over T | The time from the push's end until the pushed trials' mean is back half the way to the undisturbed mean, divided by T. The average over trials is the prediction (D-444). Where no trial nears the ridge, a small push gives ln 2/(kT), which is 0.69/(kT). A mean that is not back by the end of the wait is reported as beyond the wait. |
| resistance to a push | 1-(P0-P(t))/(P0-1/n), with P(t) the correct share when a push of fixed size lands at time t, for ten times through the wait. It is 1 where the push costs nothing and 0 where it takes the report to chance. |
| landing share, ring | The angle moved toward the site at the push's end, over the angle from the old place to the site. |
| return share after a push on the held angle, ring | The share of pushes after which the angle comes back within the dataset's own bound of the old place in the dataset's own window, read on as many frames as the recording could read. |
| error against the wait's length | 1-P0 at each wait the task uses, and its slope. |

The last row is not in the ruling's list of outputs. It is here because D-198 measured that number
and the model gives it with no further parameter.

## 3. Fitting

Everything is fitted on the read half's undisturbed trials, leaving out the trials that trained the
coordinate. Nothing is fitted on a pushed or silenced trial, and nothing on a held-out half.

1. r comes from the scatter within a trial. Half the mean squared difference between two bins of one
   trial is r^2 plus a part that grows with their separation. The line through separations of 1 to 8
   bins is read back to zero, the project's existing recipe (D-125). r is read per session, since it
   depends on how many units the session records.
2. k and s come from the growth of the spread across trials through the wait. In each bin, per
   option, the variance of y across trials less r^2 is the variance of the state. The model's
   variance curve, from the whole form with its ridge, is fitted to it by weighted least squares.
   One k and one s are shared by all sessions of a dataset.
3. Close to a stable point the curve has a formula, V(t) = s^2/2k + (V0-s^2/2k) exp(-2kt), with V0
   the variance at the start of the wait. Its early slope gives s and its flattening gives k.
4. On the ring there is no pull along the angle, so the angle's spread gives s alone. k comes from
   the spread of the bump's amplitude across the ring. Both curves are simulated from the model and
   not taken from the formula of item 3, since the formula returned a planted k of 0.5 as about 0.66
   on twins.
5. The recording's unit is set by its own correct trials, whose mean at the end of the wait is 1.
   The model's trials end a little inside 1, so its variance curve is divided by the square of its
   own correct trials' mean at the end before the two are compared.
6. Intervals are 95% bootstrap intervals over animals, 1,000 resamples.

### What D-197 and D-198 measured

The ruling gives their 0.737 and 0.700 per second for Chen 2021 as this growth. Three points about
those numbers bear on the fit.

1. They are slopes of the variance, in option spacing squared per second, for lick-left and
   lick-right trials. In the model that slope is s^2-2kV, so one slope cannot give both k and s. The
   fit needs the whole curve.
2. They were read on positions that had passed through the v2 fit's filter, whose own drift and
   noise shape the spread. The fit here reads the projection itself and does not reuse them.
3. The recorded curve may not show a return. On lick-left trials it steepens, with the variance at
   0.686, 0.942, 1.372 and 1.832 at 0.425, 0.875, 1.275 and 1.675 s. A pull toward one stable point
   flattens the curve, though trials crossing the ridge can steepen it. Chen 2021's noise, read
   separately at 0.893 per root second (D-134), squares to 0.80 per second, close to both slopes.
   That leaves little for a return to explain, so k in Chen 2021 may not be told from zero. The two
   numbers come from different readings, so this is a rough guide only.

## 4. What the forms already fix, before any code

Some predictions follow from the forms alone, whatever k, s and r turn out to be. They are stated
now because the measured values are already known.

1. With q at 0 a full removal gives a drive share of 1. The state leaves the centre with nothing to
   favour either option, so half the released trials go each way. The three registered both-sides
   cells that may be read gave 0.503 (0.350 to 0.656), 0.442 (0.289 to 0.594) and 0.269 (0.133 to
   0.404), and none of these intervals reaches 1. The finding is that the state is not held in ALM
   alone, and q is the number that says how much is held elsewhere.
2. The published results of Li 2016 point two ways. After light on one side the activity of the
   silenced side recovered. After light on both sides it did not, and behaviour was at 51.4% correct
   with four spots a side, a drive share of 0.96 derived on another paper's control value. The
   second result asks for a q close to 0. Its outcomes in the project's copy are locked.
3. The one-sided cells and the both-sides cells have to agree on one q. Each measured interval
   marks a range of q on its own curve. If the ranges from one dataset do not overlap, the model is
   wrong for that dataset, whatever q turns out to be. No estimate of q is needed to say so, and q
   is not set by it.
4. Nothing in the model changes through the wait. A push lands on the same k and s early or late, so
   its effect differs only through the spread built up by then and the time left to return.
5. On the ring nothing pulls the angle back, so it returns to the old place only by wandering. In
   Mussells Pires 2024 the goal cells came back after 94% of 245 lights, with the settled phase a
   median 0.1 degrees from the heading held before. The rule gave 33% for a place chosen to mean
   nothing. The ring may fall short of 94%. Only the simulation can say by how much.
6. The landing share on the ring equals the push's size, since no drift opposes it. It is a
   prediction only where the size comes from the design, which gives 1.

The own-choice share is not fixed this way. It sits nearer one half when trials that end on the
wrong side are still close to the ridge, and nearer 1 when they have reached the other stable point.
Which of the two happens depends on k and s together, so these rows test the fitted values most
directly.

## 5. The predictions beside the measured values

Every measured value below has already been seen, so a prediction written beside it is a comparison
and not a forecast, and the paper's table should label it so. A scored prediction needs data not yet
read: Chen 2021's fit-half silenced trials, Li 2016's silenced outcomes, the score half of 000363's
undisturbed trials, or the held-out halves of the new datasets. All stay locked until a protocol is
tagged and Aarushi writes "score". Prediction cells are blank where no k is read (D-442).

### Two options, mouse

| dataset and number | measured | standing | prediction | note |
|---|---|---|---|---|
| Chen 2021, standard task, drive share, both sides | 0.503 (0.350 to 0.656) | registered, hit (D-400) | 1.00 at q of 0 to -0.09 at 1 | curve over q |
| Chen 2021, reversed tasks, drive share, both sides | 0.442 (0.289 to 0.594) | registered, hit (D-400) | 1.00 at q of 0 to -0.09 at 1 | curve over q |
| 000363, late light, drive share, both sides | 0.269 (0.133 to 0.404) | registered, hit (D-400) | | curve over q, light runs to the go cue |
| 000363, early light, drive share, both sides | 0.045 (-0.104 to 0.194) | registered, miss, not informative (D-400) | | listed as logged, not compared until the early light's condition is known (D-401) |
| Inagaki 2019, 0.2 mW, drive share, both sides | 0.124 (-0.158 to 0.407) | registered, miss, not informative (D-400) | | partial removal, a lower bound |
| Inagaki 2019, 0.3 mW, drive share, both sides | 0.117 (-0.035 to 0.269) | registered, miss, not informative (D-400) | | partial removal, a lower bound |
| Chen 2021, standard, drive share, left and right alone | 0.224 (0.164 to 0.284) and 0.128 (0.052 to 0.204) | registered, hits (D-400) | 0.38 at q of 0 to -0.09 at 1 | curve over the same q, one side |
| Chen 2021, reversed, drive share, left and right alone | 0.105 (0.022 to 0.187) and 0.211 (0.117 to 0.305) | registered, hits (D-400) | 0.38 at q of 0 to -0.09 at 1 | curve over the same q, one side |
| 000363, late light, drive share, left and right alone | 0.136 (0.033 to 0.240) and 0.154 (0.015 to 0.293) | registered, read for ordering (D-400) | | curve over the same q, one side |
| Inagaki 2019, fixed delay, own-choice share | 0.719 (0.63 to 0.80) | exploratory (D-390) | | |
| Inagaki 2019, random delay, own-choice share | 0.669 (0.54 to 0.80) | exploratory (D-390) | | |
| Chen 2021, standard, own-choice share | 0.625 (0.58 to 0.67) | exploratory (D-390) | 0.82 (0.79 to 0.85), a miss | both sides read as one state |
| Chen 2021, fully reversed, own-choice share | 0.590 (0.52 to 0.66) | exploratory (D-390) | 0.82 (0.79 to 0.85), a miss | both sides read as one state |
| Chen 2021, reversed contingency, own-choice share | 0.582 (0.49 to 0.67) | exploratory (D-390) | 0.82 (0.79 to 0.85), a miss | both sides read as one state |
| Chen 2021, reversed tactile, own-choice share | 0.643 (0.50 to 0.78) | exploratory (D-390) | 0.82 (0.79 to 0.85), a miss | both sides read as one state |
| 000363, late-light sessions, own-choice share | 0.679 (0.48 to 0.88) | exploratory (D-390) | | both sides read as one state |
| Inagaki 2019, error against delay | 2.72 points per s (1.69 to 3.61), and 1.83 (0.88 to 2.75) within session | exploratory (D-198) | | waits of 0.3 to 5 s |
| Inagaki 2019, recovery after the light | 0.471 s (0.417 to 0.525, one standard error), 0.24 of T | reproduction (D-222) | | time from the end of full light power to 80% of control, after a partial removal, not after a push |
| Daie 2021, return time after a push | not measurable | exploratory (D-265) | | every pushed landing sat within one read sigma of a resting mean at its first clean frame |
| Daie 2021, resistance to a push | no curve | dropped (D-453) | | two readings of the same push correlate at only 0.25 (0.09 to 0.39), and one mouse holds 48 of the 59 early pushes |

The predictions for Chen 2021 use k of 3.38 per second (1.47 to 6.10). A second fit, which lets each
trial have a fixed offset of its own, gives 8.52 (6.51 to 10.60) with an offset variance of 0.194.
The two do not overlap, and k cannot be read without settling where the offset sits (D-449).

Left out, with the reason:

1. Finkelstein 2021, since it enters no measurement for want of a licence.
2. The two store tests (D-131, D-165), which are margins between fitted models and not numbers this
   model gives.
3. The early light's one-sided cells and its sessions' own-choice shares, for the reason given in
   the early light's row.
4. The own-choice shares of one hemisphere alone, since the model has one coordinate.

No mouse dataset read so far gives a resistance curve. Gao 2018 could give one.

### Ring, fly

| dataset and number | measured | standing | prediction | note |
|---|---|---|---|---|
| Mussells Pires 2024, goal cells, landing share | 0.69 (0.54 to 0.82), controls -0.03 | exploratory (D-266) | | the frame read may carry the light's own fluorescence |
| Mussells Pires 2024, goal cells, return share | 0.94 (0.93 to 0.97) of 245 lights | exploratory (D-266) | | 0.33 for the rule by chance |
| Mussells Pires 2024, hold share, compass and goal cells | 0.25 (0.00 to 0.53) and 0.81 (0.71 to 0.90) | exploratory (D-381) | | under a bar jump, whose size on the state is the thing measured, so no prediction |
| Kim 2017, compass cells, landings at the lit site | 0.40 to 0.96 by protocol, controls 0.01 to 0.03 | exploratory (D-273) | | a share of landings, not of the angle |
| Kim 2019, compass offset kept after training | 0.79 to 0.91 at 120 and 195 s | exploratory (D-274) | | one less the return |

### Eight points, monkey

Nothing is measured yet. Panichello 2024 has eight locations and no push or removal, so it can give
the fit of k and s, and the own-choice share if its error trials are in the deposit, and no drive
share. Soldado-Magraner 2025 has four targets 90 degrees apart and takes the four-point form. It has
a push, so it can give a return time and a resistance.

Its rules, when they are written, carry one prediction (D-453). A push of one size is undone more
the earlier it lands, so the change it makes in the choices grows as the time left shrinks. Where
nothing pulls the state back, the change is the same at every time. This needs pushes whose size and
time are set by the design.

### Two options, language model

The clock is the token. The coordinate is the projection on the two words' lens direction (D-417), k
is per token, s is per root token, and T is the gap.

| number | measured | standing | prediction | note |
|---|---|---|---|---|
| gemma-2-2b-it, margin at gap 1 | -1.0 points (-2.1 to 0.1) | exploratory (D-431) | | no margin at any of 12 gaps from 1 to 256 (D-440) |
| own-choice share | none | none | | the rehearsal's reading is void (D-404) |
| drive share | none | none | | needs a margin carried through the gap |
| return time over T | none | none | | needs a push in a model that holds a state |
| resistance to a push | none | none | | the same |

These rows stay blank until the 9B job (D-437 item 6). D-436 takes k and s from the gap sweep and
the planted twins. Two things stand in the way.

1. The sweep of gemma-2-2b-it found no margin at any gap, so it gives no decay length, and these
   rows stay blank until a model with a margin is found. Qwen2.5-3B-Instruct was not swept.
2. A margin that halves at some gap gives one number, the rate at which the state crosses between
   options, and k and s are two. The second reading would be the spread of the lens projection
   across episodes at each gap position, the same reading the animals get. The sweep read behaviour
   alone, so a later sweep would have to save that projection. The planted twins then say whether
   the fit recovers known k and s at that many episodes.

## 6. Bars

A twin is a dataset simulated from known k and s with a dataset's own counts of sessions and trials,
its own r per session and its own T, fitted as in section 3.

1. Recovery. At least 80 of 100 twins give both k and s within a factor of 1.5 of the planted
   values. D-437 approved the factor.
2. The line. D-441 replaced the first version's false-alarm bar, after that bar's results had been
   read. With k planted at zero, 1,000 twins are drawn at the dataset's pooled read-half size, and
   the 95th percentile of their fitted k is the line at that s. The twins ran at several noise
   levels from 0.5 to 2 times the s the bars planted, and the dataset's line is the highest of them
   (D-442). A fitted s outside that range means that the line is computed again at the fitted s
   before k is read (D-441).

The lines adopted, in k per second: 0.766 for DANDI 000363, 1.042 for Chen 2021, 0.061 for the
compass cells of Mussells Pires 2024, 0.129 for its goal cells and 0.084 for Kim 2017.

The first version asked that the interval for k lie wholly above zero in at most 5 of 100 twins with
k at zero. Four of six datasets failed it, with 100 twins each.

A dataset's k is read only where the fitted k clears its line and twins planted at the fitted k and
s pass the recovery bar (D-442). A fitted k below the line, or a failed recovery there, is reported
as k not readable at that size. s is reported either way.

Why 1.5. D-415 used a factor of 2 for a slope. The rate at which trials cross the ridge depends on
exp(-k/4s^2), so errors in k and s multiply there. With both off by 2 in opposite directions the
exponent changes 8 times. With both off by 1.5 it changes 3.4 times, still large, so every
prediction is reported over the fitted intervals of k and s and not at their point values.

The bars run before any fit on read data. They are read for each dataset at kT of 0.5, 1, 2 and 4
for recovery, with s at the noise already on record for the dataset, such as 0.893 per root second
in Chen 2021 and 1.66 in Inagaki 2019 (D-134), or for its nearest relative where there is none.
Under D-442 they run once more on each dataset at its own fitted k and s. A share between 72 and 88
of 100 is extended to 1,000 twins on the same seeds, since 100 twins leave an uncertainty of about 4
points at the bar. Where k is not readable, no prediction that needs k is given for the dataset.

## 7. Time

| step | estimate | basis |
|---|---|---|
| building the model, the fit, the predictions and their tests | about 1.5 hours, at most 3 | Claude's own working time, most of it running tests. A first version of the two-option likelihood already exists from D-421 and has never run |
| the bars, three mouse sets and the fly's recordings | about 20 to 30 minutes on three workers | a timing pass on a few twins, at 0.33 to 0.66 s a twin. The first version of this table said about 2.5 hours |
| the fits and predictions on read data | under 30 minutes | one fit a dataset, with 1,000 resamples |

The bars run on mains, after a timing pass on a few twins. If the pass points past four hours, that
is reported before the run goes on.

## 8. Settled choices and open readings

Settled by D-437:

1. The fifth parameter q, its source and its rules, as written in section 1.
2. The fit of the whole spread curve. If k cannot be told from zero in Chen 2021 on the read half,
   that is reported as a finding.
3. The factor of 1.5, the build time, and the bars on mains. D-439 let the bars run on battery.
4. Four points for Soldado-Magraner 2025.
5. The language model's rows, blank until the 9B job.

Taken as proposed in the first version, which D-437 does not change: the spread V0 in the wait's
first bin is a measured input and not a parameter, r does not touch the report, one s acts along and
across the ring.

Settled by D-441:

1. The twin-calibrated line in place of the false-alarm bar, as written in section 6.
2. Inagaki 2019 has no k from any source. Its fluctuations fail the recovery bar at every pull, and
   its light is a removal and not a push, so D-222's recovery time is not a push return. No
   prediction that needs k is given for it.
3. Daie 2021 is dropped as a source of k, since its return after a push could not be read.

Settled by D-442:

1. The highest line over the noise levels run, in place of the line at the planted s nearest the
   fitted one. On twins with no pull the nearest-s choice gave false alarms of up to 32% on DANDI
   000363 and 9 to 19% on the others, since the fitted s runs too high when nothing pulls.
2. The recovery bar is run at the fitted k and s themselves. The pulls tried earlier do not stand
   for the ones between them, since the goal cells pass at a pull of 2 and fail at 1 and 4.
3. Gao 2018 gives no k. Its return after a push cannot be read at its size, and its files give no
   power for a trial. It stays in the census as a push record.

Settled by D-443:

1. Chen 2021 has k of 3.38 per second (1.47 to 6.10) and s of 1.12 (0.99 to 1.27). Its predictions
   are in section 5. The model misses the own-choice share in all four tasks, and it has 70% of
   undisturbed trials correct (66 to 74) where the mice had 82.0% and 80.5%.
2. The other read datasets give no k. In DANDI 000363 the recovery bar fails. In Kim 2017 the fit
   stops at the edge of its search. In Mussells Pires 2024 the ring form does not follow the angle's
   spread.
3. For a small push the average over trials comes half way back in 0.64 s (0.41 to 1.02) at Chen
   2021's values. ln 2 over k holds only close to a stable point, and at this noise some trials
   cross the ridge. The average over trials is the prediction.
4. A pinned ring, with one well at the held angle, would be a new model. It is not registered.

Settled by D-444:

1. The two misses in Chen 2021 are findings. They survived the one declared check, a refit with each
   session's mean trajectory removed, which left k, s and both outputs where they were. They stand
   as a limit of the two-well form. The check acts only through the reading noise, since the spread
   is already taken about each session's own mean. D-445 below tests for fixed differences between
   trials.
2. An outside share of 0.37 to 0.42 would fit all six silencing values of Chen 2021. This is derived
   from the comparison in section 5 and is not an estimate. The outside share stays unmeasured until
   D-436 items 3 and 4.
3. The pinned ring is out of this paper, since no half of Mussells Pires 2024 is held out.

Settled by D-445:

1. A second declared check took out of Chen 2021's spread the part of each trial's deviation that
   lasts from the first fifth of the wait to the last. The refit did not pass its condition. What
   remains fits as well with no pull as with a strong one, and k came back in 0 of 100 twins. The
   misses are not closed, and they stand.
2. The part that lasts is 0.242 (0.207 to 0.282) in the mice, against 0.124 (0.118 to 0.131) in
   twins of the fitted model. Trials differ from each other for longer than the model allows, and
   D-447 records this as a finding. The comparison of the first and last fifths cannot tell a fixed
   offset from one that changes slowly.

Settled by D-447 and D-448:

1. Chen 2021's k and s stay at the values of D-443. The refit of D-445 is not accepted.
2. A third declared check fitted k, s and the variance of an offset for each trial together, to the
   spread and to the covariance of the first and last fifths. k is 8.52 (6.51 to 10.60), s is 1.14
   (1.10 to 1.27) and the offset's variance is 0.194 (0.154 to 0.237). All three came back in 100 of
   100 twins. An offset is present by the check's rule, and the note in D-445's item 2 still holds.
3. Both misses stay with the offset in the model. The own-choice share is 0.83 (0.81 to 0.85) and
   the correct rate 78% (73 to 82).
4. k depends on whether the model has an offset. The two fits follow the spread curve equally well
   and their intervals for k do not meet.
5. The test of where the offset sits asks whether a trial's early position predicts the lick beyond
   its end position. Its four outcomes were fixed on simulated data before the read half was opened.
   The weight is 0.24 (0.11 to 0.39), which is not settled.
6. A valley with extent is not part of this model. Flat valleys simulated with no fit give an
   own-choice share of 0.69 to 0.79 and 78 to 84% correct. Their spread grows less than the mice's.

Settled by D-449:

1. Chen 2021's k of record stays at 3.38 per second. The joint fit, with k of 8.52 and an offset
   variance of 0.194, is shown beside it. The two do not overlap, and k cannot be read without
   settling where the offset sits.
2. The joint fit was the last declared check on the own-choice share and the correct rate. Both
   misses stand as limits of the two-well form read from ALM alone.
3. A new question is open: whether a coordinate read from ALM together with the other areas recorded
   in DANDI 000363 predicts the lick more strongly than ALM alone. Its rules are written before any
   area beyond ALM is processed.
4. Three results may share one cause, a state held across areas: the drive share of about half, the
   own-choice share below the model's, and the weak link from the end position to the lick. This is
   a proposal and not a finding.

Settled by D-450 to D-452:

1. The question of D-449 item 3 is answered on the read half of DANDI 000363. The striatum, the
   thalamus, the midbrain and the medulla add nothing about the lick that ALM lacks. What they add
   is -0.19 (-0.33 to -0.04) of ALM's slope, against a bar of 0.25, and the reading is the same
   without the medulla.
2. The proposal of D-449 item 4 is not supported for the weak link from the end position to the
   lick. It stays open for the drive share and the own-choice share.
3. The test gives no value for q. Section 10 of the direction document holds the finding, its limits
   and the question that stays open.

Settled by D-453:

1. At Chen 2021's fitted k and s, the curve of licks against push size is graded, with no flat
   region and no step. Many trials cross the ridge by themselves during the wait, which smears the
   step. A system with no stable set gives nearly the same curve up to a push of 1. A lick curve
   therefore does not test statements 3 and 4 of the law at this noise.
2. The two statements are tested in two other ways. One is the state's return after a push. The
   other is the prediction that an earlier push is undone more, which is the output named resistance
   in section 2. For a wait of 3 s, a push of 1 that ends 2.6 s before the go cue changes the licks
   by 9 points, and by 17 where nothing pulls the state back.
3. The second way needs pushes set by design in size and in time. It is carried to the rules for
   Soldado-Magraner 2025 and to step 3 of the rhyme work.
4. The push test on Daie 2021 is dropped, for the reason in section 5.

The numbers, as the change in the share of licks that follow the push, in points, averaged over both
instructed sides. The wait is 3 s.

| form | push of 0.5, ending 1.6 s before the cue | push of 1, the same | push of 1, ending 2.6 s before the cue |
|---|---|---|---|
| two wells, k 3.38, s 1.12 | 8 | 16 | 9 |
| no pull, s 1.12 | 9 | 17 | 17 |
| two wells with little noise, k 3.38, s 0.45 | 5 | 28 | 27 |

With little noise the time left hardly matters in the two-well form either, since the state has
settled in one well long before the cue. The change with time and the change with size therefore
have to be read together.

Settled by D-455:

1. Whether the window after the go cue ties the state to the lick more strongly was asked on DANDI
   000363 and not answered. Too few trials have a still mouth after the cue, so the test closed
   before any spike there was read. Section 10 of the direction document holds the counts.
2. Statement 5 of the law is neither supported nor contradicted by this, and no value in this spec
   changes.

Settled by D-465:

1. On the depth axis of gemma-2-2b-it, layers 15 to 23 at the last token of the prompt, s is 0. The
   layers are deterministic and add no noise to the state.
2. Its return rate is derived from the share of a push left at layer 23, a median of 0.85 (0.72 to
   0.99) after 8 layers. As minus the log of that share over 8, it is 0.02 per layer (0.001 to
   0.04), near zero. No form was fitted. The share falls to 0.77 two layers after the push and rises
   again, so one rate summarizes it.

| system | axis | k | s | noise over the wait, as a share of the gap | how it was found |
|---|---|---|---|---|---|
| mouse, ALM, Chen 2021 | time over the delay | 3.38 per second (1.47 to 6.10) | 1.12 (0.99 to 1.27) per root second, in the unit where the stable points sit at -1 and 1 | 0.73 (0.65 to 0.83) | fitted to the spread, D-443 |
| gemma-2-2b-it | depth, layers 15 to 23 | 0.02 per layer (0.001 to 0.04) | 0 | 0, against a gap of 4.28 noise units | derived from push and return on the read half, D-465 |
| gemma-2-2b-it, run B | depth, layers 15 to 23 | 0.02 per layer (0.003 to 0.04) | 0.36 noise units per root layer, injected | 0.25 | derived from push and return with noise at a declared size, D-475 |
| gemma-2-2b-it, run B | depth, layers 15 to 23 | 0.02 per layer (0.003 to 0.04) | 0.71 noise units per root layer, injected | 0.5 | derived from push and return with noise at a declared size, D-475 |
| gemma-2-2b-it, run B | depth, layers 15 to 23 | 0.02 per layer (0.004 to 0.04) | 1.07 noise units per root layer, injected | 0.75 | derived from push and return with noise at a declared size, D-475 |
| gemma-2-2b-it, run B | depth, layers 15 to 23 | 0.02 per layer (0.002 to 0.04) | 1.43 noise units per root layer, injected | 1 | derived from push and return with noise at a declared size, D-475 |
| gemma-2-2b-it, run B | depth, layers 15 to 23 | 0.02 per layer (0.003 to 0.04) | 2.14 noise units per root layer, injected | 1.5 | derived from push and return with noise at a declared size, D-475 |
| gemma-2-2b-it, run B | depth, layers 15 to 23 | 0.02 per layer (0.002 to 0.04) | 2.85 noise units per root layer, injected | 2, described only | derived from push and return with noise at a declared size, D-476 |
| gemma-2-2b-it, run B | depth, layers 15 to 23 | 0.02 per layer (0.003 to 0.04) | 4.28 noise units per root layer, injected | 3, described only | derived from push and return with noise at a declared size, D-476 |

The two rates are in different units, a second and a layer, and are not compared by size. What the
row records is that the language model's state is carried with almost no pull and no noise, where
the mouse's is fitted as pulled back against noise. Under D-466 item 4 the row keeps s of 0 for the
run as made, and the runs with noise injected at declared sizes each add a row.

Settled by D-468:

1. The reason is recorded beside both rows (D-468 item 4). A carried state fails when the noise
   accumulated over the wait approaches the gap between the two answers. The mouse sits near that
   point, and Gemma's depth, as run, sits far below it.
2. The numbers behind the column. In the mouse the stable points sit at -1 and 1, so the gap is 2.
   The noise over Chen 2021's delay of 1.7 s is 1.12 times the root of 1.7, 1.46, which is 0.73 of
   the gap. Gemma's layers add no noise, so its share is 0. Its gap is the distance between the two
   answers' mean states at layer 15, 4.28 noise units (3.52 to 5.04).
3. In the twins of run B, which rest on Gemma's fitted width, a carried state still sets the answer
   by tier 3 in 99% of twins with noise equal to the gap, in 74% at 1.4 times it, in 8% at 2.1 times
   and in 0.3% at 2.8 times. Tier 4 holds longer. In these twins the point where a carried state
   loses the answer lies between about 1.4 and 2.1 times the gap. Where the answer depends on the
   coordinate alone it comes earlier. Run B measures it in Gemma at 0.25 to 1.5 of the gap. The bars
   are in `docs/lm/2026-12-18_noise_runs_bars.md` on the working branch of #251.
4. The unit of Chen 2021's s in the row is corrected. The fit gives s in the model's own unit, where
   the stable points sit at -1 and 1, as the fit report on the working branch of #251 states, and
   not in noise units. The value is unchanged.

Recorded under D-473 to D-476:

1. Run B adds a row for each injected size (D-466 item 4). At every size from 0.25 to 3 of the gap
   the share of a push left at layer 23 stays near 0.85, so the derived return rate stays near 0.02
   per layer, as with no noise. The state is carried at every size and does not return (D-475 item
   1).
2. At each of these sizes a state is held and sets the answer. The margin falls from 0.195 at 0.25
   of the gap to 0.085 (0.045 to 0.125) at 1.5. With noise equal to the gap it is 0.107 (0.066 to
   0.149). The answers stop clearing tier 3's bar between 0.5 and 0.75 of the gap, which brackets
   the mouse's 0.73.
3. The margin sits below the twins' prediction at every size above 0.25, recorded as a limit of the
   twins (D-475 item 1). At 0.75 of the gap the twins gave 0.168 and run B measured 0.125 (D-473
   item 4).
4. Two further sizes, 2 and 3 of the gap, ran on mains as description only, with no bar and no
   verdict (D-475 item 3, D-476 item 1). About 0.84 of a push is left at layer 23 at both. The
   margin is 0.075 (0.037 to 0.113) and 0.055 (0.017 to 0.093), and the removal still costs more
   than a random move, so the margin's zero lies beyond the sweep, which ends at 3 times the gap
   (D-476 items 2 and 3).
5. The twins' range of 1.4 to 2.1 times the gap, in item 3 of the list settled by D-468, rests on
   tier 3 and is not the margin's zero. By tier 3 the measured answers stop clearing the bar between
   0.5 and 0.75 of the gap, earlier than the twins, and the twins' margin is higher than measured at
   every size above 0.25. This is recorded as a limit of the twins' noise model, with the proposal,
   not a finding, that the chain loses more of its margin to injected noise than the random-walk
   accumulation the twins assumed, while the share of a push it carries, about 0.84, does not
   change with the noise (D-476 item 2).
6. Run B took 3 hours 48 minutes against 2 hours 35 minutes estimated, 3 hours 28 minutes of it off
   mains (D-475 item 5). Sizes 2 and 3 took 55.6 minutes on mains. The report is
   `reports/lm/wait_axes/run_b.md` on the working branch of #251.

Readings of q that are Claude's and open to change:

1. What is left is q times the state's value before the light. The state outside the node could also
   be a fixed input that does not depend on where the state was.
2. One side holds half of the node's part. A larger part on one side would be a sixth number.
3. Light that leaves some activity in the node looks the same in behaviour as a larger q. In 000363
   7.7% of ALM's activity is left under the light. The circuit estimate should therefore also read
   what is left in ALM itself.
4. How the readings from several areas combine into one q is not settled. It needs a rule before
   any area outside ALM is read (D-436 item 4).
