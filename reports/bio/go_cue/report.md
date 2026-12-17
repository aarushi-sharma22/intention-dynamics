# Is the lick tied more strongly to the state after the go cue: stopped at gate 3

DANDI 000363, the read half, under the rules in `docs/bio/2026-12-17_map_go_cue_rules.md` (D-454).
The gates ran on 17 December 2026. The third failed, and D-455 closed the test there. No spike after
the go cue was read.

## The gates

| gate | asked for | found | passed |
|---|---|---|---|
| 1, what the tracking columns are | settled on one session | x and y in pixels, and the tracker's likelihood | yes |
| 2, the tongue seen within 1.5 s of the cue | at least 95% of the open trials | 99.97% of 11,286 | yes |
| 3, mice that remain after trials with movement are dropped | at least 15 | 6 | no |
| 4, the simulation at the remaining counts | | not run | |
| 5, the slope just before the cue | | not run | |

## The trial count

| step | trials |
|---|---|
| open trials of the test | 12,419 in 80 sessions of 25 mice |
| with video frames that can be trusted | 11,286 |
| of these, the tongue is out by 120 ms after the cue | 7,235 |
| of these, the jaw leaves its resting place by 120 ms after the cue | 10,371 |
| kept, neither moves | 909, or 7% of the open trials |
| kept, in sessions with enough trials to be read | 446 in 10 sessions of 6 mice |

A session can be read with at least 3 training trials on each side and 10 trials for the result, as
in the simulation behind the rules. The simulation needs somewhat more than a quarter of the trials,
so 7% is far too few.

## Why so few trials are still

1. These mice are fast. The tongue is first seen at a median of 98 ms after the cue, and its onsets
   rise steeply from 40 ms. Mice of this kind in other datasets first touch the port at 230 to 280
   ms.
2. The jaw moves during the wait. It is off its resting place before the cue in 61% of trials. The
   paper reports such "anticipatory rhythmic jaw movements during the delay epoch".
3. The movements are larger than the tracker's noise. The jaw's largest distance from rest has a
   median of 4.7 pixels before the cue and 11.0 after it. The jitter is 0.47 pixels, and a pixel is
   71 micrometres.

## The video's own faults

1,133 trials have frames whose times cannot be trusted, nearly all in six sessions. In four sessions
the camera ran at half the rate while the stored times assume the full rate. In one the frames do
not fit their trials' lengths, and in one only 7 trials have frames. They do not decide the gate. If
every session with such a trial had remained, 14 mice would be left.

This check on the frame times was added before any tracked position was read, and it stands as part
of the rules under D-455. The rules name the six sessions.

## What other rules would keep

These counts come from the video alone and are described, not used.

| rule | trials kept | mice that remain |
|---|---|---|
| jaw limit at 5 times the jitter, as approved | 8% | 8 |
| jaw limit at 10 times the jitter | 13% | 11 |
| jaw limit at 20 times the jitter | 26% | 19 |
| tongue alone, jaw ignored | 33% | 22 |
| as approved, but still only to 70 ms after the cue | 20% | 18 |

The kept jaw points end at 116 ms, so the first row holds slightly more trials than the gate's
count.

Three of these rules would leave 15 mice. None of them is a sound repair, and none is adopted
(D-455).

1. A limit of 20 times the jitter lets the jaw move 9 pixels, about 0.7 mm. The largest jaw movement
   after the cue has a median of 11 pixels, so such a limit hardly leaves movement out.
2. Ignoring the jaw lets in trials whose jaw is already moving to the cue.
3. Stopping at 70 ms leaves a window of about 50 ms, in which the cue has little time to reach ALM,
   and it keeps fewer trials than the simulation needs.

## What this means

In these mice there is almost no time after the go cue in which the mouth is still. The comparison
that D-452 asked for cannot be made in this dataset with movement left out. Statement 5 is neither
supported nor contradicted by this, and the weak link between the end position and the lick stays
unexplained.

D-455 records a proposal from these counts, that part of the lick is set as posture during the
delay. It is not tested. The jaw's movements were counted here to either side, and where the jaw
rests has not been compared with the lick.

## Files

`columns.json` holds gate 1, `video.json` the transfer, `drop.json` gates 2 and 3 with every
session's counts, and `describe.json` the times, the distances and the other rules. The video was
streamed, 1.9 GB in 7 minutes, with no file saved and 0.015 GB kept.
