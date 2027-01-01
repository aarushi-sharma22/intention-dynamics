"""The Jacobian lens direction's checks (D-416, D-417, D-418, `prereg/lm_existence.md`).

    uv run python scripts/lm/existence_jlens.py vectors MODEL  # from a published lens, no pass
    uv run python scripts/lm/existence_jlens.py check MODEL    # planted check, limit, cosine
    uv run python scripts/lm/existence_jlens.py prompts        # the wikitext-103 prompts
    uv run python scripts/lm/existence_jlens.py timing MODEL   # the route on 3 prompts
    uv run python scripts/lm/existence_jlens.py route MODEL    # the route on every prompt
    uv run python scripts/lm/existence_jlens.py route-check    # Gemma's route against its lens
    uv run python scripts/lm/existence_jlens.py adopt MODEL    # the route's vectors, once checked

`vectors` reads the published lens of D-417 item 6 (Gemma's), the model's final norm and output
rows from its cached weights at the pinned revision, and each declared word's scored tokens, and
writes every word's vector at every layer. `check` reads the cached cued states only: the planted
check along each episode's pair's lens direction at the separations below, the bound, the same
curve with the plants along a random unit direction (the limit), each layer's sign of the fitting
episodes' answer difference along the lens, and the cosine with the rehearsal's direction. The
plants use the same draws as D-413's.

`prompts` fetches the route's prompts from wikitext-103's training split and records their hash.
`timing` runs the route on three prompts and prints the time a prompt and the estimate for all of
them. `route` gives every word's vector at every layer from the model's own Jacobians on every
prompt, the lens's estimator without its fit: the word's cotangent at every valid position of the
last block's output, the gradient at each earlier block's output averaged over the valid positions
and the prompts. `route-check` compares Gemma's route with its published lens (D-417 item 2), and
`adopt` takes a model's route vectors as its lens vectors only after that check has passed.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import torch
from huggingface_hub import hf_hub_download
from huggingface_hub.errors import LocalEntryNotFoundError
from safetensors import safe_open
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import existence as run
import existence_read as er

from intention.lm import decode, jlens, models, task
from intention.lm import existence as ex

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "existence"
LENS_DIR = REPO / "data" / "jlens"
#: The published lenses, by model: the file, its SHA-256 and the lens repository's revision.
GEMMA_LENS_SHA256 = (
    "48d3e83cb53805340a0b036399a7673b"  # pragma: allowlist secret
    "bd428e95cfec7201e51629e91512e6df"  # pragma: allowlist secret
)
PUBLISHED = {
    "gemma-2-2b": (
        "gemma-2-2b-it/gemma-2-2b-it_jacobian_lens.pt",
        GEMMA_LENS_SHA256,
        "2ae64b40af4400724bf82ffa342ae2d9b88e46d6",  # pragma: allowlist secret
    ),
    "gemma-2-9b": (
        "gemma-2-9b-it/gemma-2-9b-it_jacobian_lens.pt",
        "dcc03a24e76205098bd89bc8f2f627c2"  # pragma: allowlist secret
        "fe869d516ac31911bb2ab991e5c124a9",  # pragma: allowlist secret
        "2ae64b40af4400724bf82ffa342ae2d9b88e46d6",  # pragma: allowlist secret
    ),
}
#: D-417 item 4 with Claude's grid: phase 0's separations and D-413's together.
SEPARATIONS = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 2.0, 4.0, 8.0, 16.0)
LIMIT_LABEL = "the limit: the lens finds plans only in the verbalisable space"
#: The route's prompts (D-417 items 1 and 6, Claude's selection): the first N_PROMPTS texts of
#: wikitext-103's training split, in order, cut to MAX_CHARS, giving at least TOKENS tokens in
#: both models' tokenizers, each cut to its first TOKENS.
PROMPTS = LENS_DIR / "prompts_wikitext103_train.json"
N_PROMPTS, MAX_CHARS, TOKENS = 337, 2000, 128
ROWS_API = (
    "https://datasets-server.huggingface.co/rows?dataset=Salesforce%2Fwikitext"
    "&config=wikitext-103-raw-v1&split=train"
)
#: The prompts' SHA-256 over their canonical JSON, recorded when `prompts` first ran on
#: 2026-12-14 (rows 3 to 1459 of the training split, 1,600 rows read).
PROMPTS_SHA256 = (
    "5ac9f7ed4cff9ee734b9f66d74d50fdb"  # pragma: allowlist secret
    "fae7df482b0e599c9453c4b9ae524ab6"  # pragma: allowlist secret
)
ROUTE_BAR = 0.9  # D-417 item 2: the median cosine in every third of Gemma's layers


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _words() -> list[str]:
    return sorted({w for p in run.declared()["pairs"] for w in p})


def _head(name: str, tokens: dict[str, tuple[int, ...]]) -> tuple[np.ndarray, dict[str, np.ndarray],
                                                                  str]:  # fmt: skip
    """The final norm's effective weight and each word's scored tokens' rows of the output head,
    read from the cached weights at the pinned revision, and the model type."""
    ref = models.MODELS[name]

    def get(fname: str) -> str:
        return str(hf_hub_download(ref.hf_id, fname, revision=ref.revision, local_files_only=True))

    config = json.loads(Path(get("config.json")).read_text(encoding="utf-8"))
    try:
        index = json.loads(Path(get("model.safetensors.index.json")).read_text(encoding="utf-8"))
        wmap = index["weight_map"]
    except LocalEntryNotFoundError:  # one weights file and no index
        with safe_open(get("model.safetensors"), framework="pt") as fh:
            wmap = dict.fromkeys(fh.keys(), "model.safetensors")
    head = "lm_head.weight" if "lm_head.weight" in wmap else "model.embed_tokens.weight"

    def tensor(key: str, rows: list[int] | None = None) -> np.ndarray:
        with safe_open(get(wmap[key]), framework="pt") as fh:
            if rows is None:
                return np.asarray(fh.get_tensor(key).float().numpy(), dtype=np.float64)
            sl = fh.get_slice(key)
            return np.stack([np.asarray(sl[r : r + 1].float().numpy()[0], dtype=np.float64)
                             for r in rows])  # fmt: skip

    norm = tensor("model.norm.weight")
    kind = str(config["model_type"])
    if kind.startswith("gemma"):
        norm = 1.0 + norm  # Gemma's norm multiplies by one plus its stored weight
    return norm, {w: tensor(head, list(t)) for w, t in tokens.items()}, kind


def vectors(name: str) -> int:
    t0 = time.time()
    fname, sha, lens_rev = PUBLISHED[name]
    path = LENS_DIR / fname
    if _sha256(path) != sha:
        raise SystemExit("the lens file's hash is not the recorded one")
    ref = models.MODELS[name]
    tok = AutoTokenizer.from_pretrained(ref.hf_id, revision=ref.revision, local_files_only=True)
    words = _words()
    tokens = task.frame(tok, words).words
    norm, rows, kind = _head(name, tokens)
    lens = torch.load(path, weights_only=True, map_location="cpu")
    meta = run._meta(run.DATA / name)
    n_layers, width = int(meta["layers"]), int(meta["width"])
    if int(lens["d_model"]) != width or sorted(lens["source_layers"]) != list(range(n_layers - 1)):
        raise SystemExit("the lens does not match the model's layers and width")
    maps = {int(k): v.float().numpy() for k, v in lens["J"].items()}
    vec = jlens.from_lens(maps, jlens.cotangents(norm, rows), n_layers)
    out = run.DATA / name / "jlens_vectors.npz"
    np.savez(
        out, words=np.array(words), vectors=np.stack([vec[w] for w in words]).astype(np.float32)
    )
    rec = {
        "decision": "D-416, D-417 items 1 and 6", "model": name, "source": "published lens",
        "lens_repository": "neuronpedia/jacobian-lens", "lens_revision": lens_rev,
        "lens_file": fname, "lens_sha256": sha, "lens_prompts": int(lens["n_prompts"]),
        "model_revision": ref.revision, "model_type": kind, "layers": n_layers, "width": width,
        "words": len(words), "tokens_per_word": {w: len(t) for w, t in tokens.items()},
        "vector_norm_by_layer_median": np.median(
            np.stack([np.linalg.norm(vec[w], axis=1) for w in words]), axis=0).tolist(),
        "seconds": round(time.time() - t0, 1),
    }  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"jlens_vectors_{name}.json").write_text(json.dumps(rec, indent=1) + "\n", "utf-8")
    print(name, "vectors", len(words), "words", n_layers, "layers", rec["seconds"], "s", flush=True)
    return 0


def _curve(proj: np.ndarray, lab: dict[str, np.ndarray], key: int, sep: float, *,
           along: dict[str, np.ndarray], raw: np.ndarray | None,
           dirs: dict[str, np.ndarray]) -> list[dict[str, Any]]:  # fmt: skip
    """One separation's row: in each third, PLANTS plants with random answers, each adding half
    the separation times the answer along the episode's pair's lens direction (``raw`` None, at
    the pair's spread ``along``), or along one random unit direction at its own spread (``raw``
    the states), read through the lens projection. The draws are D-413's."""
    f = lab["fit"]
    pairs = lab["pairs"]
    parts = ex.thirds(proj.shape[1])
    width = next(iter(dirs.values())).shape[1]
    names = sorted(set(pairs))
    out = []
    for t, part in enumerate(parts):
        found, gain = 0, 0.0
        for j in range(er.PLANTS):
            r = er._rng(key, 6, t, j, round(sep * 1000))
            yf = np.where(r.random(int(f.sum())) < 0.5, 1.0, -1.0)
            ym = np.where(r.random(int((~f).sum())) < 0.5, 1.0, -1.0)
            rnd = r.standard_normal(width)  # drawn in every case, so the stream is D-413's
            y = np.empty(len(pairs))
            y[f], y[~f] = yf, ym
            p = proj.copy()
            for la in part:
                if raw is None:
                    size = np.array([along[q][la] for q in pairs])
                    p[:, la] += 0.5 * sep * y * size
                else:
                    u = rnd / np.linalg.norm(rnd)
                    xu = np.asarray(raw[:, la], dtype=np.float64) @ u
                    over = {q: float(u @ dirs[q][la]) for q in names}
                    p[:, la] += 0.5 * sep * y * float(xu.std()) * np.array([over[q] for q in pairs])
            got = ex.predict(jlens.rank1_grams(p, f), yf, ym, lab["cells"][f], lab["cells"][~f],
                             lab["strata"][f], lab["strata"][~f], r, er.DRAWS)  # fmt: skip
            found += int(got["predicts"][t])
            gain += float(got["observed"][t]) / er.PLANTS
        lo, hi = decode.clopper_pearson(found, er.PLANTS)
        out.append({"third": t, "dprime": sep, "found": found, "plants": er.PLANTS,
                    "rate": found / er.PLANTS, "interval": [lo, hi], "gain": gain})  # fmt: skip
    return out


def check(name: str) -> int:
    t0 = time.time()
    d = run.DATA / name
    lab = run.labels(run._meta(d), "cued")
    raw = np.load(d / "cued_states.npy", mmap_mode="r")
    got = np.load(d / "jlens_vectors.npz")
    vec = {str(w): v.astype(np.float64) for w, v in zip(got["words"], got["vectors"], strict=True)}
    pairs = [str(p) for p in lab["pairs"]]
    lab = lab | {"pairs": np.array(pairs)}
    dirs = jlens.pair_directions(vec, pairs)
    proj = jlens.projections(raw, pairs, dirs)
    states = np.asarray(raw, dtype=np.float64)
    along = jlens.spreads(states, dirs)
    f = lab["fit"]
    w = ex.weights(lab["y"][f], lab["cells"][f])
    diff = (w @ proj[f]).tolist()  # each layer's mean answer difference along the lens, signed
    key = run.FORMS.index("cued")
    lens_curve, limit = [], []
    for sep in SEPARATIONS:
        lens_curve.append(_curve(proj, lab, key, sep, along=along, raw=None, dirs=dirs))
        limit.append(_curve(proj, lab, key, sep, along=along, raw=states, dirs=dirs))
        found = [c["found"] for c in lens_curve[-1]], [c["found"] for c in limit[-1]]
        print(
            name, sep, "lens", found[0], "limit", found[1], round(time.time() - t0), "s", flush=True
        )
    axes = run.unit_axes(states, lab)
    cos = jlens.cosines(axes, dirs)
    by_layer = np.stack([cos[p] for p in sorted(cos)])  # pairs x layers
    parts = ex.thirds(proj.shape[1])
    rec: dict[str, Any] = {
        "decision": "D-417 item 4, D-418 items 4 and 6", "model": name, "form": "cued",
        "states": "raw", "bar": er.CHECK_BAR, "plants": er.PLANTS, "draws": er.DRAWS,
        "separations": list(SEPARATIONS),
        "lens": {"plants_along": "each episode's pair's unit lens direction",
                 "curve": lens_curve, **er._curve_bound(lens_curve)},
        "limit": {"label": LIMIT_LABEL, "plants_along": "one random unit direction",
                  "curve": limit, **er._curve_bound(limit)},
        "fitting_difference_along_lens_by_layer": diff,
        "lens_points_the_answers_way_by_layer": [v > 0 for v in diff],
        "cosine_with_rehearsal_direction": {
            "by_layer_median": np.median(by_layer, axis=0).tolist(),
            "by_layer_range": [by_layer.min(0).tolist(), by_layer.max(0).tolist()],
            "by_third_median": [float(np.median(by_layer[:, part])) for part in parts],
            "by_pair": {p: cos[p].tolist() for p in sorted(cos)},
        },
        "seconds": round(time.time() - t0, 1),
    }  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    text = json.dumps(rec, indent=1, default=float) + "\n"
    (OUT / f"jlens_check_{name}.json").write_text(text, encoding="utf-8")
    print(name, "lens bound", rec["lens"]["bound"], "limit bound", rec["limit"]["bound"],
          "cosine by third", [round(x, 3) for x in rec["cosine_with_rehearsal_direction"]
                              ["by_third_median"]], flush=True)  # fmt: skip
    return 0


def _canon(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _tokenizer(name: str) -> Any:
    ref = models.MODELS[name]
    return AutoTokenizer.from_pretrained(ref.hf_id, revision=ref.revision, local_files_only=True)


def prompts() -> int:
    toks = [_tokenizer(n) for n in run.MODELS]
    kept: list[dict[str, Any]] = []
    offset = 0
    while len(kept) < N_PROMPTS:
        with urllib.request.urlopen(f"{ROWS_API}&offset={offset}&length=100", timeout=60) as r:
            rows = json.loads(r.read())["rows"]
        if not rows:
            raise SystemExit("the split ran out before enough prompts were found")
        for row in rows:
            text = str(row["row"]["text"])[:MAX_CHARS]
            if all(len(t(text)["input_ids"]) >= TOKENS for t in toks):
                kept.append({"row": int(row["row_idx"]), "text": text})
                if len(kept) == N_PROMPTS:
                    break
        offset += 100
    PROMPTS.write_text(_canon(kept), encoding="utf-8")
    sha = hashlib.sha256(_canon(kept).encode()).hexdigest()
    rec = {"decision": "D-417 items 1 and 6", "dataset": "Salesforce/wikitext",
           "config": "wikitext-103-raw-v1", "split": "train", "prompts": len(kept),
           "max_chars": MAX_CHARS, "tokens": TOKENS, "rows_read": offset + 100,
           "last_row": kept[-1]["row"], "matches_declared_hash": sha == PROMPTS_SHA256}  # fmt: skip
    (OUT / "jlens_prompts.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(len(kept), "prompts, last row", kept[-1]["row"], flush=True)
    return 0


def _prompts() -> list[dict[str, Any]]:
    kept: list[dict[str, Any]] = json.loads(PROMPTS.read_text(encoding="utf-8"))
    if hashlib.sha256(_canon(kept).encode()).hexdigest() != PROMPTS_SHA256:
        raise SystemExit("the prompts are not the declared ones")
    return kept


def _route(name: str, n: int, batch: int) -> tuple[np.ndarray, list[str], float]:
    """The route's vectors (layers x words x width) on the first ``n`` prompts, the words, and
    the seconds a prompt."""
    ref = models.MODELS[name]
    tok = _tokenizer(name)
    words = _words()
    norm, rows, _ = _head(name, task.frame(tok, words).words)
    cot64 = jlens.cotangents(norm, rows)
    lm = AutoModelForCausalLM.from_pretrained(
        ref.hf_id, revision=ref.revision, dtype=torch.bfloat16, attn_implementation="eager",
        local_files_only=True,
    )  # fmt: skip
    lm.eval()  # type: ignore[no-untyped-call]
    for p in lm.parameters():
        p.requires_grad_(False)
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    lm.to(dev)  # type: ignore[arg-type]
    cot = torch.tensor(np.stack([cot64[w] for w in words]), dtype=torch.bfloat16, device=dev)
    texts = _prompts()[:n]
    acc = torch.zeros(len(lm.model.layers) - 1, len(words), cot.shape[1], dtype=torch.float32)
    t0 = time.time()
    for i, item in enumerate(texts):
        ids = tok(item["text"], return_tensors="pt")["input_ids"][:, :TOKENS].to(dev)
        acc += jlens.route_prompt(lm.model, list(lm.model.layers), ids, cot, batch=batch)
        if i % 20 == 0:
            print(name, "prompt", i + 1, round(time.time() - t0), "s", flush=True)
    per = (time.time() - t0) / len(texts)
    below = (acc / len(texts)).numpy().astype(np.float64)
    last = np.stack([cot64[w] for w in words])[None]
    return np.concatenate([below, last]), words, per


def timing(name: str, batch: int) -> int:
    vec, _, per = _route(name, 3, batch)
    print(name, "batch", batch, round(per, 2), "s a prompt,", round(per * N_PROMPTS / 60, 1),
          "min for", N_PROMPTS, "prompts,", vec.shape, flush=True)  # fmt: skip
    return 0


def route(name: str, batch: int) -> int:
    t0 = time.time()
    vec, words, per = _route(name, N_PROMPTS, batch)
    out = run.DATA / name / "jlens_route_vectors.npz"
    np.savez(out, words=np.array(words), vectors=np.transpose(vec, (1, 0, 2)).astype(np.float32))
    rec = {"decision": "D-417 items 1, 2 and 6", "model": name, "source": "route",
           "prompts": N_PROMPTS, "prompts_match_declared_hash": True, "batch": batch,
           "seconds_a_prompt": round(per, 2), "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (OUT / f"jlens_route_{name}.json").write_text(json.dumps(rec, indent=1) + "\n", "utf-8")
    print(name, "route done", rec["seconds"], "s", flush=True)
    return 0


def _load_vectors(path: Path) -> dict[str, np.ndarray]:
    got = np.load(path)
    return {str(w): v.astype(np.float64) for w, v in zip(got["words"], got["vectors"], strict=True)}


def route_check() -> int:
    name = "gemma-2-2b"
    pub = _load_vectors(run.DATA / name / "jlens_vectors.npz")
    rt = _load_vectors(run.DATA / name / "jlens_route_vectors.npz")
    words = sorted(pub)
    cos = np.stack([np.einsum("lw,lw->l", pub[w], rt[w]) / (
        np.linalg.norm(pub[w], axis=1) * np.linalg.norm(rt[w], axis=1)).clip(1e-12)
        for w in words])  # words x layers  # fmt: skip
    parts = ex.thirds(cos.shape[1])
    medians = [float(np.median(cos[:, part])) for part in parts]
    rec = {"decision": "D-417 item 2", "model": name, "bar": ROUTE_BAR,
           "median_by_third": medians, "passes": all(m >= ROUTE_BAR for m in medians),
           "median_by_layer": np.median(cos, axis=0).tolist(),
           "lowest_by_layer": cos.min(axis=0).tolist()}  # fmt: skip
    (OUT / "jlens_route_check.json").write_text(json.dumps(rec, indent=1) + "\n", "utf-8")
    print("route check", [round(m, 4) for m in medians], "passes", rec["passes"], flush=True)
    return 0


def adopt(name: str) -> int:
    chk = json.loads((OUT / "jlens_route_check.json").read_text(encoding="utf-8"))
    if not chk["passes"]:
        raise SystemExit("the route's check on Gemma did not pass, so its vectors are not used")
    src = run.DATA / name / "jlens_route_vectors.npz"
    got = np.load(src)
    np.savez(run.DATA / name / "jlens_vectors.npz", words=got["words"], vectors=got["vectors"])
    print(name, "adopted the route's vectors", flush=True)
    return 0


def main(argv: list[str]) -> int:
    cmd, arg = argv[1] if len(argv) > 1 else "", argv[2] if len(argv) > 2 else ""
    batch = int(argv[3]) if len(argv) > 3 else 8
    by_model = {"vectors": (vectors, PUBLISHED), "check": (check, run.MODELS),
                "adopt": (adopt, run.MODELS)}  # fmt: skip
    timed = {"timing": timing, "route": route}
    plain = {"prompts": prompts, "route-check": route_check}
    if cmd in by_model and len(argv) == 3 and arg in by_model[cmd][1]:
        return by_model[cmd][0](arg)
    if cmd in timed and len(argv) in {3, 4} and arg in run.MODELS:
        return timed[cmd](arg, batch)
    if cmd in plain and len(argv) == 2:
        return plain[cmd]()
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
