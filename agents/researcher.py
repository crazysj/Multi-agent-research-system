from typing import List

from agents.base import AgentContext, BaseAgent
from infrastructure.web.search import SearchClient
from schemas.research import SourceCandidate


class ResearchAgent(BaseAgent):
    name = "researcher"

    def __init__(self, llm, search_client: SearchClient) -> None:
        super().__init__(llm)
        self.search_client = search_client

    async def run(self, context: AgentContext, sub_query: str) -> List[SourceCandidate]:
        return await self.search_client.search(sub_query, limit=3)

