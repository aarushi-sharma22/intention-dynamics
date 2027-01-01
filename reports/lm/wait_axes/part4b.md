# Part 4b, Huginn: the second attempt stops at its pilot

Status: run on 20 December 2026 under D-493 and D-494. The spec, the script and the episodes'
fingerprints were committed at 8380825 before any pass, and the check of the shared start at 7c0edb1
before the pilot. The held-out half was not opened. The numbers are in `part4b_check.json` and
`part4b_pilot.json` beside this file.

## The check of the shared start

Each template's worked examples run once and are reused for its episodes. Against whole texts, on 6
texts, no score differs by more than 0.219, under the bar of 0.25 written in the spec, so the shared
start was used. The scores themselves have a spread of about 2.6.

## The pilot

The pilot is the accuracy after 32 iterations with the cue in view, on the 8 pairs outside both
halves, 6 texts a pair. It is the mean over each pair's texts with the 95% t interval over the 8
pairs, and it passes when the lower end is at or above 0.90.

| task | accuracy | interval | pilot | texts |
|---|---|---|---|---|
| rule | 0.458 | 0.238 to 0.679 | fails | 48 |

The accuracy cannot be told from chance. Part 4's form gave 0.249 on the read half's pairs, so the
lean toward the cue word is not seen here, on other pairs and 48 texts.

## The top word at the slot

The model's top word is a word of the pair in 12 of the 48 texts: the right answer in 11 and the cue
in 1. In the other 36 it is another token, most often a line break. Each
pair has the cue as its first word and as its second, in templates 2, 3 and 4. A held-out word is
withheld in code.

| pair | accuracy | template 2, first and second | template 3 | template 4 | a word of the pair |
|---|---|---|---|---|---|
| sweet, sour | 0.17 | withheld, withheld | line break, line break | short, long | 0 of 6 |
| win, lose | 0.67 | lose, line break | lose, line break | lose, win | 4 of 6 |
| buy, sell | 0.17 | line break, line break | line break, line break | cheap, empty | 0 of 6 |
| alive, dead | 0.83 | dead, alive | dead, alive | fish, chicken | 4 of 6 |
| safe, unsafe | 0.50 | line break, safe | English, English | 2, 2 | 1 of 6 |
| wide, narrow | 0.67 | line break, wide | the, the | first, broad | 1 of 6 |
| deep, shallow | 0.50 | 2, 2 | English, English | space, deep | 1 of 6 |
| sharp, dull | 0.17 | line break, dull | last, 1 | large, large | 1 of 6 |

## What it means

Part 4b stops at its pilot, as the spec says, and gates 2 and 3 were not run. This was the one
second attempt allowed for Part 4 (D-493), and D-496 closes Part 4 after the two forms, so the hold
across Huginn's loops stays untested. The stop is a result about this model on this task: after
eight worked examples it still does not give the opposites of common words in the form asked. It
says nothing for or against the prediction about substrate, and no statement of the law is read.

## Time

The check took 7.3 minutes against an estimate of 7, and the pilot 2.2 of passes, about 3 with
loading, against 3. Both ran on mains.
