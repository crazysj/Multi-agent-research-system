import operator
from typing import Annotated, Dict, List, TypedDict


class ResearchGraphState(TypedDict, total=False):
    job_id: str
    query: str
    plan: Dict
    sub_query: str
    sources: Annotated[List[Dict], operator.add]
    validated_sources: List[Dict]
    summaries: Annotated[List[Dict], operator.add]
    report_markdown: str
    citations: List[Dict]
    token_usage: Dict[str, int]

