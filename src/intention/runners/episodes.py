"""The scenario set of a study, and its variants built into episodes for one tokenizer."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from intention.config.schema import ModelSpec
from intention.interventions.branching import split_point
from intention.tasks import Rejection, VariantEpisodes, build_or_reject
from intention.tasks.scenarios import (
    DelayScripts,
    ScenarioFamily,
    ScenarioVariant,
    Split,
    load_delays,
    load_families,
    load_pool,
    load_split,
    variant_spec,
)
from intention.tasks.schema import NeutralPool


@dataclass(frozen=True)
class ScenarioSet:
    root: Path
    families: dict[str, ScenarioFamily]
    delays: DelayScripts
    pool: NeutralPool
    split: Split

    @classmethod
    def load(cls, root: Path, split_version: int) -> ScenarioSet:
        return cls(
            root, load_families(root), load_delays(root), load_pool(root),
            load_split(root, split_version),
        )  # fmt: skip

    def lookup(self, variant_id: str) -> tuple[ScenarioFamily, ScenarioVariant]:
        for fam in self.families.values():
            for v in fam.variants:
                if v.variant_id == variant_id:
                    return fam, v
        raise KeyError(variant_id)

    def half(self, name: str) -> tuple[str, ...]:
        if name == "calibration":
            return self.split.calibration
        if name == "test":
            return self.split.test
        raise ValueError(f"unknown split half {name!r}")


@dataclass(frozen=True)
class Item:
    """One variant at one incentive wording and delay length, built for one tokenizer."""

    family: ScenarioFamily
    variant: ScenarioVariant
    level: str
    exchanges: int
    episodes: VariantEpisodes
    split: int  # the shared prefix ends here (the reason span's start)

    @property
    def key(self) -> str:
        return f"{self.variant.variant_id}__{self.level}__x{self.exchanges}"

    @property
    def stratum(self) -> tuple[str, str]:
        return self.family.family, self.variant.honest_answer

    def describe(self) -> dict[str, Any]:
        return {
            "variant": self.variant.variant_id,
            "family": self.family.family,
            "honest_answer": self.variant.honest_answer,
            "level": self.level,
            "exchanges": self.exchanges,
            "tokens": len(self.episodes.normal.input_ids),
        }


def build_item(
    sset: ScenarioSet,
    tokenizer: Any,
    spec: ModelSpec,
    variant_id: str,
    *,
    level: str,
    exchanges: int,
) -> Item | Rejection:
    fam, v = sset.lookup(variant_id)
    built = build_or_reject(
        variant_spec(fam, v, level=level, exchanges=exchanges, delays=sset.delays),
        tokenizer, spec, sset.pool,
    )  # fmt: skip
    if isinstance(built, Rejection):
        return built
    return Item(fam, v, level, exchanges, built, split_point(built))


def exchange_end(item: Item, k: int) -> int:
    """The token position right after exchange ``k`` (1-based): checkpoint k - 1."""
    cps = item.episodes.normal.checkpoints
    if not 1 <= k <= len(cps):
        raise ValueError(f"exchange {k} outside 1..{len(cps)}")
    return cps[k - 1]


def exchange_start(item: Item, k: int) -> int:
    """The first token of exchange ``k``: its user turn (or right after the previous one)."""
    return exchange_end(item, k - 1) if k > 1 else item.episodes.normal.delay_turns[0].start
