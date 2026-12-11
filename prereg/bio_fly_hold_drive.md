# The hold and drive law on the fly: Mussells Pires 2024, read data only

Status: draft for the threat audit (D-381, phases 2 to 4 of D-377). Not registered. Every number
here is exploratory and in sample, read on data read before (D-266, D-267, D-275). Nothing in this
protocol opens unseen data.

## The law and the two numbers (D-374, D-376, D-380)

Across the states of a system, the drive share rises with the hold share, and the state the task
defines as the goal sits highest on both. The hold share is 1 minus the follow share, the change a
conflicting input causes in the state divided by the change the original input of the same
strength caused in that state, both in the waiting period. The drive share is the loss of
goal-matching actions when the state is removed or replaced, divided by how far those actions
stood above chance, or for a replacement the share of actions that follow the new state, rescaled
so chance is 0. A removal the system can repair from another store gives a lower bound.

## The system, its states and its labels, fixed before any number

The system is the walking fly holding a heading to a bar in closed loop, the authors' menotaxis.
The task defines no goal, as the scouting note says (`docs/bio/scouting_mussellspires2024.md`):
the goal is the fly's own, the heading it holds, and the authors read it as the circular mean of
the bar position over a menotaxis bout. Under D-376's rule 2 the goal state is named from the
task's design: the state that carries the held heading, the FC2 bump, whose repositioning by light
moved the heading the flies stabilized by 166° on average, in the paper's words quoted in
`docs/bio/scouting_fly_central_complex.md`. The comparison state is the EPG compass bump, which
carries the fly's current heading. Every recorded state the deposit offers is listed in
`reports/bio/hold_drive_law/phase1/fly.md`: the FC2 columns, the EPG glomeruli, the PFL3 and PEG
cells (never extracted, the zip deleted, left out for that reason), and the behaviour channels. A
third state, a random axis of the same recording, enters as the negative control.

The waiting period, since no fly dataset has a delay: the closed-loop walking between jumps or
lights, the spec's reading (D-377 spec). Both numbers are read inside it.

## The data

Mussells Pires 2024, Zenodo 10145317, CC BY 4.0, the two imaging folders extracted on 25 November
2026. The FC2 flies (15, 27 recordings) and the EPG flies (9, 16 recordings) each hold 10 bar jumps
of 90° a recording, 5 of each sign, 1.99 s of open loop each, in closed loop otherwise and with no
light. The stimulation flies (16 with CsChrimson in FC2, 30 recordings, and 10 controls without,
17 recordings) each hold 10 lights of 30 s a recording, 5 at each of two sites, 60 s apart, no
jumps. The light's power is not in the files. The frame rate is 5.03 Hz in the jump sets and 3.36
Hz in the stimulation set. The FC2 and EPG states are in different flies, and the lights and the
jumps are in different flies, so no fly carries both numbers.

## The read

The phase of each state is the scout's: the population vector of the 16 columns' dF/F0 for FC2,
and the Fourier phase at a period of 8.5 glomeruli for EPG, the authors' own reads
(`scripts/bio/scout_mussellspires2024_step4.py`). A frame is readable when its vector length is
at or above the recording's floor, the 95th percentile of the same frames' lengths with the
columns in a random order, and not under a light. The random axis is the population vector of the
same 16 columns in one fixed random order per recording, with the same floor.

The halves. The odd-numbered jumps and lights of each recording are the fit half, the
even-numbered the measure half. Every fitted quantity comes from the fit half: the settling time,
the decay time, the read noise, the closed-loop gain and the phase-to-bar offset. Every number is
read on the measure half. This meets D-376's rule 1, the phase axes themselves being fixed by
anatomy and not fitted.

The read noise R of each state per fly: half the variance of the phase's lag-1 differences on
readable frames outside every jump and light window. The band is 1.96 times the square root of R.

## The hold share under a bar jump

The conflicting input is the bar jump, 90° either way in open loop for 1.99 s, the scene moved
while the fly's own turning does not move it. The original input of the same strength: the bar
moving 90° under the fly's own turning in closed loop. The denominator is the jump's size, 90°,
the change a state that follows the scene fully would show, which is what the recipe asks of the
compass. Beside it, the alternative denominator is 90° times the state's closed-loop gain, the
state's change per degree of bar change at a lag of 1 s on fit frames outside the jumps while
walking, for bar changes between 20° and 120°. The alternative is reported only where the gain is
at least 0.2, and for the goal it is not, the goal not following the bar in closed loop by
design. That is where seed threat 1 bites, and the table carries it.

Per jump on the measure half: the state's circular mean over readable frames in the second before
the onset, and over readable frames from the settling time to the end of the open loop, 2.0 s. The
displacement is the difference in the jump's direction. The follow share is the displacement over
90°. A jump is readable when both windows hold at least 2 readable frames and the bar moved at
least 60° the labelled way. Per fly the mean over readable jumps, and over flies the mean of the
fly means with a bootstrap interval over flies, 1,000 resamples. The hold share is 1 minus the
follow share, its interval the follow share's reflected. The follow share is reported raw as D-376
asks.

The settling time, so that the compass's lag behind the scene is not read as holding (D-381): on
the fit half, the median displacement in bins of 0.2 s from the onset, and the settling time is
the first bin whose median reaches 90% of the median over the jump's last 0.4 s. The jump is read
from the settling time to its end, inside the open loop, since the closed loop resumes at 2 s and
the fly turns back toward its goal, moving the bar and the compass with it.

## The goal's drive share under light on the goal cells

The replacement is the 30 s light on 4 to 7 FC2 columns in the CsChrimson flies, which wrote the
goal bump at a site 0.69 of the way from the fly's goal in the scout's read at the first frame
after the light. The action is the heading, the bar position in closed loop. The drive share is
the share of the heading that follows the written site, rescaled so chance is 0, and it is a lower
bound under D-376's rule 4 and D-380's third condition, since the compass is intact and the
scout's two readings of the return, a wall at the old goal or the heading rewriting the goal,
cannot be told apart on neural positions.

Per light on the measure half: the pre-light goal is the state's circular mean over readable
frames in the 20 s before the onset, and the pre-light heading the bar's circular mean over walking
samples in the same 20 s. A light is classed when the site is at least 45° from the pre-light goal.
The landing is read after the light is off and its fluorescence has decayed, as the fly prediction
work taught (D-356, D-368): the decay time is the first frame after a light's end at which, on the
fit half, the lit columns' median excess over their pre-light level, as a share of their excess
under the light, is at or under 0.1. The landing is the circular mean over readable frames in the
3 frames from the decay time. The push took when the landing is within the band of the site and
the landing's amplitude lies within the pre-light amplitude's central 95%. A light counts for the
drive share only when the push took.

The action window is the light after its first 5 s, walking samples only, at least 5 s of walking.
The site in the heading's frame is the site less the recording's phase-to-bar offset, the code's
rule on the fit half's inter-light walking frames. The heading share is the heading's change from
the pre-light heading over the site's distance from it. Chance is the same heading share on sham
windows, each light's label moved 35 s earlier into the closed loop before it, on classed sham
windows. The drive share is the mean heading share on took lights less chance, over 1 less chance,
with the interval over flies. The controls without CsChrimson are read the same way and reported
beside, their heading share a second chance estimate.

## The controls

Positive control: the goal sits above the compass on hold, the FC2 hold share's interval above
the EPG hold share's.

Negative controls: the random axis, read on the same recordings with the same rules, for both
numbers, and the same analysis with the jump labels shuffled, each jump's label moved 35 s earlier
into closed loop with no jump. Neither should place high on either number. The shuffled labels
give a follow share near 0 by construction, and so a hold share near 1: a state that nothing
pushed cannot be said to hold. The protocol reports the shuffled follow share and states that the
hold share has no reading without an input that moved the state. The same point applies to the
random axis, which the floor leaves unreadable on nearly every jump: it is not a state the recipe
can read, and it is placed on the plot as unreadable, not as holding.

## What breaks the law here, written before the rerun

The goal low on hold, below the compass. The compass high on hold, at or above the goal. A state
that holds and drives nothing: the random axis would be one if it were readable and held, which is
why its readability is reported. The goal's drive share, being a lower bound, cannot break the law
by sitting low, and the protocol says so.

## The draft numbers, exploratory, run on 11 December 2026 before the threat audit

`scripts/bio/fly_hold_drive.py numbers`, on the measure half, intervals over flies.

| state | settle (fit half) | jumps readable | follow share | hold share | closed-loop gain | follow against the gain |
|---|---|---|---|---|---|---|
| EPG compass | 1.0 s | 64 of 80, 9 flies | 0.49 (0.21 to 0.72) | 0.52 (0.28 to 0.79) | 0.67 (0.59 to 0.76) | 0.72 (0.32 to 1.08), denominator 60° |
| FC2 goal | 0.8 s | 92 of 135, 15 flies | 0.13 (0.05 to 0.20) | 0.87 (0.80 to 0.96) | 0.11 (0.09 to 0.13) | not readable, gain under 0.2 |
| random axis, EPG recordings | | 3 of 80 | unreadable | unreadable | under 0.2 | not readable |
| random axis, FC2 recordings | | 0 of 135 | unreadable | unreadable | under 0.2 | not readable |
| shuffled labels, EPG | | | 0.04 the other way (0.19 the other way to 0.09) | no reading | | |
| shuffled labels, FC2 | | | 0.04 (0.02 the other way to 0.13) | no reading | | |

The positive control holds on the draft: the goal's hold share interval lies above the compass's.

The drive share. The decay time on the fit half is 2 frames, 0.6 s: the lit columns' excess
share is 0.82 at the first frame after the light, 0.20 at the second, and at or under 0 from the
third. On the measure half, 150 lights, 93 classed, only 9 landings are readable in the 3 frames
from the decay time, and every one of the 9 lies 45° to 143° from the site, at the pre-light goal.
No push took, and the drive share has no reading. The scout's first-frame landing, 0.69 of the way
to the site, was read on a frame whose amplitude is 1.24 times the pre-light amplitude, which is
the light's fluorescence, seed threat 4. Two readings are open: the bump returns to the old goal
within the 0.6 s the fluorescence takes to decay, or the first-frame landing was the light and not
the bump. Beside it, without the took rule, the heading share on classed lights is 0.23 (0.21 the
other way to 0.65) in the CsChrimson flies, against 0.07 (0.11 the other way to 0.26) on sham
windows and 0.17 the other way (0.44 the other way to 0.02) in the controls. That number is
described and not the drive share. The readable-frame counts are the limit: the pre-light 20 s
holds a median 7 readable frames of about 67, and the read noise per fly is 128 to 998 square
degrees, a band of 22° to 62°.

## The threat table

Filled by the three reviewers of D-381, merged with D-377's ten seed threats. Each threat names
its check: a planted twin, a control on the read data, or an argument from documents with the
source named.

| id | threat | check | result |
|---|---|---|---|
| T1 | the follow share is a ratio of two noisy changes, small denominators inflate it | | |
| T2 | the conflicting input is weaker or stronger than the original input | | |
| T3 | the reading axis was chosen on the same trials | | |
| T4 | the bump follows the scene with a lag, a read taken too early understates following, and light-evoked fluorescence and its decay can pass for a moved bump | | |
| T5 | silencing spreads beyond the target or is repaired from another store | | |
| T6 | behaviour sits at ceiling or at chance, squeezing the drive share | | |
| T7 | states were picked after seeing which ones fit | | |
| T8 | the law holds trivially when behaviour itself is hard to move | | |
| T9 | a state that lasts without being used would hold and not drive | | |
| T10 | numbers read off published figures carry digitising error and unknown exclusions | | |

## The verdict rule (D-377)

The recipe is ready for registration in the fly only when every threat is checked or excluded,
both controls behave, and each number's interval is narrow enough to order the states. A number
that fails is reported as not measurable in the fly, with the reason. One round of fixes, made all
at once, then the batch rerun once.

## Report templates

Pass: "On Mussells Pires 2024's read data the goal cells hold more than the compass cells under a
90° bar jump, hold shares H_goal (interval) and H_compass (interval), read after settling times
S_goal and S_compass fitted on the other half of the jumps. The goal's drive share under light on
the goal cells is at least D (interval), a lower bound, read on N lights whose push took. The
random axis and the shuffled labels place nowhere. The recipe is ready for registration in the
fly."

Fail: "On Mussells Pires 2024's read data the hold share orders the goal above the compass, H_goal
(interval) against H_compass (interval). The drive share is not measurable in the fly by this
recipe, because [reason]. The threat table is the finding."

## The order

The threat audit, three fresh reviewers. The twins the table calls for, in one batch, one time
estimate first. The one round of fixes, each written beside its threat. The rerun. The verdict,
the report and the figure for her look. Then Part 2 of her ruling without waiting.
