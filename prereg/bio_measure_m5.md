# M5, the excess-variability ratio, the shared protocol

Draft for Aarushi's first reading, 1 December 2026. Not tagged. No file named here has been read for
it. It is fixed before M1, M3 or M4 is read, and each of them computes M5 on its own files when it is
scored, through its own lock's path, on her "score" for that protocol.

## The quantity

For a held state x read at times t, and a lag τ fixed for each dataset below, the ratio is

    E = V(τ) / (2R + σ²τ)

V(τ) is the variance of x(t + τ) less x(t) over pairs of reads inside held stretches. R is the read
noise's variance, counted twice since each change has two reads, and σ is the diffusion of the
dataset's row. E of 1 means the state moves only as its read noise and its diffusion allow, and E
above 1 measures the excess. One definition across datasets: only τ, R, σ and the stretches change.

## The estimator

- Pairs of reads at lag τ, both inside one held stretch, none spanning a light, a jump, a scene
  change or a stretch's end. Ring states change on the circle, wrapped to ±180°.
- V(τ) per animal is the mean squared change less the squared mean change, pooled over its pairs.
- E per animal, and the dataset's value is the median over animals. The interval is the 2.5th and
  97.5th percentiles over 1,000 resamples of animals, stretches resampled within each animal.
- The code, `scripts/bio/measure_m5.py`, is committed before the tag, with a unit test on simulated
  states of known E.

## Per dataset, each fixed before its own protocol's tag

| dataset, protocol | held state | held stretches | τ | R | σ |
|---|---|---|---|---|---|
| Kim 2017 visual shifting, M1 | the compass's phase | the darkness before each bar | 1 s | open, question 1 | open, question 1 |
| Kim 2019 OFFSET10, M3 | the compass's offset to the scene | within one showing of a scene | 1 s | open, question 1 | open, question 1 |
| Kim 2019 OFFSET08v3, M4 | open, question 2 | | | | |
| 000363 score half, M6 | the plan on the late-delay coding direction | the delay of undisturbed trials, outcomes not read | 0.3 s | the decoder's read variance on the fit half | open, question 3 |

## Precision target

An interval no wider than 0.5 in the ratio, so that a ratio of 1.5 is told from 1. Question 4.

## Twins

At each subset's published size, its animals, stretches and reads a stretch from the listing, with R
and σ from the rows, simulated at E of 1, 1.5 and 2, the estimator recovers E within the target in at
least 80% of 1,000 simulated datasets. A dataset whose twins miss is reported as not measurable at
this size, with the size that would reach it, and is not loosened.

## Instrument checks, before the quantity is read

- Kim 2017: in lit stretches the bump follows the bar at the session's own offset, as the authors
  show. Kim 2019: the authors' deposited per-trial offsets are reproduced.
- 000363: the decoder reproduces D-205's read sigma of 1.29 on the fit half, which was read.

A failed check stops M5 on that dataset.

## References, labelled as references

- Fly, FC2 goal: the change's variance 123 deg² at one frame, about 550 by 7 to 9 s and flat to 39 s
  (D-266, grade B), and the whole recording's σ 12.5° against the stable stretches' 11.5° (D-281).
- Mouse: the behavioural σ, each session's read σ times 0.453 (0.341 to 0.614) (D-247, D-253, grade
  C), the decoded state moving more than the behaviour allows.

Agreement with a reference is reported as replication across datasets, with no hit or miss.

## Scoring and the row

Each dataset's E is written as a grade A row by the rows script when its protocol is scored. The
D-row and the tag `prereg-bio-measure-m5-v1` follow the second reading.

## Questions for the first reading

1. The compass has a read-noise row from other flies, EPG's 12.1° (D-267), and D-273 read Kim 2017's
   own dark trials for read noise, but no row gives its diffusion. Should σ come from a short-lag
   fit on the same stretches, from the FC2 goal's 11.5° as a stand-in, or should the compass's E be
   read against read noise alone, V(τ) over 2R?
2. In OFFSET08v3 the offset is driven by the fly's turning, M4's own quantity. Should M5 there read
   the residual after M4's gain, or leave M4's subset out of M5?
3. 000363's σ: the behavioural σ (grade C), which carries the mouse's known excess, or the read σ
   from the fit half, against which E near 1 is expected?
4. Is 0.5 in the ratio the precision that makes E useful beside the language model's?
5. τ of 1 s for the fly and 0.3 s for the mouse, the latter set by 000363's 1.2 s delay?
