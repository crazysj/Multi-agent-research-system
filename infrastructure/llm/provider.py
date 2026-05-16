from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Dict, List, Optional, Protocol

from django.conf import settings
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LLMResponse:
    content: str
    token_usage: Dict[str, int]


class LLMProvider(Protocol):
    async def complete(self, system: str, prompt: str, *, temperature: float = 0.2) -> LLMResponse:
        ...


class OpenAICompatibleProvider:
    def __init__(self, model: Optional[str] = None) -> None:
        app_config = settings.APP_CONFIG
        self.model = model or app_config.openai_model
        self._client = ChatOpenAI(
            model=self.model,
            api_key=app_config.openai_api_key or "not-set",
            base_url=app_config.openai_base_url,
            timeout=app_config.llm_timeout_seconds,
        )

    async def complete(self, system: str, prompt: str, *, temperature: float = 0.2) -> LLMResponse:
        if not settings.APP_CONFIG.openai_api_key:
            logger.info("llm.mock_response", extra={"model": self.model})
            return LLMResponse(
                content=_mock_response(prompt),
                token_usage={"prompt_tokens": 0, "completion_tokens": 0},
            )

        configured = self._client.bind(temperature=temperature)
        response = await configured.ainvoke(
            [SystemMessage(content=system), HumanMessage(content=prompt)]
        )
        usage = (
            response.response_metadata.get("token_usage", {})
            if response.response_metadata
            else {}
        )
        return LLMResponse(
            content=str(response.content),
            token_usage=_normalise_usage(usage),
        )


def _normalise_usage(raw_usage: Dict) -> Dict[str, int]:
    keys = ("prompt_tokens", "completion_tokens", "total_tokens")
    return {key: int(raw_usage.get(key, 0)) for key in keys}


def _mock_response(prompt: str) -> str:
    compact = " ".join(prompt.split())[:700]
    return (
        "Mock LLM response generated because OPENAI_API_KEY is not configured.\n\n"
        f"Input focus: {compact}\n\n"
        "Key points:\n"
        "- Clarify the research objective.\n"
        "- Prefer credible, citable sources.\n"
        "- Synthesize findings with explicit limitations."
    )


def merge_token_usage(usages: List[Dict[str, int]]) -> Dict[str, int]:
    merged: Dict[str, int] = {}
    for usage in usages:
        for key, value in usage.items():
            merged[key] = merged.get(key, 0) + int(value)
    return merged
