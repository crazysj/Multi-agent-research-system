from __future__ import annotations

from uuid import UUID

from django.contrib.auth.models import AbstractBaseUser

from apps.research.models import ResearchJob
from apps.research.repositories.jobs import ResearchJobRepository
from workers.tasks import run_research_job


class ResearchJobService:
    def __init__(self, repository: ResearchJobRepository = None) -> None:
        self.repository = repository or ResearchJobRepository()

    def create_job(self, *, user: AbstractBaseUser, query: str) -> ResearchJob:
        job = self.repository.create(user=user, query=query)
        self.repository.add_event(job, event_type="job.created", message="Research job queued")
        run_research_job.delay(str(job.id))
        return job

    def get_job(self, *, job_id: UUID, user: AbstractBaseUser) -> ResearchJob:
        return self.repository.get_for_user(job_id=job_id, user=user)

