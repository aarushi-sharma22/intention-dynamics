"""Typed experiment configuration (pydantic models) loaded from composable YAML files.

See ADR-0004. Scientific settings are hashed into the run ID; runtime settings (paths,
device, tracking) are not, so the same experiment has the same ID on the Mac and on Colab.
"""

from intention.config.loader import ConfigError, compose_config, load_config
from intention.config.schema import ExperimentConfig, ModelSpec, RuntimeConfig

__all__ = [
    "ConfigError",
    "ExperimentConfig",
    "ModelSpec",
    "RuntimeConfig",
    "compose_config",
    "load_config",
]
