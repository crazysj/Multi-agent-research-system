from typing import Iterable, List, Tuple

from agents.base import AgentContext, BaseAgent
from schemas.research import Citation, ValidatedSource


class CitationFormatterAgent(BaseAgent):
    name = "citation_formatter"

    async def run(
        self,
        context: AgentContext,
        report: str,
        sources: Iterable[ValidatedSource],
    ) -> Tuple[str, List[Citation]]:
        citations = [
            Citation(marker=f"[{index}]", title=source.title, url=str(source.url))
            for index, source in enumerate(sources, start=1)
        ]
        citation_block = "\n".join(
            f"{citation.marker} {citation.title}. {citation.url}" for citation in citations
        )
        return f"{report}\n\n## References\n\n{citation_block}", citations
