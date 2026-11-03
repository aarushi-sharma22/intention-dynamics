"""Build the engine's 3D page, mouse v1, from the engine's own outputs (section 6 of the brief of
30 October, D-218).

Inlines reports/engine/mouse_v1_data.json, written by `scripts/bio/engine_presets.py`, into the
page template `src/intention/bio/engine/page/mouse_v1.template.html` and writes
reports/engine/mouse_v1.html, one self-contained page that loads three.js from its CDN. Its
images wait for Aarushi's look before any is committed (D-37).

    uv run python scripts/bio/build_engine_page.py
"""

from __future__ import annotations

import sys

from intention.bio.data.registry import REPO_ROOT

DATA = REPO_ROOT / "reports" / "engine" / "mouse_v1_data.json"
TEMPLATE = REPO_ROOT / "src" / "intention" / "bio" / "engine" / "page" / "mouse_v1.template.html"
PAGE = REPO_ROOT / "reports" / "engine" / "mouse_v1.html"


def main() -> int:
    data = DATA.read_text(encoding="utf-8").strip().replace("</", "<\\/")
    page = TEMPLATE.read_text(encoding="utf-8")
    if page.count("/*DATA*/null") != 1:
        print("the template has no single data slot")
        return 1
    PAGE.write_text(page.replace("/*DATA*/null", data), encoding="utf-8")
    print(f"{PAGE.relative_to(REPO_ROOT)}, {PAGE.stat().st_size / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
