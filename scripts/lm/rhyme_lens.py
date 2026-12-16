"""Lens vectors of the rhyme cue words, for a model with no published lens (D-417, D-444 item 8).

    uv run python scripts/lm/rhyme_lens.py timing MODEL [BATCH]  # the route on 3 prompts
    uv run python scripts/lm/rhyme_lens.py route MODEL [BATCH]   # the route on all 337 prompts
    uv run python scripts/lm/rhyme_lens.py check                 # Gemma's route against its lens

The route is the lens's own estimator for a list of words (`intention.lm.jlens.route_prompt`), on
the wikitext prompts of D-417. `check` is the rule of D-417 item 2, read on the cue words: Gemma's
route against its published lens, a median cosine of at least 0.9 in every third of the layers. A
model's route vectors are used only once that check has passed.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoModelForCausalLM

sys.path.insert(0, str(Path(__file__).resolve().parent))
import existence_jlens as lens

from intention.lm import existence as ex
from intention.lm import jlens, models, rhyme

REPO = Path(__file__).resolve().parents[2]
OUT, DATA = REPO / "reports" / "lm" / "rhyme", REPO / "data" / "lm_rhyme"
CHECKED = "gemma-2-2b"


def cue_words() -> list[str]:
    """The read half's 80 cue words, in the order the states are stored in."""
    return list(dict.fromkeys(x.word for x in rhyme.read_lines()))


def cotangents(name: str) -> dict[str, np.ndarray]:
    """Each cue word's cotangent, for the one token it has at a line's end."""
    tok = lens._tokenizer(name)
    tokens: dict[str, tuple[int, ...]] = {}
    for w in cue_words():
        ids = tok(" " + w, add_special_tokens=False)["input_ids"]
        if len(ids) != 1:
            raise SystemExit("a cue word is not one token")
        tokens[w] = (int(ids[0]),)
    norm, rows, _ = lens._head(name, tokens)
    return jlens.cotangents(norm, rows)


def _route(name: str, n: int, batch: int) -> tuple[np.ndarray, float, list[int]]:
    """The vectors (layers x words x width), the seconds a prompt and the prompts' lengths."""
    ref, tok = models.MODELS[name], lens._tokenizer(name)
    cot64 = np.stack(list(cotangents(name).values()))
    lm = AutoModelForCausalLM.from_pretrained(
        ref.hf_id, revision=ref.revision, dtype=torch.bfloat16, attn_implementation="eager",
        local_files_only=True,
    )  # fmt: skip
    lm.eval()  # type: ignore[no-untyped-call]
    for p in lm.parameters():
        p.requires_grad_(False)
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    lm.to(dev)  # type: ignore[arg-type]
    cot = torch.tensor(cot64, dtype=torch.bfloat16, device=dev)
    blocks = list(lm.model.layers)
    total = torch.zeros(len(blocks) - 1, *cot64.shape, dtype=torch.float32)
    lengths, t0 = [], time.time()
    for i, item in enumerate(lens._prompts()[:n]):
        ids = tok(item["text"], return_tensors="pt")["input_ids"][:, : lens.TOKENS].to(dev)
        lengths.append(int(ids.shape[1]))
        total += jlens.route_prompt(lm.model, blocks, ids, cot, batch=batch)
        if i % 20 == 0:
            print(name, "prompt", i + 1, round(time.time() - t0), "s", flush=True)
    per = (time.time() - t0) / len(lengths)
    below = (total / len(lengths)).numpy().astype(np.float64)
    return np.concatenate([below, cot64[None]]), per, lengths


def timing(name: str, batch: int) -> int:
    vec, per, lengths = _route(name, 3, batch)
    print(name, "batch", batch, round(per, 2), "s a prompt,", round(per * lens.N_PROMPTS / 60, 1),
          "min in all,", vec.shape, "lengths", lengths, "finite", bool(np.isfinite(vec).all()),
          flush=True)  # fmt: skip
    return 0


def route(name: str, batch: int) -> int:
    t0 = time.time()
    vec, per, lengths = _route(name, lens.N_PROMPTS, batch)
    if not np.isfinite(vec).all():
        raise SystemExit("the route gave a value that is not finite")
    DATA.mkdir(parents=True, exist_ok=True)
    np.savez(DATA / f"route_{name}.npz", words=np.array(cue_words()),
             vectors=vec.astype(np.float32))  # fmt: skip
    _write(f"route_{name}", {
        "decision": "D-417 items 1, 2 and 6, D-444 item 8", "model": name, "words": vec.shape[1],
        "prompts": len(lengths), "shortest_prompt": min(lengths), "batch": batch,
        "seconds_a_prompt": round(per, 2), "seconds": round(time.time() - t0, 1),
    })  # fmt: skip
    print(name, "route done", round(time.time() - t0, 1), "s", flush=True)
    return 0


def check() -> int:
    """The cosine of each cue word's route vector with its published-lens vector, by layer."""
    fname, sha, _ = lens.PUBLISHED[CHECKED]
    if lens._sha256(lens.LENS_DIR / fname) != sha:
        raise SystemExit("the lens file's hash is not the recorded one")
    got = torch.load(lens.LENS_DIR / fname, weights_only=True, map_location="cpu")
    maps = {int(k): v.float().numpy() for k, v in got["J"].items()}
    with np.load(DATA / f"route_{CHECKED}.npz") as f:
        mine, words = f["vectors"].astype(np.float64), [str(w) for w in f["words"]]
    vec = jlens.from_lens(maps, cotangents(CHECKED), mine.shape[0])
    theirs = np.stack([vec[w] for w in words], axis=1)
    cos = np.einsum("lwd,lwd->lw", mine, theirs) / (
        np.linalg.norm(mine, axis=2) * np.linalg.norm(theirs, axis=2)
    )
    medians = [float(np.median(cos[part])) for part in ex.thirds(len(cos))]
    rec: dict[str, Any] = {
        "decision": "D-417 item 2", "model": CHECKED, "words": len(words), "bar": lens.ROUTE_BAR,
        "median_by_third": medians, "passes": all(m >= lens.ROUTE_BAR for m in medians),
        "median_by_layer": np.median(cos, axis=1).tolist(), "lowest_by_layer": cos.min(1).tolist(),
    }  # fmt: skip
    _write("route_check", rec)
    print("route check", [round(m, 4) for m in medians], "passes", rec["passes"], flush=True)
    return 0


def _write(what: str, rec: dict[str, Any]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{what}.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    if sys.argv[1] == "check":
        sys.exit(check())
    sys.exit({"timing": timing, "route": route}[sys.argv[1]](sys.argv[2], size))
