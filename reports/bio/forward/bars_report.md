# The forward model's bars, run on 15 December 2026

Run under D-437 item 3 and D-439 item 1, on battery under the 30% guard, with the code at f03ace2.
The twins are simulated from the model with each dataset's own counts, lengths, read-out noise and
starting spread. No recording was fitted. The rules are those of the spec, section 6: at least 80 of
100 twins give both k and s within a factor of 1.5 of the planted values, and with no pull planted
the interval for k lies wholly above zero in at most 5 of 100. A recovery between 72 and 88 was
extended to 1,000 twins, as the spec says. The spec has no such extension for false alarms.

The pull is given as k times the length of the wait, so 1 means that the state returns in about one
wait.

## Results

Percent of twins that recover both k and s, and percent of false alarms where no pull was planted.
A star marks 1,000 twins.

| dataset | false alarms, none planted | pull 0.5 | pull 1 | pull 2 | pull 4 |
|---|---|---|---|---|---|
| Inagaki 2019 | 29, fails | 26, fails | 25, fails | 46, fails | 49, fails |
| DANDI 000363 | 6, fails | 93, passes | 100, passes | 100, passes | 100, passes |
| Chen 2021 | 7, fails | 44, fails | 57, fails | 99, passes | 100, passes |
| Mussells Pires 2024, compass cells | 5, passes | 59, fails | 83.8*, passes | 99, passes | 99, passes |
| Mussells Pires 2024, goal cells | 15, fails | 54, fails | 77.2*, fails | 87.4*, passes | 71, fails |
| Kim 2017, bump shifting | 4, passes | 69, fails | 93, passes | 99, passes | 97, passes |

## What they say

1. Every failed recovery is a failure of k. The noise s is within the factor in 94 to 100% of the
   twins at every setting with a pull.
2. Inagaki 2019 fails at every setting, so its k is not readable at its size by the spec's rule.
3. DANDI 000363 recovers k at every pull tried.
4. Chen 2021 recovers k only from a pull of 2, which is 1.2 per second over its wait of 1.7 s.
5. The goal cells pass at one pull of four and give 15 false alarms in 100. The compass cells and
   Kim 2017 pass on false alarms and recover k from a pull of 1.
6. Six and 7 false alarms of 100 are over the limit and are failures as the rule is written. A fit
   with a true rate of 5% would give as many or more in 38% and 23% of runs of 100, so 100 twins do
   not settle these two. The 29 and the 15 are not chance.

## The line, which replaced the false-alarm bar (D-441)

D-441 replaced the false-alarm bar after the results above had been read. The line is the 95th
percentile of fitted k over 1,000 twins with no pull, and the recovery bar stays beside it. The
lines, and a fault found in the rule that picks between them, are in `lines_report.md`. The old bar
on 1,000 twins gives 21.3% on Inagaki 2019, 8.9% on DANDI 000363, 4.6% on Chen 2021, 3.7% on the
compass cells, 18.3% on the goal cells and 5.9% on Kim 2017, so Chen 2021 would have passed it.

Goal cells of Mussells Pires 2024. The line is 0.092 per s, which is 0.46 over the wait. At the
pulls 0.5, 1, 2 and 4 the line is cleared in 60, 98.1, 100 and 100% of twins, and k and s are both
within the factor in 54, 77.2, 87.4 and 71%. The recovery bar passes at a pull of 2 alone.

Inagaki 2019 has no k from any source, and Daie 2021 is dropped as a source of k (D-441 items 3
and 4).

## Correction: Daie 2021's return time

The forward model spec, the common frame and the pitch page gave 0.06 s (-0.48 to 0.59) as Daie
2021's return time after a push. The error was Claude's. In D-265's report that number is the time
from the delay's start at which undisturbed trials reach half the gap between the two sides. The
same report says that the return could not be read, since every pushed landing already sat within
one read sigma of a resting mean at its first clean frame. No bar, twin or fit used the number. It
was corrected on 15 December in the spec and the common frame at 6d7f04a and on the page at e211d0c.

## Time

The mouse took 6.0 minutes and the fly 11.0, 17 minutes together, against an estimate of 20 to 30.
The guard never froze the run. The battery went from 75% to 70%.

The twins are in the `bars_<dataset>_<pull>.json` files beside this report, and the scores are in
`bars.json` and `bars_fly.json`.
