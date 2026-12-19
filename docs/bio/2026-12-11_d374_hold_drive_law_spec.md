# D-374 spec: the hold and drive law

Aarushi's ruling of 11 December 2026, logged as D-374 to D-377 before any of the work it governs.
This file carries the ruling's text in the repository's words, so that the phases below can be
checked against it without the chat. The bio section's role is now a framework and one law tested
across species, with the engine kept as an illustration only. Prediction of dynamics, lifetimes
and engine contests are closed, and with them D-313's bio steps 3 to 5 and D-334's next engine
contest. The dark holding verdict of D-372 stands as reported.

## The law

Across the states of a system, the drive share rises with the hold share, and the state the task
defines as the goal sits highest on both.

Every system studied has several internal states at once. Some follow the outside input. Some stay
put when the input changes. Two numbers are measured for each state during the waiting period. The
hold share says how little the state follows a conflicting input. The drive share says how much the
action follows the state when the state is moved or removed. A goal that sits low on either number
breaks the law. So does a state that holds strongly and drives nothing.

Two points she made about it. First, the law is riskier than the definition, which is what makes it
a law. A copy that persists without being used would hold and not drive. The language-model smoke
test may contain exactly that: the word's trace lasted across the gap and did not drive the answer.
Lasting through filler is not the same as holding against a conflicting input, so it is an open
case and has to be measured. Second, two states per species give only an ordering. A relation needs
more points, which come from more brain areas and from early against late in the delay.

## A correction to the role (D-379)

In animals the law is supported, by held data in the fly and by published results in the mouse
and the monkey. It is tested in language models. The reason is that no held dataset gives two
states with both numbers (phase 1, `reports/bio/hold_drive_law/phase1.md`). D-374's text stands
in the ledger, and this paragraph is its correction.

## Four conditions of the law (D-380)

Each is taken from published animal work. Citations: to be supplied by Aarushi.

1. Both numbers are measured in the waiting period, after the original input has ended. A sensory
   state drives the action while the input is being read and stops driving afterwards.
2. The goal state is named per task from the task's design. It is not tied to one brain area or
   one layer.
3. Drive is measured with a removal that cannot be repaired from another store, or it is reported
   as a lower bound.
4. Hold and drive for one state are measured in the same task. Numbers from different tasks are
   not paired.

## Her rulings on the phase 1 table (D-378)

A direct push on recorded neurons does not stand in for a conflicting input. The mouse relation
across datasets is admissible only as a described synthesis, labelled cross-dataset, never a
registered test. Finkelstein 2021's data are not used without a licence. pfc-3's spreadsheet is
treated as counted.

## The two numbers, one recipe for every system (D-376)

Both are measured in the waiting period only, on the same state and the same epoch.

| number | what is done | the number |
|---|---|---|
| hold share | a conflicting input arrives during the wait | 1 minus the follow share. The follow share is the change the conflicting input causes in the state, divided by the change the original input of the same strength caused in that state. The follow share is reported raw as well, with its interval |
| drive share | the state is removed or replaced during the wait | the loss of goal-matching actions, divided by how far those actions stood above chance without the intervention. For a replacement, the share of actions that follow the new state, rescaled so that chance is 0 |

Both numbers run from about 0 to 1 and carry no units, which is what lets a fly, a mouse, a monkey
and a language model share one plot.

Fixed rules for both:

1. The axis that reads a state is fitted on trials that are not used to measure either number.
2. Labels come from the task design. Each system's goal state and comparison states are written
   into the protocol before any number is computed, with the sentence of the paper or data card
   that defines the task's goal.
3. Every recorded state a dataset offers is listed before choosing. A state is left out only for a
   reason written in advance.
4. Drive is measured with a removal that the system cannot repair from another store. Where only a
   one-sided removal exists, it is reported as a lower bound and said to be one.

What each species offers, as she set it out:

| system | goal state | comparison state | conflicting input | removal or replacement |
|---|---|---|---|---|
| fly | goal cells | compass cells | a jump or rotation of the scene | light on the goal cells, light on the compass |
| mouse | choice signal in motor cortex | sensory cortex signal | a distractor as strong as the cue | silencing during the delay |
| monkey | dorsolateral prefrontal signal | parietal or eye-field signal | a flashed distractor | inactivation or microstimulation |
| language model | to be found | instruction trace, position habit | a countermand or distractor text | a twin patch |

## Standing rules (D-375)

No unseen data is opened. The 11 flies, Guo's 17 mice and the unseen-trials reserve stay closed
until her "score". Nothing merges without her "Approved, #N". Figures are committed only after
"figures seen". Every null is judged under D-298 and D-300, and power bars are 80%. No number is
reported that was not run and measured. Derived numbers are labelled. A number taken from a
published figure is labelled as such, with the figure named. Every protocol carries a threat table
from fresh reviewers, a positive and a negative control, and an end-to-end rehearsal before its tag.

## The phases (D-377)

### Phase 1. What the held data can give, from documents and metadata only

For each dataset the repository holds: which states it records, which conflicting inputs and which
removals or replacements it contains, and whether each number can be computed for each state, with
the read status of each. It covers at least the fly's goal cells and compass cells under scene
jumps or rotations and light on each, the mouse's choice signal in motor cortex, sensory cortex and
thalamus under distractors and under silencing with early and late delay kept apart, and what the
held monkey deposits contain, said plainly where they hold no conflicting input and no removal. It
ends with one table: system, state, hold share computable or not, drive share computable or not,
read status, and the number of animals. Then the work stops and the table is sent to her.

### Phase 2. The threat audit, on documents and code only

Three reviewers with fresh context. One looks for false results from the instruments. One looks for
false results from behaviour and experiment layout. One looks at the statistics and at whether the
law could pass or fail for a trivial reason. Their lists are merged with the seed list below into
one threat table, and the check is named for each threat.

The seed threats, in her words, except that threat 8's fifth word, one D-57 bans, is written as
"hard to move":

1. The follow share is a ratio of two noisy changes. Small denominators inflate it.
2. The conflicting input is weaker or stronger than the original input, so the ratio is not like
   for like.
3. The reading axis was chosen on the same trials, which favours the labelled state.
4. In the fly, the bump follows the scene with a lag, so a read taken too early understates
   following. Light-evoked fluorescence and its decay can pass for a moved bump.
5. Silencing spreads beyond the target area, or is repaired from the other hemisphere, so drive is
   misread in either direction.
6. Behaviour sits at ceiling or at chance, which squeezes the drive share.
7. States were picked after seeing which ones fit.
8. The law holds trivially when behaviour itself is hard to move. State what result would have
   broken it, for each system.
9. A state that lasts without being used would hold and not drive. Say whether any held dataset
   could show such a state.
10. Numbers read off published figures carry digitising error and unknown exclusions.

### Phase 3. Rehearsal on data already read

With the final code, on read data only and labelled exploratory:

1. Both numbers, with intervals, for every state phase 1 marked computable in the fly and the
   mouse.
2. Positive control: the fly's goal cells against its compass cells. The goal should sit higher on
   both.
3. Negative control: a state read along a random axis of the same recording, and the same analysis
   with the conflicting-input labels shuffled. Neither should place high on either number.
4. Every planted twin the threat table calls for, in one batch, with one time estimate first.
5. One plot per system with the hold share across and the drive share up, every state marked, and
   the labelled goal named, reported only as a figure for her to see.

### Phase 4. Verdict and report

The verdict rule, fixed now. The recipe is ready for registration in a system only when every
threat is checked or excluded, both controls behave, and each number's interval is narrow enough to
order the states. A system that fails is reported as not measurable for that number, with the
reason. There is one round of fixes, made all at once, and then the batch is rerun once.

One report she can read without the repository: the phase 1 table, the threat table with results,
the controls, the plots, the recipe's final text, and what a registered test on the reserved mice
could and could not show. Then stop.

Marked 12 December 2026 under D-390 item 6: the registered drive test is a test on held-out
trials, never on held-out animals, since every reserve mouse also has trials in a read.

### Not in this ruling

The monkey numbers from published figures and the language-model version are separate pieces and
are not started.
