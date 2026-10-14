# Data card: <dataset title>

Use this template for every dataset. `scripts/bio/build_data_cards.py` writes the card
from the processed sessions, the raw files and a curated spec in
`reports/data_cards/sources/<dataset>.yaml`. Do not edit a generated card by hand. Edit
the spec or the builder and rebuild.

Rules for every card:

- Every count, duration, rate or range comes from a file that was opened, and the card
  names that file.
- A value that cannot be determined is written as "not determinable from the files", with
  the reason.
- Nothing is filled in from the paper, a preprint or memory. A paper's value may be quoted
  for comparison, labelled as the paper's value and with its source.
- Every derived quantity gives its formula.
- Inferred meanings are marked inferred.
- British spelling, no em dashes and no semicolons.

The header lists the citation, the DOI, the licence, the download date and the person who
downloaded the data, the number of raw files in the manifest, and how the card was built.

## 1. The experiment

One paragraph in plain English that describes the task as the files reveal it. Then one
timeline figure of a trial: sample period, delay, go cue and response window, with the
silencing window drawn where its timing is recoverable. Mark every duration with the
value measured from the files and the number of trials it was measured over.

## 2. The data dictionary

Every field in the raw files: its type, its units, its meaning as far as it can be
determined, an example value, and whether the meaning is documented by the authors or
inferred. List the other files in the archive and what each holds. This is the most
important section.

## 3. The sessions table

One row per session: session id, mouse id, date, number of units, number of trials,
correct and incorrect counts by lick side, early-lick count, no-response count, silenced
trial count, silencing conditions present, delay lengths present, and recording
hemisphere where stated. Below it, the number of sessions with at least 5, 10, 15 and 20
units recorded together.

## 4. One session in detail

The first twenty trial records of one session, as a table, with every column shown.

## 5. Figures

(a) A spike raster of one undisturbed trial, all units. (b) The trial-averaged firing
rate of one unit on lick-left and lick-right correct trials, with the delay shaded, the
unit chosen by a stated display rule and the bin width marked display only. (c) A
histogram of units per session. (d) A histogram of silenced trials per session, and,
where timing is recoverable, a plot of silencing onset and duration per trial. Every
caption names the session and the file it came from.

## 6. What is missing or ambiguous

A list. Each item links to its entry in `docs/bio/traps.md`.

## 7. Glossary

Every technical term the card uses, in plain English.
