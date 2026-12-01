# The fly: two rings, a gate, and what the data can say

Draft of the paper's fly section, from the parameter table (`docs/bio/engine_parameters.md`), the
prediction table (`docs/bio/engine_predictions.md`), the presets' report
(`reports/engine/fly_v1_presets.md`), fly v1.1's tests (`reports/bio/fly_v1_1/tests.md`) and the
decisions D-266 to D-283. Every number names its record. The fly slot was built as fly v1 under the
spec Aarushi approved at her second reading on 30 November 2026
(`docs/bio/2026-11-30_engine_fly_v1_spec.md`), and extended as fly v1.1 under the spec she approved
on 1 December 2026 (`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`), which measured v1's two kept
misses on data already read and added a row for each (D-281 to D-283). Every reading in this section
is a reproduction of a scout's reading by the engine built from the same flies, or an exploratory
row, and none is a registered result. The fly's registered testing closed for v1 with neither of its
two tests registrable (D-277, D-278), and the one registered item is a measurement of the
comparator's gain, frozen and not yet scored (D-279).

## The equation and its parts

The engine carries two states, each an angle on a ring in degrees, each moved by the mouse engine's
equation, dz = f(z) dt + inputs dt + sigma dW, on the circle at the engine's step of 1 ms. The goal
is the bump of the FC2 columns of the fan-shaped body, the store, and the compass is the bump of the
EPG neurons of the ellipsoid body, the heading channel's state. The two were read in different flies
(D-266, D-267).

The goal sits in a valley around its goal on the ring. Its stiffness is carried as an interval, 0.41
to 0.88 per s, from the return after a light at the two sites of Mussells Pires and colleagues
(D-266), and a trial names its end. The valley's width came from a logistic of the return against
the landing's distance from the old goal across the 85 classed lights with a readable landing. The
return share is 0.95 at 0° and 0.92 at 180°, with no crossing of one half inside half a turn, so the
valley has no rim within 180° (D-276). The goal's drift levels at a plateau near 550 deg². That
plateau gives a rate of 0.23 per s, a τ near 4 s, as the spec's dated correction has it. The rate
sets nothing in the engine. A plateau appears on a flat ring under the authors' selection of
stretches (D-271).

Fly v1.1 adds goal changes to the goal ring. A scan of the 15 unlit FC2 flies' whole recordings,
outside the bar jumps and the sham windows, counted 1,098 moves of the phase beyond 41.0° between
D-266's windows that held for 5 s. The threshold is the 99th percentile of the read error and the
stable-stretch noise together. The rate is 4.39 a minute pooled and 5.38 (3.53 to 5.76) per fly,
with a median size of 46° (D-282). The engine's own goal, scanned the same way with no changes,
makes 0.47, 0.22 and 0.12 a minute at the low, middle and high stiffness. In the engine the changes
arrive as a Poisson process at the pooled rate, each a size drawn between the scan's quantiles, and
each moves the valley's centre and the bump together, so the stored goal itself changes. The rate is
a floor, since a change below the threshold is neither counted nor added and the threshold's null
leaves the valley out. Over the whole recording the goal's noise reads 12.5° per square root of a
second (11.2 to 13.9), a check row beside the stable-stretch 11.5° that the engine keeps.

The compass sits in a landscape around its place, the pre-push place, set at a trial's start and at
each light on the compass and moved by the fly's turning. Two forms were fitted by the engine to Kim
and colleagues' mean share against time after a light (D-273's figure 5) and compared on the settled
shares (figure 4). They tie by the Kolmogorov distance, 0.158 for a basin of width 150° and
stiffness 0.156 per s against 0.159 for a pull everywhere at 0.219 per s, so the two are not
separable on these data. The basin is kept on the recorded tiebreak, figure 5's least squares, 10.7
against 13.1, and the pull everywhere stands as a sensitivity row, by Aarushi's ruling on #227.

The scene pulls the compass toward its angle plus the mapping's offset at 0.935 per s, solved so
that a 90° bar jump moves the compass 62° between the windows D-266 read, a share of 0.69. The fly's
turning moves the compass and its place at a gain of 1, a convention at grade E, which the unread
inverse-mapping subset of Kim and colleagues would measure. The gate carries the compass's movement
that the turning did not make to the goal and its valley. Its gain is 0.176. That gain is the goal's
median movement per fly on the bar jumps, 10.9°, over the compass's, 61.8°. It is a ratio across
two populations of flies, FC2 in some and EPG in others, and a measurement in one population would
replace it. The engine composes 0.122 from the scene to the goal against the measured 0.121. The
comparator turns the fly by K times the sine of the goal less the compass, K a convention of 1 per s
at grade E.

Every frame of a ring's read is unreadable at random at its dataset's share and read with its
dataset's error. Real unreadable frames come in runs, and the mask does not, a simplification kept
in v1.1.

## The channels

A light pulls its ring's bump toward the lit site, the direct channel. On the goal, its strength at
each end of the stiffness is solved by the engine so that the landing read at D-266's frame, the
first after the light, lies at the measured median share of 0.69: 1.123, 2.094 and 3.420 per s at
the low, middle and high stiffness (D-276). On the compass, 21 strengths, one for each protocol,
setting and distance of Kim and colleagues' bump shifting and power series, are solved so that the
engine's share of readable landings at the site matches the record's. The control flies' light pulls
nothing, by rule.

The scene reaches the compass through the heading channel and the goal through the gate. A light on
the compass reaches the goal through the gate too, as a consequence of the wiring, untested since no
recording has both rings, and graded D for that consequence. Training sets the mapping's offset as a
share of the attempted shift, on one bar 0.84 after training and 0.86 at 195 s after it, and in a
natural scene 0.89 and 0.79 (D-274). The engine has no learning rule, so the offset is set and not
learned. In v1 a partial mapping shifted it inside its span only. In v1.1 it shifts fully inside the
span and by 2^(-d/w) outside it, d the distance from the span's nearest edge, with w 32.5° (1.0 to
91.8) fitted on Kim and colleagues' two 180° groups (D-282). The fit is loose, 205 of its 1,000
resampled fits sitting at the search's floor of 1°, and the share by distance does not fall
steadily.

## The presets, reproductions and not predictions

Each preset runs the engine on its rows and reads it by its scout's own rule beside the record's
number (`reports/engine/fly_v1_presets.md`). Some reproduce by construction, since their strengths
or shares were solved on the same reading: Kim and colleagues' bump shifting, at the site in 0.55,
0.76 and 0.88 of readable landings by distance against 0.58, 0.76 and 0.89, the trained shares, and
the compass's median movement on the jumps, 63.2° against 61.8°. The others are the engine's own.

On Mussells Pires and colleagues' 30 s light, the goal lands at 0.74 and 0.75 of the way to the site
at the two ends of the stiffness against 0.69 (0.54 to 0.82). On the bar jumps the compass moves
beyond the read bound on 98% of readable jumps against 91%, and on 45% of sham onsets against 54%.
The goal's median movement in the jump's direction is 11.0° against 10.9°. The goal's moved shares
and the light's returns belong to the two kept misses, below.

On Kim and colleagues' three-site power, the shares at the site by distance with the settings pooled
are 0.93, 0.94 and 0.95 against 0.88, 0.95 and 0.96. After the light, the mean share of the moved
lights falls from 0.90 at the first clean volume to 0.50 by 4 s at 90° to 135° and to 0.62 at 135°
to 180°, against 0.95 to 0.40 and 0.97 to 0.49. The landscape was fitted on that figure, so this is
a fit and not a prediction, and its prediction row says so. The control flies' light puts no landing
at the site against 1% to 3%.

In v1 the light preset first missed. At the width of 86°, a bound from site A's median landing, the
goal's noise carried the bump over the rim within the 30 s light, a landing share of 0.88 and
returns on 91% against 0.69 and 95%. The width and the light's strength were set again from D-266's
records after that miss, and the miss is kept in the presets' report (D-276).

## Two kept misses, as findings

The engine's goal moves less than the flies' FC2 phase between D-266's windows. In v1 it moved
beyond the read bound on 53% of readable bar jumps against the flies' 75% (70% to 80%), and on 38%
of sham onsets against 56% (48% to 63%), and the miss was kept and not retuned (D-276). Fly v1.1
measured the goal changes the stable-stretch row could not see and added them at their measured
rate, and the miss did not close. At the middle stiffness the goal now moves on 59% (57% to 61%) of
the jumps and 47% (45% to 49%) of sham onsets, 11 and 2 points below the flies' intervals. The check
written beside the test is not met either, and in the other direction. Read by the same multi-lag
line, the engine's goal wanders at 16.4° per square root of a second, 16.0 to 16.8 across the
stiffness, against the flies' 12.5 (11.2 to 13.9). Steps at the measured rate overshoot the
short-lag noise and undershoot the moves between the windows together, which an instantaneous step
cannot reconcile. The rows stay as the spec set them (D-283). As a proposal, and not a finding, the
next version measures the duration of each change from the scan's records before any other change to
the goal's process.

Set beside the mouse's lifetime misfit, where Chen's store read through the one-line instrument
holds a plan for 5.8 s (4.6 to 7.8) against about 36 s that the mice's errors imply (D-226, D-228),
the fly's miss is now sharper than it was in v1. In both, a row measured on the read state meets the
whole of the behaviour and does not cover it. For the fly, part of the gap has a measured form, goal
changes that the stable-stretch row could not see, and what fails is the form the engine gives them.
Whether the mouse's gap hides a process of the same kind, measured on the read state and missing
from its row, is not tested here.

The goal's dwell, the time between moves of at least 41° that hold for 5 s, has a median of 10.9 s
per fly (9.5 to 15.4), a ceiling since the counted rate of moves is a floor, and its hazard per fly
is flat from 2 to 10 s and falls after, so it does not rise (D-287). The mouse's switching hazard
rises through the hold, a Weibull k of 2.46 (1.25 to 33.9) (D-226). The two stores differ in this,
and the difference is stated as an observation.

The light on the goal shows the same process from the other side, as a consequence of the steps and
not a test. With the goal changes, the engine's goal returns to its old goal after 66% and 64% of
lights at the two ends of the stiffness, against v1's 100% and the flies' 95%, and the return rule
fires at the antipode on 51% and 50% against the flies' 33%. Over the 30 s light and the time after
it, steps at the measured rate move the stored goal more often than the flies' goal moves (D-283).

Training loosens the map outside the span. In Kim and colleagues' 60° partial mapping the offset
changes by 82° per fly inside the span and 30° (16.7 to 82.6) outside it, every outside probe 147°
to 151° from the span's nearest edge (D-274, D-281). Fly v1.1 fitted a falloff on the two 180°
groups, other flies, and predicted the 60° group's outside before reading it. Signed along the
inside change, the falloff predicts 3.5° at 148°, 0.0° to 26.9° across its half distance's interval,
and the flies' signed outside is -3.6° (-22.9 to 15.9), a hit and a weak one, since that interval
holds zero and nearly all of the predicted range. The far-side share, the outside's slope on the
inside change at about 148°, is 0.13 (-0.27 to 0.47), a share at one distance and not a width.
Unsigned, the engine's outside is 4.8° (4.5 to 5.0) against the flies' 30°, a miss. In the 180°
groups, per fly, the outside probes move 58.8° (43.2 to 91.7) against 47.1° (20.7 to 73.6) for the
inside probes read alone, mostly not in the inside change's direction (D-282). Training moves the
map outside the span as much as inside it, and the falloff carries only the part in the inside's
direction. The finding is recorded at grade B as an exploratory reading (D-283).

## The registered testing, closed for v1

Every subset of Kim 2017 and Kim 2019 that no step had read is listed with its files hashed as bytes
in `reports/bio/fly_unread_subsets.md`, whose own hash D-277 records, under L-06, which now asks
every scout to declare such a subset at its licence gate.

The first registered fly test was Kim 2017's visual shifting: that the compass landscape set on the
light pushes, with the scene's pull from D-266's flies, predicts the share of a bar's jump the
compass has followed by jump size and time. Its toy, twins of the published design at 10 flies and
64 jumps a fly with no score file opened, passed the claim on 62% of datasets under the basin and on
33% under the flat ring, against the 80% and 5% the rule required. The spread of the scene's pull
between flies, carried from D-267, sets each cell's standard error near 0.087 against a difference
of 0.07 to 0.09 between the two truths at 4 s. The claim closed as not registrable and was not
loosened, and the forty visual-shifting files stay unread (D-277).

The second was the comparator's sign in Kim 2017's behaviour under bump shifting. Its screen was
powered only at the conventional K and at turning noise borrowed from walking flies, and the
published caption of the authors' own figure made the sign foreseeable, so it was not registrable as
a test (D-278). In its place the size of K is a registered measurement, frozen at the tag
prereg-fly-k-v1 before any behaviour-session file is read (D-279). Its sign was checked on a session
already read, in closed loop at the authors' gain, negative in all 26 trials with movement as their
code expects, and its reader of the behaviour files, `mat-io` 1.0.2, read that session's file
identically to its compact copy over all 40 trials. Scored once on Aarushi's "score", it replaces
the grade E row for K with a grade A row.

## Limits

- The gate is a ratio across two populations of flies, and its consequence for a light on the
  compass is untested.
- The compass's noise rows are the phase's diffusion on the recordings' stretches, which carry the
  fly's own heading drift, and the CsChrimson flies borrow the EPG flies'. The 60° partial-mapping
  group has no dark read and borrows the one-bar group's unreadable share and sigma.
- The comparator's gain and the turning's gain on the compass are conventions, so the presets run in
  open loop, where the offsets they read do not depend on them.
- The compass's bump flows and never jumps. The published record of the visual-shifting sessions,
  read in text and caption only, has it jump at the larger shifts, which the engine cannot show.
- The goal's changes are steps with no duration, and their rate is a floor.
- The trained map's falloff is fitted on outside probes 20° to 110° from the edge and carried out to
  148°, and its half distance is loosely fixed.
- The readability mask is random, so it does not carry the recordings' runs of unreadable frames,
  and the check's engine flies are read through it.
- The two forms of the compass's landscape are not separable on the light pushes.

## What the next fly version is asked first

The size of K from its registered measurement. The duration of each goal change, measured from the
scan's records before any other change to the goal's process, as D-283 proposes. A form for the
map's loosening outside the trained span, which the falloff does not carry. A jump of the compass's
bump at large shifts. A test of the landscape against the scene's pull, which the visual-shifting
toy could not power at ten flies, would need more flies or a quantity less spread between them.

## Figures

The figures are screenshots of the engine's pages, built by `scripts/bio/build_engine_page.py` from
`src/intention/bio/engine/page/fly_v1.template.html` and the mouse's template, and taken in light
mode, figures 1 to 4 at fly v1.1 and figure 5 at fly v1. Each fly page names its scenario, time and
run in its link.

![Figure 1, the light on the goal](figures/bio_fly_light.png)

Figure 1. Mussells Pires and colleagues' 30 s light on the goal at 30 s. The goal's bump sits most
of the way to the lit site under the light, stepping as the goal changes, and in this run returns
after it.

![Figure 2, the bar jumps](figures/bio_fly_jumps.png)

Figure 2. A 90° bar jump at 3.5 s, run 2 of the page's three for this preset, drawn with seed
20261703. The compass follows most of the way and the goal moves by the gate's share. Run 1 was set
aside because its goal change, 0.6 s after the jump's onset and against it, read as caused by the
jump. Run 2 is the next run in seed order with no goal change within 1 s of the jump, and it has
none in its 6 s.

![Figure 3, bump shifting](figures/bio_fly_bump.png)

Figure 3. Kim and colleagues' bump shifting at 1.9 s, the compass carried to the light's site and
the goal following by the gate's share, the consequence graded D.

![Figure 4, the partial mapping](figures/bio_fly_partial.png)

Figure 4. Kim and colleagues' 60° partial mapping at 11.5 s. The compass is shifted fully inside the
trained span and by the falloff outside it, its offset from the scene shrinking with distance from
the span's edge.

![Figure 5, the mouse page with its species switch](figures/bio_fly_mouse_switch.png)

Figure 5. The mouse page with the species switch in its masthead, its only change.
