# The evidence table, a specification and its fill of 1 January 2027

Status: written on 1 January 2027 under item 4 of Aarushi's queue of that day (D-515), and refilled
the same day under her ruling on it, D-516 item c. Nothing was run to fill a cell. Every cell is
read from the project's decision ledger, `docs/decisions.md`, as it stands on that day, through
D-517, which keeps Mante's push and removal at "unreadable, D-515" and sets when Mante's position
against choice is a test, D-518, which sets Mante's line and position against choice, and D-519 to
D-524. The two networks' rows are read from D-519, the simulation layer's record, with the words
D-520 gives the monkey network's line and no ceiling. Their return rate cells are D-522's, with the
contraction rate beside the two-well reading (note 23).

## The form

1. One row for each system: the mouse, Monkey W, Monkey S as description, the fly control,
   Mante 2013, the two trained networks, Gemma 2 2B, Mamba-1.4B and Huginn-0125.
2. One column for each reading of the law, in the order of the four tiers of D-457 with the push
   and the wait beside them:
   1. the line, a persistent state readable through the wait (tier 1),
   2. the return rate from wandering, a stable set read from the state's own fluctuations (tier 2),
   3. the push, returned or carried,
   4. position against choice, the state's position setting the response (tier 3),
   5. removal, the state's removal costing the response (tier 4),
   6. no ceiling, the hold lasting across waits longer than the trained or usual one.
3. Every cell is one of four words: passed, not met, unreadable, or not run. The push column is
   "push: returned or carried" and uses those words in place of passed and not met (D-516).
   Unreadable always has its reason in a note. A cell of a row marked description, or a result the
   ledger calls exploratory or description, carries that word in its note and decides nothing.
4. Every cell names the ledger row that decides it. A cell with no deciding row is not run.
5. The two networks' rows are marked "model". Their cells say nothing about any animal.
6. The table is refilled from the ledger whenever a row that decides a cell is logged, and each
   fill is dated.

## The fill of 1 January 2027

| system | the line | return rate from wandering | push: returned or carried | position against choice | removal | no ceiling |
|---|---|---|---|---|---|---|
| Mouse | passed, D-287 (1) | passed, D-443 (2) | unreadable, D-511 (3) | not run (4) | passed, D-437 (5) | not run (6) |
| Monkey W | passed, D-513 (7) | unreadable, D-513 (8) | returned, D-514 (9) | not met, D-514 (10) | unreadable, D-506 (11) | not run (12) |
| Monkey S, description | passed, D-512 (13) | unreadable, D-512 (13) | unreadable, D-512 (13) | unreadable, D-512 (13) | unreadable, D-506 (11) | not run (12) |
| Fly: Kim 2017, Kim 2019, Mussells Pires 2024 (20) | passed, D-273 (14) | unreadable, D-443 (15) | unreadable, D-371 (16) | unreadable, D-389 (17) | not run (18) | not run (19) |
| Mante 2013 | passed, no wait in the files (21) | unreadable, no wait in the files, D-515 (21) | unreadable, D-515 (22) | passed, no wait in the files (21) | unreadable, D-515 (22) | unreadable, no wait in the files, D-515 (21) |
| Network on the mouse task, model | passed, D-519 (23) | unreadable, the two-well fit does not return a planted rate (twin recovery under 80% at two or more of Chen's three rates), D-522, contraction rate 1.87 per second (1.21 to 2.54) (23) | returned, D-519 (23) | passed, D-519 (23) | passed, D-519 (23) | passed, D-519 (23) |
| Network on the monkey task, model | not met at the early window, passed at the end of the wait, D-520 (23) | unreadable, the two-well fit does not return a planted rate (twin recovery under 80% at two or more of Chen's three rates), D-522, contraction rate 1.95 per second (0.97 to 2.93), seed 3 unreadable (23) | returned, D-519 (23) | passed, D-519 (23) | passed, D-519 (23) | not met, the five seeds split, D-520 (23) |
| Network on the mouse task, noisy, model | not run, no level inside the table at any per-unit noise up to 2.528, D-526 (32) | not run, no level inside the table at any per-unit noise up to 2.528, D-526 (32) | not run, no level inside the table at any per-unit noise up to 2.528, D-526 (32) | not run, no level inside the table at any per-unit noise up to 2.528, D-526 (32) | not run, no level inside the table at any per-unit noise up to 2.528, D-526 (32) | not run, no level inside the table at any per-unit noise up to 2.528, D-526 (32) |
| Gemma 2 2B, across depth | passed, D-465 (24) | not run (25) | carried, D-465 (26) | passed, D-465 (27) | passed, D-465 (28) | not run (29) |
| Mamba-1.4B | not met, D-483 (30) | not run (25) | unreadable, D-483 (30) | unreadable, D-483 (30) | unreadable, D-483 (30) | not run (29) |
| Huginn-0125 | unreadable, could not do the task, D-493 (31) | unreadable, could not do the task, D-493 (31) | unreadable, could not do the task, D-493 (31) | unreadable, could not do the task, D-493 (31) | unreadable, could not do the task, D-493 (31) | unreadable, could not do the task, D-493 (31) |

Of the cells marked passed, one was scored on a held-out half: the mouse's removal. Every other
passed cell is a result on a read half or on data read in full, and none of them has yet been tested
on a held-out half.

## Notes

1. Mouse, the line. Read data, exploratory. On Chen 2021's 58 sessions and Inagaki 2019's 18 the
   delay's separation on its coding direction falls to one half 0.28 s and 0.37 s after the go
   cue (D-287). On DANDI 000363's fit half the two instructed sides
   sit 0.75 pooled standard deviations apart at the delay's end (D-209). No row says in those words
   that tier 1 passes for the mouse.
2. Mouse, the return rate. Chen 2021: k is 3.38 per second (1.47 to 6.10), read on the read half
   under D-442 (D-443), and Chen 2021 has no closed half (D-506). Beside it, a joint fit gives k of
   8.52, the two do not overlap, and k cannot be read without settling where the offset sits
   (D-449). The line rule was set after the bars' results had been read (D-441). Unreadable in the
   other datasets: DANDI 000363, recovery 69 of 100 (D-443), Inagaki 2019 and Daie 2021 (D-441), and
   Gao 2018 (D-442). D-522 item 3 refitted Chen's k on 1,601 positions of the forward model's chain,
   3.375 (1.398 to 6.05), a confirmation of the grid. The two networks' contraction rate (note 23)
   sits beside it, a different reading of the same quantity (D-522).
3. Mouse, the push. No push return has been read in the mouse: "no push seen to return" (D-466),
   and "the mouse's push return stays an untested prediction" (D-511). Li 2016 closed as not
   testable at the fit half's sizes, at a power of 5.0% to 5.1% (D-511). Finkelstein 2021 is not
   measurable by this recipe at this size (D-385). The Daie 2021 push test is dropped (D-453). Gao
   2018's push return cannot be read at its size (D-442). Inagaki 2019's light is a removal and not
   a push (D-441). Chen 2021 holds no push, and its predicted return, 0.64 s (0.41 to 1.02), is
   untested (D-444).
4. Mouse, position against choice. Not run as a reading of the law (D-516). Beside it,
   exploratory and on read data, the own-choice control counts as meeting rule 3 for Inagaki 2019,
   Chen 2021 and DANDI 000363 (D-427). D-427 calls rule 3 a gate on the coordinate and not a
   result, and D-391 item 6 stands: there is no registered own-choice test and the shares are
   exploratory. ALM's end-position strength, 0.33 (0.09 to 0.57) on 000363, is
   descriptive (D-451). The go-cue test closed at its third gate (D-455). Daie 2021 is not yet
   shown (D-427).
5. Mouse, removal. Registered and scored on held-out trials: the three hits are 0.503, 0.442 and
   0.269, a hit being an interval wholly above 0 (D-391 item 4), so the goal is not held in ALM
   alone during the light (D-437). The ledger does not pair the three values with their cells,
   which D-389 lists. The sessions of 000363's early cell may belong to another experiment, and its
   verdict stands as recorded (D-401). Guo 2017's 17 mice stay closed until score (D-512).
6. Mouse, no ceiling. No row declares a test at waits beyond the task's. The nearest, exploratory:
   on Inagaki's 34 random-delay sessions the error rate rises 2.72 points per second of delay,
   within the task's own delays (D-198).
7. Monkey W, the line. Tier 1 passes on both pairs of targets on the read half (D-513).
8. Monkey W, the return rate. (b)'s k is not readable, with twin recovery of 9, 0 and 3 of 100
   (D-513).
9. Monkey W, the push. The registered call is returned, a share left at the go cue of 0.089
   (minus 0.088 to 0.266) over 24 conditions on the read half (D-514), with D-513's item 5 power
   beside it: a return called in 26% of sets at 3.38 per second. The common and differential
   parts, the two delays and (f)'s off-line shift, at least 2.65 times the part along the line
   where the ratio is defined, are description (D-514).
10. Monkey W, position against choice. (e) option 1 on the read half (D-514): on 385 correct trials
    without current the slope is minus 0.004 (minus 0.017 to 0.009) against a dealt line of 0.008,
    so the bar is not met (record at cc0a474). The target window, 60 pixels in W, is recorded as a
    bias toward zero (D-514). Correct trials are 31% of W's completed trials without current.
11. Both monkeys, removal. No removal is in the data, recorded as such (D-506 item one, (g)). The
    combination spec's predicted cost of removal, set beside two published inactivation results
    (D-506 item three), is a prediction and not a reading.
12. Both monkeys, no ceiling. The data hold only the task's delays, W's 1.25 and 1.55 s. W's
    two-delay comparison is description on both halves (D-513), minus 0.23 (minus 0.66 to 0.20) at
    71cd45f. No row declares a test at longer waits.
13. Monkey S. Description only, deciding nothing (D-512 item 2), from one session of the read half.
    The line: 0.76 and 0.84 told right in the last 100 ms against dealt lines of 0.53. The return
    rate: every fit sits at the grid's lowest s. The push: one session gives no interval, and the
    share left is 0.62 over 28 cells. Position against choice: one session gives no interval, and
    the slope is 0.035 over 66 trials against its dealt line of 0.028 (record at cc0a474).
14. Fly, the line. Exploratory scouts on data read in full. Kim 2017: "the bump can be read, yes"
    (D-273). The FC2 goal "is readable per frame without light" (D-266). Kim 2019's mapping keeps
    0.79 to 0.91 of itself at 120 s and 195 s (D-274). No row scores tier 1 for the fly.
15. Fly, the return rate. Kim 2017: k is not readable, and the fitted value marks the edge of the
    search (D-443). Mussells Pires 2024: no k under the registered ring form, and the falling
    spread is exploratory (D-443). The fly is reported as not readable at its data size (D-418).
    Description: the hazard of the goal's moves does not rise (D-287).
16. Fly, the push. The push-return test on #249 is withdrawn as a test and kept as a record
    (D-371). Claim 1 and Kim 2017's visual shifting close as not registrable (D-270, D-277). The
    fly keeps D-381's read-data result and has no registered test (D-401). D-381's committed
    report at af4bbff gives the goal cells' hold share under a bar jump as 0.81 (0.71 to 0.90)
    against the compass cells' 0.25 (0.00 to 0.53), an ordering the anatomy alone predicts, and the
    drive share as not measurable in the fly by that recipe. Description: the goal returns to its
    old place after 94% of 245 classed lights, a return with two readings, a wall at the old goal
    or a reset by the ongoing heading (D-266).
17. Fly, position against choice. The own-choice share on undisturbed moments is closed as not
    testable (D-389), and the turning test was not registrable (D-278). The K measurement, turning
    against the compass's displacement, is registered at prereg-fly-k-v1 (D-279) and stays
    unscored until score (D-284, D-350). It has no pass rule (D-278), so its score would give a
    number and not a word for this cell.
18. Fly, removal. No row records a fly removal. D-381's drive share under light on the goal cells
    is a replacement, reported as a lower bound, and its value is not in the ledger.
19. Fly, no ceiling. No row declares one.
20. The fly's closed half. Kim 2017's 11 unseen flies stay closed until score (D-375). D-506's
    clause naming D-363's registered test for them is corrected to "closed under D-374, no open
    test" (D-516). The row is the fly as the ledger has it. The Gardner 2022 grid-cell
    control row (D-506 item four, D-512 item three) is a draft whose grade stays unset, and it is
    not in the table.
21. Mante 2013. No wait in the files: they end 0.1 s after the dots' offset, so there is no
    wandering across a wait and no wait beyond the task's (the card, D-515, D-516). The halves were
    declared by seed at 2d8f664 and dealt under D-516's reading at 518fd60. Under D-517 the size
    was measured on the read half with no choice, 0.52 in monkey A, and (e)'s twin power there is
    97% or more at each nonzero phi, so (e) is a test. On the read half at 3b7a1ab, with A deciding,
    the line tells the two choices apart 0.164 above chance, 0.142 to 0.187 over blocks, against a
    floor of 0.10, and (e)'s slope is 0.134, 0.103 to 0.165, against a deal line of 0.008. F reads
    the same. Both are at the end of the dots, since the files hold no wait. The size the power
    rested on counts the units' response to the coherence as well as any state. A's slope lies
    above the twins' median at phi 1, 0.087, as description (D-518). The drift control declared in
    D-518 puts its line at 0.014 in A, so (e)'s pass carries no drift flag. These are read-half
    results, and the held-out half is closed.
22. Mante 2013, the push and removal. The deposit holds neither (D-515 and the card).
23. The two networks. Model rows, which say nothing about any animal. The simulation layer spec,
    revised under D-516 item b, declares every reading. Five networks a task trained to the bar of
    D-517 (db2687f, 2a695e4, 035eaf0), and each was read after its twins on its own scoring sets at
    2f2a195, the reading of record being the mean over five networks with its 95% t interval over
    networks (spec sections 14 and 16, ef997e4, D-519). Every reading with a bar had 99.5% twin
    power or more. The mouse network's line tells the sides right 0.500 above chance, the push
    returns with 0.072 left at the go cue, the slope of the choice on the position is 0.401,
    removing half the units costs 0.491 of the share correct, and the margin at three times the
    trained wait is 1.19 times the margin at it. The monkey network's line tells each pair right
    0.500 above chance over the last 100 ms, and fails its bar at the first window the bar covers,
    300 to 400 ms after the target, where the target's own trace dominates the state along almost
    any direction. The push returns with 0.030 left, the slope is 1.732, and removing half the units
    adds 80 degrees of error. At three times the trained wait the five seeds split: seed 1 loses the
    target, seeds 2 and 3 keep part of the margin, and seeds 4 and 5 keep more than all of it. (b),
    the two-well return rate, is unreadable on every network (D-522). D-521's twins found D-520's
    bar too strict and the two-well fit unable to return a planted rate, its recovery under 80% at
    two or more of Chen's three rates on every network (spec section 18), and no (b) scoring set was
    opened. The contraction rate, one exponential rate of the spread's shrinking read on its own
    set, is the networks' tier 2 reading of record (D-522): 1.87 per second (1.21 to 2.54) over five
    mouse networks and 1.95 (0.97 to 2.93) over four monkey networks, monkey seed 3 unreadable at
    76% recovery. One exponential misses three of the four readable monkey curves by 11 to 14 of
    their standard errors, so there the one rate summarises a curve of another shape.
24. Gemma 2 2B, the line. On the depth axis: "Tier 1 passes, a persistent state at the slot"
    (D-465), and again with noise at 0.75 of the gap, 0.39 against 0.18 (D-473). On the token axis
    no margin is found at any of the 12 gaps from 1 to 256 tokens (D-440), so the line is not met
    there and no other reading ran on that axis. Every Gemma cell is on the readable half, with
    bars set before each run. The ledger does not call them registered, and their first tests are
    the held-out halves on score (D-487). D-458's "retrieval, not holding" predates D-465 and fits
    the token axis.
25. Gemma 2 2B and Mamba-1.4B, the return rate. No language-model row declares a return rate
    from the state's own fluctuations. The ledger reads their tier 2 by push (D-459, D-465), and
    Gemma's forward pass has s of 0 on the depth axis (D-465 item 5).
26. Gemma 2 2B, the push. "Tier 2 does not pass: a median 0.85 (0.72 to 0.99) of the push remains
    at layer 23", with 14% of episodes returning against 85% for a stable set at a power of 0.92
    (D-465). It fails again with noise added (D-473). The push is carried, the second kind of the
    substrate prediction (D-487).
27. Gemma 2 2B, position against choice. It passes at pushes of 2 and 3 noise units and not at 1
    (D-465), and with noise at 0.25 and 0.5 of the gap, failing from 0.75 (D-475). It is read with
    pushes, so it covers statements 3 and 4 together (D-488). No reading of the end position
    against the response without a push has run.
28. Gemma 2 2B, removal. "Tier 4 passes: removal takes the whole margin, against 0.03 for a random
    move" (D-465), and again with noise added (D-473).
29. Gemma 2 2B and Mamba-1.4B, no ceiling. No row declares a test at waits beyond the trained one.
    Gemma's run A is described only (D-472). Mamba's described gaps never ran.
30. Mamba-1.4B. "no state readable at the end of a gap of 64 at any of 48 layers", a separation of
    at most 0.108 noise units against planted bounds of 0.3 to 0.4 (D-483), and gate 2 fails at
    every layer in Part 3c (D-486). The line is not met on the strength of that planted-signal
    check: a state of the planted sizes would have been read, and none was (D-516). The push and
    tiers 3 and 4 ran only past gate 2 (D-485), so they are unreadable. D-487's word for the row on
    the pitch page is "no reading".
31. Huginn-0125. Unreadable in every cell, since the model could not do the task (D-516). The task
    gate failed twice before any tier was read: 0.249 (0.184 to 0.314) against a bar of 0.90
    (D-493), and Part 4b's pilot at 0.46 (0.24 to 0.68) (D-496). Part 4 is closed with no reading
    (D-496). The no-ceiling test D-488 declared, the margin at 48 at or above half the margin at 4,
    was never reached. The fine-tuned Huginn of Part 5b stopped at 4,000 episodes, 112 of 240 and
    inside the band of chance, and its gates never ran (D-505).
32. The network on the mouse task, noisy. A model row, which says nothing about any animal. The
    private unit noise was raised from 0.158 to eight levels, 0.223 to 2.528 (D-523, D-524, spec
    sections 19 to 22). Every level trained to D-517's bar within 1,500 steps, and at none did (b)'s
    wandering read inside the table. Each sat at its lowest s, a share of the gap of 0.106 against
    the target of 0.73. The calibration is recorded as "no level inside the table at any per-unit
    noise up to 2.528", and no mouse seeds, checks or comparison run at per-unit noise (D-526). The
    reading, not tested here, is that independent unit noise is averaged away along the line and the
    attractor returns what remains. The two-well fit's k falls from 3.25 to 0.68 as noise rises and
    is not read as the pull (D-522, D-526). A shared-noise variant, along the line and in the
    trained network's low-rank subspace, is declared for both tasks in spec section 23 and adopted
    (D-527). It has not run.
