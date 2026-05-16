import uuid

from django.conf import settings
from django.db import models


class ResearchJobStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    RUNNING = "running", "Running"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"


class ResearchJob(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="research_jobs",
    )
    query = models.TextField()
    status = models.CharField(
        max_length=24, choices=ResearchJobStatus.choices, default=ResearchJobStatus.PENDING
    )
    report_markdown = models.TextField(blank=True)
    error_message = models.TextField(blank=True)
    token_usage = models.JSONField(default=dict, blank=True)
    graph_state = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.query[:80]} ({self.status})"


class ResearchEvent(models.Model):
    id = models.BigAutoField(primary_key=True)
    job = models.ForeignKey(ResearchJob, on_delete=models.CASCADE, related_name="events")
    event_type = models.CharField(max_length=64)
    message = models.TextField()
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        indexes = [models.Index(fields=["job", "id"])]


class ResearchSource(models.Model):
    job = models.ForeignKey(ResearchJob, on_delete=models.CASCADE, related_name="sources")
    title = models.CharField(max_length=500)
    url = models.URLField(max_length=1000)
    snippet = models.TextField(blank=True)
    is_valid = models.BooleanField(default=False)
    credibility_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("job", "url")]
