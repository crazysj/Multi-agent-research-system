from __future__ import annotations

from uuid import UUID

from celery import shared_task

from apps.research.services.runner import ResearchRunner


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 2},
)
def run_research_job(self, job_id: str) -> str:
    ResearchRunner().run(UUID(job_id))
    return job_id
