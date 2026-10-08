"""Command-line entry point: ``intention``.

Phase A exposes config inspection only. Stage runners are added as subcommands in Phase B
onwards (``intention run <stage> --config ...``).
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

import yaml
from pydantic import ValidationError

from intention import __version__
from intention.config import ConfigError, load_config


def _config_show(args: argparse.Namespace) -> int:
    cfg = load_config(args.config, extra_defaults=args.defaults, overrides=args.set)
    print(f"# config_hash: {cfg.config_hash()}")
    print(yaml.safe_dump(cfg.model_dump(mode="json"), sort_keys=False), end="")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="intention", description=__doc__)
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    config = sub.add_parser("config", help="inspect experiment configs")
    config_sub = config.add_subparsers(dest="config_command", required=True)
    show = config_sub.add_parser("show", help="compose, validate and print a config")
    show.add_argument("config", help="path to an experiment YAML file")
    show.add_argument(
        "--defaults",
        action="append",
        default=[],
        metavar="NAME",
        help="extra config part to merge, e.g. runtime/colab (repeatable)",
    )
    show.add_argument(
        "--set",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="override a value, e.g. seed=3 (repeatable)",
    )
    show.set_defaults(func=_config_show)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args))
    except (ConfigError, ValidationError) as err:
        print(f"config error: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
