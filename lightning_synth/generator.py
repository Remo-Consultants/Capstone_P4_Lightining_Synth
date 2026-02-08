"""
Orchestrator: ties backend, prompt builder, and token-length sampling together.

Default backend is Ollama (local Llama etc.). Optional: local transformers, or
cloud (openai/hf) if you install extra deps and set API keys.
"""
from __future__ import annotations

from pathlib import Path
from typing import List

from lightning_synth.backend.base import GeneratorBackend
from lightning_synth.backend import OllamaBackend
from lightning_synth.backend.local import LocalTransformersBackend
from lightning_synth.prompt_builder import (
    build_prompt,
    sample_layer,
    sample_token_len,
)


def _get_cloud_backend(backend: str, **kwargs) -> GeneratorBackend:
    """Optional cloud backends; require extra deps (openai, tenacity or transformers)."""
    if backend == "openai":
        try:
            from lightning_synth.backend.openai import OpenAIBridge
            return OpenAIBridge(**{k: v for k, v in kwargs.items() if k in ("model", "max_tokens")})
        except ImportError as e:
            raise ImportError(
                "OpenAI backend needs: pip install openai tenacity python-dotenv"
            ) from e
    if backend == "hf":
        try:
            from lightning_synth.backend.hf import HFBridge
            return HFBridge(**{k: v for k, v in kwargs.items() if k in ("model_name", "device", "max_new_tokens")})
        except ImportError as e:
            raise ImportError(
                "HF backend needs: pip install transformers torch"
            ) from e
    raise ValueError(f"Unknown backend: {backend}")


class SyntheticGenerator:
    """Thin wrapper: model size, backend, and delegation to prompt_builder + backend."""

    def __init__(
        self,
        model_size: str,
        backend: str = "ollama",
        config_dir: Path | None = None,
        *,
        ollama_model: str = "llama3.2",
        ollama_host: str | None = None,
        local_model: str | None = None,
    ):
        self.model_size = model_size
        self.config_dir = config_dir
        if backend == "ollama":
            self.backend: GeneratorBackend = OllamaBackend(
                model=ollama_model,
                base_url=ollama_host,
            )
        elif backend == "local":
            self.backend = LocalTransformersBackend(
                model_name_or_path=local_model or "meta-llama/Llama-3.2-1B-Instruct",
            )
        elif backend in ("openai", "hf"):
            self.backend = _get_cloud_backend(backend)
        else:
            raise ValueError(
                f"Unsupported backend: {backend}. Use ollama (default), local, openai, or hf."
            )

    def sample_token_len(self) -> int:
        return sample_token_len(self.model_size, self.config_dir)

    def build_prompt(self, language: str, token_len: int) -> tuple[str, str, str]:
        """Returns (prompt, cot_id, cot_style) so the caller can fill the record."""
        cot_id, cot_style = sample_layer(language, self.config_dir)
        prompt = build_prompt(
            language=language,
            model_size=self.model_size,
            token_len=token_len,
            cot_id=cot_id,
            cot_style=cot_style,
            config_dir=self.config_dir,
        )
        return prompt, cot_id, cot_style

    def generate_batch(self, prompts: List[str]) -> List[str]:
        """Thin wrapper for use from CLI/workers."""
        return self.backend.generate(prompts)
