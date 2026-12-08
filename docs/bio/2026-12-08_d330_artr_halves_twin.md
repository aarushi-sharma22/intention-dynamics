# D-330: the ARTR lifetime twin read by halves, and what the paper already reports

Written on 8 December 2026 under D-330. Nothing was fetched and no data was read. The planted
numbers are D-327's, from Wolf et al. 2023 (eLife 12:e79541, CC BY 4.0) as the scout saved it, set
out in `docs/bio/2026-12-08_d327_artr_lifetime_twin.md`, section 2.
`scripts/bio/twin_artr_lifetime_halves.py` wrote
`reports/bio/prediction_split/artr_lifetime_halves_twin.json.gz`.

## 1. What was run

D-327's within-temperature twin again, with the two changes D-330 asks for.

The strength. The relation is planted at a strength f, the share of the spread of log switch rate
between recordings at one temperature that a recording's own noise carries: 1, 0.5 and 0.25, read
as a share of the standard deviation. The rest of the spread comes from a hidden time scale c, a
recording's well running c times faster, which multiplies its switch rate by c and leaves what a
held state looks like unchanged. The paper's mean-field model has such a time, its microscopic time
scale, which it does not publish. The two parts are drawn independently, each from D-327's fish
offset plus residual, so the total spread between recordings is D-327's at every f. Two more
strengths were run for information, outside the rule: 0.707, half the variance rather than half the
standard deviation, and 0, a control with nothing planted.

The halves. Each recording's depth, half the distance between its two held states' means, and its
noise, the spread within held states less the read error's variance, are read from its first half,
and the noise is taken over the depth squared. Its lifetime, as the switch rate, is read from its
second half. Planted, the halves are one continuous walk.

The nulls. The first half is the planted one, and the second half is a fresh walk at the sigma of
another recording, the recording's own c kept: null within takes that sigma from a recording at the
same temperature, null across from any of the 32.

The test is D-327's within-temperature form: the rank correlation of the read noise against the
switch rate within each temperature, summed over the five, one-sided, its null over 5,000
permutations within each temperature. Each check is 1,000 planted and 1,000 null draws, at 32
recordings of 13 fish as Appendix 2 table 1 lays them out. D-327's seven sensitivity settings were
run at f = 0.5.

One change of method from D-327, so that c cannot reach the read of noise through the size of the
simulation's step. Every walker takes the same Euler step in the well's own time, kappa dt = 0.2,
the step of D-327's bank, and is read once a volume, a volume being c kappa / (0.2 times its volume
rate) of its steps by a running count. A walker whose volume is shorter than one step is read more
than once on that step, each read with its own read error. The walk was checked to give the same
output, value for value, as the script's first and slower version of it on 3,000 test walkers before
the run.

## 2. The rule, fixed before the run

D-330: the set counts as able to test the relation only when the half-strength plant reaches 80%
power with a valid false alarm. Read in the script's docstring, committed at 682bc01 before the run,
as: at f = 0.5 and the default settings, a power of at least 80% and, against both nulls, a false
alarm of at most 5% from a null that does not fail D-298, a null D-298 calls conservative counting
as valid. That is the reading by which D-327's table judged the bars. The record also states
whether the verdict would change if a conservative null did not count.

## 3. Results

The run of record was at commit 682bc01, 1,000 planted and 1,000 null draws a check, three settings
at a time. A time estimate of 12 to 15 minutes was posted before it, and it took 16 min 22 s, over
the estimate. Before it, outside the record: a first try that stopped at once on a setting name
holding a comma, a timing run of 10 draws on two settings on the uncommitted script, two timings of
the walk, and the equality check of section 1. After it, the diagnostic of section 4. Each took
under 5 minutes.

At the default settings:

| f | power, with interval | false alarm, null across | false alarm, null within | reaches the bars |
|---|---|---|---|---|
| 1 | 100.0% (99.6 to 100.0) | 4.3% (3.2 to 5.7), valid | 3.7% (2.7 to 5.1), valid | yes |
| 0.707, information | 97.5% (96.3 to 98.3) | 5.4% (4.2 to 7.0), valid | 6.9% (5.5 to 8.6), valid | no |
| 0.5, the rule's | 80.0% (77.4 to 82.4) | 7.2% (5.8 to 9.0), valid | 9.6% (7.9 to 11.6), fails D-298 | no |
| 0.25 | 43.6% (40.6 to 46.7) | 11.1% (9.3 to 13.2), fails D-298 | 15.6% (13.5 to 18.0), fails D-298 | no |
| 0, control | 23.2% (20.7 to 25.9) | 12.8% (10.9 to 15.0), fails D-298 | 22.7% (20.2 to 25.4), fails D-298 | no |

"Valid" in the null columns is D-298's word for an interval whose upper end is at most 10% and not
wholly below 5%. The bar is a false alarm of at most 5% on the point, so a valid null can still miss
it, as at f = 0.707 and 0.5. At f = 0, power is the share of draws in which the test fired with
nothing planted.

D-327's sensitivity settings, at f = 0.5:

| setting | power, with interval | false alarm, null across | false alarm, null within |
|---|---|---|---|
| kappa 10 | 74.3% (71.5 to 76.9) | 7.2% (5.8 to 9.0), valid | 7.9% (6.4 to 9.7), valid |
| kappa 40 | 85.1% (82.8 to 87.2) | 9.2% (7.6 to 11.2), fails D-298 | 14.0% (12.0 to 16.3), fails D-298 |
| fish spread 0 | 74.4% (71.6 to 77.0) | 6.4% (5.0 to 8.1), valid | 9.0% (7.4 to 10.9), fails D-298 |
| fish spread 0.5 | 84.9% (82.5 to 87.0) | 9.9% (8.2 to 11.9), fails D-298 | 17.6% (15.4 to 20.1), fails D-298 |
| neural rate times 0.81 | 73.0% (70.2 to 75.7) | 6.8% (5.4 to 8.5), valid | 9.2% (7.6 to 11.2), fails D-298 |
| neural rate over 0.81 | 85.1% (82.8 to 87.2) | 7.1% (5.7 to 8.9), valid | 12.2% (10.3 to 14.4), fails D-298 |
| read with 0.15 active | 64.1% (61.1 to 67.0) | 6.5% (5.1 to 8.2), valid | 7.4% (5.9 to 9.2), valid |

No setting reaches the bars. Three nulls had an upper end between 9% and 11%, null within at kappa
10, at fish spread 0 and with 0.15 active. Every check already ran at 1,000 draws, the size D-300
recalibrates at, so none was run again. That is my reading of D-300.

The twin against the paper, at f = 0.5. The planted recordings' second halves persist for a median
of 9.38 s at 18 degrees, 5.95 at 22, 3.83 at 26, 2.35 at 30 and 1.50 at 33, as in D-327. Of one
fish's pairs, the warmer switches faster in 88.1%, against the paper's 87.5%. The two halves' log
switch rates correlate at a median of 0.987 over draws. The read noise correlates with the planted
sigma squared at 0.957, and with the log of the hidden time scale at 0.097. The time scale's middle
90% runs from 0.53 to 1.89. Of 32,000 planted rates a setting, at most 3 fell outside the bank,
except at f = 1, where 37 did, and no walker was read more than once a step.

## 4. What they show

Under the rule, the ARTR set does not count as able to test the relation. At half strength the
power is 80.0% on the point, but neither false alarm is at most 5%, and the null within fails
D-298. The verdict is the same if a conservative null did not count as valid, since neither null is
conservative.

The miss is in the read, not only in the power. The control at f = 0, with nothing planted, fires
in 23.2% of draws, and the read noise correlates with the hidden time scale in every setting that
has one, at a median of 0.058 to 0.136. So the time scale reaches the read of noise: a recording
whose well runs faster or slower against its volume rate, for any reason but its noise, reads as
more or less noisy, while its switch rate moves with the time scale. The test then fires with no
relation. Part of the 80.0% at half strength is that leak. At full strength there is no hidden time
scale, and the read passes, as in D-327.

One diagnostic, outside the rule and the record, checked this at a fixed sigma with nothing
planted: 3,000 walkers for 600 s at the sigma the bank gives 0.25 switches a second. The read noise
over the depth squared was 0.1335, 0.1321 and 0.1404 at c = 0.5, 1 and 2 at 5 Hz, and 0.1385,
0.1322 and 0.1337 at 8 Hz, against a spread over walkers of 0.006 to 0.009. The read moves with c
by up to 6%, not in one direction, and differently at the two volume rates. Which part of the read
carries it, the two volumes left out at each switch or the samples caught between states, was not
isolated.

## 5. What the paper reports on its fitted landscape against persistence, recording by recording

From the article's text and tables as the scout saved them. No figure image was fetched or read,
so what a figure shows is taken from its caption and the text.

| where | what it shows | by recording? |
|---|---|---|
| Figure 3B | each recording's persistence in Monte Carlo runs of its inferred Ising model against its measured persistence, R = 0.84 over all dots | yes, one dot a fish at a temperature, coloured by temperature, plotted only |
| Figure 4F | the mean-field model's persistence for every fish and run, against temperature | yes, one dot a fish at a temperature, plotted only, never set against measured persistence |
| Figure 4E | the heights of the mean-field landscape's barriers against temperature | no, mean and SEM a temperature over the 32 recordings |
| Appendix 2 figure 7D | the free-energy difference between the landscape's stable states against temperature | the caption gives 32 recordings, plotted only |
| Appendix 2 table 2 | each recording's mean-field parameters, J, I, H and K left and right | yes, the only landscape numbers in a table. No persistence is in it, and the model's time scale is not given |
| Appendix 2 figure 2D | measured persistence against mean activity, quasi-linear, R = 0.91 | yes, one dot a fish at a temperature, coloured by temperature, plotted only |

Four more facts from the text bear on the question.

- The Ising model is inferred from each recording's mean activities and pairwise correlations. The
  text says temporal information is not in its training. Its cross-validation trains on 75% of time
  bins chosen at random and tests on the other 25% (Figure 3A, Appendix 2 figure 3), so training
  and test bins are interleaved through one stretch of time, not halves. Whether Figure 3B's runs
  use the models trained on 75% or on the whole recording is not stated in the text read.
- Persistence is the time the left or the right mean activity spends above 0.1 without a break, the
  two sides pooled and divided by the frame rate, in the data and in the models alike.
- The text says persistence and mean activity correlate strongly "across animals and trials for a
  given temperature" (Appendix 2 figure 2D). No number is given for that within-temperature
  correlation. The R of 0.91 is printed for the figure's dots, which span all five temperatures.
- The landscape has four stable states for most recordings: both sides low, either side alone
  high, and both high. The text says the barriers for leaving the all-low state rise with
  temperature, so that when warm only the all-low state is reached in practice, while the paper's
  effective sizes K, which set the noise against the landscape, also rise with temperature (D-327,
  section 3).

Measured persistence is never given by recording as a number, in a table or in the text. No noise,
spread within a held state or depth is given by recording at all.

## 6. Whether the outcome of our test could be worked out from the paper

No. The test asks whether a recording's noise against its depth, read from its first half,
predicts its switch rate in its second half, by rank within each temperature. The paper does not
give either side of that by recording in numbers. Its nearest results differ from it in three ways.

- They are pooled over temperature. Figure 3B's R of 0.84 and Appendix 2 figure 2D's R of 0.91 both
  carry the temperature trend, and D-327 found that the trend alone makes a pooled test fire in
  98.6% of null draws. The text's within-temperature claim for mean activity comes with no number.
- They are not split in time. Figure 3B's models are fitted on bins drawn from across the
  recording, and Appendix 2 figure 2D reads both of its quantities from the whole recording. In my
  reading, the second also shares frames by construction: time spent above the 0.1 threshold
  raises the mean activity and is the persistence.
- Neither is our read. Figure 3B sets the measured persistence against a fitted model's simulated
  persistence, and Appendix 2 figure 2D against mean activity, not against the spread within a held
  state over the depth.

Reading Figure 3B's or Appendix 2 figure 2D's dots by colour would give a within-temperature rank
for those two pairs, if the dots can be told apart and matched to recordings, which needs the
figures and was not done. It would still not be our test.

What the paper does allow is an expectation, mine and untested. Figure 3B shows that a model fitted
to static statistics carries much of each recording's persistence across recordings, which makes a
static read that carries lifetime within a temperature plausible, not shown. Against it, in the
paper's own mean-field fits the noise against the landscape falls as the fish warms while
persistence falls too, the opposite of the relation's direction across temperatures. Within a
temperature, table 2 gives each recording's K but no measured persistence to set it against.

One limit of the twin follows from section 5. The twin's well holds two states, left and right,
and reads them by hysteresis on the left minus right activity. The paper's landscape also holds a
state with both sides low, which dominates when warm, and its persistence is time above a threshold
on each side. The twin does not plant that state.

## 7. What was not done

No figure of the paper was fetched or read, so no dot of Figure 3B, Figure 4F or Appendix 2 figure 2D
was read. No other read of noise was tried after the result. No data was fetched or opened, and the
six fish of the visually driven set were not touched.

## 8. What waits on her word

Whether anything more is done with the ARTR set. Under the rule it does not count as able to test
the relation. A read of noise that does not move with a recording's time scale would be needed
before it could, which would be a new test with its own twin. None was designed or run.
