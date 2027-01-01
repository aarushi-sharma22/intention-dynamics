# Data card: Mante 2013, context-dependent choices in macaque prefrontal cortex

Written on 1 January 2027 under item 1 of Aarushi's queue of that day, in the census form of
`docs/census.md`. The halves were declared at 2d8f664, before any unit file was opened
(`prereg/mante2013_halves.json`). The deal then stopped at its own stop rule, as the last section
records, so no half has been dealt. No choice, outcome or response of any trial has been read. What
was read of the files is their names, sizes and fields, and for every trial the four fields of the
deal and each unit's type. The card stops here for a ruling, and no reading has been made.

Paper values are labelled with their source. The paper's main text was read, from the lab's copy
and from PubMed Central (PMC4121670). Its Supplementary Information holds the full methods and was
not reachable: PubMed Central served a download page with no file, Europe PMC holds only an empty
image, and the publisher's pages asked for a login.

## The census row

| dataset | species | brain area | task | options and count | wait length | recorded, units or cells | interventions and parameters | held locally | reserved or locked | paper's headline numbers, with source | our numbers, with decision | status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mante 2013, Nature 503:78, doi 10.1038/nature12742, PMC4121670. Deposit: the Mante lab's page, one zip of 62,296,615 bytes. Licence line on the page: "All the data and code below are made available under the GPL3 license, unless specified otherwise under the corresponding link." | Rhesus macaque, 2 males of 14 and 12 kg (Methods summary). The files name them ar and fe, the paper's monkeys A and F. | Frontal eye field and prearcuate cortex: the arcuate sulcus, the prearcuate gyrus and cortex near and lateral to the principal sulcus (Methods summary). | Random dots of a motion and a colour. A cue in the fixation point's shape and colour says which to judge, and a saccade to one of two targets reports the choice. The fixation point's offset is the go cue (Fig. 1a). | 2 targets. 2 contexts. 6 signed motion and 6 signed colour coherences, varied a little from day to day (Fig. 1b). | Fixation 0.3 s, targets 0.35 s, dots 0.75 s, then a delay of 0.3 to 1.5 s before the go cue (Fig. 1a). The paper's main text gives no distribution for the delay. The files end 0.1 s after the dots' offset, so they hold at most the delay's first 0.1 s. | 1,402 unit files, 762 of A and 640 of F, one a unit, with spike counts in 1 ms bins from 0.1 to 0.85 s after the dots' onset. The paper counts 388 single units and 1,014 multi-units (text). Units recorded together come in groups of 1 to 10. | None. No push and no removal. | Yes, the zip and the authors' analysis code, outside the repository. | A read half and a held-out half are declared by seed (2d8f664). None is dealt yet. | Monkey A: 80 recording sessions and 163,187 trials (Fig. 1 caption). 388 single and 1,014 multi-unit responses from the two monkeys (text). "The great majority of neurons were not recorded simultaneously" (Methods summary). | A: 80 days, 103 blocks, 239 groups of units recorded together, 65 of them with 5 units or more. F: 60 days, 72 blocks, 232 groups, 37 with 5 or more (`reports/bio/mante2013/structure.json`). | Held, halves declared, the deal stopped for a ruling. |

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

Choices against coherence are counted on the read half only, so they wait for the deal. The paper
shows them for A over 163,187 trials in Fig. 1c to 1f.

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

## Where the deal stopped, and a reading for the ruling

The declared rule takes a block as the session and stops if one trial number carries different
contexts or coherences in two of its files. It stopped at trial 1 of block ar090313_1. Two causes
were found, both above: a file gives the motion coherence towards its own unit's preferred target,
and a block holds several groups whose trial numbers name different trials.

A reading for her ruling, not applied: the session is still the block. Its trials are those of its
longest group, and cells use the motion coherence as that group signs it. A shorter group found
inside the longest at one place takes the halves of the trials it matches there. A group found
nowhere in it, 37 groups in all, is left out of every reading, since its trials may be the block's
under other numbers and could fall in both halves. The rest of the rule stands as declared.
