from schemas.research import ResearchPlan


def test_research_plan_requires_sub_queries_list():
    plan = ResearchPlan(objective="Map the topic", sub_queries=["a", "b"])

    assert plan.sub_queries == ["a", "b"]

