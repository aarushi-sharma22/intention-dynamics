# The simulation layer: two trained recurrent networks, a specification

Status: written on 1 January 2027 under item 3 of Aarushi's queue of that day, for her ruling.
Nothing in it has run, no network has been built or trained, and no timing pass has been made. The
numbers for time are estimates from arithmetic. Every result this layer gives is a model row in the
evidence table, marked "model", and it is evidence about the networks and not about any animal.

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
   step to 25 ms, so the unit time constant is 125 ms, and every duration of both animals' tasks
   is a whole number of steps. The animals' 50 ms bins are two steps.
5. Inputs: a fixation input, 1 until the go cue and 0 after, one stimulus modality as a pair
   (A sin of the angle, A cos of the angle) with strength A, and no rule input, since each network
   does one task. Outputs: a fixation output and a response pair (sin, cos) read as an angle.
6. Written in PyTorch on the Mac's CPU. Their code is TensorFlow. No code of theirs is used.

## 3. The two tasks, in the network's own steps

| | mouse network | monkey network |
|---|---|---|
| fixation before the stimulus | 0.5 s, 20 steps | 0.5 s, 20 steps |
| stimulus | a sample at angle 0 or 180 degrees, 1.3 s, 52 steps | a target at an angle on the ring, 100 ms, 4 steps |
| wait | the mouse's delay, the trained length L (point 1) | 1.25 or 1.55 s from the target's end, 50 or 62 steps, mixed, as Monkey W |
| go cue | the fixation input falls to 0 | the same |
| response | 0.5 s, 20 steps, the response angle held at the sample's side | 0.5 s, 20 steps, the response angle held at the target's |
| correct | the response angle within 90 degrees of the sample's side | the response angle within 18 degrees (pi over 10, theirs) of the target |

In training the mouse network's wait is drawn uniformly from 0.5 L to L, so that the go cue's time
cannot be learned, and L is the trained length. The monkey network is trained on targets at angles
drawn uniformly around the ring, as in their memory tasks, and read at Monkey W's four targets, 45,
135, 225 and 315 degrees, so that its readings match the animal's. The sample's strength A is drawn
from 0.2 to 1.6 in training, so that weak samples exist on which choices vary.

## 4. Training and its stopping rule

1. Adam at a learning rate of 0.001, moment decays 0.9 and 0.999, batches of 64 trials, all theirs.
2. The loss is their masked squared error: weight 0 over the first 100 ms of the response, 5 over
   the rest of the response, 1 elsewhere, and twice as much on the fixation output. L2 penalties of
   0.000001 on the activity and on every weight matrix, their chosen level.
3. Stopping rule, declared here: every 500 steps the loss is taken on 512 new trials. Training
   stops when the best such loss has not fallen for 10 checks in a row, or at 200,000 steps. A
   network counts as trained when it is correct on at least 90% of 2,048 new trials at full
   strength. One that is not is reported and trained again with the next seed, at most three seeds.
4. Seeds are declared before training: training trials from 20270110 for the mouse network and
   20270120 for the monkey's, the weights' starts from 1 and 2.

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
   input of a declared tenth of the units, chosen with seed 3, for 150 ms, 6 steps, at 0.5 s into
   the wait, at three strengths that move the state 0.25, 0.5 and 1 noise units along the line on
   the fitting set. (c)'s displacement 0.2 to 0.3 s after the pulse's start, (d)'s share left at the
   go cue with its returned or carried call, and (f)'s part off the line. The mouse network also
   gets Finkelstein's push, a second sample of the other side, 100 ms, at the wait's start, middle
   and end.
4. Position against choice (tier 3). Mouse network: on scoring trials with a weak sample, where
   choices vary, the last position's side against the choice made, with 400 deals of the choices
   within a strength as the null. Monkey network: as the monkey rules' (e), the response angle's
   lean on the last position along its pair's line, about its target's means, with 400 deals of the
   responses within a target. Unlike the animals, no response here is cut off by a target window.
5. Removal (tier 4). The state is removed by setting a declared share of units to zero over the
   whole wait, 10%, 25% and 50% chosen with seed 4, and, separately, the same shares of the units
   with the largest weights on the line. The cost is the drop in correct choices above chance for
   the mouse network, and the rise in angle error for the monkey's. Bar: the 95% interval over
   blocks lies above zero at 50% of the units.
6. No ceiling. The scoring set is run at waits of 1, 1.5, 2 and 3 times the trained length, with
   the go cue at the end of each, and the line and the choices are read at each. Bar, declared for
   the ruling: at 3 times, the share told right less one half still has its lower end at or above
   0.10, and correct choices fall by under 5 points from 1 times.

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

## 9. Time on the Mac's CPU, an estimate

No timing pass has run. One training step is a batch of 64 trials through about 200 steps of a
256-unit network forward and back, about 4 million multiply-adds a step forward. Taken at 50 to 100
ms a training step on four threads, with PyTorch's overhead a step counted in, the mouse network's
likely 20,000 to 50,000 steps take 17 to 83 minutes, and the monkey's ring task, likely 50,000 to
100,000 steps, 40 to 170 minutes. The readings and twins are forward runs and simulations, about 20
to 40 minutes together. The whole is about 1.3 to 4.8 hours, on mains under the standing rule. A
timing pass of 500 steps on mains, a few minutes, would come first and replace this estimate before
the training runs. If the pass puts the whole above 4 hours, that is reported before anything
trains.

## 10. Points for the ruling

1. The mouse network's trained length. Chen 2021's delay as the common frame reads it is 1.7 s,
   68 steps. DANDI 000363's is 1.2 s, 48 steps. The sample of 1.3 s is Chen 2021's. Which mouse the
   row stands beside decides it.
2. One network for each task, as the queue has it, or five seeds for each, which gives an interval
   over networks and about five times the training time.
3. The step of 25 ms, where the paper gives only g = 0.2.
4. The monkey network trained on the whole ring and read at four targets, or trained on the four
   targets alone. The first is the paper's form, the second the animal's.
5. The no-ceiling bar of reading 6, which no earlier ruling has fixed.
6. The push's tenth of the units and its three strengths, and removal's three shares.
