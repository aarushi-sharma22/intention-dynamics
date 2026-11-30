# Bio fly v1: a registered measurement of the comparator's gain K, draft

## Status

Draft for Aarushi's second reading, under D-278, two readings before the tag engine-fly-v1. Her
rulings at the first reading, 30 November 2026, are written in: the pre-light heading as the
compass's own read position, the bar's angle beside, the sign from the authors' code checked once on
a session already read, the median of per-fly slopes as the primary, and radians per s in the row.
A measurement and not a test: it has no pass rule and no hit or miss, and its result replaces the
engine's grade E row `fly.comparator` with a grade A row. No file of Kim 2017's behaviour under
bump shifting has been read. Its 40 files, each of the 10 sessions' compact, Bayesian, behaviour and
image stack files, are hashed in `reports/bio/fly_unread_subsets.md` (L-06), and the rule below is
fixed before any of them is opened.

## The disclosure

The supplement's fig. S2E reports these sessions. Its caption, read in text only on 30 November
2026 while the screen's protocol was found, says that the flies turned more under the light than in
control segments between 1 s and 2.5 s, that the variance of the turning grows with the bump shift's
distance, and that turning against shift is drawn with the identity and inverse identity lines. The
figure's values were not read. The sign of the relation is therefore foreseeable, and so this is a
measurement of its size.

## The trial set

The authors' rule from the supplement, applied as written: a light is kept unless the scene's
orientation has a circular variance above 0.2 over the 5 s before it, the fly stops flying in those
5 s or in the light's 2.5 s, or the Bayesian sampling finds no successful bump jump. The authors kept
47 trials from 10 flies, and the count the rule gives here is reported beside theirs.

## The readings

- The turning: the left less the right wing-beat amplitude from the behaviour file at 1 kHz, times
  the closed-loop gain of 7.63° per s per degree, its mean from 1 s to 2.5 s after the light's
  onset, in radians per s and in degrees per s beside.
- The compass: the population vector's phase on raw F from the compact file's 16 ROIs, D-273's read
  after its second amendment, on the volumes above the session's floor.
- The pre-light heading: the compass's own read position, the circular mean over the last 1 s before
  the onset, in the compass's frame, so no offset enters. Beside it, the bar's angle over the same
  second from the arena's x position, carried into the compass's frame by the session's
  phase-to-bar offset, the circular mean of the phase less the bar over the pre-light volumes only.
- The compass after: its circular mean from 1 s to 1.5 s after the onset, the supplement's window.
- The regressor: the sine of the pre-light heading less the compass after.
- K, the primary: each fly's least-squares slope through the origin of its turning on its regressor,
  and the median over flies, with its 95% interval over 1,000 resampled flies, the fly being the
  unit. Beside it, the slope over all kept trials pooled, and K with the bar's angle as the heading.
- The turning's noise: the root mean square of each trial's turning about its fly's line, the median
  over flies with its interval over resampled flies, in degrees per s.

## The sign

Which way a positive wing-beat difference turns the compass's phase is fixed from the authors' code:
the closed-loop gain's sign that turns the arena's x position, and the angles `get_pva` gives the
ROIs. It is checked once, before "score", on a session already read, with no neural quantity:
bump shifting's session 20160330b, read in D-273's step 4, its behaviour file
`04. powerbox bump shifting/bump_v1_ss96x3_20160330b_142409_behavior.mat`. Over its closed-loop
stretches, the bar shown in the first second of each of its 40 trials before the light, the sign of
the correlation between the wing-beat difference and the bar's angular velocity from the arena's x
position must match the code's. If they differ, the script stops and the difference comes to
Aarushi before "score".

## The lock's path and the score

A scoring script, written and committed before "score", reads nothing until each file it opens
matches its SHA-256 in the listing, the listing's own SHA-256 recorded in the D-row that registers
this measurement, and it refuses on any mismatch. It runs once, on Aarushi's "score", and writes its
record. K then enters `docs/bio/engine_parameters.md` as `fly.comparator` at grade A in radians per
s, in place of the convention, with degrees per s beside, and the turning's noise as a new row at
grade A, each citing the record.

## Amendment, 30 November 2026, before the tag

- The turning is read from the behaviour files, MATLAB class objects that scipy returns as opaque,
  through `mat-io` 1.0.2 (BSD-3-Clause) on Python 3.11 with scipy 1.17.1, numpy 2.4.6, pandas 3.1.1
  and h5py 3.16.0, its wheel `mat_io-1.0.2-cp311-cp311-macosx_11_0_arm64.whl` installed against
  the SHA-256 `e9b20044b365b79e54396ffb8a9577a3a3972f09b6641dbb1c1230d9881262a5` <!-- pragma: allowlist secret -->
  and run with network access denied by the macOS sandbox. Its check
  (`scripts/bio/fly_k_reader_check.py`, `reports/bio/fly_k_measurement/reader_check.json`) read
  session 20160330b's behaviour file,
  SHA-256 `f7fa2b7a5bcd1deab9ea466aa4eb7a40b1034057d498b53dbbacc08373a1c5e8`, <!-- pragma: allowlist secret -->
  and matched all nine of its channels to the compact file's `behavior_original` sample for sample
  over the 40 trials, 261,586 samples a channel and none differing, with the network blocked.
- The sign check reads 20160330b's compact file's `behavior_original`, the same channels at 1 kHz,
  since the behaviour file named above is a MATLAB class object that scipy could not open. Its
  record (`scripts/bio/fly_k_sign_check.py`, `reports/bio/fly_k_measurement/sign_check.json`):
  closed loop at an x gain of -25 on every trial, and the wing-beat difference against the bar's
  velocity -0.13 over 23,111 samples of 30 trials, negative at lags of 0 to 100 ms and in all 26
  trials with movement, the code's sign.
