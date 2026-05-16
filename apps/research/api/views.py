from __future__ import annotations

import json
import time
from uuid import UUID

from django.http import StreamingHttpResponse
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.research.api.serializers import (
    ResearchEventSerializer,
    ResearchJobCreateSerializer,
    ResearchJobSerializer,
)
from apps.research.models import ResearchEvent, ResearchJob, ResearchJobStatus
from apps.research.services.jobs import ResearchJobService


@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    return Response({"status": "ok"})


class ResearchJobCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ResearchJobCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        job = ResearchJobService().create_job(
            user=request.user,
            query=serializer.validated_data["query"],
        )
        return Response(ResearchJobSerializer(job).data, status=status.HTTP_202_ACCEPTED)


class ResearchJobListView(ListAPIView):
    serializer_class = ResearchJobSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ResearchJob.objects.filter(user=self.request.user).prefetch_related("sources")


class ResearchJobDetailView(RetrieveAPIView):
    serializer_class = ResearchJobSerializer
    permission_classes = [IsAuthenticated]
    lookup_url_kwarg = "job_id"

    def get_queryset(self):
        return ResearchJob.objects.filter(user=self.request.user).prefetch_related("sources")


class ResearchJobEventsView(ListAPIView):
    serializer_class = ResearchEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ResearchEvent.objects.filter(
            job_id=self.kwargs["job_id"],
            job__user=self.request.user,
        )


class ResearchJobEventStreamView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, job_id: UUID):
        ResearchJob.objects.get(id=job_id, user=request.user)

        def stream():
            last_id = int(request.GET.get("last_event_id", "0"))
            while True:
                events = ResearchEvent.objects.filter(job_id=job_id, id__gt=last_id).order_by(
                    "id"
                )[:20]
                for event in events:
                    last_id = event.id
                    payload = ResearchEventSerializer(event).data
                    body = json.dumps(payload, default=str)
                    yield f"id: {event.id}\nevent: {event.event_type}\ndata: {body}\n\n"

                status_value = ResearchJob.objects.only("status").get(id=job_id).status
                if status_value in {ResearchJobStatus.COMPLETED, ResearchJobStatus.FAILED}:
                    break
                time.sleep(1)

        return StreamingHttpResponse(stream(), content_type="text/event-stream")
