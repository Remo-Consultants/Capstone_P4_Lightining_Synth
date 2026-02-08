"""
Generator backends: local-first (Ollama, local transformers). No cloud credits.

- ollama: default, uses local Ollama server (Llama, Mistral, etc.)
- local: transformers with model from path or HF cache (no API)
- openai / hf: optional cloud backends (require extra deps and API keys)
"""
from lightning_synth.backend.base import GeneratorBackend
from lightning_synth.backend.ollama import OllamaBackend

__all__ = ["GeneratorBackend", "OllamaBackend"]
