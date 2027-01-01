# Does ALM with the other areas predict the lick better than ALM alone

DANDI 000363, the read half, under the rules in `docs/bio/2026-12-17_map_areas_rules.md` and
`docs/bio/2026-12-17_map_areas_split_half.md` (D-449 to D-451). The test ran once, at 9b88688, on 17
December 2026. No trial of the score half and no silenced trial entered.

## Result

ALM already carries what the other areas carry. The reading is the same without the medulla.

| quantity | four areas | without the medulla |
|---|---|---|
| S, what the other areas add, as a share of ALM's slope | -0.19 (-0.33 to -0.04) | -0.16 (-0.32 to 0.01) |
| bar on S | 0.25 | 0.25 |
| T, what ALM adds, as a share of the other areas' slope | 0.68 (0.36 to 1.01) | 0.56 (0.23 to 0.90) |
| ALM's slope | 0.21 (0.14 to 0.27) | 0.21 (0.14 to 0.28) |
| the other areas' slope | 0.13 (0.08 to 0.17) | 0.14 (0.09 to 0.19) |
| sessions, mice, trials | 77, 25, 12,039 | 73, 23, 11,614 |
| units outside ALM | 13,761 | 12,533 |

Intervals are 95% over mice. A slope is the rise in the chance of a lick to the instructed side for
each unit of end position, where the two sides sit at 1 and minus 1, with the units' noise taken
out.

## The question as first asked

Read as recorded, the joint coordinate does predict the lick more strongly than ALM alone. Its slope
is 0.144 against 0.120, a ratio of 1.19 (1.05 to 1.34). The rules said before the run that this
decides nothing, since adding units gives the same rise when every area carries one state. With the
units' noise taken out, the other areas add nothing that ALM lacks.

## What this means for the proposal

D-449 recorded a proposal that three results share one cause, a state held across areas. For the
weak link from the end position to the lick, this result counts against it: the striatum, the
thalamus, the midbrain and the medulla do not hold a lick signal that ALM lacks.

It does not rule out that these areas hold a copy of what ALM holds, since a copy would add nothing
here. Chen et al. 2024 found that "maintenance of choice-related activity in these areas required
input from ALM" ([10.1016/j.cell.2023.12.035](https://doi.org/10.1016/j.cell.2023.12.035)), which
fits a copy. The same finding makes a copy a weak explanation of the drive share of about half,
since it should fade while ALM is silenced. An earlier version of this report said that a copy could
carry the goal through the silencing. That sentence is withdrawn.

Under D-452 the proposal is recorded as not supported for the weak link, and as open for the drive
share and the own-choice share. Where the missing part of the link lies is a new open question. It
could be in areas that were not read, or in time, after the go cue. It has no rules yet.

## What to keep in mind

1. S is below zero, not at zero. ALM's own units, dealt into two groups in gate 1, gave -0.18 (-0.42
   to 0.05), so part of this may come from the method on real units. If all of it did, the upper end
   would move from -0.04 to about 0.14, which is still below the bar.
2. A value below zero could also mean that ALM and the other areas share activity that has no tie to
   the lick, such as arousal or movement. This test does not separate the two.
3. T is above zero, so ALM holds something tied to the lick that the other areas do not show. It
   carries no reading of its own under the rules, since S decides first.
4. The four areas are pooled, and the mix differs by session. 37 of the 80 sessions hold two or more
   of them. Units elsewhere in cortex, in the pons and in the cerebellum were not read.
5. "ALM already carries it" means that the other areas add less than a quarter of what ALM gives,
   the bar set before the run.

## The gates

| gate | asks | found |
|---|---|---|
| 1, known answer | S and T wholly below 0.25 with ALM's units dealt into two groups | passed: S -0.18 (-0.42 to 0.05), T -0.15 (-0.45 to 0.15) |
| 2 | ALM's slope above zero | passed: 0.21 (0.15 to 0.28) |
| 3 | planted cases at the real unit counts read correctly | passed: 97 to 100% with one state, 100% with two |

In gate 3, slow noise of ALM's own read as "the lick follows the other areas" in 27% of runs, and in
26% without the medulla. That reading did not come up here.

## Each area alone, as description

| area | units | sessions, mice | slope |
|---|---|---|---|
| striatum | 3,045 | 31, 13 | 0.08 (0.04 to 0.13) |
| thalamus | 6,038 | 27, 13 | 0.12 (0.04 to 0.20) |
| midbrain | 3,219 | 35, 13 | 0.17 (0.08 to 0.25) |
| medulla | 1,190 | 15, 7 | 0.03 (0.00 to 0.07) |

The sessions and mice differ between the rows, so the areas are not compared here.

## Data read

4.01 GB were streamed in 18 minutes and no source file was saved. 15 MB of spike counts are kept
outside git. The records are `known.json`, `counts.json`, `planted.json`, `spikes.json` and
`test.json` in this folder. `alm.json` is the first version's failed gate.
