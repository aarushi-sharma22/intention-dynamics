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
