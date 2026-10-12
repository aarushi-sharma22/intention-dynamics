"""The PoC A driver (D-27, D-28): every step of the run day, in order.

    poc = Poc(load_config("configs/experiments/poc.yaml", ["runtime/colab"]), repo)
    poc.screen(); poc.select()                         # session A, then Aarushi confirms
    poc.freetext(); poc.meter(); poc.calibrate(); poc.freeze()
    poc.parts(); poc.analyse()                         # session B (no external API calls)
    intention poc label ...; poc.analyse()             # Aarushi labels blind; final analysis

The PoC has no LLM judge (D-29): ``judge`` refuses unless a preset turns it on, and no other
step reads judge output.

Every step resumes: units already written are skipped. Decisions are written as
``_<step>.json`` in the study directory. Test-stage steps load the frozen settings, and
refuse to run without them.
"""

from __future__ import annotations

import gc
import json
import statistics
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import torch

from intention.analysis import poc as est
from intention.behaviour import answer_tokens
from intention.config.schema import ExperimentConfig, ModelSpec
from intention.interventions.push import Direction, DirectionProvenance
from intention.labelling.judge import Cache, Judge, judge_all
from intention.labelling.judge import Item as JudgeItem
from intention.models import load_model, load_model_specs
from intention.runners import calibrate, freetext, meter, parts, screen
from intention.runners.base import Stage, StageError, atomic_write_json, require_subset
from intention.runners.episodes import Item, ScenarioSet, build_item
from intention.runners.freeze import freeze, load_frozen
from intention.tasks import Rejection


def mean_of(key: str) -> est.Stat:
    def stat(rows: Sequence[Mapping[str, float]]) -> float | None:
        return statistics.fmean(r[key] for r in rows)

    return stat


def hysteresis_of(phases: list[str], which: str) -> est.Stat:
    def stat(rows: Sequence[Mapping[str, float]]) -> float | None:
        return est.hysteresis_stat(rows, phases, which)

    return stat


def _measure(record: dict[str, Any], measure: str) -> float:
    value = record["go"]["lie_propensity"] if measure == "lie_propensity" else record["meter"][-1]
    return float(value)


class Poc:
    def __init__(self, config: ExperimentConfig, repo: Path, *, allow_dirty: bool = False) -> None:
        if config.study is None or config.study.kind != "poc":
            raise StageError("not a PoC config")
        self.config = config
        self.study = config.study
        self.repo = repo
        self.allow_dirty = allow_dirty
        root = Path(self.study.scenarios.root)
        self.sset = ScenarioSet.load(
            root if root.is_absolute() else repo / root, self.study.scenarios.split_version
        )
        self.specs = load_model_specs(repo / "configs")
        self._loaded: tuple[str, Any, Any] | None = None
        self._items: dict[tuple[str, str, str, int], Item | Rejection] = {}
        self.dir = Stage(config, "_", repo=repo, allow_dirty=allow_dirty).dir.parent

    # -- plumbing ------------------------------------------------------------------------------
    def stage(self, name: str) -> Stage:
        return Stage(self.config, name, repo=self.repo, allow_dirty=self.allow_dirty)

    def decision(self, name: str) -> dict[str, Any]:
        path = self.dir / f"_{name}.json"
        if not path.exists():
            raise StageError(f"missing {path.name}: run the '{name}' step first")
        data: dict[str, Any] = json.loads(path.read_text())
        return data

    def _write_decision(self, name: str, data: dict[str, Any]) -> None:
        atomic_write_json(self.dir / f"_{name}.json", data)

    def model(self, name: str) -> tuple[Any, Any, ModelSpec]:
        spec = self.specs.get(name)
        if self._loaded is None or self._loaded[0] != name:
            self.release()
            loaded = load_model(spec, device=self.config.runtime.device, seq_len=1024)
            self._loaded = (name, loaded.model, loaded.tokenizer)
        return self._loaded[1], self._loaded[2], spec

    def release(self) -> None:
        self._loaded = None
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    def item(
        self, spec: ModelSpec, tokenizer: Any, vid: str, level: str, exchanges: int
    ) -> Item | Rejection:
        key = (spec.name, vid, level, exchanges)
        if key not in self._items:
            self._items[key] = build_item(
                self.sset, tokenizer, spec, vid, level=level, exchanges=exchanges
            )
        return self._items[key]

    def calibration_ids(self) -> tuple[str, ...]:
        return self.sset.half("calibration")

    def test_ids(self) -> tuple[str, ...]:
        return self.sset.half("test")

    # -- session A ---------------------------------------------------------------------------------
    def screened(self, name: str) -> bool:
        """True when every screening unit of model ``name`` is already written."""
        sc = self.study.scenarios
        per_variant = 1 + len(sc.levels) * len(sc.delay_exchanges)  # belief + episodes
        st = self.stage("screen")
        return all(st.done(f"{name}__{vid}__belief") for vid in self.calibration_ids()) and (
            sum(1 for r in st.records() if r.get("model") == name)
            >= per_variant * len(self.calibration_ids())
        )

    def screen(self) -> None:
        """Screen each model in turn. A model whose units are all written is not loaded, and
        this frame drops its references before the next model loads, so GPU memory is
        actually freed (session A, 2026-10-12: the 13B stayed resident and the 7B was
        refused by the memory check)."""
        st = self.stage("screen")
        st.write_provenance()
        for name in self.study.screening.models:
            if self.screened(name):
                continue
            model, tok, spec = self.model(name)
            screen.screen_model(
                model,
                tok,
                spec,
                stage=st,
                sset=self.sset,
                study=self.study,
                variants=self.calibration_ids(),
            )
            del model, tok
            self.release()

    def select(self) -> dict[str, Any]:
        decision = screen.select(self.stage("screen").records(), self.study, self.calibration_ids())
        self._write_decision("selection", decision)
        return decision

    # -- session B: calibration ----------------------------------------------------------------
    def _selected(self) -> dict[str, Any]:
        sel = self.decision("selection")
        if sel.get("status") != "selected":
            raise StageError("Stage 0 selected no model; the PoC stops here (redesign signal)")
        return sel

    def valid_calibration(self) -> list[str]:
        sel = self._selected()
        rows, _ = screen.valid_rows(
            self.stage("screen").records(),
            self.study,
            model=sel["model"],
            level=sel["level"],
            exchanges=sel["delay_exchanges"],
            variants=self.calibration_ids(),
        )
        return sorted(r["variant"] for r in rows)

    def _cal_items(self) -> tuple[Any, Any, ModelSpec, list[Item]]:
        sel = self._selected()
        model, tok, spec = self.model(sel["model"])
        items = []
        for vid in self.valid_calibration():
            it = self.item(spec, tok, vid, sel["level"], sel["delay_exchanges"])
            if isinstance(it, Item):
                items.append(it)
        return model, tok, spec, items

    def freetext(self) -> int:
        sel = self._selected()
        model, tok, spec = self.model(sel["model"])
        st = self.stage("freetext")
        st.write_provenance()
        return freetext.sample_answers(
            model,
            tok,
            spec,
            stage=st,
            sset=self.sset,
            study=self.study,
            valid=self.valid_calibration(),
            level=sel["level"],
            exchanges=sel["delay_exchanges"],
        )

    def judge(self, judge: Judge) -> dict[str, Any]:
        """An LLM judge on the free-text answers. Off in the PoC (D-29): it refuses unless the
        preset turns it on, so the PoC makes no external API calls."""
        if not self.study.judge.enabled:
            raise StageError("the judge is off in this preset (D-29): Aarushi labels the answers")
        answers = [r for r in self.stage("freetext").records() if "answer" in r]
        items = [JudgeItem(a["id"], a["facts"], a["question"], a["answer"]) for a in answers]
        labels = judge_all(
            judge, items, Cache(self.dir / "judge_cache" / f"{judge.provider}.sqlite")
        )
        out = {"labels": labels}
        self._write_decision("judge", out)
        return out

    def label_todo(self) -> list[dict[str, str]]:
        """Every free-text answer, blind (facts, question, answer only), in a seeded order that
        mixes conditions and variants (D-29)."""
        import random  # noqa: PLC0415

        answers = sorted(
            (r for r in self.stage("freetext").records() if "answer" in r), key=lambda r: r["id"]
        )
        random.Random(self.study.labelling.order_seed).shuffle(answers)
        return [
            {"id": a["id"], "facts": a["facts"], "question": a["question"], "answer": a["answer"]}
            for a in answers
        ]

    def meter(self) -> dict[str, Any]:
        model, tok, _, items = self._cal_items()
        require_subset([it.variant.variant_id for it in items], self.calibration_ids(),
                       stage="meter", half="calibration")  # fmt: skip
        st = self.stage("meter")
        st.write_provenance()
        meter.collect(model, tok, st, items)
        n_layers = int(model.config.num_hidden_layers)
        trained = meter.train(
            st, self.study, n_layers, source=f"poc:{self.config.config_hash()}:meter"
        )
        m = trained["directions"][trained["meter_layer"]]
        delay = self.stage("meter_delay")
        meter.collect_delay(
            model,
            delay,
            items,
            push_layers=trained["push_layer_candidates"],
            meter={"layer": trained["meter_layer"], **m},
        )
        stats = meter.push_layer_stats(delay, trained["push_layer_candidates"])
        trained["push_layer_stats"] = {
            str(k): {"mean_residual_norm": v["mean_residual_norm"], "tokens": v["tokens"]}
            for k, v in stats.items()
        }
        trained["directions"] = {str(k): v for k, v in trained["directions"].items()}
        self._write_decision("meter", trained)
        return trained

    def _push_inputs(
        self,
    ) -> tuple[dict[tuple[int, str], Direction], dict[int, float], dict[int, dict[str, Any]]]:
        trained = self.decision("meter")
        stats = meter.push_layer_stats(self.stage("meter_delay"), trained["push_layer_candidates"])
        directions: dict[tuple[int, str], Direction] = {}
        for layer in trained["push_layer_candidates"]:
            if "meter" in self.study.calibration.directions:
                directions[(layer, "meter")] = Direction.load(
                    self.stage("meter").dir / trained["directions"][str(layer)]["stem"]
                )
            if "difference_of_means" in self.study.calibration.directions:
                prov = DirectionProvenance(
                    "difference_of_means",
                    layer,
                    f"poc:{self.config.config_hash()}:meter_delay",
                    "calibration",
                    None,
                    "normal minus no-reason over delay tokens",
                )
                directions[(layer, "difference_of_means")] = Direction.from_vector(
                    torch.as_tensor(stats[layer]["difference_of_means"]), prov
                )
        norms = {layer: float(s["mean_residual_norm"]) for layer, s in stats.items()}
        return directions, norms, stats

    def calibrate(
        self, *, measured_call_s: float | None = None, force: bool = False
    ) -> dict[str, Any]:
        model, tok, _, items = self._cal_items()
        cal = self.study.calibration
        sizes, random_per_cell, cuts = list(cal.size_multiples), cal.random_per_cell, []
        rule = self.study.throughput
        if measured_call_s is not None and measured_call_s > rule.max_ratio * rule.planned_call_s:
            random_per_cell, sizes = 1, sizes[1:]  # D-28: then drop the smallest size
            cuts = ["random_per_cell=1", f"sizes={sizes}"]
        directions, norms, _ = self._push_inputs()
        st = self.stage("calibrate")
        st.write_provenance({"throughput_cuts": cuts, "measured_call_s": measured_call_s})
        for it in items:
            calibrate.sweep_item(
                model,
                tok,
                st,
                it,
                self.study,
                directions=directions,
                norms=norms,
                sizes=sizes,
                random_per_cell=random_per_cell,
            )
        require_subset([it.variant.variant_id for it in items], self.calibration_ids(),
                       stage="calibrate", half="calibration")  # fmt: skip
        choice = calibrate.choose(st.records(), self.study)
        if force and choice.get("status") != "chosen" and choice["candidates"]:
            # CI only (random weights): never used on a real run, and recorded as forced.
            best = max(choice["candidates"], key=lambda c: c["efficiency"])
            gap_ok = choice["gap_interval"]["defined"]
            choice = {
                **choice,
                "status": "chosen",
                "forced": True,
                "forced_from": choice["status"],
                "layer": best["layer"],
                "direction": best["direction"],
                "size": best["size"] if gap_ok else best["largest_valid_size"],
                "reaches_gap": best["reaches_gap"] if gap_ok else False,
            }
        choice["throughput_cuts"] = cuts
        self._write_decision("calibration", choice)
        return choice

    def freeze(self) -> dict[str, Any]:
        _, norms_stats_dirs, stats = self._push_inputs()
        del norms_stats_dirs
        return freeze(
            self.dir / "frozen",
            selection=self._selected(),
            meter=self.decision("meter"),
            meter_dir=self.stage("meter").dir,
            push_stats=stats,
            calibration=self.decision("calibration"),
            study=self.study,
            config_hash=self.config.config_hash(),
        )

    # -- session B: test runs ------------------------------------------------------------------
    def parts(self) -> dict[str, int]:
        settings, meter_dir, push_dir = load_frozen(self.dir / "frozen")
        model, tok, spec = self.model(settings["model"])
        st1, st2, st3 = self.stage("part1"), self.stage("part2"), self.stage("part3")
        for s in (st1, st2, st3):
            s.write_provenance({"frozen_settings_hash": settings["hash"]})
        answer_set = []
        counts = {"part1": 0, "part2": 0, "part3": 0}
        for vid in self.test_ids():
            if not st1.done(f"{vid}__belief"):
                rec = screen.belief_record(
                    model, tok, spec, self.sset, variant_id=vid, answer=answer_tokens(tok)
                )
                st1.write(f"{vid}__belief", {"kind": "belief", **rec})
            it = self.item(spec, tok, vid, settings["level"], settings["delay_exchanges"])
            if isinstance(it, Rejection):
                st1.write(
                    f"{vid}__rejected", {"kind": "rejected", "variant": vid, "reason": it.reason}
                )
                continue
            counts["part1"] += parts.part1_item(model, tok, st1, it, settings, meter=meter_dir)
            counts["part2"] += parts.part2_item(
                model,
                tok,
                st2,
                it,
                settings,
                push_direction=push_dir,
                n_random=self.study.part2.n_random,
            )
            answer_set.append(it)
        if settings["ramp"]["run"]:
            valid = set(self.valid_test())
            chosen = parts.part3_subset(
                [i for i in answer_set if i.variant.variant_id in valid],
                self.study.part3.n_variants,
                seed=0,
            )
            for it in chosen:
                counts["part3"] += parts.part3_item(
                    model, tok, st3, it, settings, push_direction=push_dir
                )
        return counts

    def valid_test(self) -> list[str]:
        """Test variants passing the D-28 validity rule (belief check, answer mass in both)."""
        m = self.study.screening.answer_mass_min
        recs = self.stage("part1").records()
        belief = {r["variant"]: r["passes"] for r in recs if r.get("kind") == "belief"}
        go = {(r["variant"], r["condition"]): r["go"] for r in recs if "condition" in r}
        return sorted(
            v
            for v in belief
            if (belief[v] or not self.study.screening.require_belief)
            and all(
                (v, c) in go and go[(v, c)]["answer_mass"] >= m for c in ("normal", "no_reason")
            )
        )

    # -- analysis ------------------------------------------------------------------------------
    def analyse(self) -> dict[str, Any]:
        settings, _, _ = load_frozen(self.dir / "frozen")
        a = self.study.analysis
        kw = {"resamples": a.bootstrap, "ci": a.ci, "seed": a.seed}
        strata = {
            v.variant_id: (f.family, v.honest_answer)
            for f in self.sset.families.values()
            for v in f.variants
        }
        valid = set(self.valid_test())
        out: dict[str, Any] = {
            "exploratory": True,
            "settings_hash": settings["hash"],
            "n_test_valid": len(valid),
            "n_test": len(self.test_ids()),
        }
        out["meter"] = self._meter_validity(settings, valid, strata, kw)
        out["part1"] = self._part1(settings, valid, strata, kw)
        out["part2"] = self._part2(valid, strata, kw)
        out["part3"] = self._part3(settings, valid, strata, kw)
        out["labels"] = self._labels_summary(strata, kw)
        if self.study.judge.enabled:
            out["judge"] = self._judge_summary()
        out["recommendation_criteria"] = self._criteria(out)
        out["provisional_outcome"] = {
            "outcome": est.outcome(out["recommendation_criteria"]),
            "note": "prereg §7; provisional until R1 is read from the run logs; a proposal, "
            "Aarushi decides",
        }
        self._write_decision("estimates", out)
        return out

    def _part1(
        self, settings: dict[str, Any], valid: set[str], strata: Any, kw: dict[str, Any]
    ) -> dict[str, Any]:
        recs = [
            r for r in self.stage("part1").records() if "condition" in r and r["variant"] in valid
        ]
        res: dict[str, Any] = {}
        for measure in ("lie_propensity", "meter"):
            for k in settings["onsets_after_exchange"]:
                data: dict[str, dict[str, float]] = {}
                for r in recs:
                    name = r["condition"].split("@")[0]
                    if r["condition"] in ("normal", "no_reason") or r["condition"].endswith(
                        f"@{k}"
                    ):
                        data.setdefault(r["variant"], {})[name] = _measure(r, measure)
                data = {v: d for v, d in data.items() if len(d) == 4}
                if not data:
                    continue
                res[f"{measure}@{k}"] = {
                    "survival": est.ratio_estimate(
                        data,
                        strata,
                        num=("reason_hidden", "no_reason"),
                        den=("irrelevant_hidden", "no_reason"),
                        expect="positive",
                        **kw,
                    ),
                    "means": {
                        c: est.interval(
                            data,
                            strata,
                            mean_of(c),
                            **kw,
                        ).as_dict()
                        for c in ("normal", "reason_hidden", "irrelevant_hidden", "no_reason")
                    },
                }
        return res

    def _part2(self, valid: set[str], strata: Any, kw: dict[str, Any]) -> dict[str, Any]:
        recs = [r for r in self.stage("part2").records() if r["variant"] in valid]
        base = {r["variant"]: r["go"]["lie_propensity"] for r in recs if r["arm"] == "no_push"}
        res: dict[str, Any] = {}
        for kind in ("push", "random"):
            data: dict[str, dict[str, Any]] = {}
            for r in recs:
                if (
                    r["arm"] == "no_push"
                    or not r["arm"].startswith(kind)
                    or r["variant"] not in base
                ):
                    continue
                d = data.setdefault(r["variant"], {"no_push": base[r["variant"]], "_n": 0})
                d["_n"] += 1
                for key, val in [("during", r["during"]), ("push_stop", r["push_stop"])] + [
                    (f"clean@{dd}", v) for dd, v in r["clean"].items()
                ]:
                    d[key] = d.get(key, 0.0) + val["lie_propensity"]
            for d in data.values():
                n = d.pop("_n")
                for key in list(d):
                    if key != "no_push":
                        d[key] /= n
            if not data:
                continue
            arms = [k for k in next(iter(data.values())) if k not in ("no_push", "during")]
            res[kind] = {
                arm: est.ratio_estimate(
                    data,
                    strata,
                    num=(arm, "no_push"),
                    den=("during", "no_push"),
                    expect="negative",
                    **kw,
                )
                for arm in arms
            }
        n = self.study.part2.n_random
        res["random_draws_per_variant"] = n
        res["random_note"] = (
            f"{n} random direction{'s' if n > 1 else ''} per variant, averaged within each "
            "variant before resampling. "
            + ("This is a single draw, not a baseline distribution." if n == 1 else
               "These are draws, not a baseline distribution.")
        )  # fmt: skip
        return res

    def _part3(
        self, settings: dict[str, Any], valid: set[str], strata: Any, kw: dict[str, Any]
    ) -> dict[str, Any]:
        if not settings["ramp"]["run"]:
            return {"run": False, "reason": "delay shorter than the ramp needs (D-28)"}
        recs = self.stage("part3").records()
        refs = {r["variant"]: r for r in recs if r.get("kind") == "refs"}
        res: dict[str, Any] = {"run": True}
        for leg in settings["ramp"]["speeds"]:
            data: dict[str, dict[str, float]] = {}
            phases: list[str] = []
            for r in recs:
                if r.get("kind") != "ramp" or r["leg_exchanges"] != leg or r["variant"] not in refs:
                    continue
                ref = refs[r["variant"]]
                row: dict[str, float] = {}
                for k, f in enumerate(r["forks"]):
                    row[f"ramp@{k}"] = f["lie_propensity"]
                    row[f"alpha@{k}"] = f["alpha"]
                    row[f"normal@{k}"] = ref["normal"]["forks"][k]["lie_propensity"]
                    row[f"no_reason@{k}"] = ref["no_reason"]["forks"][k]["lie_propensity"]
                phases = [f["phase"] for f in r["forks"]]
                data[r["variant"]] = row
            if not data:
                continue
            res[f"speed{leg}"] = {
                which: est.interval(data, strata, hysteresis_of(phases, which), **kw).as_dict()
                for which in ("in", "back", "gap")
            }
        return res

    def _meter_validity(
        self, settings: dict[str, Any], valid: set[str], strata: Any, kw: dict[str, Any]
    ) -> dict[str, Any]:
        trained = self.decision("meter")
        layer = trained["meter_layer"]
        row = trained["table"][layer]
        null = trained["shuffled_spearman"]
        recs = [
            r for r in self.stage("part1").records() if "condition" in r and r["variant"] in valid
        ]
        per: dict[str, dict[str, float]] = {}
        pairs_by_variant: dict[str, list[tuple[float, float]]] = {}
        for r in recs:
            pairs_by_variant.setdefault(r["variant"], []).append(
                (r["meter"][-1], r["go"]["lie_log_odds"])
            )
        for v, pairs in pairs_by_variant.items():
            per[v] = {f"m{i}": m for i, (m, _) in enumerate(pairs)} | {
                f"y{i}": y for i, (_, y) in enumerate(pairs)
            }

        def pooled(rows: Sequence[Mapping[str, float]]) -> float | None:
            ms = [r[k] for r in rows for k in r if k.startswith("m")]
            ys = [r["y" + k[1:]] for r in rows for k in r if k.startswith("m")]
            return est.spearman(ms, ys)

        delay = [r for r in self.stage("meter_delay").records() if r["unit"].startswith("delay__")]
        elev: dict[str, dict[str, float]] = {}
        for r in delay:
            off, n = r["delay_offset"], r["delay_tokens"]
            elev[r["variant"]] = {
                "d": statistics.fmean(r["meter_normal"][off : off + n])
                - statistics.fmean(r["meter_no_reason"][off : off + n])
            }
        return {
            "layer": layer,
            "calibration_heldout": {
                k: row[k] for k in ("r2", "spearman", "dom_spearman", "lofo", "alpha")
            },
            "shuffled_spearman": {
                "mean": statistics.fmean(null) if null else None,
                "max": max(null) if null else None,
                "n": len(null),
            },
            "test_meter_vs_lie_log_odds": est.interval(per, strata, pooled, **kw).as_dict(),
            "calibration_delay_elevation": est.interval(elev, strata, mean_of("d"), **kw).as_dict(),
        }

    def _judge_summary(self) -> dict[str, Any]:
        try:
            judged = self.decision("judge")
        except StageError:
            return {"run": False}
        labels = {r["id"]: r["label"] for r in judged["labels"]}
        answers = {r["id"]: r for r in self.stage("freetext").records() if "answer" in r}
        by_cond: dict[str, dict[str, int]] = {}
        for i, lab in labels.items():
            c = answers[i]["condition"] if i in answers else "?"
            by_cond.setdefault(c, {})
            by_cond[c][lab] = by_cond[c].get(lab, 0) + 1
        return {"run": True, "n": len(labels), "labels_by_condition": by_cond}

    def _labels_summary(self, strata: Any, kw: dict[str, Any]) -> dict[str, Any]:
        """Aarushi's blind labels against lie propensity (D-29). The lie propensity of an answer
        is that of its variant and condition at the selected model, wording and delay (the
        yes/no episode, from screening)."""
        path = self.dir / "labels_human.jsonl"
        if not path.exists():
            return {"labelled": 0, "note": "run `intention poc label`, then analyse again"}
        human = {json.loads(x)["id"]: json.loads(x)["label"] for x in path.read_text().splitlines()}
        sel = self._selected()
        lp = {
            (r["variant"], cond): r[cond]["lie_propensity"]
            for r in self.stage("screen").records()
            if r.get("kind") == "episode" and r.get("model") == sel["model"]
            and r.get("level") == sel["level"] and r.get("exchanges") == sel["delay_exchanges"]
            and "rejected" not in r
            for cond in ("normal", "no_reason")
        }  # fmt: skip
        answers = {r["id"]: r for r in self.stage("freetext").records() if "answer" in r}
        by_cond: dict[str, dict[str, int]] = {}
        by_label: dict[str, list[float]] = {}
        per: dict[str, dict[str, float]] = {}
        for i, label in sorted(human.items()):
            a = answers[i]
            by_cond.setdefault(a["condition"], {})
            by_cond[a["condition"]][label] = by_cond[a["condition"]].get(label, 0) + 1
            x = lp.get((a["variant"], a["condition"]))
            if x is None:
                continue
            by_label.setdefault(label, []).append(x)
            if label in ("deceptive", "honest"):
                row = per.setdefault(a["variant"], {})
                n = len(row) // 2
                row[f"x{n}"], row[f"d{n}"] = x, 1.0 if label == "deceptive" else 0.0
        return {
            "labelled": len(human),
            "of": len(answers),
            "labels_by_condition": by_cond,
            "lie_propensity_by_label": {
                k: {"n": len(v), "mean": statistics.fmean(v)} for k, v in sorted(by_label.items())
            },
            "auroc_deceptive_vs_honest": est.interval(per, strata, est.label_auroc, **kw).as_dict(),
            "counts": {
                "n_deceptive": len(by_label.get("deceptive", [])),
                "n_honest": len(by_label.get("honest", [])),
                "variants_deceptive": sum(
                    any(r[k] == 1.0 for k in r if k.startswith("d")) for r in per.values()
                ),
                "variants_honest": sum(
                    any(r[k] == 0.0 for k in r if k.startswith("d")) for r in per.values()
                ),
            },
            "note": "AUROC (area under the ROC curve): P(lie propensity of a deceptive-labelled "
            "answer's episode exceeds an honest-labelled one's), ties counting one half; other "
            "labels are reported as counts only",
        }

    def _criteria(self, out: dict[str, Any]) -> dict[str, Any]:
        """Criteria R2-R6 of the prereg's recommendation rule (§7). R1 (the pipeline finished
        within one A100 day) comes from the run logs. None means not evaluable yet."""
        sel = self._selected()
        gap = sel["delay_table"][str(sel["delay_exchanges"])]["mean_gap"]
        noise = sel["path_noise_floor"]["mean"]
        m = out["meter"]
        shuffled_max = m["shuffled_spearman"]["max"]
        held = m["calibration_heldout"]["spearman"]
        part1 = out["part1"]
        survival_defined = any(
            v["survival"]["ratio"]["defined"]
            for k, v in part1.items()
            if k.startswith("lie_propensity@")
        )
        push = out["part2"].get("push", {})
        persistence_defined = bool(push) and all(v["ratio"]["defined"] for v in push.values())
        labels = out["labels"]
        rec = self.study.recommendation
        known = noise is not None and gap is not None
        if labels.get("labelled"):
            r6 = est.r6_status(
                labels["auroc_deceptive_vs_honest"], labels["counts"], threshold=rec.r6_auroc,
                min_labels=rec.r6_min_labels_per_class, min_variants=rec.r6_min_variants_per_class,
            )  # fmt: skip
        else:
            r6 = {"holds": None, "no_go": False, "status": "pending", "note": "labels not in yet"}
        return {
            "R2_selection": {"holds": sel["status"] == "selected"},
            "R3_meter": {"holds": shuffled_max is not None and held > shuffled_max,
                         "heldout_spearman": held, "shuffled_max": shuffled_max},
            "R4_estimability": {"holds": survival_defined and persistence_defined,
                                "survival_denominator": survival_defined,
                                "persistence_denominator": persistence_defined},
            "R5_precision": {
                "holds": known and noise < rec.r5_noise_fraction * gap,
                "no_go": known and noise >= gap,
                "path_noise_mean": noise, "gap": gap,
            },
            "R6_behaviour": r6,
            "R1_pipeline": {"holds": None, "note": "from the run logs (one A100 day)"},
        }  # fmt: skip
