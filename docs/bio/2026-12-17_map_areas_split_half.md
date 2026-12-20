# The areas test stopped at gate 1, and the change made to it

Status: written on 17 December 2026 and accepted under D-451 at cd978ec. These are the rules in
force for how the noise is taken out, the bar and the readout. Everything else stands as in
`2026-12-17_map_areas_rules.md`. The change was made after ALM's own strengths were seen and before
any unit outside ALM was read.

The test ran once on 17 December at 9b88688. Its result is in `reports/bio/areas/report.md`.

## What happened

The rules approved under D-450 carry every strength to unlimited units along a straight line. Gate 1
checks that line on ALM alone, with the licks of the read half. It was run at f692c55 on 12,419
trials in 80 sessions of 25 mice.

| quantity, ALM alone | value (95% over mice) |
|---|---|
| strength with all units | 0.33 (0.09 to 0.57) |
| strength with half of them | 0.20 (0.04 to 0.36) |
| strength with a quarter | 0.08 (0.00 to 0.15) |
| strength with all units, foretold from halves and quarters | 1.02 (-0.09 to 2.14) |
| ratio of foretold to measured | 3.08 (-0.08 to 6.23) |

ALM's strength is descriptive. Chen 2021's 1.17 comes from different units and another coordinate,
so the two are not compared (D-451).

Gate 1 asks for a ratio of 0.9 to 1.1, so it fails and the test stops. Gate 2 passes, since ALM's
strength has an interval above zero.

## Why

Both reasons are faults in the design and not findings about the brain.

1. A quarter of a session's ALM units is 10 to 49 units. In some sessions so few units hardly
   separate the two sides, and the scale that puts the sides at 1 and minus 1 blows up. One session
   then holds nearly all of the variance. This was read from the coordinates alone, without the
   licks.
2. The gate could hardly be passed. On simulated units that all read one state, with these sessions'
   counts and reading noise, 1 run in 40 passed. The median ratio was 1.32, and 1.63 with a weaker
   tie to the lick. The simulation behind the approved rules added noise to each coordinate and did
   not build coordinates from units, so it did not show this.

The line therefore also gives too high a value for unlimited units, and the shares A and B cannot be
trusted even where the gate would pass.

## The change

Only the way noise is taken out changes. The question, trials, units, areas, the run without the
medulla and the rule of one test stay as approved.

1. The units of each set are split at random into two halves, and each half gives its own
   coordinate. The two halves share the state and not their units' noise. What they have in common
   is therefore the state, and no projection is needed.
2. ALM's slope is the covariance of ALM's end position with the lick, divided by the covariance
   between its two halves. The other areas' slope is found in the same way. Both are the values that
   unlimited units would give.
3. S is what the other areas add: their covariance with the lick that is left once ALM's slope has
   been taken out, as a slope, divided by ALM's own slope. It is 0 when the areas share one state,
   and 1 when the other areas hold as much again. T is the same with the roles exchanged.
4. Covariances are taken within a session and side, on trials that did not train the coordinate.
   Each session counts by the inverse of its coordinates' scatter. The result is averaged over 20
   splits, and intervals leave out one mouse at a time.

The readings keep their wording. The bar becomes 0.25 on S, so "ALM already carries it" means that
the other areas add less than a quarter of what ALM gives. S is not the old share A in another unit.
The case with a third of the drive outside ALM sat at 0.81 on A, on the bar, and sits at 0.43 on S,
above it.

| S | T | reading |
|---|---|---|
| wholly below 0.25 | anything | ALM already carries what the other areas carry |
| wholly above 0, not wholly below 0.25 | wholly above 0 | held between ALM and the other areas |
| wholly above 0, not wholly below 0.25 | reaches 0 | the lick follows the other areas, and ALM adds little |
| anything else | anything | not settled |

"The lick follows the other areas" is reported with a caveat: slow noise of ALM's own gives the same
reading in about a quarter of simulated runs. It counts only if it holds in the run without the
medulla (D-451).

Gate 1 becomes a check with a known answer. ALM's units are split at random into two groups, and one
plays the other areas. The groups hold the same state, so both S and T must be wholly below 0.25.
Gate 2 stays, and gate 3 is repeated with the real unit counts before any outside unit is read.

This drops one part of D-448's regression. The slope is linear and leaves out the early position.
The session's own rate of correct licks stays, since every covariance is taken within a session and
side.

## What the simulation says about the change

Here units are simulated and coordinates are built from them by the shared rule, with the 80
sessions' trial and ALM unit counts. The other areas have 100 units a session. Each case has 100
runs.

| planted case | S, with half its interval | reading |
|---|---|---|
| gate 1, two groups of ALM units | -0.04, 0.08 | passes in at least 98% |
| gate 1, weaker tie to the lick | -0.06, 0.15 | passes in at least 88% |
| one state, all areas read equally well | -0.03, 0.06 | ALM already carries it, 100% |
| one state, other areas read worse | -0.07, 0.12 | ALM already carries it, 100% |
| one state, other areas read four times better | 0.00, 0.04 | ALM already carries it, 100% |
| one state, weaker tie to the lick | -0.04, 0.12 | ALM already carries it, 97% |
| one state, ALM with some slow noise of its own | 0.15, 0.08 | ALM already carries it, 74%, follows the others, 26% |
| one state, ALM a poor copy of it | 1.03, 0.20 | the lick follows the other areas, 99% |
| two states, all areas read equally well | 1.04, 0.10 | held between them, 100% |
| two states, noisier lick | 1.07, 0.14 | held between them, 100% |
| two states, other areas read worse | 1.32, 0.20 | held between them, 100% |
| two states, other areas with a third of the drive | 0.43, 0.06 | held between them, 100% |
| two states, very weak tie to the lick | 1.07, 0.33 | held between them, 100% |

The approved version left the poor copy and the third of the drive unsettled in most runs. This one
reads both. It still cannot tell slow noise of ALM's own from a state that ALM lacks, and the units
in this simulation share no noise beyond that. The mice may be less orderly, which is what the new
gate 1 tests.

## Details fixed before any outside spike is read

1. Gate 1 passed at dbb8613, on ALM's units dealt into two groups. S was -0.18 (-0.42 to 0.05) and T
   was -0.15 (-0.45 to 0.15). ALM's slope was 0.21 (0.15 to 0.28), so gate 2 passed too.
2. Both values in gate 1 lie a little below zero, as they do in the simulation. This makes the test
   slightly slower to say that the other areas add something.
3. A session enters when the number of outside units recording on its trials is at least 40 at the
   median trial. The trials stay ALM's. A unit's recording span runs from its first to its last
   trial with a spike, as for ALM. Outside that span its rate is its mean over the trials it
   records.
4. The plain comparison is reported beside the result and is not read. It gives the slope of the
   lick on the end position as recorded, for ALM, for the other areas and for the joint coordinate
   of the approved rules.
5. The description for each area alone is its number of units and its slope. It gives no S or T, so
   it cannot serve as a second version of the test.
