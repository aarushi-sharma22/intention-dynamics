# Exploratory: v2's instrument read on Inagaki 2019

Exploratory, as section 10 of prereg-bio1-v2 registers it (D-135), and labelled so because v1 already used Inagaki's held-out trials (D-131). It is a read, not a test, and declares no pass or fail. The sessions, trials and halves are v1's, with v1's inferred light off, and the instrument is v2's as the Chen fit ran it. Run by `scripts/bio/inagaki_v2_exploratory.py` at 328751b in 211 s and written up by `scripts/bio/build_inagaki_v2_exploratory_note.py`.

Of 21 sessions with silenced trials in v1's analysis set, 18 have a sigma. Without one: HI151_061818, HI151_061918, HI152_060718. The first two had none in v1 either. v2's instrument reads sigma from the undisturbed drift trials alone, as the nuisance table does, which gives HI152_060718 none as well, where v1's fit read it from its own fitting bins and found one. The score half holds 466 trials and 5,126 transitions, below the minimum of section 9, 30 sessions and 2,074 scored trials.

## The margins

The store's held-out path log-likelihood less each rival's, summed over the sessions, raw and less the store's effective degrees of freedom over the rival's, the store's 10 against single_well's 6 and cue_driven's 14, with 95% percentile intervals over 1,000 resamples of sessions.

| rival | raw margin | edf difference | penalised margin | clear of zero |
|---|---|---|---|---|
| single_well | 9.8 (-2.9 to 22.9) | 4 | 5.8 (-6.9 to 18.9) | no |
| cue_driven | 11.0 (-5.4 to 28.6) | -4 | 15.0 (-1.4 to 32.6) | no |

## The two counts, read as the toy applied them

The penalised interval clear of zero against every rival: no. Exactly two stable points with one unstable point between them: yes. Binned data on both sides of each stable point: yes. The store's fit holds 2 stable points and 1 unstable, inside the range of -5.02 to 5.25.

| kind | position | from the lower edge | from the upper edge | bins below | bins above |
|---|---|---|---|---|---|
| stable | -1.324 | 3.69 | 6.58 | 9 | 16 |
| unstable | 0.139 | 5.16 | 5.11 | 13 | 12 |
| stable | 1.213 | 6.23 | 4.04 | 15 | 10 |

## By power

| power | sessions | scored trials | transitions | store less single_well | store less cue_driven |
|---|---|---|---|---|---|
| 0.2 mW | 18 | 161 | 1,771 | 1.7 | 0.9 |
| 0.3 mW | 18 | 305 | 3,355 | 8.1 | 10.0 |

## The fit

| shape | edf | log-likelihood on the fitting trials | evaluations | converged |
|---|---|---|---|---|
| store | 10 | -567,626.4 | 374 | yes |
| single_well | 6 | -567,674.7 | 440 | yes |
| cue_driven | 14 | -567,649.0 | 572 | yes |

No outcome of a silenced trial was read. v1's held-out list, whose SHA-256 the run read as `3a705a5ee0debb6a7af9b6a0ce606d97af60b0c69440d003493fa9298dd497e2`, gave the halves.
