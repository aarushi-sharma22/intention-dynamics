# Gardner 2022 grid cells: a control row, a spec draft

Status: draft of 28 December 2026 under item 4 of Aarushi's queue of that day (D-506), for her
ruling, its points ruled on 28 December. It is drafted from the paper alone. The deposit's licence
is recorded as not stated, and the deposit is not downloaded. The document is written for a reader
who cannot open the project's repository.

## Why a control row

The project's claim is about plans: a recurrent system holds a choice in a stable state, a push
within the state's reach is undone within the wait, and the state at the go cue predicts the
choice. Grid cells hold a stable state too. Their population activity lies on a torus that persists
across environments and through sleep. But nothing in them is a choice among options, and the data
hold no push and no response. A row for them tests the project's own readings: any reading that
would call this state a plan is not specific to plans. The row is labelled a stable state that is
not a plan.

## The source

Gardner, Hermansen, Pachitariu, Burak, Baas, Dunn, Moser and Moser, "Toroidal topology of population
activity in grid cells", Nature 602, 123 (2022), DOI 10.1038/s41586-021-04268-7, PubMed 35022611.
Read in full from PubMed Central (PMC8810387), the published open-access version, with its Methods
and Extended Data legends. The Supplementary Information was not read. No correction is listed.

## The deposit and its licence

| item | value | where |
|---|---|---|
| deposit | figshare article 16764508, version 6, published 10 May 2022 | figshare's public record |
| files | one zip, 319,902,753 bytes | figshare's public record |
| licence | not stated: the licence field is empty in the current record and in version 6, and the paper names none for the deposit | figshare's public record, the paper |
| the paper's statement | "The datasets generated during the current study are available at" the figshare URL. "Source data are provided with this paper." | Data availability |
| code | the same figshare URL, and the authors' repository GridCellTorus on GitHub | Code availability, figshare's record |
| the article's own licence | Creative Commons Attribution 4.0, which covers the article and not the deposit | the article |

Under the ruling of 28 December the licence is recorded as not stated in the record or the paper,
the row is drafted from the paper alone, and nothing is downloaded or sent.

## The row, in the form of the fly's compass row

The engine's fly spec (`docs/bio/2026-11-30_engine_fly_v1_spec.md`) writes each ring as the state,
its landscape in one form, the numbers with their record, the channels that push it, the rival, and
its grade. The control row takes the same parts.

### The state

A grid module's population activity. The paper reports 7,671 single units recorded in layers II
and III of the medial entorhinal cortex and parasubiculum of three freely moving male rats, with
Neuropixels probes. The authors "identified six grid modules across all rats", named
R1, R2, R3, Q1, Q2 and S1, "from 66 to 189 grid cells per module". The state is the module's place
on a torus, two angles, recovered from the population with no reference to the rat's position.

### The landscape, one form

Flat along the torus: every place on it is a stable state, and nothing pulls the state toward one
place more than another. This is the continuous attractor form the paper tests (CAN in its words).
The pull back onto the torus from off it is not measured in the paper, and the row sets no number
for it.

### Existence of the stable state

The paper's test is persistent cohomology on each module's population activity. "For a torus, the
barcode must display four bars of substantial length: a 0D hole (a single component connecting all
points)" with "two 1D holes (describing circular features)" and "a 2D hole (a cavity)". The paper's
words, with its figure labels and test:

| condition | modules with the torus's four bars | where |
|---|---|---|
| open field | all six, each bar longer than any of 1,000 shuffles, P below 0.001 | Results, Fig. 1e, f, Extended Data Fig. 6Aa |
| wagon wheel track | the four bars found again, "with lifetimes that substantially exceeded those of shuffled data" | Results, Fig. 1f, Extended Data Fig. 6Ab |
| REM sleep | five of six | Results, Fig. 3a, Extended Data Fig. 6Ac |
| slow-wave sleep | four of six | Results, Extended Data Fig. 6Ad |

The module with none in sleep is S1, 72 cells, and the paper suggests "perhaps because of an
insufficient number of cells in this module". It reports that "approximately 60 cells were needed
for the probability of detecting toroidal structure exceed 50%" (Extended Data Fig. 4e). On the test
itself the Methods add: "It is noted, however, that this is a heuristic and that statistics of
barcodes are still not well established."

### Invariance of the stable state

Each cell's place on the torus, compared between conditions, against shuffles in which the cells'
order in one condition is permuted. Means and their standard errors over modules as the paper gives
them:

| comparison | distance between a cell's places (degrees) | correlation of a cell's maps | shuffled | where |
|---|---|---|---|---|
| open field against wagon wheel, each its own torus | 31.5 plus or minus 6.3 | 0.79 plus or minus 0.07 | 135.8 plus or minus 1.7 degrees, r 0.01 | Results, Fig. 2e to g |
| the same, one torus for both | 16.0 plus or minus 3.4 | 0.95 plus or minus 0.02 | P below 0.001 | Results, Fig. 2f, g |
| open field against REM sleep | 31.5 plus or minus 15.4 | 0.80 plus or minus 0.15 | 135.8 plus or minus 2.3 degrees, r 0.01 | Results, Fig. 3d |
| open field against slow-wave sleep | 29.8 plus or minus 14.3 | 0.83 plus or minus 0.12 | 135.8 plus or minus 2.3 degrees, r 0.01 | Results, Fig. 3d |

The largest possible distance is about 254.6 degrees. The paper's reading: "Thus, the toroidal
structure is maintained in both sleep conditions, despite the lack of external spatial inputs."
During sleep the rats rested in "a high-walled, opaque box".

### The channels

None. The data hold no push: no light, no current and no other perturbation of the module's state.
So there is no response, no return and no share left at a go cue. The paper has no go cue and no
choice.

### The rival

The paper names it: "Their positions are maintained between environments and from wakefulness to
sleep, as predicted by CAN models for grid cells but not by alternative feedforward models." In the
row, the rival is a state set by input rather than held, which the sleep comparison speaks against.

### The grade

Not set. The row is read from the paper only. A grade waits for the deposit's own reading.

## What the row reads

Under the ruling of 28 December the row's readings are existence and invariance only, both from the
paper, in the two tables above. Push and response are recorded as none in the data. The return rate
from the state's own fluctuations, as the monkey rules' (b) reads it, needs a well to return to, and
a flat torus has none along it.

Were the deposit ever read, existence would be the four bars in each module and condition, with the
authors' code and their 1,000 shuffles, and invariance each cell's place on the torus between the
open field, the wagon wheel and sleep, with the distance and correlation against the shuffles, each
reproduced against the paper's figures and labelled as a reproduction. Nothing is read from it under
the ruling.

## What it cannot show

- Anything about plans directly. It is a control, for the readings.
- The pull back onto the torus, for want of a push.
- Whether the four bars mean a torus in every module, given the paper's own note that the statistics
  of barcodes are not settled.

## Points for the ruling

1. Ruled on 28 December (D-512): the row is drafted from the paper alone, in the fly's form for a
   ring: state, landscape, numbers with record, channels, rival and grade.
2. Ruled on 28 December (D-512): the deposit's licence is recorded as not stated in the record or
   the paper. Nothing is downloaded and nothing is sent.
3. Ruled on 28 December (D-512): the row's readings are existence and invariance only.
4. Ruled on 28 December (D-512): the grade stays unset.
