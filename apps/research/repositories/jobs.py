from __future__ import annotations

from typing import Iterable
from uuid import UUID

from django.contrib.auth.models import AbstractBaseUser
from django.db import transaction
from django.utils import timezone

from apps.research.models import ResearchEvent, ResearchJob, ResearchJobStatus, ResearchSource
from schemas.research import ValidatedSource


class ResearchJobRepository:
    def create(self, *, user: AbstractBaseUser, query: str) -> ResearchJob:
        return ResearchJob.objects.create(user=user, query=query)

    def get_for_user(self, *, job_id: UUID, user: AbstractBaseUser) -> ResearchJob:
        return ResearchJob.objects.get(id=job_id, user=user)

    def mark_running(self, job: ResearchJob) -> ResearchJob:
        job.status = ResearchJobStatus.RUNNING
        job.error_message = ""
        job.save(update_fields=["status", "error_message", "updated_at"])
        return job

    def mark_completed(
        self,
        job: ResearchJob,
        *,
        report_markdown: str,
        token_usage: dict,
        graph_state: dict,
    ) -> ResearchJob:
        job.status = ResearchJobStatus.COMPLETED
        job.report_markdown = report_markdown
        job.token_usage = token_usage
        job.graph_state = graph_state
        job.completed_at = timezone.now()
        job.save(
            update_fields=[
                "status",
                "report_markdown",
                "token_usage",
                "graph_state",
                "completed_at",
                "updated_at",
            ]
        )
        return job

    def mark_failed(self, job: ResearchJob, *, error_message: str) -> ResearchJob:
        job.status = ResearchJobStatus.FAILED
        job.error_message = error_message
        job.save(update_fields=["status", "error_message", "updated_at"])
        return job

    def add_event(
        self,
        job: ResearchJob,
        *,
        event_type: str,
        message: str,
        payload: dict = None,
    ) -> ResearchEvent:
        return ResearchEvent.objects.create(
            job=job,
            event_type=event_type,
            message=message,
            payload=payload or {},
        )

    @transaction.atomic
    def replace_sources(self, job: ResearchJob, sources: Iterable[ValidatedSource]) -> None:
        ResearchSource.objects.filter(job=job).delete()
        ResearchSource.objects.bulk_create(
            [
                ResearchSource(
                    job=job,
                    title=source.title,
                    url=str(source.url),
                    snippet=source.snippet,
                    is_valid=source.is_valid,
                    credibility_score=source.credibility_score,
                )
                for source in sources
            ],
            ignore_conflicts=True,
        )
