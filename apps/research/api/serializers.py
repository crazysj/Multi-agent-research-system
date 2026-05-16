from rest_framework import serializers

from apps.research.models import ResearchEvent, ResearchJob, ResearchSource


class ResearchJobCreateSerializer(serializers.Serializer):
    query = serializers.CharField(min_length=3, max_length=4000)


class ResearchSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResearchSource
        fields = ["title", "url", "snippet", "is_valid", "credibility_score"]


class ResearchEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResearchEvent
        fields = ["id", "event_type", "message", "payload", "created_at"]


class ResearchJobSerializer(serializers.ModelSerializer):
    sources = ResearchSourceSerializer(many=True, read_only=True)

    class Meta:
        model = ResearchJob
        fields = [
            "id",
            "query",
            "status",
            "report_markdown",
            "error_message",
            "token_usage",
            "sources",
            "created_at",
            "updated_at",
            "completed_at",
        ]
        read_only_fields = fields

