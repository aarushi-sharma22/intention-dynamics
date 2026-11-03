# The MAP nuisance table, DANDI 000363

Built at commit d15a5b0 by `scripts/bio/build_map2024_nuisance.py` (D-203). One row per processed session, from the fit half's undisturbed correct and incorrect trials only, each cut 1.85 s back from its go cue, computed as the v2 nuisance table computes Chen's (`intention.bio.fit.reading`). The units are ALM by D-203, motor cortex on the ALM probes. The score half's outcomes are locked at load, and no silenced trial is read. 48 of 122 sessions give a sigma. Across them the medians are: units recording a trial 67.5, R 1.16, sigma 1.65, k - k_blur 0.172, correct share 0.849.

| session | mouse | protocol | ALM units | left share | trials | units recording | sample (s) | R | sigma | k - k_blur | correct | failure |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sub-456772_ses-20191119T115109 | SC038 | late | 42 | 1 | 127 | 42 | 0.65 | 3.78 | 0.541 | -0.147 | 0.858 |  |
| sub-456772_ses-20191119T130822 | SC038 | late | 34 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-456772_ses-20191120T115527 | SC038 | late | 117 | 1 | 120 | 117 | 0.65 | 0.787 | 0.516 | 0.0441 | 0.925 |  |
| sub-456772_ses-20191120T130334 | SC038 | late | 71 | 1 | 113 | 71 | 0.65 | 1.23 | 1.15 | 0.456 | 0.805 |  |
| sub-456772_ses-20191121T113844 | SC038 | late | 21 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-456772_ses-20191121T124405 | SC038 | late | 23 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-456772_ses-20191122T134226 | SC038 | late | 59 | 0 | 148 | 59 | 0.65 | 0.847 | 0.824 | 0.278 | 0.851 |  |
| sub-456772_ses-20191122T144855 | SC038 | late | 95 | 0 | 93 | 95 | 0.65 | 0.814 | 0.95 | -0.862 | 0.839 |  |
| sub-456772_ses-20191123T135013 | SC038 | late | 67 | 1 | 128 | 67 | 0.65 | 1.75 | 1.34 | 0.855 | 0.898 |  |
| sub-456772_ses-20191123T145127 | SC038 | late | 47 | 1 | 197 | 47 | 0.65 | 1.22 | 1.04 | 0.67 | 0.832 |  |
| sub-456773_ses-20191002T143533 | SC030 | late | 31 | 0.839 | 0 | none | none | none | none | none | none | too few trials |
| sub-456773_ses-20191003T153548 | SC030 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-456773_ses-20191004T143720 | SC030 | late | 31 | 0.71 | 0 | none | none | none | none | none | none | too few trials |
| sub-456773_ses-20191005T142316 | SC030 | late | 30 | 0.733 | 0 | none | none | none | none | none | none | too few trials |
| sub-456774_ses-20191021T142044 | SC031 | late | 48 | 0.833 | 100 | 48 | 0.65 | 2.47 | none | -0.0359 | 0.84 | noise |
| sub-456774_ses-20191022T133136 | SC031 | late | 85 | 1 | 71 | 85 | 0.65 | 0.729 | none | 0.0225 | 0.873 | noise |
| sub-456774_ses-20191023T142402 | SC031 | late | 24 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-460432_ses-20191217T123303 | SC032 | late | 64 | 1 | 31 | 64 | 0.65 | 0.682 | 1.14 | 0.395 | 0.839 |  |
| sub-460432_ses-20191218T111453 | SC032 | late | 22 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-460432_ses-20191219T134919 | SC032 | late | 27 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-460432_ses-20191220T140433 | SC032 | late | 9 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-460434_ses-20191112T114755 | SC033 | late | 112 | 1 | 77 | 112 | 0.65 | 0.746 | 1.98 | 0.224 | 0.87 |  |
| sub-460434_ses-20191113T135640 | SC033 | late | 53 | 1 | 94 | 53 | 0.65 | 4.4 | 3.63 | 0.339 | 0.777 |  |
| sub-460434_ses-20191114T142520 | SC033 | late | 18 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-460434_ses-20191115T135939 | SC033 | late | 14 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-460436_ses-20200107T111633 | SC035 | late | 81 | 1 | 177 | 81 | 0.65 | 1.28 | 1.14 | 0.126 | 0.915 |  |
| sub-460436_ses-20200108T105741 | SC035 | late | 15 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-460436_ses-20200109T111437 | SC035 | late | 81 | 0 | 146 | 81 | 0.65 | 3.76 | 5.24 | 0.958 | 0.884 |  |
| sub-460436_ses-20200110T142717 | SC035 | late | 48 | 0 | 150 | 48 | 0.65 | 1.88 | 0.88 | 0.11 | 0.92 |  |
| sub-479121_ses-20200921T162104 | SC043 | late | 30 | 0.1 | 0 | none | none | none | none | none | none | too few trials |
| sub-479121_ses-20200922T135318 | SC043 | late | 15 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-479121_ses-20200923T151145 | SC043 | late | 77 | 0.688 | 160 | 77 | 0.65 | 0.406 | 1.18 | 0.595 | 0.85 |  |
| sub-479121_ses-20200924T134307 | SC043 | late | 17 | 0.706 | 0 | none | none | none | none | none | none | too few trials |
| sub-479121_ses-20200925T153348 | SC043 | late | 51 | 0.51 | 105 | 51 | 0.65 | 7.1 | 3.52 | 0.57 | 0.781 |  |
| sub-479121_ses-20200928T141416 | SC043 | late | 27 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-479149_ses-20201210T113111 | SC045 | late | 24 | 0.917 | 0 | none | none | none | none | none | none | too few trials |
| sub-479149_ses-20201216T120333 | SC045 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-479149_ses-20201217T120512 | SC045 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-479149_ses-20201218T113815 | SC045 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480133_ses-20201225T114244 | SC048 | late | 19 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-480133_ses-20201226T121710 | SC048 | late | 55 | 1 | 156 | 55 | 0.65 | 0.997 | 1.71 | -0.0459 | 0.628 |  |
| sub-480133_ses-20201230T112558 | SC048 | late | 81 | 0.247 | 115 | 81 | 0.65 | 2.18 | 1.8 | 0.36 | 0.765 |  |
| sub-480133_ses-20201231T114638 | SC048 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480133_ses-20210101T123136 | SC048 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480133_ses-20210103T133044 | SC048 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480133_ses-20210104T131503 | SC048 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480134_ses-20210106T125834 | SC049 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480134_ses-20210107T120825 | SC049 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480134_ses-20210108T135220 | SC049 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480134_ses-20210110T134005 | SC049 | late | 132 | 0.47 | 164 | 132 | 0.65 | 1.02 | 2.53 | 0.504 | 0.604 |  |
| sub-480134_ses-20210111T122809 | SC049 | late | 196 | 0.602 | 148 | 196 | 0.65 | 0.169 | 2.35 | 1.32 | 0.628 |  |
| sub-480134_ses-20210112T130202 | SC049 | late | 28 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-480134_ses-20210113T125455 | SC049 | late | 129 | 0.38 | 179 | 129 | 0.65 | 1.38 | 2.75 | 0.506 | 0.693 |  |
| sub-480135_ses-20210225T155426 | SC050 | late | 109 | 0.615 | 179 | 109 | 0.65 | 26.4 | 10.4 | -2.68 | 0.587 |  |
| sub-480135_ses-20210226T161028 | SC050 | late | 70 | 0.871 | 167 | 70 | 0.65 | 1.61 | 2.14 | 0.671 | 0.641 |  |
| sub-480135_ses-20210227T131716 | SC050 | late | 138 | 0.674 | 157 | 138 | 0.65 | 0.937 | 2.48 | 0.217 | 0.682 |  |
| sub-480135_ses-20210301T144130 | SC050 | late | 100 | 0.55 | 178 | 100 | 0.65 | 1.17 | 3.97 | 0.548 | 0.742 |  |
| sub-480135_ses-20210302T140243 | SC050 | late | 65 | 0.4 | 170 | 65 | 0.65 | 2.96 | 1.44 | -0.199 | 0.7 |  |
| sub-480135_ses-20210303T161010 | SC050 | late | 59 | 0.831 | 129 | 59 | 0.65 | 4.37 | 3.84 | 0.0635 | 0.69 |  |
| sub-480135_ses-20210304T163309 | SC050 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480927_ses-20210218T122535 | SC053 | late | 9 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-480927_ses-20210219T132453 | SC053 | late | 2 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-480927_ses-20210220T124834 | SC053 | late | 7 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-480927_ses-20210221T130859 | SC053 | late | 73 | 1 | 122 | 73 | 0.65 | 0.226 | 0.628 | -0.138 | 0.877 |  |
| sub-480927_ses-20210222T130313 | SC053 | late | 11 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-480927_ses-20210223T135753 | SC053 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480927_ses-20210224T133042 | SC053 | late | 28 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-480927_ses-20210225T115002 | SC053 | late | 53 | 0 | 156 | 53 | 0.65 | 1.99 | 1.73 | -0.227 | 0.904 |  |
| sub-480927_ses-20210226T133429 | SC053 | late | 27 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-480927_ses-20210228T131818 | SC053 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480928_ses-20210121T153333 | SC052 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480928_ses-20210122T131850 | SC052 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480928_ses-20210123T132015 | SC052 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-480928_ses-20210125T124258 | SC052 | late | 27 | 0.444 | 0 | none | none | none | none | none | none | too few trials |
| sub-480928_ses-20210126T134951 | SC052 | late | 44 | 1 | 120 | 44 | 0.65 | 0.319 | 0.49 | -0.366 | 0.758 |  |
| sub-480928_ses-20210127T140737 | SC052 | late | 96 | 0.771 | 90 | 96 | 0.65 | 0.917 | 1.02 | 0.474 | 0.822 |  |
| sub-480928_ses-20210128T133949 | SC052 | late | 84 | 0.488 | 119 | 84 | 0.65 | 0.491 | 0.813 | -0.169 | 0.664 |  |
| sub-480928_ses-20210129T132207 | SC052 | late | 54 | 0.537 | 90 | 54 | 0.65 | 0.726 | 1.28 | 0.439 | 0.722 |  |
| sub-480928_ses-20210130T135022 | SC052 | late | 100 | 0.32 | 74 | 100 | 0.65 | 4.57 | none | -0.221 | 0.77 | noise |
| sub-484672_ses-20210318T171131 | SC061 | late | 5 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484672_ses-20210319T144211 | SC061 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-484672_ses-20210321T131204 | SC061 | late | 19 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484672_ses-20210322T122309 | SC061 | late | 30 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484672_ses-20210323T121231 | SC061 | late | 37 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484672_ses-20210324T143423 | SC061 | late | 49 | 0 | 158 | 49 | 0.65 | 4.46 | 1.89 | -1.25 | 0.823 |  |
| sub-484673_ses-20210427T145157 | SC064 | late | 29 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484673_ses-20210428T133442 | SC064 | late | 47 | 1 | 161 | 47 | 0.65 | 0.446 | 0.694 | -0.172 | 0.969 |  |
| sub-484673_ses-20210429T131158 | SC064 | late | 57 | 1 | 164 | 57 | 0.65 | 1.06 | 1.34 | 0.868 | 0.963 |  |
| sub-484673_ses-20210430T132651 | SC064 | late | 21 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484673_ses-20210504T121957 | SC064 | late | 74 | 0 | 195 | 74 | 0.65 | 0.794 | 1.58 | -0.353 | 0.877 |  |
| sub-484673_ses-20210505T131153 | SC064 | late | 23 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484673_ses-20210506T134206 | SC064 | late | 28 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484673_ses-20210507T135524 | SC064 | late | 35 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484673_ses-20210508T132858 | SC064 | late | 106 | 0 | 202 | 106 | 0.65 | 0.63 | 1.96 | 0.377 | 0.96 |  |
| sub-484674_ses-20210504T155124 | SC065 | late | 30 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484674_ses-20210505T170309 | SC065 | late | 27 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484674_ses-20210506T174036 | SC065 | late | 73 | 0 | 136 | 73 | 0.65 | 0.577 | 0.24 | 0.0068 | 0.978 |  |
| sub-484674_ses-20210507T172825 | SC065 | late | 0 | none | 0 | none | none | none | none | none | none | too few trials |
| sub-484674_ses-20210509T131820 | SC065 | late | 34 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484674_ses-20210510T162815 | SC065 | late | 11 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484674_ses-20210511T140555 | SC065 | late | 3 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484674_ses-20210513T120445 | SC065 | late | 31 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484674_ses-20210514T111526 | SC065 | late | 9 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484675_ses-20210318T122039 | SC060 | late | 4 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484675_ses-20210319T121514 | SC060 | late | 1 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484675_ses-20210320T130513 | SC060 | late | 6 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484675_ses-20210322T164725 | SC060 | late | 11 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484675_ses-20210323T164459 | SC060 | late | 45 | 0 | 142 | 45 | 0.65 | 1.15 | 3.02 | 0.0955 | 0.775 |  |
| sub-484675_ses-20210324T182545 | SC060 | late | 39 | 0.103 | 0 | none | none | none | none | none | none | too few trials |
| sub-484676_ses-20210413T112028 | SC066 | late | 68 | 1 | 165 | 68 | 0.65 | 0.534 | 0.716 | -0.0947 | 0.952 |  |
| sub-484676_ses-20210414T121243 | SC066 | late | 52 | 1 | 172 | 52 | 0.65 | 0.657 | 0.88 | -0.0858 | 0.884 |  |
| sub-484676_ses-20210415T121842 | SC066 | late | 56 | 1 | 170 | 56 | 0.65 | 0.811 | 1.15 | 0.0483 | 0.929 |  |
| sub-484676_ses-20210416T140326 | SC066 | late | 105 | 1 | 212 | 105 | 0.65 | 3.59 | 5 | 0.0477 | 0.887 |  |
| sub-484676_ses-20210419T130102 | SC066 | late | 46 | 0 | 169 | 46 | 0.65 | 2.36 | 5.77 | 0.617 | 0.852 |  |
| sub-484676_ses-20210420T130906 | SC066 | late | 53 | 0 | 148 | 53 | 0.65 | 3.47 | 3.4 | -0.419 | 0.878 |  |
| sub-484676_ses-20210421T141806 | SC066 | late | 73 | 0 | 176 | 73 | 0.65 | 1.22 | 2.06 | 0.229 | 0.869 |  |
| sub-484677_ses-20210413T150250 | SC067 | late | 3 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484677_ses-20210414T153241 | SC067 | late | 65 | 1 | 148 | 65 | 0.65 | 1.57 | 2.86 | -0.751 | 0.872 |  |
| sub-484677_ses-20210415T161621 | SC067 | late | 31 | 1 | 0 | none | none | none | none | none | none | too few trials |
| sub-484677_ses-20210418T132006 | SC067 | late | 40 | 0 | 205 | 40 | 0.65 | 2.05 | 3.55 | 1.02 | 0.849 |  |
| sub-484677_ses-20210419T161140 | SC067 | late | 30 | 0 | 0 | none | none | none | none | none | none | too few trials |
| sub-484677_ses-20210420T170516 | SC067 | late | 12 | 0 | 0 | none | none | none | none | none | none | too few trials |
