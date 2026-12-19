"""Run B of the runs with noise: state noise on gemma-2-2b-it's depth axis, in the band of Part 1's
second version (D-466 item 3, D-468 item 2, D-469 items 2 and 3, D-471,
`docs/lm/2026-12-18_noise_runs_bars.md`).

    uv run python scripts/lm/noise_run_b.py check      # size 0 against Part 1, and the noise itself
    uv run python scripts/lm/noise_run_b.py push I     # the pushes at size I of SHARES, with noise
    uv run python scripts/lm/noise_run_b.py whole      # the whole-state row, description only
    uv run python scripts/lm/noise_run_b.py control    # the top size in a random plane
    uv run python scripts/lm/noise_run_b.py judge      # the tiers at every size, no pass
    uv run python scripts/lm/noise_run_b.py all        # every step, the deciding size first
    uv run python scripts/lm/noise_run_b.py more I     # size I of MORE, 2 and 3 of the gap (D-475)
    uv run python scripts/lm/noise_run_b.py described  # those sizes' numbers, with no bar

The noise is added at the output of each layer of the band, 15 to 23, after the push at 15. It moves
the two own readings of the episode's pair by independent normal draws, each with a spread of a
third of the size in that layer's own noise units, so that the nine layers add the size. Every
row of an episode gets the same draws, and the draws of one episode are the same at every size,
scaled. The episodes, the pushes and the units are those of Part 1's second version, measured with
no noise.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wait_axes_part1 as p1
import wait_axes_part1_v2 as v2

from intention.lm import wait_axes as wa
from intention.lm.existence_pass import capped

DATA = p1.REPO / "data" / "lm_wait_axes" / "run_b"
SHARES = (0.25, 0.5, 0.75, 1.0, 1.5)  # D-468 item 2, of Gemma's gap at the push layer
DECIDES = 0.75  # D-469 item 2, the share nearest the mouse's 0.73
MORE = (2.0, 3.0)  # D-475 item 3, description only, with no bar and no verdict
WHOLE_AT = 0.75  # the whole-state row, description only
SEED = 20261219
CHECK = 40
WHOLE_ROWS = ("none", "toward 1.0", "away 1.0", "removed to the midpoint",
              "random move of the same size")  # fmt: skip
CONTROL_ROWS = ("none", "removed to the midpoint", "random move of the same size")


def _gap() -> float:
    rec = json.loads((p1.OUT / "part1_v2.json").read_text(encoding="utf-8"))
    return float(rec["answers_apart_on_own_directions_in_noise_units"]["value"])


def _layer_words(vec: np.ndarray, q: np.ndarray, y: np.ndarray, pair: np.ndarray,
                 la: int) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """At layer ``la``: each word's step (words x width), which moves its own reading by one and its
    partner's by none, and each pair's noise unit (pairs x 2), from the no-push readings ``q``
    (episodes x layers x words) as `wait_axes.two_words` takes them from the states."""
    v = vec[:, la]
    other = v[np.arange(len(v)) ^ 1]
    share = np.einsum("kw,kw->k", v, other) / np.einsum("kw,kw->k", other, other)
    length = np.linalg.norm(v - share[:, None] * other, axis=1)
    two = np.stack([2 * pair, 2 * pair + 1], 1)
    own = (q[:, la][np.arange(len(q))[:, None], two] - share[two] * q[:, la][np.arange(len(q))[
        :, None], two ^ 1]) / length[two]  # fmt: skip
    unit = np.array([np.sqrt(np.mean([own[(pair == p) & (y == s)].var(0, ddof=1) for s in (1, -1)],
                                     axis=0)) for p in range(len(v) // 2)])  # fmt: skip
    return v / length[:, None], unit


class Noise:
    """The noise vectors of every episode at every layer of the band, for one share of the gap."""

    def __init__(self, vec: np.ndarray, cut: dict[str, np.ndarray], b: int, e: int):
        self.b, self.e, self.pair = b, e, cut["pair"]
        self.steps, self.units = {}, {}
        for la in range(b, e + 1):
            self.steps[la], self.units[la] = _layer_words(vec, cut["q"][0], cut["y"], cut["pair"],
                                                          la)  # fmt: skip
        self.vec, self.gap = vec, _gap()

    def draws(self, i: int, stream: int) -> np.ndarray:
        """Standard normal draws, layers x 2, the same at every size."""
        return np.random.default_rng([SEED, stream, i]).standard_normal((self.e - self.b + 1, 2))

    def sigma(self, share: float) -> float:
        return float(share * self.gap / np.sqrt(self.e - self.b + 1))

    def plane(self, i: int, share: float, stream: int = 0) -> dict[int, np.ndarray]:
        """Along the pair's two own directions: each own reading moves by a draw times sigma times
        that layer's unit, and the other word's own reading does not move with it."""
        p, z, out = int(self.pair[i]), self.draws(i, stream), {}
        for j, la in enumerate(range(self.b, self.e + 1)):
            by = z[j] * self.sigma(share) * self.units[la][p]
            out[la] = by @ self.steps[la][[2 * p, 2 * p + 1]]
        return out

    def elsewhere(self, i: int, share: float) -> dict[int, np.ndarray]:
        """The same lengths along two random directions at right angles to the pair's two word
        vectors, so that no own reading moves."""
        p, z, out = int(self.pair[i]), self.draws(i, 2), {}
        rng = np.random.default_rng([SEED, 3, i])
        for j, la in enumerate(range(self.b, self.e + 1)):
            w = self.vec[[2 * p, 2 * p + 1], la]
            basis = np.linalg.qr(w.T)[0]
            r = rng.standard_normal((2, w.shape[1]))
            r -= (r @ basis) @ basis.T
            r /= np.linalg.norm(r, axis=1, keepdims=True)
            size = np.linalg.norm(self.steps[la][[2 * p, 2 * p + 1]], axis=1)
            out[la] = (z[j] * self.sigma(share) * self.units[la][p] * size) @ r
        return out

    def whole(self, i: int, share: float) -> dict[int, np.ndarray]:
        """In every direction of the state, with the spread of the plane's noise along each."""
        p, out = int(self.pair[i]), {}
        rng = np.random.default_rng([SEED, 4, i])
        for la in range(self.b, self.e + 1):
            s = self.sigma(share) * float(self.units[la][p].mean())
            out[la] = s * np.asarray(rng.standard_normal(size=(self.vec.shape[2],)))
        return out


@torch.no_grad()
def run_noisy(m: Any, ids: list[int], rows: int, add: torch.Tensor, *, b: int,
              noise: dict[int, np.ndarray]) -> tuple[torch.Tensor, torch.Tensor]:  # fmt: skip
    """As `wait_axes.run` with Part 1's cut after b: the logits at the last token and the slot's
    state at every layer. ``add`` (rows x width) is added at b's output, then each layer's noise,
    the same for every row."""
    dev, layers = next(m.parameters()).device, m.model.layers
    slot, dtype = len(ids) - 1, next(m.parameters()).dtype
    masks = wa.slot_masks(len(ids), dtype, dev)
    put = {la: torch.tensor(x, dtype=torch.float32, device=dev) for la, x in noise.items()}
    states: list[torch.Tensor] = []
    raw: list[torch.Tensor] = []
    hooks = [m.lm_head.register_forward_hook(lambda _m, _a, o: raw.append(o[:, -1].float()))]

    def swap(layer: int) -> Any:
        def pre(_m: Any, args: Any, kwargs: dict[str, Any]) -> Any:
            kwargs["attention_mask"] = masks[0] if layer <= b else masks[1]
            return args, kwargs

        return pre

    def after(layer: int) -> Any:
        def post(_m: Any, _a: Any, output: Any) -> Any:
            h = output if torch.is_tensor(output) else output[0]
            if layer == b or layer in put:
                h = h.clone()
                cur = h[:, slot, :].float()
                if layer == b:
                    cur = cur + add
                if layer in put:
                    cur = cur + put[layer]
                h[:, slot, :] = cur.to(h.dtype)
            states.append(h[:, slot, :].float())
            return h if torch.is_tensor(output) else (h, *output[1:])

        return post

    for la, block in enumerate(layers):
        hooks.append(block.register_forward_pre_hook(swap(la), with_kwargs=True))
        hooks.append(block.register_forward_hook(after(la)))
    try:
        feed = torch.tensor([list(ids)], device=dev).expand(rows, -1)
        m(input_ids=feed, use_cache=False, logits_to_keep=1)
    finally:
        for h in hooks:
            h.remove()
    return capped(m, raw[0]), torch.stack(states, 1)


def _setup() -> dict[str, Any]:
    b, e = v2._cut()
    cut, vec = dict(np.load(v2.DATA / "cut.npz")), v2._gram()[0]
    cut1 = {k: cut[k] for k in ("y", "pair", "at_b", "cue")}
    add, f = v2.edits(b, cut1, vec)
    m, tok = p1._model(), p1._tok()
    return {"b": b, "e": e, "cut": cut, "vec": vec, "add": add, "f": f, "m": m, "tok": tok,
            "rows": v2._pairs(tok), "frm": p1._frame(tok, "rule"),
            "noise": Noise(vec, cut, b, e)}  # fmt: skip


def _sweep(s: dict[str, Any], names: tuple[str, ...], share: float, kind: str, *,
           count: int | None = None, copy: bool = True) -> dict[str, np.ndarray]:  # fmt: skip
    """The rows ``names`` for every episode (or the first ``count``) with noise of ``kind`` at
    ``share``, and with ``copy`` the copy task under its own draws of the same noise."""
    m, b, nz = s["m"], s["b"], s["noise"]
    dev = next(m.parameters()).device
    idx = [v2.ROWS.index(r) for r in names]
    w = torch.tensor(s["vec"], dtype=torch.float32, device=dev)
    n = len(s["rows"]) if count is None else count
    diff, q = np.empty((n, len(names))), np.empty((n, len(names), s["vec"].shape[1], 2))
    q_all = np.empty((n, s["vec"].shape[1], len(s["vec"])))
    q_copy, diff_copy = np.empty_like(q_all), np.empty(n)
    t0 = time.time()
    for i, (r, same) in enumerate(s["rows"][:n]):
        ep, two = r["ep"], [2 * r["pair"], 2 * r["pair"] + 1]
        noise = {"plane": nz.plane, "elsewhere": nz.elsewhere, "whole": nz.whole}[kind](i, share)
        add = torch.tensor(s["add"][i][idx], device=dev)
        lg, st = run_noisy(m, list(ep.ids), len(names), add, b=b, noise=noise)
        diff[i] = p1._diff(lg, s["frm"], ep)
        q[i] = torch.einsum("rlw,klw->rlk", st, w[two]).cpu().numpy()
        q_all[i] = torch.einsum("lw,klw->lk", st[0], w).cpu().numpy()
        if copy:
            zero = torch.zeros(1, s["vec"].shape[2], device=dev)
            other = nz.plane(i, share, stream=1) if kind == "plane" else noise
            lg_c, st_c = run_noisy(m, list(same.ids), 1, zero, b=b, noise=other)
            diff_copy[i] = p1._diff(lg_c, s["frm"], same)[0]
            q_copy[i] = torch.einsum("lw,klw->lk", st_c[0], w).cpu().numpy()
        if i + 1 in (10, 100, 400):
            p1._say(kind, share, i + 1, "episodes", round(time.time() - t0), "s")
    out = {"diff": diff, "q": q, "q_all": q_all, "rows": np.array(names), "unit": s["f"].unit,
           "ends": s["f"].ends, "y": s["cut"]["y"][:n], "pair": s["cut"]["pair"][:n],
           "cue": s["cut"]["cue"][:n]}  # fmt: skip
    if copy:
        out |= {"q_copy": q_copy, "diff_copy": diff_copy}
    return out


def check() -> int:
    """Before any size: at size 0 the code gives Part 1's numbers on 40 episodes, the units at the
    push layer are Part 1's, the draws have the declared spread, each noise vector moves the own
    readings by its draws, and the random plane moves them by nothing."""
    t0, s = time.time(), _setup()
    nz, b, e = s["noise"], s["b"], s["e"]
    old = dict(np.load(v2.DATA / "push.npz"))
    got = _sweep(s, v2.ROWS, 0.0, "plane", count=CHECK, copy=False)
    rec: dict[str, Any] = {"decision": "D-468 item 2, D-471"}
    rec["size_0_largest_difference"] = {
        "answer_scores": float(np.abs(got["diff"] - old["diff"][:CHECK]).max()),
        "readings": float(np.abs(got["q"] - old["q"][:CHECK]).max())}  # fmt: skip
    rec["units_at_b_against_part1"] = float(np.abs(nz.units[b] / s["f"].unit - 1).max())
    z = np.concatenate([nz.draws(i, 0).ravel() for i in range(len(s["rows"]))])
    rec["draws_spread"] = float(z.std())
    moved, off = [], []
    top = max(SHARES)
    for i in range(CHECK):
        p = int(nz.pair[i])
        plane, away = nz.plane(i, top), nz.elsewhere(i, top)
        zi = nz.draws(i, 0)
        for j, la in enumerate(range(b, e + 1)):
            f = wa.two_words(s["vec"][:, la], np.zeros((1, s["vec"].shape[2])), np.ones(1),
                             np.array([p]))  # fmt: skip
            own = f.own[[2 * p, 2 * p + 1]]
            want = zi[j] * nz.sigma(top) * nz.units[la][p]
            moved.append(float(np.abs(own @ plane[la] - want).max() / np.abs(want).max()))
            off.append(float(np.abs(own @ away[la]).max() / nz.units[la][p].min()))
    rec["plane_moves_by_its_draws_largest_error"] = max(moved)
    rec["random_plane_moves_own_readings_in_noise_units"] = max(off)
    rec["passes"] = bool(
        rec["size_0_largest_difference"]["answer_scores"] <= 1e-3
        and rec["size_0_largest_difference"]["readings"] <= 1e-3
        and rec["units_at_b_against_part1"] <= 1e-3 and abs(rec["draws_spread"] - 1) <= 0.05
        and rec["plane_moves_by_its_draws_largest_error"] <= 1e-3
        and rec["random_plane_moves_own_readings_in_noise_units"] < 0.05)  # fmt: skip
    rec["seconds"] = round(time.time() - t0)
    p1._write(p1.OUT / "run_b_check.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0 if rec["passes"] else 3


def _push(share: float) -> int:
    t0, s = time.time(), _setup()
    p1._save(DATA / f"push_{share}.npz", **_sweep(s, v2.ROWS, share, "plane"))
    p1._say("push", share, "done", round(time.time() - t0), "s")
    return 0


def push(k: int) -> int:
    return _push(SHARES[k])


def more(k: int) -> int:
    return _push(MORE[k])


def whole() -> int:
    t0, s = time.time(), _setup()
    p1._save(DATA / "whole.npz", **_sweep(s, WHOLE_ROWS, WHOLE_AT, "whole", copy=False))
    p1._say("whole", "done", round(time.time() - t0), "s")
    return 0


def control() -> int:
    t0, s = time.time(), _setup()
    p1._save(DATA / "control.npz",
             **_sweep(s, CONTROL_ROWS, max(SHARES), "elsewhere", copy=False))  # fmt: skip
    p1._say("control", "done", round(time.time() - t0), "s")
    return 0


def _judge_one(got: dict[str, np.ndarray], gram: np.ndarray, b: int, e: int) -> dict[str, Any]:
    """Part 1's judge (`wait_axes_part1_v2.judge`) on one size's file, written to nothing."""
    y, pair = got["y"], got["pair"]
    at = {str(r): j for j, r in enumerate(got["rows"])}
    right = ((got["diff"] > 0) == (y > 0)[:, None]).astype(float)
    zero, one = np.zeros((len(y), e - b + 1)), np.ones(len(y))
    toward, _ = v2.shares(got, gram, "toward 1.0", b, e)
    away, _ = v2.shares(got, gram, "away 1.0", b, e)

    def left(x: np.ndarray, *, median: bool) -> np.ndarray:
        return wa.left(x, zero, one, pair, median=median)

    line_ = (got["q"][:, at["none"], :, 0] - got["q"][:, at["none"], :, 1])[:, b : e + 1]
    gap, line_unit = wa.gaps(line_, y, pair), wa.noise_unit(line_, y, pair)
    own_gap = got["ends"][:, 0] - got["ends"][:, 1]
    apart = np.mean(own_gap * np.array([1, -1]) / got["unit"], axis=1)
    noise, n = wa.spread(toward[:, -1], pair), int(len(y) / len(np.unique(pair)))
    two: dict[str, Any] = {}
    perfect = wa.crossing_power(np.maximum(apart, 0.0), noise, n, p1._rng(13))
    t, a = (left(x, median=True)[:, -1] for x in (toward, away))
    between = float(np.sqrt(max(t.var(ddof=1) - (wa.MEDIAN * noise) ** 2 / n, 0.0)))
    power = wa.judge_power(between, noise, np.maximum(apart, 0.0), n, p1._rng(14), median=True)
    got2 = wa.tier2(t, a, gap[:, [0, -1]], line_unit[:, 0])
    two = got2 | {"verdict": wa.verdict(got2, power, perfect, "median"), "power": power}
    if wa.t_interval(apart)[0] <= 0 or wa.t_interval(gap[:, 0] / line_unit[:, 0])[0] <= 0:
        two["verdict"] = "cannot be judged"
    follow = {s: 1.0 - right[:, at[f"toward {s}"]] for s in wa.SIZES}
    chance = {s: 1.0 - right[:, at[f"random {s}"]] for s in wa.SIZES}
    return {
        "margin": wa.stat(wa.by_pair(right[:, at["none"]], pair) - 0.5),
        "left_by_layer_median": {"toward": left(toward, median=True).mean(0).tolist(),
                                 "away": left(away, median=True).mean(0).tolist()},
        "gap_on_the_line_by_layer": (gap / line_unit[:, :1]).mean(0).tolist(),
        "tier_2": two, "tier_3": wa.tier3(follow, chance, pair),
        "tier_4": wa.tier4(right[:, at["none"]], right[:, at["removed to the midpoint"]],
                           right[:, at["random move of the same size"]], pair),
        "right_by_row": {r: float(right[:, j].mean()) for r, j in at.items()},
    }  # fmt: skip


def _tier1(got: dict[str, np.ndarray], gram: np.ndarray, b: int, e: int) -> dict[str, Any]:
    both = np.stack([got["q_all"], got["q_copy"]])[:, :, b : e + 1]
    r = wa.answer_reading(both, gram[b : e + 1], got["cue"], v2.PARTNER, p1._rng(11))
    return {"passes": bool(r["passes"][-1]), "score": r["score"][-1], "line": r["line"],
            "change_in_noise_units": r["change_in_noise_units"][-1]}  # fmt: skip


def _verdict(one: dict[str, Any]) -> str:
    """The table of the bars: what the size says of the amendment."""
    if not one["tier_1"]["passes"]:
        return "not read, no state is held at this noise"
    v = one["tier_2"]["verdict"]
    if v == "passes":
        return "agrees with the first clause, the second is not read"
    if v == "cannot be judged":
        return "not read"
    if one["tier_3"]["passes"] or one["tier_4"]["passes"]:
        return "against both clauses"
    return "against the first clause, and agrees with the second"


def _small(got: dict[str, np.ndarray]) -> dict[str, Any]:
    """The margin and the removal against a random move, for the rows of the control and the
    whole-state row."""
    y, pair = got["y"], got["pair"]
    at = {str(r): j for j, r in enumerate(got["rows"])}
    right = ((got["diff"] > 0) == (y > 0)[:, None]).astype(float)
    return {"margin": wa.stat(wa.by_pair(right[:, at["none"]], pair) - 0.5),
            "tier_4": wa.tier4(right[:, at["none"]], right[:, at["removed to the midpoint"]],
                               right[:, at["random move of the same size"]], pair),
            "right_by_row": {r: float(right[:, j].mean()) for r, j in at.items()}}  # fmt: skip


def judge() -> int:
    b, e = v2._cut()
    gram, gap = v2._gram()[1], _gap()
    rec: dict[str, Any] = {"decision": "D-468 item 2, D-469 items 2 and 3, D-471", "first": b,
                           "last": e, "gap_in_noise_units": gap, "decides": DECIDES,
                           "sizes": {}}  # fmt: skip
    for share in SHARES:
        path = DATA / f"push_{share}.npz"
        if not path.exists():
            continue
        got = dict(np.load(path))
        one = _judge_one(got, gram, b, e) | {"tier_1": _tier1(got, gram, b, e),
                                             "noise_units": share * gap}  # fmt: skip
        one["says"] = _verdict(one)
        rec["sizes"][str(share)] = one
    if str(DECIDES) in rec["sizes"]:
        rec["verdict"] = rec["sizes"][str(DECIDES)]["says"]
    for name in ("whole", "control"):
        if (DATA / f"{name}.npz").exists():
            rec[name] = _small(dict(np.load(DATA / f"{name}.npz")))
    if (DATA / "whole.npz").exists():
        w = dict(np.load(DATA / "whole.npz"))
        w["rows"] = np.array(WHOLE_ROWS)
        toward, _ = v2.shares(w, gram, "toward 1.0", b, e)
        away, _ = v2.shares(w, gram, "away 1.0", b, e)
        z, o = np.zeros((len(w["y"]), e - b + 1)), np.ones(len(w["y"]))
        rec["whole"]["left_at_the_end_median"] = {
            "toward": float(wa.left(toward, z, o, w["pair"], median=True)[:, -1].mean()),
            "away": float(wa.left(away, z, o, w["pair"], median=True)[:, -1].mean())}  # fmt: skip
    p1._write(p1.OUT / "run_b.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0


def every_step() -> int:
    if check():
        return 3
    order = [SHARES.index(DECIDES), *(k for k, x in enumerate(SHARES) if x != DECIDES)]
    for k in order:
        push(k)
    whole()
    control()
    return judge()


def _plain(x: Any) -> Any:
    """The numbers alone, with every pass and verdict taken off (D-475 item 3)."""
    if isinstance(x, dict):
        return {k: _plain(v) for k, v in x.items() if k not in {"passes", "verdict"}}
    return x


def described() -> int:
    """The sizes of MORE, judged as the others are and then stripped of every bar."""
    b, e = v2._cut()
    gram, gap = v2._gram()[1], _gap()
    rec: dict[str, Any] = {"decision": "D-475 item 3, description only, no bar and no verdict",
                           "first": b, "last": e, "gap_in_noise_units": gap,
                           "sizes": {}}  # fmt: skip
    for share in MORE:
        path = DATA / f"push_{share}.npz"
        if not path.exists():
            continue
        got = dict(np.load(path))
        one = _judge_one(got, gram, b, e) | {"tier_1": _tier1(got, gram, b, e),
                                             "noise_units": share * gap}  # fmt: skip
        rec["sizes"][str(share)] = _plain(one)
    p1._write(p1.OUT / "run_b_more.json", rec)
    print(json.dumps(rec, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    steps = {"check": check, "whole": whole, "control": control, "judge": judge,
             "all": every_step, "described": described}  # fmt: skip
    if len(a) == 1 and a[0] in steps:
        raise SystemExit(steps[a[0]]())
    if len(a) == 2 and a[0] == "push" and a[1].isdigit() and int(a[1]) < len(SHARES):
        raise SystemExit(push(int(a[1])))
    if len(a) == 2 and a[0] == "more" and a[1].isdigit() and int(a[1]) < len(MORE):
        raise SystemExit(more(int(a[1])))
    raise SystemExit(str(__doc__))
