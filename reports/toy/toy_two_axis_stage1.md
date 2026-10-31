# The two-axis toy, stage 1's first test: does the one-line read inflate through a?

Built by `scripts/bio/run_toy_two_axis.py` at 6151118 under D-235, D-236 and D-239, on 44 of the 58 two-axis twins of Chen's standard-task sessions, their undisturbed trials only. Nothing here is a result about mice. Each twin's true sigma of c is its session's read sigma times 0.451, a is at the shared scale 1.81, and each twin's R knob brings its one-line R to its session's, the reached R over the target 0.996 (0.955 to 1.06) over twins. The reference is each twin with a off and its true sigma its session's read sigma, Chen's read in the toy's own units.

| read | pooled read sigma | 95% interval over twins | median |
|---|---|---|---|
| true sigma of c | 0.771 | | |
| one-line, a on, true sigma at the factor | 0.770 | 0.594 to 0.929 | 0.501 |
| reference, a off, true sigma the read sigma | 0.845 | 0.735 to 0.950 | 0.703 |

The test passes: the reference's pooled read sigma lies inside the 95% interval of the twins' pooled read with a on.

## a in the twins against a in Chen's sessions

Read from the twins' spikes by step 1's estimator, median over twins and hemispheres with the quartiles, beside the same over Chen's sessions.

| quantity | twins | Chen |
|---|---|---|
| white variance | 0.0154 (0.0117 to 0.0205) | 0.014 (0.0108 to 0.0188) |
| fluctuation's variance | 0.00485 (0.00273 to 0.0135) | 0.00488 (0.00295 to 0.0108) |
| time constant (s) | 0.392 (0.154 to 3.68) | 0.398 (0.21 to 0.949) |
| trial offset's variance | 0.00153 (4.86e-05 to 0.00334) | 0.00128 (0 to 0.00252) |
| share of the one-line steps, lag 1 | 0.0422 (0.0135 to 0.0724) | 0.00972 (0.00279 to 0.0202) |
| share of the one-line steps, lag 4 | 0.047 (0.0209 to 0.0892) | 0.0125 (0.00738 to 0.0305) |
| share of the one-line steps, lag 8 | 0.0502 (0.0218 to 0.0983) | 0.0165 (0.00844 to 0.039) |
