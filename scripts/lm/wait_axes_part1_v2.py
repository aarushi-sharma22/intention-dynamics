"""Part 1 of the wait-axes spec, second version: depth at the last token of the prompt in
gemma-2-2b-it, with the cue and the answer each on its own direction
(`docs/lm/2026-12-17_wait_axes_spec.md`, D-460 item 3, approved to run on mains by D-461).

    uv run python scripts/lm/wait_axes_part1_v2.py read    # both instructions, the cue in view
    uv run python scripts/lm/wait_axes_part1_v2.py band    # gates 1 and 2, no pass
    uv run python scripts/lm/wait_axes_part1_v2.py cut     # gates 3 and 4, the cut from 13 to 20
    uv run python scripts/lm/wait_axes_part1_v2.py push    # the pushes and the removals
    uv run python scripts/lm/wait_axes_part1_v2.py judge   # the bars, no pass

The episodes are the first version's read half and their copies under the copy instruction. The
held-out half is not opened. `cut` and `push` refuse unless the band is committed in writing.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_audit as ta
import wait_axes_hidden as hid
import wait_axes_part1 as p1

from intention.lm import fillers, task
from intention.lm import wait_axes as wa

DATA = p1.REPO / "data" / "lm_wait_axes" / "part1_v2"
BAND = p1.REPO / "prereg" / "lm_wait_axes_part1_v2_band.json"
MOTOR = 24  # D-461 item 2, from the lens on plain text
LAST_CUT = 20  # D-463 item 2, the last layer that leaves four layers to the band's end
PARTNER = hid.PARTNER
LEVEL = "answer to the level of an unrelated word"
ROWS = (*p1.ROWS, LEVEL)


def _pairs(tok: Any) -> list[tuple[dict[str, Any], task.Episode]]:
    """Each read-half episode with its copy under the copy instruction, the same after it."""
    frm, out = p1._frame(tok, "rule"), []
    for r in p1._read_half(tok, "rule", fillers.load_corpus()):
        ep = r["ep"]
        same = task.build(tok, frm, template=hid.COPY[ep.template], template_index=ep.template,
                          pair=ep.pair, order=ep.order, chosen=ep.chosen,
                          filler_ids=list(ep.ids[ep.gap[0] : ep.gap[1]]), kind=ep.kind)  # fmt: skip
        if same.ids[same.cue[1] :] != ep.ids[ep.cue[1] :]:
            raise SystemExit("the two episodes differ after the instruction")
        out.append((r, same))
    return out


def _gram() -> tuple[np.ndarray, np.ndarray]:
    vec = hid._vectors().astype(np.float64)
    return vec, np.einsum("wld,vld->lwv", vec, vec)


def _passes(b: int | None, tasks: tuple[int, ...] = (0, 1)) -> dict[str, np.ndarray]:
    """The instructions of ``tasks`` (0 the rule, 1 the copy), with the slot cut from the prompt
    after layer b where b is given: every word's lens reading at the slot, whether the reply is
    right, and the slot's state at b under the rule."""
    m, tok = p1._model(), p1._tok()
    rows, frm = _pairs(tok), p1._frame(tok, "rule")
    p = next(m.parameters())
    w = torch.tensor(hid._vectors(), dtype=torch.float32, device=p.device)
    n, k_ = len(rows), len(tasks)
    q, diff = np.empty((k_, n, w.shape[1], len(hid.WORDS))), np.empty((k_, n))
    at_b = np.zeros((n, w.shape[2]), dtype=np.float32)
    for i, (r, same) in enumerate(rows):
        for k, t in enumerate(tasks):
            ep = (r["ep"], same)[t]
            masks = None if b is None else (b, *wa.slot_masks(len(ep.ids), p.dtype, p.device))
            lg, st = wa.run(m, ep.ids, len(ep.ids) - 1, masks=masks)
            q[k, i] = torch.einsum("lw,klw->lk", st[0], w).cpu().numpy()
            diff[k, i] = p1._diff(lg, frm, ep)[0]
            if t == 0 and b is not None:
                at_b[i] = st[0, b].cpu().numpy()
    lab = p1.labels([r for r, _ in rows])  # y is 1 where the pair's first word is the answer
    right = np.stack([(diff[k] > 0) == ((lab["y"] > 0) if t == 0 else (lab["y"] < 0))
                      for k, t in enumerate(tasks)])  # fmt: skip
    cue = np.array([hid.WORDS.index(r["ep"].chosen) for r, _ in rows])
    return {"q": q, "diff": diff, "right": right.astype(float), "cue": cue, "at_b": at_b, **lab}


def _margin(hit: np.ndarray, pair: np.ndarray, less: float = 0.0) -> dict[str, Any]:
    return wa.stat(wa.by_pair(hit, pair) - less)


def _ranks_subtracted(r: dict[str, Any]) -> list[float]:
    both = zip(r["score_opposite_alone"], r["score_copy_alone"], strict=True)
    return [a - b for a, b in both]


def read() -> int:
    t0 = time.time()
    p1._save(DATA / "read.npz", **_passes(None))
    p1._say("read", 1600, "passes in", round(time.time() - t0), "s")
    return 0


def band() -> int:
    got = dict(np.load(DATA / "read.npz"))
    r = wa.answer_reading(got["q"], _gram()[1], got["cue"], PARTNER, p1._rng(10))
    run = wa.run_of_layers(r["passes"], MOTOR)
    acc = [_margin(got["right"][k], got["pair"]) for k in (0, 1)]
    rec = {"decision": "D-460 item 3, D-461 items 2 and 3",
           "accuracy": {"opposite": acc[0], "copy": acc[1]},
           "gate_1": acc[0]["interval"][0] >= ta.GATE_AT, "gate_2": run["stands"], "band": run,
           "reading": r, "ranks_subtracted_beside": _ranks_subtracted(r)}  # fmt: skip
    p1._write(p1.OUT / "part1_v2_band.json", rec)
    p1._say("accuracy", acc[0], "gate 1", rec["gate_1"], "band", run, "line", round(r["line"], 3))
    for la, ok in enumerate(r["passes"]):
        print(la, round(r["score"][la], 3), round(r["change_in_noise_units"][la], 2),
              r["bound"][la], ok, "alone", round(r["score_opposite_alone"][la], 2),
              round(r["score_copy_alone"][la], 2), flush=True)  # fmt: skip
    return 0 if rec["gate_1"] and rec["gate_2"] else 3


def _band() -> tuple[int, int]:
    def git(*args: str) -> str:
        return subprocess.run(["git", *args, "--", str(BAND)], cwd=p1.REPO, capture_output=True,
                              text=True, check=True).stdout.strip()  # fmt: skip

    if not git("log", "-1", "--format=%H") or git("status", "--porcelain"):
        raise SystemExit("the band is not committed, so nothing is cut or pushed")
    rec = json.loads(BAND.read_text(encoding="utf-8"))
    return int(rec["first"]), int(rec["last"])


def cut() -> int:
    """Gate 3 at each layer from b to LAST_CUT in order, under the rule alone, until one passes
    (D-463 item 2). There the copy task is read under the same cut, and gate 4 is judged."""
    t0, (b, e) = time.time(), _band()
    tried: list[dict[str, Any]] = []
    for la in range(b, LAST_CUT + 1):
        got = _passes(la, (0,))
        margin = _margin(got["right"][0], got["pair"], 0.5)
        ok = margin["interval"][0] >= ta.SELECT_AT
        tried.append({"layer": la, "margin": margin, "gate_3": ok,
                      "minutes": round((time.time() - t0) / 60, 1)})  # fmt: skip
        p1._say("cut after layer", la, "margin", margin, "gate 3", ok)
        if ok:
            break
    rec: dict[str, Any] = {"decision": "D-463 item 2", "band": [b, e], "tried": tried,
                           "cut_at": None, "gate_3": False, "gate_4": False}  # fmt: skip
    if tried[-1]["gate_3"]:
        la = tried[-1]["layer"]
        copy = _passes(la, (1,))
        both = got | {k: np.concatenate([got[k], copy[k]]) for k in ("q", "diff", "right")}
        p1._save(DATA / "cut.npz", **both)
        r = wa.answer_reading(both["q"][:, :, la : e + 1], _gram()[1][la : e + 1], both["cue"],
                              PARTNER, p1._rng(11))  # fmt: skip
        rec |= {"cut_at": la, "gate_3": True, "margin": tried[-1]["margin"],
                "margin_copy_beside": _margin(both["right"][1], both["pair"], 0.5),
                "reading": r, "gate_4": r["passes"][-1],
                "ranks_subtracted_beside": _ranks_subtracted(r)}  # fmt: skip
    rec["seconds"] = round(time.time() - t0)
    p1._write(p1.OUT / "part1_v2_cut.json", rec)
    p1._say("cut at", rec["cut_at"], "gate 3", rec["gate_3"], "gate 4", rec["gate_4"],
            rec["seconds"], "s")  # fmt: skip
    return 0 if rec["gate_3"] and rec["gate_4"] else 3


def _cut() -> tuple[int, int]:
    """The layer of the cut and the band's last layer, once gates 3 and 4 have passed."""
    _, e = _band()
    gate = json.loads((p1.OUT / "part1_v2_cut.json").read_text(encoding="utf-8"))
    if not (gate["gate_3"] and gate["gate_4"]):
        raise SystemExit("gate 3 or 4 failed, so nothing is pushed")
    return int(gate["cut_at"]), e


def edits(b: int, got: dict[str, np.ndarray],
          vec: np.ndarray) -> tuple[np.ndarray, wa.TwoWords]:  # fmt: skip
    """What each row of ROWS adds to the slot's state at b (episodes x rows x width). A move of the
    answer's own reading is made along the answer's vector, which leaves the other word's own
    reading as it is, and the other way round."""
    y, pair, h = got["y"], got["pair"], got["at_b"].astype(np.float64)
    f = wa.two_words(vec[:, b], h, y, pair)
    n, width, pairs = len(y), vec.shape[2], len(vec) // 2
    i, ans, unit = np.arange(n), (y < 0).astype(int), f.unit[pair]
    sign = np.stack([y, -y], 1)  # 1 for the answer, -1 for the other word
    level = np.zeros((n, 2))
    level[i, ans] = [(h[pair != p] @ f.own[2 * p + a]).mean() - x
                     for p, a, x in zip(pair, ans, f.now[i, ans], strict=True)]  # fmt: skip
    by = {
        "none": np.zeros((n, 2)),
        **{f"toward {s}": -sign * s * unit for s in wa.SIZES},
        **{f"away {s}": sign * s * unit for s in wa.AWAY},
        "full gap": f.ends[pair, 1 - ans] - f.now,
        "removed to the midpoint": f.ends.mean(1)[pair] - f.now,
        "removed to zero": -f.now,
        LEVEL: level,
    }
    rng = p1._rng(12, b)

    def lines(m: int) -> np.ndarray:
        x = rng.standard_normal((m, width))
        return np.asarray(x / np.linalg.norm(x, axis=1, keepdims=True))

    rand, other, fixed = lines(n), lines(n), lines(pairs)
    mean = np.array([(h[pair == p] @ fixed[p]).mean() for p in range(pairs)])
    add = {row: f.move(x, pair) for row, x in by.items()}
    for s in wa.SIZES:
        add[f"random {s}"] = np.linalg.norm(add[f"toward {s}"], axis=1)[:, None] * rand
    like = np.linalg.norm(add["removed to the midpoint"], axis=1)[:, None]
    add["random move of the same size"] = like * other
    gap = mean[pair] - np.einsum("iw,iw->i", h, fixed[pair])
    add["random axis to its mean"] = gap[:, None] * fixed[pair]
    return np.stack([add[r] for r in ROWS], 1).astype(np.float32), f


def push() -> int:
    t0, (b, _) = time.time(), _cut()
    got, vec = dict(np.load(DATA / "cut.npz")), _gram()[0]
    add, f = edits(b, got, vec)
    m, tok = p1._model(), p1._tok()
    p = next(m.parameters())
    rows, frm = _pairs(tok), p1._frame(tok, "rule")
    w = torch.tensor(vec, dtype=torch.float32, device=p.device)
    zero = torch.zeros(len(ROWS), vec.shape[2], device=p.device)
    diff = np.empty((len(rows), len(ROWS)))
    q = np.empty((len(rows), len(ROWS), vec.shape[1], 2))
    for i, (r, _) in enumerate(rows):
        ids, two = r["ep"].ids, [2 * r["pair"], 2 * r["pair"] + 1]
        e = wa.Edit(b, torch.tensor(add[i], device=p.device), zero, zero[:, 0], zero[:, 0])
        lg, st = wa.run(m, ids, len(ids) - 1, len(ROWS), edit=e,
                        masks=(b, *wa.slot_masks(len(ids), p.dtype, p.device)))  # fmt: skip
        diff[i] = p1._diff(lg, frm, r["ep"])
        q[i] = torch.einsum("rlw,klw->rlk", st, w[two]).cpu().numpy()
        if i + 1 in (10, 100, 400):
            p1._say("push", i + 1, "episodes", round(time.time() - t0), "s")
    p1._save(DATA / "push.npz", diff=diff, q=q, rows=np.array(ROWS), unit=f.unit,
             ends=f.ends, y=got["y"], pair=got["pair"])  # fmt: skip
    p1._say("push", "done", round(time.time() - t0), "s")
    return 0


def shares(got: dict[str, np.ndarray], gram: np.ndarray, row: str, b: int,
           e: int) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """The share of a push left on the answer's own direction and on the other word's, by episode
    and layer of the band."""
    at = {str(r): j for j, r in enumerate(got["rows"])}
    shift = (got["q"][:, at[row]] - got["q"][:, at["none"]])[:, b : e + 1]
    n, ans = np.arange(len(shift)), (got["y"] < 0).astype(int)
    a, o = shift[n, :, ans], shift[n, :, 1 - ans]
    wa_, wo = 2 * got["pair"] + ans, 2 * got["pair"] + 1 - ans
    g = gram[b : e + 1]
    return (wa.share_of_carried(a, o, wa.overlap(g, wa_, wo)),
            wa.share_of_carried(o, a, wa.overlap(g, wo, wa_)))  # fmt: skip


def judge() -> int:
    b, e = _cut()
    got, gram = dict(np.load(DATA / "push.npz")), _gram()[1]
    y, pair = got["y"], got["pair"]
    at = {str(r): j for j, r in enumerate(got["rows"])}
    right = ((got["diff"] > 0) == (y > 0)[:, None]).astype(float)
    zero, one = np.zeros((len(y), e - b + 1)), np.ones(len(y))
    toward, toward_other = shares(got, gram, "toward 1.0", b, e)
    away, away_other = shares(got, gram, "away 1.0", b, e)

    def left(x: np.ndarray, *, median: bool) -> np.ndarray:
        return wa.left(x, zero, one, pair, median=median)

    # the gap between the two answers along the line between the two words, as in version one
    line_ = (got["q"][:, at["none"], :, 0] - got["q"][:, at["none"], :, 1])[:, b : e + 1]
    gap, line_unit = wa.gaps(line_, y, pair), wa.noise_unit(line_, y, pair)
    own_gap = got["ends"][:, 0] - got["ends"][:, 1]  # pair x word, answer less other answer
    apart = np.mean(own_gap * np.array([1, -1]) / got["unit"], axis=1)
    noise, n = wa.spread(toward[:, -1], pair), int(len(y) / len(np.unique(pair)))
    beside: dict[str, Any] = {}
    two: dict[str, Any] = {}
    perfect = wa.crossing_power(np.maximum(apart, 0.0), noise, n, p1._rng(13))
    for by, scale in (("median", wa.MEDIAN), ("mean", 1.0)):
        t, a = (left(x, median=by == "median")[:, -1] for x in (toward, away))
        between = float(np.sqrt(max(t.var(ddof=1) - (scale * noise) ** 2 / n, 0.0)))
        power = wa.judge_power(between, noise, np.maximum(apart, 0.0), n, p1._rng(14),
                               median=by == "median")  # fmt: skip
        got2 = wa.tier2(t, a, gap[:, [0, -1]], line_unit[:, 0])
        two[by] = got2 | {"verdict": wa.verdict(got2, power, perfect, by)}
        beside[by] = {"between_pairs": between, "between_episodes": noise, "power": power}
    apart_low = wa.t_interval(apart)
    at_b = wa.t_interval(gap[:, 0] / line_unit[:, 0])
    if apart_low[0] <= 0 or at_b[0] <= 0:  # no gap between the answers at b, so nothing to keep
        for x in two.values():
            x["verdict"] = "cannot be judged"
    follow = {s: 1.0 - right[:, at[f"toward {s}"]] for s in wa.SIZES}
    chance = {s: 1.0 - right[:, at[f"random {s}"]] for s in wa.SIZES}
    big = [s for s in wa.SIZES if s >= 1]
    lefts = {s: shares(got, gram, f"toward {s}", b, e)[0][:, -1] for s in big}
    by_layer = {k: left(x, median=True).mean(0).tolist() for k, x in (
        ("toward", toward), ("away", away), ("toward, the other word", toward_other),
        ("away, the other word", away_other))}  # fmt: skip
    rec = {
        "decision": "D-460 item 3, D-461, D-463", "first": b, "last": e,
        "left_by_layer_median": by_layer,
        "left_by_layer_mean": {"toward": left(toward, median=False).mean(0).tolist(),
                               "away": left(away, median=False).mean(0).tolist()},
        "return_time": {k: wa.return_time(np.array(v)) for k, v in by_layer.items()},
        "answers_apart_on_own_directions_in_noise_units": {"value": float(apart.mean()),
                                                           "interval": apart_low},
        "gap_on_the_line_by_layer": (gap / line_unit[:, :1]).mean(0).tolist(),
        "tier_2_decided_by": "median, D-459 item 1", "tier_2": two["median"],
        "tier_2_by_the_mean_beside": two["mean"], "tier_2_power_for_a_quarter_left": beside,
        "tier_2_perfect_set_toward": perfect,
        "derived_share_of_episodes_that_return": {
            "toward": wa.returned(toward, zero, one, pair),
            "away": wa.returned(away, zero, one, pair),
            "toward_in_a_perfect_set": perfect["returned"]},
        "tier_3": wa.tier3(follow, chance, pair),
        "away_changes_the_answer": {s: wa.stat(wa.by_pair(
            1.0 - right[:, at[f"away {s}"]], pair)) for s in wa.AWAY},
        "tier_4": wa.tier4(right[:, at["none"]], right[:, at["removed to the midpoint"]],
                           right[:, at["random move of the same size"]], pair),
        "right_by_row": {r: float(right[:, j].mean()) for r, j in at.items()},
        "ceiling": wa.ceiling(lefts, {s: follow[s] for s in big}, pair),
    }  # fmt: skip
    p1._write(p1.OUT / "part1_v2.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    steps = {"read": read, "band": band, "cut": cut, "push": push, "judge": judge}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(str(__doc__))
    raise SystemExit(steps[sys.argv[1]]())
