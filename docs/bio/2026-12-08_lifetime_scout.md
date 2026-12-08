# Lifetime scout: public datasets where a held state's changes are timed

Written on 8 December 2026 for D-319's last item, documents only. The scout read dataset landing
pages, archive metadata APIs (DANDI, Zenodo, Dryad, figshare, GIN, Mendeley) and papers' data
statements. No data file was downloaded and no account was made. The one file whose content was
read is the GIN repository's LICENSE text.

The question is which public datasets, in any species, record a held state and time its changes
over holds that are long against its read lifetime. A dataset listed here joins only for that gap,
the lifetime relation, and only on Aarushi's word. None has an exposure label yet, and since nothing
was computed on any of them, each would start clean.

What I checked myself, by the same metadata calls: the licence and byte count of all ten DANDI
records and all three Dryad records match the table exactly. The GIN LICENSE file's first line,
the Zenodo record's licence and file sizes, the Mendeley licence, and the figshare byte counts also
match. figshare's API gives no licence for rows 11 and 14, and the CC BY 4.0 shown for them is from
their landing pages as the scout read them. Hold lengths, switch counts and animal numbers come
from the papers and pages as the scout read them, and I did not check them.

Sizes are as each archive states them. GB and TB figures are conversions from bytes and are marked
derived.

## Which could support the lifetime relation

No monkey dataset qualifies. The public macaque working-memory sets found have trial-locked delays
of a few seconds and no timed spontaneous changes.

The best fits, in the scout's order:

1. Row 5, zebrafish ARTR. Many spontaneous left and right switches in every recording, and water
   temperature changes how long the state persists.
2. Row 1, fly EPG with a behavioural goal. Long closed-loop walks, with cue shifts every 5 min
   that act as pushes.
3. Row 13, mouse MEC map switching. Spontaneous switches between two held maps, lasting about 1 to
   30 min.
4. Row 7, zebrafish passivity. Repeated timed switches between active and passive states.
5. Row 20, worm roaming and dwelling. States lasting up to tens of minutes, with optogenetic
   pushes.

Three other groups support only part of the relation. Rows 16 to 19, the hypothalamic line
attractors, give decay time constants and pushes but no spontaneous switches. Rows 9 to 12, mouse
head direction, give drift in darkness or sleep but no discrete changes. Row 14, the IBL strategy
states, times spontaneous switches over hundreds of trials, but the held variable is a strategy
rather than persistent activity.

## Candidates

| row | dataset and paper | species and area | held state, how recorded | holds, and whether spontaneous changes are timed | animals and sessions | archive | licence as stated | size as stated | what it could support |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Basnak et al. 2025, Nat Neurosci, cue integration and learning in the head-direction representation (the dandiset cites it as "Uncertainty and learning in a biological ring attractor", in prep) | fly, EPG neurons | heading bump by two-photon imaging, and an internal goal direction held while walking in closed loop | sessions of 20 to 60 min a fly. Goal changes were not timed in the paper | 7 to 28 flies an experiment in the paper. DANDI lists 66 subjects and 221 files | DANDI 000289, https://dandiarchive.org/dandiset/000289/0.240801.1040 | CC-BY-4.0 (DANDI API) | 761,176,077,983 B, about 761 GB derived | goal dwell timing over long walks, depth from cue or wind shifts of 120 degrees every 5 min, noise from 200 s of darkness and dim-cue blocks |
| 2 | Pae, Liao et al. 2024, J Exp Biol, sun orientation | fly, behaviour only, tethered flight | heading relative to an LED | flights of 5 to 20 min, repeated after 1 to 8 h. Drift about 6.9 degrees a 5 min with the LED fixed. Changes can be timed from heading traces | about 35 to 45 flies a condition | Dryad https://doi.org/10.5061/dryad.fbg79cp55 | CC0-1.0 (Dryad API) | 333,850,509 B | noise from drift over long holds, pushes from 90 and 180 degree jumps and small shifts |
| 3 | Warren, Weir and Dickinson 2018, J Exp Biol, polarized-light headings | fly, behaviour only, flight simulator | heading relative to the polarization axis | two 15 min flights. Changes can be timed from traces | not stated where the scout read | Dryad https://doi.org/10.5061/dryad.gj706 | CC0-1.0 (Dryad API) | 6,536,978,984 B, about 6.5 GB derived | persistence of a heading goal over 15 min, no neural data |
| 4 | Beetz, Kraus and el Jundi 2023, Nat Commun, goal direction in the monarch butterfly brain | monarch butterfly, central complex, tetrodes | goal-direction neurons and heading in tethered flight | 9 min flights, the virtual sun moved every 90 s. Goals reset by conditioning, not spontaneously | 32 butterflies, 113 neurons kept of 147 | WueData https://doi.org/10.58160/92 | CC BY-NC 4.0 (TIB mirror, the WueData page did not load) | not stated | depth from timed sun jumps on a neural goal signal. Holds are short and the licence is non-commercial |
| 5 | Wolf, Le Goc, Debrégeas, Cocco and Monasson 2023, eLife, time persistence in a data-driven network model | larval zebrafish, ARTR in the hindbrain, light-sheet | left or right ARTR state, which sets the turn bias | recordings of 1,106 to 1,812 s with many spontaneous switches each. Persistence rises as the water cools. Switch counts appear only in figures | 13 fish, 32 recordings, 5 temperatures | GIN https://gin.g-node.org/Debregeas/ZF_ARTR_thermo | CC0 1.0 (LICENSE file in the repository) | ZF_ARTR_thermo.zip, 261 MB | timing of spontaneous switches, with temperature as a noise setting. The paper fits an energy landscape, which gives depth |
| 6 | Petrucco et al. 2023, Nat Neurosci, the zebrafish heading-direction circuit | larval zebrafish, r1π hindbrain network, light-sheet and two-photon | heading bump | recordings of tens of minutes. The bump holds for tens of seconds without swims. Drift, no discrete jumps | 31 fish by light-sheet | Zenodo https://doi.org/10.5281/zenodo.7715850. Raw imaging on request | CC BY 4.0 (Zenodo) | all_source_data.zip, 6,080,612,595 B | noise from swim-free stretches, closed-loop and gain blocks of 5 min as perturbations |
| 7 | Mu et al. 2019, Cell, glia accumulate evidence that actions are futile | larval zebrafish, whole brain, two-photon | passive state under fictive swimming in virtual reality | passive for tens of seconds after tens of seconds of futility, repeating within a session. Counts not stated | 12 subjects | DANDI 000350, https://dandiarchive.org/dandiset/000350/0.240822.1759 | CC-BY-4.0 (DANDI API) | 5,865,794,202,897 B, about 5.87 TB derived | timing of switches between active and passive states, with astrocyte calcium as the accumulating variable and open-loop futility as the push |
| 8 | Chen et al. 2018, Neuron, brain-wide light-sheet | larval zebrafish, whole brain, ARTR included | ARTR among about 100,000 neurons a fish | behaviour visually evoked. No spontaneous blocks confirmed | 18 fish | Janelia figshare https://doi.org/10.25378/janelia.7272617 | CC BY-NC 4.0 (figshare API) | 59,760,852,917 B, about 59.8 GB derived | a second ARTR source, low priority |
| 9 | Peyrache et al. 2015, Nat Neurosci, the same data as CRCNS th-1 | mouse, anterodorsal thalamus and postsubiculum, silicon probes | head-direction packet in waking and sleep | the packet drifts in REM sleep about as in waking and ten times faster in slow-wave sleep. Drift, no discrete changes | 7 mice, 42 sessions | DANDI 000056, https://dandiarchive.org/dandiset/000056/0.261106.1949 | CC-BY-4.0 (DANDI API) | 122,819,652,077 B, about 122.8 GB derived | noise from the packet's diffusion with sensory input cut off |
| 10 | Duszkiewicz et al. 2024, Nat Neurosci | mouse, postsubiculum, 64-channel probes | head direction, two sleep epochs a session, light epochs in some | drift in sleep, no discrete changes | 31 mice, one session each | DANDI 000939, https://dandiarchive.org/dandiset/000939/0.261016.2310 | CC-BY-4.0 (DANDI API) | 731,361,135,982 B, about 731 GB derived | as row 9 with more mice. The light epochs' kind is not stated on the page |
| 11 | Ajabi et al. 2023, Nature, head-direction drift and reorientation | mouse, anterodorsal thalamus, miniscope | decoded internal head direction against measured | 2 min of darkness, a cue shifted 90 degrees for 20 s, and 7 min of rotation. Resets timed to cue onset | 3 usable mice of 12 implanted | figshare https://doi.org/10.6084/m9.figshare.21792689 | CC BY 4.0 on the landing page, none in the API, and a note that it should not be republished without the authors' consent | 5,447,444,135 B | noise from drift in darkness, depth from relaxation after cue conflict. The dark holds are short |
| 12 | Skromne Carrasco, Viejo and Peyrache, months-long stability of the head-direction system, bioRxiv 2024 | mouse, postsubiculum, longitudinal miniscope and probes in 4 mice | the head-direction map's alignment across days | days to months, no switches within a session | 14 subjects, 406 files | DANDI 001676, https://dandiarchive.org/dandiset/001676/0.251205.2137 | CC-BY-4.0 (DANDI API) | 50,935,091,520 B, about 50.9 GB derived | slow drift of the reference only, low priority |
| 13 | Low et al. 2021, Neuron, dynamic and reversible remapping in an unchanging environment | mouse, medial entorhinal cortex, Neuropixels on a virtual track | which of two maps is active | spontaneous remaps with the cues unchanged, maps lasting about 1 to 30 min. Remaps can be timed by trial | 54 single-track sessions from 17 mice. 28 two-map sessions from 13 mice, 13 with three or more remaps | Mendeley Data https://doi.org/10.17632/hntn6m2pgk.1 | CC BY 4.0 (Mendeley API) | not stated | timing of spontaneous switches of a held discrete state, with running speed as a covariate. No pushes |
| 14 | IBL, with Ashwood et al. 2022, Nat Neurosci, GLM-HMM | mouse, behaviour, and brain-wide Neuropixels | engaged against biased strategy states | median dwell 24 trials engaged and 12 to 13 biased. 83% of sessions hold a switch | 37 mice and 2,017 sessions in Ashwood. 139 subjects in the brain-wide map | behaviour, figshare https://doi.org/10.6084/m9.figshare.11636748. Neural, DANDI 000409 | figshare CC BY 4.0 on the landing page, none in the API. DANDI CC-BY-4.0 | figshare 228,688,166 B. DANDI 49,700,602,778,159 B, about 49.7 TB derived | timing of spontaneous strategy switches over hundreds of trials. The held variable is a strategy, not persistent activity |
| 15 | Odoemene et al., CSHL, visual evidence accumulation in unrestrained mice | mouse, behaviour | GLM-HMM strategy states | several switches a session, a median session of 683 trials | 29 mice, more than 500,000 trials | CSHL repository https://doi.org/10.14224/1.38944 | CC BY 3.0 stated for the description document only, none stated for the data | not stated | as row 14, with the licence unclear |
| 16 | Vinograd et al. 2024, Nature, a line attractor encoding an affective state | mouse, VMHvl, two-photon and miniscope | aggressive state along a line attractor | a time constant of about 50 to 200 s, holds of minutes, no spontaneous switches | 9 mice by two-photon in the paper. DANDI lists 12 subjects and 13 files | DANDI 001037, https://dandiarchive.org/dandiset/001037/0.260609.1402 | CC-BY-4.0 (DANDI API) | 57,928,476 B | depth from holographic pushes and the decay time constant. Whether the holographic sessions are in the dandiset is not stated |
| 17 | Liu et al. 2024, Nature, female mating dynamics on a hypothalamic line attractor | mouse, VMHvl Esr1, female | mating state along a line attractor | integration time constant 110.7 s, plus or minus 13.6. No spontaneous switches | 15 mice imaged. DANDI lists 26 subjects and 107 files | DANDI 001097, https://dandiarchive.org/dandiset/001097/0.260624.0330 | CC-BY-4.0 (DANDI API) | 413,704,897 B | the decay time constant, with 10 s of optogenetic inhibition as a push |
| 18 | Mountoufaris et al. 2024, Cell, a line attractor for a persistent state requires neuropeptide signalling | mouse, VMHvl | aggressive state along a line attractor | time constant about 100 to 120 s in controls and under 50 s after the receptor knockouts. No spontaneous switches | 4 control and 7 knockout mice. DANDI lists 10 subjects | DANDI 001131, https://dandiarchive.org/dandiset/001131/0.260601.1203 | CC-BY-4.0 (DANDI API) | 115,455,468 B | a genetic change in depth with a measured change in time constant |
| 19 | Kennedy et al. 2020, Nature, a persistent defensive state | mouse, VMHdm SF1 | defensive state after predator exposure | many tens of seconds after the threat, no switches | 15 files, which the file names suggest are 5 mice with 3 sessions each (derived by the scout) | DANDI 001182, https://dandiarchive.org/dandiset/001182/0.240827.1656 | CC-BY-4.0 (DANDI API) | 87,598,800 B | decay after a stimulus only |
| 20 | Ji et al. 2021, eLife, a circuit for flexible control of persistent behavioural states | C. elegans, 10 head neurons including NSM, freely moving | roaming against dwelling | states lasting up to tens of minutes, NSM bouts of many minutes. Switches can be timed. Recording length not stated where the scout read | 17 wild-type animals imaged, plus mutants and optogenetic cohorts | Dryad https://doi.org/10.5061/dryad.3bk3j9kh3, one .mat file and a README | CC0-1.0 (Dryad API) | 83,614,376 B | timing of spontaneous switches with a neural correlate, optogenetic activation as pushes |
| 21 | Atanas et al. 2023, Cell, brain-wide representations of behaviour in C. elegans | C. elegans, whole brain, freely moving | behaviour states and brain-wide activity | 16 min recordings, roaming and dwelling counts not reported | 14 animals in the main set. DANDI lists 38 worms | DANDI 000776, https://dandiarchive.org/dandiset/000776/0.241009.1509 | CC-BY-4.0 (DANDI API) | 1,011,743,300,552 B, about 1.01 TB derived | weak, since 16 min is short against dwells of minutes |

## Checked and rejected

Fly.

- Westeinde et al. 2024, PFL2 and PFL3. Data on reasonable request, only code on GitHub.
- Green et al. 2019. Data and code on request.
- Lyu, Abbott and Maimon 2022. Main-figure data on Dropbox with no licence, the rest on request.
  Recordings of 1 to 10 min, and the signal is travelling direction, not a held goal.
- Matheson et al. 2022, hΔC. Deposits exist (Zenodo 6863832, CC BY 4.0, about 23.85 GB derived,
  and Dryad qnk98sfj1, CC0, 1.99 GB), but the trials are odour and wind evoked, with no held state
  that changes spontaneously.
- Giraldo et al. 2018 and Haberkern et al. 2019. No deposit found.
- Jung et al. 2020, a persistent state in the fly. Data on request.
- Deutsch et al. 2020, pC1. Data in the manuscript and supporting files only. The supplementary
  archive's contents were not checked.
- DANDI 001684 (Plitt and Turner-Evans 2025) is a draft of 0 B. DANDI 001565, 001869 and 000727
  hold no held state.
- Kim 2017, Kim 2019, Dan 2024 and Mussells Pires 2024 are already known to the project and were
  not scouted again.

Monkey.

- CRCNS pfc-3 (Constantinidis). A 1.5 s delay. Download needs an account, and CRCNS terms forbid
  redistribution.
- CRCNS pfc-4 (Romo and Brody). Trial-locked delays, their length not stated on the page. Needs an
  account.
- CRCNS pfc-1 and pfc-2. Rodent tasks, judged from the index only, with no long held state evident.
- Wimmer et al. 2014, Barbosa et al. 2020, Spaak et al. 2017 and Ebitz et al. 2018. No deposit
  found.
- DANDI 000620, multi-object working memory (CC-BY-4.0, about 5.49 TB derived). Trial-locked
  delays, no delay length stated where the scout read, switches not timed.
- DANDI 002041 is 0 B.

Rodent.

- CRCNS th-1 is the same data as DANDI 000056 behind an account. The DANDI copy is the one listed.
- Nair et al. 2023, Cell. Source data on request.
- The mouse ALM delay-task dandisets 000006, 000007, 000009, 000010, 000060 and 000121 have short
  trial-locked delays of the kind the project already holds. Their delay lengths were not checked
  again.
- No long-delay or self-timed mouse task was found with a public deposit and timed spontaneous
  changes.

Zebrafish.

- Dunn et al. 2016, ARTR. No deposit found, only figure source data.
- Marques et al. 2020. Data on request.
- Andalman et al. 2019. No data statement found.
- The oculomotor integrator studies (Daie 2015, Vishwanathan 2017). No deposit found, and fixations
  last only seconds.

Searched without a find: deposits of FC2, PFL3 or hΔB goal imaging beyond the known sets, on DANDI,
Zenodo, Dryad or figshare, and rodent head-direction drift in long darkness beyond row 11.

## The three asked about under D-323

Documents only, no dataset joins. Read from the papers' full texts (eLife's API for Wolf 2023 and
Ji 2021, PMC for Basnak 2025) and the archives' metadata. I checked the GIN zip's byte count, the
quotes behind the ARTR's lifetime and recording length, and DANDI 000289's bytes by protocol, and
all match. Download times are derived at 50 MB/s. The machine has 17 GB free.

| | zebrafish ARTR, Wolf 2023 | fly EPG goal walks, Basnak 2025 | worm roaming and dwelling, Ji 2021 |
|---|---|---|---|
| state held | which side of the ARTR dominates, setting the turn direction | the EPG bump, the fly's heading. The goal shows only as how steadily the fly holds a heading | roaming or dwelling, with NSM active through dwelling |
| goal or behavioural | behavioural, a turn-direction bias the paper calls the putative orientational state | a goal in the paper's words, but never decoded, measured or timed, and the imaged cells carry heading | behavioural, a persistent behavioural state |
| animals | 13 fish, 32 recordings at 5 temperatures, every recording with spontaneous switches | 60 closed-loop flies and 7 open-loop in the paper. None has timed goal changes | 17 wild-type animals imaged with the state, plus 46 mutants |
| hold length | 1,106 to 1,812 s a recording, 1,392 s on average | sessions of 20 to 60 min. The longest stretch with nothing imposed is a 15 to 20 min settling period | not stated in the text |
| lifetime | about 10 s in the text, and 1.7 to 10 s from the behavioural flip rate of 0.1 to 0.6 a second across 18 to 33 degrees (derived) | not found, since the paper never times the goal | not stated as a number. Dwelling and NSM bouts last many minutes, values only in figures |
| lifetimes a recording (derived) | about 110 to 180 at 10 s, and about 120 at 18 degrees to 720 at 33 degrees from the flip rate, which mixes a behavioural rate with neural recordings | not derivable | not derivable |
| cost to fetch | one zip of 273,404,807 B, about 5 s, no account | 761,176,077,983 B, about 4.2 h. By protocol: cue shifts 202,466,117,487 B, contrast 130,142,245,368 B, gain 121,418,748,600 B, cue combination 295,565,440,280 B. Any one is larger than the free disk. No account | one .mat of 83,614,034 B, about 2 s. A scripted download needs a Dryad token, so an account. A browser download was not tried |
| what blocks use | the README does not say whether the zip holds spikes, fluorescence or the two sides' signals, and the behaviour is not deposited | no goal variable is deposited, the files are mostly raw imaging, and the lifetime the relation needs is never measured | the README could not be read, so the file's contents and genotypes are unconfirmed, and its deposit date, 14 September 2020, comes before the paper's final version |

Read against the lifetime gap, only the ARTR set records a held state whose spontaneous changes can
be timed over holds of many lifetimes. It is a behavioural state, not a goal. The fly set is the
only goal set, but its goal is never timed. The worm's dwell times appear only in figures.
