# The goal test, version 2, on read data: the phase 4 report

Written 11 December 2026 under D-387 and D-388. Every number here is exploratory and comes from
data already read. The test stops here until her next ruling.

Marked 12 December 2026 under D-391 item 6: the own-choice share is closed as a sorting tool, since
a planted copy is called at most 40% of the time after the fixes of D-389 item 9. There is no
registered own-choice test, the shares stay as described exploratory results, and no animal state
is labelled copy or goal in use. The sentences below that gave a state a kind now say only where
its two numbers sit against the lines. The kinds of planted twins are kept, since a twin is not an
animal state.

## 1. What was asked

The claim sorts each recorded state of a brain into one of three kinds by two numbers.

The own-choice share asks which way the state sides when the animal's input and its later
behaviour disagree. On those trials the state is read at the end of the wait and placed on a line
from the value it takes when it matches the input (0) to the value it takes when it matches the
behaviour (1). The line is fitted on separate trials where input and behaviour agree.

The drive share asks how much of the behaviour needs the state. It is the loss of goal-matching
actions when the state is removed, as a share of how far the animal stood above chance.

An input follower fades before the wait ends or has a low own-choice share. A copy has a high
own-choice share and a low drive share. A goal in use is high on both. A share is high when the
lower end of its 95% interval over animals is above 0.5 (own choice) or 0.1 (drive), low when the
upper end is below, and undecided otherwise. A drive share under a removal the system can repair
is a lower bound and can call a state high but never low.

The claim has three parts. One, every system has at least one goal in use. Two, that state is the
one the task names as the goal. Three, copies appear only where another store can stand in.

D-387 set four phases. Phase 1 listed the data. Phase 2 was a threat audit by three fresh
reviewers. Phase 3 ran the recipe on read data with its controls and planted twins. Phase 4 made
one round of fixes, ran everything once more and wrote this report. D-388 set the scope. Both
numbers for ALM in DANDI 000363 and Inagaki 2019, and for the fly's FC2 cells. The own-choice share
alone for Finkelstein 2021's three states (left ALM, right ALM, left vS1), Chen 2021's two ALM
hemispheres and the fly's EPG cells. In the fly, the moments after a bar jump are kept apart from
the undisturbed moments off the goal, since the jumps repeat the follow share of D-381 and only the
undisturbed moments are new.

## 2. What was read, and what stayed closed

Mouse, own-choice share. Undisturbed trials only, with no light and no distractor, and only the
trials whose outcomes every lock leaves open. In Inagaki and Chen that is every undisturbed trial.
In 000363 it is the fit half's undisturbed trials. In Finkelstein it is the plain trials, which
neither half of its lock lists. Sessions are read through the loader that locks every listed
trial, so a closed trial's outcome reads "locked" and drops out before any share is computed.

Mouse, drive share. Only silenced outcomes already read: 000363's late-light score half of 46
sessions, read once by D-264, and Inagaki's 503 score-half trials, read by D-131 and a second time
under D-385. Those 503 trials are marked as read for outcome (D-388 item 2). The D-388 summary of
the drive share decoded nothing and recomputed from the kept counts.

Fly. The read recordings of Mussells Pires 2024, 9 EPG flies and 15 FC2 flies, in undisturbed
closed-loop stretches that start 12 s after any bar jump or light and end at the next one.

Closed and not opened: the unseen-trials reserve, the 11 unread flies, Guo's 17 mice,
Finkelstein's score half, Li 2016's outcomes under the lock, Chen 2021's silenced outcomes and
000363's areas outside ALM.

Two disclosures.

Li 2016 was read against D-388. The first run of phase 3 took every dataset in the code by
default, and Li was still on that list. It read the undisturbed trials of 74 Li sessions. One line
was printed to a scratch log and seen: left ALM, 58 sessions of 19 mice, 1,577 incorrect trials,
own-choice share 0.688. No silenced Li trial was read and no Li drive number exists. The Li rows
were removed from the record, Li was taken out of the code, and the read is entered in the exposure
table. Li's status after this read waits on her ruling.

The fly's second run was seen early. A smoke run of the fixed fly code, made to check it ran, used
the same code and data as the official second run and printed the same numbers before it. No fly
code changed after the smoke run.

## 3. Phase 2, the threat audit

Three reviewers who had not seen the numbers read the draft and the code, one each on behaviour
and task, instrument and data, and statistics. They opened no data file. They wrote 67 threats.
Each was entered in the draft's threat table with what was done about it. 25 were fixed and 4
were checked by a run. 14 are stated in the report because nothing in the recipe can remove them.
11 are partly answered and 11 are open. Two more were met or checked at the real counts.

The threats that mattered most for what follows:

| row | threat | what was done |
|---|---|---|
| B22, S13 | a state that is merely silent on error trials, or a shift in mean rate on errors, reads near 0.5 or above, not 0 | the mean firing rate of the same units is run through the whole recipe as a comparison state |
| S8 | a state whose separation is weak can pass the separation test by chance in a few sessions | the state is called fading unless its median separation over all read sessions is at least 0.5 |
| S9, I14 | the percentile interval over mice under-covers with few mice | a t interval over mice, checked in twins |
| S7 | the random axis's refusal rate depends on unit counts, not on the test | the random axis is drawn orthogonal to the state's axis and judged on giving no high call |
| B9, S17 | the fly's goal is the mean heading of a whole stretch, so a goal change inside a stretch reads as an excursion | each excursion takes its goal from the 10 s before it and is read only if the bar returns |
| I16, S18 | a state that merely lags the bar reads as siding with the goal | the first 1 s of each excursion is skipped in a held read, and states built from the bar alone are run through the same recipe |
| B17 | Inagaki's early silencing is weak and the system can repair it | Inagaki's drive share is a lower bound |
| I12 | Inagaki's drive and own-choice shares sit on different epochs | the pair is marked mismatched |

## 4. Phase 3, the first run

The recipe ran as drafted. ALM came out high in Inagaki (0.693), in all four of Chen's task rows
(0.60 to 0.64) and in 000363's left ALM (0.634), undecided in 000363's right ALM (0.561) and in
Finkelstein. The fly's positive control failed: FC2 read 0.333 (0.160 to 0.485 over flies), low,
and EPG -0.076, low.

Four checks failed. The random axis was refused in only 74% to 92% of sessions, against a bar of
90%. A planted state with a true separation of 0.2, which should be called fading, was called high
in 29% to 50% of twins. The percentile interval over mice covered the planted share in 86% to 95%
of twins where 95% is owed. A planted true share of 0.5 was called high in 5.5% to 22% of twins.
And in the fly, a state built as the bar delayed by 0.3 s read 0.36, while a 30 s smoothing of the
bar read 0.71. A state with no goal in it at all reads as half siding with the goal.

## 5. Phase 4, the fixes

One round, at one time, recorded in the draft's "Phase 4 changes" section. Three rules moved after
their phase 3 numbers were seen, and are marked so: the median-separation rule for fading, the t
interval over mice and the random-axis rule.

Mouse. Li 2016 out. The authors' flag that the mouse was not performing drops a trial. A session
enters only when its kept trials are at least 60% correct and it has at least 5 incorrect trials.
A state needs 5 sessions of 5 mice. Inagaki's fixed and random delays, 000363's early-light and
late-light sessions and Chen's four tasks are separate rows. The share is the mean of the two
instructed sides. The calls at 0.6 and 0.4 are given beside the calls at 0.5. A state whose share
rises by more than 0.2 from the read 0.8 to 0.4 s before go to the read in the last 0.4 s is
marked late rising. Incorrect trials just after a light trial are reported apart.

Fly. Local goals and returns as above. The share is wrapped about half the distance from bar to
goal, so a state at the goal reads 1 for any size of excursion. A held read skips the first 1 s.
The share of frames where the bump can be read is reported on and off the goal. Six states built
from the bar alone run through the same recipe.

Twins. Each twin draws fresh trials around true values and re-fits the line, with a spread of 0.15
in the true share between mice. A planted true share of 0.5 at three separations in 3, 5 and 7
mice, and the kinds at pairs near the thresholds, were added.

Drive share. The three fixes of D-388 item 7, set out in `prereg/bio_mouse_drive.md` and summed up
in section 9 below.

## 6. The second run, the mouse

The share, its t interval over mice, and the call at 0.5. Sessions and mice count those with a
share. Errors are the incorrect trials read.

| dataset and task | state | sessions | mice | errors | share | interval over mice | call | call at 0.6 and 0.4 |
|---|---|---|---|---|---|---|---|---|
| Inagaki, fixed delay | ALM | 19 | 6 | 676 | 0.722 | 0.632 to 0.813 | high | high |
| Inagaki, random delay | ALM | 32 | 9 | 1,202 | 0.678 | 0.549 to 0.806 | high | undecided |
| Chen, standard | left ALM | 58 | 18 | 2,289 | 0.611 | 0.559 to 0.662 | high | undecided |
| Chen, standard | right ALM | 56 | 18 | 2,199 | 0.639 | 0.597 to 0.681 | high | undecided |
| Chen, reversed tactile (standard mapping) | left ALM | 20 | 6 | 691 | 0.653 | 0.511 to 0.795 | high | undecided |
| Chen, reversed tactile (standard mapping) | right ALM | 20 | 6 | 691 | 0.630 | 0.480 to 0.780 | undecided | undecided |
| Chen, fully reversed | left ALM | 40 | 10 | 1,923 | 0.651 | 0.560 to 0.743 | high | undecided |
| Chen, fully reversed | right ALM | 41 | 10 | 1,937 | 0.570 | 0.498 to 0.641 | undecided | undecided |
| Chen, reversed contingency | left ALM | 13 | 5 | 698 | 0.569 | 0.517 to 0.622 | high | undecided |
| Chen, reversed contingency | right ALM | 13 | 4 | | | | too thin, 4 mice | |
| 000363, early-light sessions | left ALM | 31 | 9 | 944 | 0.655 | 0.590 to 0.719 | high | undecided |
| 000363, early-light sessions | right ALM | 31 | 9 | 960 | 0.629 | 0.581 to 0.677 | high | undecided |
| 000363, late-light sessions | left ALM | 42 | 17 | 924 | 0.619 | 0.511 to 0.727 | high | undecided |
| 000363, late-light sessions | right ALM | 44 | 17 | 1,010 | 0.510 | 0.396 to 0.625 | undecided | undecided |
| Finkelstein | left ALM | 27 | 9 | 565 | 0.566 | 0.406 to 0.725 | undecided | undecided |
| Finkelstein | right ALM | 11 | 5 | 155 | 0.578 | 0.308 to 0.848 | undecided | undecided |
| Finkelstein | left vS1 | 11 | 5 | 172 | 0.326 | -0.107 to 0.759 | undecided, late rising | undecided |

The mouse's plan signal, ALM at the end of the delay, is the positive control. It is high in 10 of
the 15 ALM rows with a share, and in every task where ALM was recorded on both sides at least one
side is high, except Finkelstein's. No ALM row is low. But at the stricter thresholds of 0.6 and
0.4 only Inagaki's fixed delay is high. The ALM shares sit between 0.51 and 0.72, past the midpoint
toward the choice and well short of a state that carries the choice alone.

Each side reported apart (the share is their mean). In Finkelstein the two instructed sides differ
by 0.28 to 0.56, in Chen's reversed tactile task by 0.26 to 0.30, in its reversed contingency task
on the left by 0.25 and in its fully reversed task on the right by 0.19. Elsewhere they sit within
0.15 of each other.

## 7. The second run, the controls

The shuffled-label floor. In each session, correct trials read as if the lick had gone the other way
give a share whose interval spans about -0.03 to 0.03 in Chen and Inagaki, about -0.04 to 0.05 in
000363 and up to -0.13 to 0.14 in Finkelstein's vS1. Every real share sits far from this floor.

The random axis. Drawn through the same units at right angles to the state's line, it was refused
by the separation test in 79% to 100% of sessions and admitted in at most 4 sessions in any row,
short of the 5 a call needs. It gave no high call anywhere, which passes the rule as moved.

The mean rate. The mean firing rate of the same units, run through the same recipe, reads 0.40 to
0.68 where it passes the separation test, and is never low. In Chen's standard task on the left it
is high, 0.684 (0.565 to 0.804), above the state's own 0.611. This is the main limit of the mouse
result. The own-choice share cannot tell a choice held in the pattern across units from a shift
in overall rate that error trials carry, and a state's share is not shown to exceed what the mean
rate gives.

The earlier window. Read 0.8 to 0.4 s before go, ALM's shares sit close to its shares in the last
0.4 s, for example 0.692 against 0.722 in Inagaki's fixed delay and 0.558 against 0.611 in Chen's
standard task on the left. A planted movement signal confined to the last 0.4 s reads 1 late and
about 0 early in the twins. So ALM's share is not only a movement in the last moments. Finkelstein's
vS1 rises from 0.117 to 0.326 and is marked late rising.

After a light trial. In Chen's tasks the share on incorrect trials just after a light trial is
lower than on other incorrect trials in six of seven rows, by up to 0.07, and higher by 0.01 in the
seventh. Elsewhere the difference runs either way, up to 0.14.

## 8. The second run, the fly

Each excursion is a stretch of an undisturbed walk where the bar sits more than 45° from the goal,
with the goal taken from the fly's heading over the walking frames of the 10 s before. The share
places each state's bump phase between the phase that matches the bar (0) and the phase that
matches the goal (1).

| state | flies | excursions read | goal changes set aside | whole excursion | first half | held, after the first 1 s | call |
|---|---|---|---|---|---|---|---|
| EPG, the compass | 7 of 9 | 347 | 47 | -0.020 (-0.234 to 0.116) | 0.090 (-0.147 to 0.237) | -0.051 (-0.185 to 0.078), 6 flies | low |
| FC2, the goal cells | 8 of 15 | 411 | 43 | 0.468 (0.241 to 0.654) | 0.525 (0.320 to 0.704) | 0.607 (0.184 to 1.030), 6 flies | undecided |

The bump could be read in 96% to 98% of EPG frames on and off the goal, and in 75% off the goal
against 81% on it for FC2. The shuffled floor is within 0.04 of 0 in both. The random axis had too
few flies to read.

The same recipe on states built from the bar alone, in the same FC2 flies:

| built state | whole excursion | held |
|---|---|---|
| a follower of the bar | 0.001 | 0.007 |
| the bar 0.3 s late | 0.493 | 0.045 |
| the bar 1 s late | 0.698 | 0.329 |
| the bar smoothed over 2 s | 0.674 | 0.472 |
| the bar smoothed over 10 s | 0.960 | 0.962 |
| the bar smoothed over 30 s | 1.045 | 1.172 |

EPG's share sits near 0, on the input's side, as its role as the compass predicts. FC2 is the fly's
positive control and it is undecided. Its whole share, 0.468, equals that of the bar 0.3 s late,
0.493. Its held share, 0.607, is above any short lag, but sits with a memory of the heading over 2 s
or more, and a 10 s memory reads near 1 because the goal itself is defined as the heading over the
10 s before. On undisturbed moments the recipe cannot separate a goal from a slow memory of where
the fly was heading. The bar-jump moments, which D-381 read, are the stronger fly evidence and were
not repeated here.

## 9. The drive share after D-388's fixes

From `prereg/bio_mouse_drive.md`. The goal-matching share is the mean of the two instructed sides,
the interval over mice is primary, trials with no response are set aside and their rate is
reported, and each removal is labelled by its strength.

| cell | label | drive share | over mice, percentile | over mice, t |
|---|---|---|---|---|
| 000363, late delay, both ALM | full removal | 0.302 | 0.189 to 0.453 | 0.147 to 0.456 |
| 000363, late delay, left ALM | lower bound | 0.194 | 0.069 to 0.407 | 0.002 to 0.386 |
| 000363, late delay, right ALM | lower bound | 0.142 | 0.031 to 0.337 | -0.035 to 0.319 |
| Inagaki, early delay, both ALM, both powers | lower bound | 0.256 | 0.197 to 0.385 | 0.118 to 0.395 |

000363's own paper gives 0.35 for the same late protocol. Inagaki's light was 0.2 or 0.3 mW against
1.5 mW a spot in the protocols that Li 2016 and Chen 2021 call near complete, and Li published
two sided early removal at 58.0% and 51.4% correct, a drive share of 0.76 to 0.96 on Chen's
control of 83.9%. Silencing both ALM late raises the no-response rate from 0.142 to 0.183.

In 1,000 twins on every cell, the percentile interval over mice covered 0.84 to 0.93 and failed its
false-alarm bar in 9 of 14 cells, and the t interval covered 0.94 to 0.96 and passed in all 14.

## 10. The planted twins

On four real cells (Inagaki fixed delay, Finkelstein left ALM, 000363 late-light left ALM, Chen
standard left ALM), 200 twins an arm, 99 s.

| twin | planted | result |
|---|---|---|
| full own choice | 1 | called high in every twin, bias 0.01 or less |
| input follower | 0 | called low in 99% to 100% |
| half way | 0.5 | undecided in 91.5% to 94.5%, high in 2% to 4.5% |
| fading, true separation 0.2 | | refused in every twin, which passes |
| few trials, 5 errors a session | 1 | point within 0.1 in 83.5% to 97% |
| small denominator, separation 0.6 | 0.8 | high in 52% to 100%, bias -0.02 to -0.05 |
| movement in the last 0.4 s only | 1 late, 0 early | read so, which passes |

Coverage of the t interval over mice ran from 0.84 to 0.965, consistent with 0.95 in most arms.
The point fell within 0.1 of the planted value in 77.5% to 90% of twins in the smaller cells,
Inagaki's 6 mice and Finkelstein's 9, which misses the bar of 85% in most of their arms. Their
intervals are wide, not biased.

A true share of 0.5, the hardest case for a false high call:

| separation | 3 mice | 5 mice | 7 mice |
|---|---|---|---|
| 0.4 | refused as too thin | refused as fading in 99.5% of twins, none called high | refused as fading in 99% of twins, none called high |
| 0.6 | refused as too thin | called high in 2.8% of those read, upper end 6.4% | called high in 2.6%, upper end 5.9% |
| 2.0 | refused as too thin | called high in 1.5%, upper end 4.3% | called high in 3%, upper end 6.4% |

Under the fixed rules a true 0.5 is called high in at most 6.4% of twins by the upper end, against
5.5% to 22% in phase 3.

The kinds, with the drive share planted at its reserve sizes:

| planted own choice, drive | expected | called |
|---|---|---|
| 0.8, 0.3 | goal in use | goal in use 96.5% |
| 0.8, 0.0 | copy | copy 63%, undecided 37% |
| 0.2, 0.0 | input follower | input follower 99.5% |
| 0.6, 0.2 | | goal in use 24.5%, undecided 75.5% |
| 0.5, 0.3 | | undecided 93% |
| 0.8, 0.1 | | undecided 91.5% |
| 0.55, 0.12 | | undecided 96.5% |
| 0.45, 0.08 | | input follower 15.5%, undecided 84.5% |

## 11. The claim's three parts, on read data

Part one, a goal in use in every system. In the mouse, ALM late in the delay in 000363 is high on
both numbers on the same epoch: the left hemisphere's own-choice share in the late-light sessions,
0.619 (0.511 to 0.727), and the drive share of removing both ALM late in the delay, 0.302 (0.147 to
0.456 by the t interval). So both numbers sit above the lines of 0.5 and 0.1. Three things weaken
that. The right hemisphere is undecided. At 0.6 and 0.4 the left is undecided too. And the mean rate
of the same units reads 0.605 there, undecided, so the share is not shown to come from more than a
rate shift. In Inagaki, ALM is high on both, 0.722 and a lower bound of 0.256, but the removal is
early in the delay and the read is at its end, so the pair is marked mismatched. In the fly, part
one cannot be read: FC2 is undecided and has no drive share. So the pattern part one asks for
appears, weakly, in one mouse deposit and is not tested in the fly. Under D-391 item 6 it labels no
state.

Part two, the goal in use is the task's goal. ALM at the end of the delay is the named goal state in
every mouse task here. The one other state with a share, Finkelstein's vS1, is undecided, late
rising, and has no drive share. So no other state is high on both numbers. With one other state, and
that one undecided, it is not much tested either.

Part three, copies only where another store exists. No state was high on own choice and low on
drive. The only full removal on read data, 000363's both ALM late, gives a high drive share, and the
twins call a planted copy only 63% of the time. Part three is not tested.

## 12. What a registered test on held-out trials could show

Marked 12 December 2026 under D-390 item 6: the registered drive test is a test on held-out
trials, never on held-out animals, since every reserve mouse also has trials in a read.

The drive share can be tested on the reserve. 000363's early-light cells and its late-light cells
not yet scored, VGAT mice only, Chen 2021's silenced cells and Inagaki's unread score half are
counted from labels alone. With the t interval, each 000363 two sided cell finds a drive share of
0.2 or more with 92.5% to 97% power, each Chen cell finds 0.1 with 96% to 100%, and the Inagaki
cells find nothing below 0.3 at 80%. The predictions are written before any of these outcomes is
opened: 0.30 for 000363 late, 0.85 for 000363 early and for Chen two sided, from Li 2016, 0.20 for
Chen one sided, from Chen's own paper and so not blind. That test could say whether full early
removal costs the mouse most of its margin, as Li's published numbers say, or about a third, as
000363's late removal does.

The own-choice share is harder to test on the reserve. The undisturbed trials still unread are
000363's score half, which is M5's declared subset, so using them needs her ruling. At 000363's size
the t interval is about 0.24 wide, so a state is called high only if its share is near 0.62 or more.
Ten of the 15 read ALM shares sit between 0.57 and 0.66, so the reserve would leave many such states
undecided. A copy is called only 63% of the time even when planted at 0.8 and 0, and pairs near the
thresholds are mostly undecided, so part three cannot be tested at these sizes. And any registered
own-choice test would first need a rule against the mean rate, such as requiring the state's share
to exceed the mean rate's in the same sessions, written before the reserve is opened.

The fly cannot test the claim with this recipe on undisturbed moments, whatever the number of
flies: a memory of heading over a few seconds reads as a goal. A fly test needs moments where the
goal and the heading memory disagree, such as the bar jumps D-381 read, or a design in which the
goal changes.

## 13. Limits and open threats

Open in the threat table: 000363's automatic and free water trials, whose columns are not in the
processed files and need a new read of the stream (B6). Finkelstein's naive and trained mice and 8
files of poor behaviour (B8). Flies not holding a heading, bars behind the fly, and standing frames
inside excursions (B11, B12, B14). The 0.4 s standardiser on sparse units and the span rule (I2,
I3). Shared trials between hemispheres with no paired difference (I5). No sign flip or gain in the
fly's offset (I17). Loaders defining go and the delay's start differently (I19). The share of
weighted ratios against the ratio of sums (S3). Eleven more are partly answered.

Positive control undecided (S23). The draft stops the law only when its positive control is low
or fading. FC2 undecided is described here without reading the fly's law, a choice made after
phase 3.

SC043 in 000363 has no opsin and its light trials could serve as a sham control. D-329 keeps its
marked trials, so it was not used.

Thresholds of 0.5 and 0.1 were fixed after the drive shares and the mouse hold's sorting shares
were known (I13, S12). The calls at 0.6 and 0.4 and at 0.2 are beside them for that reason.

## 14. For her ruling

1. Li 2016's status after the read disclosed in section 2.
2. The interval over mice for the registered drive test, the percentile interval or the t interval.
3. The 000363 early prediction of 0.85 from Li, replacing the D-385 draft's 0.30, and Chen's
   predictions.
4. Whether to read 000363's water columns from the stream (B6).
5. A rule for an undecided positive control (S23).
6. Whether SC043's light trials may serve as a sham control under D-329.
7. Whether a registered own-choice test should exist, and if so its rule against the mean rate and
   whether it may use M5's declared subset.

Under D-389, on 12 December, items 1 to 6 above are settled: Li's read is marked and its number
stays in this disclosure, the t interval is registered, the predictions are fixed with two rivals
for 000363's early cell, the water columns wait, an undecided positive control counts as not
passed so the recipe makes no claim in the fly, and SC043 is a described sham. Item 7 is open. The
round's report is `reports/bio/hold_drive_law/2026-12-12_d389_report.md`.

## 15. Where the numbers come from

The recipe and its phase 4 changes: `prereg/bio_goal_test_v2.md`, with the threat table. The three
reviews: `reports/bio/own_choice/threat_audit/`. Code: `scripts/bio/own_choice.py` and
`scripts/bio/own_choice_twins.py`, tests `tests/bio/test_own_choice.py`. Records: phase 3 in
`reports/bio/own_choice/run1/` with its twins, phase 4 in `reports/bio/own_choice/run2/` and the
twins in `reports/bio/own_choice/twins/`. The drive share: `prereg/bio_mouse_drive.md`,
`scripts/bio/mouse_drive.py`, `scripts/bio/mouse_drive_twins.py` and `reports/bio/mouse_drive/`. The
exposure table: `docs/bio/2026-12-08_d319_exposure_unseen_twins.md`. The committed mouse records
drop each session's 400 shuffled-label draws to stay under the repository's 1 MB file limit. Every
pooled number, the floors included, is kept, and each slim record names the SHA-256 of the full
record, which is kept outside the repository. Two figures, one a system, the own-choice share across
and the drive share up, wait for her look and are not committed.
