# An observation on the light's length, untested (D-401 item 1)

Written for Aarushi under D-401 item 1, which moves the post hoc proposal of D-400 item 3 out of the
score report and rewrites it here. It is an observation made after the drive test's readings were
seen. No test has been run on it and none is registered.

## What was seen

Two conditions, from two datasets, both with the light on both ALM hemispheres from the delay's
start. The numbers are the score stage's, from
`reports/bio/mouse_drive/score_stage/2026-12-12_score_report.md`.

| condition | dataset | light | drive share, t interval over mice | sessions, mice |
|---|---|---|---|---|
| 0.5 s of light | DANDI 000363 (Chen 2024), early light | one spot a hemisphere at AP 2.5 and ML 1.5, beam 1.8 mm, 5.5 mW in the files' power field | 0.045, -0.104 to 0.194 | 33, 8 |
| 0.8 s of light | Chen 2021, standard mapping | constant light stepped through four sites a hemisphere, 1.5 mW average a site, beam 0.4 mm, a 200 ms ramp down | 0.503, 0.350 to 0.656 | 80, 24 |
| 0.8 s of light | Chen 2021, reversed mappings | as above | 0.442, 0.289 to 0.594 | 55, 15 |

The observation: the shorter light reads near 0 and the longer light near 0.5.

## Why it is only an observation

- The two conditions differ in more than the light's length. The number of spots, the beam's
  size and the power differ as well, and so do the mice and the years of recording.
- There are two datasets, one condition each, so length and dataset cannot be told apart.
- The 000363 early light is not described in its paper, and its 0.5 s and 5.5 mW are constants the
  ingest code writes for every light trial. Those sessions may belong to another experiment, for
  the four reasons in `docs/bio/2026-12-12_d400_early_light_and_li_durations.md`. Under D-401
  item 3 that cell's verdict stands as recorded and is not read further until its condition is
  known.
- The pattern was noticed after the numbers were seen.
