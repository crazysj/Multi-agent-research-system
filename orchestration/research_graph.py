from __future__ import annotations

from typing import Awaitable, Callable, Dict, List

from langgraph.constants import Send
from langgraph.graph import END, START, StateGraph

from agents.base import AgentContext
from agents.citation_formatter import CitationFormatterAgent
from agents.planner import PlannerAgent
from agents.report_generator import ReportGeneratorAgent
from agents.researcher import ResearchAgent
from agents.source_validator import SourceValidationAgent
from agents.summarizer import SummariserAgent
from infrastructure.llm.provider import LLMProvider, merge_token_usage
from infrastructure.web.search import SearchClient
from orchestration.state import ResearchGraphState
from schemas.research import ResearchResult, ResearchSummary, SourceCandidate, ValidatedSource

ProgressCallback = Callable[[str, str, Dict], Awaitable[None]]


class ResearchWorkflow:
    def __init__(
        self,
        llm: LLMProvider,
        search_client: SearchClient,
        progress_callback: ProgressCallback,
    ) -> None:
        self.llm = llm
        self.progress_callback = progress_callback
        self.planner = PlannerAgent(llm)
        self.researcher = ResearchAgent(llm, search_client)
        self.validator = SourceValidationAgent(llm)
        self.summariser = SummariserAgent(llm)
        self.reporter = ReportGeneratorAgent(llm)
        self.citations = CitationFormatterAgent(llm)
        self.graph = self._build_graph()

    async def run(self, *, job_id: str, query: str) -> ResearchResult:
        initial_state: ResearchGraphState = {
            "job_id": job_id,
            "query": query,
            "sources": [],
            "summaries": [],
            "token_usage": {},
        }
        final_state = await self.graph.ainvoke(
            initial_state,
            config={"configurable": {"thread_id": job_id}},
        )
        return ResearchResult(
            report_markdown=final_state.get("report_markdown", ""),
            citations=final_state.get("citations", []),
            token_usage=final_state.get("token_usage", {}),
            final_state=dict(final_state),
        )

    def _build_graph(self):
        graph = StateGraph(ResearchGraphState)
        graph.add_node("planner", self._plan)
        graph.add_node("researcher", self._research)
        graph.add_node("source_validator", self._validate_sources)
        graph.add_node("summariser", self._summarise)
        graph.add_node("report_generator", self._generate_report)
        graph.add_node("citation_formatter", self._format_citations)

        graph.add_edge(START, "planner")
        graph.add_conditional_edges("planner", self._fan_out_research, ["researcher"])
        graph.add_edge("researcher", "source_validator")
        graph.add_edge("source_validator", "summariser")
        graph.add_edge("summariser", "report_generator")
        graph.add_edge("report_generator", "citation_formatter")
        graph.add_edge("citation_formatter", END)
        return graph.compile()

    async def _plan(self, state: ResearchGraphState) -> ResearchGraphState:
        await self._emit(state, "planner.started", "Planning research strategy")
        context = self._context(state)
        plan = await self.planner.run(context)
        usage = merge_token_usage([state.get("token_usage", {}), self.planner.drain_token_usage()])
        await self._emit(
            state,
            "planner.completed",
            "Research plan ready",
            {"sub_queries": plan.sub_queries},
        )
        return {"plan": plan.model_dump(), "token_usage": usage}

    def _fan_out_research(self, state: ResearchGraphState) -> List[Send]:
        plan = state.get("plan", {})
        sub_queries = plan.get("sub_queries") or [state["query"]]
        return [Send("researcher", {**state, "sub_query": sub_query}) for sub_query in sub_queries]

    async def _research(self, state: ResearchGraphState) -> ResearchGraphState:
        sub_query = state.get("sub_query") or state["query"]
        await self._emit(state, "research.started", f"Searching sources for: {sub_query}")
        results = await self.researcher.run(self._context(state), sub_query)
        await self._emit(
            state,
            "research.completed",
            f"Found {len(results)} candidate sources",
            {"query": sub_query},
        )
        return {"sources": [result.model_dump(mode="json") for result in results]}

    async def _validate_sources(self, state: ResearchGraphState) -> ResearchGraphState:
        await self._emit(state, "validation.started", "Validating and deduplicating sources")
        sources = [SourceCandidate(**item) for item in state.get("sources", [])]
        validated = await self.validator.run(self._context(state), sources)
        await self._emit(state, "validation.completed", f"Accepted {len(validated)} sources")
        return {"validated_sources": [source.model_dump(mode="json") for source in validated]}

    async def _summarise(self, state: ResearchGraphState) -> ResearchGraphState:
        sub_query = state.get("sub_query") or state["query"]
        await self._emit(state, "summary.started", f"Summarising findings for: {sub_query}")
        sources = [ValidatedSource(**item) for item in state.get("validated_sources", [])]
        summary = await self.summariser.run(self._context(state), sub_query, sources)
        usage = merge_token_usage(
            [state.get("token_usage", {}), self.summariser.drain_token_usage()]
        )
        await self._emit(state, "summary.completed", "Summary complete", {"query": sub_query})
        return {"summaries": [summary.model_dump()], "token_usage": usage}

    async def _generate_report(self, state: ResearchGraphState) -> ResearchGraphState:
        await self._emit(state, "report.started", "Generating final report")
        summaries = [ResearchSummary(**item) for item in state.get("summaries", [])]
        report = await self.reporter.run(self._context(state), summaries)
        usage = merge_token_usage([state.get("token_usage", {}), self.reporter.drain_token_usage()])
        await self._emit(state, "report.completed", "Report generated")
        return {"report_markdown": report, "token_usage": usage}

    async def _format_citations(self, state: ResearchGraphState) -> ResearchGraphState:
        await self._emit(state, "citations.started", "Formatting citations")
        sources = [ValidatedSource(**item) for item in state.get("validated_sources", [])]
        report, citations = await self.citations.run(
            self._context(state),
            state.get("report_markdown", ""),
            sources,
        )
        await self._emit(state, "citations.completed", "Citations attached")
        return {
            "report_markdown": report,
            "citations": [citation.model_dump() for citation in citations],
        }

    def _context(self, state: ResearchGraphState) -> AgentContext:
        return AgentContext(job_id=state["job_id"], query=state["query"])

    async def _emit(
        self,
        state: ResearchGraphState,
        event_type: str,
        message: str,
        payload: Dict = None,
    ) -> None:
        await self.progress_callback(event_type, message, payload or {})
