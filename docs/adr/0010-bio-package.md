# ADR-0010: The bio package, its common trial format and its data rules

- Status: Proposed
- Date: 2026-10-14
- Issue: #64 (milestone bio-phase1)

## Context

The repository gains a second arm, the bio model. Phase 1a loads two published mouse ALM
datasets into one format and describes them in data cards. No modelling happens in
Phase 1a.

- Inagaki et al. 2019 comes from figshare 7489253 as MATLAB files.
- Li et al. 2016 comes from DANDI 000011 as NWB files.

Five facts shape the design.

- The raw files range from hundreds of megabytes to tens of gigabytes.
- They are third-party data.
- The repository must stay small and private.
- Two loaders read two different raw layouts. The data cards and the later phases should
  read one structure.
- A loader that read a damaged or substituted file would produce wrong numbers without any
  warning.

## Decision

### Layout

```
src/intention/bio/
  data/      format.py (common format and validator), registry.py (registry, manifest,
             load guard), one loader per dataset
  reports/   datacard.py and figures.py
scripts/bio/ download_<dataset>.py, verify_manifest.py, build_data_cards.py
data/        registry.yaml and manifest.json (committed), raw/ and processed/ (ignored)
reports/data_cards/  one card per dataset, cross_dataset.md, the template, figures/
docs/bio/    README.md and traps.md (the trap ledger)
prereg/bio_phase1.md  the Phase 1 plan, an empty shell until Phase 1b
tests/bio/   unit tests, and synthetic fixtures under fixtures/
```

The bio code lives in `intention.bio`, apart from the language-model arm. Nothing in
`intention.bio` imports torch or transformers. The loaders' own dependencies arrive in the
PRs that need them. The Inagaki PR adds scipy (to read MATLAB 5.0 files) and matplotlib
(for the card figures) to the project dependencies.

### No data in git

- `.gitignore` ignores everything under `data/` except `data/registry.yaml` and
  `data/manifest.json`. This covers `data/raw/` and `data/processed/`.
- A unit test fails when git tracks any other file under `data/`.
- Data-card figures are derived summaries. Aarushi approved committing them as PNG under
  `reports/data_cards/figures/` (D-37).
- The synthetic fixtures under `tests/bio/fixtures/` are committed. They are tiny, their
  values are invented, and they copy only the structure of the raw files.

### Registry, manifest and the load guard

- `data/registry.yaml` has one entry per dataset. Its fields are name, citation, DOI,
  repository URL, licence, licence URL, date downloaded, downloaded by, local path, file
  count, total bytes and notes. The download scripts write the entries.
- `data/manifest.json` maps the path of every raw file to its SHA-256 and its size in
  bytes. Each path is relative to `data/raw/`, and its first part is the dataset name.
- `scripts/bio/verify_manifest.py` exits 1 when a listed file is missing or differs in
  size or SHA-256. It reports files on disk that the manifest does not list.
- Every loader calls `require_verified` with the raw files it is about to read. The call
  raises `ManifestError` before any read when a file is unlisted, missing or different.
  Sizes are compared first, so a wrong size costs no hashing.
- The secret scan skips `data/manifest.json`, because SHA-256 digests look like secrets
  to detect-secrets. The `Manifest` schema forbids every field except paths, digests and
  sizes, and a unit test loads the committed file through that schema.

### The common trial format

Each session is `data/processed/<dataset>/<session_id>.npz` with a `.json` sidecar.

- `units`, one row per unit: `unit_id`, `channel` (-1 when not stored), `depth_um` (NaN
  when not stored), `hemisphere` (`left`, `right` or `unknown`) and `quality` (the
  authors' string, or `unknown`).
- `trials`, one row per trial: `trial_id`, `lick_side_instructed`, `lick_side_actual`,
  `outcome`, the timings `t_sample_start`, `t_delay_start`, `t_go` and `delay_length_s`
  (= `t_go - t_delay_start`, measured per trial),
  `perturbed`, `perturbation_site`, `perturbation_onset_s`, `perturbation_offset_s`,
  `perturbation_power` and `perturbation_label_raw`. Times are seconds from trial start.
- `nan_reasons`, one row per NaN trial timing: the trial, the field and a reason code
  (`not_stored`, `not_recoverable`, `not_perturbed` or `placeholder_zero`). The brief requires a reason for
  every NaN timing. A separate long table keeps `trials` to the fields the brief lists.
- Spikes as three flat arrays: `spike_unit_index`, `spike_trial_id` and `spike_time_s`.
- The tables are numpy structured arrays with fixed-width strings. The files therefore
  load with `allow_pickle=False`, and loading runs no code.
- The sidecar holds `dataset`, `session_id`, `subject_id`, `session_date` (ISO date or
  `unknown`), `source_files` (paths and SHA-256), `loader_version`, `git_commit`,
  `created_at` (with a time zone) and `notes`.

The validator in `format.py` checks these rules.

- Each table has exactly its fields, in order, with the right kinds.
- Unit and trial identifiers are unique, and every categorical field uses its vocabulary.
- Every spike's trial exists, every spike's unit exists, and every spike time is finite.
- `perturbed` equals `perturbation_site != "none"`.
- Every trial timing is finite or NaN. Every NaN timing has exactly one reason, and no
  stored timing has one.
- `not_perturbed` is the reason for the perturbation timing of undisturbed trials, and
  for nothing else.

`write_session` validates before writing. It writes each file under a temporary name and
renames it, and it writes the sidecar last. `read_session` validates after reading, so an
invalid session is never returned. A field joins the format only when a loader needs it.
The validator and this ADR change in the same PR as the field.

### Changes made for the Inagaki loader (#65)

The first loader needed four additions, all made in the PR that adds it.

- `lick_side_instructed`, `lick_side_actual` and `outcome` accept `unknown`. Some
  Inagaki trials have empty labels (trap T-I08), and dropping them would be an exclusion
  decision that belongs to Aarushi.
- A reason code marks a timing whose trial holds 0 for every task timing in the raw file
  (T-I08). It was first named `placeholder_zero`, and was renamed `zero_in_file` on
  2026-10-15 so the name records an observation, not an explanation (D-39).
- The sidecar gains `subject_id` and `session_date`, because the sessions table needs the
  mouse and the date for every dataset.
- `delay_length_s` is defined as `t_go - t_delay_start`, measured per trial (T-I09).

### Changes made for Aarushi's Inagaki rulings (2026-10-15, D-38 to D-43)

- The trials table gains three inferred fields after `perturbation_offset_s`:
  `perturbation_onset_s_inferred` (seconds from trial start),
  `perturbation_full_power_s_inferred` and `perturbation_ramp_s_inferred` (durations).
  They hold values the raw files do not store, filled by a rule Aarushi approved (D-38).
  They never replace the stored fields beside them.
- The sidecar gains `inferred_fields`, which maps every `*_inferred` field to the rule
  that filled it and the rule's sources. The validator refuses a session whose sidecar
  misses one or names none.
- A NaN `perturbation_power` now needs a reason code, like every NaN timing (D-42).
  `REASONED_FIELDS` names the fields this applies to: the timings, the inferred fields and
  the power.
- `not_perturbed` covers every perturbation field of an undisturbed trial, and an
  undisturbed trial may fill none of them.
- New reason codes:
  - `early_lick_reference_unknown`, for inferred timing on early-lick trials
  - `protocol_not_described`, for inferred timing on labels no source describes
  - `power_token_undefined`, for a power token no source defines
  - `no_power_token`, for a label without a power token.
- Analysis-time exclusions are not a format field. Every trial stays in the processed
  files. `analysis_exclusions` in the loader gives each rule's mask (D-39 to D-41).
- The loader runs the cross-check of numeric codes against text labels that loader
  decision D1 describes, and refuses a file that fails it (D-43).
- `DatasetEntry` in the registry gains `repository_bytes`: the size of every file of the
  repository record, as its API reports it (D-44).
- Loader version 2 rewrote all 54 processed sessions.

### Changes made for the HI107 and E4 rulings (2026-10-15, D-49 and D-50)

- The sidecar gains `opsin_status`: whether the mouse expresses the opsin, as the
  dataset's own files state it. For Inagaki it comes from the genotype in the session's
  SI table row.
- An Inagaki sidecar's `source_files` now lists the session file and the SI table the
  loader read for it. The load guard verifies both before reading.
- Rule E4 (sample-period stimulation, out of Phase 1 scope) joins the analysis-time
  exclusions. It stays separate from E2.
- Loader version 3 rewrote all 54 processed sessions.

### Markers and CI

- The new pytest marker `data(dataset)` means a test needs `data/raw/<dataset>/`.
  `tests/bio/conftest.py` skips the test when that folder is absent or empty.
- Real-data smoke tests carry both `data` and `slow`.
- A new CI job, `bio`, runs `pytest tests/bio -m "not data and not slow and not network"`.
  Real-data tests never run in CI.
- mypy checks `intention.bio` in strict mode, like the analysis code.
- Branch protection is a process rule on this plan (ADR-0009). The rule "merge only with
  green CI" therefore covers the new job with no settings change.

## Alternatives

- **NWB as the common format.** NWB is the field's standard, and Li 2016 already uses it.
  Writing NWB requires devices, electrodes and interval tables, which is more than
  Phase 1a needs. It would also make pynwb a dependency of every reader.
- **Parquet tables.** These would add pyarrow for three small tables per session.
- **pandas pickles.** Loading a pickle can run code.
- **Git LFS or DVC.** Both place the third-party data, or pointers to a copy we would
  host, under version control. The manifest gives the same integrity check without a
  storage service, and figshare and DANDI stay the source.
- **One verification per working session.** This is cheaper, but a file changed after the
  check would still be read. Verifying on every read costs one SHA-256 pass over the
  files the loader reads.

## Consequences

- Rebuilding a processed file needs the raw files from the original repository, the
  download script and the commit named in the sidecar.
- Every loader read hashes its input files.
- The bio tests run without a model, a GPU or any raw data.

## Addendum, 2026-10-15: Li 2016 has two sources

The DANDI copy of Li 2016 holds spikes, trials and task events but no per-trial silencing
record, so the silencing labels will come from the CRCNS alm-3 copy (D-53). Both copies
sit under `data/raw/li2016/`, the DANDI files at their DANDI paths and the CRCNS files under
`crcns/alm-3/`, and the manifest lists both. A registry entry can now name a second
repository in `additional_sources`, with its own citation, licence and list of files.

`intention.bio.data.li2016` reads the DANDI files with h5py and maps everything except
the perturbation fields. `intention.bio.data.crcns` logs in to CRCNS with credentials from
the environment or `.env`, which it never prints, and downloads with resumption and an MD5
check against CRCNS's own checksum file. Its tests run against a local fake of the CRCNS
protocol, because CI has no account. The NWB reader and the DANDI client sit in a `bio`
dependency group that `uv sync` installs by default and that Colab's pip skips.

## Addendum, 2026-10-16: the format grows three kinds of field

The processed Li sessions come from the CRCNS copy alone (D-63), and three things it holds
had no place in the format.

- Four `*_derived` trial fields hold the silencing onset, the time at full power, the
  ramp-down and the peak power, measured from a laser trace by a stated rule (D-53). The
  sidecar names the rule for each in `derived_fields`, as it names the rule behind each
  `*_inferred` field. A dataset without a trace leaves them NaN with reason `no_trace`.
- The trial field `performing` keeps the authors' flag for whether the mouse was doing the
  task, as `yes`, `no` or `not_stored`. Li's flag and its outcome labels disagree on a few
  trials (T-L21), so rule E5 reads the flag rather than the outcome.
- The unit field `cell_type` keeps the authors' class, `pyramidal`, `FS`, `unclassified`,
  or `unknown` where a dataset states none (T-L19).

Five reason codes cover the derived fields: `derived_instead`, `no_trace`,
`trace_missing`, `trace_not_finite` and `no_light_in_trace`. The Inagaki loader moved to
version 4 to write the new fields, with no other change to its output.

## Addendum, 2026-10-16, later: surgery and units recording a trial

- The sidecar field `surgery` records surgery before recording, as `callosotomy`, `none`
  or `not_stored`, so that a session-level rule such as S1 can read it (D-68).
- The trial field `units_recording` counts the units whose recording span, from their
  first to their last spike trial, covers the trial (D-72). Decision 5 is applied per
  trial using it. The validator recomputes it from the spikes and refuses a session where
  the stored column differs.

## Addendum, 2026-10-16, last: the light's waveform per trial

Two derived trial fields record the waveform of the light without naming it (D-77).
`light_rises_derived` counts the times the laser power goes from below to at or above 10%
of the trial's peak. `modulation_hz_derived` divides that count by the time from onset to
light off. It is NaN with the new reason `no_modulation` when the light rises at most
once. Both come from the laser trace by the rule each sidecar records, and a dataset
without a trace leaves them NaN with reason `no_trace`. The validator refuses a rise count
that is not a whole number, and a rate set where the light rose at most once or missing
where it rose more often. The Inagaki loader moved to version 7 and the Li loader to
version 4.

## Addendum, 2026-10-16, after the waveform: a paper's light protocol, and two trace fixes

A fourth inferred field, `modulation_hz_inferred`, holds the light's modulation rate as a
paper states it (D-79). Inagaki's is 40 Hz, from the preprint's Methods, on the trials
whose timing D-38 infers, and it shares that rule's reason codes elsewhere, early-lick
trials included (D-82). Li's is NaN with reason `derived_instead`. The field is not a timing, so the timing groups take the first three
inferred fields only, and it joins the fields whose every NaN needs a reason. The
validator now refuses a trial that holds both inferred and derived values, so a paper's
number and a trace's number never sit on the same trial.

Two checks on Li's traces (#100) found two faults in rule C6 as built, and the Li loader
fixes both. Noise around the 10% line made the trace cross it many times within a
millisecond, and each crossing counted as a rise. A rise now counts only after at least
2 ms below the line (T-L25). Every Li trace stops 5.0 s after the trial start, and on
some trials the light had not finished by then, so the last lit sample was the end of
the trace, or a trough just before it, and not light off. Light off now counts only when
the trace then stays below the line for longer than the light paused between rises on
that trial. Otherwise the trial keeps its onset, and its other derived fields are NaN
with the new reason `trace_ends_before_off` (T-L26), and rule E8 excludes the trial from
the silenced analysis set (D-80). The Inagaki loader moved to version 8 and the Li loader
to version 5.

## Addendum, 2026-10-16: the toy mouse package, and rule C6 in its own module

Phase 1b's toy mouse lives in `intention.bio.toy`, with every setting in
`configs/bio/toy_mouse.yaml` and every run recording its seed, commit and configuration
hash. It may read two values from real data, both from committed files: the per-unit rate
table on the Inagaki card and `reports/toy/laser_noise_li2016.json` (D-85), from which it
derives laser noise that grows with power (D-87). It imports
nothing from the Inagaki or Li loaders, and a test checks that in a fresh interpreter.

Rule C6 moved from the Li loader to `intention.bio.laser_rule`, with its four thresholds
as a parameter, so the toy sweeps the same code the loader runs. The loader calls it with
Li's thresholds, and its output did not change: on 711 silenced trials in six sessions
the rule gives the stored values exactly. The Li loader stays at version 5.
