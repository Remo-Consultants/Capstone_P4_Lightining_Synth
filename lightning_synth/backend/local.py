"""
Local transformers backend: load a model from disk or HuggingFace cache.

No API calls, no cloud credits. Use when Ollama is not available (e.g. Colab
with a specific checkpoint). Model is loaded once and used for all prompts.
"""
from __future__ import annotations

import logging
from typing import List

from lightning_synth.backend.base import GeneratorBackend

logger = logging.getLogger(__name__)


class LocalTransformersBackend(GeneratorBackend):
    """
    Generate using transformers + PyTorch/Flax locally. Pass model_name_or_path
    (e.g. "meta-llama/Llama-3.2-1B" or "/path/to/checkpoint"). No HF API token
    needed for public models; token required only for gated models.
    """

    def __init__(
        self,
        model_name_or_path: str = "meta-llama/Llama-3.2-1B-Instruct",
        device: str = "auto",
        max_new_tokens: int = 8192,
        temperature: float = 0.7,
    ):
        self.model_name_or_path = model_name_or_path
        self.device = device
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature
        self._pipe = None

    def _get_pipeline(self):
        if self._pipe is None:
            try:
                from transformers import pipeline
                import torch
                device_id = -1 if self.device == "cpu" else 0
                model_kwargs = {}
                if device_id >= 0 and hasattr(torch, "bfloat16"):
                    model_kwargs["torch_dtype"] = torch.bfloat16
                self._pipe = pipeline(
                    "text-generation",
                    model=self.model_name_or_path,
                    device=device_id,
                    model_kwargs=model_kwargs or None,
                )
            except ImportError:
                raise ImportError(
                    "Local backend needs: pip install transformers torch"
                )
            except Exception as e:
                logger.warning("Transformers pipeline init failed: %s", e)
                raise
        return self._pipe

    def generate(self, prompts: List[str]) -> List[str]:
        """Generate one response per prompt using the loaded model."""
        pipe = self._get_pipeline()
        results = []
        for prompt in prompts:
            try:
                out = pipe(
                    prompt,
                    do_sample=True,
                    max_new_tokens=self.max_new_tokens,
                    temperature=self.temperature,
                    pad_token_id=pipe.tokenizer.eos_token_id,
                )
                gen = out[0] if isinstance(out[0], dict) else out[0][0]
                text = (gen.get("generated_text") or "").strip()
                if text.startswith(prompt):
                    text = text[len(prompt) :].strip()
                results.append(text)
            except Exception as e:
                logger.warning("Local generation failed: %s", e)
                results.append("[GENERATION FAILED]")
        return results
