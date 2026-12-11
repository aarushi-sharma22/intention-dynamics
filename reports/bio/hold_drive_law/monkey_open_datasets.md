# Two open monkey datasets, from documents and metadata only (D-384)

Written on 11 December 2026 under D-384. Nothing was downloaded. Each dataset's landing page and
its repository's API record were read, and the paper each one names was read through its
publisher's or preprint server's page. Numbers that come from a paper are marked as such. Where a
paper's page could be read only in part, the item says so.

## 1. Dryad 10.5061/dryad.547d7wmfr, Mendoza-Halliday et al.

Sources: the Dryad record and its version 275629 file list, the dataset's own page, the bioRxiv
preprint 10.1101/2023.03.01.530719 version 1 (its full text read to about a quarter, the rest
through a summary), and the Neuron paper's DOI 10.1016/j.neuron.2023.12.007, whose page could not
be read. The paper is "Dissociable neuronal substrates of visual feature attention and working
memory", Mendoza-Halliday, Xu, Azevedo and Desimone, Neuron 2024.

| item | what the record and the preprint say |
|---|---|
| licence | CC0 1.0 |
| size | 158,162,971 bytes in five files: `population_structure.mat` (158,013,401 bytes), three analysis scripts and a README of 1,919 bytes |
| what the file holds | mean firing rates in spikes per second, indexed by brain area, neuron, condition and task period (README). Conditions 8 to 11 are control trials, 12 to 15 delay-opto trials, 16 to 19 test-opto trials, each group of four over cue directions 45°, 135°, 225° and 315°. No spike times and no single trials |
| animals | two adult male rhesus macaques (preprint) |
| areas | MT, MST, LIP and posterior lateral prefrontal cortex, LPFC-p, both hemispheres. The README codes LPFC left as 1, LPFC right as 2, MST 3, LIP 4, MT 5 and LPFC both as 7. Neurons: MT 938, MST 1,865, LIP 570, LPFC-p 1,271 (preprint) |
| task | a working-memory-guided feature attention task. Fixation 1 s, a cue of 0.8 s of full-screen dot motion in one of two directions, a delay of 3.2 s, then a test with two overlapping dot surfaces, one moving in the cued direction. The monkey releases a lever within 120 to 580 ms when a patch in the cued surface changes speed, 900 to 2,700 ms into the test, and ignores a change in the other surface (preprint) |
| what was silenced | LPFC-p, bilaterally, with the inhibitory opsin Jaws and red lasers on the cortical surface, light on a random half of the trials (preprint) |
| when | two conditions in separate sessions. Delay opto: 2 s of light starting 0.3 s after the cue's offset and ending 0.9 s before the test's onset. Test opto: light from the test's onset for 2 s or until the response (preprint). Sessions: delay opto 30 and 39, test opto 22 and 44, for the two monkeys |
| effect | test-period silencing cut percent correct in all of one monkey's sessions and 93% of the other's and lengthened reaction times. Delay-period silencing changed neither, and barely changed working-memory coding (preprint) |

Can a drive share be computed under D-376? In form, yes, for one state and one epoch. The state
removed is LPFC-p during the delay, the task defines the goal as the cued direction, and the
goal-matching action is the release to the cued surface's change. The drive share would be the
loss of correct releases under delay silencing over how far the controls stood above chance, with
chance set by the task's structure. The record gives the behavioural numbers only through the
paper, not in the file, so the drive share would be read from the paper's figures, which seed
threat 10 forbids as a registered number. A removal of one area while MT, MST and LIP are intact
is repairable from another store, so it is a lower bound under rule 4. The file holds mean rates
by condition and period and no trials, so no per-trial reading, no interval over trials and no
hold share: the task has no conflicting input in the delay, the distractor surface appears only
in the test. What it would show: whether a prefrontal state that is read as carrying the memory
is one the action depends on during the wait, which the preprint answers in the negative. What it
would not show: the drive share of MT, MST or LIP, which are recorded and never removed, nor any
hold share, nor a number on unseen trials.

## 2. Zenodo 10.5281/zenodo.15640851, Soldado-Magraner et al.

Sources: the Zenodo record and its API entry, the code repository `jsoldadomagraner/PFC_uStim`
and its README, and the paper's page at the Journal of Neuroscience, DOI
10.1523/JNEUROSCI.2197-24.2025, "Robustness of working memory to prefrontal cortex
microstimulation", Soldado-Magraner, Minai, Yu and Smith, 2025, whose abstract and methods were
read in full.

| item | what the record, the README and the paper say |
|---|---|
| licence | CC BY-NC-SA 4.0, on the record and in the README |
| size | 7,224,146,016 bytes, one file, `PFC_uStim_data.zip`. Its contents are not described in the record or the README, and the zip was not opened |
| animals | two adult male rhesus macaques, Monkey W and Monkey S (paper) |
| areas | dorsolateral prefrontal cortex, area 8Ar, with 96-electrode Utah arrays: one array in left 8Ar in Monkey W, two arrays, left and right 8Ar, in Monkey S. Spikes thresholded and treated as multiunit activity, 50 to 70 electrodes a session in Monkey W and 50 left plus 37 right in Monkey S (paper) |
| task | a memory-guided saccade: fixation, a target at 45°, 135°, 225° or 315° shown for 100 or 200 ms, a delay of 1.25 or 1.55 s in Monkey W and 1.5 or 2 s in Monkey S, then a saccade to the remembered location at the go cue (paper) |
| what was stimulated | 8Ar itself, through the array, a 150 ms train of biphasic pulses at 350 Hz, 50 µA on one electrode in Monkey W and 125 µA on each of a pair in Monkey S, on the right array only in Monkey S, set below the current that moves the eyes (paper) |
| when | in the delay, 500 ms after the target's offset in Monkey W and 500, 600 or 700 ms after it in Monkey S, on interleaved trials with the stimulated electrodes chosen at random each trial (paper). 21 patterns in Monkey W over 30 experiments in 10 sessions, 4 patterns in Monkey S in one session, about 20 to 30 trials per target and condition |
| recorded | the same arrays, 30 kHz, analysed from 300 ms before to 750 ms after the stimulation in 50 ms bins with a Poisson naive Bayes decoder (paper). The title and abstract report that working memory withstands the stimulation |

Can a drive share be computed under D-376? No. Nothing is removed. The microstimulation is a
direct push on the recorded neurons, and under D-378's first ruling a direct push on recorded
neurons does not stand in for a conflicting input, so no hold share either: the task provides
no second target during the delay, and the push does not enter through the task's channel. What
the record would support is a described reading beside the law: whether a 150 ms push into the
area that carries the remembered location moves the decoded location and the saccade, which is
the paper's own question, and the abstract's answer is that working memory withstands it. That
reading would say how far a direct push into a holding state moves it, a quantity the fly's
under-light heading share also describes and the law does not use. What it would not show: any
drive share, since 8Ar is never removed, any hold share, and anything about an area other than
8Ar. The licence forbids commercial use and asks that derived data be shared under the same
terms, which the project can meet, and the zip's 7.2 GB exceeds the 5 GB that needs Aarushi's
approval in one go.

## In one line each

Dryad 10.5061/dryad.547d7wmfr: a lower-bound drive share for LPFC-p in the delay, from the paper's
behaviour and not from the file, no hold share, no trials in the file.

Zenodo 10.5281/zenodo.15640851: neither number, a direct push and no removal, a described reading
of a push into a holding state at most.
