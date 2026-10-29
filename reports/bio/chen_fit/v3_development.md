# Development readings for v3 on Chen's fit half

Development readings, not results, at Aarushi's request of 29 October (D-199, `docs/bio/phase1_v3_design.md` section 6). Built by `scripts/bio/chen_v3_development.py` at a5bfa18, on the 58 standard-task sessions with a sigma in the v2 fit of 650ea8e. Each session's coding direction is Route A's, built from the training half of its undisturbed correct trials, and trials are projected on it with no per-trial decode. A trial's endpoint is the projection's mean over the last 100 ms of the delay, normalised so that the session's undisturbed correct drift trials have their right median at 1 and their left median at 0. The silenced trials are the fit half's, read through the lock as the v2 fit read them. No score-half trial is binned and no silenced trial's outcome is read. 0 fit-half trials whose light was still on in the last 100 ms are left out.

## Claim A, two peaks against one

Inagaki's statistic (preprint, Extended Data Fig. 9g): the share of endpoints in a bin about 0.5 against the mean of the shares in bins about 0 and 1, with p the share of 1,000 hierarchical bootstrap iterations, sessions and then trials, in which the middle share is the higher. A low p reads as two peaks. The bins' width is not stated in the text read, so two widths are shown. v1's middle share, between 0.25 and 0.75, is beside them with its interval over 1,000 resamples of sessions.

| set | sessions | endpoints | middle share, 0.25 to 0.75 | width 0.1: at 0, 0.5, 1 | p | width 0.2: at 0, 0.5, 1 | p |
|---|---|---|---|---|---|---|---|
| undisturbed drift trials | 58 | 8118 | 23.9% (22.4% to 25.3%) | 5.7%, 4.2%, 5.8% | 0.000 | 10.4%, 9.3%, 11.2% | 0.023 |
| silenced, fit half, every site | 58 | 4763 | 28.3% (26.2% to 30.5%) | 5.0%, 5.7%, 4.6% | 0.908 | 9.9%, 11.1%, 10.1% | 0.864 |
| silenced, fit half, alm_left | 58 | 1543 | 25.7% (23.3% to 28.3%) | 6.2%, 4.7%, 4.7% | 0.215 | 10.7%, 9.5%, 11.1% | 0.167 |
| silenced, fit half, alm_right | 58 | 1645 | 24.3% (21.9% to 26.9%) | 4.4%, 5.3%, 5.0% | 0.715 | 9.6%, 10.2%, 10.6% | 0.525 |
| silenced, fit half, alm_both | 58 | 1575 | 35.0% (31.1% to 38.5%) | 4.6%, 7.0%, 3.9% | 0.994 | 9.5%, 13.6%, 8.6% | 0.999 |

## Claim C, recovery and flips

Per site and instructed side, the silenced endpoints' median less the undisturbed drift trials' median, in the normalised units where the two sides' medians are 1 apart, and the flip share, the share of endpoints on the other side of 0.5 from the instructed side, with the undisturbed drift trials' flip share beside it. Intervals are over 1,000 resamples of sessions. Chen gives one power per site in a session, so the conditions are the sites.

| site | powers (mW) | instructed | silenced trials | median shift | flip share, silenced | flip share, undisturbed |
|---|---|---|---|---|---|---|
| alm_left | 4.4 | right | 781 | -0.056 (-0.126 to +0.014) | 31.4% (25.9% to 36.8%) | 27.3% (24.6% to 29.8%) |
| alm_left | 4.4 | left | 762 | +0.066 (-0.008 to +0.118) | 31.0% (26.0% to 35.9%) | 28.3% (25.2% to 31.4%) |
| alm_right | 4.4 | right | 819 | +0.036 (-0.018 to +0.091) | 24.2% (20.2% to 28.4%) | 27.3% (24.6% to 29.8%) |
| alm_right | 4.4 | left | 826 | +0.012 (-0.041 to +0.079) | 29.2% (24.3% to 34.1%) | 28.3% (25.2% to 31.4%) |
| alm_both | 13.7 | right | 809 | -0.208 (-0.277 to -0.128) | 37.0% (31.8% to 42.7%) | 27.3% (24.6% to 29.8%) |
| alm_both | 13.7 | left | 766 | +0.187 (+0.098 to +0.276) | 37.2% (30.8% to 43.8%) | 28.3% (25.2% to 31.4%) |

These readings set no threshold. T3-A2 and T3-C1 set them on the toy, and the pilot phase may finalise only the settings the design lists (D-199).
