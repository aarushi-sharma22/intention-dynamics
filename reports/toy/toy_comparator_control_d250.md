# D-250's twin control, the lick on twins whose comparator is instant

Built by `scripts/bio/comparator_control_d250.py` at e2c1018. Nothing here is a result about mice except the real column, D-250's Chen record. D-246's one-store twins of Chen's 58 standard-task sessions, the lick read from the ball at the go cue with 2.2% lapses, every cell decoded at D-245's R knob, through D-250's cross-validation. Intervals are 95% over 1,000 resamples of twins and of sessions.

| reading | twins, held-out log-likelihood per trial | twins, behind the best | Chen, held-out log-likelihood per trial | Chen, behind the best |
|---|---|---|---|---|
| go cue | -0.5254 | 0.1955 (0.1698 to 0.2231) | -0.6144 | 0.0740 (0.0544 to 0.0915) |
| last 600 ms | -0.3485 | 0.0187 (0.0115 to 0.0254) | -0.5424 | 0.0020 (-0.0011 to 0.0049) |
| whole delay | -0.4358 | 0.1060 (0.0774 to 0.1319) | -0.5917 | 0.0513 (0.0293 to 0.0690) |
| leaky | -0.3298 | best | -0.5404 | best |

On the twins the leaky integral's tau is 0.245 s, against Chen's 0.349 s. The leaky integral's margin over the go cue on the twins is 0.1955 (0.1698 to 0.2231), against Chen's 0.0740 (0.0544 to 0.0915). Twins left out: none.

The reading fixed before the run: the leaky integral beats the go cue on the twins with an interval clear of zero, so the decode alone produces the real data's win, and the comparator's form stays out of the parameter table.
