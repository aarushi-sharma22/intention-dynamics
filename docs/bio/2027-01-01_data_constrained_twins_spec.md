# Data-constrained twins of the animals, a specification

Status: written on 1 January 2027 under item 2 of Aarushi's queue of that day on noisy networks
and data-constrained twins. It is a specification only. Nothing of it has been fitted or run, no
held-out half is opened, and it stopped for a ruling, given as D-524 item 2 in section 10.

## 1. What a twin is for

A twin is a recurrent network whose units are an animal's recorded units, fitted to that animal's
read half, in the data-constrained form of Perich and colleagues 2020 (doi
10.1101/2020.12.18.423348), with the connectivity held to a low rank as in Valente, Pillow and
Ostojic 2022 (doi 10.52202/068431-1748). A twin that reproduces the readings the animal has makes a
prediction of a reading the animal lacks. For the mouse that is the return after a push. For the
monkey it is the cost of removing the state, which sits beside the two published inactivation
results of D-506 item three. Every prediction is labelled "model prediction, validated on k
readings" in the evidence table, and no prediction is a reading of the animal.

## 2. The data

1. Mouse: Chen 2021's read half, the rows D-443 read, `reading.chen_rows` through the loaders that
   lock every held-out, reserve and score-half trial. Its no-push trials are the undisturbed
   trials, with no photostimulation. There are 135 sessions from 39 mice, a median of 242 trials a
   session.
2. Monkey: monkey W's read half, its 10 sessions, the trials without current only, completed and
   correct, as the monkey rules read them (docs/bio/2026-12-20_monkey_rules.md). That is about 28
   to 48 trials a session over four targets.
3. One twin per animal. For W, one twin across its 10 sessions, since the Utah array's electrodes
   are the same from day to day: each electrode used in all 10 sessions is one unit of the twin,
   and each session's trials are that session's. For a mouse, whose probe's units differ from
   session to session, the twin is fitted to the mouse's session with the most units, and its other
   sessions are not used. That gives 39 mouse twins and one monkey twin.

## 3. The twin's form

1. The units follow the task networks' equation, h(t+1) = (1 minus g) h(t) + g softplus(x(t)),
   with g = 0.2 and a step of 25 ms, where x(t) = m n^T h(t) / N + W_in u(t) + b + noise. m and n
   are N by R, so the recurrent connectivity has rank R, and the private noise on each unit has one
   standard deviation sigma for the whole twin.
2. Each unit's rate is its state times a gain plus an offset, one of each per unit, so a model unit
   can meet its recorded unit's range.
3. Inputs: for the mouse, the instructed side during the sample and the go cue. For the monkey, the
   target's angle as a sine and cosine pair while it shows and the fixation point's offset.
4. The rank R is chosen from 1 to 4 on the check trials of section 5, as the smallest whose check
   fit lies within 0.02 of the best, and recorded before any validation reading is made.

## 4. The units fitted and the fit objective

1. Mouse: the session's units as the analysis set keeps them (`analysis_set.recording`), rates in
   50 ms bins from the sample's start to 0.5 s after the go cue. Monkey: spike counts in 50 ms bins
   on each electrode, in square roots as the monkey rules take them, from the target's onset to
   0.3 s after the go cue.
2. The objective has two parts, each unit z-scored on the fit trials. The first is the squared error
   between the model's and the recorded condition means, the condition being the instructed side and
   the outcome for the mouse and the target for the monkey. The second is the squared error between
   the model's and the recorded variance across trials, bin by bin, in the delay or the wait, so
   that sigma and the dynamics meet the trial to trial spread unit by unit. Neither part reads a
   unit's position along the animal's line, and neither reads k or s.
3. Adam at a rate of 0.001, 3,000 steps, the two parts weighted equally, a penalty of 1e-4 on the
   squares of m and n, backpropagation through the whole trial, and the noise drawn fresh at each
   step on seed 20270111.

## 5. The check trials of the read half

Each session's no-push trials are dealt once, before any fit, into fit trials, four fifths, and
check trials, one fifth, within each condition on seed 20270112. The twin is fitted on the fit
trials only. Its fit is checked on the check trials as the share of the variance of the condition
means it explains, and a twin explaining less than 0.5 is recorded as not fitted and makes no
reading or prediction.

## 6. The validation bar, written before any fit

Each twin is run on its own session's trial counts, with fresh noise, and read with the animal's
own readings. A twin passes only where every one of its readings lies inside the animal's interval.

1. Mouse, the line. The share of the twin's trials told right by the session's axis at the delay's
   end, less one half, lies inside the same share's 95% interval on the animal's check trials.
2. Mouse, the wandering rate. A single session gives no readable k, so the 39 twins are read
   together as D-443 read the 135 sessions, one simulated session for each twin with its session's
   counts, pooled by the forward model with 1,000 resamples over twins. The pooled k lies inside
   D-443's 1.47 to 6.10 per second and the pooled s inside its 0.99 to 1.27. If the pool fails, no
   mouse twin makes a prediction.
3. Mouse, the removal cost. The twin's cost when its units are silenced as the light silences ALM
   lies inside Chen 2021's own drive share for that removal (D-400, D-524): 0.503 (0.350 to 0.656)
   on the standard mapping and 0.442 (0.289 to 0.594) on the reversed mappings, both ALM, scored on
   Chen's held-out half. DANDI 000363's and Inagaki 2019's shares are described beside it. If the
   drive share's form cannot be compared with the twin's cost, that is reported before the fit.
4. Monkey, the line. The share of the twin's trials told right on each pair's line at the end of
   the wait, less one half, lies inside W's interval on its read half (tier 1 of the monkey rules).
5. Monkey, the wandering. W's k is not readable (D-513), so the twin's s from (b)'s fit lies inside
   W's s interval on its read half, 0.08 to 0.97 per root second about 0.685.

## 7. The predictions

1. Mouse. The return after a push of 1, 2 and 3 noise units at the middle of the delay, the push
   being an input along the session's axis for 150 ms, sized so that the mean displacement at its
   end is that many noise units, a noise unit being the spread across trials of one side at that
   time. The reading is the share left at the go cue, read as (c) and (d) read the networks' push,
   and called returned or carried. Each passing twin's prediction is given, and their mean with its
   95% t interval over twins.
2. Monkey. The cost of removing the state: the twin's units silenced from the target's end to the
   go cue, a quarter, a half and all of them in the networks' order of removal, the cost being the
   fall in the share of trials told right on each pair's line at the go cue. It is reported beside
   the two published inactivation results of D-506 item three.

## 8. Twins of the twin, before any real fit

A population of the read half's size is simulated from a known network: for the mouse, 60 units,
the median session's trial counts and a two-well state along one direction with a push return
planted at each of Chen's 1.47, 3.38 and 6.10 per second and a stay. For the monkey it has 70 units
and W's trial counts, with the same four plants. A twin is fitted to each population exactly as
section 4 fits the animals, and its predicted push return is read as section 7 reads it. Ten
populations a plant. Recovery is the share whose share left at the go cue lies within a factor of
1.5 of the planted one, and whose call is right, with 80% as the bar for each plant. The recovery
is reported before any real fit, and a failed plant is reported and stops the real fit.

## 9. Memory and time on the Mac

A mouse twin has about 60 units and 200 fit trials of about 160 steps, so a forward pass holds
about 2 million numbers and backpropagation stays under 1 GB. A fit of 3,000 steps takes about 1
minute on the CPU, and a rank choice four fits. The 39 mouse twins and the monkey's take about 3
hours with their rank choices, the 80 fits of section 8 about 1.5 hours, and the readings of the
twins, (b) with its flat and recovery twins among them, about 2.5 hours. About 7 hours in all, on
mains, in blocks under 4 hours. These figures are estimates from the task networks' step times and
are measured on one fit before any run.

## 10. The ruling on the points, D-524 item 2

1. One twin per mouse, from its largest session.
2. k is validated pooled over the twins.
3. The removal bar is Chen's own drive share (D-400), with DANDI 000363 and Inagaki 2019 described
   beside it, as section 6 item 3 now has it. The first version of this section said wrongly that
   the ledger's removal hits were scored on 000363 and Inagaki cells and not on Chen 2021. D-400's
   score report gives two of them to Chen's both ALM cells.
4. The check share of 0.5 and the ranks 1 to 4 stand, the rank chosen by the held-out fit and
   recorded before any reading.
5. The twins run after item 1 of the queue, the noisy networks.
