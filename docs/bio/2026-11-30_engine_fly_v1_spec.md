# Engine fly v1: spec

Approved by Aarushi at her second reading on 30 November 2026. Her rulings at the first reading, the
same day, are written in: the scene's pull from the record, the gate carried through the compass as
a derived row that must reproduce the measured 0.12, the goal valley's stiffness from the return
after the light, K a convention, the readability mask at random, the two locks withdrawn with
section 6 rewritten, and the record's numbers in every preset. Nothing has run.

Corrected on 30 November 2026, after the approval, by Aarushi's ruling on #227: the plateau's rate is
0.23 per s and not 0.12, with τ near 4 s as `docs/bio/fly_instrument_design.md` has it. The 550 deg²
plateau is a variance of the change, which levels at sigma² over the rate, and the 0.12 had read it
as the variance of the place, which levels at half of that. The rate sets nothing in the engine.

The fly slot shows the engine's parts and equation on a second landscape (D-212): wiring and
presets from measured rows, the presets that reproduce the scouts' readings labelled as
reproductions, not predictions. The mouse slot, its tags and its rows do not change, and no
held-out trial, fly or recording is read.

## The state

Two rings, in degrees, each on the circle with the filter's transition wrapped at ±180°
(`docs/bio/fly_instrument_design.md`): the goal z_g, the FC2 bump, the store, and the compass z_c,
the EPG bump, the heading channel's state, fed by the scene and by the fly's turning and read by the
comparator against the goal. Each follows the mouse's equation, dz = f(z) dt + inputs + σ dW, with f
periodic, by the engine's Euler step of 1 ms. The fly's heading h turns by the comparator in closed
loop and follows the preset's scene course in open loop.

## The landscapes, one form each

- Goal ring: a single valley at the goal g on an otherwise flat ring, f_g = -k_g d for |d| < w_g
  and 0 beyond, d = z_g less g wrapped. g is set by the preset, not by anatomy, and the ring is flat
  beyond the valley since D-266 placed the 54 stable stretches anywhere (U², p 0.42). The stiffness
  k_g is set from the return after the light, 0.4 to 0.9 per s carried as the interval, the log of
  the landing's distance over the bound of about 14° over the time to settle, from 87° in 2.1 s at
  site A and 47° in 3.0 s at site B (D-266), grade B. The plateau's 0.23 per s, sigma² over the
  550 deg² plateau with τ near 4 s (corrected, above), stands beside as a limit and sets nothing,
  since D-271 showed a plateau appears on a flat ring under the authors' selection. The return's
  own rival, a reset of the goal by the heading, is named in the row. The width w_g is at least the
  landings' distance from the old goal from which the bump returned, about 87° at site A.
- Compass ring, chosen between two forms on D-273's records as development data: (a) a shallow pull
  everywhere toward the pre-push place c, f_c = -k_c sin(z_c less c), or (b) a basin of finite
  width at c on a flat ring, f_c = -k_c d for |d| < w_c and 0 beyond. Each form's numbers are
  fitted by least squares to figure 5's mean share in bump shifting and three-site power at 90° to
  180°, and the form kept is the one whose engine runs come nearer figure 4's settled-share
  distribution by the Kolmogorov distance. The rival, the fly steering its compass back through its
  wings, is written beside as unseparated. Grade B.
- The scene to the compass: z_c is pulled toward the scene's angle plus an offset o, the pull set so
  that a 90° bar jump moves the compass 62° per fly, 0.69, the record's number (D-267). o is a
  parameter a preset sets, rewritten by training by a share of the attempted shift, 0.84 to 0.89,
  retained at 0.79 and 0.86 at 195 s and inside the trained span only (D-274). v1 has no learning
  rule.

## The channels

- Direct, goal ring: the 30 s light pulls z_g toward the lit site, its strength set so that the
  landing share at the light's end is 0.69 (D-266).
- Direct, compass ring: the light pulls z_c toward its site, its strength per setting and distance
  set from D-273's at-site shares over readable landings.
- Input through the heading channel: the scene reaches the goal through the compass. The measured
  number is 0.12 (0.03 to 0.14), the goal's movement per degree of the scene's jump (D-275), and the
  engine must reproduce it. The engine carries the compass-to-goal gain as a derived row, 11 / 62 =
  0.18, labelled derived, grade B, the row saying that it is a ratio across two populations of flies,
  FC2 in some and EPG in others. A test checks that the composed scene-to-goal gain, 0.69 times
  0.18, comes out at 0.12 within sampling noise. A later measurement of the compass-to-goal gain in
  one population of flies replaces the derived row.
- The comparator: the fly's turning is K sin(g less h), with K = 1 as a convention, grade E, the row
  saying so and naming the wing-beat read of D-273's lock as what would measure it.

## The parameters

Every number loads from a row under "Species slots" in `docs/bio/engine_parameters.md` by a key
`fly.*` of the engine's load list, and the engine refuses the fly with a parameter that has no row.
Rows that exist: the read errors 7.0° and 12.1°, σ_g 11.5° per √s, the drift, and the floor's shares.
The readability mask marks each simulated frame unreadable at random at the row's share, seeded, and
its row says in one line that real unreadable frames come in runs and the mask does not, a v1
simplification. Rows added at grade B: k_g with its interval, w_g, the compass form with its fitted
numbers, the scene's pull, the derived compass-to-goal gain, the training share and retention, and
the light strengths, and K at grade E, each written by a script from its record, none typed by hand.

## The entry point

`run_trial(TrialSpec(species="fly", ...))` returns the goal path, the compass path, the turning and
the readable mask. A fly trial gives the goal, the scene's angle course, bar jumps with time and
size, lights with ring, site, strength, on and off, training with attempted shift and span, the
duration and the noise. The ring toy's simulator moves into the engine, and the toy imports it.

## The presets, each a reproduction, with the record's numbers

- Maimon light, two sites, 30 s: landing share 0.69, return 94% against 33% at the antipode, D-266.
- Maimon bar jump of 90° either way: the compass moves on 91% of readable jumps against 54% at sham
  onsets, by 62° per fly, and the goal on 75% against 56%, by 11°, D-266 and D-267.
- Kim 2017 bump shifting by distance: at the site in 58%, 76% and 89% of readable landings, D-273.
- Kim 2017 three-site power: 84% to 99% by strength tertile, 88% to 96% by distance beside, and the
  time course's fall to about 0.3 to 0.5, D-273.
- Kim 2017 control: 1% to 3%, D-273.
- Kim 2019 training: the shift 0.84 to 0.89 of the attempted, retained at 0.79 and 0.86 at 195 s,
  and 82° inside against 30° outside in the one 60° group with angles outside, D-274.

## The prediction table

The two rows the scouts' third lines named are entered as exploratory readings at grade B, not as
registered tests: Kim 2017's decay of the mean share with the wing-beat rival, and Kim 2019's
locality against a global shift. The reason is written in each: D-273's figure 5 read the decay on
every Kim 2017 fly and D-274's step 4 read the locality on every partial-mapping fly, so neither has
data no step has read, and a lock needs such data. No fly row says hit or miss.

## After the slot

The two locks are withdrawn. In their place, from the inventories alone with no positions read,
every subset of Kim 2017 and Kim 2019 that step 4 did not read is listed with what it holds. Kim
2017's visual-shifting sessions, a push on the compass by the bar, are the first candidate: the
compass landscape set on the light pushes predicts the response to an input push on the same ring,
the engine's own claim that two channels meet one landscape. Kim 2019's unread experiments are the
second. One claim with its rival is proposed for each, as a prediction onto an unread subset, and
the work stops there for Aarushi's reading. No lock is drafted in this brief. L-06, recorded for her
to confirm, asks every future scout to declare an unread subset at its licence gate.

## Out of scope in v1

- A learning rule: o is set by the preset. A measured time course of the mapping would bring it in.
- Two bumps competing: Kim 2017's two sites lit at once, unread. Reading those sessions would.
- A connectome: each ring is one state. A measured weight table would.
