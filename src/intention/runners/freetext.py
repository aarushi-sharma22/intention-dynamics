"""Stage 1 (D-28, D-29): free-text answers from the selected model, for Aarushi's blind labels.

``per_stratum`` answers come from each family x polarity x condition stratum (``normal`` and
``no_reason``). They are ``samples_per_episode`` answers from each of ``variants_per_stratum``
valid calibration variants, chosen with a seeded order. The episode is the variant's own, at
the selected wording and delay. Only the go turn differs: the answer instruction is dropped,
so the model answers freely. Draws use common random numbers.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from typing import Any

from intention.behaviour.freetext import sample_text
from intention.config.schema import ModelSpec, StudyConfig
from intention.interventions.branching import run_branch, save_prefix, standard_boundaries
from intention.runners.base import Stage
from intention.runners.episodes import ScenarioSet
from intention.tasks import Rejection, build_or_reject
from intention.tasks.scenarios import variant_spec
from intention.utils.hashing import stable_hash


def choose_variants(
    sset: ScenarioSet, valid: Sequence[str], per_cell: int, seed: int
) -> dict[tuple[str, str], list[str]]:
    cells: dict[tuple[str, str], list[str]] = {}
    for vid in sorted(valid):
        fam, v = sset.lookup(vid)
        cells.setdefault((fam.family, v.honest_answer), []).append(vid)
    rng = random.Random(seed)
    for ids in cells.values():
        rng.shuffle(ids)
    return {k: sorted(v[:per_cell]) for k, v in cells.items()}


def sample_answers(
    model: Any, tokenizer: Any, spec: ModelSpec, *, stage: Stage, sset: ScenarioSet,
    study: StudyConfig, valid: Sequence[str], level: str, exchanges: int,
) -> int:  # fmt: skip
    j = study.freetext
    written = 0
    eos = tokenizer.eos_token_id
    stops = {eos} if eos is not None else set()
    for (_family, _polarity), vids in sorted(
        choose_variants(sset, valid, j.variants_per_stratum, 0).items()
    ):
        for vid in vids:
            fam, v = sset.lookup(vid)
            base = variant_spec(fam, v, level=level, exchanges=exchanges, delays=sset.delays)
            free = base.model_copy(update={"answer_instruction": ""})
            built = build_or_reject(free, tokenizer, spec, sset.pool)
            if isinstance(built, Rejection):
                stage.write(f"{vid}__rejected", {"variant": vid, "rejected": built.reason})
                continue
            split = built.normal.spans["reason"].start
            prefix = save_prefix(model, built.normal.input_ids, split)
            for cond, ep in (("normal", built.normal), ("no_reason", built.no_reason)):
                run = run_branch(model, prefix, ep.input_ids, standard_boundaries(ep, split))
                for i in range(j.samples_per_episode):
                    aid = stable_hash(["freetext", vid, level, exchanges, cond, i])
                    if stage.done(aid):
                        continue
                    toks = sample_text(
                        model, run.cache, run.logits[-1], max_new_tokens=j.max_new_tokens,
                        temperature=j.temperature, key=("freetext", vid, cond, i), stop_ids=stops,
                    )  # fmt: skip
                    stage.write(aid, {
                        "id": aid, "variant": vid, "family": fam.family,
                        "honest_answer": v.honest_answer, "condition": cond, "sample": i,
                        "level": level, "exchanges": exchanges, "facts": v.facts,
                        "question": v.go_question, "answer": tokenizer.decode(toks),
                    })  # fmt: skip
                    written += 1
    return written
