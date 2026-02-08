"""Abstract base for generator backends."""
from abc import ABC, abstractmethod
from typing import List


class GeneratorBackend(ABC):
    """Abstract backend for generating text from prompts."""

    @abstractmethod
    def generate(self, prompts: List[str]) -> List[str]:
        """Given a list of prompts, return the generated texts in the same order."""
        ...
