"""Tests for CLI argument validation."""
import pytest
from click.testing import CliRunner
from lightning_synth.cli import main


runner = CliRunner()


def test_cli_generate_requires_model_size():
    result = runner.invoke(main, ["generate", "--rows", "10", "--output-dir", "out"])
    assert result.exit_code != 0
    assert "model-size" in result.output or "Missing" in result.output or "required" in result.output.lower()


def test_cli_generate_requires_rows():
    result = runner.invoke(main, ["generate", "--model-size", "1B", "--output-dir", "out"])
    assert result.exit_code != 0


def test_cli_generate_requires_output_dir():
    result = runner.invoke(main, ["generate", "--model-size", "1B", "--rows", "10"])
    assert result.exit_code != 0


def test_cli_generate_validates_model_size():
    result = runner.invoke(main, [
        "generate", "--model-size", "99B", "--rows", "10", "--output-dir", "out"
    ])
    assert result.exit_code != 0


def test_cli_generate_accepts_valid_args(tmp_path):
    """Valid args are accepted; default backend is ollama (no API key)."""
    result = runner.invoke(main, [
        "generate",
        "--model-size", "1B",
        "--rows", "2",
        "--output-dir", str(tmp_path),
        "--format", "parquet",
        "--backend", "ollama",
    ])
    # CLI parsing should succeed (no "Invalid value" for our options)
    assert "Invalid value for '--model-size'" not in (result.output or "")
