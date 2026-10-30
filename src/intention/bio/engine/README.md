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
