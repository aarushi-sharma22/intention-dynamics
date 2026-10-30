# Exploratory: production, the cue placing the plan, as a measured curve

Exploratory, on unlocked data, at Aarushi's request of 30 October (D-213). Built by `scripts/bio/engine_production_readout.py` at b3bf527, from Chen's v2 fit of 650ea8e, in 164 s. Undisturbed trials only, each session's drift trials, the undisturbed trials that did not train its decode, run through the grid forward filter over every 50 ms bin from the sample's start to the go cue, from a flat prior at the first bin, with Chen's fitted store as the drift and the session's sigma. Inagaki has no store of its own under this filter, so Chen's store is its drift, as the cross-lab record ran it (D-169), and its sigma is read from its own drift trials. 0 sessions give no sigma or no instrument and are left out under D-123. The decode trains on half of each side's correct trials, so the drift trials hold every error and half the correct trials, and each correct drift trial is weighted by its side's correct trials over its side's correct drift trials, each error by one, so that the weighted trials stand for all of a session's undisturbed trials with a response. Intervals are 95% percentile intervals over 1,000 resamples of sessions.

| dataset | sessions | gap at the go cue | half the gap reached | 90% reached |
|---|---|---|---|---|
| Chen 2021 | 58 | 1.52 | +0.56 s (+0.47 to +0.66) | +1.30 s (+1.15 to +1.42) |
| Inagaki 2019 | 18 | 1.36 | +0.22 s (-0.17 to +0.70) | +1.08 s (+0.38 to +1.69) |

Times are from the delay's start, a negative time falling in the sample, and are the bins' centres interpolated. The gap is the right-instructed mean less the left, in the rescaled coordinate, where the training trials end at +1 and -1. The sample lasts 1.30 s on Chen and 1.15 s on Inagaki, and the delay 1.7 s and 2.0 s.

The coordinate's direction is set from the training trials' activity over the delay's last 600 ms and its scale from their last 100 ms, so the curve reads when activity reaches that direction. A plan held in another direction earlier in the trial would not show in it, and the filter's flat prior at the sample's start holds the first bins near zero until the bins' evidence moves them.

## The posterior's mass on the wrong side

The share of the filter's posterior beyond the store's unstable point at -0.257 from the instructed side, averaged over trials.

| dataset | instructed | at the delay's start | 0.5 s into the delay |
|---|---|---|---|
| Chen 2021 | left | 41.7% (32.9 to 50.1) | 37.1% (29.5 to 44.9) |
| Chen 2021 | right | 41.4% (33.1 to 50.1) | 34.4% (27.5 to 41.8) |
| Inagaki 2019 | left | 41.4% (30.3 to 53.0) | 39.2% (28.7 to 50.0) |
| Inagaki 2019 | right | 37.1% (23.6 to 53.1) | 32.1% (18.8 to 47.8) |

The full curves per side with their intervals are in the run file, `reports/bio/engine/runs/production_readout.json.gz`.
