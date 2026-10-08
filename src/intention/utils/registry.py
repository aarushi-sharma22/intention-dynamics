"""A small typed registry.

Tasks, models, interventions, behaviour measures and metrics are all looked up by name
from config, so new ones can be added without touching the core (brief §4.11).
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Generic, TypeVar

T = TypeVar("T")


class RegistryError(KeyError):
    """Raised for unknown or duplicate registry names."""


class Registry(Generic[T]):
    """Maps names to objects of one kind (classes, factories or specs).

    Example:
        >>> MEASURES: Registry[Callable[..., float]] = Registry("behaviour measure")
        >>> @MEASURES.register("lie_propensity")
        ... def lie_propensity() -> float:
        ...     return 0.0
        >>> MEASURES.get("lie_propensity") is lie_propensity
        True
    """

    def __init__(self, kind: str) -> None:
        self.kind = kind
        self._items: dict[str, T] = {}

    def register(self, name: str) -> Callable[[T], T]:
        """Decorator that registers ``obj`` under ``name``. Duplicate names are an error."""

        def decorator(obj: T) -> T:
            self.add(name, obj)
            return obj

        return decorator

    def add(self, name: str, obj: T) -> None:
        if name in self._items:
            raise RegistryError(f"{self.kind} {name!r} is already registered")
        self._items[name] = obj

    def get(self, name: str) -> T:
        try:
            return self._items[name]
        except KeyError:
            known = ", ".join(sorted(self._items)) or "<none>"
            raise RegistryError(f"unknown {self.kind} {name!r}; known: {known}") from None

    def names(self) -> list[str]:
        return sorted(self._items)

    def __contains__(self, name: object) -> bool:
        return name in self._items

    def __iter__(self) -> Iterator[str]:
        return iter(self.names())

    def __len__(self) -> int:
        return len(self._items)
