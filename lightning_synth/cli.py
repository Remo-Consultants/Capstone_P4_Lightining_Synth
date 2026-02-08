"""
CLI entrypoint: generate synthetic rows with resume, memory throttle, and graceful SIGINT.
"""
from __future__ import annotations

import itertools
import logging
import os
import signal
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, List, Tuple

import click

from lightning_synth.generator import SyntheticGenerator
from lightning_synth.schema import Record
from lightning_synth.writer import get_writer

# Configure logging: INFO every 10k records, WARNING on rate limit
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

LANGUAGES = [
    "en", "hi", "ta", "te", "kn", "bn", "pa", "mr", "ml", "ur", "as", "gu", "rj",
]
MODEL_SIZES = ["1B", "3B", "8B", "70B"]
SHUTDOWN_REQUESTED = False


def _handle_sigint(*args: Any) -> None:
    global SHUTDOWN_REQUESTED
    SHUTDOWN_REQUESTED = True
    logger.warning("SIGINT received; finishing current batch and exiting gracefully.")


def _get_manifest_total_rows(output_dir: Path) -> int:
    manifest_path = output_dir / "manifest.json"
    if not manifest_path.exists():
        return 0
    try:
        import json
        manifest = json.loads(manifest_path.read_text())
        return int(manifest.get("total_rows", 0))
    except Exception:
        return 0


def _memory_gb() -> float:
    try:
        import psutil
        proc = psutil.Process(os.getpid())
        return proc.memory_info().rss / (1024 ** 3)
    except Exception:
        return 0.0


def _throttle_if_needed(max_memory_gb: float | None) -> None:
    if max_memory_gb is None or max_memory_gb <= 0:
        return
    gb = _memory_gb()
    if gb >= max_memory_gb:
        logger.warning("Memory %.2f GB >= budget %.2f GB; sleeping 10s.", gb, max_memory_gb)
        import time
        time.sleep(10)


@click.group()
def main() -> None:
    """Synthetic Chain-of-Thought data generator for the Lightning LLM."""


@main.command("generate")
@click.option("--model-size", type=click.Choice(MODEL_SIZES), required=True, help="Model tier (data profile).")
@click.option("--rows", type=int, required=True, help="Number of synthetic rows to produce.")
@click.option("--output-dir", type=click.Path(file_okay=False, path_type=Path), required=True)
@click.option("--format", "fmt", type=click.Choice(["parquet", "dolma", "csv"]), default="parquet")
@click.option(
    "--backend",
    type=click.Choice(["ollama", "local", "openai", "hf"]),
    default="ollama",
    help="ollama=local Llama (default, no API keys), local=transformers, openai/hf=cloud (extra deps).",
)
@click.option("--ollama-model", default="llama3.2", help="Ollama model name (e.g. llama3.2, mistral).")
@click.option("--ollama-host", default=None, envvar="OLLAMA_HOST", help="Ollama server URL (default: http://localhost:11434).")
@click.option("--local-model", default=None, help="For backend=local: model name or path (e.g. meta-llama/Llama-3.2-1B-Instruct).")
@click.option("--max-concurrent", type=int, default=None, help="Max worker processes (default: CPU count).")
@click.option("--seed", type=int, default=None)
@click.option("--max-memory-gb", type=float, default=None, help="Throttle if process memory exceeds this (GB).")
@click.option("--batch-size", type=int, default=50, help="Flush writer every N records.")
@click.option("--config-dir", type=click.Path(file_okay=False, path_type=Path), default=None)
def generate(
    model_size: str,
    rows: int,
    output_dir: Path,
    fmt: str,
    backend: str,
    ollama_model: str,
    ollama_host: str | None,
    local_model: str | None,
    max_concurrent: int | None,
    seed: int | None,
    max_memory_gb: float | None,
    batch_size: int,
    config_dir: Path | None,
) -> None:
    """Generate synthetic COT rows with local models (Ollama/Llama). No API credits used."""
    global SHUTDOWN_REQUESTED
    import random
    try:
        import numpy as np
        np.random.seed(seed)
    except ImportError:
        pass
    random.seed(seed)

    signal.signal(signal.SIGINT, _handle_sigint)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    done = _get_manifest_total_rows(output_dir)
    remaining = max(0, rows - done)
    if remaining == 0:
        click.echo(f"Already have {done} rows in {output_dir}; nothing to do.")
        return
    if done > 0:
        click.echo(f"Resuming: {done} rows already in {output_dir}, generating {remaining} more.")

    writer = get_writer(fmt, output_dir, batch_size=batch_size)
    config_dir = config_dir or (Path.cwd() / "configs")
    gen = SyntheticGenerator(
        model_size=model_size,
        backend=backend,
        config_dir=config_dir,
        ollama_model=ollama_model,
        ollama_host=ollama_host,
        local_model=local_model,
    )

    count = 0
    try:
        with click.progressbar(length=remaining, label="Generating") as pbar:
            for _ in range(remaining):
                if SHUTDOWN_REQUESTED:
                    break
                _throttle_if_needed(max_memory_gb)
                language = random.choice(LANGUAGES)
                token_len = gen.sample_token_len()
                prompt, cot_id, cot_style = gen.build_prompt(language, token_len)
                try:
                    texts = gen.generate_batch([prompt])
                    text = texts[0] if texts else ""
                except Exception as e:
                    if "rate" in str(e).lower():
                        logger.warning("Rate limit: %s", e)
                    text = "[GENERATION FAILED]"
                    logger.exception("Generation failed for one record")
                record: Record = {
                    "id": str(uuid.uuid4()),
                    "model_size": model_size,
                    "language": language,
                    "domain": "synthetic",
                    "cot_id": cot_id,
                    "cot_style": cot_style,
                    "text": text,
                    "token_len": token_len,
                    "source": "synthetic",
                    "license": "CC-BY-4.0",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
                writer.add(record)
                count += 1
                pbar.update(1)
                if count % 10_000 == 0 and count > 0:
                    logger.info("Progress: %d records generated.", count)
    finally:
        writer.close()
        if SHUTDOWN_REQUESTED:
            logger.info("Exited after SIGINT; data written up to current batch.")
        click.echo(f"Done. Data written to {output_dir}")


if __name__ == "__main__":
    main()
