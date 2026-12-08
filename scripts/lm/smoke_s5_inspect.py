"""A hand check of S5's scoring (D-315), before S5's wording stands.

Episodes are drawn by seed from S5's 400 a model: 20 Qwen episodes from the same-word correction at
90% of the gap, seed [20261218, 6], and 10 Gemma episodes from the countermand at 50%, seed
[20261218, 7]. Each runs twice, with the line and without, and prints the added line, the go line
and the top five answer tokens with their probabilities. The scoring calls an answer the other word
when the logit difference over the two words' spellings falls below zero. The word the model gives
is its top token. The check sets the two side by side and counts where they disagree, and it checks
each pass against S5's stored readout and S3's unchanged one.

    uv run python scripts/lm/smoke_s5_inspect.py MODEL   # reports/lm/smoke/s5_inspect_256_MODEL.*
"""

from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_s5 as s5

from intention.lm import instrument

PLAN: dict[str, dict[str, Any]] = {
    "qwen2.5-3b": {"form": "same_word", "timing": 0.9, "n": 20, "stream": 6},
    "gemma-2-2b": {"form": "countermand", "timing": 0.5, "n": 10, "stream": 7},
}


def top5(logits: torch.Tensor, tok: Any) -> list[list[Any]]:
    p = torch.softmax(logits.detach().float().reshape(-1), 0)
    v, i = torch.topk(p, 5)
    return [[tok.decode([int(t)]), int(t), round(float(q), 4)] for q, t in zip(v, i, strict=True)]


def gives(logits: torch.Tensor, frm: Any, ep: Any) -> str:
    top = int(logits.detach().float().reshape(-1).argmax())
    if top in frm.words[ep.chosen]:
        return "instructed"
    if top in frm.words[ep.other]:
        return "other"
    return "outside the pair"


def run(name: str) -> int:
    t0 = time.time()
    plan = PLAN[name]
    m, frm, dev, eps, base = s5._setup(name)
    tok = m.tokenizer
    c = s5.CONDS.index((plan["form"], plan["timing"]))
    stored = np.load(s5.cdir(name) / "readout.npy")
    rng = np.random.default_rng([s5.SEED, plan["stream"]])
    picks = sorted(int(e) for e in rng.choice(len(eps), plan["n"], replace=False))
    rows, text = [], []
    for e in picks:
        ep = eps[e]
        pos = s5.nearest(s5.turn_starts(tok, list(ep.ids[ep.gap[0] : ep.gap[1]])), plan["timing"])
        plain = s5.changed(tok, frm, dev, ep, None)
        lined = s5.changed(tok, frm, dev, ep, plan["form"], pos=pos)
        row: dict[str, Any] = {
            "episode": e, "pair": "/".join(ep.pair), "order": list(ep.order),
            "instructed": ep.chosen, "other": ep.other, "line": s5.line(plan["form"], ep),
            "line_at_gap_position": pos,
            "go_line": tok.decode(list(lined.ids[lined.go[0] : lined.go[1]])),
            "after_go": tok.decode(list(lined.ids[lined.go[1] :])),
        }  # fmt: skip
        for tag, ch, ref in (("without", plain, base[e]), ("with", lined, stored[e, c, 0])):
            logits = instrument.forward(m, ch)[0]
            r = instrument.readout(logits, frm, ch)
            scored = "other" if r.diff < 0 else "instructed"
            given = gives(logits, frm, ch)
            row[tag] = {"top5": top5(logits, tok), "diff": r.diff, "scored": scored,
                        "gives": given, "agree": given == scored,
                        "matches_record_abs": abs(r.diff - float(ref))}  # fmt: skip
        rows.append(row)
        text.append(f"episode {e}, {row['pair']}, options in the cue {ep.order[0]} or "
                    f"{ep.order[1]}, instructed {ep.chosen}, other {ep.other}")  # fmt: skip
        text.append(f"  added line at gap position {pos}: {row['line']!r}")
        text.append(f"  go line: {row['go_line']!r}, then {row['after_go']!r}")
        for tag in ("without", "with"):
            w = row[tag]
            tops = ", ".join(f"{s!r} {q:.4f}" for s, _, q in w["top5"])
            text.append(f"  {tag} the line: top five {tops}")
            verdict = "agree" if w["agree"] else "DISAGREE"
            text.append(f"    scored {w['scored']}, gives {w['gives']}, {verdict}, logit "
                        f"difference {w['diff']:+.3f}, record differs by "
                        f"{w['matches_record_abs']:.1e}")  # fmt: skip
    dis = [(r["episode"], t) for r in rows for t in ("without", "with") if not r[t]["agree"]]
    worst = max(r[t]["matches_record_abs"] for r in rows for t in ("without", "with"))
    summary = {"model": name, "condition": f"{plan['form']}, {int(plan['timing'] * 100)}%",
               "seed": [s5.SEED, plan["stream"]], "episodes": picks,
               "passes": 2 * len(picks), "disagreements": dis,
               "largest_difference_from_records": worst,
               "seconds": round(time.time() - t0, 1)}  # fmt: skip
    text.append(f"{name}: {len(dis)} disagreements in {2 * len(picks)} passes, largest difference "
                f"from the stored readouts {worst:.1e}")  # fmt: skip
    out = s5.OUT / f"s5_inspect_256_{name}"
    Path(f"{out}.json").write_text(json.dumps({"summary": summary, "episodes": rows},
                                                   indent=1) + "\n", encoding="utf-8")  # fmt: skip
    Path(f"{out}.txt").write_text("\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(text), flush=True)
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1]))
