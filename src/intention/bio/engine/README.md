# The bio engine

The bio model is a model of how goals are produced, stored, travel through and are changed in
biological organisms, following attractor dynamics, across mice, monkeys and flies. It serves as
prediction and ground truth: given data it was not built from, it should predict them. That is
what justifies applying it to language models. Every piece of work below is judged by whether it
makes the engine a better predictor of unseen data, and nothing below is a calibration exercise.
(D-212)

## Two perturbation channels

The engine names two kinds of shove on the ball and keeps them separate in every table, preset and
figure (D-217).

A direct perturbation moves the state without passing through the gate. Silencing pins it: Chen's
two-sided and one-sided light, Inagaki's two powers and 000363's light early and late in the delay,
each a pull toward the middle of the coordinate at a rate fitted on the fit half's decoded
positions under the light (D-253, D-261).

An input perturbation is a second instruction entering through the same channel the cue came
through, so whether it moves the ball depends on the gate's gain at that moment. Finkelstein's
distractors pin it, with the late-binding production curve (D-213). It has two parameters, a signed
push and a pull toward the ridge, both scaled by the gain, since Finkelstein's distractors move
both sides toward the middle (D-218).

The claim that follows: inputs act on a held goal only through the gate, direct shoves act
regardless, and both are resisted by the same margin and lifetime. A competing internal goal is an
input toward the other well through the same channel, not a second ball. The claim is the
engine's, and no test has yet set the two channels against one margin and lifetime on real data.

## Where its numbers live

- `docs/bio/engine_parameters.md`, every part and parameter with its value, source and grade.
- `docs/bio/engine_predictions.md`, every prediction the engine has made on data it was not built
  from, hit or miss.

## Running it

`run_trial(TrialSpec(...))` is the one entry point. A trial names its dataset, its instructed
side, its input perturbations (onset from the delay's start, the instruction they carry, Full or
Mini), its direct perturbation (site and power), its delay, its depth schedule, its stage of
training, its noise and its species slot, and the engine returns each run's path, lick, flip or
recovery and, when asked, the toy's cells' spikes. Every number comes from the load list at the
end of `docs/bio/engine_parameters.md`, and a trial that needs a parameter without a row is
refused with the row it lacks. Mouse v1 starts each run at its instructed side's stable point at
the delay's start, held there through the sample (D-183), so production is a measured row (D-213)
and not a simulated epoch.

The presets (`presets.py`, `scripts/bio/engine_presets.py`) are the experiments the engine was
built from or predicted: Chen's two-sided and one-sided light, Inagaki's early silencing at 0.2 and
0.3 mW, Finkelstein's presample, early and late distractors, Inagaki's thirteen delays, 000363's
no-opsin control, its three sites early in the delay and its three sites in the delay's last half
second, the registered test of row 6. Each carries its measured number, its source and its
channel. The monkey slot exists and is empty. The fly's slot is below.

## The fly slot, fly v1

`run_trial(FlyTrial(...))` runs the fly (`fly.py`, `docs/bio/2026-11-30_engine_fly_v1_spec.md`).
Two rings in degrees: the goal, the FC2 bump, in a valley on a flat ring, and the compass, the EPG
bump, on its fitted landscape. The scene pulls the compass, the fly's turning feeds it, a gate
carries a share of the compass's movement to the goal, and a comparator turns the heading toward
the goal in closed loop. A fly trial names its dataset, its duration, the goal, open or closed loop
with the heading's course, the scene or darkness, bar jumps, lights on either ring, a trained offset
and its span, and the goal valley's stiffness from its interval. The engine returns each run's
goal, valley, compass, the compass's place, heading and turning at the dataset's frames, with each
ring's readable mask and reads. The fly's rows are written by `scripts/bio/engine_fly_rows.py` from
the scouts' records, three of them fitted with the engine itself: the compass landscape, the compass
lights and the scene's pull. The ring's pieces, the bump's profile, the exact pull step, the
periodic spline and the wrapped grid filter, are in `ring.py`, and the fly ring toy imports them.

Fly v1.1 (`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`, D-281) adds two parts, each behind its row
and refused without it. Goal changes arrive as a Poisson process at the rate measured on D-266's
unlit FC2 flies, each moving the valley's centre and the bump together by a size drawn between the
row's quantiles, from a random stream of their own and off with the noise. The trained map shifts
fully inside its span and by 2^(-d/w) outside it, d the distance from the span's nearest edge and
w the half distance fitted on D-274's two 180° groups.

The fly's presets (`fly_presets.py`, `scripts/bio/engine_fly_presets.py`) are reproductions of the
scouts' readings, each read by its scout's own rule beside the record's number: Maimon's light on
the goal and bar jumps on both rings, Kim 2017's bump shifting, three-site power with its share
against time and its control flies, and Kim 2019's training and partial mapping. Their report is
`reports/engine/fly_v1_presets.md`, which keeps the light's miss at the rows before D-276 and the
misses that stay, the goal's wandering beyond its noise row and the partial mapping's leak outside
a hard span.

## Its closing test

The engine's registered prediction on 000363's late light (D-259), row 6 of
`docs/bio/engine_predictions.md`, is the closing test of mouse v1. It predicted the wrong-lick
share on the score half's silenced trials for each site and instructed side, the direct channel a
pull toward the middle at each site's g read on the late set's fit half. That g came out near
zero, 0.000 on both sides and on the left and 0.187 on the right, so every predicted share sat at
the engine's share with no light, 16.5% on right-instructed trials and 19.4% to 20.0% on
left-instructed ones. The light-off gate and SC043's no-opsin control held. Read once on
Aarushi's "score", the mice's shares were 21.2% to 29.6%, above every interval, the light raising
errors by 3 to 13 points where the engine predicted no change. One cell of six is a hit, left ALM
on left-instructed trials at the upper edge of its interval, and five are misses (D-264). The pull
read from decoded positions under the light does not carry what the light does to the lick at the
end of the delay.
