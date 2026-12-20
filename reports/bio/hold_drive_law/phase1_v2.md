# The goal test, version 2, phase 1: what the held data can give the own-choice share

Written 11 December 2026 under D-387 phase 1, from documents and metadata only. No locked outcome
was decoded and nothing was downloaded. The counts of disagreeing trials come from the data cards'
outcome tables and from the open outcome fields the lock leaves open, which the cards already
tally, and the read status comes from the phase 1 inventory of D-377 (`phase1.md` and its three
species files) and the ledger rows it names. The work stops here for her reading, as the phase
requires.

The two numbers, as D-387 fixes them. The own-choice share is read on the trials where the original
input and the animal's later behaviour disagree: the state at the end of the wait, along an axis
fitted on separate agreeing trials, placed between the value that matches the input and the value
that matches the behaviour, as a share of the distance between them. A state gets a number only
when its two alternatives are still separated at the end of the wait by a test stated in advance.
The drive share is unchanged from D-376. Where a dataset has a conflicting input in the wait, the
follow share under it is an extra check beside the own-choice share.

## What a disagreeing trial is in each system

Mouse. A trial whose instruction said one lick side and whose lick went to the other: the
undisturbed incorrect trials. Their outcomes are open under every lock and already counted in the
data cards, so the counts below are bookkeeping and not a new read. The agreeing trials are the
undisturbed correct trials. The silenced trials are not used for the own-choice share, since
silencing changes the state the number would read.

Fly. A moment when the fly's heading is off its goal angle, the goal angle defined from behaviour
alone, as the heading the fly holds over the closed-loop stretch. Every bar jump creates such a
moment by construction, and the undisturbed stretches hold more at a threshold phase 2 fixes. The
count of disagreeing moments cannot be given from documents, since it is a function of the
heading trace. What can be given is the count of jumps and recordings.

Monkey. A trial whose cue named one direction and whose release went to the other surface, or was
withheld. The Dryad deposit holds no trials, so it has none.

## The mouse, by dataset

| dataset | states, read as the inventory lists them | disagreeing trials, undisturbed incorrect | agreeing trials, undisturbed correct | silencing for the drive share | extra check | read status |
|---|---|---|---|---|---|---|
| DANDI 000363 (map2024) | ALM left and right, processed, 2,305 units in the 46 early-light sessions. Every other area in the stream, striatum, thalamus, midbrain, medulla, orbital area, superior colliculus and more by the paper's Table 2, 69,943 good units over 173 sessions, 8,456 in ALM (scouting note S4), processed nowhere | 4,854 in the fit half, open. The score half's undisturbed trials are M5's declared subset, locked (D-348) | 22,723 in the fit half | bilateral ALM early and late, unilateral as lower bound. Late both ALM computed exploratory in `prereg/bio_mouse_drive.md`: 0.303 (0.168 to 0.444) on D-264's 45 sessions. The reserve holds the rest (D-321) | none | ALM fit halves read, late score half of 46 sessions read once (D-264), non-ALM units never processed, the reserve closed |
| Li 2016 | left ALM, 91 sessions, 19 mice, 1,579 units, median 14 units recording a trial | 2,465, open, in the card by session | 8,473 | bilateral early (codes 6, 7), unilateral codes 2 to 5, 8, 9 as lower bounds, outcomes locked | none | never scored, whole in the measure set for M6 (D-320). Below decision 5's unit floor for a position read, which bears on whether the alternatives separate |
| Inagaki 2019 | ALM, hemisphere unknown, 54 sessions, 15 mice, 2,062 units | 2,623, open (D-200) | 13,414 | bilateral early at 0.1 to 0.3 mW. Computed exploratory on D-131's 503 read trials: 0.264 (0.168 to 0.387) pooled over 0.2 and 0.3 mW, `prereg/bio_mouse_drive.md`. The unread score half is the reserve | none | fit half positions read, 503 score-half trials read twice (D-131, D-385), undisturbed outcomes read |
| Chen 2021 | left and right ALM, 135 sessions, 39 mice, 19,738 units, four task mappings | 6,228, open (D-200). The reversed tasks separate the cue's label from the goal's, the one mouse deposit that does | 27,075 | bilateral early at 13.7 mW, unilateral as lower bound. Silenced outcomes never decoded | none | fully read for positions, outside the split (39 mice). The silenced outcomes are closed by section 5 of the v2 lock |
| Finkelstein 2021 | left ALM, right ALM, left vS1, 98 sessions, 9 mice | 1,438 plain-trial errors, open (D-194) | 6,705 | none | yes, the full-strength vS1 distractor early and late, the hold result of D-383 standing as a finding | fit half read, score half unseen, the lock standing |

Three things the table shows. First, every mouse deposit has disagreeing trials in the thousands,
so the own-choice share does not wait on distractor data. Second, the drive share and the own-choice
share can be read on the same state and task in 000363 (ALM, early and late), Inagaki 2019 (ALM,
early) and Chen 2021 (ALM, early) if the silenced outcomes are available, and Li 2016 (ALM, early)
if it is ever scored. Finkelstein gives the own-choice share for three states and the extra check,
and no drive share. Third, the own-choice share in 000363 could be read area by area only after
the non-ALM units are processed from the stream, which is a new processing step and a new read.

## The fly

| dataset | states | disagreeing moments | silencing or replacement for the drive share | extra check | read status |
|---|---|---|---|---|---|
| Mussells Pires 2024 | FC2 goal cells, 27 recordings of 15 flies read. EPG compass cells, 16 recordings of 9 flies read | every bar jump by construction, 135 readable jumps in the FC2 recordings and the EPG jumps of 7 flies (`prereg/bio_fly_hold_drive.md`), plus off-goal moments in the undisturbed stretches at a threshold fixed in phase 2 | light on FC2 at two sites, a replacement, 120 lights of which 17 gave a readable landing, lower bound since the compass is intact. No light on EPG anywhere | yes, the 90° bar jump, the follow shares of D-381 standing | read, the 11 reserve flies closed |
| Kim 2017, Kim 2019 | EPG compass only, no task goal | off-goal moments definable only where a goal is defined from behaviour, which these tasks do not supply | none on a defined goal | jumps and rotations in unread subsets | as the D-377 inventory lists |

The fly's own-choice share has one state that can carry the goal, FC2, and one that carries the
heading, EPG, and the law predicts FC2 sides with the goal and EPG with the current heading. The
drive share exists for FC2 only, as a lower bound.

## The monkey, Dryad 10.5061/dryad.547d7wmfr

From the record, its README and the preprint, as `monkey_open_datasets.md` reports them, nothing
downloaded.

| item | what the documents say |
|---|---|
| licence | CC0 1.0, which allows any use |
| areas recorded | MT 938 neurons, MST 1,865, LIP 570, LPFC-p 1,271, both hemispheres, two macaques |
| silencing | LPFC-p bilaterally with Jaws, in the delay (2 s from 0.3 s after cue offset) in one set of sessions and at the test in another |
| trial outcomes in the file | not recorded. The README describes `population_structure.mat` as mean firing rates by area, neuron, condition and task period, with conditions grouped as control, delay-opto and test-opto by cue direction. No single trials, no spike times, no behavioural outcome per trial |
| disagreeing trials | none exist in the deposit, so no own-choice share for any of the four areas |
| drive share | a lower bound for LPFC-p in the delay from the paper's behaviour only, which the preprint reports as no fall in performance under delay silencing. Not a registered number, since it comes from a figure (D-375) |
| what it gives the claim | a published pattern: prefrontal cortex carries the remembered direction and its delay silencing does not cost performance. Described, not measured here, and labelled as no kind (D-391 item 6) |

## One table: system, state, own-choice share, drive share, extra check, read status, animals

| system | state | own-choice share | drive share | extra check | read status | animals |
|---|---|---|---|---|---|---|
| mouse, 000363 | ALM left, right | computable, 4,854 fit-half error trials | computable early and late bilateral, unilateral lower bound. Late both ALM read exploratory on D-264's trials | no | ALM fit halves read, reserve closed | 28 mice, 27 in the reserve |
| mouse, 000363 | striatum, thalamus, midbrain, medulla, other areas | computable only after processing from the stream, a new read | no, never silenced | no | never processed | the same 28 mice |
| mouse, Li 2016 | left ALM | computable in form, 2,465 error trials, below the unit floor a position read needed | computable early bilateral if scored, lower bounds unilateral | no | outcomes under silencing locked, never scored, measure set for M6 | 19 mice |
| mouse, Inagaki 2019 | ALM | computable, 2,623 error trials | computable early bilateral. Read exploratory on D-131's 503 trials, the rest in the reserve | no | fit half read, 503 score trials read | 15 mice, 14 with reserve trials |
| mouse, Chen 2021 | ALM left, right | computable, 6,228 error trials, with the reversed tasks separating cue from goal | computable early bilateral only if the silenced outcomes are opened, which section 5 of the v2 lock forbids without a scoring protocol and her "score" | no | positions fully read, silenced outcomes closed | 39 mice |
| mouse, Finkelstein 2021 | left ALM, right ALM, left vS1 | computable, 1,438 plain errors | no, nothing silenced | yes, the distractor, follow shares of D-383 standing | fit half read, score half unseen | 9 mice |
| fly, Mussells Pires 2024 | FC2 goal cells | computable, off-goal moments after 135 readable jumps and in the undisturbed stretches | computable as a lower bound, 17 readable landings | yes, the bar jump | read | 15 flies read, 11 flies in the reserve across the deposit |
| fly, Mussells Pires 2024 | EPG compass cells | computable, the same moments | no, never lit | yes, the bar jump | read | 9 flies read |
| monkey, Dryad 547d7wmfr | MT, MST, LIP | no, no trials in the file | no, never silenced | no | documents and metadata only | 2 macaques |
| monkey, Dryad 547d7wmfr | LPFC-p | no, no trials in the file | lower bound from the paper's behaviour only, not a measured number | no | documents and metadata only | 2 macaques |

## What this means for the phases that follow

Phase 3 can compute both numbers, exploratory, for the mouse's ALM in 000363 and Inagaki and for the
fly's FC2, and the own-choice share alone for Finkelstein's three states, Chen's two hemispheres and
the fly's EPG. Two reads would need her word before they happen: Chen's silenced outcomes under the
v2 lock, and 000363's non-ALM units from the stream. The monkey deposit gives the claim a published
pattern and no measured number, and is not opened until she has read this.
