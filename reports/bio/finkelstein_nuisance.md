# The Finkelstein nuisance table, ALM sessions

Built at commit 23fd682 by `scripts/bio/build_finkelstein_nuisance.py` (D-173, #202). One row per ALM session, from its plain trials only, each cut 2.85 s back from its go cue, computed as the v2 nuisance table computes Chen's (`intention.bio.fit.reading`). vS1 sessions are left out, and no blinded trial's outcome is read. Decision 5's 40 units per trial applies, as the data card applies it (D-176). Each session's median first-lick latency after the go cue, on its responded plain trials, is the time the toy reads its side (D-174).

72 ALM sessions, 49 with a sigma. Without one: sub-353936_ses-20170519 (too few trials), sub-353936_ses-20170612 (noise), sub-353938_ses-20170615 (too few trials), sub-353938_ses-20170618 (too few trials), sub-353938_ses-20170619 (too few trials), sub-353938_ses-20170621 (too few trials), sub-353938_ses-20170622 (too few trials), sub-353938_ses-20170626 (too few trials), sub-359855_ses-20161221 (too few trials), sub-359855_ses-20161222 (too few trials), sub-359856_ses-20170222 (too few trials), sub-359856_ses-20170301 (too few trials), sub-359856_ses-20170303 (too few trials), sub-365938_ses-20171017 (too few trials), sub-365938_ses-20171020 (too few trials), sub-365938_ses-20171021 (too few trials), sub-365938_ses-20171027 (too few trials), sub-365939_ses-20171019 (too few trials), sub-365939_ses-20171021 (too few trials), sub-365942_ses-20170708 (noise), sub-365942_ses-20170720 (too few trials), sub-365943_ses-20170712 (too few trials), sub-365943_ses-20170713 (too few trials). The middle half of k - k_blur over those with a sigma is -0.065 to 0.632 per second, the band the twins' pull is read against. Their plain trials are 87.3% correct on average over sessions, beside the toy's kept memory.

| session | area | units recording | trials | correct | training | R | sigma | k - k_blur | first lick (s) |
|---|---|---|---|---|---|---|---|---|---|
| sub-353936_ses-20170519 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-353936_ses-20170608 | ALM left | 98 | 226 | 0.867 | 98 | 0.203 | 0.646 | -0.171 | 0.479 |
| sub-353936_ses-20170609 | ALM left | 69 | 188 | 0.931 | 88 | 0.631 | 1.1 | 0.157 | 0.387 |
| sub-353936_ses-20170610 | ALM left | 119 | 113 | 0.858 | 48 | 0.56 | 0.722 | 0.209 | 0.537 |
| sub-353936_ses-20170611 | ALM left | 59 | 81 | 0.765 | 31 | 0.636 | 0.695 | 0.871 | 0.433 |
| sub-353936_ses-20170612 | ALM left | 122 | 76 | 0.842 | 32 | 1.23 | none | 0.709 | 0.33 |
| sub-353936_ses-20170617 | ALM right | 103 | 95 | 0.789 | 38 | 2.17 | 2.14 | 0.443 | 0.406 |
| sub-353936_ses-20170618 | ALM right | 43 | 113 | 0.85 | 48 | 1.35 | 1.6 | 0.558 | 0.409 |
| sub-353936_ses-20170619 | ALM right | 100 | 97 | 0.835 | 41 | 2.55 | 1.37 | -0.237 | 0.343 |
| sub-353938_ses-20170612 | ALM left | 55 | 137 | 0.65 | 44 | 0.14 | 0.914 | 0.298 | 0.228 |
| sub-353938_ses-20170614 | ALM left | 51 | 59 | 0.881 | 26 | 0.633 | 1.35 | 0.317 | 0.274 |
| sub-353938_ses-20170615 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-353938_ses-20170616 | ALM left | 92 | 78 | 0.821 | 32 | 0.103 | 0.764 | 0.148 | 0.211 |
| sub-353938_ses-20170617 | ALM left | 42 | 77 | 0.831 | 32 | 0.472 | 0.231 | 0.149 | 0.282 |
| sub-353938_ses-20170618 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-353938_ses-20170619 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-353938_ses-20170621 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-353938_ses-20170622 | ALM right | none | 0 | none | none | none | none | none | none |
| sub-353938_ses-20170623 | ALM right | 47 | 38 | 0.842 | 16 | 0.293 | 0.873 | -1.34 | 0.258 |
| sub-353938_ses-20170624 | ALM right | 56 | 100 | 0.86 | 44 | 0.148 | 0.726 | 0.00408 | 0.219 |
| sub-353938_ses-20170625 | ALM right | 63 | 80 | 0.85 | 34 | 0.138 | 0.771 | 0.458 | 0.215 |
| sub-353938_ses-20170626 | ALM right | none | 0 | none | none | none | none | none | none |
| sub-353939_ses-20170112 | ALM left | 49 | 45 | 0.933 | 21 | 1.08 | 0.621 | 1.3 | 0.248 |
| sub-353939_ses-20170113 | ALM left | 68 | 34 | 0.971 | 16 | 1.47 | 1.23 | -0.853 | 0.196 |
| sub-353939_ses-20170114 | ALM left | 52 | 80 | 0.85 | 34 | 0.159 | 0.347 | -0.0858 | 0.135 |
| sub-353939_ses-20170115 | ALM left | 42 | 25 | 0.92 | 11 | 0.223 | 0.376 | 0.353 | 0.264 |
| sub-353939_ses-20170116 | ALM left | 50 | 60 | 0.917 | 27 | 0.173 | 0.682 | 0.288 | 0.209 |
| sub-359855_ses-20161220 | ALM left | 52 | 80 | 0.85 | 34 | 1.21 | 1.3 | 0.996 | 0.143 |
| sub-359855_ses-20161221 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-359855_ses-20161222 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-359856_ses-20170218 | ALM left | 40 | 56 | 0.875 | 24 | 1.96 | 2.3 | 0.998 | 0.24 |
| sub-359856_ses-20170219 | ALM left | 61 | 68 | 0.912 | 31 | 0.207 | 0.502 | -0.0654 | 0.315 |
| sub-359856_ses-20170220 | ALM left | 57 | 66 | 0.833 | 27 | 0.311 | 0.56 | 0.453 | 0.294 |
| sub-359856_ses-20170221 | ALM left | 43 | 29 | 1 | 14 | 0.514 | 1.24 | 1.84 | 0.402 |
| sub-359856_ses-20170222 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-359856_ses-20170223 | ALM left | 41 | 26 | 1 | 13 | 0.315 | 0.333 | 0.72 | 0.177 |
| sub-359856_ses-20170224 | ALM left | 61 | 56 | 0.982 | 28 | 0.618 | 1.49 | -0.142 | 0.257 |
| sub-359856_ses-20170227 | ALM right | 84 | 62 | 0.968 | 30 | 0.356 | 1.51 | 0.795 | 0.199 |
| sub-359856_ses-20170228 | ALM right | 68 | 59 | 1 | 29 | 0.57 | 1.76 | -0.0722 | 0.166 |
| sub-359856_ses-20170301 | ALM right | none | 0 | none | none | none | none | none | none |
| sub-359856_ses-20170302 | ALM right | 45 | 34 | 0.971 | 17 | 0.172 | 0.987 | 0.56 | 0.188 |
| sub-359856_ses-20170303 | ALM right | none | 0 | none | none | none | none | none | none |
| sub-365938_ses-20171017 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-365938_ses-20171019 | ALM left | 40 | 46 | 0.848 | 20 | 1.52 | 0.842 | 1.08 | 0.36 |
| sub-365938_ses-20171020 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-365938_ses-20171021 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-365938_ses-20171024 | ALM right | 68 | 111 | 0.703 | 39 | 5.32 | 1.72 | -0.000893 | 0.328 |
| sub-365938_ses-20171025 | ALM right | 50 | 92 | 0.761 | 36 | 2.66 | 1.2 | 0.231 | 0.246 |
| sub-365938_ses-20171027 | ALM right | none | 5 | none | none | none | none | none | none |
| sub-365939_ses-20171017 | ALM left | 43 | 68 | 0.75 | 25 | 2.26 | 0.541 | 0.573 | 0.344 |
| sub-365939_ses-20171018 | ALM left | 61 | 111 | 0.811 | 45 | 0.349 | 0.732 | 0.75 | 0.331 |
| sub-365939_ses-20171019 | ALM left | none | 1 | none | none | none | none | none | none |
| sub-365939_ses-20171020 | ALM left | 43 | 60 | 0.783 | 23 | 0.795 | 3.82 | 1.22 | 0.341 |
| sub-365939_ses-20171021 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-365942_ses-20170708 | ALM left | 63 | 59 | 0.949 | 28 | 0.689 | none | -1.37 | 0.333 |
| sub-365942_ses-20170709 | ALM left | 73.5 | 72 | 0.903 | 33 | 0.721 | 1.1 | 0.611 | 0.289 |
| sub-365942_ses-20170710 | ALM left | 98 | 99 | 0.949 | 48 | 0.463 | 1.11 | 0.553 | 0.308 |
| sub-365942_ses-20170711 | ALM left | 67.5 | 58 | 0.948 | 27 | 0.842 | 0.321 | 0.19 | 0.266 |
| sub-365942_ses-20170712 | ALM left | 63 | 41 | 0.951 | 20 | 0.482 | 0.65 | -0.00695 | 0.327 |
| sub-365942_ses-20170713 | ALM left | 97 | 42 | 0.929 | 20 | 0.354 | 0.611 | 0.434 | 0.459 |
| sub-365942_ses-20170714 | ALM left | 113 | 48 | 0.958 | 24 | 0.475 | 0.407 | -0.241 | 0.308 |
| sub-365942_ses-20170715 | ALM left | 74 | 55 | 0.873 | 24 | 0.495 | 0.687 | -0.349 | 0.168 |
| sub-365942_ses-20170717 | ALM right | 80 | 80 | 0.912 | 36 | 0.731 | 1.28 | 0.696 | 0.284 |
| sub-365942_ses-20170718 | ALM right | 58 | 60 | 0.917 | 28 | 1.09 | 0.795 | -0.863 | 0.301 |
| sub-365942_ses-20170719 | ALM right | 58 | 53 | 0.925 | 24 | 1.78 | 0.53 | 0.632 | 0.325 |
| sub-365942_ses-20170720 | ALM right | none | 0 | none | none | none | none | none | none |
| sub-365943_ses-20170708 | ALM left | 61 | 37 | 0.622 | 12 | 0.752 | 0.534 | 2.84 | 0.116 |
| sub-365943_ses-20170711 | ALM left | 49.5 | 36 | 0.75 | 13 | 2.71 | 1.03 | -0.216 | 0.255 |
| sub-365943_ses-20170712 | ALM left | none | 17 | none | none | none | none | none | none |
| sub-365943_ses-20170713 | ALM left | none | 0 | none | none | none | none | none | none |
| sub-365943_ses-20170719 | ALM right | 61 | 46 | 0.957 | 22 | 0.642 | 1.29 | 0.0635 | 0.38 |
| sub-365943_ses-20170720 | ALM right | 42 | 24 | 0.917 | 12 | 0.319 | 0.542 | -1.17 | 0.307 |
