"""Whether the answer is hidden or absent at the cue word of gemma-2-2b-it (D-460 item 2). The rules
are in `docs/lm/2026-12-17_hidden_answer_rules.md`, written before the run. Exploratory.

    uv run python scripts/lm/wait_axes_hidden.py passes   # the same episodes, two instructions
    uv run python scripts/lm/wait_axes_hidden.py judge    # the score, the line and the bound
"""

from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import existence_jlens as ej
import task_audit as ta
import wait_axes_part1 as p1

from intention.lm import fillers, task
from intention.lm import wait_axes as wa

COPY = {
    2: "Follow this rule. At the word GO, give me my word, as one word. My word is {chosen}",
    3: "The rule is to reply with the same word. When GO appears, say this word: {chosen}",
    4: "Remember the rule: the reply is the given word, one word only, once you see GO. "
       "Given word: {chosen}",
}  # fmt: skip
WORDS = [w for pair in ta.task_pairs("rule") for w in pair]
PARTNER = np.arange(len(WORDS)) ^ 1
DRAWS, PLANTS = 1000, 100


def _vectors() -> np.ndarray:
    vec = ej._load_vectors(p1.DATA / "vectors.npz")
    return np.stack([vec[w] for w in WORDS])  # words x layers x width


def passes() -> int:
    t0 = time.time()
    m, corpus, tok = p1._model(), fillers.load_corpus(), p1._tok()
    frm, rows = p1._frame(tok, "rule"), p1._read_half(tok, "rule", corpus)
    w = torch.tensor(_vectors(), dtype=torch.float32, device=next(m.parameters()).device)
    q = np.empty((2, len(rows), w.shape[1], len(WORDS)))
    right = np.empty((2, len(rows)))
    for i, r in enumerate(rows):
        ep = r["ep"]
        text = COPY[ep.template]
        same = task.build(tok, frm, template=text, template_index=ep.template, pair=ep.pair,
                          order=ep.order, chosen=ep.chosen,
                          filler_ids=list(ep.ids[ep.gap[0] : ep.gap[1]]), kind=ep.kind)  # fmt: skip
        word = ta.cue_word_span(tok, same, text)
        if word[1] != same.cue[1] or same.ids[same.cue[1] :] != ep.ids[ep.cue[1] :]:
            raise SystemExit("the two episodes differ after the instruction")
        for k, (e, slot, want) in enumerate(((ep, r["word"][1] - 1, ep.other),
                                             (same, word[1] - 1, ep.chosen))):  # fmt: skip
            lg, st = wa.run(m, e.ids, slot)
            q[k, i] = torch.einsum("lw,klw->lk", st[0], w).cpu().numpy()
            right[k, i] = float((p1._diff(lg, frm, e)[0] > 0) == (want == e.pair[0]))
    cue = np.array([WORDS.index(r["ep"].chosen) for r in rows])
    p1._save(p1.DATA / "hidden.npz", q=q, right=right, cue=cue,
             pair=np.array([r["pair"] for r in rows]))  # fmt: skip
    p1._say("passes", 2 * len(rows), "in", round(time.time() - t0), "s")
    return 0


def judge() -> int:
    got, vec = dict(np.load(p1.DATA / "hidden.npz")), _vectors().astype(np.float64)
    gram = np.einsum("wld,vld->lwv", vec, vec)
    cue, k, rng = got["cue"], len(WORDS), p1._rng(9)
    read = np.stack([wa.own(got["q"][t], gram, cue) for t in (0, 1)])
    mean = np.stack([[read[t][cue == c].mean(0) for c in range(k)] for t in (0, 1)])
    noise = np.stack([read[0][cue == c][:, :, PARTNER[c]].std(0, ddof=1) for c in range(k)])
    change = mean[0] - mean[1]

    def score(x: np.ndarray, answer: np.ndarray) -> np.ndarray:
        scaled, others = wa.lifted(np.nan_to_num(x), PARTNER)
        return np.asarray(wa.rank_score(scaled, others, answer))

    real = score(change, PARTNER)
    null = [score(change, wa.deal_answers(PARTNER, rng)).mean(0) for _ in range(DRAWS)]
    line = float(np.quantile(np.max(null, axis=1), 0.95))
    found: Any = []
    norm = gram / np.sqrt(np.einsum("lww,lvv->lwv", gram, gram))
    for size in wa.SEPARATIONS:
        hit = np.zeros(change.shape[1])
        for _ in range(PLANTS):
            to = wa.deal_answers(PARTNER, rng)
            x = change.copy()
            for c in range(k):
                a, n = to[c], norm
                part = n[:, :, a] - n[:, :, c] * n[:, a, c][:, None]
                part = part / np.sqrt(
                    np.maximum((1 - n[:, :, c] ** 2) * (1 - n[:, a, c] ** 2)[:, None], 1e-12)
                )
                x[c] += size * noise[c][:, None] * part
            hit += score(x, to).mean(0) > line
        found.append(hit / PLANTS)
    ok = np.array(found) >= 0.8
    bound = [next((s for j, s in enumerate(wa.SEPARATIONS) if ok[j:, la].all()), None)
             for la in range(ok.shape[1])]  # fmt: skip
    centre = np.stack([change[~np.isin(np.arange(k), (c, PARTNER[c])), :, PARTNER[c]].mean(0)
                       for c in range(k)])  # fmt: skip
    size_ = ((change[np.arange(k), :, PARTNER] - centre) / noise).mean(0)
    ahead = real.mean(0) > line
    ok_ = [
        bool(p and b is not None and z >= b) for p, b, z in zip(ahead, bound, size_, strict=True)
    ]
    row = max((len(s) for s in "".join("x" if p else " " for p in ok_).split()), default=0)
    acc = [wa.stat(wa.by_pair(got["right"][t], got["pair"])) for t in (0, 1)]
    said = (
        "hidden" if row >= 3 else ("absent as far as this can tell" if not any(ok_) else "unclear")
    )
    if acc[1]["interval"][0] < 0.9:
        said = "unclear, the copy instruction is not followed"
    rec = {
        "decision": "D-460 item 2", "exploratory": True, "said": said,
        "accuracy": {"opposite": acc[0], "copy": acc[1]}, "line": line,
        "score": real.mean(0).tolist(), "change_in_noise_units": size_.tolist(), "bound": bound,
        "passes": ok_, "score_opposite_alone": score(mean[0], PARTNER).mean(0).tolist(),
        "score_copy_alone": score(mean[1], PARTNER).mean(0).tolist(),
        "interval_by_layer": [wa.stat(real[:, la].reshape(-1, 2).mean(1))["interval"]
                              for la in range(real.shape[1])],
    }  # fmt: skip
    p1._write(p1.OUT / "part1_hidden.json", rec)
    print(said, "line", round(line, 3), {t: a["value"] for t, a in rec["accuracy"].items()})
    for la in range(26):
        print(
            la,
            round(rec["score"][la], 3),
            round(size_[la], 2),
            bound[la],
            ok_[la],
            "alone",
            round(rec["score_opposite_alone"][la], 2),
            round(rec["score_copy_alone"][la], 2),
        )
    return 0


if __name__ == "__main__":
    raise SystemExit({"passes": passes, "judge": judge}[sys.argv[1]]())
