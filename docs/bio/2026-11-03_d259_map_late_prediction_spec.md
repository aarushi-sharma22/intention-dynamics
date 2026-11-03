# D-259 spec: the engine's registered prediction on 000363's late-light set

A draft for Aarushi to read twice before anything builds. Nothing here has run. Marked choices are
Claude's settings, open until she rules on them.

## What is predicted

The share of wrong licks on the score half's late-light silenced trials, by site, left ALM, right
ALM and both, each instructed side weighted by its trials, with a 95% interval. It is written into
`docs/bio/engine_predictions.md` and committed before the lock's scoring path opens.

## The data

DANDI 000363's late-light set: 122 sessions from 19 mice, the light at 5.5 mW coming on 0.5 s
before the go cue and running to it, at the end of a 1.2 s delay, so that the plan has settled and
production does not enter. 12,773 light trials, a median of 107 a session. No test has touched it:
v3 read the 46 early-light sessions only (D-203 to D-211). The lock of D-204 holds the outcome and
the lick of every score-half trial and every silenced trial (its SHA-256 recorded in D-204), and the fit
half's undisturbed outcomes stay readable (D-200). SC043, a mouse with no opsin, has 634 light
trials in 6 files of this set and is the registered control (D-203).

## Steps, each on the fit half, positions only, before any score

1. A disk and transfer estimate before any spike is read, as D-203 ruled for every spike pass.
2. The spike pass on the late-light sessions' ALM units, streamed, and each session's decode, read
   sigma and R from its fit half's undisturbed drift trials, as the early-light pass did. Choice:
   a session enters with a positive multi-lag slope (D-123) and at least 40 units (decision 5).
3. The reset point of each site: the mean decoded position of the fit half's silenced trials over
   the light's last 300 ms, on the engine's own coordinate, both instructed sides together, since
   D-225 found the silenced state collapses to one place whatever the instruction. Choice: the
   pull's rate toward it, read from the same trials as the rate at which the mean closes on the
   reset point over the light's first 200 ms, an exponential fitted to the 50 ms bins.
4. The control: on SC043's light trials, the shift of the mean position from its undisturbed mean
   over the same window. If its interval excludes zero, the reset read is reading light and not
   silencing, and the row reads not a prediction.
5. The light-off gate: the engine's undisturbed wrong-lick share must hold the fit half's observed
   undisturbed wrong-lick share inside its interval, or the row reads not a prediction (D-169).
6. The width: twins of the scored sessions at their size, trial counts and read sigmas, with the
   reset-point truth, and W, twice the gap between the engine with its reset-point pull and the
   same engine pulling toward zero, the form it replaces (D-258). Choice of that rival.

## The engine

Chen's fitted store and its stable-point starts, the behavioural sigma, each session's read sigma
times 0.453 (D-253), the comparator's measured lapses borrowed from Chen, 0.122 and 0.127, and
stated as borrowed, the comparator instant at the go cue (D-254), and the direct channel as D-258
sets it, a pull toward each site's reset point at its measured rate under the light's profile.
Nothing is fitted to a flip rate. The interval is over 1,000 resamples of sessions, the reset
points and rates re-read on each.

## The reading, fixed before the score

A hit when the gate holds, the control passes, the interval holds the observed share and it is
narrower than W. A miss when the gate holds and the control passes and the interval does not hold
it. Not a prediction when the gate fails or the control fails. Each site is read on its own and the
row states all three. The score half is read once, on Aarushi's "score", through the lock's scoring
path, and nothing is refitted after it.

## Open for Aarushi

The session rule of step 2, the reset window and the rate's measure in step 3, the rival that sets
W in step 6, and whether sides are pooled per site or predicted apart.
