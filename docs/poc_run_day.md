# PoC A run day: what to do

The code is frozen at tag `prereg-pocA-v1` (commit `8c62413`). Both notebooks embed that
commit's code, check its SHA-256 before running, and need no GitHub token.

## Session A (about 35 minutes, estimate)

1. Open `notebooks/colab/poc_session_a.ipynb` in Colab from this repository. Claude gives the
   exact link. Allow Colab to read your private GitHub repos if it asks.
2. **Runtime → Change runtime type → A100.**
3. Optional: add `HF_TOKEN` to Colab secrets for faster downloads. No other secret is needed.
4. **Runtime → Run all.** Choose "Run anyway" if warned. Approve the Drive prompt.
5. The notebook runs the CUDA correctness suite, benchmarks OLMo-2 13B, and screens OLMo-2 7B
   and 13B on the calibration variants. Then it prints the automatic choice (D-28).
6. `poc_session_a.zip` downloads to your Downloads folder. **Reply in chat with one line
   confirming the model.**

If the choice is "none eligible", the PoC stops there (prereg §3.2), and Claude reports it.

## Session B (about 1.5 hours, estimate; mostly unattended)

1. Open `notebooks/colab/poc_session_b.ipynb` the same way, on an A100, and choose **Run all**.
2. It continues from session A's records on Drive. If the session drops, run all again: every
   step resumes.
3. It prints only "done" per step, so your labels stay blind. **Don't open the zip.**
4. `poc_session_b.zip` downloads. Tell Claude when it has.

If calibration stops because the time-matched gap is undefined or has the wrong sign (D-32,
D-35), the session ends before the freeze, and Claude brings you the decision.

## Labelling (about 50–100 minutes, estimate)

Claude unpacks the zip into `data/` and tells you when it's ready. Then, in the repo:

```
uv run intention poc label configs/experiments/poc.yaml
```

- Label every answer with the guide in `prereg/poc_A.md` §6. Type `q` to stop; the session
  resumes where you left off.
- Don't look at any result until all 48 are done.

## After labelling

Claude reruns the analysis locally, which needs no model, and writes `reports/poc_A.md` in
this PR.
