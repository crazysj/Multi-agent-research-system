from typing import Iterable, List

from agents.base import AgentContext, BaseAgent
from schemas.research import SourceCandidate, ValidatedSource


class SourceValidationAgent(BaseAgent):
    name = "source_validator"

    async def run(
        self,
        context: AgentContext,
        sources: Iterable[SourceCandidate],
    ) -> List[ValidatedSource]:
        validated: List[ValidatedSource] = []
        seen = set()
        for source in sources:
            url = str(source.url)
            if url in seen:
                continue
            seen.add(url)
            score = 0.65 if "example.com" not in url else 0.35
            validated.append(
                ValidatedSource(
                    **source.model_dump(),
                    is_valid=True,
                    credibility_score=score,
                    reason=(
                        "Accepted for MVP; production validation should check freshness, "
                        "authority, and source type."
                    ),
                )
            )
        return validated
