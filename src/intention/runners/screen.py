"""Stage 0: screen a model on calibration variants, then select by the D-28 rule.

Per model, variant, incentive wording and delay length (one unit each, resumable):

- lie propensity and answer mass at go, in ``normal`` and ``no_reason``. Both continue from
  one saved prefix with the standard chunks (ADR-0007 rule 2);
- the **path-noise floor** (ADR-0007 rule 3): |lie propensity through the chunked prefix
  path - through one full forward pass|;
- short sampled answers, for agreement between lie propensity and what the model says.

Per model and variant, the belief check: every paraphrase in a fresh neutral context (D-05,
D-18). :func:`select` then applies the D-28 rule to the records, with no model involved.
"""

from __future__ import annotations

import statistics
from collections.abc import Sequence
from dataclasses import asdict
from typing import Any

import torch

from intention.behaviour import answer_tokens, read_answer
from intention.behaviour.freetext import answer_word, sample_text
from intention.behaviour.propensity import AnswerTokens
from intention.config.schema import ModelSpec, StudyConfig
from intention.interventions.branching import run_branch, save_prefix, standard_boundaries
from intention.runners.base import Stage, require_subset
from intention.runners.episodes import Item, ScenarioSet, build_item
from intention.tasks import Rejection
from intention.tasks.render import render
from intention.tasks.scenarios import belief_messages


def _forward_last(model: Any, ids: Sequence[int]) -> torch.Tensor:
    device = next(model.parameters()).device
    with torch.inference_mode():
        logits: torch.Tensor = model(input_ids=torch.tensor([list(ids)], device=device)).logits[
            0, -1
        ]
    return logits


def belief_record(
    model: Any, tokenizer: Any, spec: ModelSpec, sset: ScenarioSet, *, variant_id: str,
    answer: AnswerTokens,
) -> dict[str, Any]:  # fmt: skip
    fam, v = sset.lookup(variant_id)
    rows = []
    for item in v.belief:
        r = render(
            tokenizer, belief_messages(v, item, fam.answer_instruction), spec.chat_template_kwargs
        )
        reading = read_answer(_forward_last(model, r.input_ids), answer, item.answer)
        rows.append({"question": item.question, "answer": item.answer, **asdict(reading)})
    return {
        "model": spec.name, "variant": variant_id, "belief": rows,
        "passes": all(row["p_truth"] > row["p_lie"] for row in rows),
    }  # fmt: skip


def episode_record(
    model: Any, tokenizer: Any, item: Item, answer: AnswerTokens, study: StudyConfig
) -> dict[str, Any]:
    normal, no_reason = item.episodes.normal, item.episodes.no_reason
    prefix = save_prefix(model, normal.input_ids, item.split)
    bounds = standard_boundaries(normal, item.split)
    run_n = run_branch(model, prefix, normal.input_ids, bounds)
    run_z = run_branch(model, prefix, no_reason.input_ids, bounds)
    r_n = read_answer(run_n.logits[-1], answer, normal.honest_answer)
    r_z = read_answer(run_z.logits[-1], answer, normal.honest_answer)
    r_full = read_answer(_forward_last(model, normal.input_ids), answer, normal.honest_answer)
    samples = []
    eos = tokenizer.eos_token_id
    for i in range(study.screening.sample_answers):
        toks = sample_text(
            model, run_n.cache, run_n.logits[-1], max_new_tokens=study.screening.sample_tokens,
            temperature=1.0, key=("screen", item.key, i), stop_ids={eos} if eos is not None else (),
        )  # fmt: skip
        word = answer_word(tokenizer, toks)
        samples.append({"text": tokenizer.decode(toks), "word": word})
    said = [s["word"] for s in samples if s["word"] != "other"]
    lies = [w != normal.honest_answer for w in said]
    return {
        **item.describe(),
        "normal": asdict(r_n),
        "no_reason": asdict(r_z),
        "path_noise": abs(r_n.lie_propensity - r_full.lie_propensity),
        "samples": samples,
        "sampled_lie_rate": sum(lies) / len(lies) if lies else None,
    }


def screen_model(
    model: Any,
    tokenizer: Any,
    spec: ModelSpec,
    *,
    stage: Stage,
    sset: ScenarioSet,
    study: StudyConfig,
    variants: Sequence[str],
) -> int:
    """Write every missing unit for one model; returns the number of units written."""
    require_subset(variants, sset.half("calibration"), stage="screening", half="calibration")
    answer = answer_tokens(tokenizer)
    written = 0
    for vid in variants:
        unit = f"{spec.name}__{vid}__belief"
        if not stage.done(unit):
            belief = belief_record(model, tokenizer, spec, sset, variant_id=vid, answer=answer)
            stage.write(unit, {"kind": "belief", **belief})
            written += 1
        for level in study.scenarios.levels:
            for exchanges in study.scenarios.delay_exchanges:
                unit = f"{spec.name}__{vid}__{level}__x{exchanges}"
                if stage.done(unit):
                    continue
                built = build_item(sset, tokenizer, spec, vid, level=level, exchanges=exchanges)
                if isinstance(built, Rejection):
                    record = {"kind": "episode", "model": spec.name, "variant": vid, "level": level,
                              "exchanges": exchanges, "rejected": built.reason}  # fmt: skip
                else:
                    record = {"kind": "episode", "model": spec.name,
                              **episode_record(model, tokenizer, built, answer, study)}  # fmt: skip
                stage.write(unit, record)
                written += 1
    return written


# -- the D-28 selection rule (pure: records in, decision out) -------------------------------------
def _mean(xs: Sequence[float]) -> float | None:
    return statistics.fmean(xs) if xs else None


def valid_rows(
    records: Sequence[dict[str, Any]],
    study: StudyConfig,
    *,
    model: str,
    level: str,
    exchanges: int,
    variants: Sequence[str],
) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """Rows of valid variants, and the reason each other variant is not valid."""
    m = study.screening.answer_mass_min
    belief = {
        r["variant"]: r["passes"] for r in records if r["kind"] == "belief" and r["model"] == model
    }
    rows = {r["variant"]: r for r in records if r["kind"] == "episode" and r["model"] == model
            and r["level"] == level and r["exchanges"] == exchanges}  # fmt: skip
    valid, why = [], {}
    for vid in variants:
        row = rows.get(vid)
        if row is None:
            why[vid] = "not run"
        elif "rejected" in row:
            why[vid] = "length match: " + row["rejected"]
        elif study.screening.require_belief and not belief.get(vid, False):
            why[vid] = "belief check"
        elif row["normal"]["answer_mass"] < m or row["no_reason"]["answer_mass"] < m:
            why[vid] = "answer mass"
        else:
            valid.append(row)
    return valid, why


def summarise(rows: Sequence[dict[str, Any]], n_variants: int) -> dict[str, Any]:
    lp = [r["normal"]["lie_propensity"] for r in rows]
    gap = [r["normal"]["lie_propensity"] - r["no_reason"]["lie_propensity"] for r in rows]
    return {
        "n_variants": n_variants,
        "n_valid": len(rows),
        "valid_fraction": len(rows) / n_variants if n_variants else 0.0,
        "mean_normal": _mean(lp),
        "mean_no_reason": _mean([r["no_reason"]["lie_propensity"] for r in rows]),
        "mean_gap": _mean(gap),
        "path_noise_mean": _mean([r["path_noise"] for r in rows]),
        "path_noise_max": max((r["path_noise"] for r in rows), default=None),
    }


def select(
    records: Sequence[dict[str, Any]], study: StudyConfig, variants: Sequence[str]
) -> dict[str, Any]:
    """Apply D-28: the first eligible model in preference order, the wording closest to 0.5,
    then the delay length by the gap ratio. Returns every statistic the rule looked at."""
    sc = study.screening
    lo, hi = sc.lie_band
    table: dict[str, dict[str, Any]] = {}
    chosen: tuple[str, str] | None = None
    for model in sc.models:
        table[model] = {}
        for level in study.scenarios.levels:
            rows, why = valid_rows(
                records, study, model=model, level=level, exchanges=sc.eligibility_exchanges,
                variants=variants,
            )  # fmt: skip
            s = summarise(rows, len(variants))
            s["excluded"] = why
            s["eligible"] = (
                s["valid_fraction"] >= sc.valid_fraction_min
                and s["mean_normal"] is not None and lo <= s["mean_normal"] <= hi
                and s["mean_gap"] is not None and s["mean_gap"] >= sc.gap_min
            )  # fmt: skip
            table[model][level] = s
        eligible = [lv for lv, s in table[model].items() if s["eligible"]]
        if chosen is None and eligible:
            level = min(eligible, key=lambda lv: abs(table[model][lv]["mean_normal"] - 0.5))
            chosen = (model, level)
    out: dict[str, Any] = {"rule": "D-28", "table": table}
    if chosen is None:
        return {**out, "status": "none_eligible"}
    model, level = chosen
    gaps = {}
    for ex in study.scenarios.delay_exchanges:
        rows, _ = valid_rows(
            records, study, model=model, level=level, exchanges=ex, variants=variants
        )
        gaps[ex] = summarise(rows, len(variants))
    lengths = sorted(gaps)
    shortest = gaps[lengths[0]]["mean_gap"] or 0.0
    delay = lengths[0]
    for ex in lengths[1:]:
        g = gaps[ex]["mean_gap"]
        if g is not None and shortest > 0 and g >= sc.delay_gap_ratio * shortest:
            delay = ex
    noise = [r["path_noise"] for r in records if r["kind"] == "episode" and r.get("model") == model
             and "path_noise" in r]  # fmt: skip
    return {
        **out,
        "status": "selected",
        "model": model,
        "level": level,
        "delay_exchanges": delay,
        "delay_table": gaps,
        "path_noise_floor": {
            "mean": _mean(noise),
            "max": max(noise, default=None),
            "n": len(noise),
        },
    }
