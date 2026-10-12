# ruff: noqa: E501, RUF001  (notebook markdown and shell lines are embedded as written)
"""Build the two self-contained Colab notebooks for the PoC run day (D-27, D-28).

    uv run python scripts/build_poc_notebooks.py --commit prereg-pocA-v1

Each notebook embeds a ``git archive`` of the commit (base64, verified by SHA-256 before it
is unpacked). So Colab needs no GitHub token. It installs the locked versions of everything
except torch, keeping Colab's CUDA build. It mounts Drive, so session B continues from
session A's records, and it downloads a small results zip at the end.

- ``poc_session_a.ipynb`` runs the CUDA correctness suite, the OLMo-2 13B throughput
  benchmark, and screening of both models, then prints the automatic selection for Aarushi to
  confirm.
- ``poc_session_b.ipynb`` runs the free text, the meter, calibration, the freeze, Parts 1-3
  and the analysis. It makes no external API calls (D-29) and prints no results, so Aarushi's
  labels stay blind.

Do not edit the notebooks by hand; rebuild them from a commit.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks" / "colab"
REPO = "/content/intention-dynamics"
CONFIG = "configs/experiments/poc.yaml"
DRIVE = "/content/drive/MyDrive/intention-dynamics/data/poc"  # configs/runtime/colab.yaml
V1_HASH = (
    "dae89e1509d17c41"  # pragma: allowlist secret (v1 config hash; its screening is reused, D-36)
)
PATHS = [
    "pyproject.toml",
    "README.md",
    "src",
    "configs",
    "scenarios",
    "scripts",
    "tests",
    "prereg",
]  # every file pyproject names must be here


def git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


def md(text: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text.strip("\n").splitlines(keepends=True),
    }


def code(text: str) -> dict:
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}  # fmt: skip


def requirements(commit: str) -> str:
    """Locked runtime requirements at ``commit``, without torch and its CUDA wheels."""
    lock = subprocess.run(
        ["uv", "export", "--frozen", "--no-dev", "--no-hashes", "--no-emit-project",
         "--format", "requirements-txt"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    ).stdout  # fmt: skip
    keep = [
        line for line in lock.splitlines()
        if line and not line.startswith(("#", " ", "torch", "nvidia-", "triton", "setuptools", "pip=", "wheel="))
    ]  # fmt: skip
    keep.append("pytest==" + _locked("pytest"))
    return "\n".join(sorted(set(keep))) + "\n"


def _locked(name: str) -> str:
    text = (ROOT / "uv.lock").read_text()
    i = text.index(f'name = "{name}"\nversion = "') + len(f'name = "{name}"\nversion = "')
    return text[i : text.index('"', i)]


def setup_cells(commit: str, archive_b64: str, digest: str, reqs: str) -> list[dict]:
    short = commit[:7]
    return [
        code("""
import subprocess

import torch

print(subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv"],
                     capture_output=True, text=True, check=False).stdout)
assert torch.cuda.is_available(), "No GPU: Runtime -> Change runtime type -> A100 GPU"
free, total = torch.cuda.mem_get_info()
print(f"torch {torch.__version__}; free {free / 2**30:.1f} GiB of {total / 2**30:.1f} GiB")
assert total / 2**30 > 35, "needs an A100 (40 or 80 GB) for OLMo-2 13B"
"""),
        code(f"""
# Unpack the code from commit {short}, after checking its SHA-256.
import base64, hashlib, io, json, os, tarfile
ARCHIVE = "{archive_b64}"  # pragma: allowlist secret (code archive, checked below)
data = base64.b64decode(ARCHIVE)
assert hashlib.sha256(data).hexdigest() == "{digest}", "archive hash mismatch: rebuild the notebook"
os.makedirs("{REPO}", exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
    tar.extractall("{REPO}", filter="data")
with open("{REPO}/.archive_provenance.json", "w") as fh:
    json.dump({{"commit": "{commit}", "dirty": False}}, fh)
os.chdir("{REPO}")
print("code from commit {commit}")
"""),
        code(f"""
# Locked versions of everything except torch (Colab's CUDA build is kept and recorded).
import subprocess, sys
import torch
open("/content/requirements.txt", "w").write('''{reqs}''')
open("/content/constraints.txt", "w").write(f"torch=={{torch.__version__.split('+')[0]}}\\n")
for args in (["-r", "/content/requirements.txt", "-c", "/content/constraints.txt"],
             ["--no-deps", "-e", "{REPO}"]):
    r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", *args],
                       capture_output=True, text=True, check=False)
    print(r.stdout[-800:], r.stderr[-800:] if r.returncode == 0 else r.stderr[-6000:])
    assert r.returncode == 0, "pip failed: see the error above"
"""),
        code("""
# Drive keeps every record between sessions (configs/runtime/colab.yaml). Tokens come from
# Colab secrets and are never printed.
import os
from google.colab import drive, userdata
drive.mount("/content/drive")
try:  # optional: faster Hugging Face downloads; the PoC needs no other secret (D-29)
    os.environ["HF_TOKEN"] = userdata.get("HF_TOKEN")
    print("HF_TOKEN: set from Colab secrets")
except Exception:
    print("HF_TOKEN: not in Colab secrets (downloads still work)")
"""),
    ]


def build(commit: str, out: Path = OUT, only: set[str] | None = None) -> None:
    sha = git("rev-parse", f"{commit}^{{commit}}").decode().strip()  # a tag resolves to its commit
    archive = git("archive", "--format=tar.gz", sha, *PATHS)
    b64 = base64.b64encode(archive).decode()
    digest = hashlib.sha256(archive).hexdigest()
    reqs = requirements(sha)
    run = f"!cd {REPO} && intention poc {{step}} {CONFIG} --defaults runtime/colab"
    quiet = run + " --quiet"
    zip_cell = """
import shutil, subprocess
from pathlib import Path
from google.colab import files
src = Path("{drive}")
out = Path("/content/{name}")
if out.exists():
    shutil.rmtree(out)
shutil.copytree(src, out, ignore=shutil.ignore_patterns("*.npy", "*.npz", "*.sqlite"))
for extra in Path("{repo}/reports").glob("**/*.json"):
    (out / "reports").mkdir(exist_ok=True)
    shutil.copy(extra, out / "reports" / extra.name)
for log in Path("/content").glob("*.log"):
    shutil.copy(log, out / log.name)
archive = shutil.make_archive(str(out), "zip", out)
files.download(archive)
"""
    a = [
        md(f"""
# PoC A, session A: correctness, throughput and screening

*Built by `scripts/build_poc_notebooks.py` from commit `{sha[:7]}`. Do not edit.*

**Runtime → Change runtime type → A100**, then **Runtime → Run all**. If Colab warns that the notebook was not authored by Google, choose **Run anyway**. Approve the Drive prompt.

What this session does:
1. Runs the CUDA correctness suite.
2. Benchmarks OLMo-2 13B.
3. Screens OLMo-2 7B and 13B on the calibration variants.
4. Prints the automatic choice (D-28) and downloads `poc_session_a.zip`.

**Reply in chat with one line confirming the model** before session B.
"""),
        *setup_cells(sha, b64, digest, reqs),
        code(
            f"!cd {REPO} && python -m pytest -m 'gpu and slow' tests/integration -q -p no:cacheprovider 2>&1 | tee /content/cuda_suite.log | tail -15"
        ),
        code(f"""
# OLMo-2 13B throughput (forecast and the D-28 rule); kept on Drive for session B.
import shutil, subprocess
from pathlib import Path
r = subprocess.run("cd {REPO} && python scripts/benchmark_throughput.py --model olmo2-13b-instruct "
                   "--device cuda --delay-repeats 4,8", shell=True, capture_output=True, text=True)
open("/content/benchmark.log", "w").write(r.stdout + r.stderr)
print(r.stdout[-600:])
Path("{DRIVE}/throughput").mkdir(parents=True, exist_ok=True)
shutil.copy("{REPO}/reports/throughput/olmo2-13b-instruct__cuda.json", "{DRIVE}/throughput/")
"""),
        code(run.format(step="screen") + " 2>&1 | tee /content/screen.log | tail -5"),
        code(run.format(step="select") + " 2>&1 | tee /content/select.log | head -60"),
        code(zip_cell.format(name="poc_session_a", repo=REPO, drive=DRIVE)),
    ]
    b = [
        md(f"""
# PoC A, session B: validation, meter, calibration, freeze and Parts 1–3

*Built by `scripts/build_poc_notebooks.py` from commit `{sha[:7]}`. Do not edit.*

Built from **`prereg-pocA-v2`** (D-36). **Runtime → Run all** (A100). The first steps reuse sessions A and A2's screening records from Drive (v2 changed only the eligibility band, which screening never reads) and rerun the selection under v2. It should select OLMo-2 13B, strong wording, 12 exchanges. Every step resumes if the session drops: run all again.

- **No external API calls (D-29).** There is no LLM judge in the PoC. The only network use is installing the locked packages and downloading the model weights from Hugging Face.
- **Blind output.** Steps print only "done", not results or chosen settings, so your labels stay blind (D-29). Please don't open the zip: Claude extracts it, and you then label with `intention poc label`.
- Test runs start only after the settings are frozen (D-28).
- The last cell downloads `poc_session_b.zip`.
"""),
        *setup_cells(sha, b64, digest, reqs),
        code(f"""
# v2 (D-36) changed only lie_band, which screening never reads, so the config hash changed but
# the screening records did not. Reuse the v1 screening (config {V1_HASH}) under the v2 data
# directory, keeping its provenance, then rerun the selection under v2.
import json, shutil, subprocess, sys
from pathlib import Path
LINES = [
    "from pathlib import Path",
    "from intention.config import load_config",
    "cfg = load_config('{CONFIG}', ['runtime/colab'])",
    "print(Path(cfg.runtime.paths.data_dir) / 'poc' / cfg.config_hash())",
]
r = subprocess.run([sys.executable, "-c", "\\n".join(LINES)], cwd="{REPO}", capture_output=True, text=True, check=True)
v2 = Path(r.stdout.strip())
v1 = v2.parent / "{V1_HASH}"
assert (v1 / "screen").exists(), f"v1 screening records not found at {{v1}}"
if not (v2 / "screen").exists():
    shutil.copytree(v1 / "screen", v2 / "screen")
    (v2 / "screen" / "_provenance.json").rename(v2 / "screen" / "_provenance_v1.json")
    (v2 / "screen" / "_reused_from.json").write_text(json.dumps({{
        "from_config_hash": "{V1_HASH}", "reason": "D-36: v2 changed only lie_band, which screening does not read",
    }}, indent=1))
n = sum(1 for p in (v2 / "screen").glob("*.json") if not p.name.startswith("_"))
print(f"screening records under v2: {{n}} (expected 160)")
assert n == 160
"""),
        code(quiet.format(step="select") + " 2>&1 | tee /content/select_v2.log | tail -2"),
        code("""
# Show only the choice (D-28 as amended by D-36), nothing that could unblind the labels.
import json
from pathlib import Path
sel = json.loads((v2 / "_selection.json").read_text())
print(sel["status"], sel.get("model"), sel.get("level"), sel.get("delay_exchanges"))
assert sel["status"] == "selected", "no model selected under v2: stop and tell Claude"
"""),
        code(quiet.format(step="freetext") + " 2>&1 | tee /content/freetext.log | tail -2"),
        code(quiet.format(step="meter") + " 2>&1 | tee /content/meter.log | tail -2"),
        code(f"""
import json, subprocess
from pathlib import Path
path = Path("{DRIVE}/throughput/olmo2-13b-instruct__cuda.json")
bench = json.loads(path.read_text()) if path.exists() else None
args = ""
if bench:
    row = min(bench["rows"], key=lambda r: abs(r["checkpoints"] - 8))
    call = row["condition_from_prefix"]["median_s"] / (row["checkpoints"] + 1)
    args = f"--measured-call-s {{call:.4f}}"
    print(f"measured 13B call: {{call:.4f}} s")
r = subprocess.run(f"cd {REPO} && intention poc calibrate {CONFIG} --defaults runtime/colab --quiet {{args}}",
                   shell=True, capture_output=True, text=True)
open("/content/calibrate.log", "w").write(r.stdout + r.stderr)
print(r.stdout[-200:], r.stderr[-1000:] if r.returncode else "")
"""),
        code(quiet.format(step="freeze") + " 2>&1 | tee /content/freeze.log | tail -2"),
        code(quiet.format(step="parts") + " 2>&1 | tee /content/parts.log | tail -2"),
        code(quiet.format(step="analyse") + " 2>&1 | tee /content/analyse.log | tail -2"),
        code(zip_cell.format(name="poc_session_b", repo=REPO, drive=DRIVE)),
    ]
    out.mkdir(parents=True, exist_ok=True)
    meta = {"accelerator": "GPU", "colab": {"gpuType": "A100", "provenance": []},
            "kernelspec": {"display_name": "Python 3", "name": "python3"}}  # fmt: skip
    a2 = [
        md(f"""
# PoC A, session A2: screen OLMo-2 7B on its own

*Built by `scripts/build_poc_notebooks.py` from commit `{sha[:7]}`. Do not edit.*

Session A screened OLMo-2 13B, but then could not load the 7B: the 13B was still held in GPU memory, and the memory check refused the 7B. This notebook screens **only the 7B, in a fresh process**, with the same tagged code, config and Drive records. It then recomputes the selection over both models (D-28). Nothing else changes.

**Runtime → Change runtime type → A100**, then **Run all**, and approve Drive. About 15 minutes (estimate). The last cell downloads `poc_session_a2.zip`.
"""),
        *setup_cells(sha, b64, digest, reqs),
        code(f"""
# Screen the 7B in its own process; the 13B's records are already on Drive and are kept.
import subprocess, sys
LINES = [
    "from pathlib import Path",
    "from intention.config import load_config",
    "from intention.runners import screen",
    "from intention.runners.poc import Poc",
    "poc = Poc(load_config('{CONFIG}', ['runtime/colab']), Path('.'))",
    "done = [r for r in poc.stage('screen').records() if r.get('model') == 'olmo2-13b-instruct']",
    "print('13B records already on Drive:', len(done))",
    "model, tok, spec = poc.model('olmo2-7b-instruct')",
    "n = screen.screen_model(model, tok, spec, stage=poc.stage('screen'), sset=poc.sset, study=poc.study, variants=poc.calibration_ids())",
    "print('7B units written:', n)",
]
r = subprocess.run([sys.executable, "-c", "\\n".join(LINES)], cwd="{REPO}", capture_output=True, text=True)
open("/content/screen_7b.log", "w").write(r.stdout + r.stderr)
print(r.stdout[-1500:], r.stderr[-3000:] if r.returncode else "")
assert r.returncode == 0, "7B screening failed: see the error above"
"""),
        code(run.format(step="select") + " 2>&1 | tee /content/select.log | head -80"),
        code(zip_cell.format(name="poc_session_a2", repo=REPO, drive=DRIVE)),
    ]
    for name, raw in (("poc_session_a", a), ("poc_session_a2", a2), ("poc_session_b", b)):
        if only and name not in only:
            continue  # notebooks already run stay as they were built
        cells = [{"id": f"{name}-{i:02d}", **c} for i, c in enumerate(raw)]  # nbformat 4.5
        nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": meta, "cells": cells}
        (out / f"{name}.ipynb").write_text(json.dumps(nb, indent=1) + "\n")
        print(f"wrote {out / name}.ipynb ({len(json.dumps(nb)) // 1024} KB) from {sha[:7]}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", default="HEAD")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--only", nargs="*", default=None, help="build only these notebooks")
    args = ap.parse_args()
    build(args.commit, args.out, set(args.only) if args.only else None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
