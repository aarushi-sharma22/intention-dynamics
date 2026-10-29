# Exploratory: the plan on Chen's error trials, under both coordinates

Exploratory, not registered, at Aarushi's request of 29 October (D-195), to tell a Finkelstein problem from a property of the instrument. Built by `scripts/bio/chen_plan_coordinate_exploratory.py` at 1609602. On Chen's standard-task sessions' undisturbed trials, each coordinate is built and read on its own held-out trials: v2's, trained on the instructed side of half the correct trials, and the plan coordinate, trained on half the correct and incorrect trials labelled by the lick made. Each held-out trial's endpoint, its mean decoded position over the last 100 ms of the delay, is read against the side of the lick made. Only undisturbed trials are read, and nothing registered on Chen is touched.

| coordinate | trials | sessions | count | endpoint on the side of the lick made | 95% interval over sessions |
|---|---|---|---|---|---|
| instruction | incorrect | 58 | 2385 | 59.1% | 55.9% to 62.4% |
| instruction | correct | 58 | 5733 | 81.0% | 78.3% to 83.7% |
| plan | incorrect | 57 | 1203 | 60.7% | 56.9% to 64.2% |
| plan | correct | 57 | 5610 | 80.1% | 77.4% to 82.7% |

On Finkelstein the same reads gave 57.2% of plain incorrect trials on the lick's side under the instruction coordinate and 57.3% under the plan coordinate (`reports/bio/finkelstein_fit/plain_errors.md`, `plan_coordinate.md`).
