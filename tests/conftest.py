"""Pytest fixtures: config dir and sample configs."""
import pytest
from pathlib import Path

# Ensure tests can find configs (project root)
PROJECT_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def config_dir():
    """Config directory at project root."""
    return PROJECT_ROOT / "configs"


@pytest.fixture
def sample_token_dist_yml(tmp_path):
    """Minimal token_distribution.yml for tests."""
    p = tmp_path / "token_distribution.yml"
    p.write_text("""
1B:
  1024: 0.25
  2048: 0.30
  4096: 0.45
3B:
  1024: 0.5
  2048: 0.5
""")
    return p


@pytest.fixture
def sample_layers_yml(tmp_path):
    """Minimal layers.yml for tests."""
    p = tmp_path / "layers.yml"
    p.write_text("""
foundation:
  - id: FND-LEX-HI
    name: Hindi Lexical
    languages: [hi, en]
    cot_style: linguistic_parse
reasoning:
  - id: RSN-MATH-ADV
    name: Advanced Math
    domains: [Math]
    cot_style: step_by_step_math
generation: []
applied: []
""")
    return p
