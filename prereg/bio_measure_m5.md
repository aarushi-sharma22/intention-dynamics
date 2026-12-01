# M5, the excess-variability ratio, the shared protocol

Aarushi's second reading, 1 December 2026, her rulings at both readings written in. Not tagged. No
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

The fly's held state is the compass's offset to the scene, not its phase, since in closed loop the
phase follows the fly's turning and the offset is the held map. M3's draft read the offset already,
which the second reading confirmed. M1's draft read the phase in darkness, and now reads the offset
in the 5 s of closed loop before each jump.

## The estimator

- Pairs of reads, both inside one held stretch, none spanning a light, a jump, a scene change or a
  stretch's end. Ring states change on the circle, wrapped to ±180°.
- Per animal: V at every lag from its pairs, R and σ from its own multi-lag line, then E.
- Each system's primary lag is set by its twins before any data are read: the shortest lag at which
  the valley twin's E is at most 0.8 and the precision target is still met, with at least 50 pairs
  in every animal. Beside it, the E curve from 5 frames or bins to the longest lag with at least 50
  pairs in every animal. The lags of 1 to 4 are left out of the curve, being the ones that fit R
  and σ. The first reading's 1 s and 0.3 s were replaced at design stage, the twins' numbers being
  the reason.
- If no lag within the mouse's delay meets both conditions, the protocol says the mouse cannot show
  confinement at this delay length, and its E is reported descriptively, not as a registered
  measurement.
- The dataset's value at each lag is the median over animals. Its 95% interval is the 2.5th and
  97.5th percentiles over 1,000 resamples of animals, stretches resampled within each, the line
  refitted in every resample.
- The code, `scripts/bio/measure_m5.py`, is committed before the tag, with a unit test on simulated
  states of known E.

## The datasets

| dataset, protocol | animals | held state | held stretches |
|---|---|---|---|
| Kim 2017 visual shifting, M1 | 10 flies | the compass's offset to the bar | the 5 s of closed loop before each of 64 jumps |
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
values recorded on the read datasets. Three regimes, 1,000 simulated datasets each.

- Free diffusion, where the estimator must recover E near 1.
- A valley at the measured restoring rate, where it must give E below 1. For the fly's offset in
  closed loop that rate is the scene's pull, 0.935 per s (`fly.compass.scene`, grade B), not the
  darkness basin's 0.156.
- Diffusion with changes at the measured rate, where it must give E above 1. The fly's rate is the
  goal's 4.39 a minute at its measured sizes, borrowed and labelled so. The twin checks only that
  the estimator detects excess when it exists, and the estimator borrows nothing. The mouse's
  change twin uses whatever rate makes E above 1 detectable at the registered lag, and the smallest
  switching rate the measurement can detect at this size is reported as a stated limit.

M1's twins, run first on 20 datasets a regime at D-273's recorded read: free diffusion gives E of
0.99 to 1.01 out to 4 s, and the valley's E falls to 0.80 at 1.13 s and 0.58 at 2.14 s. The rule
picks 1.26 s, where every twin met the precision and each fly kept about 280 pairs. The stretches
are 5 s, so a 10 s lag cannot sit beside it, and the curve runs to about 4.2 s. The change twin
gave E of 0.95 to 1.03 at every lag, the point the third reading below asks about.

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

## Questions for the third reading

1. Changes at a Poisson rate add variance in proportion to the lag, as diffusion does, so the line
   fitted on the same stretches' short lags absorbs them and E stays near 1, as M1's change twin
   shows. E above 1 needs variance growing faster than the lag, as a drift that persists or a
   change that ramps over seconds gives. Should the third twin be such a regime, or should the
   protocol state that E cannot see jump-like changes, which a count of changes measures instead?
2. 000363's decoded positions look confined through the decoder's blur alone: the fit half's fitted
   stiffness has a median of 6.85 per s, of which the blur gives 6.69, leaving 0.28 net (D-205's
   record). The mouse's twins must run through the decoder, its grid filter at the measured blur,
   or E below 1 would be the decoder's. Should they, as D-199's toy twins do?
3. M3's twins need the length of a scene's showing, which no note records. May the instrument check
   read the files' trial lengths, counts and durations only, before the twins are set?
