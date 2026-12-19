# The line a fitted pull must clear, run on 15 December 2026

Run to answer Aarushi's question of 15 December, and carried on under her ruling D-441, which made
the line the rule, and D-442, which adopted the highest line. Twins only, and no recording was read.
The code is `scripts/bio/forward_lines.py` and `scripts/bio/inagaki_k_d222.py`. The first sections
are the first run, at the s the bars planted. The section on three noise levels is D-441 item 2.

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

## The line at three noise levels, D-441 item 2

The line per second, with the same 1,000 seeds at each level.

| dataset | s of the bars | line at half that s | line at that s | line at twice that s |
|---|---|---|---|---|
| Inagaki 2019 | 1.66 | 0.515 (0.463 to 0.556) | 1.467 (1.250 to 1.629) | 0.009 (0.009 to 0.011) |
| DANDI 000363 | 0.893 | 0.141 (0.123 to 0.150) | 0.250 (0.238 to 0.250) | 0.069 (0.056 to 0.766) |
| Chen 2021 | 0.893 | 0.363 (0.350 to 0.363) | 1.042 (0.980 to 1.063) | 0.003 (0.003 to 0.003) |
| Mussells Pires 2024, compass cells | 0.469 | 0.050 (0.050 to 0.055) | 0.025 (0.021 to 0.028) | 0.061 (0.055 to 0.067) |
| Mussells Pires 2024, goal cells | 0.201 | 0.129 (0.113 to 0.137) | 0.092 (0.085 to 0.099) | 0.055 (0.050 to 0.061) |
| Kim 2017, bump shifting | 0.297 | 0.084 (0.077 to 0.092) | 0.063 (0.063 to 0.069) | 0.050 (0.044 to 0.056) |

The mouse's s is in option spacing per root second and the fly's in radians per root second.

### The rule of the nearest s does not hold its 5%

The rule was run on the flat twins themselves. Each twin took the line at the planted s nearest its
own fitted s. Two more noise levels, 0.71 and 1.41 times the bars' s, were added as a check, and
three more on DANDI 000363. The table gives the worst false alarm over the noise levels run.

| dataset | nearest s, worst false alarm | highest of the three lines, worst false alarm |
|---|---|---|
| Inagaki 2019 | 12.9%, at 1.41 times | 4.8% |
| DANDI 000363 | 32.3%, at 1 times | 19.5%, at 1.41 times |
| Chen 2021 | 13.4%, at 1.41 times | 4.2% |
| Mussells Pires 2024, compass cells | 19.3%, at 0.71 times | 4.2% |
| Mussells Pires 2024, goal cells | 9.3%, at 1.41 times | 4.4% |
| Kim 2017, bump shifting | 9.1%, at 0.71 times | 4.4% |

1. The line does not rise or fall steadily with s. In the three mouse datasets it climbs and then
   drops to almost nothing, so a fitted s a little too high can pick a line far too low.
2. With no pull planted the fitted s is often too high. On DANDI 000363 its median is 1.53 times the
   planted one, so twins at the bars' s often take the line of twice it, 0.069 in place of 0.250.
3. The highest of the three lines holds 5% in five of six datasets. On DANDI 000363 the line peaks
   between the levels the ruling names: 0.303 at 1.19 times, 0.474 at 1.41, 0.766 (0.682 to 0.810)
   at 1.68 and 0.069 at 2.

## The lines adopted, D-442

Each dataset takes the highest 95th percentile found at any noise level run between 0.5 and 2 times
the bars' s. The table holds the line at every level run, per second, from 1,000 flat twins each.

| dataset | 0.5 | 0.71 | 1 | 1.41 | 2 | adopted line |
|---|---|---|---|---|---|---|
| DANDI 000363 | 0.141 | 0.191 | 0.250 | 0.474 | 0.069 | 0.766, at 1.68 |
| Chen 2021 | 0.363 | 0.634 | 1.042 | 0.007 | 0.003 | 1.042 |
| Mussells Pires 2024, compass cells | 0.050 | 0.050 | 0.025 | 0.015 | 0.061 | 0.061 |
| Mussells Pires 2024, goal cells | 0.129 | 0.106 | 0.092 | 0.079 | 0.055 | 0.129 |
| Kim 2017, bump shifting | 0.084 | 0.069 | 0.063 | 0.056 | 0.050 | 0.084 |
| Inagaki 2019, gives no k | 0.515 | 0.735 | 1.467 | 0.025 | 0.009 | 1.467 |

DANDI 000363 ran at three more levels: 0.226 at 0.84 times, 0.303 at 1.19 and 0.766 at 1.68. Only
that dataset was run in finer steps. In the other five a peak between the levels would not have been
seen.

The percent of planted twins that clear the adopted line and give k and s within a factor of 1.5,
all at the bars' s:

| dataset | highest line, per s | as k times T | pull 0.5 | pull 1 | pull 2 | pull 4 |
|---|---|---|---|---|---|---|
| Inagaki 2019 | 1.467 | 2.93 | 0 | 0 | 0 | 36 |
| DANDI 000363 | 0.766 | 0.92 | 0 | 66 | 100 | 100 |
| Chen 2021 | 1.042 | 1.77 | 0 | 0 | 83 | 100 |
| Mussells Pires 2024, compass cells | 0.061 | 0.30 | 59 | 83.8 | 99 | 99 |
| Mussells Pires 2024, goal cells | 0.129 | 0.64 | 12 | 77.2 | 87.4 | 71 |
| Kim 2017, bump shifting | 0.084 | 0.30 | 69 | 93 | 99 | 97 |

The cost is on DANDI 000363, which would need a pull of 2 and not 0.5. No other dataset loses a pull
at which its recovery bar passed.

## Inagaki 2019 after the light, from D-222's record

D-441 item 3 rules that this light is a removal and not a push, and that Inagaki 2019 has no k from
any source. The numbers below stay as the record of what was asked and are not used as a k.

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
69% to 64%, under the 30% guard. The other noise levels were fitted without intervals. They took 8.5
minutes for the two in the ruling, 8.7 for the two between and 1.2 for the three on DANDI 000363,
61% to 56%.
