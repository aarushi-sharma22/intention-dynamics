# The mouse v1 engine's prediction scorecard

`mouse_v1_scorecard.pdf` is one landscape A4 page, built by `scripts/bio/build_mouse_scorecard.py`
from records on main at 4bef077. Nothing on it is computed. Every number is typed from a record and
tied to an exact snippet of that record, listed by row in `provenance.json`, and the build stops if
a snippet is missing at that commit or a printed number is in none of its row's snippets.

The page has fourteen rows: 2 hits, 11 misses, and the lifetime misfit flagged as a discrepancy,
the plan read from the recordings lasting about 5.8 s (4.6 to 7.8) while the mice behave as though
it lasts 36.1 s (18.9 to 95.5). On the right, each bar is a predicted interval with its value marked
and each dot is what the mice did. Rows 1 and 2 have their own scales, and the rest share one scale
in percent. Only D-259's six cells were registered before scoring.

One difference between records is shown and not reconciled. The undisturbed error rate's
prediction from sigma reads 14.80% (11.20 to 18.56) in its own record, while D-253's "before" for
the same quantity gives 11.39 to 18.57. The page prints its own record's interval.

The paper's `sn-article.tex` was not found on this Mac, on any branch or in Drive, so the cross-check
was made against `docs/paper/bio_mouse.md` at 8cb934a, where every quantity both carry matches.
Aarushi wrote "figures seen" for this page on 7 December 2026, and the committed files are a rebuild
identical in pixels and text to the page she saw.
