# Spikes

Time-boxed, throwaway experiments that inform a decision record. Code here is **not** part of
the `intention` package, is not type-checked, and must not be imported by it. Each spike keeps
its raw results (JSON) so the ADR's tables can be regenerated.

| Spike | Question | Decision |
|---|---|---|
| [`adr0007/`](adr0007/) | Which intervention backend (raw HF hooks, nnsight, TransformerLens) supports block, push, cache surgery and prefix branching correctly on CPU, MPS and CUDA? | [ADR-0007](../docs/adr/0007-intervention-backend.md) |

## ADR-0007 spike

```bash
# Mac (CPU or MPS); nnsight and TransformerLens are layered on without touching uv.lock
uv run python spikes/adr0007/run_spike.py --backend hf --model tiny-llama --device cpu
uv run --with nnsight python spikes/adr0007/run_spike.py --backend nnsight --model olmo2-1b --device mps --dtype bfloat16
uv run --with transformer-lens python spikes/adr0007/run_spike.py --backend tl --model olmo2-1b --device mps --dtype bfloat16
uv run python spikes/adr0007/run_spike.py --backend sdpa-probe --model olmo2-1b --device mps --dtype bfloat16
# CUDA: regenerate the self-contained Colab notebook from a commit, then run it on an A100
uv run python spikes/adr0007/build_colab_notebook.py --commit <sha>   # -> notebooks/colab/spike_adr0007_cuda.ipynb
uv run python spikes/adr0007/summarize.py > spikes/adr0007/RESULTS.md
```

Pass/fail tolerances were fixed in `common.py` **before** any run and are not changed after the
fact; checks that exceed them are reported as failures with their measured size.
