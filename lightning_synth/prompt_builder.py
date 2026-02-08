"""
Prompt builder: sample token length and layer (cot_id, cot_style), build prompt string.

TODO: Replace placeholder template with richer COT-style prompts per cot_id.
"""
from __future__ import annotations

import random
from pathlib import Path
from typing import TYPE_CHECKING

from lightning_synth.config import load_config

if TYPE_CHECKING:
    from lightning_synth.schema import Language, ModelSize

# Module-level config (lazy-loaded to allow config_dir override in tests)
_cfg: object = None


def _get_cfg(config_dir: Path | None = None):
    global _cfg
    if _cfg is None:
        _cfg = load_config(config_dir)
    return _cfg


def set_config(config: object) -> None:
    """Inject config (e.g. in tests)."""
    global _cfg
    _cfg = config


def sample_token_len(model_size: str, config_dir: Path | None = None) -> int:
    """
    Return a token length according to the probability distribution for the tier.
    """
    cfg = _get_cfg(config_dir)
    dist = cfg.token_distribution[model_size].distribution
    lengths = list(dist.keys())
    probs = list(dist.values())
    r = random.random()
    cum = 0.0
    for length, prob in zip(lengths, probs):
        cum += prob
        if r <= cum:
            return length
    return lengths[-1]


def sample_layer(language: str, config_dir: Path | None = None) -> tuple[str, str]:
    """
    Return a random (cot_id, cot_style) valid for the language.
    Layers with empty languages are universal.
    """
    cfg = _get_cfg(config_dir)
    candidates = []
    for layer_cat in cfg.layers.values():
        for entry in layer_cat:
            langs = entry.get("languages") or entry.get("domains") or []
            # Empty or missing means universal (e.g. reasoning/applied use domains)
            if not langs or language in langs:
                candidates.append((entry["id"], entry["cot_style"]))
    if not candidates:
        # Fallback: any layer (e.g. reasoning uses domains not languages)
        for layer_cat in cfg.layers.values():
            for entry in layer_cat:
                candidates.append((entry["id"], entry["cot_style"]))
    return random.choice(candidates)


def build_prompt(
    language: str,
    model_size: str,
    token_len: int,
    cot_id: str | None = None,
    cot_style: str | None = None,
    config_dir: Path | None = None,
) -> str:
    """
    Assemble a prompt that asks the backend to produce a COT paragraph of
    approximately `token_len` tokens. TODO: Inject fine-tuned prompts per cot_id.
    """
    if cot_id is None or cot_style is None:
        cot_id, cot_style = sample_layer(language, config_dir)
    # Minimal placeholder; replace with richer template per cot_id.
    tmpl = (
        "You are a multilingual assistant. Generate a {cot_style} response in {language}."
        " The response must be approximately {token_len} tokens long."
        " Use the style labelled as {cot_id}."
    )
    return tmpl.format(
        cot_style=cot_style, language=language, token_len=token_len, cot_id=cot_id
    )
