"""The Colab notebook builder: valid cells, a verifiable archive, and no torch pin."""

from __future__ import annotations

import ast
import base64
import hashlib
import importlib.util
import io
import json
import re
import tarfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_notebooks_build_and_verify(tmp_path: Path) -> None:
    spec = importlib.util.spec_from_file_location(
        "builder", ROOT / "scripts/build_poc_notebooks.py"
    )
    assert spec is not None and spec.loader is not None
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    builder.build("HEAD", tmp_path)
    for name in ("poc_session_a", "poc_session_a2", "poc_session_b"):
        nb = json.loads((tmp_path / f"{name}.ipynb").read_text())
        sources = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
        for src in sources:  # shell lines aside, every cell is Python
            ast.parse(
                "\n".join(
                    "pass" if ln.lstrip().startswith(("!", "%")) else ln for ln in src.splitlines()
                )
            )
        setup = next(s for s in sources if "ARCHIVE = " in s)
        data = base64.b64decode(re.search(r'ARCHIVE = "([^"]+)"', setup).group(1))  # type: ignore[union-attr]
        assert hashlib.sha256(data).hexdigest() in setup
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            names = tar.getnames()
        assert "src/intention/cli.py" in names and "pyproject.toml" in names
        # Every file pyproject.toml names must be archived, or `pip install -e` fails on Colab
        # (it did once: README.md was missing).
        meta = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        assert meta["readme"] in names
        reqs_cell = next(s for s in sources if "requirements.txt" in s and "write" in s)
        assert "\nsetuptools==" not in reqs_cell  # keep Colab's, which its torch requires
        reqs = next(s for s in sources if "requirements.txt" in s and "write" in s)
        assert "\ntorch==" not in reqs and "transformers==" in reqs
        joined = "".join(sources)
        assert "GEMINI" not in joined and "poc judge" not in joined  # D-29: no LLM judge
        assert "print(os.environ" not in joined
        if name == "poc_session_b":  # blind: session B prints no results
            steps = [s for s in sources if "intention poc " in s]
            assert steps and all("--quiet" in s for s in steps)
