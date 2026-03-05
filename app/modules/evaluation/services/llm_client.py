"""
LLM Client
Interfaces with a local Ollama instance for generating action items and summaries.
"""

import logging
from typing import Optional

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMClient:
    """Async client for the Ollama REST API."""

    def __init__(
        self,
        base_url: str = "",
        model: str = "",
        timeout: float = 0.0,
    ):
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.model = model or settings.ollama_model
        self.timeout = timeout or settings.ollama_timeout

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Optional[str]:
        """
        Send a prompt to Ollama and return the generated text.

        Args:
            prompt: User prompt
            system_prompt: Optional system-level instruction
            temperature: Sampling temperature (defaults to settings.llm_temperature)
            max_tokens: Maximum tokens to generate (defaults to settings.llm_max_tokens)

        Returns:
            Generated text, or None if the call fails
        """
        if temperature is None:
            temperature = settings.llm_temperature
        if max_tokens is None:
            max_tokens = settings.llm_max_tokens

        url = f"{self.base_url}/api/generate"

        payload: dict = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }
        if system_prompt:
            payload["system"] = system_prompt

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "").strip()
        except httpx.ConnectError:
            logger.warning(
                "Ollama not reachable at %s — falling back to rule-based generation",
                self.base_url,
            )
            return None
        except Exception as e:
            logger.warning("Ollama generation failed: %s", e)
            return None

    async def is_available(self) -> bool:
        """Check whether the Ollama server is reachable."""
        try:
            async with httpx.AsyncClient(
                timeout=settings.llm_availability_timeout
            ) as client:
                resp = await client.get(f"{self.base_url}/api/tags")
                return resp.status_code == 200
        except Exception:
            return False


# Module-level singleton (lazy)
_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """Return (and cache) a module-level LLMClient instance."""
    global _client
    if _client is None:
        _client = LLMClient()
    return _client
