"""
Configuration loading from YAML: token distributions and layer taxonomy.

Loads configs/token_distribution.yml and configs/layers.yml.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, field_validator


def _find_config_dir() -> Path:
    """Resolve config directory: either alongside package or CWD."""
    # When installed, configs may be in package dir or in cwd
    pkg = Path(__file__).resolve().parent
    for candidate in [pkg.parent / "configs", Path.cwd() / "configs", Path("configs")]:
        if candidate.is_dir():
            return candidate
    return pkg.parent / "configs"


class TokenDist(BaseModel):
    """Mapping from token length (int) to probability (float). Probs must sum to ~1.0."""

    distribution: dict[int, float]

    @field_validator("distribution")
    @classmethod
    def probs_sum_to_one(cls, v: dict[int, float]) -> dict[int, float]:
        total = sum(v.values())
        if not (0.99 <= total <= 1.01):
            raise ValueError(f"Probabilities sum to {total:.2f}, expected ≈1.0")
        return v


class GlobalConfig(BaseModel):
    """Global config: token distributions per model size and layer taxonomy."""

    token_distribution: dict[str, TokenDist]
    layers: dict[str, list[dict[str, Any]]]

    @classmethod
    def from_dirs(
        cls,
        token_dist_path: Path,
        layers_path: Path,
    ) -> "GlobalConfig":
        raw_td = yaml.safe_load(token_dist_path.read_text())
        raw_layers = yaml.safe_load(layers_path.read_text())
        token_dist = {
            str(size): TokenDist(distribution={int(k): float(v) for k, v in dist.items()})
            for size, dist in raw_td.items()
        }
        return cls(token_distribution=token_dist, layers=raw_layers)


def load_config(config_dir: Path | None = None) -> GlobalConfig:
    """
    Load token_distribution.yml and layers.yml from config_dir (default: auto-detect).
    """
    base = config_dir or _find_config_dir()
    td_path = base / "token_distribution.yml"
    layers_path = base / "layers.yml"
    if not td_path.exists():
        raise FileNotFoundError(f"Missing config: {td_path}")
    if not layers_path.exists():
        raise FileNotFoundError(f"Missing config: {layers_path}")
    return GlobalConfig.from_dirs(td_path, layers_path)
