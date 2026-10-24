# Review of the v2 preregistration draft and the v2 toy report, 24 October 2026

A read of `prereg/bio_phase1_v2.md` and `reports/toy/toy_v2_report.md` end to end, once, as a
reviewer who has seen neither, with v1's five questions (`docs/bio/2026-10-22_prereg_review.md`).
Line numbers refer to the draft as this pull request leaves it and to the report at 650ea8e.
Wording and cross-references were fixed in the same change. What would change a value, an outcome
or a rule is listed at the end and left alone. Where the draft and the ledger at 650ea8e disagree,
the ledger is the plan until Aarushi rules (D-158), and each place is listed at the end too.

## 1. Do the numbers point to tables that say what the draft says

Most do. The status block's v1 result, a margin of -107.6, -161.3 to -61.9, over single_well and
11.8, -45.8 to 66.5, over cue_driven on 503 trials in 19 sessions, matches the results note (its
lines 3, 15 and 16). Decision 8's 59 standard-task sessions are the card's section Tasks, and the
58 with a sigma the report's section The twins (report line 13), which names the session without
one. Decision 17's push targets and the report's push table agree (report lines 45 to 56). Section
3's table copies the card's section Silencing by site and power, and section 4's table and its
union of 8,137 the card's section Analysis exclusions ruled by Aarushi. Section 5's counts and hash
are D-157's, and the slow test rebuilds the list with that hash. Section 7's margins at 58 twins
are the report's Stage 4 tables (report lines 243 and 266) and section 9's minimum its size curve
and the section What v2 can take from this (report lines 273 to 294). The light off of about 0.93 s
before the go cue in section 7 is derived in the sentence from the card's medians, 1.7 s less 0.004
+ 0.610 + 0.153 s.

Four did not, as first written. Section 8's edf range on the realistic toy, -2 to -10, cited T-T33
and T-T35, which do not state it. It was read from the stage 4 and size-curve records, and the
draft now names them. T-T31 does state the -3 to -9 of the first and monotone toys. Decision 12's
25 bins of at least 20 pairs were cited to the report's Stage 4 section, which does not print
them, and the draft now names `projection.Settings`. Two counts the plan places in the card are not
in it: the score half's count of section 9 and the per-session counts of the delay and decision 5
in section 4. The card gives those two steps only as totals over the undisturbed trials (its
section The reading error R, 0 and 9). The draft takes the score half's counts from
`scripts/bio/count_chen_scored.py`, added in this pull request, and points to the Chen fit's stage
note for the fit half's counts per session. Both are listed below.

## 2. Could a sentence be taken as a claim about mice

No. The draft speaks of Chen only as what will be fitted and scored, and every toy number is named
as the toy's, with its landscape and setting. The status block reports v1's scored result on
Inagaki as a result of the test, not as a finding about the brain. The report opens by saying it
holds no result about mice (report line 3), and its known limits repeat it (report line 302).

## 3. Is section 5 buildable exactly as written

Yes. It was built first, in #158, and the text was then checked against `lock.split` and
`lock.write_v2_list`: the columns and header, the sort, the groups by instructed side with
`unknown` its own, and by site, the seed from the first 8 bytes of the SHA-256 of
`chen2021/session_id` read big-endian, the groups in sorted order, each group's trials in
ascending id put in the generator's permutation order, and the first half rounded down to `fit`.
The text says the site maps one to one onto the silencing code, which holds on all 24,642 listed
trials, so v1's grouping by the raw label would give the same groups. One difference from v1 is
stated in the text: the lock reads the hash from D-157, while v1's lock reads its own section 5.
It is listed below.

## 4. The paragraph If the store fails

It names both counts of the rule, reports the result as found with the raw and penalised margins,
changes no setting and reopens no decision, and sends any later change to a new preregistration.
As first written it dropped v1's last sentence, that a failure on both datasets is the paper's
finding and is reported in full (D-126). It is restored, worded for Chen after Inagaki (line 286).

## 5. Is anything there only because of a fault since fixed

One passage is. Decision 18, no weight w and no entry rule on R (line 68), exists because the
instrument of D-133 and D-136 was replaced by the filter (D-144, D-145). A reader of those rulings
needs to know why the draft holds neither, so it stays, as the plan asks. The status block's
paragraph on why the instrument changed (lines 23 to 34) and section 8's account of the filter's
history (step 5) answer the same replaced instrument, and both stand as reasons a new reader can
follow.

## Left for a ruling

Where the draft and the ledger at 650ea8e disagree. Until a ruling the ledger is the plan.

1. Route B on Chen. Section 7's secondary fits Route B on the primary set's sessions (line 299).
   D-150 makes Route B a second instrument on the toy sessions it was fitted on, "and Route B is
   fitted on nothing new".
2. The share of monotone cells. Section 10 reports it on Chen's training trials (line 405). D-147
   says that since the monotone toy failed, the rule is not adopted and "the Chen check does not
   run".
3. The recovery endpoint and endpoint bimodality on the score half (lines 307 and 311). v1 read the
   recovery endpoint on every fit-half silenced trial with a light off (v1's Amendment 1, item 16,
   D-129). Bimodality reads correct trials, and a score-half silenced trial's outcome reaches only
   the exempt function of section 5, so on the score half it would be computed inside scoring.
4. Numbering. The plan cites D-149 for the pass rule, which the ledger holds as D-152, D-149 being
   the realistic toy's flat wells. It cites D-137 for Chen's blinding at load, which the ledger
   holds as loader rule CH2 from Aarushi's ruling of 22 October on #136, with no decision row,
   D-137 being CE5 to CE8. The draft cites the ledger's numbers.
5. Smoothing. The plan and D-148 say the three shapes share the same knots and smoothing. The fits
   are unpenalised, as the toy ran them, so there is no smoothing to share, and decision 14 says
   unpenalised.

What is new in the draft and in no ruling, each of which adds an outcome or fixes how one is read.

6. The reversed-task sessions as a secondary test of a plan-set well against a cue-set well (line
   304). The card leaves to this preregistration whether reversed sessions enter any set. How the
   instrument reads them, which side a well is read against in each reversed task, is not yet
   defined, and section 1 must hold every decision before the tag.
7. The per-hemisphere read in section 10 (line 401).
8. Lifetime under a shared landscape (line 314). v1 timed first passage per session on that
   session's own store (D-89). v2 has one store and a sigma per session, and the draft times it on
   the shared drift with each session's sigma.
9. Where the hash is read. The v2 lock reads D-157, and section 5 records the same hash. v1's lock
   read its preregistration's section 5. Whether the v2 lock should read section 5 after the tag is
   a choice of implementation that changes no value.
10. Early licks. Chen holds no lick time apart from the outcome, so under Aarushi's ruling of 24
    October no D-159 was recorded and the trials are kept. The draft states it (line 81), and
    nothing in the decision log does.

What would change a value.

11. The scored count. 179 of the score half's silenced trials have a delay other than 1.7 s and
    leave by the delay step, while no undisturbed trial does. The files do not say why their delay
    differs. The count of 4,867 assumes the step stands.
12. The source of section 9's count. The plan asks for it from the card, which holds no v2 score
    half. If it should come from the card, the card gains a v2 section.
13. The per-session test. The plan gives v1's T-T14 as the reason there is none, and the draft
    reads it as T-T14's path test needing 4 sessions at 40 cells, with v2's 30 twins beside it. v1's
    own section 11 gave D-113's switching result as its reason.
14. The order of the review questions. The draft follows the plan's order, the bootstrap rule
    first. The correspondence draft puts the penalty first, where D-156 placed the edf note. The
    subjects are unchanged.

## The rulings of 24 October and the revision

Aarushi ruled on the draft the same day (D-159, D-160, D-161). Line numbers above refer to the
first version, e6858c3. The revision applies the rulings as follows.

- Item 1, Route B: moved from section 7 to section 10, on the ten standard-task sessions with the
  lowest R, named there, after scoring, for the landscape only under its v1 settings, with a
  compute estimate before it starts (D-159, amending D-150).
- Item 2, the share of monotone cells: removed, and D-147 stands (D-161).
- Item 3: the recovery endpoint is read on the fit half, and bimodality on undisturbed correct
  trials only. Neither reads a trial of the score half (D-161).
- Item 4, numbering: the draft already used D-152 and CH2, and the ruling keeps them (D-161).
- Item 5, smoothing: "same smoothing" replaces "unpenalised" in decision 14 (D-161).
- Item 6, the reversed-task secondary: now decision 19 (D-160), with each task's scored count
  against the minimum in section 7, where the reversed contingency and the reversed tactile
  stimulus tasks are marked below it.
- Item 11, the delay: the rule stands, T-C20 records the 179 trials and that the files give no
  reason, and 4,867 stands (D-161).

Items 7, 8, 9, 10, 12, 13 and 14 had no ruling and stand as the draft gives them.

### Found while applying the rulings

15. No stimulus field. D-160 indexes one version of cue_driven by the physical cue as the file's
    stimulus field gives it. Chen's files store no pole position per trial (T-C21). Decision 19
    reads it from the instructed lick through the session's task, `obj.task`, with the paper's
    mapping, quoted in T-C21, which stays open until this reading is confirmed.
16. The reversed tactile stimulus task. By the paper's words its contingency is the standard
    task's, so its two versions coincide trial by trial, as in standard sessions, and its margin is
    zero by construction. Its 21 sessions still enter the pooled margin, as zeros. Whether they stay
    in the pooled figure is open.
17. Where the two versions are fitted. Fitted within one task, the two would give the same
    likelihood, since there the cue's mapping to the lick is fixed and the two versions only
    relabel the same split of the trials. Decision 19 fits them once on the primary set, where they
    coincide, and scores both on the reversed sessions. This reading of D-160 is the draft's.
18. The coordinate. Each session's decoded position is rescaled so that its training trials end
    at +1 on lick right and -1 on lick left (decision 9), so the coordinate is set by the
    instructed lick at the delay's end. The secondary reads where the recovery goes in that
    coordinate, which bears on what a margin for the lick-indexed version can show.
19. Route B's stopping. The ruling names Route B's v1 settings as the grid of 16, C held out and
    the CPU. The draft adds D-98's stopping rule as part of them.
20. The paper's Figure 3 legend gives 6, 14 and 30 sessions for the three reversed tasks, and its
    Methods 14, 21 and 41. The files match the Methods (T-C21).

## The rulings for the tag

Aarushi ruled on the revised draft the same day (D-162, D-163), and the draft applies them.

- T-C21 is confirmed, and the reversed tactile stimulus task leaves the reversed-task
  secondary's pooled figure, keeping its row marked identical by construction, margin zero. The
  pooled figure is the fully reversed and reversed contingency tasks, 54 sessions and 4,917
  scored trials, at or above the minimum. Fitting both versions on the standard set stands, and
  the coordinate point is a limit in section 10 (D-162). Items 15 to 18 above are closed.
- Route B drops D-98's stopping rule and runs for 200 epochs, the cap every v1 Route B fit ran
  under, as D-99's seed check ran with the stop hook off (D-162). Item 19 is closed.
- The pass rule stands as the toy applied it, exactly two stable points and one unstable point
  between them, and section 7 now says so with the function that applies it (D-163). A reading
  that would judge a fit with more than two stable points on the two that qualify was put forward
  after the Chen fit half's store was seen to hold three. It was not adopted, since it would have
  changed the rule after that result and did not say which two count when all three have binned
  data on both sides. The three stable points are recorded in section 7 as seen before the tag.

Two points from this round.

21. The commit. The ruling dates the third stable point to 64a72c3, which is the draft's
    revision. The fit ran at 650ea8e, and section 7 and D-162 give that commit.
22. Route B's decisions. D-92 to D-103, which section 10 cites for Route B's settings, are
    recorded on the branch of #115 and are not in the decision log on main. Section 10 says so.
    Merging that branch, or copying the rows, would put them on main before the tag.

Item 22 is closed. D-92 to D-103 and the ledger entries they cite, T-T04 to T-T10, were copied
onto main verbatim in #165 (e6ccc7f), and every decision and ledger entry the draft cites, 49 and
21, resolves on main. Section 10 no longer says the rows are elsewhere.
