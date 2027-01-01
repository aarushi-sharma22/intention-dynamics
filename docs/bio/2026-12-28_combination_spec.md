# The mouse and the monkey in one table, a spec

Status: draft of 28 December 2026 under item 3 of Aarushi's queue of that day (D-506), for her
ruling, its points ruled on 28 December. Nothing runs under it. The model's numbers below were
computed from the fitted model alone by `scripts/bio/combination_predictions.py`, which opens no
data, and are committed with this spec. The monkey's columns wait on the ruling of the monkey rules
(`docs/bio/2026-12-20_monkey_rules.md`). The document is written for a reader who cannot open the
project's repository.

## What the table is for

The project's claim about substrate is that a recurrent system holds a plan in a stable state, so a
push within the state's reach is undone within the wait. The mouse (Chen 2021) and the monkey
(Soldado-Magraner 2025) each give some of the readings that test it. The table puts them side by
side in the same units and the same model, so that a reading in one animal becomes a prediction in
the other.

## The table

One row per animal, one column per reading. Every value is in the animal's own noise units and in
seconds. An empty cell has no reading in that animal's data.

| reading | mouse, Chen 2021, 39 mice pooled | monkey W | monkey S |
|---|---|---|---|
| line readable across the wait | yes, the line of D-443's fit | rules (a) | rules (a) |
| wait T after the cue (s) | 1.7 | 1.25 and 1.55 | 1.5 and 2.0 |
| return rate k (per s), from the state's own fluctuations | 3.38 (1.47 to 6.10) | rules (b) | rules (b) |
| noise s (noise units per root second) | 1.52, derived | rules (b) | rules (b) |
| read noise r (noise units, 50 ms bin) | 0.35, derived | rules (b) | rules (b) |
| push, kind | light that removes | current that nudges | current that nudges |
| push size (noise units) | not a displacement, the light scales the state | rules (c) | rules (c) |
| share of the push left at the go cue | 0.37 (0.31 to 0.46), model only, a push of 0.1, D-444's outputs | rules (d) | rules (d), description |
| off-line push | none | rules (f) | rules (f) |
| removal cost, drive share | measured, one side 0.11 to 0.22, both 0.44 to 0.50 | none in the data (g) | none in the data (g) |
| end position against choice | own-choice share 0.58 to 0.64 measured, 0.82 in the model (D-444) | rules (e) | rules (e) |

The noise unit is one side's spread of reads along the line in a 50 ms bin, averaged over the wait,
on trials with no push. This is the monkey's rule (b) item 2 under D-506. For the mouse the model
gives 1.80 measured units, where the reads' ends are set to plus and minus 1. The derived s and r
above are divided by it, s after its conversion from the model's units, where the wells sit at plus
and minus 1, by the state's mean over the last 100 ms, 0.41. The 1.80 is likely too large, since the
model lets too many trials cross between the wells (D-444: 70% correct in the model against 82%
measured). The mouse's own unit is read from Chen's read half by the monkey's rule when the table is
first filled. That reading opens no closed data, since Chen's recordings are read in full (D-396).
Chen's fitted s, 1.115 in the model's units (0.992 to 1.269), is shown beside the mouse's unit.

The mouse's measured drive shares are Chen 2021's six silencing values as the model check lists them
(`forward_chen_outputs.py`, D-444): standard and reversed light, one side and both.

## The fitted two-well model, the same parameter list for each animal

| parameter | meaning | mouse | monkey W | monkey S |
|---|---|---|---|---|
| form | two options, drift 0.5 k x (1 minus x squared) along the line | two options | two options a line, one line a pair of opposite targets | the same |
| k | return rate at an option, per second | 3.375 (1.474 to 6.102) | (b) | (b) |
| s | noise a root second, the model's units, wells at plus and minus 1 | 1.115 (0.992 to 1.269) | (b) | (b) |
| r | read noise a 50 ms bin, measured units, reads' ends at plus and minus 1 | 0.62 (0.54 to 0.71) | (b) | (b) |
| end mean | the state's mean over the last 100 ms in the model's units, which turns one unit into the other | 0.41 | (b) | (b) |
| v0 | starting variance as measured | 0.306 | (b) | (b) |
| T | wait from the cue's end to the go cue, s | 1.7 | 1.25, 1.55 | 1.5, 2.0 |
| noise unit | as above | 1.80 measured units, model, to be read | (b) item 2 | (b) item 2 |
| line for k | highest 95th percentile of k on flat twins over half to twice the noise (D-442) | 1.042 | (b) | (b) |

Where the monkey's (b) gives no readable k, the monkey's twins in (c) are planted at Chen's 3.38 per
second, as point 3 of the monkey rules has it, and the monkey's k cell reads not readable.

## Pushes: two manipulations, compared only in what they predict

In the mouse the push is light that silences cortex. In the model it removes a share of the state
and stops the pull while it is on. In the monkey the push is a 150 ms train of current that nudges
the state along or across the line. The two are different manipulations, so no reading of one is
set against a reading of the other as if they were the same push. They meet only through the model:
a k and s read in one animal give a prediction for the other animal's push, and that prediction is
what is compared with the other animal's reading.

## The model's removal cost in the monkey

The monkey's data hold no removal (rules (g)). The model gives the cost a removal would have, as the
drive share, the share of the choice above chance that the removal takes, under light over the
whole wait that leaves nothing outside (q = 0). These numbers are provisional and marked borrowed.
They borrow Chen's k and s and the monkey's waits, and the monkey's own (b) fit replaces them before
any held-out half is scored, the replacement committed before score.

| removal | 1.25 s wait | 1.55 s wait |
|---|---|---|
| one side | 0.40 (0.35 to 0.49), borrowed | 0.37 (0.29 to 0.50), borrowed |
| both sides | 1.00, at any k and s | 1.00, at any k and s |

The second row holds for any k and s. With both sides removed and nothing outside, the state is set
to the middle with no pull, and the choice at the go cue is at chance. A removal that leaves the
choice above chance therefore means, in this model, that part of the plan was held outside what was
removed.

### Two published inactivations beside it

| | Mendoza-Halliday et al. 2024 | Sawaguchi and Iba 2001 |
|---|---|---|
| reference | Neuron 112, 850, DOI 10.1016/j.neuron.2023.12.007, PubMed 38228138 | J Neurophysiol 86, 2041, DOI 10.1152/jn.2001.86.4.2041, PubMed 11600660 |
| what was read | the author manuscript in PubMed Central (PMC10939754) | the full text |
| method | optogenetic, light on neurons expressing an inhibitory opsin, both hemispheres | muscimol, a drug that silences neurons for a long time, 5 micrograms in 1 microlitre, one site a session, 3 to 5 mm below the dura |
| duration | 2 s of the delay, from 300 ms after the sample's end to 900 ms before the test | every part of every trial for an hour or more, signs within 1 minute, largest at about 40 to 60 minutes, trials from 0 to 60 minutes pooled |
| task | remember a motion direction, then release a lever when the matching surface changes | a saccade to 1 of 16 remembered places after a delay of 2 to 6 s, usually 4 s, with a visually guided control task |
| subregion | the posterior lateral prefrontal cortex (LPFC-p), with the ventral prearcuate region | the dorsal convexity and the area around the principal sulcus, areas 9 and 46, superficial and not in the sulcus's banks, 100 sites |
| sides | both | one site in one hemisphere |
| animals | two monkeys, Sh and St | two monkeys, SA (left hemisphere) and TA (both hemispheres) |
| measure | percent correct and reaction time | the distance in degrees from the target to the saccade's end, for each target place |
| result | no significant fall in percent correct | larger errors at 82 of 100 sites, at a few target places and most often one, mainly on the other side, the control task unchanged |

Mendoza-Halliday et al. 2024 report, in the Results, no significant fall in the mean percentage of
correct trials under light in the delay for either monkey, by one-tailed paired t-tests, P = 0.33
for Sh and 0.88 for St (Fig. 3E), and no significant rise in the mean reaction time, P = 0.26 and
0.68 (Fig. 3F). The mean percentages are in the figure only. The session counts in the Results and
in the Methods differ, and are not used here.

Sawaguchi and Iba 2001 report that at most sites the drug "induced deficits in ODR performance
unaccompanied by deficits in the CON task", the ODR task being the remembered saccade and the CON
task the visually guided one. The deficit "was usually restricted to a few specific, and in fact
most often one, target locations", mainly on the side opposite the injection. Their measure is the
distance from the target to the saccade's end, not the share of correct trials, which is not
reported after the injection. In their first example (Fig. 2) that distance for the affected place
rose from 1.46 ± 1.07 degrees on 8 trials before the drug to 6.43 ± 1.74 degrees on 11 trials after
it, P < 0.01 by U test, while the control task stayed 100% correct. The injection sites were
"scattered throughout the dorsal convexity and periprincipal sulcal area, which has
cytoarchitectural features of areas 9 and 46", and "none of the injection sites were located within
the banks of the principal sulcus".

On the delay they write that "longer delays were associated with larger deficits in ODR performance
for all eight injection sites examined". In their example (Fig. 5, monkey TA, one site, the place at
315 degrees and 20 degrees out) the distance after the drug was 10.13 ± 8.04 degrees on 8 trials at
a 2 s delay, 17.37 ± 11.01 on 8 at 4 s and 24.02 ± 10.27 on 12 at 6 s, against 3.34, 3.64 and 2.81
before it, F = 6.054 and P < 0.01 across delays. The 2 s delay differed from the 4 s and the 6 s,
and the 4 s did not differ from the 6 s. A larger dose, 10 micrograms in 2 microlitres, gave larger
errors and spread them to the neighbouring places at all five sites where it was tried.

Soldado-Magraner 2025 cites both in its introduction: "Long-lasting activity manipulations, for
example, by microstimulating dlPFC throughout the entire delay period (Opris et al., 2005a) or
pharmacologically inactivating dlPFC (Sawaguchi and Iba, 2001), affect memory-guided behavior.
However, transient optogenetic inactivation of PFC minimally impacts memory-guided behavior in
monkeys (Mendoza-Halliday et al., 2023)." It cites the 2023 preprint, whose published version is
the 2024 paper above.

How they bear on the model, before any monkey number is read. Mendoza-Halliday's null result under
removal on both sides is, in the model, a removal that left most of the plan outside what was
silenced, since the model with nothing outside gives chance. Sawaguchi and Iba's deficits from one
site on one side meet the model's one-sided cost in kind. The model's one-sided cost falls a little
from the 1.25 s to the 1.55 s wait, while the paper reports larger errors with longer delays. A plan
left with no pull would spread as the root of the wait, a factor of 1.73 from 2 s to 6 s. The ratio
of their example's means over the same delays, 24.02 over 10.13, is 2.37, from one site with spreads
of 8 to 11 degrees on 8 to 12 trials, and a remembered place among 16 has no counterpart on the
model's line of two options. The two measures differ, the model's being a share of the choice above
chance and theirs an error in degrees, so this is described and not scored. Neither paper was run
under the monkey's task, its delays or its array's site, so neither is a test of the monkey's row.

## Predictions for every closed half, committed before score

| closed half | reading | prediction | source |
|---|---|---|---|
| Li 2016, the score half | share of the no-light mean over the last 400 ms before the go cue, one-sided light on the recorded side | 0.62 (0.55 to 0.67), closed under D-511, the same recovery forecast at a half of the same size | committed at 66a2fbe, the Li spec, closed (D-511, D-512) |
| Soldado-Magraner 2025, the held-out half | share of the nudge left at the go cue in W's passing conditions | 0.52 (0.43 to 0.62) at 0.6 s left, 0.44 (0.37 to 0.53) at 0.9 s left, borrowed | Chen's k and s, replaced by the monkey's read-half fit before score |
| Guo 2017, the 17 clean mice | drive share taken by one-sided light over the whole delay, q = 0 | 0.40 (0.34 to 0.49) at the 1.3 s delay, 0.41 (0.35 to 0.49) at 1.2 s | Chen's k and s, this spec |
| Kim 2017, the 11 flies | D-363's registered test | as registered | D-360, D-363 |
| Chen 2021 | none | no closed half (D-506), its recordings read in full (D-396) | |

Each interval is the range over the six corners of k's and s's fitted intervals, since the fit's
resamples were not kept.

Guo's row counts light on the thalamus and light on ALM as one removal, of a share of one store with
nothing outside. This is recorded as an assumption, and the two are reported separately beside the
pooled share. Guo 2017 report on these mice, so the row is not blind. The 17 mice are clean, with
nothing analysed (D-320), they stay closed until score, and the reading is behaviour, the choice
with light and without.

## What the table cannot show

- That the two animals hold a plan the same way. Two rows that fit one model with different numbers
  say only that the model's form serves both.
- The mouse's misses carry into every prediction made from Chen's numbers: the own-choice share
  and the correct rate (D-444).
- A removal cost in the monkey. The monkey's data hold none, and the two papers differ from it in
  method, duration, task and site.

## Points for the ruling

1. Ruled on 28 December (D-512): one row per animal, the mouse, monkey W and monkey S, with S as
   description, since it has one session.
2. Ruled on 28 December (D-512): the noise unit is one side's spread of reads in a 50 ms bin over
   the wait for both animals, the rule of the monkey's (b) item 2, read for the mouse from Chen's
   read half, with Chen's fitted s shown beside the mouse's.
3. Ruled on 28 December (D-512): the monkey's numbers borrowed from Chen are marked borrowed until
   the monkey's own fit replaces them, the replacement committed before score.
4. Ruled on 28 December (D-512): Guo's reading is the drive share of one-sided light over the whole
   delay, with light on the thalamus and on ALM counted as one removal. This is recorded as an
   assumption, and the two are reported separately beside the pooled share. Guo's 17 mice stay
   closed until score.
