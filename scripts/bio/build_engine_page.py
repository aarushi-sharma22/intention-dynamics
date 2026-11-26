"""Build the engine's 3D page, mouse v1, from the engine's own outputs (section 6 of the brief of
30 October, D-218).

Inlines reports/engine/mouse_v1_data.json, written by `scripts/bio/engine_presets.py`, into the
page template `src/intention/bio/engine/page/mouse_v1.template.html` and writes
reports/engine/mouse_v1.html, one self-contained page that loads three.js from its CDN. The first
page, before its redesign for the paper, is built the same way from
`mouse_v1_first.template.html` as reports/engine/mouse_v1_first.html and kept in the record. The
pages wait for Aarushi's look before either is committed (D-37).

    uv run python scripts/bio/build_engine_page.py
"""

from __future__ import annotations

import sys

from intention.bio.data.registry import REPO_ROOT

DATA = REPO_ROOT / "reports" / "engine" / "mouse_v1_data.json"
PAGES = REPO_ROOT / "src" / "intention" / "bio" / "engine" / "page"
BUILT = {
    "mouse_v1.template.html": REPO_ROOT / "reports" / "engine" / "mouse_v1.html",
    "mouse_v1_first.template.html": REPO_ROOT / "reports" / "engine" / "mouse_v1_first.html",
}


def build(template: str) -> str:
    """The page from ``template`` with the engine's data in its one slot."""
    data = DATA.read_text(encoding="utf-8").strip().replace("</", "<\\/")
    page = (PAGES / template).read_text(encoding="utf-8")
    if page.count("/*DATA*/null") != 1:
        raise ValueError(f"{template} has no single data slot")
    return page.replace("/*DATA*/null", data)


def main() -> int:
    for template, out in BUILT.items():
        out.write_text(build(template), encoding="utf-8")
        print(f"{out.relative_to(REPO_ROOT)}, {out.stat().st_size / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
