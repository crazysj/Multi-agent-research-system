import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_health_check_is_public():
    response = APIClient().get(reverse("health-check"))

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.django_db
def test_create_research_job_requires_authentication():
    response = APIClient().post(reverse("research-job-create"), {"query": "AI policy"})

    assert response.status_code in {401, 403}


@pytest.mark.django_db
def test_authenticated_user_can_create_job(settings, monkeypatch):
    settings.CELERY_TASK_ALWAYS_EAGER = False

    class DummyTask:
        def delay(self, job_id):
            self.job_id = job_id

    from apps.research.services import jobs

    monkeypatch.setattr(jobs, "run_research_job", DummyTask())
    user = get_user_model().objects.create_user(username="researcher", password="pass")
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(reverse("research-job-create"), {"query": "Future of AI research"})

    assert response.status_code == 202
    assert response.json()["status"] == "pending"

