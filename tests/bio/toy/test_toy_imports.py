"""The toy package imports nothing from the real loaders (Stage 1 brief, section 1)."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

from intention.bio import toy

FORBIDDEN = ("intention.bio.data.inagaki2019", "intention.bio.data.li2016")
PACKAGE = Path(toy.__file__).parent


def _modules() -> list[str]:
    return [
        "intention.bio.toy." + ".".join(p.relative_to(PACKAGE).with_suffix("").parts)
        for p in sorted(PACKAGE.rglob("*.py"))
        if p.name != "__init__.py"
    ]


def test_no_toy_module_names_a_loader() -> None:
    for path in PACKAGE.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom):
                names = [f"{node.module}.{a.name}" for a in node.names] + [str(node.module)]
            elif isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            else:
                continue
            assert not any(n.startswith(FORBIDDEN) for n in names), (path, names)


def test_importing_the_toy_loads_no_loader() -> None:
    code = (
        "import importlib, sys\n"
        f"for m in {_modules()!r}: importlib.import_module(m)\n"
        f"bad = [m for m in sys.modules if m.startswith({FORBIDDEN!r})]\n"
        "assert not bad, bad\n"
    )
    subprocess.run([sys.executable, "-c", code], check=True)
