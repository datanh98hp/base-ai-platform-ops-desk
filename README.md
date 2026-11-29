# AI Business Platform — Ops Desk

Founder-led, security-first AI platform for SME operations.

## Product strategy
Build shared Core Platform capabilities first, then package workflows for AI Office Automation, Knowledge Management, Customer Service, Workflow, CRM and Document Processing. Start with a modular monolith; extract services only when scale or isolation requirements justify it.

## Architecture
- Frontend: Next.js 16 + React 19 + TypeScript
- Backend: Python 3.14 + FastAPI
- Database: PostgreSQL 18 + Alembic
- Runtime DB role: ops_runtime (non-owner; RLS-enforced)
- Migration DB role: ops_admin (migration only)
- Local runtime: Docker Compose
- API contract: api/openapi.yaml
- CI: GitHub Actions

## Mandatory reading for developers and coding agents
1. AGENTS.md
2. docs/TECHNICAL_SPECIFICATION.md
3. docs/AI_CODING_AGENT_GUIDE.md
4. docs/BACKLOG_AND_ACCEPTANCE.md
5. docs/PRODUCTION_ACCEPTANCE.md
6. docs/adr/0001-modular-monolith.md

## Local setup
1. Install Docker Engine/Desktop with Compose plugin.
2. Copy .env.example to .env.
3. Replace POSTGRES_PASSWORD, APP_DB_PASSWORD and JWT_SECRET with long random local-only values. Do not reuse credentials.
4. Start the stack: docker compose up --build -d
5. Run the initial migration as the migration/admin role: docker compose exec api alembic upgrade head
6. Open the UI at http://localhost:3000 and API docs at http://localhost:8000/docs.
7. Run backend checks locally from backend: pip install -e ".[dev]" && ruff check app tests && pytest -q

The PostgreSQL initialization script creates ops_runtime only on the first database initialization. If you change the database credentials or role script, reset the local volume only after confirming that it contains no valuable data.

## Current implementation status
Implemented scaffold:
- FastAPI liveness/readiness routes and JWT verification boundary.
- Verified tenant membership lookup and transaction-local PostgreSQL tenant context.
- Initial organizations/users/memberships/policies/tool_definitions/audit_events schema.
- Starter RLS policies and separate runtime role bootstrap.
- Next.js dashboard shell, Docker Compose, OpenAPI baseline, CI starter and AI coding instructions.

Not implemented:
- OIDC login/session lifecycle, user and tenant provisioning UI.
- Complete RBAC/ABAC policy engine, approval service, tool execution engine.
- AI provider adapter, document ingestion, vector search/RAG, workflows, billing and production telemetry.
- Production RLS proof/integration test suite, production deployment and security certification.

## AI safety and security guardrails
AI Harness delivery order is fixed:
1. Security Control.
2. Execution Control.
3. Quality Control.
Only after all three release gates pass may individual autonomous write tools be considered. The global ENABLE_AGENT_WRITE_ACTIONS flag remains false. Models cannot access SQL, shell, filesystem or unrestricted HTTP directly.

## Important limitations
This is a starter codebase, not a production-ready system. The code has not yet been verified by running Docker, Alembic against PostgreSQL, pytest, npm lint or npm build. Run the acceptance checklist before any production or customer-data use.
