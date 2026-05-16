from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from infrastructure.llm.provider import LLMProvider


@dataclass
class AgentContext:
    job_id: str
    query: str


class BaseAgent:
    name = "base"

    def __init__(self, llm: LLMProvider) -> None:
        self.llm = llm
        self._token_usage: List[Dict[str, int]] = []

    async def complete(self, system: str, prompt: str, *, temperature: float = 0.2) -> str:
        response = await self.llm.complete(system, prompt, temperature=temperature)
        self._token_usage.append(response.token_usage)
        return response.content

    def drain_token_usage(self) -> Dict[str, int]:
        merged: Dict[str, int] = {}
        for usage in self._token_usage:
            for key, value in usage.items():
                merged[key] = merged.get(key, 0) + int(value)
        self._token_usage = []
        return merged
