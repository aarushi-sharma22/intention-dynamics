# D-327: the lifetime relation in zebrafish ARTR, a twin check from published numbers

Written on 8 December 2026 under D-327. Nothing was fetched and no data was read. Every number
planted is from Wolf et al. 2023 (eLife 12:e79541, CC BY 4.0), read from the article's text and its
published tables as the scout saved them, or is stated as an assumption with a sensitivity run.
`scripts/bio/twin_artr_lifetime.py` wrote `reports/bio/prediction_split/artr_lifetime_twin.json.gz`.
Its docstring sets out the design.

## 1. What was tested

D-319's lifetime relation in the fish's form: a recording's noise, read from the spread of the
left minus right activity within a held state, predicts how often it switches. One claim, tested
by rank across recordings, one-sided, with D-319's bars, 80% power and 5% false alarm, and the
null judged by D-298. Each check is 1,000 planted and 1,000 null draws, at 32 recordings of 13
fish laid out as the paper's Appendix 2 table 1 lays them out.

The twin is a double well. The left minus right activity, scaled so the two held states sit at
plus and minus 1, moves in a fixed well with noise sigma and is read once a volume with read error.
Planted, a recording's switch rate comes from its own sigma. The read takes the states by
hysteresis at plus and minus 0.5, counts switches, and reads the spread within states, two volumes
either side of each switch left out, less the read error's variance, which a real read could
compute from the neuron counts.

Two forms of the test and two nulls were run, since the paper's temperature sets the switch rate
in every recording:

- Pooled: the rank correlation of read spread against switch rate over all 32 recordings, its
  null over 5,000 permutations of the labels.
- Within temperature: the same correlation within each temperature, summed over the five, its
  null over 5,000 permutations within each temperature.
- Null across, D-319's form: each recording's switches come from the sigma of a recording drawn
  from all 32.
- Null within: each recording's switches come from the sigma of a recording at its own
  temperature. Temperature then still moves both the spread and the rate, but a recording's own
  noise does not set its own rate.

## 2. The planted values and their sources

| what is planted | value | source |
|---|---|---|
| recordings | 32, of 13 fish, at 18, 22, 26, 30 and 33 degrees C, 3, 8, 9, 8 and 4 a temperature | Appendix 2 table 1 |
| each recording's volume rate | 3, 5, 7, 8 or 10 Hz, its own | Appendix 2 table 1 |
| each recording's duration | 1,106 to 1,812 s, its own | Appendix 2 table 1 |
| each recording's neurons | NL 37 to 295 and NR 76 to 320, its own, setting its read error | Appendix 2 table 1 |
| switch rate by temperature | 0.1 per s at 18 degrees and 0.6 at 33, linear in log rate between (derived), taken as the neural rate | text, Figure 1H, behavioural rates |
| neural against behavioural rate | equal. The paper gives a slope of 0.81, R 0.99, without saying which axis is which, so 0.81 and 1/0.81 are sensitivity runs | text, Figure 1H inset |
| a recording's own spread of log rate | solved so that, of the 32 pairs of one fish's recordings at two temperatures, the warmer switches faster in 87.5% (derived) | text: 28 of 32 pairs |
| a fish's offset in log rate | SD 0.25, sensitivity 0 and 0.5 | assumption. The text says only that the rate "could significantly vary across specimen" |
| the well's relaxation rate kappa | 20 per s, sensitivity 10 and 40 | assumption, not published |
| read error | each neuron active in a volume with probability 0.3 in the held side and 0.02 in the other, over the recording's own neurons, sensitivity 0.15 | assumption, not published |
| the states' bounds | hysteresis at plus and minus 0.5 of the states' offset | assumption. The paper's persistence uses a threshold of 0.1 on each side's mean activity |

The paper also publishes each recording's mean-field model (Appendix 2 table 2). It was not
planted. Its microscopic time scale is not given, and as printed its cross-coupling term's scaling
is unclear, so a plant of it could not be checked against the paper's own persistence times
(Figure 4F). One thing it does show is recorded in section 3: its effective sizes.

## 3. Results

The run of record was at commit 2d8f9df, 1,000 planted and 1,000 null draws a check, 3 min 19 s,
with three settings at a time. The same run at 837d4d3 gave the same numbers, but the secret scan
refused its record, plain JSON holding the full commit hash, so the script now writes it gzipped
as the repo's other run records are, and was run again. A time estimate was posted before every
run but one: the first check of the divergence below, about a minute, ran with none, a miss.

A second miss. The first full run, at c80d663, let a few walkers diverge at the top of the noise
range: the untamed Euler step overflowed. Its record was set aside and is not used. Each step's
drift is now tamed, d / (1 + |d|), in the bank and the twins alike, and the script refuses to
write when any result is not finite. The rerun ran with overflow warnings raised as errors, and
none occurred.

### The twin against the paper

At the default settings the planted recordings persist for a median of 9.45 s at 18 degrees, 6.08
at 22, 3.86 at 26, 2.38 at 30 and 1.51 at 33, against the paper's "about 10 s" and its rates of
0.1 to 0.6 per s, 10 s to 1.7 s (derived). Of one fish's pairs, the warmer switches faster in 87.4%
of planted pairs, against the paper's 87.5%. The residual spread that gives it is 0.376 in log
rate (derived). The read spread correlates 0.978 with the planted sigma squared, the median over
draws. The read error's standard deviation runs from 0.098 to 0.234 of the states' offset across
the recordings, set by their neurons. Of the 32,000 planted rates, 58 were faster than the bank's
fastest, 1.69 per s, and were held at the bank's top, 279 in the run with the fish spread at 0.5.

### Results

At the default settings:

| test | null | power, with interval | false alarm, with interval | null under D-298 | reaches the bars |
|---|---|---|---|---|---|
| pooled | across | 100.0% (99.6 to 100.0) | 5.0% (3.8 to 6.5) | valid | yes |
| pooled | within | 100.0% (99.6 to 100.0) | 98.6% (97.7 to 99.2) | fails | no |
| within temperature | across | 100.0% (99.6 to 100.0) | 4.6% (3.5 to 6.1) | valid | yes |
| within temperature | within | 100.0% (99.6 to 100.0) | 3.0% (2.1 to 4.3) | conservative | yes |

The sensitivity runs, the within-temperature test's false alarms, the power 100.0% (99.6 to
100.0) in every row:

| setting | null across | null within |
|---|---|---|
| kappa 10 | 2.8% (1.9 to 4.0), conservative | 4.4% (3.3 to 5.9), valid |
| kappa 40 | 5.0% (3.8 to 6.5), valid | 3.0% (2.1 to 4.3), conservative |
| fish spread 0 | 4.9% (3.7 to 6.4), valid | 4.3% (3.2 to 5.7), valid |
| fish spread 0.5 | 5.3% (4.1 to 6.9), valid | 5.0% (3.8 to 6.5), valid |
| neural rate times 0.81 | 4.1% (3.0 to 5.5), valid | 3.6% (2.6 to 4.9), conservative |
| neural rate over 0.81 | 3.6% (2.6 to 4.9), conservative | 3.7% (2.7 to 5.1), valid |
| read with 0.15 active | 4.4% (3.3 to 5.9), valid | 2.9% (2.0 to 4.1), conservative |

The pooled test's false alarm against the null within is 84.6% to 99.8% in every setting. No upper
end fell between 9% and 11%, so D-300's recalibration did not apply. The full record, every
setting and both forms, is `reports/bio/prediction_split/artr_lifetime_twin.json.gz`.

### What they show

The within-temperature test reaches the bars at 13 fish and 32 recordings at the default settings
and in 13 of the 14 sensitivity checks. The one miss is the fish spread at 0.5 against the null
across, 5.3% on the point with its interval holding 5%, which is noise at the bar as with M6 in
D-319.

The pooled test does not reach them. Against the null within, where temperature sets both the
spread and the rate but a recording's own noise does not set its own rate, it fires in 98.6% of
null draws. Across temperatures it cannot tell the relation from temperature acting on the two
separately.

Two limits. The power is that of the strongest planted form, as in D-319: every difference in
rate within a temperature comes from the recording's own noise, and the read is near perfect, since
the twin's read error is exactly what the read subtracts. A partial relation was not run, so 100%
is an upper bound and not an estimate. Second, the paper's own mean-field fits (Appendix 2 table 2)
give effective sizes K, which set the noise against the landscape, rising with temperature, a
median of the two sides of 8.15 at 18 degrees, 7.54 at 22, 9.40 at 26, 9.17 at 30 and 14.2 at 33
(derived). In that model the noise against the landscape falls as the fish warms, while the switch
rate rises, so there the temperature's effect does not come from the noise. That is my reading of
the published model, not tested. It is one more reason that only the within-temperature form
asks the question.

## 4. What differs between the 32 recordings, from documents only

- Temperature: 18, 22, 26, 30 or 33 degrees C, held within 0.5 degrees by a Peltier module and a
  thermocouple near the head. The order in which one fish's temperatures were recorded, and how
  long it sat at each before recording, are not stated in the documents read.
- Fish: 13. Fish 14 was recorded at all five temperatures, fish 13 at four, fish 2, 5, 6 and 7 at
  three, fish 3, 4, 11 and 15 at two, and fish 12, 16 and 17 at one. The same neurons were matched
  across one fish's recordings by registration.
- Line: fish 2's three recordings are listed as "Nuc slow" and the other 29 as "NucFast", which
  differ in the indicator's speed by name. The documents read do not discuss it further.
- Age: 5 to 7 days post fertilisation, one age for each fish across its recordings.
- Neurons recorded: NL 37 to 295 and NR 76 to 320, the same for one fish across its recordings.
- Volume rate: 3, 5, 7, 8 or 10 Hz, one rate for each fish. The methods give 6 plus or minus 2
  Hz.
- Duration: 1,106 to 1,812 s. Sixteen are 1,200 s, and every recording at 18 and 33 degrees is
  1,200 s.
- Imaged volume: 122 plus or minus 46 micrometres thick in 16 plus or minus 4 slices, given as a
  spread across recordings, not by recording.
- Stimulus: the 32 are described as spontaneous activity in a one-photon light-sheet microscope,
  with no stimulus described. What the larva sees during imaging is not stated in the documents
  read.

Whether any recording includes a push: none of the 32 does, by the documents. The paper's one
push, alternating illumination of the two eyes, comes from a separate set reanalysed from Wolf et
al. 2017: 6 fish on a two-photon light-sheet at 1 Hz, 4,500 s a recording of which 856 s are
spontaneous, 89 plus or minus 54 ARTR neurons, each eye lit 17 times for 10, 15, 20, 25 and 30 s
at 20 microwatts per square centimetre. The GIN deposit's description names only the 32
spontaneous recordings of 13 fish at 5 temperatures. Whether its zip also holds the 6 cannot be
told without opening it, and nothing was opened.

## 5. What waits on her word

Whether this changes the lifetime relation's standing, and whether a partial relation should be
run before any protocol. No dataset joins (D-323), and nothing was fetched.
