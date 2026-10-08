"""intention-dynamics: is an intention to deceive held inside a language model, or re-read?

Delayed-deception pilot. See ``docs/design.md`` for the architecture and data flow.
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("intention-dynamics")
except PackageNotFoundError:  # pragma: no cover - running from a source tree without install
    __version__ = "0.0.0+unknown"

__all__ = ["__version__"]
