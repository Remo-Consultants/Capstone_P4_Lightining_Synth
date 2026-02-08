"""
Ollama backend: 100% local generation. No API keys, no cloud credits.

Uses Ollama's HTTP API (default http://localhost:11434). Works with Llama,
Mistral, and any model you pull via `ollama pull <model>`.
"""
from __future__ import annotations

import logging
import os
from typing import List

from lightning_synth.backend.base import GeneratorBackend

logger = logging.getLogger(__name__)


class OllamaBackend(GeneratorBackend):
    """
    Generate text via a local Ollama server. Zero cloud usage.
    Set OLLAMA_HOST (e.g. http://localhost:11434) or pass base_url.
    """

    def __init__(
        self,
        model: str = "llama3.2",
        base_url: str | None = None,
        max_tokens: int = 8192,
        temperature: float = 0.7,
    ):
        self.model = model
        self.base_url = (base_url or os.environ.get("OLLAMA_HOST") or "http://localhost:11434").rstrip("/")
        self.max_tokens = max_tokens
        self.temperature = temperature
        self._session = None

    def _get_session(self):
        if self._session is None:
            try:
                import requests
                self._session = requests.Session()
                self._session.headers.setdefault("Content-Type", "application/json")
            except ImportError:
                raise ImportError("Install 'requests' for Ollama backend: pip install requests")
        return self._session

    def generate(self, prompts: List[str]) -> List[str]:
        """Call Ollama /api/generate for each prompt. No streaming, no API key."""
        session = self._get_session()
        url = f"{self.base_url}/api/generate"
        results = []
        for i, prompt in enumerate(prompts):
            try:
                r = session.post(
                    url,
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "num_predict": self.max_tokens,
                            "temperature": self.temperature,
                        },
                    },
                    timeout=300,
                )
                r.raise_for_status()
                data = r.json()
                text = (data.get("response") or "").strip()
                results.append(text)
            except Exception as e:
                logger.warning("Ollama request failed: %s", e)
                results.append("[GENERATION FAILED]")
        return results
