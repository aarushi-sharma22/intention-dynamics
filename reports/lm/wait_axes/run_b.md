# Run B: noise on Gemma's depth axis

Run on 18 December 2026 under D-468, D-469 and D-471 to D-474, on the 800 read-half episodes of
Part 1's second version, with `scripts/lm/noise_run_b.py` at 62fe727. The deciding size, 0.75 of the
gap, ran first and off mains, and its verdict was recorded under D-473. The other sizes ran on mains
and then off mains above 20% (D-472 to D-474). The run was held twice off mains, for 14 minutes and
for 2 hours 19 minutes, and the times below leave the holds out. At every size from 0.25 to 1.5 of
the gap the table of the bars says against both clauses. The numbers are in `run_b.json`, and the
0.75 entry there is the same, number for number, as the one judged alone in `run_b_decides.json`.

## The check before any noise

At size 0, 40 episodes gave Part 1's scores and readings exactly, a difference of 0.0. The noise in
the pair's plane moved each own reading by its draw, the random plane moved neither, and the draws
had a spread of 1.006 (`run_b_check.json`).

## The sizes

The gap is 4.28 noise units at layer 15. Tier 3 is the share of answers that follow a push of the
given size, less the share that follow a random push of the same size, with a bar of 0.20. Tier 4 is
the share of the margin lost when the state is moved to the midpoint, and when it is moved at random
by the same amount.

| share of the gap | 0.25 | 0.5 | 0.75, deciding | 1 | 1.5 |
|---|---|---|---|---|---|
| noise units | 1.07 | 2.14 | 3.21 | 4.28 | 6.42 |
| tier 1, score against its line | 0.447 against 0.177 | 0.426 against 0.177 | 0.391 against 0.178 | 0.371 against 0.177 | 0.338 against 0.176 |
| tier 2, share of a push left, toward and away | 0.85 and 0.85 | 0.85 and 0.85 | 0.84 and 0.85 | 0.85 and 0.85 | 0.84 and 0.86 |
| tier 2, power | 0.94 | 0.94 | 0.94 | 0.91 | 0.94 |
| tier 3, push of 1 unit | 0.101 | 0.081 | 0.055 | 0.045 | 0.045 |
| tier 3, push of 2 units | 0.204, passes | 0.161 | 0.118 | 0.102 | 0.079 |
| tier 3, push of 3 units | 0.302, passes | 0.239, passes | 0.181 | 0.149 | 0.114 |
| tier 4, margin lost to the removal | 1.08 | 1.06 | 1.00 | 0.98 | 0.81 |
| tier 4, margin lost to a random move | 0.00 | -0.03 | 0.02 | 0.00 | 0.00 |
| margin | 0.195 (0.139 to 0.251) | 0.150 (0.102 to 0.198) | 0.125 (0.084 to 0.166) | 0.107 (0.066 to 0.149) | 0.085 (0.045 to 0.125) |
| right with no push | 0.695 | 0.650 | 0.625 | 0.608 | 0.585 |
| what the table of the bars says | against both clauses | against both clauses | against both clauses | against both clauses | against both clauses |

Tier 1 passes, tier 2 does not pass and tier 4 passes at every size. The limit of tier 2 at a
narrowing gap, recorded under D-469 item 3 and D-473 item 1, stands beside tier 2 at every size.

## Beside the twins of a carried state

| share of the gap | 0.25 | 0.5 | 0.75 | 1 | 1.5 |
|---|---|---|---|---|---|
| tier 3 in twins | 100% | 100% | 100% | 99% | 63% |
| tier 3 measured | passes | passes | fails | fails | fails |
| margin in twins | 0.195 | 0.183 | 0.168 | 0.151 | 0.123 |
| margin measured | 0.195 | 0.150 | 0.125 | 0.107 | 0.085 |

## The rows described only

| row | noise | margin | margin lost to the removal | lost to a random move | right with no push |
|---|---|---|---|---|---|
| Part 1, no noise | none | 0.200 | 1.14 | 0.03 | 0.700 |
| the pair's plane | 0.75 of the gap | 0.125 (0.084 to 0.166) | 1.00 | 0.02 | 0.625 |
| the whole state | 0.75 of the gap, every direction | 0.098 (0.069 to 0.126) | 0.96 | -0.01 | 0.598 |
| a random plane away from the pair's words | 1.5 of the gap | 0.196 (0.132 to 0.261) | 1.09 | 0.01 | 0.696 |

In the whole-state row, 0.89 of a push toward the other answer is left at layer 23 and 0.88 of a
push away.

## What it shows

1. At every size from 0.25 to 1.5 of the gap the band holds a state at the end of the wait, the
   state keeps about 0.85 of a push in both directions, and moving it to the midpoint takes the
   margin while a random move of the same size takes none. The table of the bars says against both
   clauses at every size, as the twins of a carried state expected.
2. The margin falls steadily with the noise, from 0.195 at 0.25 of the gap to 0.085 at 1.5, and its
   interval stays above zero at 1.5. Above 0.25 of the gap it is below the twins' margin at every
   size.
3. Tier 3 passes at 0.25 and 0.5 of the gap and fails from 0.75 on. At every size the pushes still
   move more answers than random pushes do, by less as the noise grows. The twins kept tier 3
   passing up to the gap. The mouse's ratio of 0.73 lies between the last size where tier 3 passes
   and the first where it fails.
4. Noise of 1.5 of the gap in a random plane away from the pair's words leaves the margin at 0.196,
   as with no noise, so the loss of margin comes from noise in the pair's own plane. Noise in every
   direction at 0.75 of the gap lowers the margin to 0.098, below the 0.125 of the pair's plane
   alone at that size.
5. Up to 1.5 of the gap the state still sets the answer on this axis: tier 4 passes and the margin
   is above zero. The point where a carried state stops setting the answer lies beyond the sizes
   run. The twins put it between 1.4 and 2.1 times the gap.

## Time

The estimate was 2 hours 35 minutes on mains, with a range of 2 to 3.5 hours (D-469 item 3). The run
took 3 hours 48 minutes with the holds left out, from 16:04 to 22:25. About 3 hours 28 minutes of it
ran off mains, at 3.1 to 3.6 seconds an episode against about 2 on mains. The battery was at 29% at
the end, and the guard did not reach its floor of 20%.

| step | minutes | where |
|---|---|---|
| check and loading | about 3 | off mains |
| 0.75 of the gap | 48.3 | off mains |
| 0.25 | 32.3 | 15 off mains, then 17 on mains |
| 0.5 | 40.9 | 4 on mains, then 37 off mains |
| 1 | 47.8 | off mains |
| 1.5 | 41.3 | off mains |
| the whole-state row | 9.4 | off mains |
| the control | 5.8 | off mains |
| the judge | under 1 | off mains |
