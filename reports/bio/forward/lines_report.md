# The line a fitted pull must clear, run on 15 December 2026

Run to answer Aarushi's question of 15 December, before any ruling on it. Twins only, and no
recording was read. The code is `scripts/bio/forward_lines.py` and `scripts/bio/inagaki_k_d222.py`.

## The sizes

The bars' twins were drawn at each dataset's pooled read-half size, every session with its own trial
counts and read-out noise, pooled and resampled over animals. They were not drawn at the size of one
session. As for real data, half of the correct trials of each side build the axis and are left out
of the curve.

| dataset | recordings | animals | undisturbed trials or windows | wait T |
|---|---|---|---|---|
| Inagaki 2019 | 21 | 7 mice | 2,561 trials | 2.0 s |
| DANDI 000363 | 80 | 25 mice | 12,419 trials | 1.2 s |
| Chen 2021 | 135 | 39 mice | 32,730 trials | 1.7 s |
| Mussells Pires 2024, compass cells | 11 | 7 flies | 991 stretches | 4.97 s |
| Mussells Pires 2024, goal cells | 10 | 8 flies | 860 stretches | 4.97 s |
| Kim 2017, bump shifting | 13 | 13 flies | 454 dark windows | 3.6 s |

## The lines

The line is the 95th percentile of the fitted k over 1,000 twins with no pull planted. Its interval
is 95% over 2,000 resamples of those twins. The old false alarm is the share of the same twins whose
k interval lies wholly above zero.

| dataset | line, per s | line as k times T | old false alarms, 1,000 twins | line from the first 100 |
|---|---|---|---|---|
| Inagaki 2019 | 1.467 (1.250 to 1.629) | 2.93 | 21.3% | 0.831 |
| DANDI 000363 | 0.250 (0.238 to 0.250) | 0.30 | 8.9% | 0.250 |
| Chen 2021 | 1.042 (0.980 to 1.063) | 1.77 | 4.6% | 1.043 |
| Mussells Pires 2024, compass cells | 0.025 (0.021 to 0.028) | 0.12 | 3.7% | 0.025 |
| Mussells Pires 2024, goal cells | 0.092 (0.085 to 0.099) | 0.46 | 18.3% | 0.092 |
| Kim 2017, bump shifting | 0.063 (0.063 to 0.069) | 0.23 | 5.9% | 0.057 |

## The planted pulls against the lines

Percent of twins whose k clears the line, then percent that clear it and also give k and s within a
factor of 1.5. A star marks 1,000 twins, the rest are 100.

| dataset | pull 0.5 | pull 1 | pull 2 | pull 4 |
|---|---|---|---|---|
| Inagaki 2019 | 2, 0 | 5, 0 | 13, 0 | 48, 36 |
| DANDI 000363 | 98, 93 | 100, 100 | 100, 100 | 100, 100 |
| Chen 2021 | 0, 0 | 0, 0 | 83, 83 | 100, 100 |
| Mussells Pires 2024, compass cells | 94, 59 | 100, 83.8* | 100, 99 | 100, 99 |
| Mussells Pires 2024, goal cells | 60, 40 | 98.1, 77.2* | 100, 87.4* | 100, 71 |
| Kim 2017, bump shifting | 96, 69 | 100, 93 | 100, 99 | 100, 97 |

## What they say

1. Inagaki 2019 cannot show a pull from its fluctuations at any strength tried. Clearing its line
   takes a pull near 3 over the wait, and a planted pull of 4 clears it in 48 of 100 twins.
2. DANDI 000363 can show a pull from 0.5, Chen 2021 from 2, the compass cells and Kim 2017 from 0.5,
   and the goal cells from 1.
3. Clearing the line says that k is not zero. It does not say that k is accurate. The goal cells
   clear it at every pull from 1 and still miss the factor of 1.5 in 13 to 29% of twins there.
4. A line holds only for the noise s it was planted with. On twins with no pull the fitted s can
   be far from the planted one. On DANDI 000363 its median is 1.37 against a planted 0.89.
   So a line cannot be checked against a fitted s when k is near zero.

## Inagaki 2019 after the light, from D-222's record

The light is a partial silencing of both sides and not a push. Full power ends 0.6 s into the
delay and the light is off at 1.0 s. The deficit is the share of the undisturbed separation
between the two instructed sides that is missing.

| reading | 0.2 mW | 0.3 mW |
|---|---|---|
| deficit when full power ends | 0.70 | 0.93 |
| deficit at light off | 0.45 | 0.56 |
| deficit at the go cue | 0.19 | 0.23 |
| k from light off to the go cue, per s | 0.92 (-0.30 to 2.57) | 0.93 (-0.47 to 2.08) |
| the same under the two-option equation | 1.56 | 1.89 |
| k from the time to 80% of control | 3.12 | 2.61 |
| k when the curve may settle short of control | 9.90, settling at 0.20 | 2.53, settling at 0.15 |

1. From light off to the go cue the two powers together give k of 0.93 per s (-0.01 to 1.92), which
   is 1.85 over the wait (-0.03 to 3.84). The interval reaches zero.
2. That interval is approximate. The record keeps each deficit's interval and not its draws over
   sessions, so the draws were taken as normal and independent.
3. The readings run from 0.9 to about 3 per s, and higher for one power, because the averaged curve
   does not return to control. At 0.2 mW it falls to about 0.2 within 0.35 s of light off and stays.
   One possible reason is that some trials crossed to the other option, which an average over trials
   cannot separate from slow recovery.
4. The time to 80% of control starts while the light is still ramping down, so part of it is the
   light and not the pull.

The flat twins are in the `flat_<dataset>.json` files beside this report, the scores in `lines.json`
and the Inagaki numbers in `inagaki_k_d222.json`. The flat twins took 14.5 minutes on battery,
69% to 64%, under the 30% guard.
