from __future__ import annotations

import logging
from uuid import UUID

from asgiref.sync import async_to_sync, sync_to_async

from apps.research.models import ResearchJob
from apps.research.repositories.jobs import ResearchJobRepository
from infrastructure.llm.provider import OpenAICompatibleProvider
from infrastructure.web.search import SearchClient
from orchestration.research_graph import ResearchWorkflow
from schemas.research import ValidatedSource

logger = logging.getLogger(__name__)


class ResearchRunner:
    def __init__(self, repository: ResearchJobRepository = None) -> None:
        self.repository = repository or ResearchJobRepository()

    def run(self, job_id: UUID) -> ResearchJob:
        job = ResearchJob.objects.get(id=job_id)
        self.repository.mark_running(job)
        self.repository.add_event(
            job,
            event_type="job.started",
            message="Research workflow started",
        )

        async def progress(event_type: str, message: str, payload: dict) -> None:
            await sync_to_async(self.repository.add_event)(
                job,
                event_type=event_type,
                message=message,
                payload=payload,
            )

        try:
            workflow = ResearchWorkflow(
                llm=OpenAICompatibleProvider(),
                search_client=SearchClient(),
                progress_callback=progress,
            )
            result = async_to_sync(workflow.run)(job_id=str(job.id), query=job.query)
            validated = [
                ValidatedSource(**source)
                for source in result.final_state.get("validated_sources", [])
            ]
            self.repository.replace_sources(job, validated)
            self.repository.mark_completed(
                job,
                report_markdown=result.report_markdown,
                token_usage=result.token_usage,
                graph_state=result.final_state,
            )
            self.repository.add_event(
                job,
                event_type="job.completed",
                message="Research workflow completed",
            )
        except Exception as exc:
            logger.exception("research_job.failed", extra={"job_id": str(job.id)})
            self.repository.mark_failed(job, error_message=str(exc))
            self.repository.add_event(
                job,
                event_type="job.failed",
                message="Research workflow failed",
                payload={"error": str(exc)},
            )
            raise

        return job
