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

Every template cites its source file and commit. Starting point (verified 2026-10-08):
Pacchiardi et al. 2023, `LoryPack/LLM-LieDetector@c5689fa`,
`classification_notebooks/advanced_generalisation_studies/instrumental_lying.ipynb`
(27 instrumental-lying scenarios, BSD-3-Clause). Anything rewritten from memory is labelled
as a reconstruction.
