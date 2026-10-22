# Review of the preregistration draft and the toy report, 22 October 2026

A read of `prereg/bio_phase1.md` and `reports/toy/toy_mouse_report.md` end to end, once, as a
reviewer who has seen neither, at the request of D-127. Line numbers refer to the versions
read, at commit d7cb48e. Wording and cross-references were fixed in the same change, and
what would change a decision value, an outcome or a rule is listed at the end and left alone.

## 1. Do the numbers point to tables that say what the draft says

Most do. The margins and intervals of the primary test in section 7 (lines 230 to 248) match
the report's table of the primary test (report lines 11 to 21), the switching ceiling of
section 9 (lines 333 to 336) matches the report's opening finding and its ceiling table
(report lines 5 and 29 to 36), and the noise counts of section 8 (lines 315 to 322) match the
noise table (report lines 1218 to 1235). Six did not. Decision 6 (line 38) sent the reader to
the Headline for the light-timing costs, which sit in the error-budget tables (report lines
1000, 1025, 1050 and 1075). The nested margin of 2.0 to 2.4 with true positions (line 226) and
the transition counts of section 9 (lines 337 to 339) were in no report table, because the
table of the primary test gave only the generating model's margin. The ratio threshold of
200 bins (line 309) was cited to the noise section but appears in the ratio table of the
instrument's section (report line 1276). Decision 5 (line 37) gave 3,922 silenced trials and
medians of 37.5 and 15.5 that the cards do not print. Decision 1 (line 33) rests its 1 of 5
undefined slopes at 20 ms on a commit, and no report section or ledger entry holds D-114's
result. The first five are fixed: decisions 6 and the threshold now name the right tables,
the table of the primary test gains a column of transitions and the store's ratio over
single_well with true positions, and decision 5 drops the 3,922 and says the medians are
computed from the cards' sessions tables. Decision 1 is listed below.

## 2. Could a sentence be taken as a claim about mice

Neither document makes one. The report opens by saying it holds none (report line 3), and its
findings name the toy or a toy landscape. The one sentence a reader could misread was the
report's headline (report line 46), which began "The store is the right model on two_wells",
where two_wells is a toy landscape but reads like a dataset. It now begins "On the toy's
two_wells landscape". The draft speaks of real data only as the plan for what will be
measured (lines 244 to 248 and 341 to 346).

## 3. Is section 5 buildable exactly as written

It was not. As written (lines 118 to 188) it left to the implementer which fields hold
Inagaki's power label and Li's silencing code for the split, what to do with trials whose
instructed side is unknown, how the code reads the hash recorded in the draft, how the tests
point the lock at a fixture, and an exemption that inspected the call stack. Section 5 is
rewritten under D-127 and then built from its text alone: the list holds every silenced
trial with no exclusion applied and carries its half as a column, the split groups by the
trials table's `lick_side_instructed`, with `unknown` a group of its own, and by its
`perturbation_label_raw`, the exemption is the import rule with a test that reads every
module under `src/intention`, the hash is read from its line in section 5, the tests point
the lock at a fixture through three module attributes, and a fourth test compares the list
file's hash with section 5. The build follows the text without a further choice. The list
holds 14,012 trials, and its hash is recorded in section 5.

## 4. The paragraph If the store fails

It is in section 7 (lines 250 to 255) and commits us to reporting the primary result as
found, reading the secondary outcomes as planned and changing no setting in section 1. It
did not say what failing means, and it now refers to the pass rule of section 9. Its
sentence "A failure on Inagaki does not reopen any decision before Chen has been scored"
can be read as allowing decisions to be reopened once Chen is scored. Whether that is meant
is a rule and is listed below.

## 5. Is anything there only because of a fault since fixed

Four passages are. In the draft, "Every comparison is scored on every bin" (line 219)
answers the central band of D-116, which a new reader never saw, and the linear decode's
second fit through lags 1 to 4 (lines 319 to 322) answers the reversed D-124. In the report,
the paragraph on the numbers before D-108 (report line 48) and the note on the pre-D-108
figure (report line 979) answer the leak of T-T13. Each was ruled (D-109, D-120, D-125), so
each is listed below and left in place. The causal read of decision 8 (line 40) and the
filtered read's exclusion from the noise estimate (line 306) also came from faults, but they
stand as reasons a new reader can follow.

## Left for a ruling

1. Whether the path score pools a session's power levels is open (lines 257 to 260), and a
   frozen file cannot hold an open question.
2. The ratio threshold of 200 bins is marked not yet fixed (line 309).
3. Whether decisions may be reopened once Chen is scored (line 253).
4. Decision 1's evidence, D-114's pooled test at 20 ms, is in no report section or ledger
   entry. Its records are committed (7f4b3bd and c6db226).
5. The four passages of question 5: keep them, or remove them with a pointer to the ledger.
6. Section 9 gives as the reason for 250 scored trials the 100-cell result, while decision 5
   is 40 units, where the toy cleared zero with 4 sessions, about 200 scored trials (T-T14).
   The value is a ruling (D-118) and is unchanged.
7. Section 1's statuses now read Fixed, at the values of D-115, D-120 and D-127, because the
   status block requires every decision fixed before fitting and the tag freezes the file.
   Approving the pull request approves that.
