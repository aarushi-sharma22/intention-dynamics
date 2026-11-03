# The two-axis toy, stage 1's first test: does the one-line read inflate through a?

Built by `scripts/bio/run_toy_two_axis.py` at 2277b1b under D-235, D-236 and D-239, on 58 two-axis twins of Chen's standard-task sessions, their undisturbed trials only. Nothing here is a result about mice. Each twin's true sigma of c is its session's read sigma times 0.451, pooled 0.699 against the sessions' 1.552 over these twins, a is at the shared scale 1.81 with each cell's gain on it 1 plus 0.5 times a normal draw, and each twin's R knob brings its one-line R to its session's, the reached R over the target 0.996 (0.955 to 1.06) over twins. Each twin is read three times by the one-line instrument, and the reference, a off at the session's read sigma, is Chen's read in the toy's own units. A read whose multi-lag line has no positive slope counts as zero, as D-238 counted them: 10 twins with a on, 18 with a off and 5 in the reference. The read sigma is pooled as the root of the mean square weighted by drift trials, with its 95% interval over 1,000 resamples of twins.

| read | pooled read sigma | 95% interval | median |
|---|---|---|---|
| one-line, a on, true sigma at the factor | 0.673 | 0.514 to 0.825 | 0.402 |
| one-line, a off, true sigma at the factor | 0.558 | 0.388 to 0.708 | 0.253 |
| reference, a off, true sigma the session's read sigma | 0.771 | 0.653 to 0.870 | 0.588 |

The test passes: the reference's pooled read sigma lies inside the 95% interval of the twins' pooled read with a on.

The same over the 29 twins whose three lines all slope up:

| read | pooled read sigma | 95% interval | median |
|---|---|---|---|
| one-line, a on, true sigma at the factor | 0.802 | 0.550 to 1.004 | 0.515 |
| one-line, a off, true sigma at the factor | 0.763 | 0.546 to 0.983 | 0.517 |
| reference, a off, true sigma the session's read sigma | 0.904 | 0.754 to 1.031 | 0.767 |

## a in the twins against a in Chen's sessions

Read from the twins' spikes with a on by step 1's estimator, median over twins and hemispheres with the quartiles, beside the same over Chen's sessions.

| quantity | twins | Chen |
|---|---|---|
| white variance | 0.0154 (0.0117 to 0.0205) | 0.014 (0.0108 to 0.0188) |
| fluctuation's variance | 0.00485 (0.00273 to 0.0135) | 0.00488 (0.00295 to 0.0108) |
| time constant (s) | 0.392 (0.154 to 3.68) | 0.398 (0.21 to 0.949) |
| trial offset's variance | 0.00153 (4.86e-05 to 0.00334) | 0.00128 (0 to 0.00252) |
| share of the one-line steps, lag 1 | 0.0422 (0.0135 to 0.0724) | 0.00972 (0.00279 to 0.0202) |
| share of the one-line steps, lag 4 | 0.047 (0.0209 to 0.0892) | 0.0125 (0.00738 to 0.0305) |
| share of the one-line steps, lag 8 | 0.0502 (0.0218 to 0.0983) | 0.0165 (0.00844 to 0.039) |
