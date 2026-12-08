# D-313's step 6, the new language-model task, its record

Opened on 8 December 2026 under D-336 to carry the clarification of the lifetime relation into the
task's spec. Step 6 has not started. It is the spec and pilot of a new language-model task, and
nothing runs before Aarushi approves its spec (D-313). The spec is written into this record, and
the note below stays in it. The spec names, before any twin runs, what in the model is the clock and
what is the time a state takes to settle inside its valley.

## The lifetime relation, clarified (D-336)

The lifetime is stated in units of the time the state takes to settle inside its valley. Every twin
for a lifetime test plants a change of the clock alone, and the noise read must not fire on it.

The reason is D-335's finding. In D-330's twin of the zebrafish ARTR, a recording whose dynamics ran
faster or slower against its volume rate, for a reason other than its noise, read as more or less
noisy while its switch rate moved, and the test fired in 23.2% of twin draws with nothing planted.
A change of the clock alone moves the lifetime and the settling time together, so a lifetime in
units of the settling time does not move with it.

How a fire on the clock change is judged is stated in the protocol before its twin runs. The
reading proposed here waits on Aarushi's word: the twin with the clock changed alone is judged as a
null, by D-298, and fires in at most 5% of its draws.
