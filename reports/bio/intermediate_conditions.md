# Which silencing conditions were intermediate, for the record

Built by `scripts/bio/intermediate_conditions.py` at 687f896 (D-210), positions only on each dataset's fit half. A condition's displacement is its silenced trials' mean decoded position 100 ms after light off, and its share is that mean's distance from its own side's undisturbed mean as a share of the gap to the other side's, in the same bin. It counts as intermediate when the share lies from 0.25 to 0.75 (D-210's setting). A trial whose light ends less than 100 ms before the go cue has no bin and is counted apart.

## 000363

| condition | instructed | sessions | trials | share of the gap | intermediate | no bin before the go cue |
|---|---|---|---|---|---|---|
| alm_both, 5.5 mW | left | 18 | 329 | -0.17 | no | 0 |
| alm_both, 5.5 mW | right | 18 | 281 | +0.91 | no | 0 |
| alm_left, 5.5 mW | left | 18 | 190 | -0.14 | no | 0 |
| alm_left, 5.5 mW | right | 18 | 158 | +0.14 | no | 0 |
| alm_right, 5.5 mW | left | 10 | 174 | -0.29 | no | 0 |
| alm_right, 5.5 mW | right | 10 | 167 | +0.37 | yes | 0 |

## Chen 2021

| condition | instructed | sessions | trials | share of the gap | intermediate | no bin before the go cue |
|---|---|---|---|---|---|---|
| alm_both, 13.7 mW | left | 58 | 766 | +0.30 | yes | 0 |
| alm_both, 13.7 mW | right | 58 | 809 | +0.55 | yes | 0 |
| alm_left, 4.4 mW | left | 58 | 762 | +0.22 | no | 0 |
| alm_left, 4.4 mW | right | 58 | 781 | +0.35 | yes | 0 |
| alm_right, 4.4 mW | left | 58 | 826 | +0.25 | yes | 0 |
| alm_right, 4.4 mW | right | 58 | 819 | +0.10 | no | 0 |

## Inagaki 2019

| condition | instructed | sessions | trials | share of the gap | intermediate | no bin before the go cue |
|---|---|---|---|---|---|---|
| alm_both, 0.2 mW | left | 18 | 75 | +0.35 | yes | 0 |
| alm_both, 0.2 mW | right | 18 | 72 | -0.23 | no | 0 |
| alm_both, 0.3 mW | left | 18 | 149 | +0.69 | yes | 0 |
| alm_both, 0.3 mW | right | 18 | 129 | -0.37 | no | 0 |
