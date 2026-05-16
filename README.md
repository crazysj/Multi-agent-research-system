# Multi-Agent AI Research Backend

Production-minded MVP backend for deep research workflows using Python 3.10+, Django, Django REST Framework, Celery, Redis, PostgreSQL, LangChain, and LangGraph.

The design is inspired by modern multi-agent research systems: a coordinator-style graph persists a research job, decomposes a query, runs independent research branches, validates sources, summarizes findings, generates a report, and formats citations. The MVP keeps the orchestration explicit so it is easy to debug and extend.

## Architecture

- `apps/research`: Django domain app for jobs, events, sources, API serializers/views, services, and repositories.
- `agents`: focused agent classes for planning, research, validation, summarisation, report generation, and citation formatting.
- `orchestration`: LangGraph state and workflow wiring. The planner fans out independent research tasks with `Send`.
- `infrastructure`: external boundaries for LLM providers, search, and cache integrations.
- `workers`: Celery tasks that execute long-running research jobs outside request/response.
- `schemas`: Pydantic models shared by agents and orchestration.
- `config`: Django, Celery, ASGI/WSGI, and environment-driven settings.

LangGraph persistence can be upgraded by compiling the graph with a Postgres checkpointer. For the MVP, durable product state lives in PostgreSQL via `ResearchJob`, `ResearchEvent`, and `ResearchSource`; this keeps job history and user-facing reports independent from internal graph checkpoint storage.

## API

All endpoints are versioned under `/api/v1/`.

- `GET /api/v1/health/` public health check
- `POST /api/v1/research-jobs/create/` create a queued research job
- `GET /api/v1/research-jobs/` list authenticated user's jobs
- `GET /api/v1/research-jobs/{id}/` retrieve status/report
- `GET /api/v1/research-jobs/{id}/events/` retrieve progress history
- `GET /api/v1/research-jobs/{id}/events/stream/` SSE progress stream

Authentication is Basic/Session auth for MVP. Swap in JWT or OAuth when product requirements are clearer.

## Local Setup

```bash
cp .env.example .env
docker compose up --build
```

In another terminal:

```bash
docker compose exec api python manage.py migrate
docker compose exec api python manage.py createsuperuser
```

Create a job:

```bash
curl -u USERNAME:PASSWORD \
  -H "Content-Type: application/json" \
  -d '{"query":"How are multi-agent LLM systems being used for research automation?"}' \
  http://localhost:8000/api/v1/research-jobs/create/
```

## LLM and Search

Set `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and `OPENAI_MODEL` for any OpenAI-compatible provider. Without an API key, the provider returns deterministic mock content so the backend can run locally.

`SearchClient` is intentionally a narrow boundary. Replace `infrastructure/web/search.py` with Tavily, Brave, SerpAPI, custom crawl infrastructure, or an internal retrieval system without changing the API or orchestration layer.

## Development

With `uv`:

```bash
uv venv
uv pip install -e ".[dev]"
pytest
ruff check .
```

## Production Notes

- Keep Celery workers separate from API containers.
- Use `DJANGO_SETTINGS_MODULE=config.settings.production` in production.
- Store secrets in your deployment secret manager, not `.env`.
- Set `SECRET_KEY`, `ALLOWED_HOSTS`, `DATABASE_URL`, `REDIS_URL`, and `OPENAI_API_KEY`.
- Add a real web search/extraction provider before relying on citations.
- Add LangGraph Postgres checkpointing if you need replay, resumption, or human-in-the-loop state inspection at graph-step granularity.
- Replace Basic auth with token-based auth before exposing this beyond a trusted environment.
- Keep Redis at `7.4.6` or newer to avoid CVE-2025-49844.

## Security Checks

This repository includes Dependabot and a CI workflow that runs tests, Ruff, `pip-audit`, and Bandit. I also recommend enabling GitHub secret scanning and private vulnerability reporting in the repository settings after pushing.
