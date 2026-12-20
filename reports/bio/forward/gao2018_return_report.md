# Can the push's return be read in Gao 2018, 15 December 2026

Asked by D-441 item 5, before any ruling on the lit trials. The answer is no, and D-442 rules that
Gao 2018 gives no k and stays in the census as a push record. Nothing was fitted on a recording.
From the files only trial ids, light codes, trial times, unit counts and the mouse's name were
opened. No spike time, no lit trial's activity and neither outcome column was opened. The code is
`scripts/bio/gao2018_return_twins.py`. The paper was read as PMC6212318 through PubMed,
https://doi.org/10.1038/s41586-018-0633-x.

## The onset

Setting it at the delay's start is sound by design. The Methods say that the light started at the
beginning of a task epoch and lasted 0.455 s, ten pulses at 20 Hz. The files hold no onset to check
it against. With a delay of 1.3 s this leaves about 0.8 s after the light in which to see a return.

## The trials

The pushes are the two nuclei activated in the delay. The fit half, with delays up to 1.35 s:

| push | fit-half trials | with delay up to 1.35 s | sessions | mice | trials a session, median and range |
|---|---|---|---|---|---|
| fastigial nucleus | 281 | 261 | 21 | 6 | 13, 1 to 21 |
| dentate nucleus | 280 | 277 | 13 | 3 | 22, 12 to 28 |

The trials with the nuclei inhibited are a removal of an input and not a push, and are not counted.

## The power split

It cannot be given. The paper names average powers of 0.5, 1 and 1.5 mW for activation. The files
give no power for a trial or a session. The trials would have to be read as a mixture of push sizes.

## Three things that stand in the way

1. The side. A displacement along the coordinate needs each trial's instructed side, for the axis on
   undisturbed trials and for the sign on lit ones. The files hold the side only inside the
   `response` column, which is locked because it names the outcome in the same word.
2. The paper's own averages. After fastigial activation the trajectories collapsed, and activity
   stayed altered for more than 1 s after the light, longer than the 0.8 s left. Dentate activation
   hardly moved the trajectories along the coding direction. So one push shows no return in the
   window, and the other gives little displacement to return from.
3. The count. The twins below have the same trials and are kind to the reading. The sides, s and
   the starting spread are known, and every push has the same size. They still fail the 80% bar at
   every setting.

Percent of 1,000 twins that give k within a factor of 1.5, with the push's size fitted, then with it
known. The push is a share of the way from the option to the midpoint.

| nucleus | push | pull 0.5 | pull 1 | pull 2 | pull 4 |
|---|---|---|---|---|---|
| fastigial | 0.25 | 11, 10 | 10, 12 | 10, 12 | 14, 21 |
| fastigial | 0.5 | 18, 18 | 13, 16 | 16, 17 | 15, 19 |
| fastigial | 1 | 16, 17 | 18, 12 | 42, 50 | 16, 18 |
| dentate | 0.25 | 12, 12 | 11, 9 | 14, 14 | 17, 23 |
| dentate | 0.5 | 21, 16 | 16, 17 | 18, 19 | 21, 24 |
| dentate | 1 | 18, 16 | 21, 12 | 44, 51 | 16, 20 |

A push to the midpoint fails for a reason of its own. A trial left at the midpoint goes to either
option equally often, so the average stays there whether the pull is strong or absent.

The twins take their s and starting spread from Chen 2021, the same kind of task, and their read-out
noise from Chen's sessions by their count of units. Most of Gao's sessions hold fewer units than
Chen's, so that noise is carried below the range it was measured on.

The counts and settings are in `gao2018_return.json`.
