# Data card: Mante 2013, context-dependent choices in macaque prefrontal cortex

Written on 1 January 2027 under item 1 of Aarushi's queue of that day, in the census form of
`docs/census.md`. The halves were declared at 2d8f664, before any unit file was opened
(`prereg/mante2013_halves.json`). The deal first stopped at its own stop rule. Under D-516 item a
the card's reading was declared as an amendment at c91b83a
(`prereg/mante2013_halves_amendment.json`), and the halves were then dealt, as the last section
records. Of the read half, each trial's choice and outcome have been read from its block's longest
group's first file, for the table of choices below. No response of any trial has been read, and of
the held-out half nothing beyond the deal's four fields. The rules for the line and for position
against choice are drafted in `docs/bio/2027-01-01_mante2013_rules.md`, and no reading has been
made.

Paper values are labelled with their source. The paper's main text was read, from the lab's copy
and from PubMed Central (PMC4121670). Its Supplementary Information holds the full methods and was
not reachable: PubMed Central served a download page with no file, Europe PMC holds only an empty
image, and the publisher's pages asked for a login.

## The census row

| dataset | species | brain area | task | options and count | wait length | recorded, units or cells | interventions and parameters | held locally | reserved or locked | paper's headline numbers, with source | our numbers, with decision | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mante 2013, Nature 503:78, doi 10.1038/nature12742, PMC4121670. Deposit: the Mante lab's page, one zip of 62,296,615 bytes. Licence line on the page: "All the data and code below are made available under the GPL3 license, unless specified otherwise under the corresponding link." | Rhesus macaque, 2 males of 14 and 12 kg (Methods summary). The files name them ar and fe, the paper's monkeys A and F. | Frontal eye field and prearcuate cortex: the arcuate sulcus, the prearcuate gyrus and cortex near and lateral to the principal sulcus (Methods summary). | Random dots of a motion and a colour. A cue in the fixation point's shape and colour says which to judge, and a saccade to one of two targets reports the choice. The fixation point's offset is the go cue (Fig. 1a). | 2 targets. 2 contexts. 6 signed motion and 6 signed colour coherences, varied a little from day to day (Fig. 1b). | Fixation 0.3 s, targets 0.35 s, dots 0.75 s, then a delay of 0.3 to 1.5 s before the go cue (Fig. 1a). The paper's main text gives no distribution for the delay. The files end 0.1 s after the dots' offset, so they hold at most the delay's first 0.1 s. | 1,402 unit files, 762 of A and 640 of F, one a unit, with spike counts in 1 ms bins from 0.1 to 0.85 s after the dots' onset. The paper counts 388 single units and 1,014 multi-units (text). Units recorded together come in groups of 1 to 10. | None. No push and no removal. | Yes, the zip and the authors' analysis code, outside the repository. | A read half and a held-out half, declared by seed at 2d8f664 and dealt under D-516: A 78,291 trials in each, F 55,618 in each. 37 groups of 129 units are left out. The held-out half opens on "score". | Monkey A: 80 recording sessions and 163,187 trials (Fig. 1 caption). 388 single and 1,014 multi-unit responses from the two monkeys (text). "The great majority of neurons were not recorded simultaneously" (Methods summary). | A: 80 days, 103 blocks, 239 groups of units recorded together, 65 of them with 5 units or more. F: 60 days, 72 blocks, 232 groups, 37 with 5 or more (`reports/bio/mante2013/structure.json`). Kept under D-516: A 683 units, 156,582 trials, F 590 units, 111,236 trials (`reports/bio/mante2013/card.json`). | Held, halves dealt (D-516), rules drafted, no reading. |

## What the files hold

Each unit file holds one struct, `unit`, with these fields. Meanings are the authors', from the
comments of their loader `tdrLoadPfcData.m`, except where marked inferred.

| field | shape in the first file | meaning |
|---|---|---|
| `response` | 2,043 trials by 751 bins, 8-bit integers | spike counts in 1 ms bins (inferred from the type and the 1 ms step of `time`) |
| `time` | 751 | seconds from the dots' onset, 0.1 to 0.85 in steps of 0.001 |
| `task_variable.stim_dir` | one a trial | motion coherence, positive towards the unit's preferred target |
| `task_variable.stim_col` | one a trial | colour coherence, positive towards green |
| `task_variable.targ_dir`, `targ_col` | one a trial | the chosen target, as preferred or not and as green or red |
| `task_variable.context` | one a trial | motion context 1, colour context minus 1 |
| `task_variable.correct`, `congruent` | one a trial | the outcome, and whether motion and colour agree |
| `task_variable.stim_dir2col`, `stim_col2dir` | one a trial | each coherence re-signed towards the other dimension's targets |
| `task_variable.stim_trial` | one a trial | the trial's number |
| `unitInfo` | struct | grid position, coarse and fine depth, a type code and a discriminability |
| `stimInfo` | struct | fixation, dots and target positions in degrees, the dots' speed and direction |

The type codes in `unitInfo.type` are s, h, m, n, t and t with digits, and no document read says
what they mean. Their counts do not match the paper's 388 single units under any simple reading.

## Sessions, units and trials

A block is a set of files whose names share the monkey, the date and the block number. Within a
block, files that give the same trial numbers with the same contexts and colour coherences, and the
same motion coherences up to one sign, hold the same trials and are counted as a group of units
recorded together. Each file gives the motion coherence towards its own unit's preferred target, so
two units recorded together can give it with opposite signs.

| | A | F |
|---|---|---|
| days | 80 | 60 |
| blocks | 103 | 72 |
| units | 762 | 640 |
| groups recorded together | 239 | 232 |
| groups of 1, 2, 3 and 4 units | 73, 45, 30, 26 | 83, 42, 38, 32 |
| groups of 5 to 10 units | 65 | 37 |
| trials in a group, median and range | 864, 138 to 2,918 | 1,054, 222 to 2,748 |
| trials summed over groups | 270,244 | 266,199 |
| shorter groups found inside their block's longest group, at one place | 115 | 144 |
| shorter groups found nowhere in it | 21 | 16 |

A's trials summed over groups, 270,244, exceed the paper's 163,187 for A. Groups of one block
therefore share trials under different numbers, as the shorter groups found inside the longest show.

## Choices against coherence, on the read half

Each session's signed coherences are ranked within the session, minus for one side and plus for the
other, and the ranks are pooled across sessions, as the authors' `pfc_TDR_analysis.m` pools its
levels. Motion is signed towards the preferred target of the longest group's first unit, colour
towards green. Each entry is the share of the read half's trials at that rank with that choice,
over 6,422 to 6,603 trials an entry for A and 4,617 to 4,654 for F. Shares of correct trials
on the read half: A 0.817, F 0.745.

| coherence rank, A | motion context, chose the preferred side, by motion | motion context, chose green, by colour | colour context, chose the preferred side, by motion | colour context, chose green, by colour |
|---|---|---|---|---|
| -3 | 0.027 | 0.415 | 0.436 | 0.024 |
| -2 | 0.132 | 0.478 | 0.468 | 0.176 |
| -1 | 0.363 | 0.484 | 0.489 | 0.377 |
| 1 | 0.629 | 0.490 | 0.519 | 0.624 |
| 2 | 0.876 | 0.512 | 0.534 | 0.829 |
| 3 | 0.975 | 0.558 | 0.568 | 0.971 |

| coherence rank, F | motion context, chose the preferred side, by motion | motion context, chose green, by colour | colour context, chose the preferred side, by motion | colour context, chose green, by colour |
|---|---|---|---|---|
| -3 | 0.061 | 0.354 | 0.337 | 0.142 |
| -2 | 0.222 | 0.413 | 0.402 | 0.290 |
| -1 | 0.398 | 0.436 | 0.469 | 0.344 |
| 1 | 0.619 | 0.473 | 0.531 | 0.552 |
| 2 | 0.767 | 0.481 | 0.581 | 0.636 |
| 3 | 0.912 | 0.637 | 0.657 | 0.910 |

In each context the choice follows the relevant coherence from near 0 to near 1 and moves much less
with the other, as the paper shows for A over 163,187 trials in Fig. 1c to 1f. The levels behind a
rank vary by day. A's lowest motion coherence is 0.03 to 0.12 and its highest 0.5, and its colour
0.04 to 0.12 and 0.5. F's lowest motion coherence is 0.06 to 0.1 and its highest 0.5 or 0.6, and its
colour 0.05 or 0.12 and 0.3 or 0.75.

## What can be read, in the tiers of D-457

1. Tier 1, a persistent state along a line between the two choice targets. The files end 0.1 s
   after the dots' offset, so a line can be read at the end of the dots and over the delay's first
   0.1 s, and not across the wait. It needs units recorded together, and 102 groups have 5 to 10.
2. Tier 2, a stable set read from the state's own wandering. Not readable. The task's delay is at
   least 0.3 s, but the files hold at most its first 0.1 s.
3. Tier 3, the state's position against the choice made. Readable at the end of the dots on trials
   of low coherence, where choices vary, within groups recorded together. With 5 to 10 units a
   group, a single trial's position is read with few units.

## What cannot be read

1. No push and no removal, so nothing of the monkey rules' (c), (d), (f) or (g).
2. No wait in the files beyond the delay's first 0.1 s, so nothing across a wait and no wandering.
3. The units of most groups are few. 156 units were recorded alone.
4. The delay's distribution, and any other timing the Supplementary Information gives, until it
   is read.

## The deal: stopped, ruled and dealt

The declared rule takes a block as the session and stops if one trial number carries different
contexts or coherences in two of its files. It stopped at trial 1 of block ar090313_1. Two causes
were found, both above: a file gives the motion coherence towards its own unit's preferred target,
and a block holds several groups whose trial numbers name different trials.

The reading proposed here was ruled under D-516 item a and declared at c91b83a before any trial was
dealt. The session is still the block. Its trials are those of its longest group, and cells use the
motion coherence as that group's first file signs it. A shorter group found inside the longest at
one place takes the halves of the trials it matches there. A group found nowhere in it is left out
of every reading, since its trials may be the block's under other numbers and could fall in both
halves. The rest of the rule stands as declared. In two of F's blocks, fe111103_1 and fe111230_4,
two groups share the most trials with different trials, and the group whose first file comes first
by name is the longest, as the count of 37 took it.

| | A | F |
|---|---|---|
| blocks | 103 | 72 |
| trials, the longest groups' | 156,582 | 111,236 |
| read half and held-out half | 78,291 and 78,291 | 55,618 and 55,618 |
| trials a block, median and range | 1,379, 432 to 2,918 | 1,728, 432 to 2,748 |
| units kept, in groups | 683, in 218 | 590, in 216 |
| groups of 5 to 10 units kept | 57, with 355 units | 34, with 211 units |
| units left out, in groups | 79, in 21 | 50, in 16 |
| groups of 5 units or more left out | 8 | 3 |

The deal took 4 s. The read half's trial numbers are in `reports/bio/mante2013/read_half.json`, for
each block its longest group's read trials and for each group its files and where its trials start
in the longest group's.
