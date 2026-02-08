"""
HuggingFace backend using transformers pipeline (text-generation).

TODO: Support device_map and batching; truncate to exact token count.
"""
import logging
from typing import List

from lightning_synth.backend.base import GeneratorBackend

logger = logging.getLogger(__name__)


class HFBridge(GeneratorBackend):
    """Uses transformers pipeline('text-generation') for local models."""

    def __init__(
        self,
        model_name: str = "mistralai/Mistral-7B-Instruct-v0.3",
        device: str = "cpu",
        max_new_tokens: int = 8192,
    ):
        self.model_name = model_name
        self.device = 0 if (device and "cuda" in device) else -1
        self.max_new_tokens = max_new_tokens
        self._pipe = None
        self._tokenizer = None

    def _get_pipeline(self):
        if self._pipe is None:
            try:
                from transformers import pipeline, AutoTokenizer
                self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self._pipe = pipeline(
                    "text-generation",
                    model=self.model_name,
                    tokenizer=self._tokenizer,
                    device=self.device,
                    model_kwargs={"torch_dtype": getattr(__import__("torch"), "float16", None) if self.device >= 0 else None},
                )
            except Exception as e:
                logger.warning("HF pipeline init: %s", e)
                raise
        return self._pipe

    def generate(self, prompts: List[str]) -> List[str]:
        """Generate one response per prompt. TODO: Batch and truncate to token count."""
        pipe = self._get_pipeline()
        results = []
        for prompt in prompts:
            out = pipe(
                prompt,
                do_sample=True,
                max_new_tokens=self.max_new_tokens,
                temperature=0.7,
                top_p=0.95,
                pad_token_id=pipe.tokenizer.eos_token_id,
            )
            # pipeline returns list of list of dicts: [{"generated_text": "..."}]
            gen = out[0] if isinstance(out[0], dict) else out[0][0]
            text = (gen.get("generated_text") or "").strip()
            if text.startswith(prompt):
                text = text[len(prompt) :].strip()
            results.append(text)
        return results
