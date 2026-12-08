# D-313's step 4, the Li 2016 restoration measurement, its record

Opened on 8 December 2026 under D-331 to carry a note into step 4. Step 4 has not started. It is
a scout of Li 2016 for a restoration measurement, then its protocol after Aarushi reads the scout
(D-313), with Li 2016 whole in the measure set (D-320) and the restoration twin redone inside it
with restoration planted at full, partial and none (D-322). Its scout and protocol are written
into this record, and the note below stays in it.

## Note on loading the processed files (D-331)

Inagaki 2019 and Li 2016 are locked by the v1 list (`prereg/bio_phase1_heldout.tsv`), and their
processed files keep every trial's outcome fields in clear. Any read of one of their sessions
loads the whole trials table into memory, outcomes included, before any row is selected. The
lock's ordinary read (`format.read_session`) then replaces the listed trials' outcome fields with
`locked`, and its scoring function (`lock.listed_outcomes`, D-326) reads only the declared rows'
outcome fields from that table. No code can load fewer rows than the file holds. So for these two
datasets the rule of D-326, rows selected by the declared list before any outcome field is
decoded, holds for what is read from the table, not for what is loaded. MAP, Chen and Finkelstein
decode from their raw files at the declared rows alone. Step 4's scout and protocol state this
wherever they read Li.
