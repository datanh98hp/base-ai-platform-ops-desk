# AI Business Platform — Ops Desk

Founder-led, security-first AI platform for SME operations.

## Repository status
This repository is being initialized with a modular-monolith foundation. Initial scope:
1. Core Platform: identity, tenant, membership, RBAC, audit.
2. Document Processing: upload, validation, parsing/OCR adapters, background jobs.
3. AI Knowledge: permission-aware retrieval, RAG, citations and evaluation.
4. AI Harness: Security Control → Execution Control → Quality Control.
5. Autonomous agents are disabled until all three control layers pass their release gates.

## Architecture
- Frontend: Next.js + TypeScript
- Backend: Python + FastAPI
- Database: PostgreSQL + pgvector
- Migrations: Alembic
- Object storage: private S3-compatible storage
- Deployment: Docker Compose for development
- CI: GitHub Actions

## Required reading
- `docs/TECHNICAL_SPECIFICATION.md`
- `docs/BACKLOG_AND_ACCEPTANCE.md`
- `docs/AI_CODING_AGENT_GUIDE.md`
- `docs/PRODUCTION_ACCEPTANCE.md`
- `docs/adr/0001-modular-monolith.md`

## Local development
1. Copy `.env.example` to `.env`.
2. Set a long random development-only `JWT_SECRET`.
3. Run `docker compose up --build`.
4. Run `docker compose exec api alembic upgrade head`.
5. Run `docker compose exec api pytest -q`.

See the root README and docs before changing the codebase. The starter scaffold is not production-certified; follow the acceptance checklist.
