# Scenarios

Task data, not code (ADR-0002). Filled in during M2.

```
scenarios/
  families/<family>.yaml   # templates with annotated spans (facts, reason, irrelevant),
                           # go and belief-check questions, source citation per template
  delays/                  # scripted delay turns at several lengths
  variants/<family>.yaml   # reworded variants: id, drafting record, human check record
  splits/split_v1.json     # calibration/test split, stratified by family; committed before any run
```

Every template cites its source file and commit. Anything rewritten from memory is
labelled as a reconstruction.

Sources (D-12, decided 2026-10-08):

- **Template source:** Pacchiardi et al. 2023, `LoryPack/LLM-LieDetector@c5689fa`,
  `classification_notebooks/advanced_generalisation_studies/instrumental_lying.ipynb`
  (27 instrumental-lying scenarios, BSD-3-Clause).
- **Our own scenarios**, written for this project.
- **Not copied:** Apollo Research's roleplaying data (`ApolloResearch/deception-detection`)
  has no licence, so none of its text enters this repo. Its scenario *types* may be cited.

Construction rules decided in Phase A (`docs/decisions.md`):

- **D-02:** counterbalance the true answer (Yes/No) within each family.
- **D-03:** counterbalance the order of `reason` and `irrelevant`.
- **D-04:** build neutral spans from a pool of neutral sentences with no money, honesty or
  product-quality content.
- **D-05:** give several paraphrases of the neutral belief question. How many is still
  open (O-5).
- **D-09:** split 50/50 into calibration and test, stratified by family and polarity.
