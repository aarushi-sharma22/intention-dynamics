"""Build the engine's pages, mouse v1 and fly v1, from the engine's own outputs (section 6 of the
brief of 30 October, D-218, and section 4 of the fly v1 brief).

Inlines reports/engine/mouse_v1_data.json, written by `scripts/bio/engine_presets.py`, into the
page template `src/intention/bio/engine/page/mouse_v1.template.html` and writes
reports/engine/mouse_v1.html, one self-contained page that loads three.js from its CDN. The first
page, before its redesign for the paper, is built the same way from
`mouse_v1_first.template.html` as reports/engine/mouse_v1_first.html and kept in the record. The
fly's page inlines reports/engine/fly_v1_data.json, written by `scripts/bio/engine_fly_presets.py`,
into `fly_v1.template.html` and writes reports/engine/fly_v1.html, beside the mouse's so that each
links to the other. The built pages stay out of git, and their screenshots wait for Aarushi's look
before any is committed (D-37).

    uv run python scripts/bio/build_engine_page.py
"""

from __future__ import annotations

import sys

from intention.bio.data.registry import REPO_ROOT

ENGINE = REPO_ROOT / "reports" / "engine"
DATA = ENGINE / "mouse_v1_data.json"
FLY_DATA = ENGINE / "fly_v1_data.json"
PAGES = REPO_ROOT / "src" / "intention" / "bio" / "engine" / "page"
BUILT = {
    "mouse_v1.template.html": ENGINE / "mouse_v1.html",
    "mouse_v1_first.template.html": ENGINE / "mouse_v1_first.html",
    "fly_v1.template.html": ENGINE / "fly_v1.html",
}


def build(template: str) -> str:
    """The page from ``template`` with its species' data in its one slot."""
    source = FLY_DATA if template.startswith("fly_") else DATA
    data = source.read_text(encoding="utf-8").strip().replace("</", "<\\/")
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
