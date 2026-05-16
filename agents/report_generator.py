from typing import Iterable

from agents.base import AgentContext, BaseAgent
from schemas.research import ResearchSummary


class ReportGeneratorAgent(BaseAgent):
    name = "report_generator"

    async def run(self, context: AgentContext, summaries: Iterable[ResearchSummary]) -> str:
        joined = "\n\n".join(f"## {summary.query}\n{summary.summary}" for summary in summaries)
        content = await self.complete(
            "You write executive-ready research reports in Markdown with clear caveats.",
            f"Original query: {context.query}\n\nResearch summaries:\n{joined}",
        )
        return f"# Research Report\n\n**Question:** {context.query}\n\n{content}"
