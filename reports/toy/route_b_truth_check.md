# Route B: the fit against the truth

Draft for Aarushi. This is the toy mouse, not a result about any mouse. Two_wells at 100 cells, 400 trials, sigma 0.3, grid seed 0, fitted for 150 epochs under D-92 and D-93. Each number is NeuralFlow's negative log-likelihood of one half's spikes (lower is better). The truth is the true landscape, tuning curves and noise on NeuralFlow's latent, with p0 from the half's true starting positions smoothed with a Gaussian kernel of 0.05 in z (`scripts/bio/route_b_truth_loglik.py`). The stopping epoch is the rule of #118, 82 for half 0 and 105 for half 1. The source is `reports/toy/runs/route_b_150/truth_loglik.json` (T-T10, D-101, D-102).

## On each half's own training trials

| Trials scored | Truth | Fit at the stopping epoch | Fit at epoch 150 |
|---|---|---|---|
| Half 0 | -90,668.9 | -90,691.5 | -90,765.3 |
| Half 1 | -88,348.3 | -88,430.7 | -88,476.8 |

Here the fit scores better than the truth, by 23 to 129.

## On the other half's trials, held out from each fit

| Trials scored | Truth | Other half's fit at its stopping epoch | Other half's fit at epoch 150 |
|---|---|---|---|
| Half 0 | -90,668.9 | -90,483.5 | -90,490.9 |
| Half 1 | -88,348.3 | -88,167.4 | -88,196.4 |

Here the truth scores better than the fit, by 152 to 185. Scoring the truth with the fit's own p0 in place of the kernel estimate moves the truth's score by 7 to 12, so the starting distribution does not explain the gap.

## Reading

The one-pass rule of D-101 scored each fit on the trials it was fitted to. A fit is tuned to those trials, their noise included, so it beats the truth there whatever it has learnt about the landscape. On trials the fit never saw, the truth wins clearly, so the problem is estimation and not the information in the data (D-102). It is not overfitting (D-103). Scored on held-out trials epoch by epoch, each half's model keeps improving to its last epoch or nearly, best at epoch 150 for half 0 and 137 for half 1, with the truth still 152 to 175 better there (`reports/toy/route_b_heldout_150.md`). Convergence is slow and seed-dependent: at its best epoch half 0's model misses the right well and half 1's finds both. The seed results decide whether that inconsistency between halves is the rule.
