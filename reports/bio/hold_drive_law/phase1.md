# The hold and drive law, phase 1: what the held data can give

Written 11 December 2026 under D-377 phase 1, from documents and metadata only. No data file was
opened, hashed or parsed. Three reviewers with fresh context each inventoried one species, and
their reports are kept beside this page: `phase1/fly.md`, `phase1/mouse.md` and
`phase1/monkey.md`. Every fact in the table names its source there. The work stops here for her
reading, as the phase requires.

The two numbers, as D-376 fixes them. The hold share is 1 minus the follow share, the change a
conflicting input causes in the state divided by the change the original input of the same strength
caused in that state, both in the waiting period. The drive share is the loss of goal-matching
actions when the state is removed or replaced in the waiting period, divided by how far those
actions stood above chance without the intervention, or for a replacement the share of actions
that follow the new state, rescaled so chance is 0. A removal the system can repair from another
store, such as one hemisphere of ALM or the fly's goal with the compass intact, gives a lower
bound and is marked so.

## What the inventory found, in short

Fly. The goal cells and the compass cells with a scene jump exist in one deposit, Mussells Pires
2024, fully read: FC2 goal bump follows 0.12 of a 90° bar jump, EPG compass follows 0.69, in
different flies, and light on FC2 moves the goal and the heading follows. That gives the hold
share for both states and a replacement form drive share for the goal, all on read data, with the
goal's drive share a lower bound because the compass is intact and may rewrite the goal from the
heading after the light. No deposit holds light on EPG while a goal is read, so the compass has no
drive share anywhere. Kim 2017 and Kim 2019 image the compass only, define no task goal, and so
give no drive share. Kim 2017's two unopened subsets with concurrent inputs, the visual shifting
bar jumps under M1 and the two sites lit at once in the 11 fly reserve, could give a compass hold
share, and both stay closed. Dan 2024 is not held. No fly dataset has a delay period, so the wait
is read as the dark or undisturbed closed loop stretch, as the spec says.

Mouse. No held dataset contains both a conflicting input and a removal on the same state.
Finkelstein 2021 is the only dataset with a conflicting input through the task's own channel, a
second vS1 pulse at the instruction's power, early and late delay, on left ALM, right ALM and left
vS1, and it holds no removal and has no licence (T-F01). Inagaki 2019, Li 2016, Chen 2021 and DANDI
000363 hold ALM photoinhibition and no conflicting input. Only 000363 holds a late delay bilateral
removal in volume. The thalamus is recorded in Guo 2017 under ALM silencing and in 000363's stream,
and in neither is it both recorded and removed with an epoch split, so the thalamus has no drive
share and no hold share anywhere. Sensory cortex is recorded only in Finkelstein's left vS1, under
the distractor, with no removal. Chen's reversed tasks are the only mouse sessions where the goal
label and the cue label differ, and they are fully read.

Monkey. The only held monkey deposit is CRCNS pfc-3's summary spreadsheet, counts only, the
archive never fetched. It holds no conflicting input during the delay, the second stimulus being
the memory test and not a distractor, and no inactivation or microstimulation. DANDI 000121 and
O'Shea 2022 were scouted and nothing of them is held. No held or scouted monkey deposit records a
parietal or frontal eye field state. Neither number can be computed for any monkey state from the
holdings.

So from documents the recipe can be rehearsed on read data in the fly on both states for the hold
share and on the goal for the drive share, and in the mouse on ALM for the drive share (several
datasets, early and late) and on three Finkelstein states for the hold share. No single mouse
state offers both numbers, so the law's relation within the mouse would be read across datasets,
which the threat audit will have to weigh.

## The one table

Read status names the ledger rows. "Lower bound" means the removal can be repaired from another
store. "In form" means the design would allow the number but the subset is closed.

| system | state | hold share computable | drive share computable | read status | animals |
|---|---|---|---|---|---|
| fly | Mussells Pires 2024, FC2 goal bump, bar jumps of 90° and light on FC2 | yes, follow 0.12 of the jump (D-275), hold about 0.88 derived, the jump's size standing in for a matched strength input since the goal is the fly's own | yes, replacement form, heading follows the lit site (166° between sites in the paper), a lower bound since the compass is intact and may rewrite the goal | read in full, D-266, D-267, D-275, D-282, D-283, D-286, D-287, outside the split | 15 unlit flies, 16 CsChrimson flies, 10 control flies |
| fly | Mussells Pires 2024, EPG compass bump, bar jumps of 90° | yes, follow 0.69 (62° of 90°, D-267), hold about 0.31 derived, different flies from FC2 | no, no light on EPG in the deposit | read in full, D-266, D-267 | 9 flies |
| fly | Mussells Pires 2024, PFL3 and PEG | unknown, never extracted, zip deleted | unknown, PFL3 and PFL1 lights by folder name only | not held | 10 flies imaged, 31 cells, 24 flies lit, by the zip's summary |
| fly | Kim 2017, compass bump, read subsets | no, the bar goes off 0.13 s after the light's onset and the power lights are sequential | no, the task sets no goal | read, D-273, D-358, D-365 | 54 flies |
| fly | Kim 2017, compass bump, visual shifting (bar jumps 60° to 150°) | in form, bar against bar in closed loop | no, no goal | unread, M1's subset, outside the split, until M1 is scored (D-349) | 10 flies |
| fly | Kim 2017, compass bump, two sites lit at once (18.4 mW fixed against 0 to 83 mW stepped) | in form, two lights on together | no, no goal | the 11 fly reserve, closed (D-371, D-375) | 11 flies with dose-response |
| fly | Kim 2017, compass bump, behaviour under bump shifting | no | a stand in only, the K protocol's pre-light heading as goal, compass repairable from the bar, lower bound at best | unread under the K lock (D-279, D-350) | 10 flies |
| fly | Kim 2019, compass bump | no for a scene jump, none recorded. The training light against the scene has no recorded strength and is read under light evoked fluorescence. Inverse mapping could give scene against self motion, unread | no, no goal and no behavioural goal readout | 104 flies read (D-274, D-372), 20 under M3, 18 in the measure set | 142 flies |
| fly | Dan 2024, compass bump | no, imaged flies untrained, nothing held | no, chronic Kir only, nothing held | not held (D-272) | unknown |
| mouse | Inagaki 2019, ALM, early delay | no, no conflicting input | yes, bilateral light from the delay start, 3,973 trials | fit half read D-105 to D-131, 503 score trials read D-131, rest of the score half in the measure set, undisturbed outcomes read D-200 | 15 mice, 54 sessions |
| mouse | Inagaki 2019, ALM, late delay | no | no, a handful of trials in one session | as above | 1 session |
| mouse | Li 2016, left ALM, early delay | no | yes bilateral (codes 6 and 7, 1,731 performing trials), lower bound unilateral | never scored, whole dataset in the measure set for M6 (D-320), outcomes by code under the lock | 19 mice, 91 sessions |
| mouse | Li 2016, left ALM, middle delay (code 3) | no | lower bound, left light only, 630 trials | as above | 19 mice |
| mouse | Chen 2021, left and right ALM, early delay | no, no late light (T-C04) | yes bilateral (8,252 trials), lower bound unilateral | fully read, D-157 to D-165, D-225, outside the split | 39 mice, 135 sessions |
| mouse | Chen 2021, ALM, late delay | no | no, no removal in the files | as above | none |
| mouse | Finkelstein 2021, left ALM, early delay | yes, Full vS1 pulse at the instruction's power on lick-left trials, early Full 4,190 trials over all areas | no, no removal | fit half read D-188 to D-194, D-215, score half unseen, measure set, no licence (T-F01) | 9 mice, 50 sessions |
| mouse | Finkelstein 2021, left ALM, late delay | yes, late Full 6,011 trials over all areas | no | as above | 9 mice |
| mouse | Finkelstein 2021, right ALM, early and late | yes, same conditions | no | as above | 22 sessions |
| mouse | Finkelstein 2021, left vS1 (sensory cortex), early and late | yes, the input's own area | no | as above | 26 sessions |
| mouse | DANDI 000363, ALM, early delay | no | yes bilateral, 0.5 s from the delay start, lower bound unilateral | early fit half read D-205 to D-211, early score-half silenced 2,892 in the unseen-trials reserve, M5 subset not scored (D-348) | 9 mice, 46 sessions |
| mouse | DANDI 000363, ALM, late delay | no | yes bilateral, 0.5 s before the go cue, the only late bilateral removal in volume, lower bound unilateral | late fit half read D-259, 46 sessions' score-half silenced read once D-264, 3,850 late trials in the reserve | 19 mice, 122 sessions |
| mouse | DANDI 000363, thalamus, striatum, midbrain, medulla and others | no | no, recorded and not removed, never processed | in the stream only | 28 mice |
| mouse | Daie 2021, ALM, two-photon | no, the push is direct with no comparable original input | no, no removal | positions read on 82 sessions D-265, st24 and st42 in the unseen-trials reserve | 8 mice, 84 sessions |
| mouse | Guo 2017, ALM under thalamic silencing, whole delay | no | no for ALM, lower bound for thalamus from behaviour alone, no epoch split | 17 mice closed in the prediction reserve, 13 in the measure set | 31 subjects |
| mouse | Guo 2017, thalamus under ALM silencing, whole delay | no | no for thalamus, lower bound for ALM from behaviour alone, no epoch split | as above | as above |
| mouse | Gao 2018 | no, nothing held | no, nothing held | not held (D-324) | 0 held |
| monkey | CRCNS pfc-3, dorsal and ventral lateral prefrontal, single electrode | no, no conflicting input, the second stimulus is the memory test | no, no inactivation or microstimulation, no documented outcome channel | spreadsheet of counts only (D-244), archive never fetched, 4 monkeys whole in the measure set | 4 |
| monkey | DANDI 000121, PMd and M1 | no, perturbation named as future work | no | nothing held, one file read in part by range requests | 2 |
| monkey | O'Shea 2022, PMd and M1 | no, no deposit | no, no deposit, though the design has pulses in the delay | text scouted only | 0 held |
| monkey | parietal or frontal eye field | no, no deposit records them | no | not held | 0 |

## Points for her ruling

1. The fly's positive control under phase 3, goal cells against compass cells, can be run on
   Mussells Pires 2024 alone, on read data, and the goal's drive share there is a lower bound.
2. In the mouse no state gives both numbers in one dataset. Finkelstein gives the hold share and
   has no licence. The ALM drive share comes from Inagaki, Li, Chen and 000363.
3. Whether a direct push on the recorded neurons (Daie 2021, Gao 2018's fastigial pulse, Kim
   2019's training light) can stand in for a conflicting input is her ruling. The reviewers read
   D-376's definition as excluding it.
4. The thalamus and the monkey's parietal and eye field states have no number from the holdings.
5. Two documents disagree on whether pfc-3's summary spreadsheet counts as read. The scouting note
   says it was read for counts, the D-317 inventory says not read. No ledger row rules on it.
6. The mouse reviewer flagged that Li's whole dataset is reserved for M6 and that a late drive
   share on unseen 000363 trials would need its own protocol and twin check (D-321).
