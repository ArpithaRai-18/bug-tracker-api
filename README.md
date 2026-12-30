# Bug Tracker REST API

A backend service for reporting and triaging software bugs, built with Python and Flask.

## Features
- RESTful CRUD API for bug reports (create, list/filter, update, delete)
- Relational data model using the SQLAlchemy ORM (SQLite locally, PostgreSQL in Docker)
- Heap-based triage queue (`/api/bugs/next`) that returns the highest-severity open bug in O(log n)
- Optional LLM endpoint (`/api/bugs/<id>/summarize`) using the Anthropic API, with a rule-based fallback
- Unit tests with pytest (11 tests) and a GitHub Actions CI pipeline
- Dockerised with docker-compose (API + PostgreSQL)

## Run locally (Linux / Ubuntu)
    python3 -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    python run.py

## Run tests
    pytest -v

## Run with Docker + PostgreSQL
    docker compose up --build

## Endpoints
| Method | Path | Purpose |
|---|---|---|
| GET | /api/health | Health check |
| POST | /api/bugs | Create a bug (title, description, severity) |
| GET | /api/bugs | List bugs (filter by ?status= or ?severity=) |
| GET | /api/bugs/next | Next bug to work on (priority queue) |
| GET/PATCH/DELETE | /api/bugs/<id> | Read, update, delete |
| POST | /api/bugs/<id>/summarize | One-line summary (LLM or fallback) |

## Example
    curl -X POST localhost:5000/api/bugs -H 'Content-Type: application/json' \
      -d '{"title":"Login fails","severity":"high","description":"500 on submit"}'
    curl localhost:5000/api/bugs/next

## LLM option
Set `ANTHROPIC_API_KEY` (and optionally `ANTHROPIC_MODEL`) to enable real summaries.
