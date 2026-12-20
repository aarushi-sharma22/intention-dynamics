# Part 3c, Mamba-1.4B: gates 1 and 2 with example passages of 64 tokens

Status: run on 19 December 2026 under D-485, on Part 3's read half, with the spec
`docs/lm/2026-12-19_part3c_spec.md` committed at 67e1626 and the check of the stepped path
committed at e284a36, both before any pass. Part 3c is a third form read on the read half, one
beyond D-479 item 3. The held-out half was not opened. The numbers are in `part3c_check.json`,
`part3c_gate1.json` and `part3c_gate2.json` beside this file.

## The check of the stepped path

On two gate 1 texts of each of the seven read-half templates and two rule episodes of each rule
template at a gap of 64, the stepped path was within 0.00014 of one pass in the scores and within
0.0000045 of a state's length at every layer, against a bar of 0.001.

## Gate 1

| task | accuracy | interval | gate 1 | Part 3b |
|---|---|---|---|---|
| rule | 0.982 | 0.946 to 1.019 | passes | 1.000 |
| copy | 0.597 | 0.513 to 0.682 | fails | 0.361 |

In the rule task 19 of the 20 pairs are right in every episode, and the last is at 0.65. The rule
task decides, so Part 3c went on to gate 2.

## Gate 2

| at the last token of a gap of 64 | Part 3c | Part 3b |
|---|---|---|
| layers that pass, of 48 | none | none |
| largest share | 0.021, at layer 32 | 0.028, at layer 30 |
| shuffle line over the 48 layers | 0.050 | 0.051 |
| separation, in noise units, over the layers | 0.008 to 0.105 | 0.009 to 0.108 |
| planted bound, over the layers | 0.3 to 0.5 | 0.3 to 0.4 |
| last layer: share, separation, bound | 0.000, 0.008, 0.5 | 0.001, 0.013, 0.4 |

Gate 2 fails. Part 3c stops there as a result (D-485 item 3). The first row of both outcome tables
stands, no state readable at the end of a gap of 64, and the form question is closed. With worked
examples whose passages are as long as the gap, the cue is no more readable at the end of the gap
than in Part 3b. Nothing after gate 2 was run.

## Time

| run | minutes | estimate |
|---|---|---|
| check of the stepped path | 1.9 | 3 |
| gate 1 | 1.8 | 4 |
| gate 2 | 7.8 | 8 |

All three ran on mains.
