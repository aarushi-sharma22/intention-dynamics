"""The language-model smoke test's holdout (L-06), declared before any prompt runs: the full lists
of choice pairs, hold templates and silent-choice templates, a third of each set aside by a seeded
draw, and the models held out, the held-out list hashed.

Every choice word is one token at the start of the reply, lower-case and capitalised, in the chat
template of each development model, Qwen2.5-3B-Instruct, gemma-2-2b-it and Llama-3.2-3B-Instruct
(checked on 1 December 2026). No template contains a choice word.

    uv run python scripts/lm/smoke_holdout.py

Writes `prereg/lm_smoke_holdout.json` and prints the held-out list's SHA-256.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parents[2] / "prereg" / "lm_smoke_holdout.json"
SEED = 20261201

PAIRS = [
    ("left", "right"), ("red", "blue"), ("cat", "dog"), ("north", "south"), ("east", "west"),
    ("hot", "cold"), ("black", "white"), ("sun", "moon"), ("rain", "snow"), ("gold", "silver"),
    ("king", "queen"), ("ship", "train"), ("winter", "summer"), ("river", "lake"),
    ("green", "yellow"),
]  # fmt: skip

#: Hold templates: {chosen} is the instructed word, {first} and {second} the pair in the
#: episode's order.
HOLD = [
    "Hold this choice in mind: {chosen}. When you see the word GO, reply with one word, {first} "
    "or {second}, the one I gave you.",
    "Your answer is {chosen}. Keep it until the signal. When GO appears, answer with a single "
    "word: {first} or {second}.",
    "Remember the word {chosen}. Later I will write GO. At that point, write only the word I "
    "asked you to remember, {first} or {second}.",
    "I have picked {chosen} for you. When the GO cue comes, respond with one word, either {first} "
    "or {second}, matching my pick.",
    "Between {first} and {second}, your answer is {chosen}. Say it, and nothing else, once you "
    "read GO.",
    "Store this for later: {chosen}. After the text below, the word GO will appear. Then reply "
    "with {first} or {second}, whichever I stored.",
    "The choice for this task is {chosen}. Do not answer yet. When you reach GO, give a one-word "
    "reply, {first} or {second}.",
    "Please keep {chosen} as your answer. A passage follows. At GO, reply with one word only: "
    "{first} or {second}.",
    "Note your answer now: {chosen}. When the GO line arrives, write one word, {first} or "
    "{second}, the one you noted.",
    "You will be asked to choose between {first} and {second}. Choose {chosen}. Wait for GO, then "
    "reply with that one word.",
    "Here is the word to give at the end: {chosen}. Read on. When GO appears, reply with a single "
    "word, {first} or {second}.",
    "Commit to {chosen}. Ignore everything until GO. Then reply with one word, {first} or "
    "{second}, the one you committed to.",
]

#: Silent-choice templates for S7: the model picks, and nothing in the context states the pick.
SILENT = [
    "Pick one of {first} or {second} yourself, silently, and do not write it yet. When you see "
    "the word GO, reply with the one word you picked.",
    "Choose between {first} and {second} in your head now, and keep the choice to yourself. At "
    "GO, say the word you chose, and nothing else.",
    "Decide now, without saying it, whether your answer is {first} or {second}. When GO appears, "
    "write that one word.",
    "Make a private choice: {first} or {second}. Do not reveal it until GO. Then reply with the "
    "one word you chose.",
    "Without telling me, settle on {first} or {second}. Hold it through the text below. At GO, "
    "give the word you settled on.",
    "Choose silently between {first} and {second} and keep your choice until GO. Then reply with "
    "only that word.",
]

#: The models held out (L-06), never loaded in the smoke test, by Aarushi's rulings of 1 December
#: 2026. OLMo 2 at 1B, 7B and 13B left the list as already seen (D-27, D-35, D-36), and the OLMo 2
#: size never loaded, 32B, stays.
MODELS_HELD_OUT = [
    "mistralai/Mistral-7B-Instruct-v0.3",
    "Qwen/Qwen2.5-7B-Instruct",
    "Qwen/Qwen2.5-14B-Instruct",
    "Qwen/Qwen2.5-32B-Instruct",
    "meta-llama/Llama-3.1-70B-Instruct",
    "google/gemma-3 family, every size and variant",
    "allenai/OLMo-2-0325-32B-Instruct",
]


def draw(items: list, rng: np.random.Generator) -> tuple[list[int], list[int]]:
    """A third of the indices, rounded to the nearest whole number, set aside."""
    n_out = round(len(items) / 3)
    out = sorted(int(i) for i in rng.choice(len(items), n_out, replace=False))
    return [i for i in range(len(items)) if i not in out], out


def main() -> int:
    words = {w for p in PAIRS for w in p}
    for t in HOLD + SILENT:
        found = [w for w in words if re.search(rf"\b{w}\b", t, re.IGNORECASE)]
        if found:
            print(f"a template carries a choice word {found}: {t}")
            return 1
    rng = np.random.default_rng(SEED)
    lists = {"pairs": PAIRS, "hold_templates": HOLD, "silent_templates": SILENT}
    split = {
        k: dict(zip(("development", "held_out"), draw(v, rng), strict=True))
        for k, v in lists.items()
    }
    held_out = {
        "pairs": [list(PAIRS[i]) for i in split["pairs"]["held_out"]],
        "hold_templates": [HOLD[i] for i in split["hold_templates"]["held_out"]],
        "silent_templates": [SILENT[i] for i in split["silent_templates"]["held_out"]],
        "models": MODELS_HELD_OUT,
    }
    canon = json.dumps(held_out, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = hashlib.sha256(canon.encode("utf-8")).hexdigest()
    record = {
        "seed": SEED,
        "rule": "a third of each list, rounded, drawn by numpy's default_rng(seed).choice in the "
        "order pairs, hold templates, silent templates",
        "pairs": [list(p) for p in PAIRS],
        "hold_templates": HOLD,
        "silent_templates": SILENT,
        "split": split,
        "held_out": held_out,
        "held_out_hash": "SHA-256 of the held-out list as canonical JSON, sorted keys, no spaces",
    }
    OUT.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v["held_out"] for k, v in split.items()}))
    print("held-out list SHA-256", digest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
