# Two new twin bars, proposed under D-423 item 4

Written on 14 December 2026, for a reader who cannot open the project's repository. This is a
proposal for Aarushi's approval. Nothing in it is registered until she says so, and nothing in it
has run. The bars run later, in their slot in the compute queue, after the bars already registered
under D-415 and D-418.

The bars join the twins protocol of the fitted-dynamics work, the protocol called the dynamics law
(prereg/bio_dynamics_law.md). That protocol is on the working branch feat/bio-hold-drive-law and is
not yet on the main branch, so this proposal is written as its own document. Once approved, its text
goes into that protocol.

## What a twin and a bar are

A twin is a simulated dataset of known shape, built with a species' own counts of trials or
stretches, units and noise, and fitted by the same tool as the real data. A bar is the share of
twins in which the tool must recover the planted shape before any fitted result is reported. The
standing bars are 80% power, for finding a shape that is there, and a 5% false alarm, for calling a
shape that is not.

## The classes the bars test

The named classes are the three drift shapes of D-421, each fitted as a hidden state seen through a
noisy readout. Flat has no drift. One well pulls the state toward one stable point. Two wells pull
it toward one of two stable points with a ridge between them.

The free class is a drift with no shape assumed, fitted and scored like the named classes (the
direction document of 14 December, section 7). Classes are compared by held-out log likelihood,
fitted on the fit half and scored on the test half. Claude's proposed comparison rule is D-421's:
one class beats another when the 95% t interval, over test-half sequences, of the difference in
their held-out log likelihoods lies above zero.

The stability test is the call of D-418 item 3. A state is part of a stable set only where the drift
just below it points up and the drift just above it points down, each with its 95% interval
excluding zero.

## Why the ring and the line need a second direction

A stable set is a set of states the coordinate returns to after a small push. A ring or a line is a
set along which a push is not undone, while a push off it is. Along a single coordinate there is no
"off". A line of neutral stability read along itself is a flat floor, and a ring read by its angle
alone is a flat floor on the circle. Both are exactly the named flat class there.

So the ring is planted in two dimensions: the plan coordinate and one direction across the set. In
the mouse the second direction is a second coding direction of the same units. In the fly it is the
bump's amplitude, the length of the population vector, beside its phase. The free class for the ring
is a drift field over the two dimensions, not a curve. The direction document defines the free class
as a curve, so the field is an extension that needs Aarushi's approval.

The line of neutral stability is planted along the coordinate as a bounded segment, with walls that
pull the state back at its ends. Along one coordinate this is what the named classes can be scored
against. It tests whether the free class can tell a held segment from an open floor and from wells.
Whether a push off the line returns is read in two dimensions, as for the ring.

## The ring bar

Planted shape. In the mouse, the state moves in a plane. It is pulled toward a circle of radius 1
about the centre at 2 per second and moves freely around it, with noise of 0.3 per root second in
each direction. A quarter of trials get a push of 0.5 toward the centre at the wait's middle. In the
fly, the bump's phase moves freely on the ring with noise of 20 degrees per root second. Its
amplitude is pulled back toward its resting height at 0.5 per second. A quarter of stretches get a
push that halves the amplitude at the stretch's middle. All other settings are the species' base
twins of D-399 and D-415: 60 units, 200 trials and a 2 s wait in the mouse, and 16 stretches of 100
frames at 5 Hz read by 16 columns in the fly.

Recovered means, in Claude's reading, three things in the free class's fitted field. Across the set,
the stability test passes in each of 8 equal sectors of angle. Along the set, no stable point is
called. The fitted set's radius, or resting amplitude, lies within a factor of two of the planted
one.

Proposed pass count: 80 of 100. Finding a set that was planted is the power side of the standing
bars, held at 80%.

## The unlisted-shape bar

Planted three-well drift. In the mouse, f(z) = -(k / 2 pi) sin(2 pi z) between -1.25 and +1.25, with
k of 2 per second. Its stable points sit at -1, 0 and +1, its ridges at -0.5 and +0.5, and each
well's slope is -2 per second, the slope of the two-well twin. Beyond 1.25 on either side, the drift
keeps its edge value and adds a pull back of 2 per second. In the fly, f(phi) = -(k / 3)(180 / pi)
sin(3(phi-c)), with k of 0.5 per second. Its stable points sit 120 degrees apart, each with the
slope of the two-well twin.

Planted line of neutral stability. In the mouse, the drift is zero between -1 and +1 and pulls back
at 2 per second beyond them. In the fly, the drift is zero over an arc of 120 degrees centred on the
goal and pulls back at 0.5 per second outside it. In two dimensions, the state is also pulled back
to the line, or to the bump's resting amplitude, across it, at the same rates.

Pass counts are read separately for each planted shape.

1. Recovered by the free class: the stability test on the free class's fitted curve finds the
   planted set, three stable points for the three wells, and for the line no called stable point
   inside the segment with the walls called at both ends. Proposed: 80 of 100. Recovering a shape
   that is there is the power side, held at 80%.
2. Rejected by every named class: the free class beats each of flat, one well and two wells on
   held-out likelihood. Proposed: 95 of 100. A named class that ties on a planted unlisted shape
   would put a wrong name on a result, which is a false alarm, held at the standing 5%.

## Where the bars are read

At each species' base, then on the grid of counts the twins already use: 200 to 6,400 trials in the
mouse and 16 to 4,096 stretches in the fly, doubling. The smallest count at which each bar passes is
reported as a condition, as D-418 item 1 does for the fly. Each point runs 1,000 twins and the bar
is read as a share, as the bars of D-415 are. Where the rejection bar fails at a dataset's size, a
named class reported for that dataset carries the note that an unlisted shape at that size could
have been given that name.

## A gap left open

These two bars test the free class on shapes outside the named classes. No bar yet tests the
reverse: on a planted named shape, the free class should not win by the margin and report an
unlisted shape. Without it, an unlisted result could be a named shape the free class fitted too
closely. If wanted, a third bar would be: on the flat, one-well and two-well twins, the free class
beats the planted class in at most 5 of 100. It is not proposed here because the ruling asked for
two bars.

## The bin check for the mouse fits, added under D-431

The mouse fits read the coordinate in 50 ms bins, and the drift slope they give can depend on the
bin. This check asks whether 50 ms already gives a settled slope. It runs on twins only, with the
bars of D-415, D-418 and D-424 in their queue slot, and its code is not yet written.

On the two-well twin at the mouse's base setting, 200 trials and 60 units, 1,000 twins, the
registered split-half fit gives the drift slope at each of the two stable points at bins of 25, 50
and 100 ms. The twins are simulated at a 2 ms step and counted in 10 ms base bins, and 25 ms is not
a whole number of base bins, so the check draws its twins at a 1 ms step with 5 ms base bins, from
the same seeds. The 50 ms fit at the registered 2 ms step is read beside it, to show that the step
itself changes nothing.

The statistic at each bin is the median ratio of fitted to true slope at each stable point, the
quantity the slope bar reads, with its 95% bootstrap interval over twins. Two neighbouring bins
agree when their medians differ by less than 0.1 at both stable points, a tolerance proposed here.
The slope estimate has stopped changing at a bin that agrees with a neighbouring bin, as the
residual dynamics method chose its bin. The bin used for real data is the one at which the estimate
stops changing. If 50 ms agrees with 25 ms or with 100 ms, it sits on the plateau, the report says
so, and 50 ms is kept. If it agrees with neither, no plateau is found between 25 and 100 ms, and
the bin comes back to Aarushi before any fit on read data.

It is 4,000 twins, three bins at the 1 ms step and the registered 50 ms beside them. With each
twin's simulation doubled by the finer step, it is estimated at about 10 minutes on three workers
and at most 30, timed by a pass on a few twins before it starts.

## The unsupervised check, proposed under D-425 and approved under D-427

Rule 4 of the coordinate rule in the direction document allows one unsupervised check per dataset,
and no more. It asks whether the largest shared fluctuation of the recorded population during the
wait lies along the supervised coordinate. This section was proposed under D-425 and approved as
proposed under D-427, with Finkelstein 2021 out of it for want of a licence. It has not run.

### Method

Factor analysis, fitted per session or recording on the wait's bins of undisturbed trials in the
read half. Each bin of each trial is one sample. In the mouse the inputs are spike counts in 50 ms
bins over the delay, square-root transformed, from the units the dataset's coordinate reading keeps.
In Daie 2021 they are the fluorescence frames over the delay, from the cells its axis keeps. In the
fly they are the columns' fluorescence per frame over the read stretches. Each unit, cell or column
is centred on its own mean over the kept bins and nothing else is removed, so a shared ramp that is
not about the options can lead and be seen.

Gaussian-process factor analysis was the alternative. It smooths the latents in time and costs
roughly five to ten times as long. Plain factor analysis was proposed because one check per dataset
is allowed and the plain method is the cheaper one to repeat across the datasets below, and D-427
approved it, so the smoothed method is not used.

### Latent dimensions tried

One to ten in the mouse and in Daie 2021, and one to six in the fly, whose sets have 16 columns or a
few more. The count is chosen per session by five-fold cross-validated likelihood, with folds by
trial or by stretch. The chosen count is reported per session.

### The statistic

The fitted loadings are made orthonormal, and the leading dimension is the one with the largest
shared variance. The statistic is the cosine between that leading loading vector and the supervised
axis, in the space of the units, and the share is its square, the fraction of the leading dimension
that lies along the axis. In the mouse the axis is the coding direction of the dataset's coordinate
reading. In the fly the supervised coordinate is an angle, so the share is taken on the plane of the
population vector's cosine and sine weights, and the share along the uniform direction, which
carries the bump's amplitude, is reported beside it.

The null is a shuffle, 1,000 times per session. In the mouse and in Daie 2021 the trials' option
labels are permuted within the session and the axis refitted. In the fly the columns' angles are
permuted and the plane rebuilt. A session's share is flagged low when it does not exceed the 95th
percentile of its own null. Per dataset the report gives the median share, its interval over
animals, and the count of sessions flagged. A low share is reported as a finding and is not
interpreted.

### Where it sits in the queue

After the bars of D-415, D-418 and D-424, on mains, with its time estimate restated before it
starts (D-427), and before any fit on read data that the bars allow.

### Datasets and time

It runs only where the read half has a supervised axis. A timing pass on one session per dataset
comes first, and the estimate is restated before the run starts. The estimates below are for a quiet
machine on mains and could be two to five times longer under the load seen on 14 December.

| dataset | sessions or recordings | estimate |
|---|---|---|
| Inagaki 2019 | 54 | about 10 minutes |
| Chen 2021 | 135 | about 40 minutes |
| DANDI 000363, fit half | 168 | about 30 minutes |
| Daie 2021 | 82 | about 30 minutes, most of it reading the 6.25 GB file |
| Kim 2017, read sessions | 54 | about 10 minutes |
| Kim 2019, read sessions | 104 | about 15 minutes |
| Mussells Pires 2024 | up to 90 recordings | about 15 minutes |

That is about 2.5 hours in all, longer than 30 minutes, so it runs on mains. It does not run on
Finkelstein 2021, out for want of a licence (D-427), on Li 2016 or Guo 2017, where no supervised
axis has been read, or on Green 2019, Seelig 2015, Dan 2024, Panichello 2024 or CRCNS pfc-3, where
nothing is held or no population is recorded on a single trial. The language models enter only if
the existence test finds a held state.
