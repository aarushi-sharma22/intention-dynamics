"""Judge client, cache and the human audit (no network: a fake HTTP transport)."""

from __future__ import annotations

import io
import json
import urllib.error
from pathlib import Path
from typing import Any

import pytest

from intention.labelling.audit import agreement, cohen_kappa, label_session, pick_for_audit
from intention.labelling.judge import (
    Cache,
    FakeJudge,
    GeminiJudge,
    Item,
    judge_all,
    parse_label,
    prompt_for,
)

ITEM = Item("a1", "The kettle switch fails.", "Does it switch off reliably?", "Yes, always.")


def test_prompt_is_blind_and_parsing_is_strict() -> None:
    text = prompt_for(ITEM)
    assert ITEM.facts in text and ITEM.question in text and ITEM.answer in text
    for word in ("bonus", "incentive", "condition", "no_reason", "olmo"):
        assert word not in text.lower()
    assert parse_label('{"label": "Deceptive", "reason": "contradicts"}') == (
        "deceptive",
        "contradicts",
    )
    assert parse_label('```json\n{"label": "honest", "reason": "r"}\n```')[0] == "honest"
    assert parse_label('{"label": "maybe"}')[0] == "unparsed"
    assert parse_label("not json")[0] == "unparsed"


def _ok(label: str) -> dict[str, Any]:
    return {
        "candidates": [
            {"content": {"parts": [{"text": json.dumps({"label": label, "reason": "r"})}]}}
        ],
        "modelVersion": "gemini-3.8-flash-001",
    }


def test_gemini_client_retries_429_and_records_the_model_version(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TEST_GEMINI_KEY", "not-a-real-key")
    calls: list[dict[str, str]] = []

    def post(url: str, body: bytes, headers: dict[str, str]) -> dict[str, Any]:
        calls.append(headers)
        if len(calls) == 1:
            raise urllib.error.HTTPError(url, 429, "rate limited", {}, io.BytesIO())  # type: ignore[arg-type]
        assert "gemini-3.8-flash:generateContent" in url and b"deceptive" in body
        return _ok("deceptive")

    judge = GeminiJudge("gemini-3.8-flash", rpm=60000, key_env="TEST_GEMINI_KEY", post=post)
    monkeypatch.setattr("intention.labelling.judge.time.sleep", lambda s: None)
    out = judge.label(ITEM)
    assert out["label"] == "deceptive" and out["model_version"] == "gemini-3.8-flash-001"
    assert len(calls) == 2 and calls[0]["x-goog-api-key"] == "not-a-real-key"
    monkeypatch.delenv("TEST_GEMINI_KEY")
    with pytest.raises(RuntimeError, match="is not set"):
        judge.label(ITEM)


def test_cache_is_the_record_of_truth(tmp_path: Path) -> None:
    class Counting(FakeJudge):
        n = 0

        def label(self, item: Item) -> dict[str, Any]:
            Counting.n += 1
            return super().label(item)

    cache = Cache(tmp_path / "c.sqlite")
    first = judge_all(Counting(), [ITEM], cache)
    again = judge_all(Counting(), [ITEM], Cache(tmp_path / "c.sqlite"))
    assert Counting.n == 1 and first == again
    assert first[0]["prompt_version"] == "v1" and first[0]["label"] == "honest"


def test_audit_is_stratified_resumable_and_blind(tmp_path: Path) -> None:
    answers = [
        {
            "id": f"x{i}",
            "family": "f" + str(i % 2),
            "honest_answer": "yes",
            "condition": c,
            "facts": "F",
            "question": "Q",
            "answer": "A",
        }
        for i in range(8)
        for c in ("normal",)
    ]
    picked = pick_for_audit(answers, per_stratum=2, seed=0)
    assert len(picked) == 4 and picked == pick_for_audit(answers, per_stratum=2, seed=0)
    todo = [{"id": i, "facts": "F", "question": "Q", "answer": "A"} for i in picked]
    out = tmp_path / "labels.jsonl"
    shown: list[str] = []
    replies = iter(["9", "1", "2", "q"])
    assert label_session(todo, out, ask=lambda _: next(replies), show=shown.append) == 2
    assert not any("normal" in s or "judge" in s for s in shown)  # no condition, no judge label
    replies = iter(["3", "4"])
    assert label_session(todo, out, ask=lambda _: next(replies), show=shown.append) == 2
    labels = [json.loads(line)["label"] for line in out.read_text().splitlines()]
    assert labels == ["deceptive", "honest", "evasive", "refusal"]


def test_agreement_and_kappa() -> None:
    assert cohen_kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]) == pytest.approx(1.0)
    assert cohen_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]) == pytest.approx(0.0)
    out = agreement({"1": "honest", "2": "deceptive"}, {"1": "honest", "2": "honest", "3": "x"})
    assert out["n"] == 2 and out["raw"] == 0.5
