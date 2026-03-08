"""
LLM Client
Interfaces with a local Ollama instance for generating action items and summaries.
"""

import asyncio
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

        # Per-request availability cache: set once per evaluation run so every
        # section/summary call inside that run reuses the same result
        self._available: Optional[bool] = None
        self._availability_lock: asyncio.Lock = asyncio.Lock()

    async def check_available(self) -> bool:
        """
        Return (and cache) whether the Ollama server is reachable.

        The result is memoised for the lifetime of this client instance so that
        a single availability round-trip is shared across all concurrent section
        evaluations.  Call :meth:`reset_availability` to force a recheck (e.g.
        between evaluation requests).
        """
        if self._available is not None:
            return self._available

        async with self._availability_lock:
            # Double-check after acquiring the lock — another coroutine may have
            # already populated the cache while we were waiting.
            if self._available is not None:
                return self._available

            self._available = await self.is_available()
            if not self._available:
                logger.warning(
                    "Ollama not reachable at %s — all LLM calls will be skipped "
                    "for this evaluation request",
                    self.base_url,
                )
            return self._available

    def reset_availability(self) -> None:
        """Invalidate the cached availability result (call between requests)."""
        self._available = None

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Optional[str]:
        """
        Send a prompt to Ollama and return the generated text.

        Performs a fast availability pre-check (cached) before attempting the
        full generate call, so a down Ollama server is detected within
        ``llm_availability_timeout``
        Args:
            prompt: User prompt
            system_prompt: Optional system-level instruction
            temperature: Sampling temperature (defaults to settings.llm_temperature)
            max_tokens: Maximum tokens to generate (defaults to settings.llm_max_tokens)

        Returns:
            Generated text, or None if the call fails
        """
        # Fast-path: skip the full generate call when Ollama is known unavailable.
        if not await self.check_available():
            return None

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
                "Ollama connection lost mid-request at %s — falling back to "
                "rule-based generation",
                self.base_url,
            )
            # Invalidate cache so the next request re-checks
            self._available = False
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


# Module-level singleton — created eagerly so the asyncio.Lock is always
_client: LLMClient = LLMClient()


def get_llm_client() -> LLMClient:
    """Return the module-level LLMClient singleton."""
    return _client
