# Threat audit of the mouse hold share, the recording and data side

Written on 11 December 2026 by a reviewer with fresh context under D-377 phase 2 and D-383.
Read: `prereg/bio_mouse_hold.md`, `scripts/bio/mouse_hold.py`,
`src/intention/bio/data/finkelstein2021.py`, `src/intention/bio/data/lock.py`,
`docs/bio/scouting_finkelstein2021.md`, the threat table of `prereg/bio_fly_hold_drive.md` and
`reports/bio/mouse_hold/draft/summary.json`. No file under `data/`, no `.nwb` and no `.npz` was
opened, and the numbers script was not run. Every number quoted below is the draft's own,
exploratory, or a count from the scouting note or the traps table. The seed threats T1 to T10
of the fly protocol are applied where they bite, named in the item.

Each item gives the threat, why it bites here, and the check or fix required: a planted twin, a
control on the read data, or a statement in the protocol.

I1. The plain groups and the distractor groups are selected by different rules. A plain trial
enters only with a response, correct or incorrect, so no-response and early-lick trials leave the
plain groups, while a distractor trial's outcome is locked, so every fit-half Full trial at a
nominal onset stays in. The scouting note counts no-response trials at 184 of 391 in S2 and 214
of 648 in S5, about a third, so a third of the distractor trials may come from a disengaged
mouse while none of the plain trials do, and no-response trials pile up late in a session when
the mouse is sated, so the two groups also sit at different times in the recording. The
numerator and the denominator of the follow share then come from different behavioural states,
and the pre-window difference the protocol reports beside already shows it: in the draft, vS1
early reads 0.99 (0.36 to 1.67) and ALM right late 0.48 (0.21 to 0.73), both above 0 before any
distractor has arrived. This is the mouse's form of seed threat 3, the halves differing in
composition. Fix: select the denominator-half plain groups by trial type and timing alone, with
no outcome read, the same rule the lock forces on the distractor groups, and report the
responded-only version beside. The axis half may keep responded trials for the fit. Add the
pre-window difference to the admission test: a state at an onset is placed only when the
pre-window difference's interval covers 0. Twin: plant a no-response share of 0.3 on the
distractor group alone, with a lower delay-window rate on those trials and no distractor
effect, and read the follow share the recipe gives.

I2. The 0.05 s onset tolerance removes exactly the distractor trials on which the distractor
provoked an early lick. An early lick restarts the delay (T-F05), the stored pulse sits at its
nominal time from the first delay start, so the go cue comes late and the trial fails the
tolerance. On a lick-left trial with a Full distractor, an early lick is the strongest form of
following, and the traps table counts 812 perturbed trials dropped this way across the dataset.
The plain groups lose their early-lick trials by the outcome column, but the distractor
provokes licks at a far higher rate than silence does, so the selection is not symmetric. It
biases the ALM follow share down and the hold share up, more at the late onset where a lick
between 0.8 s and the go cue is the natural response. Fix: report per session and per onset the
fit-half Full lick-left trials dropped by the tolerance beside those kept, from
`perturbation_onset_s` and `t_go`, no outcome read. As a sensitivity row read those trials too,
with the windows taken from the measured pulse onset rather than the nominal time before the go
cue, since the go cue then lies after the read window and the windows are defined from the onset
anyway. The protocol must state that the tolerance is a selection on behaviour.

I3. A unit's recording span is inferred from its first and last spike, not read from the file,
which stores `units/obs_intervals` per unit (scouting note, section 1). The loader does not
store them. A unit whose span is short because it is sparse, selective or was lost mid-session
is treated the same as one the probe stopped seeing, and a cluster the sorter split by drift
enters as two units, each spanning part of the session. The draft shows the rule biting hard:
35 units become 5 kept in sub-353938_ses-20170621, 48 become 8 in sub-365939_ses-20171019, 29
become 7 in sub-365938_ses-20171101, and six used sessions have under 10 kept units. A session
whose axis is fitted on 5 units carries the same weight as one fitted on 114. Fix: bump the
loader to store each unit's observation interval and read the span from it, or, until then, a
control on the two scouted files that compares the span from spikes with `obs_intervals` unit by
unit. Report the follow share with the unit floor at 5, 10 and 20 as a sensitivity row and list
kept against total units per session in the report.

I4. Single units and multi-units are pooled, with no rate floor. The authors kept single units
at 0.5 Hz and at least 10 correct trials a side, and the multi-units beside (scouting note,
section 3). A multi-unit is a sum whose composition drifts through the session, and in vS1 under
direct light it saturates. Standardisation handles scale but not composition drift, which shows
as a slow trend that the two groups of I1 sample at different times. Fix: report the numbers on
single units alone (`quality` good and ok) beside the pooled numbers, and the median trial index
of each group per session as a drift check. Twin: plant a linear rate drift of 30% across the
session on half the units with the distractor groups drawn from the session's last third.

I5. The standard deviation floor of 1 Hz and a standardiser fitted on the delay window reweight
units in ways that differ by area. In vS1 the delay window holds no light, so the standardiser
is a baseline and the light response is many floored units' worth, while in ALM the delay is
where the choice signal lives. A unit silent in the delay on the axis half reads mu 0 and sd 1,
so a few spikes in a read window move it far. The ratio cancels scale within a state, but the
positive control compares the two areas' follow shares, and the admission test's intervals are
in these units. Fix: report the number of floored units per session and the follow share with
the floor at 0.5 and 2 Hz as a sensitivity row. This is seed threat 1 in its mouse form.

I6. The instruction pulse's time on plain trials is taken as nominal, 2.5 s before the go cue,
because the loader stores pulse times for perturbed trials only, the plain lick-right trial's
one pulse being counted in the notes and not kept. The file's own `photostim_onset` column
disagrees with the pulse events on 163 trials in 47 sessions (T-F06), the sample epoch is 0.7 s
in the files against 1 s in the paper (T-F02), and 36 trials in 19 sessions have a delay under
1.95 s, two with sample and delay starting together (T-F07). A plain trial with a short or long
delay and no early lick reads the instruction's windows off the pulse. Fix: the loader stores
the instruction pulse's onset and offset for every lick-right trial as a field, which reads no
outcome, or a raw-file control in the style of `instruction_power` lists every plain lick-right
trial whose single pulse is not within 0.05 s of 2.5 s before its go cue. Until then the script
should require `delay_length_s` within 0.05 s of 2.0 and finite `t_go` and `t_delay_start` on
every used plain trial and report how many it drops. This is seed threat 10 in its mouse form:
2.5 s and 0.4 s come from the paper and the trial type names, where the files and the paper
already disagree three times.

I7. Full is assumed to equal the instruction in power and duration from its label and from two
files. T-F03 shows the stored weak pulse at half the power and four times the duration the paper
states, so the stored power field and the paper's description cannot both be right about the
pulse set. The protocol's premise, the same strength (D-376), rests on 2.25 mW in S2 and S5.
Fix: per session, compare `perturbation_power` and the stored duration of every used Full trial
with the session's instruction pulse power from `instruction_power` on the raw file, which reads
trial types and `PhotostimEvents` only, and list any session where they differ. State in the
protocol that duration is the stored envelope of a 10 Hz train and that the paper's description
of the weak pulse disagrees with the files. This is seed threat 2.

I8. The read window opens the moment the stored pulse closes. With the pulse stored as 0.4 s
and the read at 0.4 to 0.8 s after onset, any latency between the command and the light, or a
longer true pulse, puts light inside the read window. In vS1 this reads the stimulus itself.
The draft's same-time separation on the sensory axis is negative at both onsets (1.9 and 1.6
the other way), so lick-right trials sit below lick-left on that axis a second after the
instruction, a long after-effect of the light that the sensory axis carries. Fix: a settle curve
for the distractor, as the protocol already has for the instruction, in 0.1 s bins from the
onset on each state, and a rule that a bin at 0.4 to 0.5 s standing above the mean of the three
later bins by more than its spread marks the state unsettled, its follow a lower bound. Report
the vS1 curve so the reader sees whether the light is over. This is seed threat 4.

I9. The distractor and the instruction are both light to left vS1, so ALM may read the light
and not a plan. ALM receives vS1 input, the light drives a percept the mouse was trained on and
can drive whisking and orofacial movement, and a silicon probe can carry a photoelectric
artefact. The choice axis fitted lick-right less lick-left over the delay on plain trials is
also the axis along which the instruction's sensory trace separates the sides (D-196), so a
sensory copy of the distractor projects onto it. Fix: two controls on the read data. First, a
light axis in each ALM session, fitted on the instruction's pulse window 2.5 to 2.1 s before
the go cue exactly as the vS1 axis is, and the distractor's displacement read on it at the same
lag beside the choice axis, with the angle between the two axes. If the distractor moves ALM as
far along the light axis as along the choice axis, ALM is reading the light. Second, a spike
histogram at 1 ms locked to every pulse onset over all units of a session, where synchronous
peaks at 0, 100, 200 and 300 ms across units mark an artefact of the 10 Hz train. Twin: plant a
sensory copy, a transient along a fixed axis on every lit trial with no change of the plan, and
read the ALM follow share.

I10. The choice axis reads the plan weakly on this dataset. D-196 recorded that 57.2% of
Finkelstein's plain incorrect trials end on the lick's side against 84.5% of the correct, and
D-218 closed the engine's run as not a prediction for the same coordinate reason. The protocol
fits the axis on lick-right less lick-left axis-half trials including incorrect ones, so it is
the instruction coordinate again. A weak plan axis makes ALM look like vS1, which is what the
draft shows: ALM follow 0.91 and 0.74 in the left hemisphere, 0.93 and 0.69 in the right,
against vS1's 0.91 and 0.85. Fix: fit the choice axis on correct axis-half trials, whose
outcomes are open, and add to the admission test the share of denominator-half plain incorrect
trials whose read-window position sits on the side of the lick made, reported per state with its
interval and set beside D-196's 57%. A state whose axis does not sort errors above chance reads
the instruction and is not placed as a plan state.

I11. Plain lick-left error rates are high and differ by session. S5 ends 19 of 51 undisturbed
lick-left trials with a right lick before any distractor. The denominator-half plain lick-left
group then holds a fair share of trials whose plan was right, which dilutes both the instruction
change and the baseline the distractor's change is read against, and the error share of the
distractor groups is locked and unknown. Fix: report the denominator-half error share per
session and area, open on plain trials, and the instruction change on correct trials alone
beside the registered version. This is seed threat 6.

I12. Distractor-naive and distractor-trained mice are pooled, and the files do not say which
mouse is which. The draft's early onset numbers come from 4 mice (353936, 353938, 365938,
365939), the late from 6 and 5, and mice 353939, 359855 and 359856 contribute no session at
all, 47 of 98 sessions dropping for lacking Full delay distractors, which is what the paper's
split of 5 naive and 4 trained mice with different distractor sets predicts. The law's clause,
more hold late than early, is then partly a comparison between mice, and training is the
paper's own explanation of why late distractors do not move behaviour. Fix: the late less early
control must be read within sessions that hold both onsets, sessions resampled jointly, and the
report must carry a table of sessions and trials by mouse, area and onset, with the mouse's
distractor set as the files show it, and state that the training status is not in the files.

I13. The dropped sessions are not a random sample. Beside the 47 without Full delay trials,
three drop at the unit floor and one after the span. The sessions that remain are those of the
mice given strong distractors in volume, and within them the sessions with many Full trials are
the later ones in training. Fix: the report lists every dropped session with its reason, as the
summary already does, and the protocol states that the result is from the sessions with Full
delay distractors and names the mice.

I14. Hemispheres differ in what they receive. Left vS1 is stimulated, so left ALM is ipsilateral
and receives the denser corticocortical copy, right ALM contralateral. The protocol reads the
hemispheres apart, as it should, but the positive control pools both ALM hemispheres against
vS1, and the admission is per hemisphere. Fix: the positive control per hemisphere beside the
pooled one, and the light-axis control of I9 split by hemisphere, where a larger light-axis
displacement in left ALM would say the sensory copy is the ipsilateral one.

I15. The area is read from a note the loader writes from the electrode table, one string per
session, by a regular expression that accepts only `ALM left`, `ALM right` or `vS1 left` and
raises on anything else. That is loud, which is right, but the area is the experimenter's
annotation per electrode with no histology in the file, the depth field is not used, and the
paper's 97 sessions against 98 files is unresolved. Fix: the report states the area source and
the count disagreement, and a cheap control compares the trial start-time vectors and unit
counts across files of one mouse for a pair that is one recording twice. State that no unit is
selected by depth or layer.

I16. The score half's spikes enter the span rule. `Spikes` loads every spike of the session and
`span` takes each unit's first and last spike over all trials, score half included, and the
median delay start is taken over all trials. No position of a score-half trial enters any
number, and positions are not what the lock protects (D-188, D-215), but the protocol says the
score half stays unseen and should say precisely what is read: outcomes never, positions never,
spike existence per trial for the span and event times for the median. Fix: that statement in
the protocol, and the span computed over the used trials' neighbourhood alone would remove even
this, at the cost of a less stable span.

I17. The vS1 split is the lock's rule applied by the script, not the lock. `lock.listed` returns
nothing for a vS1 session, and the script calls `lock.split` with the same seed and condition
that `finkelstein_rows_of` uses, so the halves are the same rule, which I checked line by line.
But no list file names them, no hash protects them, and S2, the scouted vS1 session whose
distractor outcomes the scout read (D-172), is split like any other since the lock is ALM-only
(D-188). Fix: write every vS1 session's fit-half trial ids into `numbers.json.gz`, state in the
protocol that the vS1 halves are unlisted and that S2's score half is already read, so no vS1
score can ever use it.

I18. Trials with a missing go cue or delay start pass into the plain groups. The script checks
`t_go` against the onset for distractor trials only. A plain trial with `t_go` NaN reads an
all-zero rate row and a large negative position after standardisation, since searchsorted puts
NaN at the end. r_NoAudCue trials are blinded and excluded, so this is likely rare, but the
36 odd-delay trials of T-F07 are not excluded. Fix: the filter of I6, finite event times and a
delay within 0.05 s of 2.0 s on every used plain trial, with the count dropped in the record.

I19. The distractor's pre window and the early onset's read window overlap in time on the plain
lick-left trials that serve both, and the late read window ends at the go cue. Anticipation of
the go cue in the last 0.4 s sits in the late read window for both groups, so it cancels in the
difference only if the two groups anticipate alike, which I1 says they may not. Fix: the
pre-window admission of I1 and a sensitivity row with the late read window at 0.4 to 0.1 s
before the go cue.

I20. The negative controls cannot catch I1, I2 or I9. The random axis is unreadable and the
shuffled labels split one group against itself, so a sensory copy, a composition difference or
a lick-driven selection passes both. This is seed threat 8 and the fly's T12 in the mouse. Fix:
the light axis of I9 as a readable non-plan axis, and the pre-window matched groups of I1, both
in the controls script.

I21. The protocol fixes its design constants, but the draft numbers were produced the same day
before this audit, and the author has seen them, including S5's flip shares from the scout (64%
early, 40% late). Seed threat 7. Fix: the report dates the protocol, the draft run and the
audit, lists every constant changed after the draft with its reason, and keeps the draft's
`summary.json` in the record.

I22. The 95% span rule and the trials-outside-span count hide which trials go. The dropped
trials are the session's ends, where no-response trials concentrate, so the rule interacts with
I1 and with drift. Fix: report the trial-id range kept per session and the share of each group
inside it.

Can the protocol as written fail its own prediction? Yes. The admission test, the positive
control and the ordering can all come out against the law, and the draft already shows the
positive control not met, vS1 less ALM late at 0.13 (0.06 the other way to 0.34), with ALM's
follow shares within a few hundredths of vS1's. The trouble is that the draft cannot tell a
mouse whose motor cortex follows the distractor from an instrument that reads the light and a
disengaged group of trials. The one change that matters most is I1 with I2: select the plain
groups and the distractor groups by the same rule, trial type and pulse timing with no outcome
read, report the trials the tolerance removes, and make the pre-window difference part of the
admission. Without it every ALM number compares a responded, engaged plain group against a
distractor group a third of which may hold no plan at all, and the hold share then measures the
mouse's attention and not its plan.
