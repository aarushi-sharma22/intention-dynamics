"""Command-line entry point: ``intention``.

Subcommands:
    config show   compose, validate and print an experiment config
    models list   list the model registry (configs/models/*.yaml)
    models check  print a model's memory estimate on this device; exit 3 if it won't run here

Stage runners are added as ``intention run <stage> --config ...`` in later milestones.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

import yaml
from pydantic import ValidationError

from intention import __version__
from intention.config import ConfigError, load_config
from intention.models import (
    InsufficientMemoryError,
    MissingTokenError,
    UnsupportedPrecisionError,
    load_model_specs,
    plan,
)

EXIT_CONFIG_ERROR = 2
EXIT_WONT_RUN_HERE = 3


def _config_show(args: argparse.Namespace) -> int:
    cfg = load_config(args.config, extra_defaults=args.defaults, overrides=args.set)
    print(f"# config_hash: {cfg.config_hash()}")
    print(yaml.safe_dump(cfg.model_dump(mode="json"), sort_keys=False), end="")
    return 0


def _models_list(args: argparse.Namespace) -> int:
    reg = load_model_specs(args.configs)
    print(f"{'name':26s} {'family':12s} {'dtype':9s} {'gated':6s} hf_id@revision")
    for name in reg:
        s = reg.get(name)
        print(f"{name:26s} {s.family:12s} {s.dtype:9s} {s.gated!s:6s} {s.hf_id}@{s.revision[:7]}")
    return 0


def _models_check(args: argparse.Namespace) -> int:
    spec = load_model_specs(args.configs).get(args.name)
    try:
        plan(
            spec,
            device=args.device,
            seq_len=args.seq_len,
            batch=args.batch,
            safety_margin=args.margin,
        )
    except (InsufficientMemoryError, UnsupportedPrecisionError, MissingTokenError) as err:
        print(f"cannot run here: {err}", file=sys.stderr)
        return EXIT_WONT_RUN_HERE
    print("ok: passes the precision, memory and credential checks on this device")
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

    models = sub.add_parser("models", help="inspect the model registry")
    models.add_argument("--configs", default="configs", help="configs directory (default: configs)")
    models_sub = models.add_subparsers(dest="models_command", required=True)
    models_sub.add_parser("list", help="list registered models").set_defaults(func=_models_list)
    check = models_sub.add_parser(
        "check", help="memory estimate and pre-load checks for one model on this device"
    )
    check.add_argument("name", help="registry name, e.g. olmo2-13b-instruct")
    check.add_argument("--device", default="auto", choices=["auto", "cpu", "mps", "cuda"])
    check.add_argument("--seq-len", type=int, default=1024)
    check.add_argument("--batch", type=int, default=1)
    check.add_argument("--margin", type=float, default=0.9, help="usable fraction of the budget")
    check.set_defaults(func=_models_check)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args))
    except (ConfigError, ValidationError, KeyError) as err:
        print(f"config error: {err}", file=sys.stderr)
        return EXIT_CONFIG_ERROR


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
