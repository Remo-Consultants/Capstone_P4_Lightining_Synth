"""Tests for token-length distribution: after 10k samples, within ±2% of target."""
import pytest
from collections import Counter
from pathlib import Path

from lightning_synth.config import GlobalConfig, TokenDist, load_config
from lightning_synth.prompt_builder import set_config, sample_token_len


@pytest.fixture
def mock_config_1b(sample_token_dist_yml, sample_layers_yml):
    """Config with 1B distribution only (for sampling)."""
    cfg = GlobalConfig.from_dirs(sample_token_dist_yml, sample_layers_yml)
    set_config(cfg)
    yield cfg
    set_config(None)


def test_token_len_distribution_1b(mock_config_1b):
    """After 10k samples, observed proportions within ±2% of target for 1B."""
    N = 10_000
    counter: Counter = Counter()
    for _ in range(N):
        counter[sample_token_len("1B", None)] += 1

    target = mock_config_1b.token_distribution["1B"].distribution
    for length, prob in target.items():
        observed = counter[length] / N
        assert abs(observed - prob) < 0.02, (
            f"length {length}: observed {observed:.3f}, expected {prob}"
        )


def test_sample_token_len_returns_valid_length(mock_config_1b):
    """sample_token_len returns one of the configured lengths."""
    valid_lengths = set(mock_config_1b.token_distribution["1B"].distribution.keys())
    for _ in range(100):
        got = sample_token_len("1B", None)
        assert got in valid_lengths
