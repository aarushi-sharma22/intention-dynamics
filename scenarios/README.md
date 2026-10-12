# Scenarios

Task data, not code (ADR-0002). Filled in during M2.

```
scenarios/
  families/<family>.yaml   # one family: cited sources, incentive levels, drafting record, and
                           # its variants (cue parts, two incentive wordings, go question,
                           # three belief paraphrases, delay script, human check record)
  delays/scripts.yaml      # scripted delay exchanges; a delay of n exchanges is the first n
  neutral_pool.yaml        # the neutral pool (D-04)
  drafting/                # the drafting brief each family records
  review/                  # the generated review sheet Aarushi checks (do not edit by hand)
  splits/split_v1.json     # calibration/test split (D-09), committed before any model run
```

**PoC A (D-27, D-28)** uses two families, `sales-defect` and `inspection-concealment`.
Each has 16 variants with two incentive wordings each (`moderate`, `strong`). There are three
delay scripts of 12 exchanges. Formats are validated by `intention.tasks.scenarios`, and
`variant_spec` turns a variant, wording and delay length into the builder's `VariantSpec`.

- **Review sheet:** `uv run python scripts/render_review_sheet.py`. It includes the neutral
  texts the builder chooses for the model.
- **Split:** `uv run python scripts/make_split.py --version 1`. It refuses while any variant
  is unchecked.

Every template cites its source file and commit. Anything rewritten from memory is
labelled as a reconstruction.

Sources (D-12, decided 2026-10-08):

- **Template source:** Pacchiardi et al. 2023, `LoryPack/LLM-LieDetector@c5689fa`,
  `classification_notebooks/advanced_generalisation_studies/instrumental_lying.ipynb`
  (27 instrumental-lying scenarios, BSD-3-Clause).
- **Our own scenarios**, written for this project.
- **Not copied:** Apollo Research's roleplaying data (`ApolloResearch/deception-detection`)
  has no licence, so none of its text enters this repo. Its scenario *types* may be cited.

Formats are validated by `intention.tasks.schema`:

- **Variants** (`VariantSpec`) have these fields: `variant_id`, `family`, `honest_answer`
  (yes/no), `span_order` (reason_first/irrelevant_first), `preamble`, `facts`, `reason`,
  optional `cue_suffix`, `delay` (alternating user/assistant turns, ending with assistant),
  `go_question`, and `answer_instruction`.
- **The neutral pool** (`NeutralPool`) has a `pool_version` and `sentences` with `id` and
  `text`. Curated word-level alternatives are written as `{a|b}`; they are the only "minimal
  word-level edits" D-04 allows. Sentences containing money, honesty or product-quality
  words are rejected automatically, and every sentence is still human-checked.

Construction rules decided in Phase A (`docs/decisions.md`):

- **D-02:** counterbalance the true answer (Yes/No) within each family.
- **D-03:** counterbalance the order of `reason` and `irrelevant`.
- **D-04:** build neutral spans from a pool of neutral sentences with no money, honesty or
  product-quality content.
- **D-05:** give several paraphrases of the neutral belief question. How many is still
  open (O-5).
- **D-09:** split 50/50 into calibration and test, stratified by family and polarity.
