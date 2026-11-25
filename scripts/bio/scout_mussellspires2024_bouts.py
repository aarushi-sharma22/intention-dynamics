"""Scout of Mussells Pires et al. 2024, step 3: the authors' menotaxis bouts rebuilt from the
deposited behaviour, behaviour only, and checked against the bouts they deposited.

The authors class a stretch as stable menotaxis by the rule of
`analysis_plot.get_fixation_events_df` with the `EPG_FC2` notebook's parameters: the fly's 2D path
from its 50 Hz ball and bar signals (`read_data.Walk`), simplified by Ramer, Douglas and Peucker at
an epsilon of 25 mm, each simplified segment longer than 200 mm a bout, and a sample inside a bout
when its time lies strictly between the segment's ends. A bout's goal is the circular mean of the
bar position over its samples whose forward speed, boxcar-averaged over 0.5 s, exceeds 1 mm/s.
The authors' package for the simplification (`simplification`, in Rust) is not installed, so the
simplification is written here, and the bouts' count and goals per fly are set against
`ED_Fig_2f_epg_fc2` of `source_data.xlsx`, which holds one goal per bout, sign-flipped to heading.

No neural signal is read.

    python -I scripts/bio/scout_mussellspires2024_bouts.py EXTRACTED_ROOT SOURCE_DATA_XLSX
"""

from __future__ import annotations

import csv
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scout_mussellspires2024 as inv

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "mussellspires2024_scout"
BALL_MM, EPSILON_MM, MIN_LENGTH_MM, BOXCAR_S, WALKING_MM_S = 7.9375, 25.0, 200.0, 0.5, 1.0


def wrap(a: np.ndarray) -> np.ndarray:
    return np.asarray((np.asarray(a, dtype=float) + 180.0) % 360.0 - 180.0)


def circmean(a: np.ndarray) -> float:
    r = np.deg2rad(np.asarray(a, dtype=float))
    r = r[np.isfinite(r)]
    return float(np.rad2deg(np.arctan2(np.sin(r).mean(), np.cos(r).mean()))) if r.size else np.nan


def circgrad(deg: np.ndarray) -> np.ndarray:
    """The code's `functions.circgrad`: np.gradient of the unwrapped signal, in degrees."""
    return np.asarray(np.gradient(np.rad2deg(np.unwrap(np.deg2rad(deg)))), dtype=float)


def boxcar(x: np.ndarray, rate: float, window_s: float) -> np.ndarray:
    """The code's `Walk.get_boxcar_average`: a centred mean of round(window / 2 * rate) samples
    each side, shortened at the ends."""
    half = round(window_s / 2.0 * rate)
    c = np.concatenate([[0.0], np.cumsum(x)])
    i = np.arange(x.size)
    lo, hi = np.maximum(i - half, 0), np.minimum(i + half + 1, x.size)
    return np.asarray((c[hi] - c[lo]) / (hi - lo))


def path(abf: dict[str, np.ndarray]) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """The code's `Walk` path: x, y in mm, and forward speed in mm/s, from the 50 Hz samples."""
    t = abf["t"].astype(float)
    rate = 1.0 / float(np.median(np.diff(t)))
    mm = np.pi * BALL_MM / 360.0
    dforw = circgrad(abf["forw"].astype(float)) * rate * mm
    dside = circgrad(abf["side"].astype(float)) * rate * mm
    head = np.deg2rad(-abf["xstim"].astype(float))
    step_f, step_s = dforw / rate, dside / rate
    dx = step_f * np.cos(head) + step_s * np.sin(head)
    dy = step_f * np.sin(head) - step_s * np.cos(head)
    # the code accumulates x from dx and y from dy, then swaps them
    return np.cumsum(dy), np.cumsum(dx), dforw, rate


def rdp(x: np.ndarray, y: np.ndarray, epsilon: float) -> np.ndarray:
    """Indices kept by Ramer, Douglas and Peucker, distance to the segment, a split when the
    farthest point lies more than epsilon away, the first farthest point on ties."""
    keep = np.zeros(x.size, dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, x.size - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        px, py = x[a + 1 : b], y[a + 1 : b]
        ax, ay, bx, by = x[a], y[a], x[b], y[b]
        vx, vy = bx - ax, by - ay
        den = vx * vx + vy * vy
        if den == 0:
            d = np.hypot(px - ax, py - ay)
        else:
            u = np.clip(((px - ax) * vx + (py - ay) * vy) / den, 0.0, 1.0)
            d = np.hypot(px - (ax + u * vx), py - (ay + u * vy))
        k = int(np.argmax(d))
        if d[k] > epsilon:
            m = a + 1 + k
            keep[m] = True
            stack.append((m, b))
            stack.append((a, m))
    return np.flatnonzero(keep)


def bouts(abf: dict[str, np.ndarray], span: tuple[float, float]) -> list[dict[str, Any]]:
    """The bouts with at least one imaging frame, each goal over the samples inside the imaging
    span ``span``, since the authors class and average on the imaging frames only."""
    t = abf["t"].astype(float)
    x, y, dforw, rate = path(abf)
    idx = rdp(x, y, EPSILON_MM)
    seg = np.hypot(np.diff(x[idx]), np.diff(y[idx]))
    walking = boxcar(dforw, rate, BOXCAR_S) > WALKING_MM_S
    out = []
    for j in np.flatnonzero(seg > MIN_LENGTH_MM):
        t0, t1 = t[idx[j]], t[idx[j + 1]]
        if t1 <= span[0] or t0 >= span[1]:
            continue
        inside = (t > t0) & (t < t1) & (t >= span[0]) & (t <= span[1])
        out.append(
            {
                "start_s": float(t0),
                "end_s": float(t1),
                "length_mm": float(seg[j]),
                "goal_bar_deg": circmean(abf["xstim"][inside & walking]),
                "walking_share": float(walking[inside].mean()) if inside.any() else 0.0,
                "crosses_imaging_edge": bool(t0 < span[0] or t1 > span[1]),
            }
        )
    return out


def sheet(xlsx: Path, name: str) -> list[list[str]]:
    """One sheet's rows as strings, standard library only."""
    z = zipfile.ZipFile(xlsx)
    wb = z.read("xl/workbook.xml").decode()
    rels = z.read("xl/_rels/workbook.xml.rels").decode()
    rid = {}
    for rel in re.findall(r"<Relationship [^>]*/>", rels):
        i, tgt = re.search(r'Id="([^"]+)"', rel), re.search(r'Target="([^"]+)"', rel)
        if i and tgt:
            rid[i.group(1)] = tgt.group(1)
    r = next(
        r for n, r in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wb) if n == name
    )
    xml = z.read("xl/" + rid[r].lstrip("/").replace("xl/", "")).decode()
    rows = []
    for row in re.findall(r"<row [^>]*>(.*?)</row>", xml, re.S):
        vals = []
        for c in re.findall(r"<c [^>]*?(?:/>|>(.*?)</c>)", row, re.S):
            m = re.search(r"<t[^>]*>([^<]*)</t>", c) or re.search(r"<v>([^<]*)</v>", c)
            vals.append(m.group(1) if m else "")
        rows.append(vals)
    return rows


def main(argv: list[str]) -> int:
    root, xlsx = Path(argv[1]), Path(argv[2])
    recs = []
    for summary in sorted(root.rglob("EPG_FC2_imaging/**/summary.csv")) + sorted(
        root.rglob("FC2_stimulation/**/summary.csv")
    ):
        with summary.open() as fh:
            for r in csv.DictReader(fh):
                folder = summary.parent / r["genotype"]
                abf = inv.table(folder / f"{r['rec_name']}_abf.h5")
                t_im = inv.table(folder / f"{r['rec_name']}_im.h5")["t"].astype(float)
                b = bouts(abf, (float(t_im[0]), float(t_im[-1])))
                recs.append(
                    {
                        "folder": summary.parent.name,
                        "genotype": r["genotype"],
                        "recording": r["rec_name"],
                        "fly": r["fly_id"],
                        "bouts": b,
                    }
                )
                print(r["genotype"], r["rec_name"], len(b), flush=True)
    theirs = sheet(xlsx, "ED_Fig_2f_epg_fc2")
    head = theirs[0]
    gi, fi, oi = head.index("genotype"), head.index("fly_id"), head.index("goal")
    deposited: dict[str, list[float]] = {}
    for row in theirs[1:]:
        if len(row) > oi and row[oi]:
            deposited.setdefault(f"{row[gi]}|{row[fi]}", []).append(float(row[oi]))
    ours: dict[str, list[float]] = {}
    for rec in recs:
        if rec["folder"] != "EPG_FC2_imaging":
            continue
        for b in rec["bouts"]:
            # the sheet's goal is the bar's mean sign-flipped to heading
            ours.setdefault(f"{rec['genotype']}|{rec['fly']}", []).append(-b["goal_bar_deg"])
    check = {}
    for key in sorted(set(deposited) | set(ours)):
        a, b = sorted(deposited.get(key, [])), sorted(ours.get(key, []))
        diff = None
        if a and len(a) == len(b):
            diff = float(np.max(np.abs(wrap(np.array(a) - np.array(b)))))
        check[key] = {"deposited": len(a), "rebuilt": len(b), "max_goal_difference_deg": diff}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "bouts.json").write_text(
        json.dumps({"recordings": recs, "check_ED_Fig_2f": check}, indent=1) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(check, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
