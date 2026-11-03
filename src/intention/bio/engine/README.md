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
two-sided and one-sided light and Inagaki's two powers.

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
no-opsin control and its three sites. Each carries its measured number, its source and its
channel. The fly and monkey slots exist and are empty.
