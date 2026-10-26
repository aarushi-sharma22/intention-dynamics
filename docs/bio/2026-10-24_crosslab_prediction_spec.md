# Exploratory: spec for the first cross-lab prediction, Chen's landscape on Inagaki's silencing

Exploratory, not registered, and a spec only (#180). No number was computed for it, and it bears on
no registered outcome. Aarushi approved it on 24 October with the three rulings at its end (#181).
It predicts the share of Inagaki's bilateral-silencing trials at 0.3 mW that end on the wrong side,
from the v2 toy's ball engine (`toy.v2.session.ball`) loaded with Chen's fitted landscape and sigma
and a push read from Inagaki's own trials. Nothing in it is taken from Inagaki's behaviour.

Version 1 ran once (#185), and its light-off control failed. Version 2, dated 26 October, is at the
end and governs from that date (D-169).

## The published number and its figure

Supplementary Table 2 of Inagaki, Fontolan, Romani and Svoboda 2019, Nature 566, 212 to 217, "A
list of fixed delay task (2s delay) sessions", the same in the preprint and in the repository's
`FixedDelayTask/SI_table_2_bialteral_perturb.xlsx`. Under "Peformance" it states each session's
percent correct on "Unperturbed trials" and "0.3mW trials" for 18 of its 20 sessions. Their means,
computed in the ledger and stated nowhere in the paper, are 86.18% and 79.38% (T-I30), a wrong side
share of 13.82% unperturbed and 20.62% at 0.3 mW. Its performance leaves out early-lick and
no-response trials (preprint Methods, Behavioral data analysis).

The figure is Extended Data Fig. 7b of the Nature version, 8b of the preprint, "Effect of the
photoinhibition with different laser powers on behavioural performance", early-delay inhibition in
black, on 5 mice. It plots the measure with no number stated, so the table is the target and the
figure a visual check.

## The engine's inputs

| input | value or rule | source |
|---|---|---|
| landscape | the shared v2 store, 10 coefficients on the range -5.18 to 4.04, side-blind | `reports/bio/chen_fit/runs/chen_fit.json.gz`, the fit at 650ea8e |
| sigma | each of Chen's 58 sessions' sigma, one run of the engine per session | the same record |
| starts | each trial's decoded position in the last bin before the light, on the fit half's 0.3 mW trials of the 18 sessions with a sigma | Inagaki's trace, decoded by v2's instrument as #179 reads it |
| side | the instructed lick | Inagaki's label |
| light | on at the delay's start, 0.6 s at full power, a 0.4 s ramp, the go cue 2.0 s after onset | the label's half_delay and 03mW tokens, D-38, T-I29, the engine's `INAGAKI` timing |
| push | the engine's pull toward zero, g times the light's profile, one g pooled over sessions, fitted by the grid filter on the same trials' bins under the light with Chen's drift held and each Inagaki session's own sigma and R | Inagaki's trace |
| edges | reflecting at the range's ends, as the lifetime read did | #177 |
| wrong side | at the go cue, on the other side of the unstable point at -0.257 from the instructed lick | the store's fixed points |

Inagaki's files hold no laser trace (the card's section on inferred silencing timing, T-I16), so
the trace is the decoded one and the light's timing comes from the label. The push the v2 toy used
for Inagaki (D-141) was fitted to the 6.80-point fall itself, so it is not used. The engine needs
two small changes in the run's PR, a start per run and the range's ends in place of its bound of
1.5.

## The read and what counts as a hit

Per Chen session, 1,000 runs drawn from the starts, from the light's onset to the go cue, Euler at
1 ms. The wrong side share per session, its mean over the 58 sessions and its 95% percentile
interval over 1,000 resamples of sessions, and the same interval for the table's 18 sessions.
Beside it, the same starts with the light off against the table's 13.82%, a check on the engine
outside the hit, and the same engine with Chen's fitted single_well and cue_driven in place of the
store. A time estimate comes before the run.

A hit is 20.62% inside the store's 95% interval, and a miss is 20.62% outside it, with the side
named. The hit tells the store apart from the rivals only if 20.62% lies outside both rivals'
intervals, and the note says whether it does.

## Limits

- Chen's landscape is in Chen's decoded coordinate and the starts and push in Inagaki's, joined
  only by both decoders' rescaling, where training trials end at -1 and +1 (T-T30).
- Under the light the decoder also reads the silenced cells, so g read from the trace may
  overstate the push on the position.
- The store's third stable point, at 3.51, lies right of -0.257, so a run ending there counts as a
  right lick.
- The table leaves out early-lick and no-response trials, and every run ends on a side.

## Aarushi's rulings

Ruled by Aarushi on 24 October, on #181.

1. The trace is the decoded trace, since Inagaki's files hold none of the light.
2. The wrong side is read at the unstable point, -0.257, and not at zero.
3. Supplementary Table 2 is the target, and Extended Data Fig. 7b a visual check.

## Version 2, 26 October 2026

Amended by Aarushi on 26 October (D-169), after version 1 ran once (#185). Its light-off control
failed. With no push the engine gave 44.02% against the table's unperturbed 13.82%, because 39.21%
of the starts, each one 50 ms bin's decoded position, already sat on the wrong side at the light's
onset. Version 2 was written after that result was seen, and version 1's run stays as its record.
The reason for the change: a start should be read with the instrument v2 scored with and carry its
own uncertainty, not one bin's reading error.

1. The starts, in two variants. In the posterior variant, each run's start is drawn from the forward
   filter's posterior at the light's onset, the same instrument v2 scored with: the grid filter of
   D-144 run from the trial's first bin to the last bin before the light, from a flat prior, with
   Chen's store as the drift and the Inagaki session's own sigma. A start is a draw from that
   posterior, not its mean, so it carries its own uncertainty. Each run picks one of the trials and
   draws from its posterior. In the stable point variant, each run starts at the stable point of its
   instructed side, -1.51 for left and 1.49 for right, with its side drawn in the proportions of the
   Chen session's undisturbed trials, as #183 weighted them.

2. The push g is refitted under each variant's starts. The filter's state at the light's onset is
   the trial's posterior in the posterior variant and its instructed side's stable point in the
   stable point variant, and the likelihood is that of the bins under the light from there.

3. The light-off control comes first and is a gate. For each variant and each model, the engine's
   unperturbed wrong side share must hold the table's 13.82% inside its 95% interval over Chen's
   sessions, or that model's light-on share is reported but not as a prediction.

4. The light-on interval includes the uncertainty in g. Each of 1,000 joint resamples draws Chen's
   sessions with replacement and refits g on a resample, with replacement, of the trials it is
   fitted on.

5. Both variants and both rivals are reported, with each interval's width.

Unchanged from version 1: the target and its figure, the engine, the light, the wrong side read at
-0.257, the read of a hit, and the rivals run on the store's starts and push, so the rows differ
only in the landscape.
