"""Tests for config loading: token_distribution.yml parsing and validation."""
import pytest
from pathlib import Path
from lightning_synth.config import (
    GlobalConfig,
    TokenDist,
    load_config,
    _find_config_dir,
)


def test_token_dist_probs_sum_to_one():
    TokenDist(distribution={1024: 0.5, 2048: 0.5})
    with pytest.raises(ValueError, match="sum to"):
        TokenDist(distribution={1024: 0.5, 2048: 0.6})


def test_global_config_from_dirs(sample_token_dist_yml, sample_layers_yml):
    cfg = GlobalConfig.from_dirs(sample_token_dist_yml, sample_layers_yml)
    assert "1B" in cfg.token_distribution
    assert cfg.token_distribution["1B"].distribution[1024] == 0.25
    assert cfg.token_distribution["1B"].distribution[2048] == 0.30
    assert cfg.token_distribution["1B"].distribution[4096] == 0.45
    assert "foundation" in cfg.layers
    assert len(cfg.layers["foundation"]) >= 1
    assert cfg.layers["foundation"][0]["id"] == "FND-LEX-HI"


def test_load_config(config_dir):
    """Load real configs from project configs/ if present."""
    if not (config_dir / "token_distribution.yml").exists():
        pytest.skip("configs/token_distribution.yml not found")
    if not (config_dir / "layers.yml").exists():
        pytest.skip("configs/layers.yml not found")
    cfg = load_config(config_dir)
    assert "1B" in cfg.token_distribution
    assert "3B" in cfg.token_distribution
    assert "8B" in cfg.token_distribution
    assert "70B" in cfg.token_distribution
    total_1b = sum(cfg.token_distribution["1B"].distribution.values())
    assert 0.99 <= total_1b <= 1.01
