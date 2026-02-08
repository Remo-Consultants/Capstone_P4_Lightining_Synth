"""
OpenAI (or Azure/open-source equivalent) backend via Chat Completions API.

TODO: Add Azure endpoint support and inject fine-tuned system prompt.
"""
import logging
import os
from typing import List

from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, retry_if_exception_type

from lightning_synth.backend.base import GeneratorBackend

load_dotenv()
logger = logging.getLogger(__name__)


class OpenAIBridge(GeneratorBackend):
    """Calls openai.ChatCompletion.create for each prompt (or batch)."""

    def __init__(self, model: str = "gpt-4o-mini", max_tokens: int = 8192):
        self.model = model
        self.max_tokens = max_tokens
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
            except Exception as e:
                logger.warning("OpenAI client init: %s", e)
                raise
        return self._client

    @retry(
        stop=stop_after_attempt(3),
        retry=retry_if_exception_type((Exception,)),
        reraise=True,
    )
    def _call_api(self, messages: List[dict], max_tokens: int) -> str:
        client = self._get_client()
        resp = client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
            max_tokens=max_tokens,
        )
        return (resp.choices[0].message.content or "").strip()

    def generate(self, prompts: List[str]) -> List[str]:
        """Generate one response per prompt. On rate limit, tenacity retries."""
        responses = []
        for i, prompt in enumerate(prompts):
            try:
                messages = [
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt},
                ]
                text = self._call_api(messages, self.max_tokens)
                responses.append(text)
            except Exception as e:
                if "rate" in str(e).lower():
                    logger.warning("API rate limit hit: %s", e)
                raise
        return responses
