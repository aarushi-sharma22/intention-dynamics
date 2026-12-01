# M5, the excess-variability ratio, the shared protocol

For Aarushi's second reading, 1 December 2026, her first-reading rulings written in. Not tagged. No
file named here has been read for it. It is fixed before M1 or M3 is read, and each of them computes
M5 on its own files when it is scored, through its own lock's path, on her "score" for it.

## The quantity and its reading

For a held state x read at times t, and a lag τ, the ratio is

    E = V(τ) / (2R + σ²τ)

V(τ) is the variance of x(t + τ) less x(t) over pairs of reads inside held stretches. R and σ come
from one rule for every dataset: the multi-lag line, V(kΔ) = 2R + σ²kΔ fitted by least squares over
the short lags k of 1 to 4 frames or bins, on the same stretches the ratio is read on. No behavioural
σ, no row from another dataset and no stand-in from another system enters.

E then measures departure from free diffusion at lag τ. Near 1 is free diffusion. Below 1 is
confinement, as a valley gives. Above 1 is excess wandering. The paper compares species by the shape
of E against the lag, not by its value at one lag.

## The estimator

- Pairs of reads, both inside one held stretch, none spanning a light, a jump, a scene change or a
  stretch's end. Ring states change on the circle, wrapped to ±180°.
- Per animal: V at every lag from its pairs, R and σ from its own multi-lag line, then E.
- The primary lag is 1 s for the fly and 0.3 s for the mouse. Beside it, the E curve from 5 frames or
  bins to the longest lag with at least 50 pairs in every animal. The lags of 1 to 4 are left out of
  the curve, being the ones that fit R and σ.
- The dataset's value at each lag is the median over animals. Its 95% interval is the 2.5th and
  97.5th percentiles over 1,000 resamples of animals, stretches resampled within each, the line
  refitted in every resample.
- The code, `scripts/bio/measure_m5.py`, is committed before the tag, with a unit test on simulated
  states of known E.

## The datasets

| dataset, protocol | animals | held state | held stretches |
|---|---|---|---|
| Kim 2017 visual shifting, M1 | 10 flies | the compass's phase | the darkness before each bar |
| Kim 2019 OFFSET10 Janelia natural scenes, M3's primary | 10 flies | the compass's offset to the scene | within one showing of a scene |
| Kim 2019 OFFSET10 scenes that are not reliable, M3's second | 10 flies | the same | the same |
| 000363 score half, M6 | 28 mice, 173 sessions | the plan on the late-delay coding direction | the delay of the 38,035 undisturbed trials, outcomes not read |

OFFSET08v3 is left out, its offset being M4's quantity. The K-locked behaviour subset is out of the
registered set (D-291).

## Precision target

A 95% interval no wider than 0.4 in the ratio at the primary lag, met in at least 80% of twins at the
subset's size. A subset that misses is reported as not measurable at this size, with the size that
would meet the target, and the target is not loosened.

## Twins, before registration

At each subset's published size, its animals, stretches and reads a stretch, with R and σ at the
values the multi-lag line gives on the read datasets, Kim 2017's visual-environment dark trials for
the compass (D-273) and 000363's fit half for the mouse. Three regimes, 1,000 simulated datasets each:

- free diffusion, where the estimator must recover E near 1;
- a valley of the measured width and stiffness, the compass's basin of 150° at 0.156 per s and the
  mouse store's valleys at 1.46 and 1.37 per s, where it must give E below 1;
- diffusion with changes at the measured rate, 4.39 a minute at the measured sizes for the fly and a
  switch at the 27.7 s lifetime for the mouse, where it must give E above 1.

## Instrument checks, before the quantity is read

- Kim 2017: in lit stretches the bump follows the bar at the session's own offset, as the authors
  show. Kim 2019: the authors' deposited per-trial offsets are reproduced.
- 000363: the decoder reproduces D-205's read sigma of 1.29 on the fit half, which was read.

A failed check stops M5 on that dataset.

## References, labelled as references

- Fly, the FC2 goal: the change's variance 123 deg² at one frame, about 550 by 7 to 9 s and flat to
  39 s (D-266, grade B), a curve that flattens as confinement does.
- Mouse: the behavioural σ, each session's read σ times 0.453 (D-247, D-253, grade C), a reference
  only and not an input.

Agreement with a reference is reported as replication across datasets, with no hit or miss.

## Scoring and the row

Each dataset's E at the primary lag, and its curve, is written as a grade A row by the rows script
when its protocol is scored. The D-row and the tag `prereg-bio-measure-m5-v1` follow the second
reading and the twins.

## Questions for the second reading

1. At the measured stiffnesses a valley lowers E, before read noise, to 0.93 for the compass at 1 s
   and 0.81 for the mouse at 0.3 s. The compass's sits inside the precision target, and its
   confinement shows on the curve, 0.69 at 5 s and 0.51 at 10 s. Is "E below 1 under a valley" read
   at the primary lag or on the curve?
2. The compass has no measured change rate, so its third twin borrows the FC2 goal's 4.39 a minute.
   Does that stand for a twin, the estimator itself taking nothing from another system?
3. The mouse's third twin switches at Chen 2021's lifetime, 27.7 s, rare within a 1.2 s delay. Is a
   twin with so few switches enough, or should the rate be raised until E above 1 is visible?
