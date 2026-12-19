# k and s fitted on the read halves, 16 December 2026

Run under D-442 item 3. The fit is on the whole spread curve through the wait (D-437), on
undisturbed read-half trials, with the trials that train the axis left out. Intervals are 95% over
animals, 1,000 resamples. The rules were committed at 64c2989 before any curve was fitted. The code
is `scripts/bio/forward_fit_data.py`. No held-out or silenced trial was opened. Kim 2017's trials
are the dark after a light that moved the bump, read from 1 s after the light ends.

## The fitted values

k is per second. Its line is the one D-442 adopted. Recovery is the share of twins, planted at the
dataset's own fitted k and s, that give both back within a factor of 1.5. The bar is 80%.

| dataset | k | line | clears | recovery | k under D-442 item 2 |
|---|---|---|---|---|---|
| DANDI 000363 | 2.64 (0.05 to 6.38) | 0.766 | yes | 69 of 100 | not readable at that size |
| Chen 2021 | 3.38 (1.47 to 6.10) | 1.042 | yes | 100 of 100 | read |
| Mussells Pires 2024, compass cells | 0.233 (0.099 to 1.021) | 0.061 | yes | 71 of 100 | not readable at that size |
| Mussells Pires 2024, goal cells | 0.121 (0.085 to 0.182) | 0.129 | no | 47 of 100 | not readable at that size |
| Kim 2017, bump shifting | 4.44, the top of the search | 0.084 | yes | 97 of 100 | passes as written, see below |

s is in option spacing per root second for the mouse and degrees per root second for the fly.

| dataset | s | s of the bars | fitted over the bars' | s given back by the twins |
|---|---|---|---|---|
| DANDI 000363 | 2.42 (1.99 to 3.96) | 0.893 | 2.71 | 100 of 100 |
| Chen 2021 | 1.12 (0.99 to 1.27) | 0.893 | 1.25 | 100 of 100 |
| Mussells Pires 2024, compass cells | 2.5 (2.1 to 5.3) | 26.9 | 0.09 | 86 of 100 |
| Mussells Pires 2024, goal cells | 2.1, the bottom of the search | 11.5 | 0.18 | 68 of 100 |
| Kim 2017, bump shifting | 12.5 (9.8 to 14.4) | 17.0 | 0.73 | 97 of 100 |

## Chen 2021 gives a k

1. The pull is 5.74 over the 1.7 s wait, with an interval of 2.51 to 10.37. The low end of k's
   interval is above the line.
2. The model follows the curve. The measured spread goes from 0.31 to 0.84 and the model's from 0.31
   to 0.87, with the small dip near the start in both. The misfit is 0.44 of the curve's own
   standard error.
3. The spec warned that k in Chen 2021 might not be told from zero, because the spread grows through
   the wait. In the model it grows because some trials cross to the other option while the rest are
   held.
4. The twins return k a little high, with a median of 3.76 for a planted 3.38.

## DANDI 000363 gives no k

The twins planted at its fitted values miss the bar, and the interval for k runs from below the line
to 6.38. The fitted s is 2.7 times the bars' s, outside the range that the adopted line covers. The
line at that s is 0.023 (0.019 to 0.023), which the fitted k clears, but the recovery decides. The
measured spread climbs almost straight, 0.80 to 1.60, where the model bends and ends at 1.40.

## The ring model does not describe the three fly recordings

The pass rule asks whether the fit can be trusted on data that obey the model. It does not ask
whether the recording obeys it. In the fly sets it does not, so none of their values of k or s
should be used as the fly's. The check below ran after the fits were seen and changes none of them.
The code is `scripts/bio/forward_fit_check.py`.

The spread of the angle across trials, in radians squared, in the first and the last fifth of the
wait:

| dataset | data, first | data, last | change in the data | model, first | model, last |
|---|---|---|---|---|---|
| Mussells Pires 2024, compass cells | 1.46 | 1.15 | -0.31 (-0.59 to 0.02) | 1.49 | 1.50 |
| Mussells Pires 2024, goal cells | 1.58 | 1.28 | -0.29 (-0.61 to -0.04) | 1.51 | 1.51 |
| Kim 2017, bump shifting | 0.81 | 1.88 | 1.07 (0.85 to 1.26) | 0.66 | 0.79 |

1. In both Mussells Pires sets the spread falls. The ring has no pull along the angle, so there its
   spread can only grow or stay. The fit answers by taking s to the bottom of the search. That s is
   not the fly's noise.
2. Part of the fall seems to come from which stretches last. Only 241 of 991 compass stretches and
   110 of 860 goal stretches run the whole wait. In those alone the change is -0.13 (-0.21 to -0.11)
   and -0.13 (-0.22 to 0.01).
3. In Kim 2017 the spread grows more than twofold, and the model at its fitted values misses most of
   that growth. The model gives the angle and the bump's amplitude the same noise. The angle needs a
   large s. The amplitude varies little, so with that s it needs a very strong pull. The search
   stops k at 4.44 per second, and s settles between the two.
4. With a wider search Kim 2017 goes to k of 54 per second and s of 39 degrees per root second. That
   is a return in 18 ms, shorter than the 90 ms between frames, so it cannot be timed. It follows
   from the shared noise and is not a measured return.
5. Kim 2017's recovery of 97 of 100 says little. Twins planted at the top of the search cannot be
   fitted above it, so nearly all of them land there.

The line at the fitted s, for the two sets outside the covered range, is 0.113 for the compass cells
and 2.03 for the goal cells. Neither changes an outcome.

## What this leaves

One dataset of the five, Chen 2021, gives a k that passes the rule and comes from a model that
follows the recording. Kim 2017 passes the rule as written. Claude's advice is to report it as not
readable, and that is for Aarushi to rule.

The fits are in `fit_data.json`, the check in `fit_check.json` and the recomputed lines in
`line_again.json`. The fits and their twins took 6.7 minutes on mains, the check 2.1 and the lines
1.1.

# Added under D-443, later on 16 December

The report above, at commit eaddefc, is the record of the fits, and no number in it is changed here.

## The rulings on each dataset

1. Chen 2021: k and s are read, as above. The half-return time is ln 2 over k, 0.21 s (0.11 to
   0.47). It is derived and not measured. D-444 withdraws this figure, as the section at the end
   says.
2. DANDI 000363: k is not readable, and s of 2.42 (1.99 to 3.96) is recorded.
3. Kim 2017: k is not readable. This is a finding about the ring form and not about the fly.
4. Mussells Pires 2024: no k under the registered ring form, for either cell type.

## Chen 2021, what the model says at the fitted values

The code is `scripts/bio/forward_chen_outputs.py` and the numbers are in `chen_outputs.json`. The
intervals are 95% over the fit's own 1,000 resamples of animals. A check on 100,000 simulated trials
agrees to within 0.01, or 0.02 s for a time, at q of 0 and 0.5 and at all four pushes. No silenced
trial was opened.

r, from the scatter within a trial, has a median of 0.62 option spacings over the 135 sessions, with
an interval over mice of 0.54 to 0.71. Half of the sessions lie between 0.47 and 0.83. It enters
none of the outputs below.

### Own-choice share, a comparison with known read-half values

| | own-choice share |
|---|---|
| model | 0.82 (0.79 to 0.85) |
| measured, standard task | 0.625 (0.58 to 0.67) |
| measured, fully reversed | 0.590 (0.52 to 0.66) |
| measured, reversed contingency | 0.582 (0.49 to 0.67) |
| measured, reversed tactile | 0.643 (0.50 to 0.78) |

The model misses. Its interval lies above all four measured ones. In the model an error is a trial
that has crossed most of the way to the other option. In the mice the state on error trials sits
closer to the middle.

### The share of correct trials, which the fit did not use

The model has 70% of undisturbed trials correct (66 to 74). The mice had 82.0% in the standard task
and 80.5% in the reversed ones, on the test's undisturbed trials (D-400). The model makes too many
errors. Other causes of error would widen this gap and not close it, since they only add errors.

The two misses point the same way: at the fitted values too many trials cross. At the ridge the
model's trials settle at 0.51 of their density at an option, so the ridge is low against the noise.
One possible reason is that the fit gives all of the spread between trials to s, while part of it
may be fixed differences between trials. That was not tested. The fit starts 0.225 s into the wait.
Starting the model's clock there gives 73% correct and an own-choice share of 0.79, so the misses
stay.

### Drive share over the outside share, a comparison with known values

The light is on from 0 to 0.8 s of the wait. The measured drive shares were scored on the test's
silenced trials (D-400), so they are known but are not read-half values. This is the main version of
the removal, in which the state moves by noise alone while the light is on.

| outside share q | model, both sides silenced | model, one side silenced |
|---|---|---|
| 0.0 | 1.00 (1.00 to 1.00) | 0.38 (0.36 to 0.41) |
| 0.1 | 0.87 (0.87 to 0.88) | 0.33 (0.30 to 0.36) |
| 0.2 | 0.74 (0.73 to 0.76) | 0.27 (0.24 to 0.31) |
| 0.3 | 0.62 (0.60 to 0.64) | 0.22 (0.19 to 0.26) |
| 0.4 | 0.50 (0.48 to 0.52) | 0.17 (0.14 to 0.22) |
| 0.5 | 0.38 (0.36 to 0.41) | 0.12 (0.08 to 0.17) |
| 0.6 | 0.27 (0.24 to 0.31) | 0.08 (0.03 to 0.13) |
| 0.7 | 0.17 (0.14 to 0.22) | 0.03 (-0.01 to 0.08) |
| 0.8 | 0.08 (0.03 to 0.13) | -0.01 (-0.06 to 0.04) |
| 0.9 | -0.01 (-0.06 to 0.04) | -0.05 (-0.10 to 0.01) |
| 1.0 | -0.09 (-0.15 to -0.03) | -0.09 (-0.15 to -0.03) |

Below zero the model does better with the light than without it. With the pull off, some trials
drift further from the ridge.

The next table marks, for each measured cell, the values of q at which the model's curve lies inside
the measured interval. It is the spec's check that one dataset agrees with itself. It does not set
q.

| Chen 2021 cell | measured drive share | q inside the interval |
|---|---|---|
| standard, both sides | 0.503 (0.350 to 0.656) | 0.27 to 0.53 |
| reversed, both sides | 0.442 (0.289 to 0.594) | 0.32 to 0.59 |
| standard, left | 0.224 (0.164 to 0.284) | 0.18 to 0.42 |
| standard, right | 0.128 (0.052 to 0.204) | 0.34 to 0.66 |
| reversed, left | 0.105 (0.022 to 0.187) | 0.37 to 0.72 |
| reversed, right | 0.211 (0.117 to 0.305) | 0.14 to 0.52 |

All six overlap at q from 0.37 to 0.42, so one outside share can serve all six cells. With q at 0
the model loses all of the performance above chance, and the mice lost about half.

### Return after a push, an untested prediction

No push was made in Chen 2021. The push lands 0.5 s into the wait, toward the other option, and its
size is a share of the way to the midpoint. The return is that of the average over trials, which is
what a recording would show.

| push | time to return half way | part of the push left at the go cue | resamples not half back by the go cue |
|---|---|---|---|
| 0.1 | 0.64 s (0.41 s to 1.02 s) | 37% (31 to 46) | 1.7% |
| 0.5 | 0.99 s (0.75 s to beyond the wait) | 45% (37 to 53) | 18.0% |
| 1 | beyond the wait (1.00 s to beyond the wait) | 52% (44 to 60) | 74.4% |
| 1.5 | beyond the wait (1.01 s to beyond the wait) | 53% (44 to 62) | 78.7% |

The smallest push takes 0.64 s to come half way back, 0.37 of the wait, and not the 0.21 s of ln 2
over k. The formula holds for a trial that stays near its option. At the fitted noise some trials
are near the ridge or cross it, and those do not come back. A test of this prediction should use the
table and not the formula.

## The reading noise r of every dataset

The median over recordings with its interval over animals, from the bars' layout files. For the fly
it is the noise of the angle. The code is `scripts/bio/forward_read_noise.py`.

| dataset | r | unit | recordings |
|---|---|---|---|
| Inagaki 2019 | 1.06 (0.69 to 1.58) | option spacing | 21 |
| DANDI 000363 | 0.83 (0.77 to 1.09) | option spacing | 80 |
| Chen 2021 | 0.62 (0.54 to 0.71) | option spacing | 135 |
| Mussells Pires 2024, compass cells | 14.2 (12.5 to 18.6) | degrees | 11 |
| Mussells Pires 2024, goal cells | 7.2 (5.5 to 8.3) | degrees | 10 |
| Kim 2017, bump shifting | 9.3 (8.3 to 10.7) | degrees | 13 |

## The falling spread in Mussells Pires 2024, exploratory

The spread of the angle across stretches, in radians squared, with 95% intervals over flies. The
stretches are from read recordings. A stretch counts until it ends, so the whole-wait columns repeat
the curve on only the stretches that last.

| time, s | compass, stretches | compass, all | compass, whole wait | goal, stretches | goal, all | goal, whole wait |
|---|---|---|---|---|---|---|
| 0.0 | 991 | 1.56 (1.28 to 1.81) | 1.27 (1.07 to 1.50) | 860 | 1.59 (1.22 to 1.89) | 1.40 (0.90 to 1.64) |
| 0.4 | 991 | 1.44 (1.12 to 1.70) | 1.26 (0.99 to 1.55) | 860 | 1.57 (1.23 to 1.87) | 1.44 (0.93 to 1.76) |
| 0.8 | 842 | 1.36 (1.10 to 1.62) | 1.32 (0.98 to 1.67) | 708 | 1.61 (1.23 to 2.01) | 1.49 (1.03 to 1.78) |
| 1.2 | 653 | 1.26 (0.97 to 1.53) | 1.25 (0.88 to 1.66) | 513 | 1.56 (1.11 to 2.00) | 1.43 (0.95 to 1.72) |
| 1.6 | 544 | 1.28 (1.00 to 1.56) | 1.19 (0.89 to 1.53) | 402 | 1.49 (1.00 to 1.89) | 1.35 (0.93 to 1.53) |
| 2.0 | 467 | 1.35 (1.05 to 1.63) | 1.30 (0.95 to 1.66) | 324 | 1.38 (0.89 to 1.67) | 1.36 (0.96 to 1.53) |
| 2.4 | 404 | 1.32 (1.10 to 1.58) | 1.21 (0.84 to 1.60) | 260 | 1.36 (0.75 to 1.65) | 1.35 (0.92 to 1.53) |
| 2.8 | 359 | 1.23 (0.94 to 1.57) | 1.23 (0.92 to 1.57) | 219 | 1.29 (0.70 to 1.56) | 1.35 (0.99 to 1.52) |
| 3.2 | 333 | 1.16 (0.99 to 1.37) | 1.15 (0.85 to 1.48) | 182 | 1.28 (0.60 to 1.55) | 1.36 (0.94 to 1.55) |
| 3.6 | 300 | 1.12 (0.91 to 1.41) | 1.16 (0.84 to 1.51) | 152 | 1.22 (0.73 to 1.41) | 1.34 (0.90 to 1.53) |
| 4.0 | 272 | 1.19 (0.93 to 1.35) | 1.15 (0.89 to 1.41) | 131 | 1.22 (0.67 to 1.39) | 1.33 (0.93 to 1.53) |
| 4.4 | 241 | 1.16 (0.85 to 1.48) | 1.17 (0.88 to 1.50) | 110 | 1.37 (0.92 to 1.53) | 1.37 (0.98 to 1.54) |
| 4.8 | 228 | 1.06 (0.77 to 1.35) | 1.07 (0.79 to 1.36) | 94 | 1.24 (0.87 to 1.44) | 1.25 (0.95 to 1.46) |

1. From the first to the last fifth of the wait the compass cells change by -0.31 (-0.59 to 0.02) on
   all stretches and -0.13 (-0.21 to -0.11) on those that last.
2. The goal cells change by -0.29 (-0.61 to -0.04) on all stretches and -0.13 (-0.22 to 0.01) on
   those that last.
3. Each cell type has one interval that touches zero, so the fall is suggested and not settled. Part
   of it goes away when only the lasting stretches are kept.
4. A pull toward the goal angle would give a fall of this kind. A pinned ring is a new model. It is
   not registered and was not fitted.
5. No Mussells Pires fly is held out (D-317, D-393), and all 90 recordings have been read. There is
   no held-out half on which a pinned ring could be scored.

# Added under D-444, later on 16 December

## The rulings

1. Chen 2021's two misses are findings: an own-choice share of 0.82 (0.79 to 0.85) against 0.58 to
   0.64 measured, and 70% of trials correct (66 to 74) against 82.0% and 80.5% measured.
2. An outside share of 0.37 to 0.42 would fit all six silencing values. This is derived from the
   comparison above. It is not an estimate of the outside share, which stays unmeasured until D-436
   items 3 and 4.
3. The return after a small push is predicted as 0.64 s (0.41 to 1.02), the average over trials. The
   0.21 s of ln 2 over k is withdrawn.
4. A pinned ring for Mussells Pires 2024 is out of this paper, since no half of that data is held
   out.

## The declared check on Chen 2021

The misses could have come from trajectories that move on average during the wait. D-444 therefore
declared one check before any other change. Each session's mean trajectory is removed before the
spread is computed, and k and s are fitted again on the read half. The words allow two readings, one
mean for each instructed side or one for the whole session, and both were run. The code is
`scripts/bio/forward_chen_check.py` and the numbers are in `chen_check.json`. The run took 2.2
minutes on mains.

| version | k, per s | s | own-choice share | correct | twins recovered | k above 1.042 |
|---|---|---|---|---|---|---|
| as fitted before | 3.38 (1.47 to 6.10) | 1.12 (0.99 to 1.27) | 0.82 (0.79 to 0.85) | 70% (66 to 74) | 100 of 100 | yes |
| one mean for each side removed | 3.38 (1.50 to 6.05) | 1.12 (0.99 to 1.27) | 0.82 (0.79 to 0.85) | 70% (66 to 74) | 100 of 100 | yes |
| one mean for the session removed | 3.38 (1.50 to 6.10) | 1.12 (0.99 to 1.27) | 0.82 (0.79 to 0.85) | 70% (66 to 74) | 100 of 100 | yes |

Both misses survive. Under D-444 they stand as a limit of the two-well form.

The check could not have moved the fit by much, and that bounds what it shows. The fit already takes
each session's spread about that session's own mean, for each side and in each bin. Removing a mean
trajectory first leaves that spread the same. It can act only through the reading noise r, which is
taken from differences between bins, and there it lowers the median from 0.624 to 0.620 and 0.621.
The spread before r is taken out changes by at most 0.2%. An average that moves during the wait is
not the source of the misses, and it was already outside the spread in the first fit. The check
does not test whether single trials differ from each other by a fixed amount through the wait. The
fit would read that as random fluctuation too, and it stays untested.

# Added under D-445, later on 16 December

## The second declared check on Chen 2021

Within each session and side, the covariance across trials between the deviation in the first fifth
of the wait and in the last is called the fixed part. It is taken out of the spread in every bin,
and k and s are fitted to what remains. The code is `scripts/bio/forward_chen_offset.py`, committed
at b767518 before the read half was read this way, and the numbers are in `chen_offset.json`. The
two runs took 1.7 and 2.5 minutes on mains.

The refit does not pass its own condition, so its k is not read. By the rule written before the run,
the misses are not closed, and they stand.

| | as fitted | fixed part taken out |
|---|---|---|
| k, per s | 3.38 (1.47 to 6.10) | 10.0 (0 to 10.7), not read |
| s | 1.12 (0.99 to 1.27) | 1.16 (0.78 to 1.16) |
| spread in the first bin | 0.306 | 0.063 |
| fixed part | none taken | 0.242 (0.207 to 0.282) |
| own-choice share | 0.82 (0.79 to 0.85) | 0.83 (0.65 to 0.84) |
| correct | 70% (66 to 74) | 80% (76 to 84) |
| twins recovered, both k and s | 100 of 100 | 0 of 100 |
| k above its line of 1.042 | yes | yes |

1. What remains does not say whether there is a pull. The best fit with no pull has a misfit of
   0.052 and the best near k of 8 has 0.053. Of the resamples, 79% give k above 8, 12% give no pull
   at all, and 10.7 is the top of the search. Twins planted at the refit, with an offset of the
   fixed part's variance, all come back with k of about 0.
2. The own-choice share at the refit is 0.83 and no closer to the mice, which had 0.58 to 0.64. Its
   interval reaches down to 0.65 only through the resamples with no pull.
3. The correct rate reaches the mice's 82.0% and 80.5%. With k unread, this does not count as
   closing the miss.

## What the split does when there is no offset

In the two-well model a trial's early noise lasts, so its first and last fifths go together without
any offset. The same split was run first on 100 twins at the old fit, which hold none. The fixed
part was 0.124 (0.118 to 0.131), k came back as 7.0 in place of 3.38, the correct rate as 75% and
the own-choice share as 0.83. The split therefore takes out part of the model's own spread, and it
raises k by itself.

The fixed part in the mice, 0.242 (0.207 to 0.282), is about twice what the fitted model gives
without an offset. The trials' early and late deviations go together more than the two-well fit
allows. This is what a fixed offset for each trial would look like. It is not shown to be one, and
no offset variance is reported as a fitted quantity.

A version that could tell would fit k, s and the offset's variance together, to the spread and to
the covariance between the two fifths, with the model's own covariance taken into account. It would
have to recover planted offsets on twins first. It is not in D-445 and was not run.

# Added under D-448, 17 December 2026

## What a flat valley predicts for Chen 2021

These are forward predictions. Nothing in them is fitted to data. The valley is flat within a
distance of each stable point, with the two-well pull outside it at k of 3.38. The widths and s were
chosen by hand. The code is `scripts/bio/forward_chen_joint.py valley`, with 200,000 trials each.

| valley | s | own-choice share and correct rate, as first simulated | own-choice share | correct | spread in the last fitted bin | covariance of the first and last fifths |
|---|---|---|---|---|---|---|
| two wells | 1.12 | 0.84 and 70% | 0.82 | 70% | 0.88 | 0.12 |
| 0.3 to each side | 0.90 | 0.79 and 78% | 0.78 | 78% | 0.68 | 0.17 |
| 0.5 to each side | 0.70 | 0.73 and 84% | 0.73 | 83% | 0.53 | 0.21 |
| 0.7 to each side | 0.70 | 0.71 and 83% | 0.71 | 82% | 0.56 | 0.24 |
| 0.9 to each side | 0.70 | 0.70 and 82% | 0.71 | 81% | 0.58 | 0.27 |
| the mice, not used here | | | 0.58 to 0.64 | 82.0% and 80.5% | 0.84 | 0.242 (0.207 to 0.282) |

1. The column as first simulated is the one that D-448 records, an own-choice share of 0.69 to 0.79
   and 78 to 84% correct. The committed run gives 0.70 where the first gave 0.69. The other columns
   start from the measured first-bin spread of 0.306 and use the spec's window for the own-choice
   share. They give 0.71 to 0.78 and 78 to 83%.
2. The flat valleys come nearer to the mice than the two wells in both outputs. The correct rate
   reaches them. The own-choice share does not.
3. Their spread grows too little. It ends at 0.53 to 0.68 against 0.84 in the mice, so none of these
   valleys describes the curve that k and s were fitted to. A fit would have to meet the curve, the
   covariance and then be compared with the behaviour.

## The third declared check on Chen 2021: k, s and an offset together

The rules are in `docs/bio/2026-12-17_chen_joint_offset_check.md`. The four regions of the lick test
were committed at a780929 before the read half was opened for it. The fit took about two minutes and
its numbers are in `chen_joint.json`. No held-out or silenced trial was opened, and nothing is
fitted to behaviour.

| | D-443, no offset | joint fit |
|---|---|---|
| k, per s | 3.38 (1.47 to 6.10) | 8.52 (6.51 to 10.60) |
| s | 1.12 (0.99 to 1.27) | 1.14 (1.10 to 1.27) |
| offset's variance | none | 0.194 (0.154 to 0.237) |
| simulated datasets that give all values back | 100 of 100 | 100 of 100 |
| covariance of the first and last fifths, 0.242 in the mice | 0.124 | 0.242, met by the fit |
| average gap to the spread curve | 0.020 | 0.022 |
| own-choice share, 0.58 to 0.64 in the mice | 0.82 (0.79 to 0.85) | 0.83 (0.81 to 0.85) |
| correct, 82.0% and 80.5% in the mice | 70% (66 to 74) | 78% (73 to 82) |

1. k is read. It is above its line of 0.042 and all 100 simulated datasets at the fitted values give
   k, s and the offset back.
2. An offset is present by the rule: its variance is above the line of 0.022 and its interval is
   above zero. The spread and the covariance cannot say whether it is fixed or changes slowly.
3. Both misses stay. The own-choice share does not move. The correct rate comes close, but its
   interval ends at 81.8% and the rule asks for 82.0% as well. By the draft's table the offset is
   reported and the misses stand as the form's limit.
4. The two fits give values of k whose intervals do not meet, and they follow the spread curve
   equally well. k of record stays at 3.38 per s (D-449). The joint fit stands beside it, and k
   cannot be read without settling where the offset sits. The top of the joint interval is also
   close to the top of the search, 10.67.

### The lick test

The weight on the early position beside the end position is 0.24 (0.11 to 0.39), over 32,730 trials
of 39 mice. By the regions fixed beforehand this is not settled. The interval is above the range of
the moved stable points and reaches below 0.18, the bound for extent.

| | early position | end position |
|---|---|---|
| the mice | 0.24 (0.11 to 0.39) | 1.17 (0.94 to 1.46) |
| simulated at the fitted values, offset in the recording | -2.07 (-2.20 to -1.95) | 4.53 |
| simulated at the fitted values, stable points moved by the offset | -0.28 (-0.39 to -0.18) | 4.64 |
| simulated, a flat valley reaching 0.3 to each side | 0.27 (0.16 to 0.36) | 4.77 |
| simulated, a flat valley reaching 0.5 to each side | 0.56 (0.46 to 0.66) | 4.70 |

1. Every offset in the recording that was simulated gives a weight below -0.38, and the mice's is
   above zero. The read-out reading is not supported. This is beside the rule, which has no region
   for it.
2. The end position predicts the lick about a quarter as strongly in the mice as in any form
   simulated. All the forms take the lick from the side the state ends on. In the mice the recorded
   end position leaves much more of the lick open. The regions come from those forms, so their scale
   may not fit the mice, and a positive weight is not by itself evidence for extent.
3. The own-choice miss may have the same source. If the lick sometimes does not follow this
   coordinate, error trials end nearer the instructed side than the model says, whatever the shape
   of the valley. This is a reading made after the result and nothing here tests it.

D-449 closes this line: it is the last declared check on the two misses, and both stand as limits of
the two-well form read from ALM alone.
