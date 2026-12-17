# Chen 2021: a joint fit of k, s and an offset for each trial, for reading before it runs

Status: draft of 17 December 2026 under D-446, for Aarushi to read. Nothing in it has run, on data
or on simulated data. It would be the third declared check on the same two misses, after D-444
item 3 and D-445 item 2.

## The question

The two-well model fitted to Chen 2021 misses two things in the mice. On error trials its activity
ends too near the side that was chosen, with an own-choice share of 0.82 against 0.58 to 0.64
measured. The model also makes too many errors, 70% correct against 82.0% and 80.5%.

Trials in the mice also stay different from each other for longer than the model allows. The
covariance between a trial's deviation in the first fifth of the wait and in the last is 0.242
(0.207 to 0.282), and simulated data from the fitted model give 0.124 (0.118 to 0.131). A fixed
offset for each trial would do this. D-445's check subtracted the whole covariance, which takes out
part of the model's own spread too, and k could not be read after it.

This check fits k, s and the offset's variance together, so that the model's own covariance is
counted. It asks whether an offset is there, and what k, s and the two misses are beside it.

## The model

1. The recorded coordinate is the state, plus an offset, plus the reading noise. The state follows
   the two-well form as before. The offset is one number for each trial, the same through the wait,
   with a mean of zero and a variance O. It does not depend on the state.
2. The offset is in the recording and not in the choice. The side that the trial ends on is the
   state's, so an offset does not move the action.
3. With it, the spread in every bin is the state's spread plus O, and the covariance between the
   first and last fifths is the state's covariance plus O. The spread in the first bin is the
   state's starting variance plus O. The starting variance is therefore not a separate quantity.

## The fit

1. The trials are those of D-442: the read half, no silenced trial, and the trials that train the
   coordinate left out. The sessions, weights and reading noise are the same.
2. Two measurements enter: the spread in each bin, and the covariance between the first and the last
   fifth, taken as in D-445.
3. For each k and s, O is the value that makes the model's covariance equal the measured one. k and
   s are then the pair whose curve is nearest to the measured spread, with D-442's weights and
   search range. No weight between the curve and the covariance has to be chosen.
4. O may come out below zero. This keeps data without an offset from being pushed to one side. A
   value below zero is reported as it is and means that no offset was found.
5. Intervals are 95% over mice, 1,000 resamples.

Where k is near zero the check cannot work. With no pull, a trial's starting point lasts through the
wait just as an offset does, and the two are the same thing. They come apart only when the pull
makes the starting point fade.

## What must hold before the read half is read this way

All of this is on simulated data with Chen 2021's sessions, trial counts and reading noise.

| test | planted | condition |
|---|---|---|
| recovery | k 3.38, s 1.12, first-bin spread 0.306, with O of 0, 0.1 and 0.2, 100 each | at each O, at least 80 of 100 give k and s within a factor of 1.5 and O within 0.05 |
| line for k | no pull, s at 0.5, 1 and 2 times 0.893, O of 0 and 0.2, 1,000 each | the highest 95th percentile of the fitted k is the new line |
| line for O | k 3.38, s 1.12, no offset, 1,000 | the 95th percentile of the fitted O is the line |

If recovery fails at any of the three offsets, the check ends there. The read half is not read this
way and the misses stand.

## What is read from the data

1. k is read if it is above its new line and if at least 80 of 100 simulated datasets at the fitted
   k, s and O give all three back.
2. An offset is called present if k is read, O is above its line and its interval is above zero.
3. The own-choice share and the correct rate at the new values are given beside the old ones and the
   mice's. Nothing is fitted to behaviour. A miss is closed by D-445's rule: the model's interval
   reaches the measured interval of all four tasks for the own-choice share, and both 82.0% and
   80.5% for the correct rate.

| result | what is recorded |
|---|---|
| k read, offset present, both misses close | the two-well form needs an offset for each trial, and its variance is a fifth fitted quantity (D-445) |
| k read, offset present, a miss stays | the offset is reported, and the miss stands as the form's limit |
| k read, no offset | the misses stand, and D-442's k and s stay as they are |
| k not read | the misses stand, and no offset is claimed |

## What Claude expects

The check can probably say whether an offset is there. It will probably not close the own-choice
miss. The offset does not enter the choice, so it can change behaviour only through a smaller
starting spread and other values of k and s. D-445's split already pushed both in that direction and
gave a correct rate of 80% and an own-choice share of 0.83.

This is also the third look at the same misses. If one closes here, that counts for less than if it
had closed on the first look.

## What is Aarushi's to settle

1. Whether the offset belongs in the recording, as written here, or in the state. An offset in the
   state would move the two stable points for that trial, and it could change the choice and the
   end position on errors. It is a different model with its own twins. Claude proposes the recording
   first, since it adds the least.
2. The numbers that are Claude's: the 0.05 for O, the three planted offsets and the levels of the
   lines.
3. Whether this is the last declared check on the two misses, whatever it gives. Claude proposes
   that it is.

## Time

About 15 to 25 minutes for some 7,300 simulated datasets and the read half, from the 14.5 minutes
that 6,000 took for the lines of D-441. It would be timed on a few before it starts.
