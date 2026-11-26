# D-259 spec: the engine's registered prediction on 000363's late-light set

Approved by Aarushi on 3 November after her second reading (D-259). Her rulings on the open
choices and D-261 are in it, with her approval of Claude's three settings and of the reading of
the pull's rate and magnitude. Order: the disk and transfer estimate, the spike pass, steps 3 to 7,
the prediction and its intervals written into the table and committed, then her "score".

## What is predicted

The share of wrong licks on the score half's late-light silenced trials, for each site, left ALM,
right ALM and both, and each instructed side apart, with a 95% interval, since the light moves each
side's plan a different distance toward the other side's well. Each site's pool over its two sides,
each side weighted by its trials, is reported beside. Every number is written into
`docs/bio/engine_predictions.md` and committed before the lock's scoring path opens.

## The data

DANDI 000363's late-light set: 122 sessions from 19 mice, the light at 5.5 mW coming on 0.5 s
before the go cue and running to it, at the end of a 1.2 s delay, so that the plan has settled and
production does not enter. 12,773 light trials, a median of 107 a session. No test has touched it:
v3 read the 46 early-light sessions only (D-203 to D-211). The lock of D-204 holds the outcome and
the lick of every score-half trial and every silenced trial, its SHA-256 recorded in D-204, and the
fit half's undisturbed outcomes stay readable (D-200).

The sessions: the VGAT sessions with a sigma, in the model-based set as D-205 drew it for the early
light. SC013's sessions are reported apart under D-205. SC043, a mouse with no opsin, 634 light
trials in 6 files, is inside the set as the registered control (D-203).

## The direct form (D-261)

The registered direct channel is D-253's form, a pull toward the middle of the coordinate under the
light, dz = -g r(t) z dt, with r(t) the light's profile. Its rate g is the one free number, and its
magnitude is what g does over the light's profile, the share of the way to the middle the plan is
moved by the light's end. That is Claude's reading of "a rate and magnitude", open to her
correction. The form and its fit are set on the development rows of Chen and Inagaki, positions
only, as Inagaki's g was fitted for the cross-lab spec's stable-point starts (D-169): by the grid
filter on the fit half's silenced trials' bins under the light, from stable-point starts, with
Chen's drift held and each session's own sigma and R.

Why not the reset-point form of D-258 and D-260: the decoded position under the light reads the
silenced population, not the plan, and the plan recovers, Chen's hemispheres back to 0.85 to 0.91
of control by the go cue (D-225). Read as raw positions or as shares of the undisturbed gap, the
reset-point form missed every development row it ran on, Inagaki's bilateral row at 50.75% with
the light against 20.62% and 000363's early-light displacements in 1 of 6 cells, where D-253's pull
toward the middle held all 6 and missed Inagaki's row by less, 28.61%. The reset-point form is
reported beside the registered prediction as a secondary and is not registered.

## Steps, each on the fit half, positions only, before any score

1. A disk and transfer estimate before any spike is read, as D-203 ruled for every spike pass.
2. The spike pass on the late-light sessions' ALM units, streamed, and each session's decode, read
   sigma and R from its fit half's undisturbed drift trials, as the early-light pass did. A session
   enters with a positive multi-lag slope (D-123) and at least 40 units (decision 5).
3. The late light's profile, its onset, time at full power and ramp, from the medians of the trials'
   light events, as the engine's light row for the late set.
4. Each site's pull, its rate and so its magnitude, read on the late set the same way the
   development rows read theirs: g by the grid filter on the fit half's silenced trials' bins under
   the light, from stable-point starts, Chen's drift held, each session's sigma and R. The
   undisturbed sides' means over the light's window are reported beside, to show where the middle
   sits there. The secondary's reset point and rate are read as D-260 reads them. A stated limit:
   g is read from the fit half's bins under the light, where the decode reads the silenced
   population, so it is a phenomenological rate of the decoded collapse, chosen because it
   predicted the development rows better than the alternative, and the twins of step 7 carry the
   same read so that W reflects it.
5. SC043's own pull the same way on its light trials.
6. The light-off gate: the engine's undisturbed wrong-lick share must hold the fit half's observed
   undisturbed wrong-lick share inside its interval, or the row reads not a prediction (D-169).
7. The widths, on twins of the scored sessions at their size, trial counts and read sigmas, with
   the registered form's truth: W against the reset-point form, the form the registered one has to
   beat, and W' against the no-push engine, which predicts the undisturbed rate, each twice the gap
   between the registered engine and that rival, per site and instructed side.

## The engine

Chen's fitted store and its stable-point starts, the behavioural sigma, each session's read sigma
times 0.453 (D-253), the comparator's measured lapses borrowed from Chen, 0.122 and 0.127, and
stated as borrowed, the comparator instant at the go cue (D-254), and the direct channel D-253's
pull toward the middle at each site's g from step 4, under the late light's profile. The late set
enters the engine as a dataset of its own, with its light row from step 3 and its noise record from
step 2. Nothing is fitted to a flip rate. The interval is over 1,000 resamples of sessions, each
site's g read again on each.

## The reading, fixed before the score

The control first: SC043's predicted wrong-lick share on its light trials, from its own pull, must
hold its fit half's observed undisturbed wrong-lick rate inside its interval, or the push model is
reading light and the row reads not a prediction. Then the gate of step 6. With both passing, each
site and instructed side is read on its own: a hit when its interval holds the observed share and is
narrower than both W and W', so that a hit beats both the reset-point form and no push at all, and
a miss otherwise. A prediction with a sign the engine cannot fix, because an interval crosses the
hill, is reported as not a prediction, not as a miss. The secondary is reported beside, not read.
The score half is read once, on Aarushi's "score", through the lock's scoring path, and nothing is
refitted after it.

## Settings approved by Aarushi

The late light's profile from the medians of the trials' light events, SC043's undisturbed rate from
its own fit half, and the widths per site and instructed side.

## Corrections before the score

D-262: step 7's twins run with each ball at its session's read sigma, the twins' convention since D-205, the first run at the engine's behavioural sigma kept beside, with a stated limit, that the twins' decode collapses toward the middle under the light where the mice's does not, so W and W' carry the twins' collapse. D-263: the paragraph on why the reset-point form is not registered credits D-253's pull with 000363's early-light displacements, 6 of 6. Under D-253 those rows ran as D-206's constant force. The pull at D-261's g holds all 6 (`reports/bio/engine/rows_pull_d261.md`). The hill reading is confirmed: a cell's interval crosses the hill when the 95% interval of its mean plan position at the read contains the ridge at -0.257.
