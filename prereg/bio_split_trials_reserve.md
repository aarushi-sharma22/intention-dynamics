# The unseen-trials reserve, its record

Written on 8 December 2026 under D-321 and D-325. Any protocol that uses this reserve, any part of
it, quotes section 3 of this record in full.

## 1. The label

Outcomes never tallied, labels and counts used in bookkeeping (D-325, replacing D-321's "stored,
never analysed"). Every 000363 row of the reserve carries the label in its note.

## 2. What the reserve holds

Three files under `prereg/`, their hashes in `reports/bio/prediction_split/lists.md`:

- `bio_split_trials_reserve.tsv`: Guo 2017 anm00322807's seven sessions, never opened beyond the
  electrode metadata, and Daie 2021's st24 and st42, their counted outcomes in the scout's table
  disclosed (D-321).
- `bio_split_trials_reserve_map_early.tsv` and `bio_split_trials_reserve_map_late.tsv`: 000363's
  6,742 score-half silenced trials outside D-264's scoring, one row a trial with its light site,
  by the session's light protocol, 2,892 early and 3,850 late. With the label on every row one
  file would pass the 1,024 KB limit, so the trials are split by protocol.

The rules of D-321 hold. The reserve is one-way: a trial or animal can move from it to the measure
set by a logged decision, and nothing moves the other way. No part of it is used without its own
protocol and a twin check that reaches the bars.

## 3. What was computed that included 000363's reserve trials

The audit of 8 December 2026 read the code and the committed records and opened no data file.
Files and lines are in `src/intention/bio/data/` and `scripts/bio/`.

1. Labels, events and the split. Every reserve trial's light detection and site label
   (`map2024.py`, lines 106 to 157), each session's early or late protocol from the median time
   from every light event to the next go cue (228 to 244), the lock's split by instructed side and
   site with its halves and the SHA-256 in D-204 (`lock.py`, 200 to 219 and 289 to 301), and each
   trial's epoch and light timing in the processing pass (`map2024.py`, 408 to 428 and 495 to 539).
2. Spikes, stored and counted. Every reserve trial's ALM spikes were assigned to it and stored
   (`read_alm`, 443 to 492), and each session's spike totals went into the spike estimates (247 to
   300). The units recording each trial come from each unit's first and last trial with a spike
   over all trials (`format.py`, 429 to 447), recomputed on every read. Through those spans the
   reserve reaches the 40-unit filter and every fit-half decode, the nuisance tables and D-205,
   D-206, D-209, D-210, D-258, D-259 and D-261, at the edges of units' spans only. Whether any
   reserve trial set a span's end cannot be told without the spikes.
3. Counts. The nuisance tables' silenced trials removed per session. The data card's sessions,
   sizes, raw-field and light tables and its figures d1 and d2, the early 2,892 in the card's own
   tables and all 6,742 in the sections built from the lock build. The split inventory's counts
   (D-317, D-319). D-291's counts by half and site in `docs/bio/unread_inventory.md`, for which no
   committed script was found.
4. The toy v3 twins. `scripts/bio/run_toy_v3_map.py` (lines 85 to 90) counts silenced trials by
   site with no test of the half. Up to 1,375 score-half silenced trials of 22 early model-based
   sessions therefore set the twins' silenced trial numbers in `toy_v3_map_twins.json.gz`, which
   every later toy stage from D-206 to D-211 used. How many passed the filter is not recorded.
5. D-259's SC043 control. Its predicted wrong share, 18.4% (12.8% to 26.4%), is weighted by the
   counts of SC043's 107 score-half light trials by site and side (`scripts/bio/d259_prediction.py`,
   300 to 327), and all 107 are in the reserve. The control's check set that prediction against
   SC043's fit-half undisturbed rate, 17.7%, and never read these trials' outcomes.
6. D-264's scoring path. `scripts/bio/d259_score.py` read outcomes through `lock.listed_outcomes`,
   which then decoded the instructed side, outcome and early lick of every score-half row of a
   session (`map2024.unblinded_outcomes`, 618 to 637). That was 12,943 rows in its 46 sessions, and
   its count tallied the 2,707 it scored. One reserve trial, in sub-456772_ses-20191119T115109, had
   its outcome decoded in memory, never tallied or written. Since D-326 the lock decodes a
   protocol's declared rows alone.
7. Checks only. `format.check` runs on every write and read and only passes or fails.

No outcome of a reserve trial was tallied or written, and no position was decoded on one.

## 4. SC043's 107 trials, marked for D-259

SC043's 107 score-half light trials, in sub-479121_ses-20200923T151145 and
sub-479121_ses-20200925T153348, stay in the reserve, marked for D-259 on their rows. No other
protocol may use them until D-259 is scored or withdrawn by a logged decision (D-325).

## 5. The unnamed trial

One trial of the reserve is not named. It is the score-half silenced trial at right ALM in
sub-456772_ses-20191119T115109 that D-264's filter left out: the lock build holds 15 there and
D-264's record counts 14. Its outcome was decoded in memory by D-264's scoring path, never tallied
or written. Its id is not known. It stays unnamed, and nothing is opened to name it (D-325).
