# Direction of 14 December 2026: observe first, then fit, then write the law

Written under ruling D-423 of 14 December 2026, for a reader who cannot open the project's
repository. It records a change in how the project works and why. Decisions are cited by their
number in the project's decision ledger, for example D-131, and each is explained where it is cited.
Section 2 was rewritten, and statement 6 of the law reworded, under D-436 of 15 December 2026. On 17
December 2026, under Aarushi's request for D-457, section 2 gained a note on the words persistent
state and goal, the definition of a wait, the finite-time form of a stable set, and a paragraph on
what makes a system hold. On 18 December 2026, under D-465 and D-466, section 5 gained a note beside
statements 1 and 6 and section 10 a finding on the depth axis of a language model. On 19 December
2026, under D-477, section 5's paragraph on the amendment was brought up to date with the runs, and
under D-483 and D-486 of the same day section 5 gained a paragraph on Mamba's three forms. Under
D-487 of the same day section 5 took the law drafted under D-477, with a prediction about substrate
beside it, and kept the earlier six statements as a record.

The project asks whether a system that must hold a choice across a wait holds it in a state with
stable dynamics, and whether one description fits mice, flies and language models. The mouse data
are recordings and silencing of the anterior lateral motor cortex (ALM), a frontal area that holds
the plan for a left or right lick during a delay. The fly data are calcium imaging in the fly's
central complex: the head direction cells (EPG cells), whose activity bump tracks the fly's heading,
and goal cells (FC2 cells), which carry a heading the fly steers toward. The language models are two
small open models run on a laptop, Qwen2.5-3B-Instruct and gemma-2-2b-it.

## 1. What stays

### The registered mouse tests and their scored verdicts

A registered test is one whose protocol was frozen under a git tag before its held-out data were
opened. Each was scored once, after Aarushi wrote the word "score". The ruling names two registered
mouse numbers. The ledger holds three registered mouse tests that were scored, so this section lists
all three as logged, and no verdict changes.

The first two tested a store, a landscape with one stable point (a well) for each lick direction,
against two rivals: a single well, and a cue-driven state with no wells of its own. A margin is the
store's held-out log likelihood over a rival, penalised for extra parameters against the single
well, with its 95% interval.

| test | protocol tag | held-out data | result as logged | verdict |
|---|---|---|---|---|
| v1, the store on Inagaki 2019 | prereg-bio1-v1 | 503 silenced trials in 19 sessions | margin over the single well -107.6 (-161.3 to -61.9), over the cue-driven rival 11.8 (-45.8 to 66.5) | fails (D-131) |
| v2, the store on Chen 2021 | prereg-bio1-v2 | Chen 2021's held-out silenced trials | margin over the cue-driven rival 5.4 (-115.2 to 117.9), over the single well 155.9 (47.2 to 264.3), three stable points fitted where the rule asked for exactly two | fails on two clauses (D-165) |

v2's two failed clauses are recorded as design faults (D-211). The standard task cannot separate the
store from the cue-driven rival. The rule's count of exactly two stable points failed on a third
stable point that lay beyond the plan's two wells. A third design, v3, on the early-light sessions
of DANDI 000363, closed as not registrable before any scoring (D-210, D-211).

The third registered test is the drive test, tag prereg-bio-mouse-drive-v2 (D-398), scored on 12
December 2026 (D-400). Its number is the drive share: the fall in correct licks when ALM is
silenced during the delay, as a share of how far control performance stood above chance. Silencing
both sides gives the drive share, and silencing one side gives a lower bound. A cell is a hit when
its t interval over mice lies wholly above 0. It is a miss when it does not and its twins had power
at the registered spread between mice, and a miss that is not informative when they did not. The
four primary readings, all with both sides silenced:

| cell | drive share | t interval over mice | blind to outcomes, powered | verdict |
|---|---|---|---|---|
| DANDI 000363, light early in the delay | 0.045 | -0.104 to 0.194 | blind, not powered | miss, not informative |
| DANDI 000363, light late in the delay | 0.269 | 0.133 to 0.404 | not blind, not powered | hit |
| Chen 2021, standard task | 0.503 | 0.350 to 0.656 | blind, powered | hit |
| Chen 2021, reversed tasks | 0.442 | 0.289 to 0.594 | blind, powered | hit |

The early 000363 cell's interval covers neither rival prediction, 0.85 and 0.3, a registered
reading. That cell is not read further until the purpose of the early-light sessions is known, since
the paper describes no early-delay light (D-401 item 3). The Inagaki 2019 cells are lower bounds and
misses that are not informative. The one-sided Chen 2021 cells are all hits.

The hold share, the other number of the framework that D-374 set out, was not registered in the
mouse. Its verdict as logged is "not measurable in the mouse by this recipe at this size" (D-385).

### The language-model rehearsal and why its outcome is void

The existence test's rehearsal ran on 12 December 2026 on both models, exploratory and untagged. In
its cued form a prompt names two words and says which one to give, a gap of filler tokens follows,
and the model then answers. The answer position is blocked from attending to the cue, so the answer
can only use what the gap carried. The test asked whether a state of the model's residual stream
during the gap predicts the later answer above shuffled chance, and if so whether replacing that
state along its direction changes the answer. Outcome A means no state predicts the answer. Outcome
B means a state predicts it and the answer does not use it. Outcome C means a state predicts it and
the answer uses it.

1. Both models gave A in the cued form. The silent form, where the model picks a word itself, gave
   an A the registered null could not test.
2. A is void in both models and recorded as no reading (D-404 item 1). When a known answer signal
   was planted in each model's own gap states, the same reading found at most 8 of 100 plants in any
   third of the layers, up to a separation of 1.0 of the states' spread. A reading that misses
   planted signals of that size says nothing about whether the gap holds the answer.
3. Behaviour with the cue blocked (phase 0): Qwen answers correctly in 0.514 of episodes (0.502 to
   0.525) and so carries 1.4 points through the gap (0.2 to 2.5). Gemma answers correctly in 0.565
   (0.548 to 0.582) and carries 6.5 points (4.8 to 8.2). Neither is at chance, so neither records A
   on behaviour (D-405 item 1).
4. The silent form is not testable in these models, because the order of the options sets the silent
   choice. Qwen gives the first-named word in 0.743 of silent episodes and Gemma in 0.119 (D-404
   item 5).
5. Two fixes to the reading were each tried once on the rehearsal's episodes: the states scaled by
   their spread, then a fallback with the widest dimensions removed. Both missed the bar of 80 of
   100 plants found at a separation of 1.0 in every third of the layers, so the existence test
   stopped with no third attempt (D-404 item 2, D-405 item 3).
6. Computed afterwards from planted states only, the rehearsal's own reading would have found a held
   signal at a separation of 4 in both models. The best of three directions tried would have found
   one at 2 in Qwen and 4 in Gemma (D-413, D-414).
7. The margin each model carries through the gap is not readable at 800, 1,600 or 3,200 episodes a
   cell. The smallest readable margin is 20 points at 800 episodes and 13.3 points at 1,600 and
   3,200 (D-412 item 4).
8. The next round runs on fresh episodes only, on the task cell a task audit selects, along the
   Jacobian lens direction (D-413, D-417). The lens is a published method (arXiv 2607.15495) that
   gives, for each word and layer, a direction in the residual stream tied to that word. Nothing in
   the next round is fitted on the rehearsal's episodes.
9. The lens instrument's equivalence bound is 0.5 of the states' spread, against 4 for the
   rehearsal's direction (D-429). Gemma's lens check of 14 December planted signals along the lens
   direction in gemma-2-2b's own gap states. The thirds of the layers found 100, 98 and 89 of 100
   plants at a separation of 0.5, the smallest that meets the bar of 80 in every third, 100, 100
   and 95 at 0.6, and 100 in every third from 0.8. A random direction never reached the bar, and
   the lens direction's cosine with the rehearsal's direction is 0.019, 0.017 and 0.005 by third.
   Qwen's lens has not been computed.

### The language-model task audit: no cell qualifies

The language model's second finding comes from the task audit, run on 14 December 2026 on both
models on fresh episodes, exploratory and untagged. It read behaviour only and fitted no direction.
It asked which task, gap and block, if any, gives the cue's content a margin through the gap that a
registered existence test could read. The cells are two tasks, the copy task, which repeats the cued
word, and the rule task, which gives its opposite, by three gaps of 16, 64 and 256 tokens, 400
episodes each. The margin is accuracy with the answer blocked from the cue, less 0.5. The selection
rule, written before the run, reads only the sample-window block, in which the first 8 gap tokens
read the cue word and every later position, the answer included, is blocked from it (D-407, D-408,
D-411, D-412 item 4). A cell qualifies only if the lower end of its accuracy with the cue in view is
at least 0.90, the lower end of its margin's t interval is at least 0.10, and some count of at most
3,200 episodes makes 0.3 of its margin readable at 80% power. The 10-point margin and the 90%
accuracy thresholds are conventions fixed before the audit, and the episode cap of 3,200 is a budget
set by the Mac. The 9B's cap is a budget set by the rental and is stated in its protocol (D-431).

1. No cell in Qwen2.5-3B-Instruct or gemma-2-2b-it qualifies, so these models hold nothing worth
   testing in this task (D-428).
2. Qwen fails all three conditions in all six cells. Its accuracy with the cue in view runs from
   0.785 to 0.915, and no lower end reaches 0.90.
3. Gemma passes the accuracy condition in three cells, the copy task at gaps 16 and 64 and the rule
   task at 16, and fails the margin in all six. Its largest margin is 0.013 (-0.004 to 0.029).
4. No window margin in either model is readable at any count up to 3,200, since the smallest
   margin readable at 3,200 episodes is 0.133 and no window margin's upper end exceeds 0.031.
5. The full audit is in `docs/lm_task_audit_finding.md`. A plan for a larger model under the same
   rule, for Aarushi's approval and with nothing rented, is in `docs/llm_larger_model_plan.md`.

### The language-model gap sweep: no margin at any gap

The language model's third finding comes from the gap sweep, run on gemma-2-2b-it on fresh episodes,
exploratory and untagged (D-431, logged as D-440). The audit's shortest gap was 16 tokens, so the
sweep asked whether the model carries the cue through a shorter one. It used the copy task and the
audit's sample-window block, at 800 episodes a gap. Below a gap of 8 tokens the window is the whole
gap. Qwen2.5-3B-Instruct was not swept.

1. No margin is found at any of the 12 gaps from 1 to 256 tokens. Every 95% t interval holds zero.
   The largest margin is 0.75 points at gap 8 (-0.3 to 1.8), and the margin at gap 1 is -1.0 points
   (-2.1 to 0.1).
2. With the cue in view the same model answers the same task correctly in 0.952 of episodes (0.938
   to 0.967) at gap 16, 0.942 (0.915 to 0.970) at 64 and 0.903 (0.859 to 0.946) at 256. These come
   from the audit, since the sweep did not read the accuracy with the cue in view.
3. At gap 0, the floor control, the margin is 0, so the block holds (D-433).
4. The sweep gives no decay length, since there is no margin to fall.

### Stop rules and gates in force

Data:

1. Nothing held out is opened or scored until Aarushi writes "score" herself.
2. These stay locked: the 11 reserve flies of Kim 2017, the 17 mice of Guo 2017, the reserve of
   unseen mouse trials held back for later registered tests, the score half of Finkelstein 2021, the
   silenced outcomes of Li 2016, the DANDI 000363 recordings outside ALM, the trials declared for
   registered measurement M5, and the fit half of Chen 2021.
3. The early-light sessions of DANDI 000363 are not read further until their condition is known
   (D-401 item 3).
4. The language-model tests' held-out word pairs and prompt templates stay unused.

Runs:

5. A time estimate comes before any run over 5 minutes.
6. Runs over 30 minutes wait for mains power (D-288). The task audit, started under D-420, runs on
   battery and pauses below 30% charge.
7. At most three processes run at once, and a run heading past four hours is reported before it goes
   on.
8. No paid compute is used without a live price and Aarushi's approval.

Bio:

9. Planted twins are judged at 80% power and a 5% false alarm.
10. If any planted-twin bar of D-415 fails in the mouse, work stops, is reported, and the
    fitted-dynamics route closes in this paper (D-415 item 5, D-418 item 1). Section 6 lists the
    bars.
11. The fit on read data that D-415 ruled runs only if the mouse's bars pass.
12. Held-out prediction of dynamics and lifetimes, and contests between engines, stay closed
    (D-374).
13. The fly has no registered test (D-401 item 4), and Li 2016 has no registered test on its light
    durations (D-401 item 2).

Language model:

14. The existence test does not run again on the rehearsal's episodes (D-405 item 3, D-413).
15. A task cell enters the next registered design only if the lower end of its cue-blocked margin's
    t interval is at or above 0.10, the lower end of its undisturbed accuracy's interval is at or
    above 0.90, and some count up to 3,200 episodes makes 0.3 of the margin readable at 80% power
    (D-407, D-408, D-411, D-412 item 4). If no cell passes, the finding is that these models hold
    nothing worth testing, and the next step is a larger model under the same rule.
16. Qwen's lens vectors are used only after the lens route computed here matches the published Gemma
    lens at a median cosine of at least 0.9 in every third of the layers (D-417 item 2).
17. A drive share is readable only where 0.3 of the margin carried through the gap can be found at
    80% power (D-405 item 2, D-406).

Process:

18. Figures are committed only after Aarushi writes "figures seen" (D-37).
19. A pull request merges only with green checks, a review comment first, and her chat approval of
    that exact pull request.
20. Nothing is sent to anyone until she writes "send".
21. The ledger records human decisions only, and no old row is edited.

## 2. The paper's structure: three layers

Rewritten under D-436. The paper has three layers.

1. The law. It is species-free, a hypothesis about what a stable set does for a persistent state
   (section 5). It names no species, no shape and no number.
2. The forward model. One model turns the law into predicted numbers for a given task form: two
   options, a ring, or a set of points. The task sets the form, and no fit chooses it. The model is
   specified in `docs/forward_model_spec.md`, approved to build under D-437. One of its parameters,
   the outside share, says how much of the persistent state is held outside the silenced node.
3. The data. Each dataset fills the common frame (section 3). The model's parameters are fitted on
   the dataset's read half, and the model's predictions are scored on its held-out half.

The cross-species claim is that one model form with species-specific parameters accounts for every
species' measurements. The form is shared. The parameter values belong to each species.

The earlier fitting route was the inverse of layer 2, and layer 2 replaces it. That route started
from a recording, fitted a drift curve to it and read the stable points off the curve. It is closed
under D-415 item 5, because the mouse's planted twins failed their bar on 15 December 2026: two
wells were found as two in 0 of 1,000 twins, against a bar of 80%. The forward model runs the other
way. It starts from a stated form with a few parameters and predicts the numbers the frame measures,
so the shape never has to be recovered from a recording.

Two things set by D-423 stay. Each dataset is described in the five objects of section 3 and the
units of section 4 before anything is fitted. The law is stated at the level of a stable set, so it
does not depend on which form a task has.

### The word: a persistent state, not a goal

Note of 17 December 2026, under Aarushi's request for D-457.

The object of the law is a persistent state. That is a state which still tells the task's
alternatives apart through the wait, with the instruction absent. Persistence says nothing yet about
return, which is the next question.

"Goal" and "intention" name a smaller group: the persistent states whose position at the end of the
wait sets the response. A state earns these words at tier 3 below, by behaviour, and nowhere else.
The reason for the change is that a stable state need not be a goal. The fly's compass and grid
cells hold a heading or a place, and no response has to follow from it. The language-model side had
been assuming the word before any test had earned it.

No result changes. The registered drive tests, the own-choice shares and the fit of Chen 2021 stand
as logged, with their numbers and verdicts. Only the word does. The protocols, the decision ledger
and the dated reports keep the words they were written in. The fly's goal cells keep their name,
which is the field's. The paper keeps its title.

### What a wait is

A wait is the run of a system's own state updates between the last step at which the instruction is
present as input and the step at which the response is read. Its length is counted in steps. All
quantities of the law are measured in steps over the wait and in noise units.

For an animal a step is not observed, so the wait is counted in the recording's time bins. Time is
given as a fraction of the wait for a reason found in Wang and colleagues 2018 (reference 17). When
monkeys produced longer intervals, the activity in medial frontal cortex followed the same path more
slowly. That finding is for intervals the animal produces, and not yet for a delay it only waits
out.

### What makes a system hold

Added on 17 December 2026 with the rest of this section. The mouse holds because training with water
shaped its circuit to hold, and the water is absent during the delay. A language model's counterpart
is its training signal, which is absent at test time. The pretrained model is tested as an untrained
animal would be. The fine-tuned model is tested as the trained animal is. Neither is called a
control. The law asks of both only whether what forms is a stable set that sets the response, and
not where it came from.

Sussillo and Barak 2013 (reference 24) ask the same question of trained recurrent networks. They
look for the fixed and slow points that training has left, and read from the dynamics around them
how the network does its task. The fly recordings here are a third case, since the flies were not
trained on an instructed task.

### A stable set, in its finite-time form

1. A stable set is a set of states that nearby states return to within the wait, under the system's
   own sequence of updates, with the instruction absent. It does not require the same map at every
   step.
2. The case where one map is applied at every step is the special case in which the stable set is an
   attractor in the strict sense. Khona and Fiete (reference 1) define an attractor as "the minimal
   set of states in a state space, to which all nearby states eventually flow". This case carries
   one extra prediction: no ceiling on how long the state can be held.
3. A finite chain of different maps carries the opposite prediction: holding fails once the wait
   exceeds the chain. Goldman 2009 (reference 22) shows such a memory in a feedforward network,
   where the time it can hold "is strictly limited by the network size and the time constant of the
   feedforward stages". Ganguli and colleagues 2008 (reference 23) give a limit of the same kind for
   linear networks: the memory capacity of N neurons is at most N.

Where the pieces come from:

1. The state view, a point that moves through a space of activity, is the one reviewed by Vyas and
   colleagues 2020 (reference 7).
2. Return under maps that change from step to step is contraction, in the sense of Lohmiller and
   Slotine 1998 (reference 21). Their section 5 states it for a system in which the map of each step
   is its own.
3. Stability under dynamics that change through a trial has been measured in prefrontal cortex by
   Galgali and colleagues 2023 (reference 3).
4. Khona and Fiete list five predictions by which an attractor is established. The states sit near a
   set of much lower dimension. A disturbed state flows back to it quickly. The set is the same over
   time, across conditions and after tuned input is removed. The fourth applies to integrators and
   the fifth to anatomy. They write that the first two are necessary and not sufficient, since a
   feedforward projection can also erase a disturbance.

Two limits follow from these papers. They are Claude's reading, for Aarushi to rule on.

1. A system that contracts everywhere forgets which alternative it was given. Lohmiller and Slotine
   write that after the transients "the system's behavior will be independent of the initial
   conditions". So with two alternatives the return has to be to two separate places, and the gap
   between them has to last while a push is undone.
2. With noise there is a limit even where one map is applied at every step. Khona and Fiete note
   that noise can drive a system out of an attractor over time, and that a state drifts along a
   continuous one. The prediction of no ceiling is therefore read against what the noise alone would
   do.

### The four tiers

The tiers order the questions of section 3, from the weakest claim to the strongest.

| tier | what is claimed | what shows it | question of section 3 |
|---|---|---|---|
| 1 | a persistent state exists | the alternatives can be told apart at every step of the wait, instruction absent | none, since the table starts at the stable set |
| 2 | it sits in a stable set | a small push is undone within the wait and the gap between alternatives lasts | the first |
| 3 | its position sets the response, and it may be called a goal | the response follows the end position, when it is left alone and when it is pushed | the second and the third |
| 4 | removing it costs the response | a removal lowers the correct responses | the fourth |

Sections 6, 7 and 8 were written for the closed route. They are kept as written and have not yet
been revised.

## 3. The common frame

Every dataset is described by the same five objects.

1. The task and its options: what the subject must do after the wait, and the set of alternatives it
   chooses among, with their count.
2. The plan coordinate x(t): one number read from the recording at each moment of the wait that says
   which option the subject is headed for.
3. The scale: the unit that turns a distance along the coordinate into a number comparable across
   datasets.
4. The read-out: the step that turns the coordinate's value at the end of the wait into the
   behaviour the task scores.
5. The interventions: a push moves the coordinate during the wait without removing what holds it,
   and a removal silences or blocks what holds it.

A separate document, the common frame, fills these five objects for each dataset in the census.
Where an object cannot be filled for a dataset, it says so and why.

### Which objects each question needs

Added under D-425.

| question of the law | needs |
|---|---|
| Is there a stable set in the wait? | the plan coordinate, the wait, enough undisturbed trials, the bars. A push where the data has one. |
| Do the set's points match the task's alternatives? | the task and its options, so the set's points can be matched to the alternatives |
| Does the end position set the action? | the read-out |
| Does the set drive the behaviour? | a removal |

A stable set is defined by one property, in the finite-time form of section 2: the state returns
after a small displacement. Persistence through the wait does not establish it, since a ramp fed by
input also persists. Return can be shown in two ways. The first uses the data's own trial-to-trial
fluctuations, treated as small natural displacements. That is what the fits on undisturbed trials
do, and what the bars check. The second uses a push, which is stronger because the displacement is
known. A removal shows neither. It shows whether the behaviour uses the state, which is the fourth
row.

The common frame says, for each dataset, which rows it can reach and why, from its filled objects.

### How the coordinate is found and earned

Added under D-425. Four rules.

1. The coordinate is the direction, or angle, that best separates the task's alternatives at the end
   of the wait. It is fitted on the read half and read at every moment of the wait. The recipe
   differs by recording and is named per dataset in the common frame. The mouse coding direction,
   the fly population-vector angle, the monkey classifier and the language model's lens direction
   are four recipes for one object. The lens direction is the one recipe not fitted on trials, since
   it comes from the model's own weights (D-416).
2. Its dimension is set by the alternatives. Two options give one axis. A ring of headings gives an
   angle and an amplitude. Eight locations give an angle.
3. It earns the name plan coordinate only where its value at the end of the wait predicts the
   behaviour on held-out trials above chance. A coordinate that fails this keeps the dataset in the
   first row of the table above and takes it out of the second and third rows. Under D-427 the
   own-choice positive control of D-390, under the hit rule of D-392, counts as meeting rule 3 for
   Inagaki 2019, Chen 2021 and DANDI 000363, as a gate on the coordinate and not a result of the
   paper, so D-391 item 6 stands and the shares themselves stay described as exploratory.
4. One unsupervised check per dataset, and no more. A label-free latent is fitted on the wait, and
   the share of its leading dimension that lies along the supervised axis is reported. A low share
   is flagged as a finding. It is not interpreted and does not create a new coordinate. The check is
   specified in the bars proposal of the same date and was approved as proposed under D-427, with
   Finkelstein 2021 out of it for want of a licence. It runs after the bars of D-415, D-418 and
   D-424, on mains, and has not run.

The common frame says, for each dataset, whether rule 3 has already been met, from the ledger only.

## 4. Units

Distance between states is measured in noise units, d prime. It is the gap between the option states
divided by the trial-to-trial spread along the coordinate. The option states are the coordinate's
mean at the end of the wait on trials of each option. The spread is the standard deviation along the
coordinate across trials of one option, pooled over options. It is estimated on the read half only,
the trials already read, never on held-out trials. Where there are more than two options, the gap is
between neighbouring options. Where the plan is a continuous quantity, such as the heading a fly
holds, the distance is in the quantity's own unit divided by the spread about the held value.

Option spacing is kept as a second, descriptive unit only. In it the coordinate is rescaled so the
two options' states at the end of the wait sit at -1 and +1, as the fits of D-399 and D-415 did.

Time is given as two ratios. The first is return time over the length of the wait. The second is
return time over the system's own fitted time constant. Claude's reading of the two terms, for
Aarushi's approval: the return time is measured on pushed trials, as the time from the push's end
until the coordinate's mean has come back half the way to where undisturbed trials sit. The fitted
time constant is one over the size of the fitted drift's slope at the stable set, fitted on
undisturbed trials. In a linear well the second ratio is ln 2, about 0.69, so a ratio far from that
says the fit does not explain the return.

Each dataset carries a flag saying whether trials need time warping before fitting. Warping puts
trials of different lengths on one clock. It is needed where the wait's length varies across the
trials fitted together, so that a fixed time after one event falls at different points of the wait.
It is not needed where the wait is fixed.

## 5. The law, and beside it a prediction about substrate

A stable set is defined in section 2, in its finite-time form. Along the coordinate it is a set of
states the coordinate returns to, within the wait, after a small push. The return is to the set, not
necessarily to the same state in it.

Under D-487 of 19 December 2026 the law takes the wording drafted under D-477 item 2, word for
word. The law, a hypothesis to be tested:

1. A system that holds a persistent state across a wait has that state readable along the
   coordinate during the wait.
2. The content held is the position of the persistent state.
3. The position of the state at the end of the wait sets the response.
4. A push large enough to move the state moves the response.
5. Removing the state costs the response.

These statements were written after the readable halves of Part 1 and run B were seen. Their first
tests are the held-out halves, on 'score', and the parts not yet run.

Beside the law, a prediction about substrate, to be tested: a recurrent system holds through a
stable set, so that a push within the set's reach is undone within the wait. A feedforward chain
holds by carrying the state, so that a push is not undone and holding ends when the chain does.
Which a system does is measured by the return after a push, tier 2 of the frame. On record, the
mouse (Chen 2021, ALM) is fitted as the first kind, with k of 3.38 per second from the data's
fluctuations and its push return an untested prediction (D-443). Gemma 2 2B across depth is
measured as the second (D-465, D-475). Mamba-1.4B gives no reading (D-479, D-483, D-486). Part 3's
outcome table maps to the prediction as set down under D-477 item 3. Part 4 is closed after two
forms with no reading from Huginn-0125 (D-496). The recurrent arm of the prediction is therefore
untested in language models.

In the field's names, carrying is one refinement pass with no return (Csordás, Manning and Potts
2025, arXiv 2505.13898, Lad, Lee, Gurnee and Tegmark 2024, arXiv 2406.19384, and Sun, Pickett, Nain
and Jones 2025, doi 10.1609/aaai.v39i24.34708), and a stable set is a fixed point or cycle that the
state returns to (Blayney et al. 2026, arXiv 2604.11791, on Huginn).

The prediction about substrate states what a stable set does, not what it looks like. Shape names
are descriptions of the set in a given dataset. Two stable points, one stable point, three stable
points, a ring and a line are all stable sets. A ring or a line is a set along which a push is not
undone, while a push off it is.

One consequence follows for measurement. Along a single coordinate, a line of neutral stability and
a flat floor with no stable set look the same, since neither undoes a push along the coordinate.
They differ only in whether a push off the line returns, which needs a second direction read across
the set. The bars proposal of section 6 is specified with this in mind.

### The earlier form of the law, and the record that led to the present one

From D-436 to D-487 the law had the six statements below. Statements 1, 3 and 6 became the
prediction about substrate, and statements 2 and 4 were reworded (D-487). The dated paragraphs that
follow, and sections 2 and 10, number the statements as in this earlier form.

1. A system that holds a persistent state across a wait has a stable set during the wait.
2. What is held is the part of the stable set where the state sits.
3. A push smaller than the set's reach returns the state to the set.
4. A larger push moves the state to another part of the set, or to another set, and the behaviour
   follows the new place.
5. The place the state sits at the end of the wait determines the behaviour.
6. A prediction about the task's own report: a persistent state without a stable set does not set
   the task's response at the end of the wait.

Statement 6 is limited to that response. Information held without a stable set can still bias later
behaviour, as Barbosa and colleagues report for traces left between trials in prefrontal cortex
(reference 19). Under D-458 of 17 December 2026 its first test is Mamba, a language model whose
recurrent state is predicted to fade without a stable set. That is tested first, by push and return.
The predictions are written in Part 3 of `docs/lm/2026-12-17_wait_axes_spec.md` before any run.

Under D-465 and D-466 of 18 December 2026, statements 1 and 6 as written are recorded as falsified
on a deterministic feedforward wait. Across layers 15 to 23 of gemma-2-2b-it a persistent state was
held without a stable set and set the response: a push was carried on and not undone, the answer
followed larger pushes, and the answer needed the state. This was read on the readable half, and the
held-out half stays closed. Section 10 holds the numbers.

One amendment covers both statements, recorded as a proposal under D-466 item 1: where the wait adds
noise, a system that holds a persistent state across the wait has a stable set, and a state without
one does not set the response. It is tested by three runs, each with bars written before it: the
sampled repeat of Part 2 at temperature 0.7, which is natural noise, noise injected into Gemma's
state at every layer of the band on the depth axis, and the same injection into Mamba's state at
every filler step. Part 3 as specified stays the deterministic test of the statements as written.

Under D-477 of 19 December 2026 the three runs stand as follows. Run A stopped at gate 1 under both
decodings and says nothing about the amendment. Run B read against both of the amendment's clauses
at the deciding size, noise of 0.75 of the gap between the two answers' states, and the described
sizes from 0.25 to 1.5 of the gap read the same way. Sizes 2 and 3 of the gap were described with no
verdict, and the margin stays above zero through 3 times the gap. Run C waits for Part 3. The bars
are in `docs/lm/2026-12-18_noise_runs_bars.md` and the results in `reports/lm/wait_axes/run_b.md`,
both on the working branch of #251.

Under D-479 to D-486 of 19 December 2026, Mamba-1.4B gave no test of statement 6. Part 3 stopped at
gate 1, since the model favoured the other word of the pair in both tasks. Its one second attempt,
Part 3b, passed gate 1 in the rule task at 1.000 and stopped at gate 2: at the end of a gap of 64
tokens the cue could not be read at any of the 48 layers, though it read at every layer one token
after the cue. The push and return were not run, so statement 6 is not read and the prediction
about substrate gets nothing from Mamba. Described after the stop, the margin at 64 is below
chance, -0.050 (-0.085 to -0.015), with the answers favouring the cue word itself. A third form,
Part 3c, whose worked examples carry passages as long as the gap, passed gate 1 at 0.982 and
stopped at gate 2 the same way, which closes the form question (D-485, D-486). Run C is closed
with no run, since Mamba's gap over the wait was never measured. The ruling on section 5 proceeds
without a recurrent language model. Part 4, Huginn, a model of 3.5 billion parameters that repeats
one block in depth, is the next test of the recurrent arm. The results are in
`reports/lm/wait_axes/part3.md`, `part3b.md` and `part3c.md` on the working branch of #251.

Under D-496 of 20 December 2026 Part 4 is closed with no reading. Both of its forms stopped before
the state was read, because the model did not do the rule task. The first was right in 0.249 (0.184
to 0.314) of 1,600 episodes. The second, with eight worked examples in front, was right in 0.458
(0.238 to 0.679) of 48 pilot texts. The bar was a lower end of 0.90 each time. The results are in
`reports/lm/wait_axes/part4.md` and `part4b.md` on the working branch of #251.

## 6. Bars before fits

No fitted result is reported until the fitting tool recovers planted shapes on twins at the
registered bar. A twin is a simulated dataset of known shape with the dataset's own counts of
trials, units and noise, fitted by the same tool.

The classes and bars registered under D-415 and D-418, with their fixes:

| class | planted shape in the mouse | planted shape in the fly | bar |
|---|---|---|---|
| flat floor | no drift and no walls (D-417 item 5) | no drift on the ring | called flat, no stable point found, in at least 95% of twins |
| two wells | stable points at -1 and +1, ridge at 0, slope -2 per second | stable points at 0 and 180 degrees, pull 0.5 per second | found as two in at least 80% of twins |
| one well and two wells | one well at 0 with slope -1 per second, and the two wells above | one well at 0, and the two wells above | median ratio of fitted to true slope between 0.5 and 2 at each well |

How the bars are read:

1. The mouse's base is 60 units and 200 trials, with a push of 0.5 of the gap between options and a
   removal of 0.5. The fly's base is 16 stretches of 100 frames with 16 columns.
2. The fit takes the position and the step from independent halves of the units, over 20 random
   splits (D-415 item 1).
3. A stable point is called only where the drift just below the crossing is above zero and the drift
   just above it is below zero, each with its 95% interval excluding zero (D-418 item 3). In the
   mouse, stable points are counted between -1.2 and +1.2 (D-418 item 2).
4. The mouse's bars decide whether the route continues. The fly is read against the same bars and,
   where they fail at its base, reported as not readable at its data size (D-418 item 1).
5. The fly's planted grid is extended by doubling from 128 stretches up to a cap of 4,096. Below the
   bars at the cap, its condition is reported as above 4,096, with a projection of the count needed
   and the deposit's own count of jumps and flies (D-418 item 1, D-419 item 1).

The free class of section 7 is held to the same three bars as the named classes. Item 4 of D-423
adds two new bars, specified in a separate proposal and not yet registered:

1. A ring bar: a planted closed set of states, recovered by the free class. Proposed pass count 80
   of 100.
2. An unlisted-shape bar: a planted three-well drift and a planted line of neutral stability, each
   recovered by the free class and each rejected by every named class on held-out likelihood.
   Proposed pass counts 80 of 100 for recovery and 95 of 100 for rejection, for each shape.

Both are proposals for Aarushi's approval and are not registered until she says so.

## 7. The free class

The free class is a drift curve with no shape assumed. It is a smooth curve over the coordinate's
range, such as a spline with fixed knots. It is fitted and scored like the named classes: fitted on
the fit half by the same latent-state likelihood, then scored by held-out log likelihood on the test
half.

There are three outcomes.

1. A named class ties the free class on held-out likelihood. The named class is reported.
2. The free class wins by the registered margin. The result is reported as a stable set of unlisted
   shape, with the drift curve shown and no name given.
3. Nothing passes the stability test. No stable set is reported.

No new named class is added when the free class wins.

No margin is yet registered for the free class. Claude's proposal, for Aarushi's ruling, is the
comparison rule D-421 wrote for the named classes. One class beats another when the 95% t interval,
over test-half sequences, of the difference in their held-out log likelihoods lies above zero. A
named class ties the free class when the free class does not beat it. Where more than one named
class ties, the one with the highest held-out likelihood is reported. The stability test is the call
of D-418 item 3, applied to the fitted curve.

## 8. Order of work

The work runs bio first, then the bridge, then the language models. The compute queue already ruled
keeps its own order (D-423). Its language-model stages are instrument checks that feed step 6.

1. Bio, census and common frame. Gate: Aarushi's reading of both documents.
2. Bio, twins for the fitting tool: the bars of D-415 and D-418 in their queue slot, then the two
   new bars once approved. Gate: the mouse's bars pass, or the fitted-dynamics route closes in this
   paper (D-415 item 5).
3. Bio, fits on read data, the named classes and the free class, each dataset in the common frame.
   Gate: a dataset's fit is reported as a result only at or above the count at which the twins pass,
   and otherwise as not readable at its size.
4. Bio, the law written from what the fits show, at the level of a stable set. Gate: Aarushi's
   ruling. Any registered test on held-out data comes only after a tag and her word "score".
5. The bridge: the language-model side described in the same five objects and units, with twins
   planted in each model's own states. Gate: every object filled or marked as not fillable with a
   reason, and the lens route check passed.
6. Language model, the existence test on fresh episodes, on the cell the task audit selects, along
   the lens direction. Gate: the audit's selection rule, the planted check along the lens direction,
   and a tag before the run. The audit of 14 December selected no cell in either model (D-428).
7. Language model, the shape test (section 9). Gate: the existence test finds a held state in at
   least one model.

## 9. The language-model side in the same frame

The five objects for the cued form:

1. The task and its options. The prompt states the task, names two words, and gives one of them. A
   gap of 16, 64 or 256 filler tokens follows, then a go signal, and the model answers with one
   word. There are two options.
2. The plan coordinate x(t). At each gap position, the residual-stream state at a given layer is
   projected on the difference between the two words' lens vectors, then centred and scaled (D-416,
   D-417). The registered direction is the lens direction, and the difference of the two answers'
   mean states is a supporting reading. Rule 3 of section 3 is not yet shown: the rehearsal's
   reading predicted the answer in no layer third, and that outcome is void (D-404 item 1).
3. The scale. d prime is the gap between the two options' mean projections over the spread of
   projections across episodes at that position, estimated on the fitting episodes. Option spacing
   puts the two options' means at -1 and +1.
4. The read-out. The answer position reads the gap and gives one of the two words. With the cue
   blocked from the answer position, the answer can only use what the gap holds, and held in the
   wait means information present in the gap states that the answer reads (D-404 item 3).
5. The interventions. A push adds a displacement along the coordinate's direction at the gap
   positions, the replacement step of the existence test. A removal sets the state's component along
   that direction to its mean across episodes. The cue block itself is the condition of the test,
   not an intervention on the held state.

Every language-model answer in this project is read without decoding or sampling (D-431, from the
code as it is). One forward pass gives the logits at the answer position, in 32 bits and capped
where the model caps them. Each of the pair's two words is scored by the log-sum-exp of its
single-token spellings, and the answer is the sign of the difference. No text is generated, so
there is no temperature and no sampling seed. The randomness is in the episodes only, each drawn
from a declared seed.

The clock is the token. Return time is counted in tokens, and the wait's length is the gap in
tokens. All episodes in a cell share one gap length, so no time warping is needed.

After the existence test, the next round is the shape test. It asks the same questions with two,
four and eight options, and with one continuous quantity held across the gap. With more than two
options the coordinate has one direction per pair of neighbouring options, and with a continuous
quantity it follows the quantity's own scale. The shape test runs only if the existence test finds a
held state.

## 10. Findings

Added on 16 December under D-442. Each row is a finding of the forward model's work, with the counts
and lines behind it.

### Where a return rate can be read from fluctuations

Under the adopted lines, a return rate is readable from fluctuations from a pull of 1 over the wait
in Kim 2017 and the Mussells Pires 2024 compass cells, whose persistent state is a heading estimate.
It is readable only from a pull of 2 in DANDI 000363, Chen 2021 and the Mussells Pires goal cells,
whose persistent state is a choice or a heading to steer to. Before 17 December these two kinds were
called heading states and goal states. Inagaki 2019, Daie 2021 and Gao 2018 give no return rate.

The pull is the return rate k times the wait T. The line is the fitted k that 95% of twins with no
pull stay under, 1,000 twins at each noise level, at the highest level. The last four columns give
the percent of planted twins that clear the line and give k and s back within a factor of 1.5. The
bar is 80%.

| dataset | state | wait T | line, k per s | pull 0.5 | pull 1 | pull 2 | pull 4 |
|---|---|---|---|---|---|---|---|
| Kim 2017 | heading | 3.6 s | 0.084 | 69 of 100 | 93 of 100 | 99 of 100 | 97 of 100 |
| Mussells Pires 2024, compass cells | heading | 4.97 s | 0.061 | 59 of 100 | 83.8% of 1,000 | 99 of 100 | 99 of 100 |
| DANDI 000363 | choice | 1.2 s | 0.766 | 0 of 100 | 66 of 100 | 100 of 100 | 100 of 100 |
| Chen 2021 | choice | 1.7 s | 1.042 | 0 of 100 | 0 of 100 | 83 of 100 | 100 of 100 |
| Mussells Pires 2024, goal cells | heading to steer to | 4.97 s | 0.129 | 12 of 100 | 77.2% of 1,000 | 87.4% of 1,000 | 71 of 100 |

Limits of this finding:

1. It says what recordings of these sizes can show. It does not say that the second kind of state
   returns more slowly than the first. The two groups also differ in animals, trials, noise and
   wait.
2. The pulls tried were 0.5, 1, 2 and 4, at one noise value for each dataset. The true edge lies
   somewhere between two of them.
3. The goal cells fall below the bar again at a pull of 4, with 71 of 100, so their range has a top
   as well as a bottom.
4. In the ring nothing pulls along the held angle. The return rate in the three fly rows is that of
   the bump's amplitude, and not of the held angle itself.
5. The twins obey the model. When the recordings were fitted, on 16 December, the ring form did not
   follow the angle's spread in any of the three fly rows. The table says what twins of these sizes
   allow, and not that a return rate was read in those flies.

### Whether the areas around ALM hold the missing part of the lick link

Added on 17 December under D-452. In Chen 2021 the plan coordinate at the end of the delay is tied
to the lick more weakly than the two-well model gives. A test on the read half of DANDI 000363 asked
whether the striatum, the thalamus, the midbrain and the medulla, recorded together with ALM, hold
the missing part. Its rules, its bar and three gates were fixed before any unit outside ALM was
read.

| quantity | four areas | without the medulla |
|---|---|---|
| what the other areas add, as a share of ALM's slope, bar 0.25 | -0.19 (-0.33 to -0.04) | -0.16 (-0.32 to 0.01) |
| sessions, mice, trials | 77, 25, 12,039 | 73, 23, 11,614 |
| units outside ALM | 13,761 | 12,533 |

ALM already carries what these areas carry about the lick. As recorded, ALM with the other areas is
tied to the lick 1.19 times as strongly as ALM alone (1.05 to 1.34). This is the effect of the
number of units, as the rules said before the run.

Limits of this finding:

1. The share lies below zero. ALM's own units, dealt into two groups, gave -0.18 (-0.42 to 0.05), so
   part of it may come from the method.
2. Activity that the areas share and that has no tie to the lick could also push it below zero.
3. The method was replaced once (D-451). The first version failed its first gate, and the second was
   written after ALM's own strengths had been seen and before any unit outside ALM was read.
4. A copy of ALM's state in the other areas is not ruled out. Chen and colleagues 2024 found that
   choice activity in these areas needs input from ALM (reference 20), which fits a copy.

One shared cause for this weak link, the drive share of about half and the own-choice share was
proposed under D-449. It is not supported for the weak link. It stays open for the other two.

### Whether the missing part comes after the go cue

Added on 17 December under D-455. The test asked whether the 100 ms after the go cue say something
about the lick that the 100 ms before it do not, on the read half of DANDI 000363, with every trial
left out in which the tongue or the jaw moves. Its rules and five gates were fixed first (D-454). It
stopped at the third gate, and no spike after the cue was read.

| step | trials |
|---|---|
| open trials of the test | 12,419 in 80 sessions of 25 mice |
| with video frames whose times can be trusted | 11,286 |
| with no tongue or jaw movement up to 120 ms after the cue | 909 |
| of these, in sessions with enough trials to be read | 446 in 10 sessions of 6 mice, where 15 are needed |

So statement 5 of the law is neither supported nor contradicted on this dataset, and the weak link
between the end position and the lick stays unexplained. Looser limits on movement would have left
enough mice. None was adopted, since they let in the movement that the test has to leave out.

The finding is about the mice. The jaw is off its resting place before the cue in 61% of trials, and
the tongue is first seen at a median of 98 ms after it. There is almost no time after the cue in
which the mouth is still.

The proposal is that part of the lick is set as posture during the delay. Nothing here tests it. The
61% counts movement to either side in the last 200 ms before the cue, and the jaw's place has not
been compared with the lick.

### Whether a language model's state across depth is a stable set

Added on 18 December 2026 under D-465. The test is the second version of Part 1 in
`docs/lm/2026-12-17_wait_axes_spec.md`, on gemma-2-2b-it, read at the last token of the prompt in a
task where the answer is the opposite of a cue word. Layers 13 to 23 read the answer. After the
prompt is cut from the slot at layer 15, the slot alone gives 70% correct answers, and the wait runs
from layer 15 to layer 23.

1. A push of one noise unit at layer 15 keeps a median of 0.85 (0.72 to 0.99) at layer 23. 14% of
   episodes return, against 85% in a perfect stable set, and the test had power 0.92 to find a
   quarter left. The state is carried, not returned.
2. Derived, not fitted: a push loses about 15% over 8 layers, a return rate near zero per layer.
3. Pushes of 2 and 3 noise units move the answer, by 0.22 and 0.33 above a random push of the same
   size. Removing the state takes away the whole margin, against 0.03 for a random move.
4. Statements 1 and 6 as written are falsified here (section 5). The wait across depth is
   feedforward and adds no noise of its own.

A draft sentence for the paper, under D-465 item 6 as changed by D-466 item 2. In the mouse, the
persistent state that sets the lick is fitted as a stable set. In a 2B transformer across depth, the
persistent state that sets the answer is not. The difference matches recurrence and noise in the
wait. The mouse's evidence is a return rate fitted from fluctuations in Chen 2021 that passed its
recovery check. No push has been seen to return in the mouse, and DANDI 000363 fails the recovery
check.

### Open questions

1. Where the missing part of the lick link lies (D-452). It could be in areas that were not read,
   such as other cortex, the pons and the cerebellum. No rules are written for that.
2. Whether the jaw's position in the last part of the delay predicts the lick beyond ALM's
   coordinate, by the split-half method of D-451 (D-455). No rules are written and nothing is run.

## References

Added under D-425, with reference 19 added under D-436, reference 20 under D-452 and references 21
to 24 under the request for D-457. Only these references are cited. Each one that has not been read
in full says so.

1. Khona and Fiete 2022, attractor and integrator networks in the brain. doi
   10.1038/s41583-022-00642-0. Read in part, in the authors' version, arXiv 2112.03978, from which
   the quotation comes.
2. Inagaki, Fontolan, Romani and Svoboda 2019, discrete attractor dynamics in ALM. doi
   10.1038/s41586-019-0919-7.
3. Galgali, Sahani and Mante 2023, residual dynamics. doi 10.1038/s41593-022-01230-2.
4. Zylberberg and Strowbridge 2017, mechanisms of persistent activity. doi
   10.1146/annurev-neuro-070815-014006. Not read in full.
5. Brody, Romo and Kepecs 2003, basic mechanisms for graded persistent activity. doi
   10.1016/s0959-4388(03)00050-3. Not read in full.
6. Durstewitz, Koppe and Thurm 2023, reconstructing system dynamics from neural data. doi
   10.1038/s41583-023-00740-7. Not read in full.
7. Vyas, Golub, Sussillo and Shenoy 2020, computation through neural population dynamics. doi
   10.1146/annurev-neuro-092619-094115. Read in part.
8. Sussillo and Barak 2013, fixed points in recurrent networks. doi 10.1162/NECO_a_00409. Not read
   in full.
9. Peixoto and colleagues 2021, decoding and perturbing decision states in real time. doi
   10.1038/s41586-020-03181-9. Not read in full.
10. Safaie and colleagues 2023, preserved neural dynamics across animals. doi
    10.1038/s41586-023-06714-0. Not read in full.
11. Gallego and colleagues 2020, long-term stability of population dynamics. doi
    10.1038/s41593-019-0555-4. Not read in full.
12. Schneider, Lee and Mathis 2023, learnable latent embeddings. doi 10.1038/s41586-023-06031-6. Not
    read in full.
13. Kriegeskorte and Wei 2021, neural tuning and representational geometry. doi
    10.1038/s41583-021-00502-3. Not read in full.
14. Yu and colleagues 2009, Gaussian-process factor analysis. doi 10.1152/jn.90941.2008. Not read in
    full.
15. Jazayeri and Ostojic 2021, intrinsic and embedding dimensionality. doi
    10.1016/j.conb.2021.08.002. Not read in full.
16. Walther and colleagues 2016, reliability of dissimilarity measures. doi
    10.1016/j.neuroimage.2015.12.012. Not read in full.
17. Wang, Narain, Hosseini and Jazayeri 2018, temporal scaling of cortical responses. doi
    10.1038/s41593-017-0028-6. Read in part.
18. Williams and colleagues 2020, time warping of neural recordings. doi
    10.1016/j.neuron.2019.10.020. Not read in full.
19. Barbosa and colleagues 2020, persistent activity, activity-silent dynamics and serial biases in
    working memory. doi 10.1038/s41593-020-0644-4. Read in part.
20. Chen and colleagues 2024, brain-wide neural activity underlying memory-guided movement. doi
    10.1016/j.cell.2023.12.035.
21. Lohmiller and Slotine 1998, contraction analysis for nonlinear systems. doi
    10.1016/S0005-1098(98)00019-3. Read in part, in the authors' copy, sections 5 and 6.
22. Goldman 2009, memory without feedback in a neural network. doi 10.1016/j.neuron.2008.12.012,
   with a published correction, doi 10.1016/j.neuron.2017.01.007, whose text was not read. Read in
   part.
23. Ganguli, Huh and Sompolinsky 2008, memory traces in dynamical systems. doi
    10.1073/pnas.0804451105. Cited from the abstract.
24. Sussillo and Barak 2013, low-dimensional dynamics in trained recurrent networks. doi
    10.1162/NECO_a_00409. Cited from the abstract.
