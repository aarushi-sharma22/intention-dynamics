# Bio Phase 1 v3: the design

Written on 29 October 2026 under D-199, on the local branch feat/v3-design. It is a design and not
a preregistration. Nothing in it is registered, and the v3 draft follows the toy runs it names
(D-199). Every number points at a table that exists or names the toy run of section 7 that will
produce it. A pass rule or threshold marked proposed is a setting put forward here and not ruled.
Nothing registered on Chen, Inagaki or Finkelstein is touched, and no held-out trial is read.

## 1. Why v3

v1 scored Inagaki and failed, the instrument blind at Inagaki's blur. The store's margin over
single_well was -107.6, interval -161.3 to -61.9, on 503 scored trials in 19 sessions (D-130,
D-131, `reports/bio/inagaki_fit/results_note.md`).

v2 scored Chen and failed on both parts of one rule (D-165, `reports/bio/chen_fit/results_note.md`).
The store's penalised margin was 155.9 (47.2 to 264.3) over single_well and 5.4 (-115.2 to 117.9)
over cue_driven, so it was not clear of zero against every rival as D-153 asked. Its fitted drift
held three stable points, at -1.51, 1.49 and 3.51, and two unstable points, at -0.257 and 2.897,
where the rule asked for exactly two stable points with one unstable point between them (D-152,
D-163). The third stable point was seen on the fit half before the tag. A reading that judged the
fit on the two qualifying points was put forward then and not adopted, since it would have changed
the rule after that result (D-163).

On the toy the picture was different. At 58 twins the store beat cue_driven by 347.8 (254.6 to
438.4) on the two_wells truth, its fit holding two stable points. The toy did produce a third stable
point, on the line control: line's margin was clear of zero at 58 and 133 twins, and its fit held
three stable points and two unstable ones, which is what failed it (T-T33).

v2's rule tied the claims together, so one pass needed every rival beaten and an exact count at
once. v3 changes four things (D-199).

1. One claim, one test. The store's four claims, A to D below, are registered separately, each with
   its own pass rule. The result is a table of which claim passed on which dataset, and no rule ties
   claims together.
2. Two ways where it can be. Each claim is tested model-based, through the path likelihood of the
   grid forward filter, and pooled, along the coding direction with no per-trial decode, as Inagaki
   2019 tested discrete attractors. Both are registered.
3. A declared pilot phase. A dataset's fit-half positions are development data. Rules are finalised
   on them with each change recorded, and only then the tag. Outcomes and the score half are never
   part of it (section 3).
4. Powered before registered. No test is registered until the toy, built at the dataset's measured
   blur, noise, units and trials, separates the model from its rival at the dataset's size
   (section 7).

## 2. The data a registered test may score

By Aarushi's answer, a registered v3 test scores only on data no test has scored (D-199).

| dataset | what has been read | role in v3 |
|---|---|---|
| Inagaki 2019 | v1 scored its held-out silenced trials (D-131). The error rate against delay on its 34 random-delay sessions was read (D-197, D-198). | development readings only |
| Chen 2021 | v2 scored its held-out silenced trials and the reversed-task comparison (D-165). Its plain error trials' endpoints were read (D-196). | development readings only |
| Finkelstein 2021 | The lock was built (D-188) and the draft was not tagged (D-196). Its fit half and its plain trials were read, the plain error trials among them (D-194). Its score half of distractor trials has never been read. | its score half may be scored |
| Guo 2017 | nothing | may be scored if its scout says yes (`docs/bio/scouting_guo2017.md`) |
| Gao 2018 | nothing | may be scored if its scout says yes (`docs/bio/scouting_gao2018.md`) |
| Li 2016 | Decision 5 leaves 101 trials with 40 or more units recording, in one session (`reports/bio/inagaki_fit/fit_note.md`). | none for a position-based test |

The reason is Claim A's model-based rule below. It is the reading D-163 declined, and under it
Chen's scored fit would pass. Chen's reversed-task comparison was also scored at D-165, and
Inagaki's error slope against delay was read in D-197 and D-198. Chen and Inagaki appear in the v3
table as development readings, labelled so, and never as a pass or a fail.

## 3. The pilot phase

On a dataset chosen for scoring, in this order:

1. The held-out lock is built before anything is fitted, as D-157 and D-188 built theirs. Open
   item 1 of section 9 asks that it hold the score half's undisturbed outcomes too.
2. The fit half's positions are development data. The settings each test below lists as the pilot's
   are finalised on them, each change recorded as a decision row with its reason.
3. No locked outcome and no score-half trial enters the pilot. A pilot reading that would need one
   is not made. B2 and D1 read outcomes, so they have no pilot reading on the scored dataset, and
   their settings are fixed on the toy and on the development readings.
4. Then the draft on the v2 pattern, one section per claim, its read-through, and the tag.

## 4. The four claims and their tests

### Claim A, more than one resting state along the plan axis

#### A1, model-based

| item | A1 |
|---|---|
| compares | the store against single_well, by path likelihood through the grid forward filter on per-trial decoded positions, the v2 instrument with v2's penalty (D-144, D-148) |
| data | the score half's silenced trials of a dataset whose scout says yes for the model-based tests |
| toy run | T3-A1 (section 7) |
| pass rule | The penalised margin's 95% interval over 1,000 resamples of sessions lies wholly above zero. The fitted store holds at least two stable points with an unstable point between them, each stable point with binned data on both sides (D-155), the two on opposite sides of the hill. Further fixed points are reported with their distance from the range's edge, and one within a bin of the edge does not count. This replaces v2's exactly two and every rival (D-152, D-153, D-163). The count rule is finalised on T3-A1 so that the line control fails before anything is registered (D-199). |
| the pilot may finalise | the spline's range, knots and smoothing, the entry of sessions without a sigma (D-123), and the count's edge clause with the bin it measures by |
| development reading | Chen under v2, scored: 155.9 (47.2 to 264.3) over single_well, stable points at -1.51 and 1.49 with the unstable point at -0.257 between them, and a third at 3.51, 0.53 from the range's upper edge with 23 populated bins below it and 2 above (`reports/bio/chen_fit/results_note.md`). It was read under a rule changed after it, so it is not a pass (D-163, D-199). |

#### A2, pooled

| item | A2 |
|---|---|
| compares | two peaks against one in the distribution of silenced trials' endpoints along the coding direction, pooled over sessions, with no per-trial decode |
| data | the score half's silenced trials of a dataset whose scout says yes for the pooled tests, with the analysis set's exclusions applied as v2 applied them. The endpoint is a position, not an outcome. Correct and incorrect trials are pooled, as Inagaki pooled them (S-I1, Extended Data Fig. 9g). |
| statistic | Inagaki 2019's own (S-I1, Extended Data Fig. 9g). Endpoints are normalised per session so that the medians of the two sides' undisturbed trials sit at 1 and 0. The proportion of trials at the middle, 0.5, is set against the mean proportion at the two endpoints, 0 and 1, with a hierarchical bootstrap of 1,000 iterations. The p-value is "the chance that proportion of trials at the middle of two endpoints (Projection to CD = 0.5) are higher than the mean proportion of trials at the endpoints", and "Low p value indicates bimodal distribution". v1's endpoint split, the share of endpoints between 0.25 and 0.75, is the same idea read as one share (`reports/bio/stage2_inagaki_reproduction.md`). |
| toy run | T3-A2 sets the width of the bins at 0, 0.5 and 1, which the preprint's text does not state, and the threshold on p, so that single_well and line fail at the dataset's size while two_wells passes. cue_driven gives two peaks too, one about each side's centre, so A2 does not separate the store from cue_driven. Claim B carries that. |
| pass rule | proposed: p below the threshold T3-A2 sets, and at most 0.05 |
| the pilot may finalise | the endpoint window, the last 100 ms of the delay unless the fit half shows the light's offset reaching into it, the trials the normalisation uses, and whether endpoints are single trials or averages (section 9, item 3) |
| development reading | On undisturbed correct trials the share between 0.25 and 0.75 is 0.207 on Inagaki (`reports/bio/stage2_inagaki_reproduction.md`) and 0.175 on Chen (`reports/bio/chen_fit/results_note.md`, Bimodality). Chen's fit-half silenced trials are read in section 6. |

### Claim B, the state follows the plan and not the cue

#### B1, model-based

| item | B1 |
|---|---|
| compares | a lick-indexed well against a cue-indexed well, the two versions of cue_driven in v2's reversed-task secondary (D-160), promoted to a registered test with its own pass rule |
| data | sessions where the cue and the lick differ, in a dataset no test has scored. Among the datasets named only Chen has them, and Chen is scored (D-165), so B1 has no data to register on unless a scout finds such sessions (section 9, item 2). |
| toy run | T3-B1, twins with the cue and the lick dissociated, under two_wells indexed by the plan and cue_driven indexed by the cue |
| pass rule | proposed: the lick-indexed less cue-indexed margin's 95% interval over 1,000 resamples of sessions lies wholly above zero, on a scored count at or above the minimum T3-B1 sets |
| the pilot may finalise | how each trial's cue is read from the files, as T-C21 read it on Chen |
| development reading | Chen under v2, scored as a descriptive secondary: 957.9 (687.6 to 1,316.7) pooled over the fully reversed and reversed contingency tasks, 54 sessions and 4,917 scored trials, with the reversed tactile stimulus task at 0.0 by construction (`reports/bio/chen_fit/results_note.md`, The reversed-task secondary) |

#### B2, pooled

| item | B2 |
|---|---|
| compares | on plain error trials, the share of endpoints on the lick's side against the share on the instruction's side |
| data | the score half's plain error trials of a dataset no test has scored. It reads outcomes, so it needs the lock of section 9, item 1. |
| prediction | the decomposition (D-196). With a the share of correct trials whose endpoint reads the side, an error trial's endpoint lands on the lick's side with probability a p + (1 - a)(1 - p), where p is the share of error trials whose plan switched. A store whose errors are all switches predicts a, and a state that follows the cue predicts 1 - a. T3-B2 sets how p is predicted from the fitted store. |
| toy run | T3-B2, twins whose errors come from the store's switches and from other causes at the decomposition's share |
| pass rule | proposed: the share on the lick's side has its 95% interval over sessions wholly above one half, and so above the share on the instruction's side, with the decomposition's prediction reported beside it |
| the pilot may finalise | nothing that reads an error trial. The endpoint window and the coordinate follow A2's. |
| development reading | Finkelstein: 57.2% (50.4% to 63.8%) of 493 plain incorrect trials, against 84.5% of correct trials, p = 0.60 (D-194, `reports/bio/finkelstein_fit/plain_errors.md`). Chen: 59.1% (55.9% to 62.4%) of 2,385, against 81.0%, p = 0.65 (`reports/bio/chen_fit/exploratory_plan_coordinate.md`). The arithmetic is in the Known limits of `prereg/bio_phase1_finkelstein.md`. |

### Claim C, a push past the margin flips and a push short of it recovers to one of the two states

#### C1, pooled

| item | C1 |
|---|---|
| compares | First, recovery. Per site and power, the silenced trials' normalised endpoints are set against the undisturbed trials', as Inagaki found that "Endpoints of activity along CD were discrete for both perturbed and unperturbed trials with peaks at identical locations" (S-I1, Results, Fig. 6g and h), against a continuum, under which the endpoints stay where the push left them. Second, the flip share, the share of silenced trials whose endpoint lies on the other side of 0.5 from its instructed side, rising over conditions in the order the fitted store predicts. |
| data | the score half's silenced trials of a dataset whose scout says yes for the pooled tests, at more than one site or power, positions only |
| statistic | For recovery, per condition and instructed side, the silenced endpoints' median less the undisturbed median, as Fig. 6h set the medians side by side, with A2's test on the silenced endpoints. For the flip share, the rank correlation over conditions between the observed flip share and the flip share C2's fit-half prediction gives each condition. |
| toy run | T3-C1, with line as the continuum truth beside two_wells, single_well and cue_driven, under the dataset's sites and powers |
| pass rule | proposed: every condition's median shift within a tolerance T3-C1 sets, with A2's test passing on the silenced endpoints, and the rank correlation's 95% interval over sessions wholly above zero |
| the pilot may finalise | the grouping of conditions by site and power, the endpoint window and the normalisation |
| development reading | Chen's fit half is read in section 6. Chen's recovery times on the fit half, from the end of full power to the first bin at 80% of the undisturbed selectivity, are 0.407 s at left ALM, 0.310 s at right ALM and 0.505 s at both, with 54 of 57, 57 of 58 and 38 of 58 sessions recovering (`reports/bio/chen_fit/results_note.md`). |

#### C2, model-based

| item | C2 |
|---|---|
| compares | the engine's flip share by site and power, predicted from the fit half with each trial's start drawn from the filter's posterior, against the score half's observed flip share, the design of the Finkelstein secondary (D-185, D-188) |
| data | the score half's silenced trials of a dataset whose scout says yes for the model-based tests. The observed flip is the lick against the instruction, an outcome read only at scoring. |
| toy run | T3-C2, which must also show that the light-off control holds (section 9, item 4) |
| pass rule | proposed: a light-off control as a gate, as D-169 set one, then the observed flip share inside the prediction's 95% interval in every condition at or above a minimum count T3-C2 sets |
| the pilot may finalise | the push's calibration from published behaviour (D-141) and the window the start is drawn in |
| development reading | The cross-lab prediction from Chen to Inagaki, exploratory, under spec version 2. With posterior starts every model failed the light-off gate, the store at 44.46% (43.66 to 45.16) against Inagaki's 13.82%. With starts at the plan's stable points the store held the gate, 16.25% (12.23 to 19.88), and missed, 34.46% (28.44 to 40.60) against 20.62% (D-169, `reports/bio/crosslab/exploratory_prediction_v2.md`). |

### Claim D, errors grow with the delay at the rate the lifetime sets

#### D1, behavioural

| item | D1 |
|---|---|
| compares | on sessions with more than one delay, each session's own slope of its error rate against delay, pooled as D-198 pooled it, against the slope a static store at the fitted lifetime predicts, from 1 - 2^(-d / lifetime). The slope is compared and not the level, which errors made for other reasons offset (D-196, D-198). |
| data | a dataset with more than one delay that no test has read. Inagaki's random-delay sessions were read in D-197 and D-198, so D1 has no data to register on unless a scout finds such sessions (section 9, item 2). Where the lifetime comes from another dataset, D1 is registered as a cross-dataset prediction, with the lifetime fixed before the tag. It reads outcomes, so it needs the lock of section 9, item 1. |
| toy run | T3-D, which sets the power to tell the predicted slope from that of a store with half or twice the lifetime, and from no store, at the dataset's size |
| pass rule | proposed: the predicted slope inside the observed within-session slope's 95% interval, with T3-D showing that at the dataset's size the interval excludes the alternatives' slopes |
| the pilot may finalise | nothing that reads an outcome. The session set and the delays are read from the trial types. |
| development reading | Inagaki's 34 random-delay sessions, exploratory: 1.83 points per second within session (0.88 to 2.75) against 2.38 (1.85 to 3.31) at Chen's lifetime of 27.7 s (19.5 to 36.0), and 2.72 pooled (1.69 to 3.61) against 2.38 (1.85 to 3.30) (D-198, `reports/bio/exploratory_delay_errors.md`, `reports/bio/chen_fit/exploratory_lifetime.md`) |

## 5. Units per trial

| dataset | units recording a trial | source |
|---|---|---|
| Chen 2021 | 127 | the Chen card's count, as section 3 of `docs/bio/scouting_finkelstein2021.md` gives it |
| Inagaki 2019 | 48 | the same |
| Finkelstein 2021 | 45.3 across areas with multi-units, by the authors. 106 on S5's right ALM session by the Chen card's count, 41 without multi-units | the same |
| Guo 2017 | from its scout | `docs/bio/scouting_guo2017.md` |
| Gao 2018 | from its scout | `docs/bio/scouting_gao2018.md` |

The model-based tests decode a position on every trial, and v1's instrument was blind at Inagaki's
blur with 48 units recording a trial (D-131). The pooled tests read the coding direction's
projection pooled over trials and need fewer units, so each scout gives its two verdicts apart.

## 6. The development run on Chen

Planned and not run. On Chen's standard-task sessions, the fit half and the undisturbed trials,
positions only: A2's statistic on the fit half's silenced trials by site and power and on the
undisturbed trials, and C1's two statistics by site and power. Never the score half and never a
silenced trial's outcome. The script is `scripts/bio/chen_v3_development.py` and the report
`reports/bio/chen_fit/v3_development.md`, labelled as development readings and not results. It runs
after the scouts, as D-199 orders, so that the pilot phase has a real reading of each statistic
before T3-A2 and T3-C1 set its threshold.

## 7. The toy runs

All on the v2 pattern. The twins copy the chosen dataset at its measured blur, noise, units and
trials, measured on its fit half's undisturbed trials as the nuisance table measured Chen and
Inagaki (D-134, D-139, D-143). Chen's fitted store is the two_wells truth (D-183), and single_well,
cue_driven and line are the controls (D-199). Size curves run on nested draws (D-181). The compute
estimate comes first, and runs go three at once.

| run | what it sets | truths |
|---|---|---|
| T3-A1 | A1's power at the dataset's size, and the count rule so that line fails | two_wells, single_well, cue_driven, line |
| T3-A2 | A2's bins and its threshold on p | the same four |
| T3-B1 | B1's minimum scored count, if a dataset has the sessions | two_wells indexed by the plan, cue_driven indexed by the cue |
| T3-B2 | how p is predicted from the fitted store, and B2's power | two_wells with errors from other causes at the decomposition's share, and cue_driven |
| T3-C1 | C1's tolerance and its power | the four, under the dataset's sites and powers |
| T3-C2 | C2's light-off gate on the toy and its minimum count per condition | two_wells and the three controls |
| T3-D | D1's power against half and twice the lifetime and no store, if a dataset has more than one delay | two_wells at Chen's lifetime and the alternatives |

Each run takes a T-number in the toy ledger when it runs.

## 8. Order

As D-199 sets it. First, D-199 and this design. Second, the two scouts, Guo 2017 and Gao 2018, one
session of each downloaded. Third, the Chen development readings of section 6. Fourth, the toy for
whichever dataset its scout passes, after Aarushi reads the scouts. Fifth, the v3 draft on the v2
pattern, one section per claim with the pilot phase declared, not before the toy.

## 9. Open for Aarushi

1. The lock for a scored dataset. B2 and D1 read undisturbed outcomes, which v2's lock did not hold,
   since D-157 named the silenced trials only. The coding direction is trained on undisturbed
   correct trials (v2 decision 2), so those outcomes are already seen when the instrument is built.
   Proposal: the fit and score halves split every trial, the coding direction and tuning curves are
   trained on the fit half's correct trials only, and the lock holds every score-half outcome, plain
   and silenced.
2. B1 and D1 have no unscored data among the datasets named, unless a scout finds sessions with the
   cue and the lick dissociated or with more than one delay. If none does, the v3 table carries them
   as development readings only.
3. Single trials or averages. To study funnelling, Inagaki averaged 15 neighbouring trajectories,
   rank-ordered by their activity 1.3 s before the go cue (S-I1, Results). The text read does not
   say whether the endpoint distributions of Fig. 5c and 6g used the averages. Averaging neighbours
   ranked by an earlier activity can sharpen the peaks. Proposal: single trials, with T3-A2
   reporting both.
4. C2's starts. Posterior starts failed the light-off gate for every model in the cross-lab
   prediction (D-169). C2 keeps them as the brief states, with the gate first, and T3-C2 must show
   the gate holding on the toy before C2 is registered.
5. The pass rules and thresholds marked proposed are settings and not ruled.

## Sources

- S-I1. Inagaki, Fontolan, Romani and Svoboda, "Discrete attractor dynamics underlying selective
  persistent activity in frontal cortex", bioRxiv 10.1101/203448, version 3 of 16 October 2017,
  its full text read from bioRxiv's XML. The published paper, Nature 566, 212 (2019), is not in
  PubMed Central, and its Methods were not read. The quotes above are from the preprint and were
  checked against it.
