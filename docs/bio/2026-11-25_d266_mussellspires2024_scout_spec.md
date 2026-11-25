# D-266 spec: the Mussells Pires 2024 scout's one question

Approved by Aarushi at her second reading on 25 November 2026 (D-266). Her rulings of the same
day on the draft before the inventory are written in: the reading of the 40 GB stop, the 4a
replication, the amplitude floor, the two populations of 4d and the bout rule's match. So are those
of her first reading: every choice of the draft stands, with four additions to 4c, the pre-light
goal and the return count, the frames under the light marked unreadable with the first clean
frame confirmed, the controls read the same way, and the frame of each phase, and one correction,
that a landing here is the position after a 30 s light ends. At the second reading she made the
pooled uniformity test in the column frame the reading of the landscape, with the bar-aligned test
beside it as a secondary, and accepted the amendment to the 4a ruling as recorded. The scout of Mussells Pires, Zhang, Parache, Abbott and Maimon 2024 (Zenodo 10145317,
CC BY 4.0) asks one question: can the goal bump's position be read per frame well enough to measure its drift
and its landing after a push. Steps 1 to 3, the licence, the download with the code record and the
inventory, are in `docs/bio/scouting_mussellspires2024.md`. This is step 4, on neural positions
only. No neural position is set against behaviour on any trial or bout, no landscape is fitted,
and no store is fitted. Behaviour enters in two places only, as the authors' rule for which
stretches are stable and as the heading's own drift curve reported beside the bump's. Nothing is
committed or sent.

## The data

Two folders of the deposit, every recording the code's `load_data` lists:

- `EPG_FC2_imaging`, no light: the FC2 line, 15 flies in 27 recordings, and 60D05, the EPG line,
  9 flies in 16 recordings, each recording 7,600 frames over 1,535.5 s at 5.03 Hz, a frame every
  0.1987 s, with 5 bar jumps of each sign. These give 4a, 4b, the uniformity test of 4c and 4d.
  270 jumps in the FC2 flies and 160 in the EPG flies.
- `FC2_stimulation`: CsChrimson, 16 flies in 30 recordings, and the control without CsChrimson,
  10 flies in 17, each recording 3,200 frames over 962.7 s at 3.36 Hz, a frame every 0.2974 s,
  with 10 lights of 30 s, 5 at each site, alternating and 60 s apart. 300 lights in the CsChrimson
  flies and 170 in the control flies. These give 4a's second row and the landings of 4c.

The EPG and the FC2 bumps are in different flies, so every FC2 against EPG comparison is between
two populations of flies, never within a jump. The fly is the unit throughout. A fly's recordings
are pooled, and every interval is the 2.5th and 97.5th percentiles over 1,000 resamples of flies
with a fixed seed.

## The phase and amplitude per frame

The code's own rules (`read_data.py`), applied to the deposited raw fluorescence:

- FC2: channel 1, the GCaMP channel, the 16 fan-shaped body column ROIs. Each ROI's F becomes
  dF/F0 over its recording, F0 the mean of its lowest 5% of frames. The population vector is the
  code's `get_pva`: each frame's 16 values less their minimum, divided by their sum, weight unit
  vectors at the column centres, 11.25° plus 22.5° steps. The phase is the vector's angle in
  degrees and the amplitude its length, from 0 to 1.
- EPG: channel 1, bridge glomeruli 2 to 17 (1 and 18 are empty in the EPG recordings), dF/F0 the
  same way, mapped to the 16 ellipsoid body wedges by the code's interleave (`get_eb_proj`), and
  read by the same population vector. This is the code's `pb_c1_pva_phase`. The authors' own EPG
  phase in Fig. 1 is the bridge's Fourier phase at a period of 8.5 glomeruli, computed beside for
  4d's comparison with their numbers.
- Time: the `t` column of each `_im.h5`, the behaviour clock's time at the frame.

The phases stay in column space, the ring's own coordinates, with no offset to the bar subtracted,
so that nothing in a position depends on the fly's behaviour.

### The amplitude floor

A frame whose bump is too low has no readable phase. Ruled by Aarushi: per recording, the floor is
the 95th percentile of the amplitude the same frames give when each frame's 16 values are put in
a random order of columns, one seeded permutation per frame, the amplitude a frame's own values
make with no ring order. Beside it, the authors' bar-jump threshold of 0.3 on the mean amplitude,
with the share of frames under each. Frames under the floor have no phase, and they are not
dropped silently: each recording's share of frames under the floor is reported as the share of it
that cannot be read, on all frames and on stable frames, and that share goes into the verdict's
first line.

## The stable stretches

The authors' menotaxis bouts (`analysis_plot.get_fixation_events_df`, with the parameters of the
`EPG_FC2` notebook). From each recording's 50 Hz behaviour, forward and side velocity are the
gradients of the unwrapped `forw` and `side` channels times the sampling rate, converted to mm at
7.9375 mm of ball diameter, and the path is integrated with the bar position `xstim` as heading by
the code's loop in `Walk`. The path is simplified by Ramer, Douglas and Peucker at an epsilon of
25 mm, and a bout is every simplified segment longer than 200 mm. A frame is stable when its time
lies strictly inside a bout. The behaviour runs past the imaging by up to 943 s, so bouts are cut
to the imaging span and a bout without a frame is dropped, as the authors' classing on imaging
frames does. The simplification is written here, since the authors' package is not installed.
Ruled by Aarushi: the rule is used only after it matches the authors' own bout goals
per fly in `ED_Fig_2f_epg_fc2`, the count of bouts per fly and their goals, and the match is
reported in the note. This check is behaviour against behaviour and reads no neural signal. It
has been run in step 3: all 17 flies with bouts match the authors' count, 169 bouts of 169, and
every goal lies within 1.0° of theirs (`docs/bio/scouting_mussellspires2024.md`). The stretches
it gives: 54 in 10 of the 15 unlit FC2 flies, 115 in 7 of the 9 EPG flies, 72 in 14 of the 16
CsChrimson flies and 15 in 8 of the 10 control flies.

Within a stretch, a run is a sequence of consecutive frames at or above the amplitude floor.
Pairs of frames for any lag are taken within one run.

A fly with no stable stretch has no R of its own, FC2 flies 3, 4, 7, 8 and 9 and EPG flies 1 and 9.
Wherever a later step needs a fly's R, such a fly takes the median R of its own population's
flies, and the count of flies that took it is reported with the number.

In the stimulation set the same rule gives the stretches, and the frames under a light and in the
first 30 s after it are left out of every read noise.

## 4a. Reading the goal

Per recording and per fly, on stable frames above the floor:

- the frame-to-frame jitter, the circular standard deviation of the one-frame phase change,
- the multi-lag line of D-110 and D-125 on the circle: for lags of 1 to 8 frames, the variance of
  the phase change wrapped to plus or minus 180°, pooled over pairs within runs, and a line through
  variance against lag, lags of 1.6 s at 5.03 Hz and 2.4 s at 3.36 Hz against the mouse's 0.4 s.
  R, the reading error, is half the intercept, in square degrees, and sigma is the square root of
  the slope over the frame period, in degrees per square root of a second.
  A fly whose slope is not positive has no sigma and is counted apart (D-123).
- the amplitude's distribution, its quartiles on all frames and on stable frames, and the share of
  frames under the floor.

Read separately for FC2 without light, EPG without light, and FC2 in the stimulation set, there
from the control flies and from the CsChrimson flies' frames outside the lights.

The table puts each beside the mouse's read on the plan axis (`reports/bio/nuisance_table.md`):
Chen 2021, 135 sessions, a median 127 units recording, 50 ms bins, R 0.542 and sigma 0.893, and
Inagaki 2019, 21 sessions, 48 units, R 1.83 and sigma 1.66, in positions whose trained ends sit at
plus and minus 1. Columns: the frame or bin, the units or ROIs, R, the square root of R, the square
root of R as a share of the largest separation two held states can have (2 on the mouse's axis,
180° on the ring), sigma, and the amplitude floor with its share of frames.

The authors computed a goal direction per bout from behaviour only, the circular mean of the bar
position over the bout's walking frames, and no goal from the neurons. Ruled by Aarushi: the
comparison the brief asks for is the authors' per-fly circular correlation of phase with bar
position (`ED_Fig_1a`), recomputed by their rule (walking above 1 mm/s, bar within 135° of the
front) from these phases, in its own small table with their deposited value per fly beside it.
It is labelled a replication of the authors' reading and an instrument check, not a test, and it
is used for nothing else. The rule against a joint test is about tests of the model against
behaviour, and a check that this read of the bump matches theirs is not one.

## 4b. Drift

The variance of the FC2 phase change against lag on stable stretches, the multi-lag reading
carried out to 60 s. The phase is unwrapped along each run, and for each lag on a fixed grid from
1 frame to 60 s, roughly evenly spaced in the logarithm of the lag, the variance of the change
over pairs within runs, per fly, with the median over flies and its interval. Each lag reports
the pairs and flies behind it, and a lag with fewer than 5 flies is shown but not read, since only
the longest runs reach the long lags.

The lag at which the variance stops growing: the shortest lag L on the grid at which the interval
over resampled flies of the variance at 60 s less the variance at L holds zero. If no lag up to
60 s does, the variance is still growing at 60 s, and the note says so.

Beside it, the behavioural twin as D-247 set the mouse's: the heading from the bar position,
`xstim`, taken at each frame as the circular mean of the 50 Hz samples within half a frame period
of the frame's time, on the same stable runs and the same lags, read by the same rule. Over lags
longer than the fly's steering corrections, its growth is the behavioural goal's own drift. The
same pair of curves for the EPG flies, the EPG phase beside their heading. Phase and heading are
never subtracted from each other.

## 4c. Landings after the direct push

The pushes here are lights of 30 s, not pulses. Where the mouse's wording says the landing after
the pulse, here the landing is the position after the light ends, at its first clean frame, and
the whole 30 s under the light is the push itself and is not read.

### The frames under the light

A light is a run of frames labelled `A` or `B` in `stim_pos`. Its 30 s of frames are marked
unreadable, as Daie's frames under the pulse were (D-265), and each stimulation recording reports
the share of its frames this removes, 10 lights of about 100 frames in 3,200, about a third. Its
written site is the circular mean, over its frames, of the light's own population vector, the
code's `photostim_phase`, the PVA of the 16 columns' shares inside the light. Its first clean
frame is the first frame after it labelled `inter-trial`, on which, as on every inter-trial frame
of the deposit, every column's share is zero.

The first clean frame is confirmed by its amplitude. It counts as confirmed when its amplitude
lies inside the central 95% of the amplitudes of the frames above the floor in the 20 s before the
light's onset. The share confirmed is reported per line and site, with the first clean frame's
amplitude over the pre-light mean beside it as a distribution. Every light keeps its first clean
frame as its landing, and the landings of confirmed lights alone are reported beside the full set.
In the CsChrimson flies a raised amplitude may be the pushed bump's own activity, and in the
control flies it can only be the light's, so the two lines are read side by side.

### The frame of each phase

Every phase of 4c is in the fly's own neural frame, the 16 column ROIs' column space, unless it is
named otherwise. The site is read from the same columns' shares as the phase, so a landing against
its site needs no alignment. The per-fly uniformity test runs in the fly's own neural frame. Only
the test pooled over flies is aligned (below).

### Per light

On the CsChrimson flies and, the same way, on the control flies:

- the pre-light phase, the circular mean over the frames above the floor in the 20 s before the
  light's onset, the fly's goal before the push. For every light after the first, these 20 s are
  the last 20 s of the gap after the light before it.
- the landing, the FC2 phase at the first clean frame, reported against the site, the landing less
  the site wrapped, and against the pre-light phase, the landing less the pre-light phase wrapped,
- the settled phase, the circular mean over the last 20 s of the gap after the light, against the
  site and against the pre-light phase,
- the frames to settle, from the first clean frame until the five-frame centred circular mean of
  the phase first comes within 1.96 times the square root of the fly's R of the settled phase,
- D-260's share on the circle for lights whose pre-light phase lies at least 45° from the site:
  the landing's signed distance from the pre-light phase over the site's, so that 0 is the fly's
  own goal before the light and 1 the written site, with the counts in D-210's band of 0.25 to
  0.75 by point and by interval.

### The return count

The direct push's reading of the landscape's shape, reported beside the uniformity test. For each
light whose pre-light phase lies at least 45° from the site, the lights nearer being counted apart
since the two places cannot be told apart, one of three classes over the 60 s gap after it:

- returns: the five-frame centred circular mean of the phase comes within 1.96 times the square
  root of the fly's R of the pre-light phase at some frame of the gap,
- holds: it does not return, and the settled phase lies within the same bound of the site,
- neither: the rest, with each one's settled share reported.

A flat ring holds the new place, and a valley at the old goal pulls the phase back. The counts per
line, site and fly, with the share of returns and the share of holds over the classed lights
pooled per fly as D-260 pools, and intervals over resampled flies.

### The controls

The 17 control recordings get every reading above, the landing against the site and the pre-light
phase, the settle, the share and the return count. Without CsChrimson the light should move
nothing, so a control landing away from the pre-light phase is the light's artefact. The
CsChrimson readings are read against the controls': per site, the median landing against the site
and against the pre-light phase in each line, their difference with an interval over flies
resampled within each line, and the two lines' return and hold shares side by side.

Each CsChrimson fly's R is its own, from its stable frames outside the lights and the 30 s after
them, and the control flies' median when it has fewer than 100 such frames.

### The distribution of goals and the uniformity test

The distribution of FC2 phases over the stable stretches, per fly and pooled over flies. The test
is read on the unlit FC2 flies, 54 stretches in 10 flies, whose goals no light has written. The
stimulation set's stretches outside the lights and the 30 s after them are reported beside in the
same form, the control flies' and the CsChrimson flies' apart, the CsChrimson flies' goals being
written at A and B by the lights.

The statistic, fixed here: Watson's U² on the stable frames' phases. Its null keeps each stretch
whole and places it anywhere on the ring, each stretch's phases rotated by its own uniform random
angle, 10,000 draws with a fixed seed, and p is the share of the null at or above the observed U².
U² does not change when every phase turns together, so a fly with one stretch gives its null
exactly its observed value and no test, and it is reported as untestable. A flat ring puts the
stretches anywhere, so U² sits inside its null, and preferred places shared across stretches
raise it. The test's power is set by the number of stretches, reported with it. U² weighs the low
harmonics, so places as close as one column apart are beyond it, and the note says so.

Per fly, the test runs in the fly's own neural frame. Pooled over flies there are two tests, each
named by its frame and reported in this order.

The reading of the landscape, by Aarushi's ruling at the second reading: the pooled test in the
column frame, unaligned. In the stimulation set the light sites fall on the same columns in every
fly, site A at a circular mean of 96° with a circular standard deviation of 7° over the 16
CsChrimson flies and 90° and 11° over the 10 control flies, site B at -91° and 13°, and -106° and
10°, read from the lights' own shares and no neural signal, and the code numbers the column masks
the same way in every fly. So the column frame is shared across flies to about half a column, and
shared peaks there are places on the ring shared across flies.

The secondary, beside it: the pooled test in the bar's frame. Each fly's phases are aligned first
by the phase-to-bar offset of the 4a check, by the authors' rule (`analysis_plot.subtract_offset`:
the circular mean of phase less bar position over frames walking above 1 mm/s with the bar within
135° of the front), computed per recording as the code computes it, with a fly's recordings'
offsets reported beside. It answers a different question, whether goals cluster relative to the
cue, which is about the input and not the store. This alignment is the one use of the 4a
replication's offset, the amendment to the 4a ruling that Aarushi accepted at the second reading.

### Peaks per fly

Local maxima of the fly's stable-frame phase density, in its own neural frame, smoothed with a
von Mises kernel of 22.5° circular standard deviation, one column, that stand at least twice the
uniform density, each with the stretches under it.

## 4d. The input push

A bar jump is a run of `stimid` strictly between 9 and 11, plus 90°, or strictly between 5 and 8,
minus 90°, the code's map, starting at the run's first 50 Hz sample. Per jump, in the FC2 flies
and the EPG flies apart, the phase before, the circular mean over frames above the floor from 1 s
before the onset to the onset, and the phase after, over 1 to 2 s after the onset, the code's two
windows, and the movement, after less before, wrapped. A jump without a frame above the floor in
either window is unreadable and counted apart.

The phase moves when the movement exceeds 1.96 times the square root of R over the frames before
plus R over the frames after, the 95% bound of a difference of two window means under the fly's
reading error alone, R read on stable stretches and applied to every jump, inside a bout or not. The count with one square root of R as the bound, the brief's words read
literally, beside it.

The FC2 and EPG bumps were imaged in different flies, so 4d compares two populations of flies,
never two phases on one jump, and every number of 4d names its population and its flies. Per jump
size, plus and minus 90°: the share of readable jumps on which the FC2 phase moves in the FC2
flies against the share on which the EPG phase moves in the EPG flies, each pooled per fly as
moved over readable and summed over flies as D-260 pools, with intervals over resampled flies of
its own population. Beside them, the movements' median per fly flipped to one sign, and the
authors' per-fly means in `Fig_1o` and `ED_Fig_3e`.

The authors' classification as counts beside, never joined per jump: per line and jump size, the
jumps that pass each of the code's criteria, the bar within 135° of the front during the jump, the
jump inside a menotaxis bout, the mean amplitude over the jump above 0.3, and the fly back within
45° of its goal 5 to 10 s after, its corrected and uncorrected classes, and all four.

## Compute, figures and records

The two folders hold 443 MB. Reading every recording, rebuilding its path and simplifying it took
about 1 s for all 90 in step 3. The population vectors and their permuted floors are a few
seconds, the resampling under a minute, and the U² null, 10,000 draws over at most about 38,000
stable frames pooled, about a minute. Under 10 minutes in all, so no separate estimate is sent.
The records go to `reports/bio/mussellspires2024_scout/`, uncommitted. Four figures, sent for Aarushi's look before
any image is committed (D-37): the read noise beside the mouse's with the amplitude distributions,
the drift curves with the heading's beside, the landings per location and per fly against the site
and the pre-light phase with the controls beside and the return counts, and the bar-jump shares
for FC2 and EPG per jump size.

## The verdict, written after the run

Four lines at the end of the scouting note, each yes, no or not yet, as the brief sets them: the
goal can be read per frame, with the read noise, the amplitude floor and the share of each
recording under the floor as the reason, the landscape's shape is testable on these data, with
the number of stable stretches and the uniformity reading as the reason, both push channels are present and readable, with the counts of
lights and bar jumps as the reason, and, if the first is yes, what a lock would look like: the unit
held out, recordings or flies, the held-out list, and which of 4b to 4d would be set on the fit
half before a rule is written. Then one paragraph, a proposal and not a design, on the ring
instrument. The D-266 row is written when the run has finished and the verdict lines are filled.
