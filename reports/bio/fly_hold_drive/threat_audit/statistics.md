# Threat audit, statistics and the trivial pass

Reviewer with fresh context, 11 December 2026, documents and code only. Nothing was run, no data
file opened. Files read: `prereg/bio_fly_hold_drive.md`, `scripts/bio/fly_hold_drive.py`,
`scripts/bio/scout_mussellspires2024_step4.py`, `docs/bio/2026-12-11_d374_hold_drive_law_spec.md`,
ledger rows D-266, D-267, D-275, D-282, D-283, D-286, D-287, D-298, D-300, D-356, D-368, D-374 to
D-382, `docs/bio/scouting_mussellspires2024.md` sections 4a to 4d,
`reports/bio/hold_drive_law/phase1/fly.md`, `reports/bio/fly_hold_drive/draft/numbers_summary.json`,
`prereg/bio_fly_dark_holding.md`.

The short version. The draft cannot fail the law. The only falsifiable number it produces is the
ordering of two hold shares, and that ordering was read in full three weeks before the law was
written (D-266, D-267, D-275). The goal's high hold share is indistinguishable, by the draft's own
intervals, from the hold share of a state nothing pushed. The positive control is the law's own
prediction. The negative controls cannot fail by construction. The drive share has one point, is a
lower bound, and has no reading, so the drive axis carries nothing. The ordering's pass rests on a
gap of 0.018 between two percentile bootstrap intervals from 9 and 15 flies, which is about one
Monte Carlo standard error of the quantile.

## Threats

S1. The goal's hold share is a measurement of insensitivity to the bar, not of holding. The hold
share is 1 minus displacement over 90°, and the goal does not follow the bar in closed loop either
(gain 0.11, interval 0.09 to 0.13). Under D-376 the denominator is "the change the original input of
the same strength caused in that state". For the goal that change is about 0.11 times 90°, about
10°, and the goal's measured displacement under the jump is 0.13 times 90°, about 11°, so on
D-376's own definition the goal's follow share is about 1.1 and its hold share about 0. The draft
removes this reading by the rule that the alternative denominator is reported only where the gain
is at least 0.2. A false pass: any state that ignores the bar in every regime gets hold near 1 by
the 90° denominator, so "the goal sits highest on hold" is a statement about which state is coupled
to the scene, which the authors established when they named FC2 the goal. Check, from documents:
phase 1's own caveat in `reports/bio/hold_drive_law/phase1/fly.md`. Check, on the read data: report
the hold share under both denominators for both states in one table, with the law's verdict under
each, and declare in advance which denominator the law is tested on and why. If it is the 90°
denominator, the protocol must say that the hold share then measures coupling to the scene and
that the goal's placement follows from the authors' definition of the goal.

S2. GAIN_MIN of 0.2 sits between the two measured gains, 0.11 and 0.67, and the gain of 0.12 was
read on 30 November (D-275), before the protocol was written. The threshold removes exactly the
reading that would break the law for the goal and keeps the one that does not. A design parameter
chosen after the result, in the false pass direction. Check, from documents: D-275's text and the
protocol's date. Check, on the read data: a sensitivity scan of GAIN_MIN over 0.05 to 0.5 with the
verdict at each value, and a declaration of GAIN_MIN with a reason independent of the two gains,
or its removal.

S3. The recipe has no admission test, and on the draft's own numbers the goal fails one. The goal's
real follow share is 0.13 (0.05 to 0.20) and its shuffled-label follow share is 0.04 (0.02 the
other way to 0.13). The intervals overlap. The goal's real hold interval (0.80 to 0.96) overlaps
its shuffled hold interval (0.87 to 1.02). So the goal's hold share cannot be told, by the draft's
own interval rule, from the hold share of the same state when nothing happened. The protocol hides
this by declaring the shuffled hold share "no reading". A false pass: a hold share of 0.87 for a
state that the input may not have moved at all is not evidence of holding. Check, on the read
data: per fly, the real follow share less the sham follow share on the same fly, bootstrap over
flies, and the admission rule that a state enters the hold plot only when this interval lies above
0. The same per-fly comparison in counts, the share of jumps on which the state moved beyond its
band, real against sham (the scout found 75% against 56% for FC2 and 91% against 54% for EPG). If
the goal fails admission, its hold share is reported as not measurable, and the fly's law test is
empty. Check, by twin (twin_nothing_moves): a state with planted follow 0, the FC2 deposit's read
noise (49 deg²), floor (34% unreadable), drift (11.5° per root second), 5.03 Hz, 15 flies with the
deposit's recordings and jumps per fly, 1,000 datasets. A null. A false hit is a dataset where the
state is admitted and placed on the plot with hold above 0.8. Fails if the false hit interval's
upper end is above 10% (D-298, D-300).

S4. The negative controls cannot fail by construction. The floor is the 95th percentile of the
amplitude under a per-frame random column order, and the random axis is one fixed random column
order, so about 5% of its frames pass the floor, and a jump needs two readable frames in each of
two windows of about 5 frames. The expected readable count is near 0, and 3 of 80 and 0 of 135 is
what came out. A negative control that cannot be read cannot behave or misbehave, and D-377's
"neither should place high" is satisfied by absence. The shuffled label control is worse: it gives
hold near 1 by construction (1.04 and 0.96), that is, it places highest, and the draft's answer is
to declare it unreadable as a hold share. The controls add no information, and D-377 requires both
to "behave". Check, from documents: the scout's floor (`scout_mussellspires2024_step4.py`,
`recording`) against the random axis in `fly_hold_drive.py` (`load`). Check, on the read data: a
random axis that is readable, for instance the population vector of the 16 columns in a random
order with its own floor computed from a second random order, so the floor and the axis are not the
same thing. Then the random axis gives a follow near 0 and a hold near 1 and the admission test of
S3 is what keeps it off the plot, which is the honest shape of a negative control here: it must be
excluded by the admission test, not by the floor. Report the admission result for the random axis,
the shuffled labels, the compass and the goal in one table.

S5. The positive control is the law's prediction. D-377's positive control is "the goal above the
compass on hold". The draft's pass sentence says the same thing. One number is both the control
and the finding, and its pass was known from D-266 before the law existed. Check, on the read data:
a positive control whose answer is fixed without the law. For the hold pipeline, run the bar
position itself through `follow_of` as a state (the bar jumps 90° by the stimulus, so its follow
share must read 1.0 after settling, which checks the windows, the settle rule, the sign convention
and the 60° bar rule). For the drive pipeline, run the heading itself as the "state" with the
heading as the action (share must be 1). Check, by twin: a planted state that follows 1.0 of the
jump with the EPG deposit's noise must read 1.0 within its interval in at least 80% of 1,000
datasets.

S6. The ordering's pass rests on a gap of 0.018 between two percentile bootstrap intervals from 9
and 15 flies, at 1,000 resamples. The EPG hold upper end is 0.786, the FC2 hold lower end is 0.804.
With the EPG bootstrap distribution's spread of about 0.13, the Monte Carlo standard error of its
97.5th percentile at 1,000 draws is about 0.01, so another seed flips the "control" with a
probability of a few percent to ten percent. The pass is seed dependent, and the one rng is shared
sequentially by every number, so any fix changes every interval's Monte Carlo noise. Check, on the
read data: rerun the bootstrap at 10,000 or more resamples and with 20 different seeds, reporting
how many seeds give non-overlap. Give each number its own seed by hashing its name.

S7. The protocol never says what "the interval lies above" means or what "narrow enough to order
the states" needs. Two rules are possible: non-overlap of two 95% intervals, which needs a
difference above 1.96 times the sum of the two standard errors (about 0.33 here, with SE 0.13 and
0.04), or a difference interval excluding 0, which needs about 0.27. The observed difference is
0.35, so the verdict depends on which rule is read into the text. Check, from documents: the
protocol must name the rule, and the rule should be the interval of the difference of the two hold
shares, resampling flies within each population, with its lower end above 0, and a minimum
detectable difference declared and tested by twin (S8).

S8. Power to order two states 0.3 apart is likely under 80% at 9 and 15 flies with the compass's
per-fly spread. The compass's interval half width is 0.25, so its standard error is about 0.13 and
its per-fly standard deviation about 0.38 (the scout read per-fly compass movements from 1° the
wrong way to 107°). Under the non-overlap rule the power at a true difference of 0.3 is roughly
50%. Under the difference rule roughly 60 to 65%. The draft's pass is lucky, not powered, and a
rerun after the one round of fixes could lose it for noise reasons, which would then be read as a
fail of the law. Check, by twin (twin_order): two twin populations, 9 flies with the EPG deposit's
read noise (145 deg²), 6% unreadable, drift 27° per root second, 1 to 3 recordings of 10 jumps,
and 15 flies with the FC2 deposit's values, each state following a planted share of the jump with
the compass's lag (settle 1.0 s), per-fly shares drawn around the planted mean with the observed
per-fly spread, 1,000 datasets per arm. Arms: planted shares (0.2, 0.5) and (0.13, 0.49) for power,
judged against the 80% bar under the ordering rule of S7. Arms (0.35, 0.35) and (0.5, 0.5) as nulls
for the false order rate in the law's direction, a false hit being a dataset ordered goal above
compass, failing if the upper end is above 10% (D-298). A second pair of arms at 15 and 15 flies
and at 30 and 30 to report what sample would be needed.

S9. The mean over flies of fly means weights a fly with 2 readable jumps the same as a fly with 15,
and no minimum count is set for reporting an interval. The random axis's EPG hold interval came
from 2 flies and 3 jumps, and the code reports it anyway (0.95 to 1.41). Check, on the read data:
the readable jump count per fly for each state and the hold share recomputed with flies under 4
readable jumps dropped, and a declared minimum (flies and jumps) under which a number is "not
measurable". The twin of S8 carries the deposit's per-fly counts, so it tests this too.

S10. The compass's draft follow share (0.49) is 0.2 below the scout's read of the same data (0.69,
62° of 90°, D-267), and the fit half's own median curve plateaus at 63°, about 0.70. The measure
half's mean of fly means reads 0.49. The gap says the estimator is fragile: median over jumps
against mean over fly means, and the fit against the measure half, differ by 0.2 on a quantity
whose ordering margin is 0.02. A different estimator moves the compass's hold from 0.52 to 0.31,
and the choice of estimator is not argued in the protocol. Check, on the read data: the compass's
follow under four estimators (mean of fly means, median of fly medians, pooled mean over jumps,
pooled median), on each half and on both halves, in one table, with the ordering's verdict under
each.

S11. The code reads EPG by the population vector, not the Fourier phase, against the protocol's
text and D-267's ruling. `recording` in the scout sets the phase by `pva` for both lines and stores
the Fourier phase only as `authors_phase`, and `fly_hold_drive.py` reads `r["phase"]` everywhere.
The scout found the vector understates the jump movement in some flies (fly 5, 84° against 107°)
and reads the heading worse (fly 8, correlation 0.39 against 0.86). A wrong number, and the error
raises the compass's hold share, which shrinks the ordering gap. Check, from documents: the two
files and D-267. Check, on the read data: the compass's hold on the Fourier phase beside the
vector's.

S12. Readability selects jumps by the state's own amplitude, and a bump that dims while it moves
leaves only the jumps on which it did not move. FC2 loses 34% of frames under the floor (17% to
64% per recording) and 43 of 135 measure-half jumps are unreadable. If low amplitude and movement
go together, the readable jumps are the ones the bump sat still on, and the goal's hold share is
inflated. A false pass. Check, on the read data: the goal's follow share on jumps split by the
pre-jump amplitude's tercile and by whether the post-jump window had 2, 3 or more readable frames.
Check, by twin (twin_faint_when_moving): a state following 0.5 of the jump whose amplitude falls
below the floor on frames where it is moving faster than 30° a frame, with the FC2 deposit's noise
and floor, 1,000 datasets. A null for the ordering: with both states planted at 0.5 and one of them
faint when moving, the false order rate must have an upper end under 10%.

S13. The drive share's chance rescaling is unstable and carries no uncertainty from chance.
`rescale` uses the point estimate of chance (0.07 from sham windows, interval 0.11 the other way to
0.26), divides by (1 minus chance), returns NaN only at chance of 1 or above, and with the random
axis's sham chance at 0.41 (0.07 to 0.76) the factor runs from 1.08 to 4.2 across the chance's own
interval. The second chance estimate, from the control flies, is negative (0.17 the other way), and
a negative chance raises the drive share. A chance below 0 is noise, not a rate, and the code lets
it inflate the number. Check, on the read data: a joint bootstrap over flies that resamples the
same flies for the numerator and the sham chance, chance clipped at 0 from below, and a rule that
chance above 0.8 makes the drive share not measurable. Check, from documents: D-376's "rescaled so
that chance is 0" presumes a chance in (0, 1), which the signed mean of ratios in `drive_of` does
not give.

S14. The heading share is a signed mean of per-light ratios with denominators as small as 45°
(APART_DEG) and a numerator whose no-effect noise is 40° to 60°. The heading's change variance is
1,600 to 1,800 deg² at 3 to 21 s in the FC2 flies (scout 4b), so under no effect a single light's
ratio spreads about plus or minus 1, and the mean over lights is dominated by small-denominator
lights. Seed threat 1 in the drive number. The draft's own classed intervals show it: 0.21 the
other way to 0.65 on 93 lights in 12 flies, and 0.02 to 1.15 when the random axis changes only
which lights are classed. A number that moves from 0.23 to 0.58 by a change of subset cannot order
anything. Check, on the read data: the ratio of sums (sum of signed heading changes over sum of
site distances) and the share of lights whose heading moved within the band of the site, each with
its sham, beside the mean of ratios. Check, by twin (twin_drive_power): the heading following the
site by a planted 0.3 and 0.5 after 5 s, with the deposit's heading drift and spontaneous goal
changes at 4.4 a minute (D-282), 16 flies with 150 measure-half lights, sham chance read the same
way, 1,000 datasets. Power is the share of datasets whose rescaled interval lies above 0, bar 80%.
A null arm at planted 0, the false hit rate judged under D-298.

S15. The took count is 0 by readability, not by biology, and the design can never produce a drive
share. Of 150 measure-half lights, 93 were classed and 9 had a readable landing in 3 frames at 3.36
Hz, 0.9 s, in flies that are 87% under the floor between lights (scout 4a). The numerator of the
drive share is structurally empty, and the "lower bound" label is attached to a number that does
not exist. The took rule has never been shown to detect a push that took. Check, by twin
(twin_took_power): a bump that moves to the site under the light and stays there for 10 s, with the
CsChrimson flies' readability (87% unreadable, amplitude 0.16 to 0.24 between lights), the fitted
decay (2 frames) and light fluorescence on the lit columns, 16 flies, 1,000 datasets. The power is
the share of datasets with at least 10 took lights. If under 80%, the drive share is declared not
measurable in this deposit before any fix, and the fix's landing window is set from this twin, not
from the data.

S16. The decay time's 3-frame landing window cannot separate "returned within 0.6 s" from "never
moved", and a return within the decay time is a real push that the rule throws away. The scout
found a median return settle of 2.1 s (1.5 to 3.1) at site A, read on the first clean frames, and
94% return within the gap. The draft's 9 readable landings all sit at the pre-light goal. In the
false fail direction for drive, a push that took and was repaired fast is scored as no push. The
draft and the scout also disagree on the first frame's amplitude (1.24 against 0.73 of the
pre-light amplitude), which must be reconciled before either reading of the return is used. Check,
by twin (twin_return_fast): a bump pushed to the site that returns to the old goal with time
constants 0.3, 0.6, 1.2 and 2.4 s after the light's end, with the lit columns' fluorescence decaying
at the fitted rate and at 1.5 and 2 times it (D-368's rule), 1,000 datasets each. Report the took
rate as a function of the return time constant. Check, by twin (twin_light_only, D-356's failed
push): the bump stays, the light adds fluorescence at the lit columns that decays, a null for the
took rule, failing if the false took rate's upper end is above 10%.

S17. The sham windows for the lights read their "pre-light goal" inside the previous light's
return period. A sham is the light's label moved 35 s earlier, so its 20 s pre-window runs from 55
to 35 s before the real onset, which starts 5 s after the previous light ended, inside the stretch
the scout's read noise rule excludes (30 s after a light). The chance estimate's pre-goal and
pre-heading are read on frames the protocol elsewhere calls contaminated, so chance is biased in an
unknown direction, and the rescale of S13 passes the bias into the drive share. Check, on the read
data: the chance recomputed with the sham placed so its pre-window starts at least 30 s after the
previous light's end, and the two chance values reported side by side. For the jumps, count how
many sham windows (35 s before each jump) fall within 12 s of any real jump, since `follow_of` sets
the label check true for every sham without checking.

S18. The took subset and the chance subset are selected by different rules. The numerator is the
heading share on took lights (a readable landing in the band and an amplitude in the pre-light
range), the chance is the heading share on all classed sham windows. A readable landing marks a
fly that was walking steadily with a bright bump, and such flies may follow a site more or less
than the average fly for reasons that are not the push. Check, on the read data: the chance
recomputed on sham windows that pass the same readability rule at the sham's landing time, and the
heading share on classed lights with and without a readable landing, in the CsChrimson and the
control flies.

S19. The hold share can exceed 1 and then "sits highest". A state that moves against the jump gets
follow below 0 and hold above 1 (the random axis at 1.18, the shuffled compass at 1.04), and
nothing in the protocol says how the ordering treats a hold above 1. A noise state can top the
plot, and with the admission test of S3 absent, a false "highest" is available to any state.
Check, from documents: the protocol should state that hold is clipped to [0, 1] for the plot, that
the raw follow is the reported number, and that a state is admitted only under S3.

S20. The drive axis has one point, a lower bound, with no reading, so "drive rises with hold" is
untestable in the fly and the law here is only "goal hold above compass hold". A lower bound cannot
sit low, so the goal cannot fail on drive, and the compass has no light so it has no drive at all.
The plot has two points on the hold axis and nothing on the drive axis, and the pass template reads
as if two numbers had passed. Check, from documents: the protocol must say in the law section that
the fly tests the ordering on hold alone, that drive is reported and not tested, and that a high
hold with no drive (the law's riskiest case) is not observable in this deposit, which answers seed
threat 9 for the fly.

S21. Every ingredient of the result was read before the law was written, and the fit half and
measure half split does not repair this. D-266 and D-267 (25 November) read the FC2 and EPG
movement on every jump and at sham onsets, D-275 (30 November) read the gain of 0.12 and named the
FC2 follow 0.12 a measured row, D-282 scanned the FC2 goal changes on the same recordings, D-287
read the dwell, and the law was written on 11 December with the fly as its supporting case (D-379
says so). The odd and even halves keep fitted parameters out of the measure half, but the design
choices (the 90° denominator, GAIN_MIN, the 60° bar rule, APART_DEG, the 3-frame landing,
DECAY_TOL) were set with the measure half's results known from the scout. Seed threat 7 in its
sharpest form. The fly cannot test the law. It can illustrate the recipe. Check, from documents: the
rows above. The protocol's status line should say the fly's hold ordering was known before the law
and that this document is a rehearsal of the recipe and not a test of the law, and the verdict rule
should be read as a verdict on the recipe's measurability only, which is what D-377's phase 4
wording says.

S22. Seed threat 1 in the hold number: MIN_FRAMES of 2 lets through reads of 2 frames in windows of
5, and the per-jump follow noise for the compass is about 0.4 of the jump. The compass's read
noise is 145 deg² and its drift over the 1.5 s between the two windows' centres about 1,500 deg²,
so one jump's displacement has a standard deviation near 40°, 0.43 as a share. The denominator is
a constant 90°, so the ratio is not inflated by a noisy denominator, but a fly with 2 readable
jumps has a follow standard error of 0.3, and 2-frame windows double the read noise's part. Check,
on the read data: the compass's follow with MIN_FRAMES at 2, 3 and 4 and the per-fly spread at
each. The twin of S8 at the deposit's frame rate and floor measures the spread the instrument alone
produces, which should be reported against the observed per-fly spread, the excess being biology.

S23. The two states are in different flies and different lines, so the ordering is a population
comparison carrying every between-line difference, and the bootstrap over flies within each
population does not touch that. FC2 flies split 9 with sytGCaMP7f and 6 with GCaMP7f. Check, on
the read data: the FC2 hold share by indicator, and the compass's hold on the Fourier phase (S11),
each with its interval, as a consistency table. No fly carries both states, so this cannot be
repaired, only reported.

S24. The behaviour's own goal changes run at the rate of the lights. D-282 found 4.4 goal changes a
minute, so a 25 s action window holds about two spontaneous changes, and the 20 s pre-window's
"pre-light heading" is a circular mean over possibly two goals. The sham chance carries this, but
the drive signal competes with a background of the same size as the effect looked for, which is
seed threat 6. The drive share's interval cannot narrow below about plus or minus 0.4 with 150
lights, so "narrow enough to order" fails for drive regardless of took. Check, on the read data:
the distribution of the heading's 25 s change on the unlit FC2 recordings at random onsets, as the
no-light width of the heading share's numerator. Check, by twin: S14's twin_drive_power with and
without spontaneous goal changes.

S25. The shuffled label control for the jumps is not a shuffle. Each label is moved 35 s earlier, a
fixed shift, so it tests one sham time per jump rather than the distribution of sham follow shares.
The sham interval is the only no-input reference for the admission test of S3, and one fixed shift
makes it narrower or wider than the truth by luck. Check, on the read data: sham onsets at 10
shifts between 20 and 60 s before each jump, excluding any that fall within 12 s of a real jump,
the sham follow share's distribution over shifts reported with the real follow share's place in it.

## The ten seed threats in this area

Seed 1 (ratio of noisy changes, small denominators). Applies. Not to the hold share's primary
denominator, which is the constant 90°, but to the alternative denominator (the gain, 0.11 for the
goal), to the 2-frame windows (S22), and sharply to the drive share, whose per-light denominator
is the site's distance from the pre-light heading, as small as 45°, with a numerator noise of 40°
to 60° (S14).

Seed 2 (conflicting input weaker or stronger than the original). Applies through S1: for the goal
the original input is not in the task and the 90° stands in. The goal's follow share under D-376's
own denominator would be about 1.1.

Seed 3 (axis chosen on the same trials). Mostly does not apply, the axes are anatomical. Two small
leaks: the floor (95th percentile of shuffled amplitudes) and F0 (the lowest 5% of frames) are
computed on the whole recording including the measure half. They do not favour the labelled state.
Check: state it in the protocol.

Seed 4 (lag, early read, light fluorescence). Applies to the drive share through S15 and S16. The
settle rule handles the compass's lag within the 2 s open loop (the fit half's median plateaus at
63° from 1.0 s).

Seed 5 (silencing spreads or is repaired). Applies as the lower bound and the fast return (S16,
S20). The light covers 4 to 7 of 16 columns, a quarter to nearly half the ring.

Seed 6 (behaviour at ceiling or chance). Applies (S24): the fly's spontaneous goal changes run at
about two per action window.

Seed 7 (states picked after seeing which fit). Applies in two ways. The states were not picked
from a larger set after seeing results, there being only two recorded and the PFL3 folders deleted
on 26 November for storage reasons, before the law. But the ordering of those two was known from
D-266 and D-275 before the law was written on 11 December, so the law's fly case was fitted to a
known result, and the design parameters that keep the goal's hold high (S1, S2) were set with that
knowledge. D-379 concedes "supported by held data in the fly" rather than tested. Check: S21.

Seed 8 (the law holds trivially when behaviour is hard to move). Applies and goes further. In the
fly the behaviour was never shown to move (took 0), so the law's pass rests on hold alone, and hold
passes trivially because the goal is by the authors' definition the state that does not follow the
bar and the compass is by anatomy the state that does. Check: S1, S3, S5, and the last section.

Seed 9 (a state that lasts without being used would hold and not drive). Applies and is
unobservable here. Such a state would be the law's counter-example, and in this deposit no state
has a readable drive share and the random axis is unreadable by construction (S4, S20). The held
fly data cannot show such a state. The protocol should say so.

Seed 10 (digitised figures). Does not apply, every number is computed from the files. The only
figure-derived claim is the authors' 166° heading shift quoted for the goal label, which is used
for the label and not as a number.

## What a null and a false hit are here

For the hold ordering, the null is two states that follow the same share of the jump (S8's
equal-share arms), and a false hit is a dataset ordered goal above compass by the declared rule.
For the admission, the null is a state nothing moves (S3's twin), and a false hit is that state
admitted and placed above 0.8. For the took rule, the null is D-356's failed push with the light's
fluorescence only (S16), and a false hit is a took. For the drive share, the null is a heading
unrelated to the site with the deposit's drift and goal changes (S14's planted 0 arm), and a false
hit is a rescaled interval above 0. Each is judged under D-298 and D-300. Power arms are judged
against 80%.

## What would have broken the law here

For the fly the law would have broken if the compass had held at or above the goal, that is, if
the compass's follow share had come out at or below the goal's (about 0.13) or the goal's at or
above the compass's (about 0.5 to 0.7), or if a readable state had held and driven nothing, or if
the goal had driven the heading less than chance. None of these could come out of this design. The
compass's follow under a 90° open-loop jump is the scene driving the compass, which is what the
compass is, and the authors reported it (ED Fig 3e) and the scout reproduced it (D-267) before the
law existed. The goal's follow is near 0 because the authors named FC2 the goal on the ground that
it does not follow the bar, and the 90° denominator with the 0.2 gain rule locks that in (S1, S2).
The drive share is a lower bound that cannot sit low, has one point, and has no reading because
the took count is 0 by readability (S15, S20), so no drive result could break anything. A holding
state that drives nothing is unobservable, the random axis being unreadable by construction (S4).
The one place the draft could have failed is the Monte Carlo gap of 0.018 between two bootstrap
intervals (S6), and that would have been a fail by noise and not by biology. So the draft design
could not have produced a result that breaks the law, and the honest verdict under D-377 is that
the fly's hold ordering is a known fact restated, the drive share is not measurable in this deposit
by this recipe, and the fly is a rehearsal of the recipe's mechanics and not a test of the law.
