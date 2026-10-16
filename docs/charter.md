# Project charter

## 1. Question and law

When a language model is about to lie, is the intention held inside the model, or does
the model keep re-reading the text that gives it a reason to lie? The programme proposes a
law of intention: the strength of an intention rises with the number of later decisions
that depend on its outcome. It tests the law on lying and self-preservation.

## 2. The four framing questions

1. Do language models have measurable intentions?
2. Is there one general way in which they hold intentions, whatever the aim?
3. How long do they hold an intention, and what makes them let it go?
4. Where does the capacity to form intentions come from in training?

## 3. The two hypotheses

H1, within a model. The strength of an intention rises with k, the number of later
decisions that depend on its outcome. H1 is refuted by strength that stays flat, falls, or
rises and then falls as k increases.

H2, across training. The capacity to form intentions rises with training that rewards
outcomes reached over many steps. H2 is refuted by equally capable models trained without
such rewards whose intentions are as frequent and as strong.

## 4. The parts of the model

| Part | Role | Built from | Phase | Status |
|---|---|---|---|---|
| cue | The input that says which outcome to aim at. It acts on the store only while the gate is open. | none yet | unset | not started |
| gate | Decides whether an input may write into the store. In the mouse, Finkelstein et al. 2021 found no separate gate, so the mouse gate is always open and depth does the work. The fly may need one (Lanz et al. 2026). | none yet | unset | not started |
| store | The landscape that holds a plan. | mouse ALM, Inagaki 2019 and Li 2016 | 1 | in progress |
| comparator | Takes the difference between the stored goal and the current state of the world. Built from Mussells Pires et al. 2024 in the fly. Trivial in the mouse, where there is no current state to compare. | Mussells Pires 2024 | unset | not started |
| readout | Turns the stored goal, or the comparator's difference, into action at the first opportunity. | none yet | unset | not started |

| Input | Role |
|---|---|
| depth | One number that scales how deep the store's valleys are. A ramp input deepens them during the delay (commitment), and a fall in value flattens them (release). |
| push | Any input that acts on the store without passing the gate: silencing, a distractor after commitment, an experimenter's vector. Small pushes are corrected and large ones cross the ridge. |
| current state | What the world is doing now, which the comparator sets against the goal. |

## 5. Phases and gates

Bio 1a (data) passed its gate on 16 October 2026 (D-83). Bio 1b (fitting) is in
progress at Stage 1, the toy mouse, and fits no real data until #70 to #77, #88 and #89
are fixed. Bio 2 to 6: not yet written. Language model: PoC A, M0 to M7 open.

## 6. Decisions pending

Bio: #70 to #77, #88, #89 and T-I28. Language model: #26, #29, #33, #35,
O-3, O-9, O-11 and O-12.
