from agents.base import AgentContext, BaseAgent
from schemas.research import ResearchPlan


class PlannerAgent(BaseAgent):
    name = "planner"

    async def run(self, context: AgentContext) -> ResearchPlan:
        prompt = (
            "Create a concise research plan with 3 independent web research sub-queries "
            f"for this objective: {context.query}"
        )
        objective = await self.complete("You are a precise research planning agent.", prompt)
        sub_queries = [
            f"{context.query} overview and current state",
            f"{context.query} evidence sources and primary references",
            f"{context.query} risks limitations and open questions",
        ]
        return ResearchPlan(objective=objective, sub_queries=sub_queries)
