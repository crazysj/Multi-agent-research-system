from typing import Iterable, List

from agents.base import AgentContext, BaseAgent
from schemas.research import ResearchSummary, ValidatedSource


class SummariserAgent(BaseAgent):
    name = "summariser"

    async def run(
        self,
        context: AgentContext,
        sub_query: str,
        sources: Iterable[ValidatedSource],
    ) -> ResearchSummary:
        source_list = list(sources)
        prompt = "\n".join(f"- {source.title}: {source.snippet}" for source in source_list[:5])
        summary = await self.complete(
            "You turn extracted source notes into compact, source-grounded summaries.",
            f"Research question: {sub_query}\nSources:\n{prompt}",
        )
        return ResearchSummary(
            query=sub_query,
            summary=summary,
            source_urls=[str(source.url) for source in source_list],
        )
