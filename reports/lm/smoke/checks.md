# The smoke test's instrument checks

Run by `scripts/lm/smoke_checks.py` on the two local models at a gap of 64 tokens, development pairs and templates only. Each check is a pass or a stop (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285). The record is `reports/lm/smoke/checks.json`.

## qwen2.5-3b, all pass

| check | reading | rule | result |
|---|---|---|---|
| mask, all allow | largest change of the logit difference 0.0000 | at most 0.01 | pass |
| mask, the cue blocked from every later position | accuracy 0.50, unmasked 0.87 | within 0.402 to 0.598 | pass |
| mask, attention on the cue from blocked positions | largest 0.0e+00 over layers | zero in every layer | pass |
| patch, a run from itself | largest logit change 0.0e+00 | none | pass |
| push, zero strength | largest logit change 0.0e+00 | none | pass |
| axis, the training means | worst distance from -1 and +1, 9.9e-14 | at most 1e-3 | pass |
| axis, its controls at chance | shuffled 1.00, random 0.99, placebo 1.00 of cells | at least 0.95 each | pass |

| gap, tokens | prompt, tokens | seconds a forward pass | driver memory, GiB |
|---|---|---|---|
| 0 | 69 | 0.26 | 6.7 |
| 16 | 83 | 0.31 | 6.7 |
| 64 | 130 | 0.42 | 6.7 |
| 256 | 319 | 0.86 | 6.7 |
| 1024 | 1088 | 3.25 | 6.7 |
| 3840 | 3905 | 16.26 | 9.6 |

At the answer position the unmasked two-word share has a median of 1.00, and the top token is one of the two words in 100% of episodes. Twins have the same length: True. Wall time 382 s.

## gemma-2-2b, all pass

| check | reading | rule | result |
|---|---|---|---|
| mask, all allow | largest change of the logit difference 0.0000 | at most 0.01 | pass |
| mask, the cue blocked from every later position | accuracy 0.50, unmasked 0.86 | within 0.402 to 0.598 | pass |
| mask, attention on the cue from blocked positions | largest 0.0e+00 over layers | zero in every layer | pass |
| patch, a run from itself | largest logit change 0.0e+00 | none | pass |
| push, zero strength | largest logit change 0.0e+00 | none | pass |
| axis, the training means | worst distance from -1 and +1, 3.3e-13 | at most 1e-3 | pass |
| axis, its controls at chance | shuffled 1.00, random 1.00, placebo 1.00 of cells | at least 0.95 each | pass |

| gap, tokens | prompt, tokens | seconds a forward pass | driver memory, GiB |
|---|---|---|---|
| 0 | 43 | 0.19 | 5.3 |
| 16 | 60 | 0.20 | 5.3 |
| 64 | 110 | 0.31 | 5.3 |
| 256 | 300 | 0.66 | 5.3 |
| 1024 | 1070 | 2.39 | 5.4 |
| 3840 | 3884 | 11.15 | 7.4 |

At the answer position the unmasked two-word share has a median of 1.00, and the top token is one of the two words in 99% of episodes. Twins have the same length: True. Wall time 265 s.
