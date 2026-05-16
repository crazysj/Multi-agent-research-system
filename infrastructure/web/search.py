from __future__ import annotations

import hashlib
from typing import List

from schemas.research import SourceCandidate


class SearchClient:
    """Small boundary around web search; swap this with Tavily/SerpAPI/Brave later."""

    async def search(self, query: str, *, limit: int = 3) -> List[SourceCandidate]:
        slug = hashlib.sha1(query.encode("utf-8")).hexdigest()[:10]
        return [
            SourceCandidate(
                title=f"Reference note {index + 1} for {query[:80]}",
                url=f"https://example.com/research/{slug}/{index + 1}",
                snippet=(
                    f"Placeholder search result for '{query}'. Configure a real SearchClient "
                    "for production web retrieval."
                ),
                query=query,
            )
            for index in range(limit)
        ]
