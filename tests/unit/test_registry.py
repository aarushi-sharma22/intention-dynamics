from __future__ import annotations

from collections.abc import Callable

import pytest

from intention.utils.registry import Registry, RegistryError


def test_register_and_get() -> None:
    reg: Registry[Callable[[], int]] = Registry("thing")
    reg.add("a", lambda: 1)

    @reg.register("b")
    def _b() -> int:
        return 2

    assert _b() == 2  # the decorator returns the object unchanged
    assert reg.get("a")() == 1
    assert reg.get("b") is _b
    assert reg.names() == ["a", "b"]
    assert "a" in reg
    assert len(reg) == 2


def test_duplicate_name_is_an_error() -> None:
    reg: Registry[int] = Registry("thing")
    reg.add("a", 1)
    with pytest.raises(RegistryError, match="already registered"):
        reg.add("a", 2)


def test_unknown_name_lists_known_names() -> None:
    reg: Registry[int] = Registry("thing")
    reg.add("a", 1)
    with pytest.raises(RegistryError, match="known: a"):
        reg.get("z")
