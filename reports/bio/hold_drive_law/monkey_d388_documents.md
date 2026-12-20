# Monkey delay datasets, documents only (D-388 item 6)

Written on 11 December 2026 under D-388 item 6. Nothing was downloaded, no account was created and
no terms were accepted. Pages were read as documents: repository records and their APIs, READMEs
shown on repository pages, and papers through PubMed Central where the publisher's page refused
automated reading. The fetch tool saved two CRCNS documentation PDFs (data descriptions, not data)
to the session's scratch folder on its own, and they were read as documents. The Dryad deposit of
Mendoza-Halliday et al. was not looked at again, as item 5 ruled. Anything a page did not say is
marked "not stated".

## 1. Zenodo 10.5281/zenodo.15640851, Soldado-Magraner, Minai, Yu and Smith 2025

Sources: the Zenodo record and its API entry, the README of the code repository
`jsoldadomagraner/PFC_uStim`, and the paper, J Neurosci 2025, DOI 10.1523/JNEUROSCI.2197-24.2025,
read in full at PubMed Central (PMC12424962).

| item | answer | where it comes from |
|---|---|---|
| licence | CC BY-NC-SA 4.0 | the Zenodo API record and the README |
| task | memory-guided saccade to one of four targets (45°, 135°, 225°, 315°). Target 100 ms in Monkey W and 200 ms in Monkey S, delay 1.25 or 1.55 s (W) and 1.5 or 2 s (S), saccade within 200 ms and held 150 ms in the target window | paper |
| areas | dorsolateral prefrontal cortex, area 8Ar, Utah arrays. One array in left 8Ar in W, left and right 8Ar in S. Multiunit activity per electrode, counts in 50 ms bins | paper |
| single trials | not stated. The record describes the 7.2 GB zip only as the data package for the paper. The paper's analyses are per trial and the README's scripts compute reaction times, saccade precision and error fraction from the package, which suggests trials are in it, but no page says so | record, README, paper |
| error or off-target trials | not stated for the deposit. The paper reports that target misses, saccades toward the target that land outside its window, are most errors, with a few trials of no saccade or a saccade elsewhere, and that fixation breaks were excluded from analysis. Its neural analyses use correct trials | paper |
| stimulation conditions | delay microstimulation through the array, monopolar, a 150 ms train of 0.25 ms biphasic pulses at 350 Hz. 50 µA on one electrode in W, 125 µA on each of a pair in S, set below the current that moves the eyes. Onset 500 ms after the target's offset in W and 500, 600 or 700 ms in S. 21 patterns in W over 30 experiments in 10 sessions, 4 in S in one session, interleaved with no-stimulation trials | paper |
| behaviour per trial | not stated for the deposit. The README's `reactiontimes.m`, `saccadeprecision.m` and `errors.m` read behaviour from the package, which suggests per-trial behaviour is in it | README |
| access | open download of one file, 7,224,146,016 bytes | Zenodo record |

The record does not describe the zip's contents, so every "yes" above would need the README inside
the archive or a question to the authors. Nothing here is a removal, so no drive share. The
earlier note (`monkey_open_datasets.md`, section 2) gives what the deposit could support.

## 2. The search

DANDI, Dryad, Zenodo, OSF, Mendeley Data and CRCNS were searched for monkey delay tasks with
single-trial recordings and error trials. Zenodo's search API answered every query with a rate
limit, so Zenodo records were found by web search and then read through the record API. OSF's
public projects titled "working memory" were human studies in the part read. The table lists every
candidate found, with what its own page or its paper says.

| repository and identifier | paper | animals, task, delay | areas | single trials | error trials | behaviour per trial | licence | access terms | size |
|---|---|---|---|---|---|---|---|---|---|
| Dryad 10.5061/dryad.kkwh70sct | Panichello et al. 2024, Nature | 3 rhesus, spatial working memory, 50 ms cue at one of 8 places, delay 1.4 to 1.6 s, memory saccade and match trials interleaved | lateral prefrontal cortex, area 8 and 9/46, Neuropixels | yes, spikes per trial in 1 ms bins | yes, a stop condition per trial (correct, incorrect, fixation break, target break, terminated) and a correct flag | outcome and cue per trial, saccade endpoint not listed | CC0 1.0 (Dryad API) | open download. The README asks users to contact the authors before use | 151.8 MB, 25 files |
| CRCNS pfc-3, DOI 10.6080/K0ZW1HVD | Qi et al. 2011, Meyer et al. 2011 | 4 macaques, spatial and feature match or nonmatch, before and after training, 1.5 s delays | lateral prefrontal cortex, single electrodes | yes, one neuron per file with its trials | not stated, the description names no outcome field | event times only | not stated | a free CRCNS account | not stated, 8,041 files |
| CRCNS pfc-4, DOI 10.6080/K0V40S4D | Romo et al. 1999, Brody et al. 2003 | 2 macaques, vibrotactile frequency comparison, 3 s delay | prefrontal cortex | yes, a row per trial | yes, a "hit" column per trial | hit, both frequencies, onset | not stated | a free CRCNS account | not stated |
| Mendeley Data 10.17632/9zd4yhkgb3.1 | Serrano-Fernández, Romo and Parga 2025, PNAS | 2 macaques, vibrotactile frequency comparison, delay not stated on the page | S2, and prefrontal cortex in one animal | single-neuron spike trains, per-trial layout not stated | not stated | "behavioral variables", which ones not stated | CC BY 4.0 | open download | not shown |
| DANDI 000620 | Watters et al. 2026 preprint | 2 rhesus, multi-object working memory, 1 s delay, saccade to the cued object's place | dorsomedial frontal cortex (Neuropixels) and FEF | yes, NWB with behaviour and task | the paper reports per-trial accuracy, error rows in the trials table not stated | accuracy, reaction time and response place in the paper, field names not stated | CC BY 4.0 | open download | 5.49 TB, 142 files |
| Dryad 10.5061/dryad.gb5mkkwk7 | Hart and Huk 2020, eLife | 2 rhesus, memory saccade, delays 0.5 to 2 s | LIP and FEF | not stated, one zip and no README on the page | not stated | not stated | CC0 1.0 (Dryad API) | the page says download needs a login | 39.19 GB |
| Mendeley Data 10.17632/fhx5s7zxg7.2 | Tang et al. 2022, Nat Commun | 2 rhesus, spatial match or nonmatch across training, delays 0.25 to 1.5 s | dlPFC, areas 8a and 46 | not stated | not stated | not stated | CC BY 4.0 | "Permission is required for using this dataset" | not shown |
| Zenodo 17662560 | Mozumder et al., preprint 10.1101/2025.10.12.681904 | 3 macaques, a working-memory task not described on the record | dlPFC, and posterior parietal cortex in one animal | not stated | not stated | behaviour files present, contents not stated | CC BY 4.0 | restricted, access by request through Zenodo | not listed |
| Dryad 10.5061/dryad.zkh1893ft | Garwood et al. 2023, Sci Adv | 1 macaque, sample and match working memory under GABA, saline, aCSF or no infusion, delay not stated | premotor cortex and putamen | yes, start and end index per trial | yes, a correct flag per trial, plus completed and fixation-break flags | sample, match, correct place, reaction time | CC0 1.0 (Dryad API) | the page says download needs a login | 11.65 GB |
| Zenodo 14360532 | Calangiu and Mante 2025, Cell Reports | 3 rhesus, reward decision, perceptual decision and instructed saccade, delay not stated | dlPFC, Utah arrays | 10 ms bins aligned to task events, per-trial layout not stated | not stated | eye movements, others not stated | CC BY 4.0 | open, raw data at an ETH collection | 13.5 GB |
| Dryad 10.5061/dryad.4j0zpc88b | Enel, Wallis and Rich 2020, eLife | 2 macaques, a cue predicts a delayed reward, a joystick task in the delay | OFC and ACC | smoothed binned rates, single-cue trials, layout not stated | not mentioned | not mentioned | CC0 1.0 (Dryad API) | open | 1.52 GB |
| DANDI 000121 | Even-Chen et al. 2019, PLoS Comput Biol | 2 rhesus, delayed cursor reach, not a working-memory task | PMd and M1 | yes, trial-level task data | not stated | hand, eye, cursor | CC BY 4.0 | open | 44 GB |
| DANDI 000128 and 000138 to 000140 | Churchland and Kaufman, Neural Latents Benchmark | 1 rhesus, delayed maze reach, not a working-memory task | M1 and PMd | yes | not stated | hand, cursor, eye | CC BY 4.0 | open | 694 MB |
| GitHub comptelab/interplayPFC | Barbosa et al. 2020, Nat Neurosci | 2 rhesus with units, oculomotor delayed response, 3 s delay | dlPFC | "raw or minimally processed data", layout not stated | not stated | not stated | GPL 3.0 (repository) | open, less processed data on request | not stated |

Found and set aside. CRCNS pfc-7 (Hunt, Malalasekera and Kennerley) is an information search task
with no delay to hold. Mendeley 10.17632/z3n7vjh2cz.1 (Constantinidis lab, CC BY 4.0) holds field
potentials only, though its description says error trials are in it. Zenodo 5739376 (Xie et al.
2022) is two-photon imaging with access by contact. Dryad 10.5061/dryad.12jm63z0r and
10.5061/dryad.c2fqz61kb hold figure-level files or a task with no delay. Several papers with
delay-task recordings name no deposit and offer data on request (Panichello and Buschman 2021,
Spaak et al. 2017, Cavanagh et al. 2018, Brincat et al. 2021, Lundqvist et al. 2016, Masse et al.
2017, Murray et al. 2017, Khanna et al. 2020). No deposit was found for Pesaran, Snyder,
Bouchacourt and Buschman, Jacob and Nieder, Wimmer et al. or Rigotti et al.

## 3. In short

The deposits that state both single trials and error trials on their own pages are Dryad
10.5061/dryad.kkwh70sct (CC0, open, a request to contact the authors, 151.8 MB, lateral prefrontal
cortex, a 1.4 to 1.6 s delay), CRCNS pfc-4 (Romo, a free account, a hit column per trial) and Dryad
10.5061/dryad.zkh1893ft (CC0, a login, premotor cortex and putamen under infusion). Of these only
the Garwood deposit removes something, by GABA infusion, and none silences the recorded area
during the delay with light. The Soldado-Magraner deposit is a push, not a removal, and its
contents are not described. Nothing here is opened until Aarushi says so.
