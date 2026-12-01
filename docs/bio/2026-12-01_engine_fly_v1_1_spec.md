# Engine fly v1.1: the two kept misses measured, spec

Approved by Aarushi at her second reading on 1 December 2026 (D-281). Her rulings before the draft,
on 30 November 2026, are written in: Measurement B's falloff fitted on the 180° groups and run as a
prediction across groups with the far-side share beside, the change signed along the inside change's
direction, the engine keeping the stable-stretch σ with the whole-recording σ as a check, the
threshold at the 99th percentile of the read noise and the stable-stretch σ together, the sham
windows, lights and jumps left out of the count, and a goal change moving the valley's centre with
the bump. Her rulings at the first reading, the same day, are written in too: the span correction
recorded in the D-row that approves this spec with a dated line in the scouting note, the null's
valley named as a reason the rate is a floor, the random mask named in the limits, and the
extrapolation named in the report. Nothing has run.

No unread file is opened. The behaviour-session files stay under the K lock (D-279) and the L-06
subsets stay unread. Every file read here was read whole by D-266's step 4 (D-275) or D-274's step 4.
The mouse slot, its rows and its tags do not change.

## What v1 kept

Two misses, recorded as findings and not retuned (D-276). The engine's goal moves beyond D-266's
read bound on 38% of sham onsets against the flies' 56% (48% to 63%), and on 53% of readable bar
jumps against 75% (70% to 80%). In the 60° partial mapping the offset changes by 30° outside the
trained span (17° to 83°), where v1's hard edge gives 4°. Each miss names a thing with no row. v1.1
measures each thing on data already read, enters it at grade B, reruns the presets with no dial
touched, and reports whether the miss closes. Neither row is set from its miss.

## Measurement A, the goal's wandering over the whole recording

The data are the 27 recordings of D-266's 15 unlit FC2 flies, the phase read as step 4 read it,
frames under the floor unreadable, at 0.199 s a frame.

The whole-recording noise is D-266's multi-lag line: the variances of the phase's change at lags of
1 to 8 frames, a straight line through them, R half its intercept and σ the square root of its
slope over the frame. It runs over every run of consecutive readable frames in each recording, the
authors' stretches not selected, with the bar jumps' spans (below) left out. R and σ are per fly
under D-123's rule: a fly whose slope is negative has no σ and is counted out, its count reported.
The row is the median over flies with its interval over 1,000 resampled flies. It is a check row
beside `fly.goal.sigma`, 11.52 (9.43 to 15.13), which stays and stays loaded.

A goal change is found by a scan. A candidate onset t sits at each frame, with D-266's windows: B
from t - 1 s to t, and A from t + 1 s to t + 2 s, each with at least 3 readable frames. The
movement m is A's circular mean less B's. A change is a movement beyond T = 41.0° that holds. T is
the 99th percentile of |m| when the phase is the stable-stretch row read with the read error, at
the rows' medians, σ 11.52 and R 49.4 deg², with 3 frames in each window. The variance is 2R/3 +
σ² times 5/3 s, where 5/3 s is the variance of the difference between the two windows' means on a
unit random walk, 1 s for the gap and a third for each window. The SD is 15.9° and T is 2.576 times
it. The null leaves the valley out, so T is conservative and the counted rate is a floor on that
account too.
The change holds if the circular mean over the 5 s after A, t + 2 s to t + 7 s, with at least 10
readable frames, lies within T of A's mean. T and the hold are fixed here and not revisited.

The scan runs frame by frame through each recording. After a change at t the next candidate is t +
2 s, so one change counts once. A candidate counts only when its span, t - 1 s to t + 7 s, lies in
one recording and outside every excluded span. Each bar jump is excluded from 1 s before its onset
to 5 s after its stimulus ends, D-266's clearance. Each sham onset, 30 s before each jump, is
excluded from 1 s before it to 2 s after it, its windows. No recording of these flies has a light.
The rate and the test therefore read separate frames.

A fly's rate is its changes over its exposure, the counted candidates times the frame, in changes
per minute. The report gives the median over flies with its interval over 1,000 resampled flies,
and the pooled rate, all changes over all exposure. The sizes are the changes' m, signed, pooled
over flies, shown as a histogram and summarised by their 21 quantiles at every 5%.

The row `fly.goal.changes` holds the pooled rate and the 21 quantiles. In the engine the changes
arrive as a Poisson process at that rate, each size drawn by interpolating the quantiles at a
uniform draw. Each change moves the valley's centre g and the bump z_g together by its size, so the
stored goal itself changes. A change below T is neither counted nor added, and the null that sets T
leaves the valley out, so the measured rate is a floor on both accounts. The row says it is a floor
and why, and so does the report.

## Test A and its check, written before the rerun

The test reruns the jumps preset (`maimon_jumps`) at the middle stiffness with the change process
added and `fly.goal.sigma` unchanged, read by D-266's windows and bound with the row's read error
and mask, as v1 read it. The miss closes if the engine's sham rate lies within the flies' 48% to 63%
and its moved share within their 70% to 80%. If not, the report says by how much and in which
direction, and the row stays. The low and high stiffness run beside.

The check runs 200 engine flies of the `mussellspires2024` trial, 10 minutes each with no jump,
with the change process and the stable-stretch σ, read with the row's read error and random mask.
They are read by the multi-lag rule above, and the check is met if their median σ lies within the
flies' whole-recording interval. The test and the check are reported whatever they show.

## Measurement B, the map's falloff

A correction comes first. D-274's step 4 took a half map's span from its lowest to its highest bar
position. Position 88 is position 0, so a span holding or crossing it was read the long way round
and every probe in it classed inside. Here a span is the shortest arc holding its half map's
positions. The 60° group, OFFSET07v2, is unchanged at 20 inside and 20 outside, so D-274's 82° and
30° and v1's preset stand. OFFSET07 moves from 47 inside and 37 outside to 42 and 42, and OFFSET07v5
from 81 and 15 to 47 and 49, each with outside probes in 10 flies. OFFSET07v4 has none outside
either way. D-274's reading that in the 180° groups the angles outside move about as much as those
inside was made on the old classing. These counts come from the probes' positions alone, before any
change was read. The correction goes in the D-row that approves this spec, with D-274's row left as
it is, and one dated correction line goes into the Kim 2019 scouting note
(`docs/bio/scouting_kim2019.md`) under its partial-mapping table, where the 180° groups are
described. The paper's fly section does not describe the 180° groups, so it takes no line.

The data are D-274's probe offsets (`reports/bio/kim2019_scout/step4_flies.json.gz`), per fly, half
map and probe position, a change being the probe after the half map less the probe before. In each
half map the inside change i is the circular mean of its inside probes' changes. Each outside probe
gives its distance d from the span's nearest edge, at 180/44 degrees a position, and its change o
signed along the inside change, o times the sign of i. |o| stands beside for continuity with D-274.

The falloff is fitted on the 180° groups, OFFSET07 and OFFSET07v5, pooled over their 20 flies. It is
the outside change over the same half map's inside change against d, of the form f(d) = 2^(-d/w),
where w is the distance at which the change falls to half its inside value. w is fitted by least
squares of o on f(d) times |i| over every outside probe, so a half map whose inside barely moved
carries little. Its interval is over 1,000 resampled flies within each group. The outside probes
sit 20° to 90° from the edge, and 110° once. If the least squares sit at no falloff, w is unbounded,
the row says so, and the engine's edge shifts the whole ring.

The far-side share stands beside and is never a width. On OFFSET07v2 it is the slope through the
origin of o on |i|, every outside probe lying 147° to 151° from the edge, with its interval over
resampled flies, named as a share at about 148°.

## Test B, a prediction across groups

The row `fly.training.edge` holds the form and w. The engine's offset at a scene angle becomes the
base plus the shift times f(d), d the angle's distance from the trained span's nearest edge, f 1
inside. The 60° preset (`kim2019_partial`) keeps its inside set to the measured 82.3° by
construction and its inside probes at ±15°. Its outside probes move from ±90°, 60° from the edge,
to ±178°, 148° from it, the flies' mean distance. Its outside change is read signed along the inside
shift, and absolute beside. It is a prediction from other flies. The report says that it
extrapolates the falloff fitted on the 180° groups' 20° to 90° out to 148°, with the far-side share
at the measured distance beside it.

The order is fixed. w is fitted and the row written, the preset is rerun and its outside written,
and only then is OFFSET07v2's signed outside read: the median over flies of each fly's mean, with
its interval over 1,000 resampled flies. A hit if the engine's signed outside lies within that
interval, and a miss if not, by how much and which way. The absolute change stands beside against
D-274's 30° (17° to 83°).

## The rows, the engine and the presets

Three rows enter under the fly at grade B, written by the rows script from the records, none typed
by hand: `fly.goal.sigma_whole`, a check row the engine does not load, `fly.goal.changes` and
`fly.training.edge`, each naming its record and its rule. The engine gains the change process on the
goal ring and the falloff on a trained span, each refused when its row is missing.

The change process acts wherever the goal ring runs, so the light preset changes with it. Its
landing and its return are reported beside v1's as a consequence and not a test, the flies returning
after 95% of classed lights and v1's engine after all of them. The bump-shifting, three-site,
control and training presets read the compass, which the goal does not reach in open loop, and the
process draws from its own random stream, so they must come out as v1's did, and the report checks
it. So must the jumps preset's compass rows.

## Limits

The engine's random mask does not carry the recordings' runs of unreadable frames, as v1's limit
already says, and the check's 200 engine flies are read through that mask.

## Read before this spec

On 30 November 2026, while the layout of the flies' record was looked at before the rulings, one
OFFSET07v2 fly's four probe changes were printed. Fly 20180918a, after its first half map, read
-68.8° inside and +0.3° outside, and after its second, +99.0° inside and -98.2° outside. No other
change has been read. The probes' positions and the counts above were read to write this spec.

## Compute

Measurement A rereads the 27 recordings' phase as step 4 did, and Measurement B reads the per-fly
record. Test A's preset reruns in about the minute v1's took, and Test B's in seconds. The check's
200 engine flies of 10 minutes each are estimated before they run. Every run over ten minutes is
estimated first and reported.

## Amendment, 1 December 2026, before the 60° group's outside is read

By Aarushi's ruling after the two measurements (D-282), with OFFSET07v2's signed outside not yet
read.

- Test B is written as two predictions. The first is the signed outside, 3.5° at the preset's 148°,
  the inside's 82.3° times f(148) at w = 32.5°, with 0° to 27° across w's interval over resampled
  flies, a hit or a miss by whether it lies within the flies' interval. The range is wide, 205 of the
  1,000 resampled fits sitting at the search's floor, so a hit inside it is weak, and the report says
  so. The second is the unsigned outside, the engine's own under the falloff with its noise and mask,
  read as D-274 read the flies, against their 30° (17° to 83°), a second reading, since D-274 read
  that number. If the unsigned misses, the finding is recorded as training loosening the map outside
  the span, in the paper's misses and in the next version's list, as an exploratory reading at grade
  B.
- The check outside the spec, the scan on the engine's own goal with no change process, is kept in the
  record as D-266's checks were: 0.47, 0.22 and 0.12 changes a minute at the low, middle and high
  stiffness against the flies' 4.4 (`reports/bio/fly_v1_1/null_scan.json`).
- The 180° groups' unsigned movement at the outside probes against the inside's is recorded as an
  exploratory reading with its numbers, in the parameter table.
