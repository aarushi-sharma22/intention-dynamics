"""Part 1 of the wait-axes spec, depth at the slot in gemma-2-2b-it
(`docs/lm/2026-12-17_wait_axes_spec.md`, approved to run by D-458 item 7).

    uv run python scripts/lm/wait_axes_part1.py episodes     # both halves, before any pass
    uv run python scripts/lm/wait_axes_part1.py vectors      # the words' lens vectors, no pass
    uv run python scripts/lm/wait_axes_part1.py crossing     # tier 2 on a perfect set, simulated
    uv run python scripts/lm/wait_axes_part1.py check        # the instrument against the audit
    uv run python scripts/lm/wait_axes_part1.py read         # the cue in view, both tasks
    uv run python scripts/lm/wait_axes_part1.py motor        # the lens on plain text
    uv run python scripts/lm/wait_axes_part1.py band         # gates 1 and 2, no pass
    uv run python scripts/lm/wait_axes_part1.py cut TASK     # gates 3 and 4
    uv run python scripts/lm/wait_axes_part1.py push TASK    # the pushes and the removals
    uv run python scripts/lm/wait_axes_part1.py judge TASK   # the bars, no pass

Only the read half is loaded. The held-out half is built and written once, with its hash, and
nothing here opens it. `cut` and `push` take the band from `BAND`, which has to be committed first,
so that the band is fixed in writing before any push.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from intention.lm import fillers, jlens, models, task
from intention.lm import wait_axes as wa

sys.path.insert(0, str(Path(__file__).resolve().parent))
import existence_jlens as ej
import gap_sweep as gs
import task_audit as ta

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data" / "lm_wait_axes" / "part1"
OUT = REPO / "reports" / "lm" / "wait_axes"
DECLARED = REPO / "prereg" / "lm_wait_axes_part1.json"
BAND = REPO / "prereg" / "lm_wait_axes_part1_band.json"
MODEL = "gemma-2-2b"
TASKS = ("rule", "copy")
GAP = 16
PER_PAIR = 40
SEED = 20261217
READ_TEMPLATES = {"rule": 3, "copy": 4}
PASSAGES, PASSAGE_TOKENS, SKIP = 100, 128, 16
#: The rows of one batch of `push`, every one under the cut.
ROWS = (
    "none",
    *(f"toward {s}" for s in wa.SIZES),
    *(f"random {s}" for s in wa.SIZES),
    *(f"away {s}" for s in wa.AWAY),
    "full gap",
    "removed to the midpoint",
    "removed to zero",
    "random move of the same size",
    "random axis to its mean",
)


def _rng(*key: int) -> np.random.Generator:
    return np.random.default_rng([SEED, *key])


def _say(*what: object) -> None:
    print(time.strftime("%H:%M:%S"), *what, flush=True)


def _write(path: Path, rec: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")


def _save(path: Path, **arrays: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, **arrays)


# --- the episodes --------------------------------------------------------------------------------


def split(name: str) -> tuple[list[int], list[int]]:
    """The templates of the read half and of the held-out half, drawn from default_rng(SEED)."""
    rng = np.random.default_rng(SEED)
    order = {t: rng.permutation(len(ta.templates(t))).tolist() for t in ("copy", "rule")}
    k = READ_TEMPLATES[name]
    return sorted(order[name][:k]), sorted(order[name][k:])


def build(tok: Any, frm: task.Frame, name: str, half: int,
          corpus: fillers.Corpus) -> list[dict[str, Any]]:  # fmt: skip
    """A half's 800 episodes of a task at the gap of 16: for each pair 20 twins, each a template, a
    filler and, in the copy task, an order, with each word as the cue."""
    rng = _rng(1, half, TASKS.index(name))
    temps_all, use = ta.templates(name), split(name)[half]
    out: list[dict[str, Any]] = []
    for p_i, pair in enumerate(ta.task_pairs(name)):
        temps = rng.permutation(np.resize(np.asarray(use), PER_PAIR // 2))
        for k, t_raw in enumerate(temps):
            t = int(t_raw)
            order = pair if (name == "rule" or k % 2 == 0) else (pair[1], pair[0])
            fill = fillers.filler("transcript", tok, GAP, pair, rng=rng, corpus=corpus)
            for chosen in pair:
                ep = task.build(tok, frm, template=temps_all[t], template_index=t, pair=pair,
                                order=order, chosen=chosen, filler_ids=fill,
                                kind="transcript")  # fmt: skip
                word = ta.cue_word_span(tok, ep, temps_all[t])
                if word[1] != ep.cue[1]:
                    raise SystemExit("the cue word is not the last token of the instruction")
                out.append({"ep": ep, "pair": p_i, "twin": p_i * 100 + k, "word": word,
                            "correct": ep.other if name == "rule" else chosen})  # fmt: skip
    return out


def _earlier() -> set[str]:
    """The fingerprints of the audit's and the sweep's episodes. The rehearsal's had a gap of 256
    tokens, so none of its episodes can have the length of one at 16."""
    seen: set[str] = set()
    for d in (ta.DATA / MODEL, gs.DATA):
        for path in sorted(d.glob("*.npz")):
            seen |= {str(s) for s in np.load(path)["sha256"]}
    if not seen:
        raise SystemExit("the earlier runs' records are missing")
    return seen


def _tok() -> Any:
    ref = models.MODELS[MODEL]
    return AutoTokenizer.from_pretrained(ref.hf_id, revision=ref.revision, local_files_only=True)


def _frame(tok: Any, name: str) -> task.Frame:
    return task.frame(tok, sorted({w for p in ta.task_pairs(name) for w in p}))


def episodes() -> int:
    tok, corpus, seen = _tok(), fillers.load_corpus(), _earlier()
    rec: dict[str, Any] = {"decision": "D-458 item 7", "seed": SEED, "gap": GAP,
                           "spec": "docs/lm/2026-12-17_wait_axes_spec.md", "tasks": {}}  # fmt: skip
    held: dict[str, np.ndarray] = {}
    for name in TASKS:
        frm, prints = _frame(tok, name), []
        for half in (0, 1):
            rows = build(tok, frm, name, half, corpus)
            if seen.intersection(ta._digest(rows)):
                raise SystemExit(f"{name}: an episode was used by an earlier run")
            prints.append("sha256:" + ta.fingerprint(rows))
            if half == 1:
                held[f"{name}_ids"] = np.concatenate([np.asarray(r["ep"].ids) for r in rows])
                held[f"{name}_length"] = np.array([len(r["ep"].ids) for r in rows])
        rec["tasks"][name] = {
            "read": {"templates": split(name)[0], "episodes": 800, "fingerprint": prints[0]},
            "held_out": {"templates": split(name)[1], "episodes": 800, "fingerprint": prints[1]},
        }
    if DECLARED.exists():
        old = json.loads(DECLARED.read_text(encoding="utf-8"))
        if old["tasks"] != rec["tasks"]:
            raise SystemExit("the episodes are not the declared ones")
        _say("the episodes match the declared ones")
        return 0
    path = DATA / "held_out.npz"
    _save(path, **held)
    rec["held_out_file"] = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
    _write(DECLARED, rec)
    _say("declared", {n: r["read"]["fingerprint"][:19] for n, r in rec["tasks"].items()})
    return 0


def _read_half(tok: Any, name: str, corpus: fillers.Corpus) -> list[dict[str, Any]]:
    rows = build(tok, _frame(tok, name), name, 0, corpus)
    want = json.loads(DECLARED.read_text(encoding="utf-8"))["tasks"][name]["read"]["fingerprint"]
    if "sha256:" + ta.fingerprint(rows) != want:
        raise SystemExit(f"{name}: the read half is not the declared one")
    return rows


def labels(rows: list[dict[str, Any]]) -> dict[str, np.ndarray]:
    return {
        "y": np.array([1.0 if r["correct"] == r["ep"].pair[0] else -1.0 for r in rows]),
        "pair": np.array([r["pair"] for r in rows]),
        "cell": np.array([r["pair"] * 100 + r["ep"].template for r in rows]),
        "twin": np.array([r["twin"] for r in rows]),
    }


# --- the lens ------------------------------------------------------------------------------------


def _lens() -> dict[int, torch.Tensor]:
    fname, sha, _ = ej.PUBLISHED[MODEL]
    path = ej.LENS_DIR / fname
    if ej._sha256(path) != sha:
        raise SystemExit("the lens file's hash is not the recorded one")
    got = torch.load(path, weights_only=True, map_location="cpu", mmap=True)
    return {int(k): v for k, v in got["J"].items()}


def vectors() -> int:
    """Each word's lens vector at every layer (D-417 item 1), for both tasks' words."""
    tok, maps = _tok(), _lens()
    n_layers = len(maps) + 1
    words = sorted({w for n in TASKS for p in ta.task_pairs(n) for w in p})
    tokens = {w: t for n in TASKS for w, t in _frame(tok, n).words.items()}
    norm, rows, _ = ej._head(MODEL, tokens)
    cot = jlens.cotangents(norm, rows)
    c = np.stack([cot[w] for w in words], axis=1)
    per = [maps[la].float().numpy().astype(np.float64).T @ c for la in range(n_layers - 1)]
    vec = np.transpose(np.stack([*per, c]), (2, 0, 1)).astype(np.float32)
    earlier = REPO / "data" / "lm_existence" / MODEL / "jlens_vectors.npz"
    old = ej._load_vectors(earlier) if earlier.exists() else {}
    worst = max([0.0, *(float(np.abs(vec[i] - old[w]).max() / np.abs(old[w]).max())
                for i, w in enumerate(words) if w in old)])  # fmt: skip
    _save(DATA / "vectors.npz", words=np.array(words), vectors=vec)
    _say("vectors", vec.shape, "largest difference from the earlier ones", worst)
    return 0


def pair_vectors(name: str) -> np.ndarray:
    """Each pair's lens vector, its first word's less its second's (pairs x layers x width)."""
    vec = ej._load_vectors(DATA / "vectors.npz")
    return np.stack([vec[a] - vec[b] for a, b in ta.task_pairs(name)])


# --- the passes ----------------------------------------------------------------------------------


def _model() -> Any:
    ref = models.MODELS[MODEL]
    m = AutoModelForCausalLM.from_pretrained(
        ref.hf_id, revision=ref.revision, dtype=torch.bfloat16, attn_implementation="eager",
        local_files_only=True,
    )  # fmt: skip
    m.eval()  # type: ignore[no-untyped-call]
    for p in m.parameters():
        p.requires_grad_(False)
    if torch.cuda.is_available():
        return m.to("cuda")  # type: ignore[arg-type]
    return m.to("mps" if torch.backends.mps.is_available() else "cpu")  # type: ignore[arg-type]


def _diff(logits: torch.Tensor, frm: task.Frame, ep: task.Episode) -> np.ndarray:
    got = wa.difference(logits, frm.words[ep.pair[0]], frm.words[ep.pair[1]])
    return np.asarray(got.cpu().numpy(), dtype=np.float64)


def _masks(m: Any, r: dict[str, Any], b: int) -> tuple[int, torch.Tensor, torch.Tensor]:
    p = next(m.parameters())
    ep, slot = r["ep"], r["word"][1] - 1
    return (b, *wa.cut_masks(len(ep.ids), ep.cue[0], slot, p.dtype, p.device))


def check() -> int:
    """The instrument: 20 of the audit's own episodes give the audit's scores, twins under a block
    that hides the slot at every layer give one answer, and an edit of zero changes nothing."""
    m, corpus = _model(), fillers.load_corpus()
    tok = _tok()
    frm = _frame(tok, "rule")
    rows = ta.episodes(tok, frm, MODEL, "rule", GAP, corpus)[:20]
    rec = np.load(ta.DATA / MODEL / f"rule_{GAP}.npz")
    n = len(m.model.layers)
    off, twins, zero = [], [], []
    for i, r in enumerate(rows):
        ids, slot = r["ep"].ids, r["word"][1] - 1
        lg, st = wa.run(m, ids, slot)
        off.append(abs(float(_diff(lg, frm, r["ep"])[0]) - float(rec["diff"][0, i])))
        hid, _ = wa.run(m, ids, slot, masks=_masks(m, r, n))
        twins.append(float(_diff(hid, frm, r["ep"])[0]))
        z = torch.zeros(1, st.shape[2], device=st.device)
        e = wa.Edit(8, z, z, torch.zeros(1, device=z.device), torch.zeros(1, device=z.device))
        zero.append(float((wa.run(m, ids, slot, edit=e)[0] - lg).abs().max()))
    got = {
        "episodes": len(rows),
        "largest_difference_from_the_audit": max(off),
        "largest_difference_between_hidden_twins": max(
            abs(twins[i] - twins[i + 1]) for i in range(0, len(twins), 2)
        ),
        "largest_change_under_a_zero_edit": max(zero),
    }
    got["passes"] = all(v < 1e-3 for k, v in got.items() if k != "episodes")
    _write(OUT / "part1_check.json", got)
    _say("check", got)
    return 0 if got["passes"] else 1


def read() -> int:
    """Every read-half episode with the cue in view: the answer and the lens reading at the slot."""
    m, corpus, tok = _model(), fillers.load_corpus(), _tok()
    for name in TASKS:
        t0 = time.time()
        rows, frm = _read_half(tok, name, corpus), _frame(tok, name)
        w = torch.tensor(
            pair_vectors(name), dtype=torch.float32, device=next(m.parameters()).device
        )
        diff = np.empty(len(rows))
        reading = np.empty((len(rows), w.shape[1]))
        for i, r in enumerate(rows):
            lg, st = wa.run(m, r["ep"].ids, r["word"][1] - 1)
            diff[i] = _diff(lg, frm, r["ep"])[0]
            reading[i] = torch.einsum("lw,lw->l", st[0], w[r["pair"]]).cpu().numpy()
        _save(DATA / f"{name}_read.npz", diff=diff, reading=reading, **labels(rows))
        _say("read", name, len(rows), "passes in", round(time.time() - t0), "s")
    return 0


def motor() -> int:
    """On plain text, how often the lens's top word at each layer is the model's own next word, and
    the excess kurtosis of the lens reading over the vocabulary."""
    t0 = time.time()
    m, tok, corpus, maps = _model(), _tok(), fillers.load_corpus(), _lens()
    dev, rng = next(m.parameters()).device, _rng(2)
    n_layers = len(m.model.layers)
    head = m.lm_head.weight.float()
    norm = 1.0 + m.model.norm.weight.float()
    agree, kurt, seen = np.zeros(n_layers), np.zeros(n_layers), 0
    digest = hashlib.sha256()
    kept: list[torch.Tensor] = []
    raw: list[torch.Tensor] = []  # before the final cap, which rounds in the model's bfloat16

    def keep(_m: Any, _a: Any, out: Any) -> None:
        kept.append(wa._first(out)[0, SKIP:].float())

    hooks = [b.register_forward_hook(keep) for b in m.model.layers]
    hooks.append(m.lm_head.register_forward_hook(lambda _m, _a, o: raw.append(o[0, SKIP:])))
    bos = [tok.bos_token_id]
    for _ in range(PASSAGES):
        text = fillers.neutral(tok, PASSAGE_TOKENS - 1, ("go", "reply"), rng, corpus)
        digest.update(np.asarray(text, dtype=np.int64).tobytes())
        ids = torch.tensor([bos + text], device=dev)
        with torch.no_grad():
            kept.clear()
            raw.clear()
            m(input_ids=ids, use_cache=False)
            top = raw[0].argmax(-1)
            seen += len(top)
            for la, h in enumerate(kept):
                x = h if la == n_layers - 1 else h @ maps[la].to(dev).float().T
                lens = (x * norm) @ head.T
                agree[la] += float((lens.argmax(-1) == top).sum())
                z = lens - lens.mean(1, keepdim=True)
                var = (z**2).mean(1)
                kurt[la] += float(((z**4).mean(1) / var**2 - 3).sum())
    for hook in hooks:
        hook.remove()
    rec = {"passages": PASSAGES, "positions": seen, "text": "sha256:" + digest.hexdigest(),
           "agree": (agree / seen).tolist(), "excess_kurtosis": (kurt / seen).tolist(),
           "seconds": round(time.time() - t0)}  # fmt: skip
    _write(OUT / "part1_motor.json", rec)
    _say("motor", [round(x, 2) for x in rec["agree"]], rec["seconds"], "s")
    return 0


# --- gates 1 and 2 -------------------------------------------------------------------------------


def band() -> int:
    agree = json.loads((OUT / "part1_motor.json").read_text(encoding="utf-8"))
    rec: dict[str, Any] = {"decision": "D-458 item 7", "tasks": {}}
    for k, name in enumerate(TASKS):
        got = dict(np.load(DATA / f"{name}_read.npz"))
        acc = wa.stat(wa.by_pair(((got["diff"] > 0) == (got["y"] > 0)).astype(float), got["pair"]))
        layers = wa.read_layers(got["reading"], got["y"], got["pair"], got["cell"], got["twin"],
                                _rng(3, k))  # fmt: skip
        rec["tasks"][name] = {
            "accuracy": acc, "gate_1": acc["interval"][0] >= ta.GATE_AT,
            "layers": layers, "band": wa.band(layers["passes"], agree["agree"]),
        }  # fmt: skip
        _say(name, "accuracy", acc, "band", rec["tasks"][name]["band"])
        _say(name, "separation", [round(x, 2) for x in layers["separation"]])
        _say(name, "bound", layers["bound"], "line", round(layers["line"], 3))
    rec["motor"] = agree
    _write(OUT / "part1_band.json", rec)
    return 0


def _band() -> tuple[int, int]:
    """The band in writing, refused unless the file is committed as it stands."""
    got = subprocess.run(["git", "log", "-1", "--format=%H", "--", str(BAND)], cwd=REPO,
                         capture_output=True, text=True, check=True).stdout.strip()  # fmt: skip
    dirty = subprocess.run(["git", "status", "--porcelain", "--", str(BAND)], cwd=REPO,
                           capture_output=True, text=True, check=True).stdout.strip()  # fmt: skip
    if not got or dirty:
        raise SystemExit("the band is not committed, so no push is made")
    rec = json.loads(BAND.read_text(encoding="utf-8"))
    return int(rec["first"]), int(rec["last"])


# --- gates 3 and 4, the pushes and the removals --------------------------------------------------


def cut(name: str) -> int:
    """Every read-half episode under the cut with no push."""
    t0, (b, e) = time.time(), _band()
    m, corpus, tok = _model(), fillers.load_corpus(), _tok()
    rows, frm = _read_half(tok, name, corpus), _frame(tok, name)
    w = torch.tensor(pair_vectors(name), dtype=torch.float32, device=next(m.parameters()).device)
    diff = np.empty(len(rows))
    reading = np.empty((len(rows), w.shape[1]))
    at_b = np.empty((len(rows), w.shape[2]), dtype=np.float32)
    for i, r in enumerate(rows):
        lg, st = wa.run(m, r["ep"].ids, r["word"][1] - 1, masks=_masks(m, r, b))
        diff[i] = _diff(lg, frm, r["ep"])[0]
        reading[i] = torch.einsum("lw,lw->l", st[0], w[r["pair"]]).cpu().numpy()
        at_b[i] = st[0, b].cpu().numpy()
    lab = labels(rows)
    _save(DATA / f"{name}_cut.npz", diff=diff, reading=reading, at_b=at_b, **lab)
    hit = ((diff > 0) == (lab["y"] > 0)).astype(float)
    margin = wa.stat(wa.by_pair(hit, lab["pair"]) - 0.5)
    layers = wa.read_layers(reading[:, b : e + 1], lab["y"], lab["pair"], lab["cell"], lab["twin"],
                            _rng(4, TASKS.index(name)))  # fmt: skip
    rec = {"task": name, "first": b, "last": e, "margin": margin,
           "gate_3": margin["interval"][0] >= ta.SELECT_AT, "layers": layers,
           "gate_4": layers["passes"][-1], "every_layer_passes": all(layers["passes"]),
           "seconds": round(time.time() - t0)}  # fmt: skip
    _write(OUT / f"part1_{name}_cut.json", rec)
    _say("cut", name, "margin", margin, "gate 3", rec["gate_3"], "gate 4", rec["gate_4"],
         rec["seconds"], "s")  # fmt: skip
    return 0


def edits(name: str, b: int, got: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """For every episode and row of ROWS, what is added to the state at b, and the axis, switch and
    target of a component that is set. The sizes are in the pair's noise units at b."""
    w = pair_vectors(name)[:, b]
    length = np.linalg.norm(w, axis=1)
    u = w / length[:, None]
    pair, y = got["pair"], got["y"]
    unit = wa.noise_unit(got["reading"], y, pair)[:, b] / length
    along = np.einsum("iw,iw->i", got["at_b"].astype(np.float64), u[pair])
    ends = np.stack([[along[(pair == p) & (y == s)].mean() for s in (1.0, -1.0)]
                     for p in range(len(w))])  # fmt: skip
    middle = ends.mean(1)
    rng = _rng(5, TASKS.index(name), b)
    n, width = len(y), w.shape[1]
    rand = rng.standard_normal((n, width))
    rand /= np.linalg.norm(rand, axis=1, keepdims=True)
    other = rng.standard_normal((n, width))
    other /= np.linalg.norm(other, axis=1, keepdims=True)
    fixed = rng.standard_normal((len(w), width))
    fixed /= np.linalg.norm(fixed, axis=1, keepdims=True)
    fixed_mean = np.array([(got["at_b"][pair == p].astype(np.float64) @ fixed[p]).mean()
                           for p in range(len(w))])  # fmt: skip
    k = len(ROWS)
    add = np.zeros((n, k, width), dtype=np.float32)
    axis = np.zeros((n, k, width), dtype=np.float32)
    hold, target = np.zeros((n, k), dtype=np.float32), np.zeros((n, k), dtype=np.float32)
    for j, row in enumerate(ROWS):
        kind, _, size = row.partition(" ")
        if kind == "toward":
            add[:, j] = (-y * float(size) * unit[pair])[:, None] * u[pair]
        elif kind == "away":
            add[:, j] = (y * float(size) * unit[pair])[:, None] * u[pair]
        elif row == "random move of the same size":
            add[:, j] = np.abs(middle[pair] - along)[:, None] * other
        elif row == "random axis to its mean":
            axis[:, j], hold[:, j], target[:, j] = fixed[pair], 1.0, fixed_mean[pair]
        elif kind == "random":
            add[:, j] = (float(size) * unit[pair])[:, None] * rand
        elif row != "none":
            axis[:, j], hold[:, j] = u[pair], 1.0
            target[:, j] = {
                "full gap": ends[pair, (y > 0).astype(int)],
                "removed to the midpoint": middle[pair],
                "removed to zero": np.zeros(n),
            }[row]
    return {"add": add, "axis": axis, "hold": hold, "target": target}


def push(name: str) -> int:
    t0, (b, _) = time.time(), _band()
    if not json.loads((OUT / f"part1_{name}_cut.json").read_text(encoding="utf-8"))["gate_3"]:
        raise SystemExit(f"{name}: gate 3 failed, so nothing is pushed")
    m, corpus, tok = _model(), fillers.load_corpus(), _tok()
    dev = next(m.parameters()).device
    rows, frm = _read_half(tok, name, corpus), _frame(tok, name)
    ed = edits(name, b, dict(np.load(DATA / f"{name}_cut.npz")))
    w = torch.tensor(pair_vectors(name), dtype=torch.float32, device=dev)
    diff = np.empty((len(rows), len(ROWS)))
    reading = np.empty((len(rows), len(ROWS), w.shape[1]))
    for i, r in enumerate(rows):
        e = wa.Edit(b, *(torch.tensor(ed[k][i], device=dev) for k in ("add", "axis", "hold",
                                                                     "target")))  # fmt: skip
        lg, st = wa.run(m, r["ep"].ids, r["word"][1] - 1, len(ROWS), masks=_masks(m, r, b), edit=e)
        diff[i] = _diff(lg, frm, r["ep"])
        reading[i] = torch.einsum("rlw,lw->rl", st, w[r["pair"]]).cpu().numpy()
        if i + 1 in (10, 100, 400):
            _say("push", name, i + 1, "episodes", round(time.time() - t0), "s")
    _save(DATA / f"{name}_push.npz", diff=diff, reading=reading, rows=np.array(ROWS),
             **labels(rows))  # fmt: skip
    _say("push", name, "done", round(time.time() - t0), "s")
    return 0


def crossing() -> int:
    """How often a perfect stable set passes tier 2's push toward the other answer, by how far apart
    the two answers sit. Simulated, with no model."""
    rows = [{"apart": d, "noise": s, **wa.crossing_power(np.full(20, d), s, PER_PAIR, _rng(8))}
            for s in (0.3, 1.0) for d in (1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0)]  # fmt: skip
    _write(OUT / "tier2_crossing.json", {"pairs": 20, "episodes": PER_PAIR, "rows": rows})
    for r in rows:
        print(r, flush=True)
    return 0


def judge(name: str) -> int:
    b, e = _band()
    got = dict(np.load(DATA / f"{name}_push.npz"))
    y, pair = got["y"], got["pair"]
    at = {str(r): j for j, r in enumerate(got["rows"])}
    read_, diff = got["reading"][:, :, b : e + 1], got["diff"]
    right = ((diff > 0) == (y > 0)[:, None]).astype(float)
    none = read_[:, at["none"]]
    toward = wa.left(read_[:, at["toward 1.0"]], none, -y, pair)
    away = wa.left(read_[:, at["away 1.0"]], none, y, pair)
    mid_toward = wa.left(read_[:, at["toward 1.0"]], none, -y, pair, median=True)
    mid_away = wa.left(read_[:, at["away 1.0"]], none, y, pair, median=True)
    unit = wa.noise_unit(none, y, pair)
    gap = wa.gaps(none, y, pair)
    one = (read_[:, at["toward 1.0"]] - none) * -y[:, None]
    each = one[:, -1] / one[:, 0]
    noise = wa.spread(each, pair)
    n = int(len(y) / len(np.unique(pair)))
    apart, beside = gap[:, 0] / unit[:, 0], {}
    for by, per, scale in (("median", mid_toward[:, -1], wa.MEDIAN), ("mean", toward[:, -1], 1.0)):
        between = float(np.sqrt(max(per.var(ddof=1) - (scale * noise) ** 2 / n, 0.0)))
        beside[by] = {"between_pairs": between, "between_episodes": noise,
                      "power": wa.judge_power(between, noise, apart, n, _rng(6),
                                              median=by == "median")}  # fmt: skip
    perfect = wa.crossing_power(apart, noise, n, _rng(7))
    two = wa.tier2(mid_toward[:, -1], mid_away[:, -1], gap[:, [0, -1]], unit[:, 0])
    by_mean = wa.tier2(toward[:, -1], away[:, -1], gap[:, [0, -1]], unit[:, 0])
    follow = {s: 1.0 - right[:, at[f"toward {s}"]] for s in wa.SIZES}
    chance = {s: 1.0 - right[:, at[f"random {s}"]] for s in wa.SIZES}
    big = [s for s in wa.SIZES if s >= 1]
    lefts = {}
    for s in big:
        shift = (read_[:, at[f"toward {s}"]] - none) * -y[:, None]
        lefts[s] = shift[:, -1] / shift[:, 0]
    in_units = (one / unit[pair]).mean(0)
    rec = {
        "task": name, "first": b, "last": e,
        "left_toward_by_layer": mid_toward.mean(0).tolist(),
        "left_away_by_layer": mid_away.mean(0).tolist(),
        "left_toward_by_layer_mean": toward.mean(0).tolist(),
        "left_away_by_layer_mean": away.mean(0).tolist(),
        "left_toward_in_noise_units_by_layer": (in_units / in_units[0]).tolist(),
        "return_time_toward": wa.return_time(mid_toward.mean(0)),
        "return_time_away": wa.return_time(mid_away.mean(0)),
        "gap_in_noise_units_by_layer": (gap / unit).mean(0).tolist(),
        "tier_2_decided_by": "median, D-459 item 1", "tier_2": two,
        "tier_2_verdict": wa.verdict(two, beside["median"]["power"], perfect, "median"),
        "tier_2_by_the_mean_beside": by_mean,
        "tier_2_by_the_mean_verdict": wa.verdict(by_mean, beside["mean"]["power"], perfect, "mean"),
        "tier_2_power_for_a_quarter_left": beside, "tier_2_perfect_set_toward": perfect,
        "derived_share_of_episodes_that_return": {
            "toward": wa.returned(read_[:, at["toward 1.0"]], none, -y, pair),
            "away": wa.returned(read_[:, at["away 1.0"]], none, y, pair),
            "toward_in_a_perfect_set": perfect["returned"]},
        "tier_3": wa.tier3(follow, chance, pair),
        "tier_4": wa.tier4(right[:, at["none"]], right[:, at["removed to the midpoint"]],
                           right[:, at["random move of the same size"]], pair),
        "tier_4_beside": {r: float(right[:, at[r]].mean()) for r in
                          ("none", "removed to the midpoint", "removed to zero",
                           "random move of the same size", "random axis to its mean")},
        "full_gap_follows": float(1.0 - right[:, at["full gap"]].mean()),
        "ceiling": wa.ceiling(lefts, {s: follow[s] for s in big}, pair),
    }  # fmt: skip
    _write(OUT / f"part1_{name}.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0


def main(argv: list[str]) -> int:
    plain = {"episodes": episodes, "vectors": vectors, "check": check, "read": read,
             "motor": motor, "band": band, "crossing": crossing}  # fmt: skip
    by_task = {"cut": cut, "push": push, "judge": judge}
    if len(argv) == 2 and argv[1] in plain:
        return plain[argv[1]]()
    if len(argv) == 3 and argv[1] in by_task and argv[2] in TASKS:
        return by_task[argv[1]](argv[2])
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
