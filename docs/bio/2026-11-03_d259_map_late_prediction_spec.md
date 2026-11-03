# D-259 spec: the engine's registered prediction on 000363's late-light set

For Aarushi to read twice before anything builds. Nothing here has run. Her four rulings on the
open choices are in it. What remains Claude's setting is marked as such.

## What is predicted

The share of wrong licks on the score half's late-light silenced trials, for each site, left ALM,
right ALM and both, and each instructed side apart, with a 95% interval, since the reset point
sits at a different distance from each side's well. Each site's pool over its two sides, each side
weighted by its trials, is reported beside. Every number is written into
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

## Steps, each on the fit half, positions only, before any score

1. A disk and transfer estimate before any spike is read, as D-203 ruled for every spike pass.
2. The spike pass on the late-light sessions' ALM units, streamed, and each session's decode, read
   sigma and R from its fit half's undisturbed drift trials, as the early-light pass did. A session
   enters with a positive multi-lag slope (D-123) and at least 40 units (decision 5).
3. The late light's profile, its onset, time at full power and ramp, from the trials' light events,
   the medians, as the engine's light row for the late set.
4. Each site's reset point and rate, read as D-258's repaired read reads every other site (D-260):
   the reset point the silenced trials' mean over the light's last 300 ms at full power, when the
   state has settled under it, both instructed sides together, as a share of the gap between the
   undisturbed sides' means in the same bins, 0 at the left-instructed mean and 1 at the right,
   placed between the engine's wells, and the rate the pull at which each side's mean closes on it
   over the light's first 200 ms, on a grid to 200 per second, a rate at the grid's top meaning the
   collapse finishes inside the first 50 ms bin. The late light falls in the delay's last 0.5 s,
   inside the window the axis is built on, where the gap is widest and the level steadiest.
5. SC043's own reset point and rate the same way on its light trials.
6. The light-off gate: the engine's undisturbed wrong-lick share must hold the fit half's observed
   undisturbed wrong-lick share inside its interval, or the row reads not a prediction (D-169).
7. The widths, on twins of the scored sessions at their size, trial counts and read sigmas, with
   the reset-point truth: W against the same engine pulling toward zero, the form D-258 retired,
   and W' against the no-push engine, which predicts the undisturbed rate, each twice the gap
   between the reset-point engine and that rival, per site and side.

## The engine

Chen's fitted store and its stable-point starts, the behavioural sigma, each session's read sigma
times 0.453 (D-253), the comparator's measured lapses borrowed from Chen, 0.122 and 0.127, and
stated as borrowed, the comparator instant at the go cue (D-254), and the direct channel a pull
toward each site's reset point at its measured rate under the late light's profile (D-258). The
late set enters the engine as a dataset of its own, with its light row from step 3 and its noise
record from step 2. Nothing is fitted to a flip rate. The interval is over 1,000 resamples of
sessions, the reset points and rates read again on each.

## The reading, fixed before the score

The control first: SC043's predicted wrong-lick share on its light trials, from its own reset point
and rate, must hold its fit half's observed undisturbed wrong-lick rate inside its interval, or the
push model is reading light and the row reads not a prediction. Then the gate of step 6. With both
passing, each site and instructed side is read on its own: a hit when its interval holds the
observed share and is narrower than both W and W', so that a hit beats both a wrong reset point and
no push at all, and a miss otherwise. The score half is read once, on Aarushi's "score", through
the lock's scoring path, and nothing is refitted after it.

## Claude's settings, open to her correction

Taking the late light's profile from the medians of the trials' light events, reading SC043's
undisturbed rate from its own fit half, and computing the widths per site and instructed side.
