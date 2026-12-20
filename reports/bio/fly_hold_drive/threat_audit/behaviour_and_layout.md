# Threat audit, the behaviour and the layout

Reviewer with fresh context, 11 December 2026, documents and code only. Read: the draft protocol,
`scripts/bio/fly_hold_drive.py` (head 01f26a6, the measure code unchanged since 7a336f6, only a
figure maker added), the scout's readers, the D-374 spec, D-374 to D-382, D-282, D-283, D-286,
D-287, the scouting note, the paper's quotes, both deposit READMEs, the phase 1 inventory, the draft
numbers summary, the dwell record, and the committed scout inventory
(`reports/bio/mussellspires2024_scout/inventory.json`, `recordings_table.md`) for the order of
jumps and lights. No data file opened, no script run, no file changed.

Two layout facts verified from the committed inventory and used below: the ten jumps of a
recording are 122 s apart with their signs in random order (for example, minus plus plus minus
plus plus minus minus plus minus), so the odd and even jump halves mix signs and times. The ten
lights alternate A, B, A, B from A, so the odd (fit) half is every site A light and the even
(measure) half is every site B light.

## Threats

B1. The fly's own turning during the 1.99 s open loop moves the compass. The bar is static but
the EPG bump integrates self motion, and a fly that reacts to the jump turns against it to bring
the bar back, which pushes the compass the opposite way from the jump. The EPG follow share then
reads low and the hold share high (the fit half's displacement curve stops at about 63° of 90°,
and the fly's corrective turn is one candidate for why), which is a false fail of the positive
control and places the compass nearer the goal on hold. The settling time is confounded the same
way: the curve stops rising when the turn begins, not when the compass has settled. Check on the
read data: integrate the ball yaw (`heading` in the abf file, present in every recording) over the
read window per jump, regress the EPG displacement on it across measure jumps, and report the
follow share on jumps whose integrated yaw is under 15° beside the number on all jumps. Planted
twin: a compass that follows the bar fully by an exponential with the fitted settling time plus
the fly's measured yaw at a dark gain between 0.5 and 1, read by the protocol. A follow share under
0.8 on the twin means the fly's turning is in the number.

B2. Jumps that put the bar behind the fly. The authors keep only jumps with the bar within 135°
of the front during the open loop, and by the scout's count only 56 plus 58 of 160 EPG jumps and
98 plus 94 of 270 FC2 jumps pass. On the rest the bar is out of the displayed field, so the
compass has no visual input during the read window and its displacement is drift, not following.
EPG follow understated, hold overstated, false fail of the positive control. Check on the read
data: the follow share split by the authors' bar in front class, which `step_4d` already computes
per jump in its `authors` dict. The protocol should adopt the class or report both splits.

B3. Jumps and lights outside menotaxis bouts. Bouts cover 18.6% of FC2 and 31.3% of EPG imaging
time, and the authors' in bout jumps number 51 of 270 and 41 of 160. Outside a bout the fly
pursues no heading, and the FC2 bump's status as a goal is unestablished (the authors' ED Fig 3
ties its amplitude to menotaxis strength). The code passes an empty bout list to `s4.recording`,
so no number here knows whether a goal was in use. A held FC2 phase outside bouts is exactly seed
9's trace that lasts without being used, and labelling it the goal is a false pass of the goal
above compass ordering. Check on the read data: the follow share by in bout against outside, with
the bouts rebuilt by `scout_mussellspires2024_bouts.py`, reported beside the pooled number even
with wide intervals, and the same split for the pre light window of each light.

B4. Cross area, but it decides the ordering. The protocol text names the authors' Fourier phase
for EPG, and D-267 made it the primary read, but `load()` takes `r["phase"]` from `s4.recording`,
the population vector, and `authors_phase` is never used (grep finds no Fourier read in
`fly_hold_drive.py`). The vector understates the jump movement in some flies (fly 5 at 84° against
107°, fly 7 at 65° against 75°, fly 8's phase to bar correlation 0.39 against 0.86). EPG follow
understated, hold overstated, false fail of the positive control. Check: rerun EPG on
`authors_phase` with the vector's amplitude and floor, as the D-267 amendment did, and report both.

B5. The light halves are the two sites. Odd lights are all site A, even all site B, so the decay
time, the read noise and the phase to bar offset are fitted on site A lights and every drive
number is a site B number. The scout found the sites differ: landing share 0.78 at A against 0.54
at B, pre goal to site distance 111° against 87°, settling 2.1 s against 3.0 s, and different lit
columns, the middle columns being the superficial ones the paper suspects the imaging laser
drives. A decay fitted on A's columns may be wrong for B's, and the paper's effect is a between
site contrast the measure half cannot form. Wrong number in an unknown direction, and the halves
are not the independent split D-376 rule 1 intends. Check on the read data: swap the halves and
compare, then split by light pairs (lights 1 and 2 fit, 3 and 4 measure, and so on) or by
recording, so each half carries both sites, and report the decay curve per site.

B6. The goal changes inside the 20 s pre light window. The FC2 goal's dwell is 10.9 s median
(D-287) with 4.4 counted changes a minute (D-282) and a hazard near 0.08 per s, so about 1.6
changes are expected in 20 s. The circular mean of two goals lands between them, so the 45°
classing, the site to goal distance and the landing share's denominator are mis set on many
lights, and the pre light heading over the same 20 s is likewise a blend. The goal may also change
during the 30 s light. The errors are random in sign, so they widen the heading share's interval
and push the drive share toward no reading, a false fail. Check on the read data: the circular
spread of the readable pre light phases per light, the share of lights whose last 5 s and first
5 s of the window differ by over 41°, and the numbers rerun with a 5 s pre window. Planted twin: a
goal that steps 60° at a random time inside the pre window on half the lights, read by the
protocol, the classing and shares compared with the no step version.

B7. The sham window sits at a different time since the previous light than the real one, and the
sites alternate. The sham light is 25 to 55 s after the previous light's end with its pre window
5 to 25 s after, while the real pre window is 40 to 60 s after. The previous light was at the
other site, roughly opposite. Any heading or goal still relaxing from the previous site toward
the old goal moves away from that site and so toward its near antipode, which is the sham's
labelled site, so the sham heading share reads positive with no light. Chance inflated, drive
share depressed, a false fail, and the real lights carry the same alternation in a weaker form.
The jump sham is clear of this by spacing (35 s before a jump is 87 s after the previous one).
Check on the read data: the sham share at placements of 35, 45 and 55 s before, and inside the
62 s before the first light only, together with the heading's relaxation curve after each light
on the fit half (distance from the pre light heading by seconds after the light). Planted twin: a
heading that relaxes exponentially to a fixed goal after every light with a 20 s time constant
and no response to the current light, read by the protocol, expecting chance and drive near 0. A
chance well above 0 is the inflation, a positive drive share is a false pass.

B8. Regression to the mean under the classing. Lights enter only when the site is at least 45°
from the pre light goal, and the heading share needs at least 45° between the site heading and
the pre heading. Conditioning on the heading being far from the site, a wandering heading
(variance about 1,600 deg² at 3 s in the scout's 4b, a 40° spread) drifts back toward the fly's
long run mean and so toward the site on average, a positive share without drive. The sham carries
the same conditioning, so the subtraction covers it only if the sham's heading wanders the same
way, which B7 doubts. Check: the classed against unclassed heading share on sham windows
(denominator between 20° and 45°), and a random walk heading twin at the scout's sigma, read by
the protocol.

B9. The action window is during the light, so the drive is read while the replacing input is on.
D-380's first condition says a state that is being driven by an ongoing input drives action while
the input is read and stops afterwards. The draft's own decay curve shows the lit columns' excess
at 0.82 one frame after the light and at or under 0 from the third, and 0 of 9 landings sit at the
site, so the FC2 activity at the site exists only while the light holds it there. The heading's
following under the light is then the following of a clamped output, and any pathway that drives
FC2 output would pass, a false pass of the drive half. Check: argument from documents (D-380
condition 1, the draft's decay numbers and its 9 landings), and a design decision: either the
action is read after the light on lights whose push took, which on these data is 0 lights and so
no reading, or the under light number is reported as the drive of clamped FC2 activity and never
as the law's drive share. The draft's "described and not the drive share" sentence should say
which.

B10. Whether the push took cannot be judged, and the rule's chance rate is high. The landing band
is 22° to 62° per fly, so a random landing lies within the band of the site on roughly 12% to 34%
of lights, and the controls already show 2 of 20 readable landings took with no CsChrimson. With
more readable landings, chance tooks would enter the drive share and give it a reading unrelated
to any push, a false pass. The other direction: the return within 0.6 s has three readings, a
wall at the old goal, a rewrite from the heading, or a bump that never left under the light's
fluorescence, and the second is hard to hold if the heading followed the light, since a rewrite
from the heading at light off would land near the site, not at the old goal. Check on the read
data: the took rate with the site replaced by its antipode, the control flies' took rate, both
reported beside, and the drive share read only when the took rate exceeds both. And on the 9
readable landings, the fly's heading in the last 5 s of the light relative to the pre light
heading and the site heading, to say which reading of the return they support.

B11. Bleaching of the lit columns after 30 s at about 50 mW. The draft's decay curve goes negative
from the third frame, 0.06 to 0.24 below the pre light level as a share of the under light
excess, so the lit columns read under their own baseline after the light. Columns reading low
push the population vector away from the site, so a bump that did land at the site would be read
as displaced toward wherever the remaining activity sits, the old goal included. "No push took"
is then partly made by the layout. Check: the tdTomato channel (`fb_c2_roi_X_F`, present in every
stimulation recording) in the lit columns before against after the light, bleaching shows there
and activity does not. Planted twin: a bump at the site plus the observed per column deficit on
the lit columns, read by the landing rule. A landing off the site by more than the band means the
rule cannot see a took push on these recordings.

B12. The phase to bar offset is not a constant for FC2. Phase minus bar equals goal minus heading
in the bar frame, zero only when the fly is at its goal, and it is fitted on the 20 s before five
site A lights on readable walking frames in flies where 87% of inter light frames are under the
floor, with a 10 frame minimum. The site in the heading frame is site minus offset, so an offset
error of tens of degrees sets the target heading wrong and the heading share's numerator and
denominator with it. The controls' classed heading share of 0.17 the other way, interval to 0.02,
is a sign that the mapping or the windows carry something systematic. Direction: random per
recording, so the mean share shrinks toward 0, a false fail, unless the error is systematic.
Check on the read data: the offset's frame count and circular spread per recording, the offset
refitted by the authors' rule on every inter light walking frame, and the between site form read
beside: in each recording the heading under A lights minus the heading under B lights over the
site difference in the heading frame, which needs neither offset nor pre goal, with A against B
sham windows for chance.

B13. The paper's 166° is a between site, per fly contrast on 10 of the 16 CsChrimson flies, the
selection not held in the repository (`docs/bio/scouting_fly_central_complex.md`, "10 (out of the
16 total)"). The protocol's per light share on all 16 flies reads 0.23 with an interval over 0,
and a took based share would use a further subset by readability. Nothing in the draft can be set
against the paper's number, and a reader will do so. Check: argument from documents, plus the per
fly heading share listed with each fly's walking share, bout count and readable count, and
`Fig_2g` of `source_data.xlsx` named as the authors' per fly numbers, to be read only if the
protocol chooses to and labelled.

B14. Walking selection under the light. The action window needs 5 s of walking after the first
5 s, so flies that stop under the light, from startle or heat at 50 mW, drop out, and the
survivors may be the flies the light affects least or most. Direction unknown, but it is a
selection in the measure half by behaviour under the intervention. Check on the read data: the
walking share under the light against the sham window in CsChrimson and control flies, and the
heading share by walking tercile.

B15. The random axis is no control for the drive share. The heading share uses the bar, the site
and the state's offset only, none of which depends on the axis, so the random axis changes only
which lights are classed. That alone moves the classed share from 0.23 to 0.58 and the sham from
0.07 to 0.41, which shows the per light number is noisy and the subset small, and shows that the
negative control on drive is vacuous by construction. Check: replace it by a random site per
light (the site angle drawn uniformly), which tests the behavioural read, and keep the shuffled
label sham as the chance.

B16. The hold and drive numbers come from different preparations, not only different flies. The
hold share is read in unlit flies, 9 with sytGCaMP7f and 6 with GCaMP7f, and the drive share in
CsChrimson flies whose bump is weaker throughout (median inter light amplitude 0.16 to 0.24 in 14
of 16 flies against 0.25 to 0.38 in controls) and whom the paper suspects the imaging laser
stimulates between lights. D-380's fourth condition (same task) is met by the task's name only.
Check: argument from documents (scout 4a, the paper's quote), and the hold share of flies 1 to 9
against 10 to 15 reported separately, to show whether the FC2 hold even transfers across indicator
lines.

B17. The alternative denominator (seed 2) understates the compass's own following. The gain is
read at a 1 s lag on 20° to 120° bar changes in closed loop, and the protocol's own settling time
for the compass is 1.0 s, so the gain of 0.67 is the lag limited reading of a compass that has not
caught up, 90° times it is too small, and follow against the gain (0.72, interval to 1.08) is
overstated, the compass placed lower on hold, which eases the ordering, a false pass direction for
the alternative. Closed loop turning is also not like for like: vision and self motion agree
there, while the jump is vision alone against self motion. Check on the read data: the gain at
lags of 1, 2 and 3 s, and on bar changes completed in the first half of the lag window.

B18. The FC2 hold share passes by wiring. The goal never follows the bar in closed loop (gain
0.11), so a bar jump is not shown to be a conflicting input to it, and no input of matched
strength is shown to write it (the phase 1 inventory says so). A hold share of 0.87 says what the
paper already says and what any slow or disconnected signal would give, so the goal above compass
ordering on hold follows from what the two states are and cannot fail. Check: a planted idle twin,
the FC2 phase replaced by a constant plus the read noise, or by a 30 s low pass of the bar, read by
the protocol. It will hold near 1, which shows the hold number cannot tell a goal from an idle
trace, seed 9 made concrete. The protocol should state that the hold ordering in the fly is a
consequence of the wiring, not a test of the law.

B19. Readability as a behavioural selection. A jump is readable when both windows hold 2 readable
frames and the bar moved 60° the labelled way over the pre second, which excludes jumps during
fast turning, and the FC2 floor removes 34% of frames, more outside bouts. The 64 of 80 and 92 of
135 readable jumps are therefore a behaviour selected subset of the measure half, likely the
stiller or more menotactic moments, in both states. Direction unknown. Check on the read data: the
exclusion counts by reason (frames, bar moved) per state, and the follow share against the pre
second's walking speed and yaw.

B20. The fixed schedule across five lights per site. A fly cannot anticipate a 90 s clock within
an 11 s dwell, but the paper repositioned the bump "repeatedly", so the heading's response may
grow or fade with the light index. The halves are matched on index, so this biases nothing between
them, but it changes what the mean share means. Check on the read data: the heading share by light
index, on both halves.

## The ten seed threats in this area

Seed 1 applies to the drive share, not the hold share. The hold denominator is fixed at 90°. The
heading share's denominator is floored at 45° against a heading whose 3 s spread is about 40°, so
single light shares of plus or minus 1 are common, which the interval over flies (0.21 the other
way to 0.65) shows.

Seed 2 applies, B17 and B18. For the compass the like for like input does not exist in the
deposit, and for the goal no input of matched strength is shown to write it at all.

Seed 3 applies through the halves, B5. The axes are anatomical, but the offset, the decay and the
classing are fitted on site A lights only, and the read is site B only.

Seed 4 applies and is handled in part by the settling and decay times, but B1 and B2 confound the
compass's plateau and B11 the decay's tail.

Seed 5 applies in the fly's form. The light covers 4 to 7 of 16 columns, a quarter to nearly half
the ring, the paper suspects the imaging laser itself drives the superficial columns between
lights, and the repair from another store (the heading rewriting the goal) is unresolved by the
scout. B10 adds that the 9 landings at the old goal fit "never left" or bleaching better than
repair, and the draft's lower bound clause cannot distinguish them.

Seed 6 applies. The behaviour is at chance in the full set (0.23 against 0.07 sham and 0.17 the
other way in controls), so the rescale divides a chance level number, and the draft rightly gives
no drive share. The ceiling side also applies, a share capped at 1 unless the fly overshoots the
site.

Seed 7 applies to the label more than the states. Every state was listed and the PFL3 exclusion is
written, but the goal was named from the paper's 166° result, which is a finding, not a task
design, and the task defines no goal, as the draft admits.

Seed 8 applies in reverse. The hold ordering holds trivially (B18), and the behaviour is not hard
to move but unread.

Seed 9 applies squarely, B3 and B18. The FC2 phase outside bouts is a trace lasting without being
used, and the deposit can show such a state but the protocol cannot tell it from the goal.

Seed 10 does not apply to the numbers, which are all computed, but it applies to the comparison a
reader will make with the paper's 166° on 10 of 16 flies, B13.

## What would have broken the law here

Nothing in this dataset could have. The hold half needs the goal above the compass, and the only
way it could fail is the FC2 phase following a bar jump as much as the EPG phase, which the
wiring excludes (FC2's closed loop gain is 0.11, the compass's 0.67, and the compass cannot ignore
a 90° move of the only visual cue by definition), so the positive control restates what the two
cell types are rather than testing the law, and the random axis that was to show a held but idle
state is unreadable on every jump. The drive half could break only if the goal held and drove
nothing, but the draft's lower bound clause forbids reading a low drive share as a break, the took
rule admits 0 lights, the action window sits under the replacing light where a clamped output
drives heading whatever the state is, and the chance estimates disagree in sign (0.07 sham, 0.17
the other way in controls). The honest verdict from the read data is an ordering on hold that
follows from anatomy and no drive number, and the protocol should say that the fly cannot break
the law by this recipe rather than that it supports it.
