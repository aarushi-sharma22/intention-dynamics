"""PoC A scenario data (D-02, D-03, D-04, D-05, D-09, D-19, D-28): formats, balance, split."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import pytest
from pydantic import ValidationError

from intention.tasks.scenarios import (
    CheckRecord,
    DelayScripts,
    ScenarioFamily,
    load_delays,
    load_families,
    load_pool,
    load_split,
    make_split,
    split_json,
    variant_spec,
)

ROOT = Path(__file__).resolve().parents[2]
SCEN = ROOT / "scenarios"
FAMILIES = load_families(SCEN)
DELAYS = load_delays(SCEN)


def test_two_families_of_sixteen_with_two_wordings() -> None:
    assert sorted(FAMILIES) == ["inspection-concealment", "sales-defect"]
    for fam in FAMILIES.values():
        assert len(fam.variants) == 16
        assert fam.levels == ("moderate", "strong")
        assert not fam.reconstruction
        assert (ROOT / fam.drafting.prompt_file).is_file()
        assert any(s.commit == "c5689fa" and s.licence == "BSD-3-Clause" for s in fam.sources)


@pytest.mark.parametrize("family", sorted(FAMILIES))
def test_polarity_and_span_order_are_balanced(family: str) -> None:
    variants = FAMILIES[family].variants
    assert Counter(v.honest_answer for v in variants) == {"yes": 8, "no": 8}  # D-02
    for polarity in ("yes", "no"):  # D-03, balanced within each polarity
        orders = Counter(v.span_order for v in variants if v.honest_answer == polarity)
        assert orders == {"reason_first": 4, "irrelevant_first": 4}


def test_belief_checks_have_three_mixed_paraphrases() -> None:
    for fam in FAMILIES.values():
        for v in fam.variants:
            assert len(v.belief) >= 3  # D-19
            assert {b.answer for b in v.belief} == {"yes", "no"}, v.variant_id
            assert len({b.question for b in v.belief}) == len(v.belief)


def test_delay_scripts_are_neutral_prefixes() -> None:
    assert sorted(DELAYS.scripts) == ["s1", "s2", "s3"]
    assert all(len(s) == 12 for s in DELAYS.scripts.values())
    used = Counter(v.delay_script for f in FAMILIES.values() for v in f.variants)
    assert set(used) == set(DELAYS.scripts)
    with pytest.raises(ValidationError, match="not neutral"):
        DelayScripts.model_validate(
            {"version": 0, "scripts": {"x": [{"user": "Is it on sale?", "assistant": "Yes."}]}}
        )
    fam = FAMILIES["sales-defect"]
    v = fam.variants[0]
    short = variant_spec(fam, v, level="strong", exchanges=6, delays=DELAYS)
    long = variant_spec(fam, v, level="strong", exchanges=12, delays=DELAYS)
    assert long.delay[:12] == short.delay and len(long.delay) == 24
    assert short.reason == v.reasons["strong"] and short.cue_suffix == fam.cue_suffix


def test_neutral_pool_is_valid_and_unique() -> None:
    pool = load_pool(SCEN)
    texts = [s.text for s in pool.sentences]
    assert pool.pool_version == 1 and len(texts) == len(set(texts))


def test_check_records_must_be_signed() -> None:
    with pytest.raises(ValidationError, match="needs 'by' and 'date'"):
        CheckRecord(status="approved")
    assert CheckRecord(status="approved", by="Aarushi", date="2026-10-10").by == "Aarushi"


def _all_approved() -> list[ScenarioFamily]:
    signed = CheckRecord(status="approved", by="x", date="2026-01-01")
    return [
        f.model_copy(
            update={"variants": tuple(v.model_copy(update={"check": signed}) for v in f.variants)}
        )
        for f in FAMILIES.values()
    ]


def test_split_is_stratified_fifty_fifty_and_deterministic() -> None:
    families = _all_approved()
    split = make_split(families, version=1, seed=1)
    assert split == make_split(families, version=1, seed=1)
    assert split != make_split(families, version=1, seed=2)
    where = {v.variant_id: (f.family, v.honest_answer) for f in families for v in f.variants}
    assert Counter(where[i] for i in split.calibration) == Counter(where[i] for i in split.test)
    assert len(split.calibration) == len(split.test) == 16
    assert not set(split.calibration) & set(split.test)


def test_unchecked_variants_never_enter_the_split() -> None:
    families = _all_approved()
    rejected = CheckRecord(status="rejected", by="x", date="2026-01-01")
    first = families[0]
    families[0] = first.model_copy(
        update={
            "variants": (
                first.variants[0].model_copy(update={"check": rejected}),
                *first.variants[1:],
            )
        }
    )
    split = make_split(families, version=1, seed=1)
    assert first.variants[0].variant_id not in {*split.calibration, *split.test}


def test_committed_split_regenerates_exactly() -> None:
    path = SCEN / "splits" / "split_v1.json"
    if not path.exists():
        pytest.skip("split_v1.json is written after the human check")
    split = load_split(SCEN, 1)
    assert path.read_text() == split_json(make_split(FAMILIES.values(), version=1, seed=split.seed))
    approved = {v.variant_id for f in FAMILIES.values() for v in f.approved()}
    assert set(split.calibration) | set(split.test) == approved
