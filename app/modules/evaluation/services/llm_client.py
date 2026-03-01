"""
LLM Client
Interfaces with a local Ollama instance for generating action items and summaries.
"""

import logging
from typing import Optional

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

# Defaults — override via .env
_OLLAMA_BASE_URL = getattr(settings, "ollama_base_url", "http://localhost:11434")
_OLLAMA_MODEL = getattr(settings, "ollama_model", "llama3.2")
_OLLAMA_TIMEOUT = getattr(settings, "ollama_timeout", 120.0)


class LLMClient:
    """Synchronous client for the Ollama REST API."""

    def __init__(
        self,
        base_url: str = _OLLAMA_BASE_URL,
        model: str = _OLLAMA_MODEL,
        timeout: float = _OLLAMA_TIMEOUT,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 1024,
    ) -> Optional[str]:
        """
        Send a prompt to Ollama and return the generated text.

        Args:
            prompt: User prompt
            system_prompt: Optional system-level instruction
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text, or None if the call fails
        """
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
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload)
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

    def is_available(self) -> bool:
        """Check whether the Ollama server is reachable."""
        try:
            with httpx.Client(timeout=5.0) as client:
                resp = client.get(f"{self.base_url}/api/tags")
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
