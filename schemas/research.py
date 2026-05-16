from typing import Dict, List, Optional

from pydantic import BaseModel, Field, HttpUrl


class ResearchPlan(BaseModel):
    objective: str
    sub_queries: List[str] = Field(default_factory=list)


class SourceCandidate(BaseModel):
    title: str
    url: HttpUrl
    snippet: str = ""
    query: str = ""


class ValidatedSource(SourceCandidate):
    is_valid: bool = True
    credibility_score: float = Field(default=0.5, ge=0.0, le=1.0)
    reason: str = ""


class ResearchSummary(BaseModel):
    query: str
    summary: str
    source_urls: List[str] = Field(default_factory=list)


class Citation(BaseModel):
    marker: str
    title: str
    url: str


class ResearchResult(BaseModel):
    report_markdown: str
    citations: List[Citation] = Field(default_factory=list)
    token_usage: Dict[str, int] = Field(default_factory=dict)
    final_state: Dict = Field(default_factory=dict)
    error: Optional[str] = None

