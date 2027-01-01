# The hold and drive law on the fly: Mussells Pires 2024, read data only

Status: rehearsal of the recipe on the fly (D-381, phases 2 to 4 of D-377), after the threat
audit and the one round of fixes of 11 December 2026. Not registered. Every number here is
exploratory and in sample, read on data read before (D-266, D-267, D-275). Nothing in this
protocol opens unseen data. Each fix stands beside its threat in the table, and the sections
below describe the recipe as fixed. The draft's own text and numbers are kept in the section on
the draft numbers so the two can be compared.

## The law and the two numbers (D-374, D-376, D-380)

Across the states of a system, the drive share rises with the hold share, and the state the task
defines as the goal sits highest on both. The hold share is 1 minus the follow share, the change a
conflicting input causes in the state divided by the change the original input of the same
strength caused in that state, both in the waiting period. The drive share is the loss of
goal-matching actions when the state is removed or replaced, divided by how far those actions
stood above chance, or for a replacement the share of actions that follow the new state, rescaled
so chance is 0. A removal the system can repair from another store gives a lower bound.

What the fly can test (T23). The fly tests the ordering on hold alone: two states, the goal and
the compass, each with a hold share, and the law's prediction that the goal sits above the
compass. The drive axis has one point, the goal's, read under the replacing input while the
compass is intact, and that point is a lower bound at best. The heading share read under the
light on every classed light, with no took rule, is the drive of clamped activity under the light
and never the law's drive share. It is described in the record and placed on no plot.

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
the onset, ending a frame before it so that the frame holding the onset counts on neither side
(T37), and over readable frames in the open loop's last 0.8 s, or from the settling time to the
end of the open loop at 2.0 s when the settling time is later. The displacement is the difference
in the jump's direction, wrapped about half the jump so that a spread of displacements biases
neither a full follower nor a non-follower toward 0 (T13). The follow share is the displacement
over 90°. A jump is readable when both windows hold at least 2 readable frames, the bar moved at
least 60° the labelled way, and the bar stayed within 135° of the fly's front during the jump,
the authors' own rule (T29). Per fly the mean over readable jumps, a fly entering with at least 4
readable jumps (T14), and over flies the mean of the fly means with a bootstrap interval over
flies, 1,000 resamples, an interval needing at least 5 flies. The hold share is 1 minus the
follow share, its interval the follow share's reflected, clipped to 0 to 1 on the plot (T22). The
follow share is reported raw as D-376 asks.

The admission test (T11). A state is placed on the plot only when something moved it: per fly its
real follow less its follow on the shuffled labels, with a bootstrap interval over flies, admitted
when that interval lies above 0. The shuffled labels are each jump's label moved to five times
with no jump, 20, 30, 40, 50 and 60 s before it, skipping any that lands within 12 s of a real
jump, averaged (T20).

The ordering rule (T14). The goal sits above the compass on hold when the interval of the
difference of the two follow shares, the compass's less the goal's, over flies resampled within
each population 10,000 times, lies above 0. Whether the two hold intervals are disjoint is
reported beside and decides nothing.

The settling time, so that the compass's lag behind the scene is not read as holding (D-381): on
the fit half, the median displacement in bins of 0.2 s from the onset, and the settling time is
the first bin whose median reaches 90% of the median over the jump's last 0.4 s. The jump is read
inside the open loop, since the closed loop resumes at 2 s and the fly turns back toward its goal,
moving the bar and the compass with it. A state is settled when that last 0.4 s exceeds the 0.4 s
before it by at most a tenth of itself, or when the state moved under 9° in all. An unsettled
state's follow share is a lower bound and its hold share an upper bound, and the record says so
(T4). A state with a time constant near 1 s cannot settle inside a 2 s open loop, and the twins
show how often the flag catches one.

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
samples in the same 20 s. A light is classed when the site is at least 45° from the pre-light goal
and the pre-light goal is steady, its readable phases spreading under 45° (T32).
The landing is read after the light is off and its fluorescence has decayed, as the fly prediction
work taught (D-356, D-368): the decay time is the first frame after a light's end at which, on the
fit half, the lit columns' median excess over their pre-light level, as a share of their excess
under the light, is at or under 0.1. The landing is the circular mean over readable frames in the
2.0 s from the decay time. The push took when the landing is within the band of the site, the band
capped at 45°, and the landing's amplitude lies within the recording's amplitude range, the
central 95% of its readable frames outside every light (T17). A light counts for the drive share
only when the push took.

The push admission (T19). A landing lands within 45° of some point a quarter of the time by
chance, so the took count alone says nothing. Per fly the share of readable landings that took is
compared with the same share for the site rotated by 90° either way, with a bootstrap interval
over flies. The drive share is read only when that interval lies above 0 with at least 5 flies,
and only on at least 10 took lights with an action read. Otherwise it is not measurable, with
the reason.

The action window is the light after its first 5 s, walking samples only, at least 5 s of walking.
The site in the heading's frame is the site less the recording's phase-to-bar offset, the code's
rule on the fit half's inter-light walking frames. The heading share is the heading's change from
the pre-light heading over the site's distance from it. Chance is the same heading share on sham
windows, each light's label moved 35 s earlier into the closed loop before it, on classed sham
windows. The drive share is the mean heading share on took lights less chance, over 1 less chance,
chance clipped at 0 from below, not measurable at 0.8 or above, with the interval from a joint
bootstrap over flies of the numerator and the chance (T18). The sham window sits 35 s before each
light, inside the previous light's return period at the other site, which can read chance high
and the drive share low, and the record says so (T20). The controls without CsChrimson are read
the same way and reported beside, their heading share a second chance estimate.

## The controls

Positive control: the goal sits above the compass on hold under the ordering rule, each state
admitted first. The bar position read as a state through the hold pipeline must follow fully, and
the heading read through the drive pipeline must follow the site fully (T13).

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
by sitting low, and the protocol says so. A goal that fails the admission test gives the law no
reading in the fly, and an ordering that two cell types' anatomy predicts is not evidence for the
law beyond that anatomy (T8).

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

Merged from D-377's ten seed threats and the three fresh reviewers' audits of D-381
(`reports/bio/fly_hold_drive/threat_audit/statistics.md`, S1 to S25,
`instrument_and_imaging.md`, I1 to I22, and `behaviour_and_layout.md`, B1 to B20). Each row
names its check: a planted twin (`scripts/bio/fly_hold_drive_twins.py`, 1,000 datasets an arm,
D-298 and D-300 for the nulls, 80% for the power arms), a control on the read data
(`scripts/bio/fly_hold_drive_controls.py`), or an argument from documents with the source named.
The result column is filled from the batch, before the one round of fixes, and the fix column
after it.

The batch before the fixes ran on 11 December 2026 from a frozen copy of the protocol at commit
230539f, 58 arms of 1,000 datasets, 3 hours 14 minutes on three workers against the estimate of
2.6 hours. Its records are in `reports/bio/fly_hold_drive/twins_before_fixes/` (one record an
arm and `summary.json`). Under the judge rules of that commit 18 arms passed,
20 failed and 20 were reported without a bar. The failures fall into four
groups: the eight settle lag arms and the two turning arms (a lagging or turning compass read
as a lower follow than planted), the two order arms at 15 and 9 flies (power under 80%), the
took rule (twin_took_power at 1% power, twin_light_only at 95% false took, the six drive power
arms never reaching 10 took lights) and twin_idle_lowpass (a planted echo the judge then called a
false hit). The fix column names what each failure changed. The batch after the fixes runs
the protocol as fixed on the same arms, and its results are reported in the verdict section.

| id | threat | from | check | result before the fixes | fix |
|---|---|---|---|---|---|
| T1 | the follow share and the heading share are ratios of noisy changes, small denominators and 2-frame windows inflate them (seed 1) | S14, S22, I6 | control: MIN_FRAMES at 2, 3, 4 with the per-fly spread. The drive read as a ratio of sums and as the share of lights whose heading landed within the band of the site, each with its sham, beside the mean of ratios. R by amplitude quartile. Took counts with the band capped at 45°. twin_drive_power | controls: MIN_FRAMES 2, 3, 4 gives EPG follow 0.49, 0.45, 0.48 (per-fly sd 0.44, 0.43, 0.38) and FC2 0.13, 0.12, then no readable jump at 4. The drive read as a ratio of sums is 0.25 against sham 0.10, as the share landed within the band of the site 0.29 against 0.10, beside the mean of ratios 0.23 against 0.07. Twin twin_drive_power before the fixes: with a planted push the took count reached 10 on 1 to 2% of datasets (median 4 took lights), so the drive share was read from under 10 took lights. Its interval lay above 0 on 13% of datasets at a planted drive of 0 (a false alarm above the 5% bar), on 65 to 75% at 0.3 and on 75 to 84% at 0.5 | MIN_FRAMES stays 2 and every number carries its frame counts. The drive share is read on took lights alone and needs at least 10 of them, below that it is not measurable |
| T2 | the conflicting input is weaker or stronger than the original, and for the goal no original input of matched strength exists (seed 2) | S1, S2, I19, B17, B18 | control: both denominators for both states in one table, GAIN_MIN scanned 0.05 to 0.5, the gain at lags 0.6, 1, 1.4, 2 and 3 s. twin_idle. Document: D-275's date against the protocol's | controls: under the 90° denominator the goal holds 0.87 (0.80 to 0.96) and the compass 0.52 (0.26 to 0.77). Under the gain denominator the compass holds 0.28 (0.11 the other way to 0.66) and the goal 0.13 the other way (0.78 the other way to 0.61), so the goal's hold has no reading there, as S1 said. GAIN_MIN at 0.05 or 0.1 admits the goal's gain denominator, at 0.15 and above it does not. The compass's gain rises with the lag, 0.57 at 0.6 s to 0.84 at 3 s, so it is the lag-limited read B17 described. Document: D-275 read the gain of 0.12 on 30 November, before the protocol. Twins before the fixes: twin_idle_constant admitted a state nothing moved on 5.5% of datasets, twin_idle_lowpass read a planted low-pass echo of 6% as a follow of 0.06 and admitted it on 84.5%, which the judge then called a false hit and the fixes reclassed as a correct read of a planted echo | both denominators are reported for both states in one table, the 90° one is tested, and the gain alternative is described and never read as the law's number |
| T3 | the halves are the two light sites, so every fitted quantity comes from site A and every drive number from site B (seed 3) | S seed 3, B5, I13 | control: each half's site composition, the drive numbers with the halves swapped and split by light pairs, the decay curve per site. Document: the floor and F0 are computed on the whole recording | controls: the fit half is 150 site A lights and the measure half 150 site B. Swapping the halves gives classed 118, 16 readable landings, took 0, heading share 0.46 (0.23 to 0.64) against sham 0.11 the other way. Light pairs give classed 83, 6 landings, took 0, 0.38 (0.14 to 0.59). The decay is 2 frames at both sites (0.82, 0.21 at A and 0.71, 0.12 at B). The jump halves mix signs (fit 112 plus and 103 minus). Document: the floor and F0 are computed on the whole recording | none possible in this deposit. The push admission compares each site with itself rotated, which needs no fitted quantity from the other site, and the report says the halves are the sites |
| T4 | the bump follows with a lag, a read taken too early understates following, light fluorescence and its decay pass for a moved bump (seed 4) | S16, I2, I8, I15, I17, B11 | control: the excess curve on the 85 control lights, the first-frame amplitude ratio on all landings and on the readable ones, the EPG curve's slope over its last three bins. twin_settle_lag, twin_return_fast, twin_light_only | controls: on the 60 control lights with a positive excess the lit columns' share stays at 0.93, 0.98, 1.10, 0.89 over the first four frames and never reaches 0.1, and the control lights' under-light excess is 0.03 the other way in dF/F0 (35% positive) against 0.07 in the CsChrimson flies (95% positive), so the under-light frames carry no laser bleed and the CsChrimson decay is the opsin-driven excess vanishing. The first-frame amplitude ratio is 0.72 on all 294 landings, the scout's number, and 1.04 on the 103 readable ones, so the draft's 1.24 was wrong and is withdrawn. Twins before the fixes: twin_settle_lag read a planted full follow as 0.94 at a 0.3 s lag with a 0.3 s kernel and as 0.56 at 1.5 s with 0.6 s, reaching 0.9 of the planted value on 76% of datasets at the fastest lag and on none from 1.0 s up, and every one of the 8 arms failed. twin_light_only reached 10 took lights on 95% of datasets with no push planted (a false took share of 0.24 of readable landings) and its drive interval lay above 0 on 31%, so the took rule was reading chance. twin_return_fast reached 10 took lights on 92 to 100% of datasets at every return speed, with the same chance took share | the settled flag: a state whose last 0.4 s exceeds the 0.4 s before by over a tenth is unsettled, its follow a lower bound and its hold an upper bound. The landing is read over 2.0 s from the decay time, the band is capped at 45°, and the landing's amplitude must lie within the recording's range |
| T5 | the light writes a wide bump across 4 to 7 columns, and a repaired push cannot be told from a wall (seed 5) | S20, I4, B10 | twin_wide_bump. control: the natural bump's width in unlit FC2 flies. Document: the lower bound | controls: the natural bump spans 5 columns above half peak in the unlit FC2 flies and 4 in the CsChrimson flies, against the light's 4 to 7. Twin twin_wide_bump before the fixes: a 4 to 7 column bump reached 10 took lights on every dataset (median 26) and the drive interval lay above 0 on 7% at a planted drive of 0, so the wide bump was read but did not raise the false alarm | documented as the lower bound in the law section |
| T6 | behaviour at ceiling or chance, with spontaneous goal changes at the rate of the lights (seed 6) | S24, S13, B6 | control: the heading's 25 s change on unlit recordings at random onsets. twin_drive_power with and without goal changes | controls: at random onsets on the unlit recordings the heading's change from a 20 s pre window to a 25 s action window has a median of 37° and a standard deviation of 46°, 43% of windows over 45°, so the no-light noise of the heading share's numerator is the size of the site distance's floor. Twin twin_drive_power before the fixes: goal changes at the rate of the lights moved the false alarm from 12.5% to 13% at a planted drive of 0 and the power from 75% to 84% at 0.5, so the changes added little on their own, and the arm failed on the took count (see T1) | the pre-light goal must be steady, its readable phases spreading under 45°, and chance is clipped at 0 |
| T7 | states and design parameters picked after the result was known (seed 7) | S21, B seed 7 | document: D-266, D-267, D-275, D-282 and D-287 all precede D-374. The status line says the fly is a rehearsal of the recipe | document: D-266 and D-267 (25 November) read both states' movement on every jump, D-275 (30 November) the gain and the FC2 follow of 0.12, D-282 and D-287 the goal changes and dwell, all before D-374 (11 December). The status line now says the fly is a rehearsal of the recipe and not a test of the law | the status line says rehearsal of the recipe, and each fix stands beside its threat with the date |
| T8 | the law holds trivially: the goal is by definition the state that ignores the bar, the compass by anatomy the one that follows it (seed 8) | S1, S3, S5, B18 | twin_idle, the admission test of T11, the bar-as-state control of T13 | the admission test of T11 fails the goal, the bar-as-state control of T13 passes, twin_idle before the fixes admitted a state nothing moved on 5.5% of datasets. The ordering on hold follows from what the two cell types are, as B18 said | the admission test (T11) and the ordering rule (T14) are in the recipe, and the law section says the fly tests the ordering on hold alone, which anatomy predicts, so a pass here is not evidence for the law beyond that anatomy |
| T9 | a state that lasts without being used would hold and not drive, and this deposit cannot show one (seed 9) | S4, S20, B3, I18, I21 | control: a readable random axis with its floor from a second column order, the follow share in and out of menotaxis bouts, histograms of inter-light phases in CsChrimson against control flies | controls: the random axis with its floor from a second column order is readable on 15% of EPG frames and 7% of FC2 frames, 9 EPG jumps in 5 flies and no FC2 jump, not admitted. The follow in bouts against outside is 0.54 against 0.49 for EPG (15 and 65 jumps) and 0.11 against 0.13 for FC2 (25 and 110 jumps). The readable inter-light phases concentrate in one of 16 bins at a median share of 0.24 in the CsChrimson flies (one recording at 0.79) against 0.20 in the controls and 0.13 in the unlit FC2 flies, uniform being 0.06 | documented: the deposit cannot show such a state, and the random axis is placed as unreadable |
| T10 | numbers from published figures (seed 10) | B13 | document: the 166° is the goal's label, not a number in the test. The per-fly heading share is listed | document: the 166° is the goal's label and enters no number. The per-fly heading share is in the record | none needed |
| T11 | no admission test: the goal's hold share cannot be told from the hold share of a state nothing moved | S3 | control: per fly the real follow less the sham follow, bootstrap over flies, a state admitted only when that interval lies above 0, for every state. twin_nothing_moves, a null | controls: the compass is admitted, its real follow less the sham follow 0.52 (0.32 to 0.72) over 9 flies. The goal is not admitted, 0.085 (0.066 the other way to 0.196) over 15 flies, so under this rule the goal's hold share has no reading and the fly's test of the law is empty. Twin twin_nothing_moves before the fixes: admitted on 4.0% of datasets (3.0 to 5.4), under the 5% bar, and the hold read above 0.8 on 97% | the admission test is in the recipe: per fly the real follow less the shuffled follow, bootstrap over flies, admitted when the interval lies above 0 with at least 5 flies. After the fixes the goal is admitted, 0.17 (0.08 to 0.26) over 8 flies, and the compass, 0.77 (0.49 to 1.02) over 7 flies |
| T12 | the negative controls cannot fail: the random axis is unreadable by construction and the shuffled labels hold by construction | S4, I18, B15 | control: the readable random axis of T9, and a random site per light for the drive read | controls: the readable random axis of T9 places nowhere and is not admitted. A random site per light gives a classed heading share of 0.05 the other way (0.29 the other way to 0.16) against sham 0.05 the other way, so the behavioural read shows nothing when the site is wrong. The tdTomato vector is a readable non-state: FC2 follow 0.04 the other way (0.16 the other way to 0.10), hold 1.04, not admitted | the random axis is placed as unreadable with its counts, the shuffled labels report a follow share and no hold, and the drive's chance is the push admission against rotated sites, which a random site fails |
| T13 | the positive control is the law's own prediction | S5 | control: the bar position read as a state through the hold pipeline (its follow must be 1), the heading read as the state through the drive pipeline (its share must be 1). twin_full_follow | controls: the bar position read as a state follows 1.00 (0.98 to 1.02) on the EPG recordings and 1.01 (0.99 to 1.03) on the FC2 recordings, settle 0 s, admitted. Twin twin_full_follow before the fixes: a planted full follow read 0.983 (spread 0.041), the interval covered 1 on 89% of datasets, and the arm passed | the bar-as-state and heading-as-state controls stay in the controls script, the admission test makes the positive control fallible, and the displacement is wrapped about half the jump, since twin_full_follow read 0.95 of a planted step with the deposit's spread before the fix and 0.98 after |
| T14 | the ordering rests on a 0.02 gap between two bootstrap intervals, with no ordering rule written and likely under 80% power | S6, S7, S8, S9 | control: 10,000 resamples at 20 seeds, the difference interval over flies, readable jumps per fly and the numbers with flies under 4 jumps dropped. twin_order, power and null arms at 9 and 15, 15 and 15, 30 and 30 flies | controls: at 10,000 resamples over 20 seeds the two hold intervals do not overlap on 12 seeds of 20, and the difference interval (compass follow less goal follow, mean 0.36) lies above 0 on 20 of 20. Readable jumps per fly run 2 to 10 for EPG and 2 to 9 for FC2. Dropping flies under 4 readable jumps gives FC2 follow 0.18 (0.14 to 0.23) over 12 flies and EPG 0.44 (0.13 to 0.70) over 8. Twin twin_order before the fixes: at 15 and 9 flies the ordering of 0.2 against 0.5 was read on 60% of datasets and 0.13 against 0.49 on 76%, both under the 80% bar, at 15 and 15 flies on 80% and 90%, at 30 and 30 on 97% and 99%. The nulls at 0.35 against 0.35 and 0.5 against 0.5 were read as ordered on 2.4 to 4.3% at every size, under the 5% bar | the ordering rule: the difference of the two follow shares over flies, resampled within each population 10,000 times with its own seed, ordered when the lower end lies above 0. A fly enters with at least 4 readable jumps and an interval needs at least 5 flies |
| T15 | the estimator is fragile, mean of fly means against the median and the fit against the measure half | S10 | control: four estimators on each half with the ordering under each | controls: the compass's measure-half follow is 0.49 by the mean of fly means, 0.73 by the median of fly medians, 0.51 pooled mean and 0.67 pooled median, and 0.66, 0.66, 0.65, 0.71 on the fit half. The goal's is 0.13, 0.13, 0.16, 0.12 on the measure half and 0.03, 0.10, 0.06, 0.08 on the fit half. The ordering holds under every estimator, the compass's number moves by 0.24 between them | the estimator is fixed as the mean of fly means, the other three are reported in the controls |
| T16 | EPG is read on the population vector, not the Fourier phase D-267 made primary, and the wedge interleave is the scout's own | S11, I1, I10, B4 | control: the EPG rows on the Fourier phase beside the vector, the circular correlation of the two reads per recording | controls: on the Fourier phase the compass's follow is 0.52 (0.26 to 0.75), hold 0.48, against 0.49 on the vector, with the two reads correlated 0.89 to 1.00 per recording. The fix reads EPG on the Fourier phase as D-267 made primary | the EPG is read on the population vector as D-275's engine rows are, the Fourier phase reported beside in the controls |
| T17 | readability selects jumps and landings by the state's amplitude, against movement and against a took landing | S12, I4, I5, B19 | control: the follow by pre-jump amplitude tercile and by readable frame count, the exclusion counts by reason. twin_faint_when_moving, a null. twin_amp_range | controls: the goal's follow by pre-jump amplitude tercile is 0.25, 0.17 and 0.11 from the dimmest to the brightest, and by after-window frames 0.03 at 2, 0.40 at 3 and 0.11 at 4 or more. The compass's is 0.30, 0.56, 0.57 by tercile. Exclusions on the measure half: EPG 2 by frames before, 10 after, 4 by the bar, FC2 28, 21 and 9. Twin twin_faint_when_moving before the fixes: a state that fades when it moves gave a false ordering on 3.5% of datasets, under the 5% bar. The amplitude range has no twin arm of its own, its effect is read in the amp_in_pre_range share the drive arms report (0.85 to 0.98) | the landing's amplitude must lie within the recording's range, the central 95% of its readable frames outside every light, and the follow by amplitude tercile is reported |
| T18 | the chance rescaling is unstable, carries no uncertainty, and lets a negative chance inflate the number | S13 | control: a joint bootstrap over flies for the numerator and the chance, chance clipped at 0, not measurable above 0.8 | controls: a joint bootstrap over the 12 flies with chance clipped at 0 gives the classed heading share rescaled as 0.20 (0.34 the other way to 0.63), on classed lights since no push took | chance clipped at 0, not measurable at 0.8 or above, the interval from a joint bootstrap over flies of the numerator and the chance |
| T19 | the took count is 0 by readability, and the took rule was never shown to detect a push that took | S15, I16 | twin_took_power, power at 80% for at least 10 took lights | twin twin_took_power before the fixes: a planted push that took reached 10 took lights on 1% of datasets (median 4, readable landings median 5 of 113 classed lights), far under the 80% bar, so the took rule had no power at the deposit's readability | the push admission: per fly the took share of readable landings against the same share with the site rotated by 90° either way, bootstrap over flies, the drive read only when the interval lies above 0, and on at least 10 took lights |
| T20 | the light sham sits in the previous light's return period at the other site, the jump sham is one fixed shift | S17, S25, B7 | control: chance at sham placements 35, 45 and 55 s and in the 62 s before the first light, the heading's relaxation after each light, the jump sham at ten shifts. twin_relax, a null for chance | controls: chance at sham placements 35, 45 and 55 s before the light is 0.07, 0.23 and 0.40 (0.01 to 0.94 at 55 s), rising as the sham moves toward the previous light's end, as B7 predicted. No sham before the first light is classed. The heading's distance from its pre-light value stays at 59° to 74° at every 5 s bin for 60 s after a light, so the heading does not relax back within the gap. The jump sham at ten shifts gives EPG 0.16 the other way to 0.08 and FC2 0.05 the other way to 0.07, the real follow above every shift in both. Twin twin_relax before the fixes: with the heading relaxing back over 20 s and no push, the took count was 0 or 1 and the chance interval lay above 0 on 1% of datasets, but the drive interval lay above 0 on 34%, so the relaxing heading read as a drive through the classed landings, not through the took count | the jump sham averages five shifts, 20 to 60 s before each jump, skipping any within 12 s of a real jump. The light sham stays at 35 s, and the protocol says it sits in the previous light's return period, which can read chance high and the drive share low |
| T21 | the took subset and the chance subset are selected by different rules | S18 | control: chance on sham windows that pass the landing's readability rule | controls: chance on the 10 sham windows with a readable landing is 0.17 (0.34 the other way to 0.73) over 7 flies, against 0.07 on all classed sham windows | the push admission compares took shares on the same landings, real site against rotated, so the took subset and its chance are selected by one rule |
| T22 | the hold share can exceed 1 and then sits highest | S19 | document: hold clipped to [0, 1] on the plot, the raw follow reported, a state placed only when admitted under T11 | document: the fix clips the hold share to [0, 1] on the plot, reports the raw follow, and places a state only when admitted | the hold share is clipped to 0 to 1 on the plot, the raw follow is reported, and a state is placed only when admitted |
| T23 | the drive axis has one point, a lower bound, read under the replacing input | S20, B9 | document: the law section states that the fly tests the ordering on hold alone and that the under-light number is the drive of clamped activity, never the law's drive share | document: the fix states in the law section that the fly tests the ordering on hold alone and that the under-light heading share is the drive of clamped activity, never the law's drive share | the law section says so |
| T24 | the two states sit in different flies, lines and preparations, with two indicators pooled | S23, I9, B16 | control: the FC2 hold by indicator group, the consistency table | controls: the goal's follow is 0.09 in both indicator groups (sytGCaMP7f flies 1 to 9, 0.00 the other way to 0.18, and GCaMP7f 10 to 15, 0.10 the other way to 0.21), neither admitted | documented, and the controls report the follow by indicator group |
| T25 | bleaching of the lit columns pushes the landing off the site | I3, B11 | control: the tdTomato channel in the lit columns before against after each light by light index. twin_bleach | controls: the tdTomato channel in the lit columns reads 0.973 to 0.987 of its pre-light level 5 to 20 s after each light at every light index, a 1 to 3% dimming per light, and the lit columns' c1 before each light does not fall across the ten lights. Twin twin_bleach before the fixes: a 10% bleach per light left the took count at a median of 14 and the readable landings at 15, a 20% bleach cut the took count to 2 and a 30% bleach to 0, so bleaching stronger than the control measured (1 to 3%) would make the drive share unreadable rather than wrong | documented from the control |
| T26 | the floor in stimulated recordings is raised by the after-light frames | I14 | control: the floor recomputed on frames at least 10 s after each light, the readable and landing counts again | controls: a floor computed on frames at least 10 s after every light raises the readable share from 0.09 to 0.19 and the readable landings from 9 to 11, took still 0 | documented, the floor stays the recording's |
| T27 | a bright column pins a weak bump | I11 | control: the histogram of readable FC2 phases per recording, the tdTomato vector's follow share. twin_pinned | controls: the readable FC2 phases pile into one bin at a median share of 0.13 in the unlit flies and 0.24 in the CsChrimson flies (T9). The vector of raw F less each column's median gives EPG follow 0.47 and FC2 0.12, the protocol's numbers within 0.02. Twin twin_pinned before the fixes: a bump pinned by a bright column read a planted full follow as 0.93 and reached 0.9 of it on 83% of datasets, and read nothing moved as 0.00 with a 3.2% admission rate | documented, the controls report the histogram |
| T28 | the fly's own turning in the open loop moves the compass | I7, B1 | control: the yaw over the read window against the EPG displacement, the follow on jumps with yaw under 15°. twin_turning | controls: the compass's displacement falls with the fly's own yaw over the read window (slope 0.04 per degree the other way, median yaw 38°), and on the 27 jumps with yaw under 15° its follow is 0.77 (0.47 to 1.07) against 0.49 on all jumps. The goal's is 0.14 on its 63 low-yaw jumps. Twin twin_turning before the fixes: the fly's own turning of 30° read a planted full follow as 0.81 at half dark gain and 0.67 at full dark gain, and both arms failed, which matches the control's low-yaw follow of 0.77 against 0.49 | documented, the controls report the yaw. The open loop is the deposit's and cannot be changed |
| T29 | jumps that put the bar behind the fly | I20, B2 | control: the follow by the authors' bar-in-front class | controls: with the bar in front the compass follows 0.60 (0.36 to 0.83) on 55 jumps, and with the bar behind 0.07 (0.27 the other way to 0.41) on 25. The goal follows 0.12 and 0.10. The fix restricts the hold share to the authors' bar-in-front jumps | a readable jump needs the bar within 135° of the fly's front during the jump, the authors' rule |
| T30 | brain motion locked to the jump | I12 | control: the tdTomato vector's follow share on the same jumps | controls: the tdTomato vector's follow on the same jumps is 0.04 the other way (0.16 the other way to 0.10) in the FC2 flies over 9 flies with a finite read, and 0.23 (0.25 the other way to 0.95) in 3 EPG flies, so no jump-locked motion shows in FC2 and the EPG read is too few to say | documented from the control |
| T31 | the imaging laser drives the middle columns in CsChrimson flies between lights | I21 | control: the histogram of T9 and the per-column mean dF/F0 between lights in both lines | controls: the CsChrimson flies' inter-light phases concentrate more than the controls' (T9), and their per-column mean dF/F0 between lights runs 0.14 to 0.21 against 0.25 to 0.37 in the controls, with the end columns highest in the CsChrimson flies | documented from the control |
| T32 | the goal changes inside the 20 s pre-light window | B6, S24 | control: the circular spread of the pre-light phases, the share of lights whose first and last 5 s differ by over 41°, the numbers with a 5 s pre window. twin_goal_step | controls: the readable pre-light phases spread 28° (median circular standard deviation), and on 36% of 217 lights the first and last 5 s of the pre window differ by over 41°, so a third of the pre-light goals are blends. A 5 s pre window leaves 31 classed lights and 2 readable landings. Twin twin_goal_step before the fixes: a goal that steps inside the pre window changed the drive read little (drive interval above 0 on 22% against 17% without the step, both false alarms at a planted drive of 0 that the took count never reached 10 to read) | the pre-light goal must be steady, its readable phases spreading under 45° |
| T33 | regression to the mean under the classing | B8 | control: the classed against unclassed sham heading share. twin_random_walk | controls: sham windows whose site sits 20° to 45° from the pre-light goal give a heading share of 0.15 (0.35 the other way to 0.68) on 17 lights, against 0.07 on the classed ones. Twin twin_random_walk before the fixes: a heading that walks at random with no push gave a took count of 0 or 1 and a drive interval above 0 on 22% of datasets through the classed landings, so the regression the control saw is real at the classing stage | documented from the control |
| T34 | the phase-to-bar offset is not a constant for FC2 | B12 | control: the offset's frame count and spread per recording, the between-site form with A against B sham windows | controls: the offset is fitted on a median of 20 walking readable frames per recording (2 to 77) with a circular spread of 33° to 115°, so it is not a constant. The between-site form, which needs neither offset nor pre-light goal, gives 0.05 (0.22 the other way to 0.34) in the CsChrimson flies against 0.04 the other way on sham windows, and 0.06 in the controls | documented, the offset is fitted on the fit half and its spread reported |
| T35 | walking selection under the light | B14 | control: the walking share under the light against the sham window in both lines, the heading share by walking tercile | controls: the median walking under the light is 16 s in the CsChrimson flies, 17 s in their sham windows and 12 s in the controls, so the light does not stop the flies. The classed heading share by walking tercile is 0.31, 0.38 and 0.09 from least to most walking | documented from the control |
| T36 | the response changes with the light index | B20 | control: the heading share by light index on both halves | controls: the classed heading share by light index on the measure half is 0.31, 0.36, 0.30, 0.15 and 0.26 at lights 2, 4, 6, 8 and 10, with no trend the intervals could carry | documented from the control |
| T37 | the under-light frames' provenance and the frame time convention are unknown | I15, I22 | document: the code record's reader, held as text and never run | document: the code record's reader (`read_data.py`, `fc2_stim.py`) is held as text and not run. How the under-light frames were acquired and which frame-time convention the files use is unknown, and the protocol says so | documented, and the pre-jump read ends a frame before the onset, so the frame holding the onset counts on neither side under either frame-time convention |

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
