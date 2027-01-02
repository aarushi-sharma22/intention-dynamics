# The simulation layer: two trained recurrent networks, a specification

Status: written on 1 January 2027 under item 3 of Aarushi's queue of that day (D-515) and revised
the same day to her ruling on its six points (D-516 item b), before anything was built or run.
Under that ruling a timing pass of 500 steps ran first (section 9). Under D-517 the stopping rule is
the performance bar with no ceiling set by time, and training runs in blocks (section 11).
Every result this layer gives is a model row in the evidence table, marked "model", and it is
evidence about the networks and not about any animal.

## 1. What the layer is for

The law is read on animals whose state cannot be set, silenced at will or run past its trained
wait. A trained network can be all three. Two networks are trained in the form of Driscoll, Shenoy
and Sussillo 2024 (Nature Neuroscience, doi 10.1038/s41593-024-01668-6, PMC11239504), one on
the mouse's task and one on the monkey's, and every reading of the law is run on each in full, on
trials the network was never trained or fitted on. Each reading is the same one the animals get, so
a network's row can be set beside the animal's in one table. The networks are not fitted to any
animal's neurons, and nothing in them is read from a held-out half.

## 2. The network, as in Driscoll and colleagues

1. A leaky recurrent network, their "vanilla" form. The state h of N units follows
   h(t+1) = (1 minus g) h(t) + g softplus(W_rec h(t) + W_in u(t) + b_in + noise), with g = 0.2,
   their value, and a readout z(t) = W_out h(t) + b_out.
2. N = 256 units, softplus, W_rec started at 0.8 times the identity, their "diagonal" start. They
   report networks of 128 and of 256 units.
3. Private noise on each unit's input with standard deviation 0.158, and noise on every input with
   standard deviation the root of 0.1, both theirs.
4. The paper fixes g = 0.2 and does not state the time step in the parts read. This layer sets the
   step to 25 ms, a declared choice (D-516), so the unit time constant is 125 ms, and every
   duration of both animals' tasks is a whole number of steps. The animals' 50 ms bins are two
   steps. Every result is given in steps and in seconds.
5. Inputs: a fixation input, 1 until the go cue and 0 after, one stimulus modality as a pair
   (A sin of the angle, A cos of the angle) with strength A, and no rule input, since each network
   does one task. Outputs: a fixation output and a response pair (sin, cos) read as an angle.
6. Written in PyTorch on the Mac's CPU. Their code is TensorFlow. No code of theirs is used.

## 3. The two tasks, in the network's own steps

| | mouse network | monkey network |
|---|---|---|
| fixation before the stimulus | 0.5 s, 20 steps | 0.5 s, 20 steps |
| stimulus | a sample at angle 0 or 180 degrees, 1.3 s, 52 steps | a target at 45, 135, 225 or 315 degrees, 100 ms, 4 steps |
| wait | Chen 2021's delay, the trained length L of 1.7 s, 68 steps | 1.25 or 1.55 s from the target's end, 50 or 62 steps, mixed, as Monkey W |
| go cue | the fixation input falls to 0 | the same |
| response | 0.5 s, 20 steps, the response angle held at the sample's side | 0.5 s, 20 steps, the response angle held at the target's |
| correct | the response angle within 90 degrees of the sample's side | the response angle within 18 degrees (pi over 10, theirs) of the target |

In training the mouse network's wait is drawn uniformly from 0.5 L to L, 34 to 68 steps, so that
the go cue's time cannot be learned, and L is the trained length. The monkey network is trained and
read on Monkey W's four targets alone, 45, 135, 225 and 315 degrees (D-516), and its trained length
is its longer wait, 1.55 s, 62 steps. The sample's strength A is drawn from 0.2 to 1.6 in training,
so that weak samples exist on which choices vary.

## 4. Training and its stopping rule

1. Adam at a learning rate of 0.001, moment decays 0.9 and 0.999, batches of 64 trials, all theirs.
2. The loss is their masked squared error: weight 0 over the first 100 ms of the response, 5 over
   the rest of the response, 1 elsewhere, and twice as much on the fixation output. L2 penalties of
   0.000001 on the activity and on every weight matrix, their chosen level.
3. Stopping rule, under D-517: every 500 steps the network is run on 2,048 new trials at full
   strength, drawn from a stream that training never uses. Training stops when it is correct on at
   least 90% of them at two checks in a row, or at 200,000 steps. A network that stops at the bar
   counts as trained, and one that reaches 200,000 steps does not. Its share on a further 2,048 new
   trials is reported beside it. The first rule, the check loss with a patience of 10 checks, was
   replaced before any network trained.
4. Five networks for each task (D-516), from five seeds declared before training: the weights'
   starts from seeds 1 to 5, with training trials from 20270110 plus the seed for the mouse network
   and 20270120 plus the seed for the monkey's. A network that is not trained by the rule above is
   reported and replaced by the next seed, 6, 7 and 8, at most three replacements for each task.
5. A reading is made on each network. The reading of record is the mean over the five networks
   with its 95% t interval over networks, and each network's own reading over its 10 blocks is
   reported beside it.

## 5. The trials the readings use

No reading uses a trial the network was trained on. Two further sets are drawn after training with
their own seeds, a fitting set, on which every line and every rule's settings are fixed, and a
scoring set, on which every reading is made, each of 4,096 trials at the design of section 3 unless
a reading says otherwise. The scoring set is split into 10 blocks of equal size, and the blocks
stand in for sessions in every interval, with the t interval over 10 blocks, as the monkey rules use
over W's 10 sessions.

## 6. The readings, each as the animals have it

Each reading is the animals' as registered, with the network's trials in place of theirs.

1. The line (tier 1). As the monkey rules' (a): ridge on the last 300 ms before the go cue of the
   fitting set, one line for the mouse network's two sides and one for each pair of the monkey
   network's opposite targets. The scoring set is read across the wait. Bar: the share told right
   less one half has its lower end at or above 0.10 and lies above the line from 400 deals of the
   sides.
2. The return rate from wandering (tier 2). As the monkey rules' (b): one spread curve of single
   trials' positions over the wait, fitted for k and s, with the flat twins' line for k and the
   recovery of planted values reported beside it. Unlike the animals, the network's wait can be
   lengthened, so the curve is also read on scoring trials run at 2 L with no go cue, which is what
   gives (b) its reach here.
3. The push, returned or carried. As the monkey rules' (c), (d) and (f): a pulse added to the
   input of a declared tenth of the units, chosen with seed 3, for 150 ms, 6 steps, at the middle of
   the wait, at three strengths that move the state 1, 2 and 3 noise units along the line on the
   fitting set (D-516). The noise unit is the animals': one side's spread along the line in a 50 ms
   bin over the wait. (c)'s displacement 0.2 to 0.3 s after the pulse's start, (d)'s share left at
   the go cue with its returned or carried call, and (f)'s part off the line. The mouse network also
   gets Finkelstein's push, a second sample of the other side, 100 ms, at the wait's start, middle
   and end, as description.
4. Position against choice (tier 3). Mouse network: on scoring trials with a weak sample, where
   choices vary, the last position's side against the choice made, with 400 deals of the choices
   within a strength as the null. Monkey network: as the monkey rules' (e), the response angle's
   lean on the last position along its pair's line, about its target's means, with 400 deals of the
   responses within a target. Unlike the animals, no response here is cut off by a target window.
5. Removal (tier 4). The state is removed by setting a declared share of units to zero over the
   whole wait, 25%, 50% and 100% chosen with seed 4 (D-516). The same shares of the units with the
   largest weights on the line are read beside it as description. The cost is the drop in correct
   choices above chance for the mouse network, and the rise in angle error for the monkey's. Bar:
   the 95% interval lies above zero at 50% of the units.
6. No ceiling. The scoring set is run at waits of 1, 1.5, 2 and 3 times the trained length, with
   the go cue at the end of each, and for the mouse network also at DANDI 000363's 1.2 s, 48 steps
   (D-516). The line, the choices and the margin are read at each. The margin is the response
   output's component towards the correct side or target, averaged over the response after its
   first 100 ms and over trials. Bar, as in Part 4 (D-516): the margin at 3 times the trained wait
   is at or above half the margin at the trained wait, and the lower end of the ratio's interval is
   at or above one half. The mouse network's 3 times is 5.1 s, 204 steps, and the monkey network's
   4.65 s, 186 steps.

## 7. Twins, in the same form as for the animals

Before any bar is fixed, each reading is run on twins: simulated trials that copy the network's
measured noise from the fitting set and its scoring set's counts, with the effect planted at known
sizes. For the line, sides dealt at random. For (b), planted k and s with the recovery of 100
counted. For the push, the (c) item 5 form, a return planted at k across Chen 2021's interval and a
stay, with the calls counted. For position against choice, a lean planted at 0, 0.1 and 0.3 of its
largest size. For removal, a cost planted at 0 and at 5 points. The power of each reading is
reported before the reading runs. A reading below 40% power is description, the rule D-512 set for
W's two-delay comparison, proposed here for every reading.

## 8. Rows in the evidence table

Each network gives one row, "mouse network, model" and "monkey network, model", with one cell for
each of the six readings, filled as passed, not met, unreadable with its reason, or not run. A cell
says nothing about an animal. Where a network passes a reading its animal cannot read, such as
removal in the monkey, the cell shows only that the reading can be passed by a system built this
way.

## 9. Time on the Mac's CPU

Under D-516 the timing pass of 500 steps for each task ran first, on 1 January 2027 on battery, with
`scripts/bio/sim_networks.py timing` at c769cc3 (record `reports/bio/sim/timing.json`). The full
run goes ahead on mains only if the pass puts it under 5 hours.

| | mouse network | monkey network |
|---|---|---|
| one process on three threads, seconds a training step | 0.133 | 0.070 |
| three processes at once on two threads each, seconds a step for each, a 100-step check | 0.257 | 0.149 |
| correct at full strength after 500 steps, of 512 trials | 95.9% | 8.6% |
| the stopping rule's fewest steps, the best at the first check and 10 checks after | 5,500 | 5,500 |
| the stopping rule's ceiling, 200,000 steps, on one process | 7.4 hours | 3.9 hours |

Three processes at once give about one and a half times the throughput of one. With the readings
and twins taken at half an hour, the ten networks fit under 5 hours only if, on average, the mouse
networks stop by about 12,000 steps and the monkey networks by about 40,000, since 5 times 0.257 s
times 12,000 and 5 times 0.149 s times 40,000 make about 12.6 hours of process time, or 4.2 hours on
three processes. The stopping rule does not bound the steps below its ceiling of 200,000, and the
monkey networks are far from trained after 500 steps, so the pass cannot put the whole under 5
hours. Under this section's rule that is reported and nothing trains.

## 10. The ruling on the six points, D-516 item b

1. The mouse network's trained length is Chen 2021's 1.7 s, 68 steps, with DANDI 000363's 1.2 s
   among the no-ceiling waits.
2. Five networks for each task.
3. The step of 25 ms, recorded as a declared choice, with results in steps and in seconds.
4. The monkey network on the four targets alone.
5. The no-ceiling bar as in Part 4: the margin at three times the trained wait at or above half the
   margin at the trained wait, with the lower end at or above one half.
6. Pushes of 1, 2 and 3 noise units at the middle of the wait, and removal of 25%, 50% and 100% of
   the units for the whole wait.

## 11. Training in blocks, D-517 item 1

1. No step ceiling is set by time. The stopping rule is section 4's bar met at two checks in a row,
   with the cap of 200,000 steps.
2. Training runs on mains, one network at a time, in blocks of at most 3.5 hours. A checkpoint of
   the weights, the optimizer and both trial streams is saved at every check, every 500 steps, and
   a block resumes from the last one, so a network trained in blocks is the network trained
   without a break (the tests check this on a network of 8 units). A block ends early and saves
   when the Mac leaves mains power, and does not start on battery.
3. Mouse seed 1 and monkey seed 1 train first, to the bar or the cap, and their steps and hours are
   reported before the other eight seeds run.
4. The readings code of sections 5 to 7 is written, committed and tested on a network of a few
   units before any trained network is read.

## 12. Readings the spec leaves open, fixed in the readings code before any network is read

The readings of section 6 are `scripts/bio/sim_readings.py`, tested on networks of 8 and 16 units
(`tests/bio/test_sim_readings.py`) before any trained network is read, as D-517 asks. No reading
runs before its twins' power is reported (section 7). These choices are fixed in the code, as the
monkey rules fixed theirs in each script before its step ran.

1. A network's unit is one of its 256 states. A state's value in a 50 ms bin is its mean over the
   bin's two steps, with no square root, since the states are rates and not counts.
2. Every set is drawn from its own key after training, and runs compared trial by trial, with and
   without a push or a removal, use the same trials and the same noise. Each set is split in order
   into 10 blocks of 409 or 410 trials.
3. (a) The line is fitted on the fitting set's last 300 ms before the go cue, six 50 ms bins a
   trial, by the monkey rules' ridge with its penalty chosen by five inner folds over trials. Its
   400 deals deal the sides among the fitting set's trials, refit the line at the same penalty and
   read the scoring set against its true sides.
4. (b) runs on its own sets at the trained length L, 68 steps for the mouse network and 62 for the
   monkey's, and at 2 L, with the forward model of Chen 2021 (D-437, D-442). A block is a session,
   the two sides of a line are the two options, and the unit is the fitting set's correct trials'
   mean over the last 100 ms. The twins' sessions carry twice a block's trials, half of which set
   the twin's unit, as the fitting set does for the network. A fit needs 2 blocks with correct
   trials on both sides.
5. The push runs on its own sets at L. The pulse starts 3 steps before the middle of the wait, on a
   tenth of the units chosen with seed 3, along the trial's line restricted to those units and away
   from the trial's own side. Its three strengths are set on a fitting push set of 2,048 trials so
   that the state's mean displacement along the line at the pulse's end is 1, 2 and 3 noise units.
   A condition is a strength, its cells the sides of each line, its halves dealt with seed 5. (d)
   takes its cells within blocks and leaves out one block at a time. (f)'s unit is the root of the
   total variance of the unpushed states off the line within cells.
6. The mouse network's second sample of the other side runs at full strength, 1.6, on trials of
   full strength.
7. The mouse network's position against choice runs at the strengths of 0.025, 0.05, 0.1 and 0.2
   at which the share correct on 2,048 fitting trials lies between 0.55 and 0.95. The last
   position's side and the choice are each taken about their cell's mean, the cell being the
   strength and the sample's side, and the slope of the choice on the side is read. A network with
   no such strength is unreadable there.
8. Removal runs on its own set at the training design, the units silenced from the stimulus's end
   to the go cue. The units with the largest weights are ranked by the root of their squared
   weights over the network's lines.
9. No ceiling runs one set at each wait, with the go cue at its end. The ratio's interval is the t
   interval over blocks of each block's ratio.

## 13. The twins as their code fixes them, before any network is read

The twins of section 7 are `scripts/bio/sim_twins.py`, tested on networks of 8 and 16 units
(`tests/bio/test_sim_twins.py`). They read only each network's fitting sets, which section 5 allows
for every setting, and take each read set's counts from its design without running the network.
Each network's twins are recorded as `reports/bio/sim/twins_TASK_seedSEED.json` before its readings
run. A reading below 40% power is description. These choices are fixed in the code.

1. The line. Each side's mean and spread of the last position are copied from the fitting set. The
   power is the share of 1,000 twins at the scoring set's counts whose interval over blocks has its
   lower end at the floor of 0.10 or above, and the false pass is the same share with the sides
   dealt at random.
2. (b). The twins copy each fitting block's reading noise, V0 and the flat s over the span every
   fitting trial's wait covers, 17 bins for the mouse network and 25 for the monkey's, and take the
   (b) set's counts. The flat line is the reading's. 100 twins are planted at each of Chen 2021's
   three rates, 1.47, 3.38 and 6.10 per second, at the flat s. The power is the share whose k clears
   the flat line, and a rate is readable only where 80% of its twins bring k and s back within a
   factor of 1.5.
3. The push. A trial's early shift is the planted size, 1, 2 or 3 noise units, with noise of one
   noise unit, and its late shift keeps exp(-k t) of both, t being the time from the middle of
   (c)'s window to the middle of the last 100 ms, with fresh noise making up the rest. The return is
   planted at Chen's three rates and the stay at a share of 1, and (d)'s calls over 1,000 twins are
   counted. The network's paired runs share their noise, so this power is a lower bound.
4. Position against choice. For the mouse network each cell's share of positions and of choices on
   the plus side is copied at the strengths the reading would choose, and the choice leans on the
   position's side with a slope of 0, 0.05 and 0.15, a tenth and three tenths of the largest, 0.5.
   For the monkey network each target's spread of the last position and of the landing is copied,
   and the landing leans on the position at a correlation of 0, 0.1 and 0.3. 200 twins each, with
   the reading's 400 deals.
5. Removal. Costs of 0 and 5 points are planted, 5 points of share correct for the mouse network
   and 5 degrees of error for the monkey's, over 1,000 twins. The twins draw the intact and removed
   trials apart where the network pairs them, so this power is a lower bound too.
6. Only the line, (b), the push, position against choice and removal have twins. The flip is
   description, and no ceiling has a bar of its own on the margin.

## 14. The readings of record over five networks, fixed before any network is read

Section 4 item 5 makes the mean over a task's five networks, with its 95% t interval over networks,
the reading of record. `scripts/bio/sim_summary.py` (`tests/bio/test_sim_summary.py`) writes it as
`reports/bio/sim/summary_TASK.json`. These choices are fixed in the code.

1. Each reading's bar is applied to the interval over the five networks in place of the interval
   over blocks, and a dealt or flat line is the mean of the networks' lines.
2. A network whose reading is unreadable is left out of the mean, and the record is unreadable
   where fewer than 3 of the 5 networks are readable.
3. A network's reading is a test where its own twins give 40% power or more, and the record is a
   test where the mean of the five networks' powers is 40% or more. Below that it is description.
   The power is taken at the line's measured separation, at Chen 2021's 3.38 per second for (b)
   with 80% of those twins recovered and for the push's return, the push's power being the smaller
   of its shares called right at that return and at a stay, as the monkey rules plant (c)'s twins
   where (b) gives no k (D-512), at a lean of a tenth of its largest for position against choice,
   and at a cost of 5 points for removal. The other planted points are reported beside.
4. The line passes where every line's share told right less one half has its lower end at 0.10 or
   above and its mean above the dealt line, with every window from the third on above its dealt
   line. (b) is readable where the mean k is above the mean flat line and the mean recovery is 0.8
   or more, at L and at 2 L apart, from the fit of both lines together, each line's fit beside. The
   push is called returned where the share left's upper end is below one half, carried where its
   lower end is above, and cannot tell otherwise. Position against choice passes where the slope's
   lower end is above 0 and its mean above the dealt line. Removal passes where the cost at 50% of
   the units has its lower end above 0. No ceiling passes where the mean margin at 3 L is at or
   above half the mean margin at L and the ratio of each network's two margins has its lower end
   at one half or above.

## 15. (b) held for a ruling: the forward model's grid and the networks' curves

The first twins run, on the five mouse networks at 920a1c8 (records at 8fdae34), planted (b)'s
twins at an edge of the forward model's grid. A check on the fitting sets alone,
`scripts/bio/sim_b_grid_check.py` with records `reports/bio/sim/b_grid_check_TASK.json`, shows why.

1. The networks' spread shrinks across the wait. Over the span every fitting trial's wait covers,
   in units where the options sit at plus and minus 1, the mouse networks' pooled curve falls from
   0.007 to 0.046 at the wait's start to 0.0025 to 0.0061 at its end, and the monkey networks' from
   0.066 to 2.24 to 0.037 to 1.86.
2. On the animals' grid, whose s runs from 0.15 to 5 a wait and whose V0 from 0.01 to 1.2, the
   fitted s sits at the grid's lowest for all five mouse networks and for monkey seeds 1, 4 and 5.
   Mouse seed 3's V0 lies below the grid and monkey seed 3's above it. The misfits are 0.8 to 6.5 of
   the pooled curve's standard errors for the mouse networks and 7.4 to 24.9 for the monkey's.
3. A fit with k held at zero cannot give a curve that shrinks. Its s is the grid's lowest on nine
   networks and the grid's highest on monkey seed 3. The flat twins' levels of D-442 and D-506,
   half to twice that s, are then set by where the grid ends and not by the network.
4. On the grid carried down to a sixteenth of its lowest s and to a V0 of 0.0005, four mouse
   networks fit s inside the grid, 0.073 to 0.079 per root second, with k of 2.4 to 3.2 per second,
   and mouse seed 4 fits at the new lowest s with a misfit of 9.6. Four monkey networks give k of
   1.43 to 1.49 and s of 0.062 to 0.063 with misfits of 8.9 to 51.7, and monkey seed 3's V0 stays
   above the grid. The fit with k held at zero again goes to the lowest s on eight networks.

(b) at L and at 2 L is held on every network until a ruling, and the readings and twins run with it
held (`without-b`). The other readings do not use the forward model. Nothing of (b) has been read on
a scoring set.

## 16. The readings, with (b) held

The ten networks were read at 2f2a195 with (b) held, each after its twins record, on mains, in 57
to 99 s each (twins at 8fdae34 and 0e2a91b, readings and summaries at ef997e4). Every reading with a
bar has 99.5% power or more on every network at its point of record, so each is a test. The reading
of record is the mean over five networks with its 95% t interval over networks. No figure is drawn.

| reading | mouse network | monkey network |
|---|---|---|
| the line, last 100 ms, share told right less one half | 0.500 (0.500 to 0.500), dealt line 0.062 | 0.500 (0.499 to 0.500) on each pair, dealt lines 0.079 and 0.076 |
| the line across the wait, from the third window | every window above its dealt line | window 3 below its dealt line on each pair, 0.195 against 0.255 and 0.253 against 0.394 |
| the line, record | passed | not met |
| (b) | held, section 15 | held, section 15 |
| push, share left at the go cue | 0.072 (0.011 to 0.132), returned, 3 conditions passing on every network | 0.030 (0.016 to 0.043), returned, 3 conditions passing on every network |
| (f), the part off the line, description | 0.016 to 0.045 over the three sizes | 0.029 to 0.073 over the three sizes |
| position against choice, slope | 0.401 (0.327 to 0.474) of a largest 0.5, dealt line 0.009, passed | 1.732 (1.421 to 2.043), dealt line 0.150, passed |
| removal at 50% of the units | 0.491 (0.055 to 0.927) in share correct, passed | 80.4 (72.1 to 88.8) degrees of error, passed |
| no ceiling, margin at 3 L over margin at L | 1.192 (0.690 to 1.693), passed | 1.065 (-0.043 to 2.173), not met |
| the flip, description | 100% correct at the wait's start, middle and end | not run |

1. The monkey line reads each pair perfectly over the last 100 ms on every network. Its bar fails at
   window 3, 300 to 400 ms after the target, the first window the bar covers, on four of the five
   networks, and seed 5 passes. Early in the wait the target's own trace is large along almost any
   direction, so the dealt lines at window 3 run from 0.11 to 0.45 on the failing pairs, and the
   line fitted on the last 300 ms reads that early state less well.
2. The monkey networks split at 3 L. Seed 1 loses the target, with a ratio of -0.03 and 4.8%
   correct, seeds 2 and 3 fall partway, to 0.59 and 0.83, and seeds 4 and 5 rise, to 1.77 and 2.16.
   The record's lower end is below one half.
3. The mouse networks' removal costs at 50% are 0.000 on seed 2, 0.991 on seed 3, whose removed
   network chooses the wrong side, and 0.45 to 0.51 on the other three. The interval is wide and
   above 0.
4. A full-strength second sample of the other side, 100 ms long, leaves every mouse network's choice
   correct at each of the three times.
5. These are model rows and say nothing about any animal. The evidence table's cells for the two
   networks stay "not run" until a ledger row decides them, as the table's form, item 4, asks.

## 17. The twin check on the bar and the contraction rate, declared under D-521 before either runs

The ruling numbered D-521 asks for two readings on the ten networks, each with its twins first. A
timing run of 5 twins a rate on seed 1 of each task, and the chain check of item 3, were seen on
the fitting sets before this section was written. A timing run of the contraction twins, 10 a rate
on seed 1 of each task, was seen on the fitting sets too. No scoring set has been read.

1. The twin check on the bar of the ruling numbered D-520 is `scripts/bio/sim_b_bar_twins.py`,
   with records `reports/bio/sim/b_bar_twins_TASK.json`, on the fitting sets only. Each network's
   fitting set over the span every fitting trial's wait covers, both lines together, is fitted on
   the extended grid as the bar fits it. Twins of that set, each block's trials doubled and its
   reading noise kept as (b)'s twins have them, are planted at the network's own fitted s and first
   bin at each of Chen 2021's 1.47, 3.38 and 6.10 per second, 200 twins a rate, and each is judged
   as the bar judges the network. A twin misses the bar in a form when its misfit in that form, the
   root mean square or the largest single bin, is above 3. Twins whose fit leaves the grid are
   counted apart, since the grid's edges are the bar's other condition and no threshold moves them.
2. The bar is recorded as too strict in a form if more than 5% of any network's 600 twins miss it
   in that form. Every network's bar in that form then becomes the 95th percentile of its own 600
   twins' misfit in that form, the grid condition unchanged, and the record gives which networks'
   fitting set fits pass it. This is the bar the ruling asks to be declared before any scoring set
   is read, and its record is committed before the contraction rate reads one.
3. Beside the check go each rate's recovery, the share of twins whose k and s both come back within
   a factor of 1.5, and a check of the forward model's chain. The chain check sets the state's
   variance on the 201 positions the table's chain uses beside a direct simulation of the two-well
   form at the network's own s and first bin and beside the same chain on 1,601 positions.
4. The contraction rate is `scripts/bio/sim_contraction.py`, with records
   `reports/bio/sim/contraction_twins_TASK.json` and `reports/bio/sim/contraction_TASK.json`. The
   spread is (b)'s curve, and the rate c is the one rate in V(t) = V_end + A exp(-2 c t), fitted
   with (b)'s weights, V_end and A free, c on 2,001 steps even in log from 0.02 to 100 per second. A
   deviation from a side's mean then shrinks as exp(-c t), the rate the two-well form's k gives near
   a well. The free V_end takes up any constant the reading noise leaves. c is given per step, at
   the declared step of 25 ms, and per second. A c at either end of its steps is unreadable.
5. Its twins plant a linear return at each of Chen's three rates with each network's own noise,
   sigma^2 = 2 c V_end from its fitting set, its first bin and its fitting set's reading noise, with
   the contraction set's counts at L, 200 twins a rate. A twin recovers when its c lies within a
   factor of 1.5 of the planted rate. A network's twins pass when 80% or more recover at each rate.
6. The reading runs once, on each network whose twins pass, on its own set, key 21, 4,096 trials at
   L, drawn after training and never read before. It does not use (b)'s own set, key 12, which stays
   closed so that any bar for (b) can still be fixed before (b)'s set is read. As for the animals'
   k, a network's c is readable only where 200 twins planted at its own c, noise and first bin, with
   that set's reading noise and counts, recover it in 80% or more. The record over networks is
   section 14's, the mean over the readable networks with its 95% t interval, with 3 readable
   networks or more. The monkey lines apart, and the misfit of the fitted curve in its own standard
   errors, are description.
7. No figure is drawn. The evidence table does not change until a ledger row decides its cells.

## 18. The twin check on the bar and the contraction rate, the results

Both ran on battery at bc0931c. The twin check took 343 s for the mouse networks and 475 s for the
monkey's, the contraction twins 76 s and 68 s, all on fitting sets, and their records were
committed at 01e636a before any scoring set was read. The contraction rate then read its own set,
key 21, once, in 54 s and 60 s. (b)'s set, key 12, is still closed. No figure is drawn.

The twin check, in the root mean square form. The twins' k is the median at 1.47, 3.38 and 6.10.

| network | its misfit | in the grid | twins missing 3 | twin bar | recovered at the three rates | twins' k | passes the twin bar |
|---|---|---|---|---|---|---|---|
| mouse 1 | 0.64 | yes | 100% | 194.8 | 0, 1.00, 0 | 2.87, 2.39, 2.56 | yes |
| mouse 2 | 6.12 | yes | 100% | 172.2 | 0, 1.00, 0 | 2.87, 2.39, 2.52 | yes |
| mouse 3 | 5.95 | yes | 100% | 110.0 | 0, 1.00, 0 | 3.45, 3.11, 3.25 | yes |
| mouse 4 | 10.32 | no | 100% | 547.3 | 0, 0, 0 | 2.60, 2.10, 2.18 | no, outside the grid |
| mouse 5 | 4.17 | yes | 100% | 209.4 | 0, 1.00, 0 | 2.92, 2.47, 2.74 | yes |
| monkey 1 | 17.83 | yes | 94% | 10.5 | 0, 0, 0 | 2.21, 2.49, 3.08 | no |
| monkey 2 | 49.94 | yes | 95% | 15.1 | 0.01, 0, 0 | 2.11, 2.24, 2.78 | no |
| monkey 3 | 7.46 | no | 0% | 1.7 | 0.07, 0, 0 | 0.65, 0.68, 0.80 | no, outside the grid |
| monkey 4 | 34.36 | yes | 67% | 334.2 | 1.00, 0, 0 | 1.77, 1.57, 1.80 | yes |
| monkey 5 | 8.99 | yes | 46% | 5.5 | 0, 0, 1.00 | 2.59, 3.53, 4.85 | no |

1. More than 5% of the twins miss the bar on nine networks in the root mean square form and on all
   ten in the largest bin form, so under section 17 item 2 the bar is recorded as too strict in both
   forms. Under each network's own twin bar, mouse seeds 1, 2, 3 and 5 and monkey seed 4 pass on
   their fitting sets, the same five in both forms.
2. The same twins show that the two-well fit does not return the rate planted. On every mouse
   network the twins' median k lies between 2.1 and 3.5 per second whether 1.47, 3.38 or 6.10 is
   planted. Recovery is 0 at 1.47 and 6.10, and it is 1.00 at 3.38 on four networks only because
   3.38 lies within a factor of 1.5 of that band. On every monkey network recovery is 0.07 or less
   at two rates or more.
3. On mouse seeds 1, 2, 3 and 5 the chain on 201 positions overstates the two-well form's variance
   by up to 13% to 27% at 1.47, 44% to 73% at 3.38 and 92% to 129% at 6.10, and the chain on 1,601
   positions comes within 5% of the simulation. On mouse seed 4, whose s sits at the grid's floor,
   it overstates by up to 108%, 739% and 2,683%, and 1,601 positions are still 13% to 124% off. On
   monkey seed 4 it overstates by up to 38%, 74% and 115%. On the other monkey networks the chain is
   within 10%, and their twins miss with fits that leave the grid or a k that does not come back.
   This check does not separate the cause there.
4. A (b) read under the twin bar would read a k that its own twins show is not recovered. Nothing of
   (b) has been read on a scoring set.

The contraction rate. Twins give the share recovered at 1.47, 3.38 and 6.10. The fitting set's c
is over the span every fitting trial's wait covers, the reading's over L.

| network | fitting set c per s | twins | c per s | c per step | misfit | own recovery | readable |
|---|---|---|---|---|---|---|---|
| mouse 1 | 1.93 | 1.00, 1.00, 1.00 | 2.37 | 0.059 | 1.18 | 1.00 | yes |
| mouse 2 | 1.76 | 1.00, 1.00, 1.00 | 2.36 | 0.059 | 2.30 | 1.00 | yes |
| mouse 3 | 1.01 | 1.00, 1.00, 1.00 | 1.71 | 0.043 | 0.93 | 1.00 | yes |
| mouse 4 | 1.29 | 1.00, 1.00, 1.00 | 1.07 | 0.027 | 1.14 | 1.00 | yes |
| mouse 5 | 1.30 | 1.00, 1.00, 1.00 | 1.86 | 0.046 | 1.28 | 1.00 | yes |
| monkey 1 | 2.02 | 1.00, 1.00, 1.00 | 2.18 | 0.055 | 11.31 | 1.00 | yes |
| monkey 2 | 1.74 | 1.00, 1.00, 1.00 | 2.00 | 0.050 | 13.78 | 1.00 | yes |
| monkey 3 | 3.12 | 1.00, 0.91, 1.00 | 3.20 | 0.080 | 3.07 | 0.76 | no |
| monkey 4 | 0.90 | 1.00, 1.00, 1.00 | 1.09 | 0.027 | 11.25 | 1.00 | yes |
| monkey 5 | 2.39 | 0.99, 1.00, 1.00 | 2.52 | 0.063 | 1.70 | 1.00 | yes |

5. The twins pass on all ten networks. The mouse record is 1.87 (1.21 to 2.54) per second over five
   readable networks, 0.047 (0.030 to 0.063) per step, a deviation from a side's mean halving in
   0.37 s. The monkey record is 1.95 (0.97 to 2.93) per second over four readable networks, 0.049
   (0.024 to 0.073) per step, halving in 0.36 s. Monkey seed 3's own twins recover its rate in 76%.
6. The single exponential meets the mouse curves within 0.9 to 2.3 of their standard errors. It
   misses three of the four readable monkey curves by 11 to 14, so there the one rate summarises a
   curve of another shape. The monkey lines apart give 0.78 to 2.84 per second on the readable
   networks.
7. These are model rows and say nothing about any animal. The evidence table is not changed.

## 19. The noisy networks, declared before any of them trains

Item 1 of Aarushi's queue of 1 January on noisy networks asks for the ten networks trained again
with more noise, their noise set so that their wandering matches the animals', and every reading
run on them. The networks of sections 2 to 18 already carry private noise on each unit's input,
0.158, and noise on every input, the root of 0.1, both Driscoll's, in training and at test (section
2 item 3). So the retrain raises the private noise. Nothing of this section has run, and it
runs only on Aarushi's word, on mains.

1. What changes. The private noise on each unit's input, sigma, is raised to one level for each
   task, the same in training and at test and in every set. The input noise, the architecture, the
   tasks, the trial seeds and the keys stay as they are. The stopping rule, the cap, the blocks,
   the checkpoints and the mains guard are D-517's: 90% correct at full strength on 2,048 new
   trials at two checks in a row, a check every 500 steps, the cap at 200,000 steps, 3.5 hour blocks
   on mains. Weights go under data/sim/noisy/ and records under reports/bio/sim/noisy/.
2. The animals' wandering. The queue measures it as a share of the gap between the two options
   over the wait, s over 2 times the root of the wait, with s from (b)'s fit in units where the
   options sit at plus and minus 1. For the mouse this is Chen 2021's s of 1.12 per root second
   (D-443) over the 1.7 s delay, 0.73, the queue's number. For the monkey it is monkey W's s on its
   read half, both pairs together, 0.685 per root second over the 1.55 s wait (b) reads
   (reports/bio/monkey_soldado/tier2.json, D-513, where W's k is not readable and its s is
   measured), 0.43. The networks' waits at L are the same 1.7 s and 1.55 s, so matching the share
   of the gap is matching s.
3. The network's wandering is (b)'s free fit s on seed 1's fitting set, over the span every fitting
   trial's wait covers, both lines together, on the animals' table, Table.build at that span with
   the chain's 201 positions, with 1,000 resamples over blocks on seed 6. Under D-522 item 3 Chen
   2021's k came out the same on 1,601 positions, 3.375 per second, so that table holds at the
   animals' spread (reports/bio/forward/chen_fine.json).
4. Calibration, on seed 1 of each task only. Seed 1 is trained from its own start at sigma of 0.158
   times 2 to the power j over 2, j from 1 to 8, that is 0.223, 0.316, 0.447, 0.632, 0.894, 1.26,
   1.79 and 2.53, climbing from the lowest and stopping at the first level whose s reaches the
   target or whose training reaches the cap. The level chosen is the trained level whose s is
   nearest the target in log. If two trained levels bracket the target, seed 1 is also trained once
   at the level between them by straight-line interpolation of log s on log sigma, and that level is
   chosen if its s is nearer. The chosen level, its s and its ratio to the target are recorded, and
   the level is used for all five seeds of that task.
5. The five seeds then train at the chosen level, each to D-517's bar or cap, seed 1 included as
   its calibration run.
6. The readings. Every reading of sections 5 to 7, 12 to 14 and 17 runs on each noisy network as
   before, twins first, on the same keys, with the noisy sigma at test. (b) runs with its registered
   apparatus, the animals' table, D-442's flat twins from half to twice the network's flat s and
   its recovery at the fitted k and s, at L and at 2 L. The contraction rate runs as D-521 has it,
   its twins first, on its own set, key 21.
7. The declared comparison of tier 2's two readings, at L. The contraction rate gains a 95%
   interval per network, from 1,000 resamples over blocks on seed 6 with c refitted on each. On a
   network where both are readable, the two rates agree if (b)'s k lies within the contraction
   rate's interval and the contraction rate lies within (b)'s k interval. Over five networks the
   two agree if each mean lies within the other's 95% t interval over networks, with 3 readable
   networks or more for each. The comparison is reported per network and over five.
8. The evidence table gains two model rows, "Network on the mouse task, noisy" and "Network on the
   monkey task, noisy", filled only when a ledger row decides their cells.
9. Time. On the quiet networks the mouse took 1,000 steps in 79 to 126 s and the monkey 4,500 to
   5,000 steps in 176 to 198 s. How many steps more noise needs is not known before it trains. At 2
   to 10 times the steps, calibration takes about 20 minutes to 3 hours for the mouse and 30
   minutes to 5 hours for the monkey, the other eight seeds 1 to 6 hours, and the twins and readings
   about 1 hour. A level that never reaches the bar runs to the cap, about 4 to 7 hours for a mouse
   network and about 2 hours for a monkey network. Everything runs on mains.

## 20. D-524's changes to section 19, before any noisy network trains

1. The retrain raises the private unit noise from 0.158, as section 19 has it.
2. The mouse target is 0.73 of the gap, derived from D-443's s of 1.12 per root second over the
   1.7 s delay. The monkey target is W's 0.43 of the gap, from its s of 0.685 over the 1.55 s wait,
   with its interval of 0.08 to 0.97 per root second, which is 0.05 to 0.60 of the gap.
3. A calibration level stops at 20,000 steps. A level not at D-517's bar by then is recorded as
   "not trainable at that noise" and dropped. Each level above it carries more noise, so the climb
   stops at the first level dropped. A dropped mouse level costs about 30 to 45 minutes and a
   dropped monkey level about 15.
4. The chosen level trains five seeds under D-517's rule. Seed 1's calibration run at that level
   stopped at the bar within 20,000 steps, as D-517's rule stops it, so it is seed 1's run.
5. Runs are on mains only. A run may pass 4 hours only on Aarushi's own word, and no such word has
   been given, so the chain stops at a step's end before 4 hours of running and reports.

## 21. What the code adds to sections 19 and 20, before any noisy network trains

scripts/bio/sim_noisy.py runs item 1 of D-523 under D-524, with SIM_VARIANT=noisy so that weights
go under data/sim/noisy/ and records under reports/bio/sim/noisy/. Without that setting every
script runs as before, and the bio tests pass unchanged. These points are not in sections 19 and
20 and are declared here before any noisy network trains.

1. Each network carries its own private unit noise, read at test from its task's calibration
   record, so every reading of section 19 item 6 runs at the chosen level through the same code.
2. A level's reading is section 19 item 3 on the span sim_b_bar_twins uses, 17 bins for the mouse
   (0.85 s) and 25 for the monkey (1.25 s). On the quiet seed 1 networks at 0.158 this reading
   sits at the table's lowest s, 0.15 over the span, on both tasks, so a share read there is only a
   bound. Such a level counts in the climb as below the target, but it neither anchors the
   interpolated level nor is chosen. If no level is read inside the table, the record says so and
   no level is chosen. Where the fitted start variance reaches the table's top, 1.2, the record
   marks it.
3. A level that trains to the bar saves its weights and record before its reading, so a reading
   that stops is read again from those weights, not trained on. The chosen level's weights and
   record are copied to seed 1's.
4. The contraction rate's interval refits c on each of the 1,000 resamples with the point fit's
   weights, over the same grid of c.
5. The chain runs the two tasks side by side, at most three processes. It starts no step off
   mains and no step whose longest expected time would carry it past 4 hours from its start, and
   a training step takes the time left as its block, so the chain stops at a step's end and reports
   where each task stopped. The steps are calibration, seeds 2 to 5, each network's twins then
   readings, the contraction twins then reading, the summary and the comparison.
6. Time. A level's reading took 11 to 12 s on seed 1 of each task at 0.158, so a level's time is
   its training, at most 20,000 steps, about 33 minutes for the mouse and 13 for the monkey at the
   quiet networks' rates. The quiet mouse networks' contraction readings give a share of the gap of
   0.05 to 0.08 (seed 1 0.079), so if the spread grows in proportion to the noise the mouse climb
   reaches 0.73 between the sixth and seventh levels, 1.26 and 1.79, and trains the level between,
   eight levels in all. For the monkey the two readings at 0.158 disagree, the fit at the table's
   lowest s and the contraction reading's noise at 0.17 to 0.61 of the gap with misfits of 11 to
   14, so where its climb stops is not known before it runs. The mouse's calibration is then about
   1 to 4 hours and its seeds 2 to 5 up to about 2 hours, the monkey's about 30 minutes to 1.5
   hours and 1 hour, and the twins and readings about 30 minutes a task. The tasks run side by
   side, so the chain is likely to stop at its 4 hour limit with the mouse unfinished, and report.

## 22. The run, on Aarushi's word of 1 January

Asked whether the chain stops before 4 hours, Aarushi wrote "run on until the mouse finishes,
without main". For this run that replaces the mains and 4 hour limits of section 20 item 5 and
section 21 item 5.

1. The chain runs past 4 hours with no time limit, until both tasks end, the mouse last.
2. It runs off mains. Training runs in sim_networks' battery mode, as the quiet mouse seed 1 did on
   her word of 1 January, in blocks of at most 30 minutes that pause when the charge falls below
   20%. The chain starts no step while the Mac is off mains with a charge below 20%, and waits
   there until the charge allows, so a twin or reading step starts only at 20% or more.
3. Everything else in sections 19 to 21 stands. The word is logged as D-525.

## 23. The shared-noise networks, declared under D-526 item 2 before any of them trains

The ruling numbered D-526 records that the mouse's per-unit calibration has no level inside the
table, and declares a variant for both tasks in which the added noise is shared across units, in
two arms, calibrated to the animal's share of the gap as D-524 has it, with the same caps and rules.
Nothing of this section runs until Aarushi rules on it. Two checks on the quiet seed 1 networks,
their weights and their fitting sets, were seen before it was written. No scoring set was read.

1. What stays. Everything in sections 19 to 21 stays except the added noise: the architecture, the
   tasks, the input noise, Driscoll's private unit noise of 0.158 on every unit in both arms, the
   trial seeds and keys, D-517's bar and blocks, the 20,000 step cap on a calibration level with
   "not trainable at that noise", the climb, the span and table of section 21 item 2, the readings
   of section 19 item 6 and the comparison of section 19 item 7. The shared noise is added to the
   private noise on each unit's input, in training and at test.
2. The size of a level. A level sigma is the shared noise's root mean square on each unit's input,
   the measure of the per-unit levels, so the variants differ only in how the noise is shared over
   the 256 units. Along any unit direction, per-unit noise of sigma puts sigma, and noise of sigma
   per unit shared along that one direction puts sigma times 16, the root of 256. The levels are
   D-524's eight, 0.223 to 2.528, so along the line the first arm's levels run from 3.58 to 40.4,
   above the 0.223 to 2.528 the per-unit levels put there. If the lowest level reads above the
   animal's interval or is not trainable at that noise, the levels below it, 0.158 times 2 to the
   power j over 2 for j from 0 down to minus 8, train from the top down until one reads inside the
   interval or below it.
3. The first arm, along the line. On each trial at each step the shared noise is one standard normal
   draw times sigma times 16 along the unit direction of the fitted line of the trial's own pair,
   the mouse's one pair or either of the monkey's two. The line is section 19 item 3's, fit_lines'
   ridge line over the unit rates. A fitted line exists only on a trained network, so the direction
   follows the network as it trains. It starts at the quiet seed 1 network's fitted line for the
   task, and at every check, every 500 steps, the line is fitted again on the current weights, on a
   set of its own, key 22, 4,096 trials as the fitting set has, and used until the next check. The
   direction of the last check is saved with the weights and used at test, so training and test
   carry the same noise, and its cosine with the readings' fitted line on key 10 is recorded for
   every network. The readout cannot stand in for the line. On quiet seed 1 the cosine between the
   fitted line and the output weights' axis for the same pair is 0.05 for the mouse, and minus 0.06
   and 0.10 for the monkey's two pairs.
4. The second arm, the low-rank subspace. What training learns in the recurrence is the recurrent
   weights less their start, w_rec less 0.8 times the identity. The subspace is the span of that
   matrix's top r left singular vectors, with r the fewest that carry 90% of its squared norm on the
   quiet seed 1 network of the task, 3 for the mouse and 10 for the monkey (3 or 4 and 9 or 10 over
   the five quiet seeds). On each trial at each step the noise is the subspace's basis applied to r
   independent standard normal draws, times sigma times the root of 256 over r, so each unit again
   carries sigma and each direction of the subspace carries sigma times 9.2 for the mouse and 5.1
   for the monkey. The subspace starts at the quiet seed 1 network's and is taken again from the
   current weights at every check, as the line is. The last one is saved and used at test.
5. Calibration. On seed 1 of each task and arm, as section 19 item 4 and section 20 items 2 and 3
   have it, with D-526 item 3's correction: the chosen level is the one nearest the target in log
   among the levels read inside the table whose share of the gap lies inside the animal's interval.
   If none does, no level is chosen and the record says so. The monkey's interval is W's, 0.05 to
   0.60 of the gap. D-524 records the mouse's target without an interval. The one declared here is
   D-443's interval on Chen 2021's s, 0.99 to 1.27 per root second, over the 1.7 s delay, which is
   0.65 to 0.83 of the gap around the target of 0.73.
6. Seeds and readings. The chosen level trains five seeds under D-517's rule, each with its own
   line or subspace following it as items 3 and 4 have it, and every reading of section 19 items 6
   and 7 runs on each network with its own saved direction at test.
7. Records. Weights go under data/sim/shared_line/ and data/sim/shared_rank/ and records under
   reports/bio/sim/shared_line/ and reports/bio/sim/shared_rank/, set by SIM_VARIANT as the noisy
   variant's are. The evidence table gains four model rows, one for each task and arm, filled only
   when a ledger row decides their cells.
8. Code. sim_networks' noise gains the two shared forms, with tests that each unit carries sigma,
   that the first arm's noise lies along its line and the second's inside its subspace, and that
   the quiet and noisy paths are unchanged. It is written after the noisy monkey chain ends, since
   the chain's remaining steps load these scripts.
9. Time. The per-unit calibration took 32 minutes for the mouse's eight levels and 44 for the
   monkey's six, the monkey's seeds 2 to 5 took 19 minutes, and each network's twins and readings
   about 22 minutes with nothing beside them. A line fitted at each check adds about 5 s. How shared
   noise changes the steps to the bar is not known before it trains. Each arm and task is then about
   3 to 5 hours if a level is chosen, and the four together about 6 to 10 hours with two side by
   side, so the run needs Aarushi's word for past 4 hours and for mains or battery.
