from django.urls import path

from apps.research.api.views import (
    ResearchJobCreateView,
    ResearchJobDetailView,
    ResearchJobEventStreamView,
    ResearchJobEventsView,
    ResearchJobListView,
    health_check,
)

urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("research-jobs/", ResearchJobListView.as_view(), name="research-job-list"),
    path("research-jobs/create/", ResearchJobCreateView.as_view(), name="research-job-create"),
    path(
        "research-jobs/<uuid:job_id>/",
        ResearchJobDetailView.as_view(),
        name="research-job-detail",
    ),
    path(
        "research-jobs/<uuid:job_id>/events/",
        ResearchJobEventsView.as_view(),
        name="research-job-events",
    ),
    path(
        "research-jobs/<uuid:job_id>/events/stream/",
        ResearchJobEventStreamView.as_view(),
        name="research-job-events-stream",
    ),
]
