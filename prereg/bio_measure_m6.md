# M6, the mouse measurement, its record

Status: partly read (D-390 item 7). M6 draws on Li 2016 whole, and Li's undisturbed trials were
read once for the own-choice share (below). No other action on M6 is taken now.

Opened on 8 December 2026 under D-331 to carry a note into M6's protocol. M6 is not drafted. It
draws only on the measure set (D-313, D-328), Li 2016 whole among it (D-320). Its protocol is
written into this record when it is drafted, and the note below stays in it.

## Note on loading the processed files (D-331)

Inagaki 2019 and Li 2016 are locked by the v1 list (`prereg/bio_phase1_heldout.tsv`), and their
processed files keep every trial's outcome fields in clear. Any read of one of their sessions
loads the whole trials table into memory, outcomes included, before any row is selected. The
lock's ordinary read (`format.read_session`) then replaces the listed trials' outcome fields with
`locked`, and its scoring function (`lock.listed_outcomes`, D-326) reads only the declared rows'
outcome fields from that table. No code can load fewer rows than the file holds. So for these two
datasets the rule of D-326, rows selected by the declared list before any outcome field is
decoded, holds for what is read from the table, not for what is loaded. MAP, Chen and Finkelstein
decode from their raw files at the declared rows alone. M6's protocol states this wherever it
reads Inagaki or Li.

## Li 2016's undisturbed trials (D-389 item 1)

Whether M6 uses them, in one line: as written, yes, since M6 draws on the measure set with Li 2016
whole (D-320), and those trials were read once for the own-choice share in the goal test's first
phase 3 run, disclosed in `docs/bio/2026-12-08_d319_exposure_unseen_twins.md`.
