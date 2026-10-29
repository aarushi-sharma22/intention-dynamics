# The MAP nuisance table, DANDI 000363

Built at commit 48213fb by `scripts/bio/build_map2024_nuisance.py` (D-203). One row per processed session, from the fit half's undisturbed correct and incorrect trials only, each cut 1.85 s back from its go cue, computed as the v2 nuisance table computes Chen's (`intention.bio.fit.reading`). The units are ALM by D-203, motor cortex on the ALM probes. The score half's outcomes are locked at load, and no silenced trial is read. 28 of 46 sessions give a sigma. Across them the medians are: units recording a trial 73, R 0.794, sigma 1.23, k - k_blur 0.274, correct share 0.836.

| session | mouse | protocol | ALM units | left share | trials | units recording | sample (s) | R | sigma | k - k_blur | correct | failure |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sub-440956_ses-20190207T120657 | SC015 | early | 91 | 0.56 | 109 | 91 | 0.65 | 1.08 | 2.83 | -0.144 | 0.606 |  |
| sub-440956_ses-20190208T133600 | SC015 | early | 83 | 0.602 | 55 | 83 | 0.65 | 1.23 | 1.71 | 0.419 | 0.909 |  |
| sub-440956_ses-20190209T150135 | SC015 | early | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-440956_ses-20190210T155629 | SC015 | early | 75 | 0.36 | 67 | 75 | 0.65 | 0.274 | 0.788 | 0.294 | 0.91 |  |
| sub-440957_ses-20190211T143614 | SC016 | early | 107 | 0.57 | 217 | 107 | 0.65 | 0.317 | 1.11 | 0.555 | 0.829 |  |
| sub-440957_ses-20190212T153751 | SC016 | early | 152 | 0.52 | 218 | 152 | 0.65 | 0.155 | 1.15 | -0.234 | 0.89 |  |
| sub-440957_ses-20190213T145027 | SC016 | early | 44 | 0 | 197 | 44 | 0.65 | 0.903 | 1.04 | 0.752 | 0.843 |  |
| sub-440957_ses-20190214T144611 | SC016 | early | 37 | 0.811 | 0 | none | none | none | none | none | none | too few trials |
| sub-440958_ses-20190213T115547 | SC017 | early | 34 | 0.471 | 0 | none | none | none | none | none | none | too few trials |
| sub-440958_ses-20190214T123412 | SC017 | early | 52 | 0.154 | 202 | 52 | 0.65 | 2.11 | 1.1 | -0.131 | 0.851 |  |
| sub-440958_ses-20190215T141028 | SC017 | early | 89 | 0.281 | 176 | 89 | 0.65 | 0.649 | 1.38 | 0.38 | 0.852 |  |
| sub-440958_ses-20190216T162508 | SC017 | early | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-440958_ses-20190217T154414 | SC017 | early | 79 | 0.392 | 197 | 79 | 0.65 | 0.184 | 0.769 | -0.0328 | 0.812 |  |
| sub-440959_ses-20190219T121506 | SC011 | early | 2 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-440959_ses-20190220T134256 | SC011 | early | 3 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-440959_ses-20190221T140717 | SC011 | early | 45 | 1 | 131 | 45 | 0.65 | 2.04 | 2.42 | 1.02 | 0.687 |  |
| sub-440959_ses-20190223T173853 | SC011 | early | 47 | 0.0638 | 140 | 47 | 0.65 | 22.5 | 1.96 | 1.17 | 0.714 |  |
| sub-440959_ses-20190224T133648 | SC011 | early | 48 | 0 | 145 | 48 | 0.65 | 1.82 | 0.242 | 0.167 | 0.772 |  |
| sub-440959_ses-20190225T142613 | SC011 | early | 44 | 0 | 169 | 44 | 0.65 | 4.5 | 1.31 | 0.939 | 0.799 |  |
| sub-440959_ses-20190226T140636 | SC011 | early | 14 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-441666_ses-20190513T144253 | SC013 | early | 47 | 0.83 | 97 | 47 | 0.65 | 0.799 | 0.828 | 0.795 | 0.66 |  |
| sub-441666_ses-20190514T154424 | SC013 | early | 57 | 0.877 | 98 | 57 | 0.65 | 0.167 | 0.498 | -0.181 | 0.898 |  |
| sub-441666_ses-20190515T153723 | SC013 | early | 50 | 0.7 | 206 | 50 | 0.65 | 0.887 | 0.726 | 0.237 | 0.83 |  |
| sub-441666_ses-20190516T152922 | SC013 | early | 78 | 0.372 | 149 | 78 | 0.65 | 0.561 | 0.972 | 0.307 | 0.859 |  |
| sub-441666_ses-20190517T150543 | SC013 | early | 42 | 0.405 | 230 | 42 | 0.65 | 0.789 | 1.21 | -0.0416 | 0.843 |  |
| sub-442571_ses-20190227T134351 | SC022 | early | 47 | 0.787 | 154 | 47 | 0.65 | 0.824 | 1.52 | -0.549 | 0.773 |  |
| sub-442571_ses-20190228T140832 | SC022 | early | 83 | 0.904 | 149 | 83 | 0.65 | 0.495 | 1.5 | 0.171 | 0.933 |  |
| sub-442571_ses-20190301T140324 | SC022 | early | 90 | 0.722 | 105 | 90 | 0.65 | 0.57 | 1.36 | -0.0925 | 0.895 |  |
| sub-442571_ses-20190302T150148 | SC022 | early | 82 | 0.451 | 170 | 82 | 0.65 | 1.76 | 3.41 | -0.0743 | 0.929 |  |
| sub-442571_ses-20190303T144606 | SC022 | early | 53 | 0.604 | 244 | 53 | 0.65 | 0.698 | 0.796 | 0.282 | 0.914 |  |
| sub-449141_ses-20190530T173316 | SC023 | early | 98 | 0.612 | 187 | 98 | 0.65 | 0.39 | 0.908 | 0.266 | 0.615 |  |
| sub-449141_ses-20190531T161406 | SC023 | early | 71 | 0.592 | 250 | 71 | 0.65 | 2.12 | 1.38 | 0.425 | 0.668 |  |
| sub-449141_ses-20190601T175411 | SC023 | early | 97 | 0.67 | 223 | 97 | 0.65 | 0.526 | 1.29 | 0.18 | 0.816 |  |
| sub-449141_ses-20190602T155210 | SC023 | early | 71 | 0.69 | 234 | 71 | 0.65 | 0.347 | 1.26 | 0.627 | 0.735 |  |
| sub-449141_ses-20190603T160047 | SC023 | early | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-449141_ses-20190604T152447 | SC023 | early | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-455219_ses-20190805T152117 | SC026 | early | 12 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-455219_ses-20190806T143015 | SC026 | early | 34 | 0.647 | 0 | none | none | none | none | none | none | too few trials |
| sub-455219_ses-20190807T134913 | SC026 | early | 79 | 0.354 | 364 | 79 | 0.65 | 1.02 | 1.29 | 0.546 | 0.846 |  |
| sub-455219_ses-20190808T140448 | SC026 | early | 82 | 0.61 | 263 | 82 | 0.65 | 2.29 | none | 0.559 | 0.84 | noise |
| sub-455220_ses-20190729T145044 | SC027 | early | 8 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-455220_ses-20190730T154125 | SC027 | early | 18 | 0.389 | 0 | none | none | none | none | none | none | too few trials |
| sub-455220_ses-20190731T151805 | SC027 | early | 36 | 0.333 | 0 | none | none | none | none | none | none | too few trials |
| sub-455220_ses-20190801T135056 | SC027 | early | 24 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-455220_ses-20190803T150200 | SC027 | early | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-455220_ses-20190804T152922 | SC027 | early | 0 | none | 0 | none | none | none | none | none | none | too few trials |
