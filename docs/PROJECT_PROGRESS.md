# Project Progress Ledger

> **Authoritative project status.** Every coding agent must read this file before selecting work and update it in the same PR that completes a feature. Detailed evidence is stored in `docs/reports/`.

- Last updated: 2026-11-29
- Deployment configuration: **PARTIAL — NOT VERIFIED; Compose manifests under `deploy/`; one env file per environment** (see `docs/reports/2026-11-29_DEPLOY-001_environment-compose.md` and `docs/reports/2026-11-29_ENV-002_single-env-per-environment.md`)
- Current phase: **S0 — Foundation verification**
- Overall status: **IN PROGRESS**
- Autonomous agent write actions: **DISABLED**
- Current branch baseline: `foundation/ai-harness-starter-kit`
- Latest known foundation PR: #1 (see GitHub pull requests)

## 1. Current phase and objective

Finish validating the repository foundation before implementing S1 Security Control. The existence of scaffold code or a green lint/build job is not proof that database isolation and runtime deployment are secure.

## 2. Phase gate status

| Phase | Status | Evidence / exit condition |
|---|---|---|
| S0 Foundation | IN PROGRESS | Starter code, docs and CI scaffold exist. Local Compose, clean Alembic migration, runtime-role RLS and pooled-connection tests still require explicit verification. |
| S1 Security Control | NOT STARTED | Start only after S0 gate is reviewed. |
| S2 Execution Control | BLOCKED BY S1 | Requires S1 acceptance. |
| S3 Quality Control | BLOCKED BY S2 | Requires S2 acceptance. |
| S4 Documents + Knowledge | BLOCKED BY S3 | Requires all Harness layers. |
| S5 Workflow + Office | BLOCKED BY S3/S4 | Depends on stable shared core. |
| S6 Customer Service + CRM | BLOCKED BY S3/S4 | Depends on stable shared core. |

## 3. S0 backlog status

| Task ID | Work item | Status | Required evidence |
|---|---|---|---|
| S0-001 | Repository skeleton, API and frontend scaffold | IMPLEMENTED — REVIEW | Source files and PR #1 |
| S0-002 | Local Docker Compose fresh start | PARTIAL — NOT VERIFIED | Environment-separated Compose base/overlays and one-env-file-per-environment implemented; clean Docker startup still NOT RUN. See `docs/reports/2026-11-29_DEPLOY-001_environment-compose.md` and `docs/reports/2026-11-29_ENV-002_single-env-per-environment.md` |
| S0-003 | Alembic migration on clean PostgreSQL 18 | NOT VERIFIED | Migration output and schema inspection |
| S0-004 | Runtime DB role privilege verification | NOT VERIFIED | SQL evidence: not superuser, not owner, no BYPASSRLS |
| S0-005 | PostgreSQL RLS negative tests | NOT IMPLEMENTED | Tenant A cannot read/write Tenant B under ops_runtime |
| S0-006 | Connection-pool tenant context isolation | NOT IMPLEMENTED | Reused connection test proves transaction-local context does not leak |
| S0-007 | CI and frontend/backend checks | PARTIALLY VERIFIED | Prior CI run reported pass for lint/pytest/frontend build; re-run on current HEAD before merge |

## 4. Current blockers
1. Prove runtime role is not owner/superuser/BYPASSRLS and has only necessary grants.
2. Test tenant RLS policies on PostgreSQL using the actual runtime role.
3. Test transaction-local tenant context with connection pool reuse and rollback.
4. Run Compose + Alembic from a clean local environment.
5. Re-run CI on the current commit and inspect all jobs.
6. Validate `deploy/docker-compose.yml` with each environment override and perform clean builds/startup on a Docker host.

## 5. Next eligible task
**S0-004 — Verify runtime database role and close S0 database security proof.**

Do not begin OIDC/PDP feature work until the S0 database security proof is complete or the technical owner explicitly records an accepted exception and compensating controls. The next phase after S0 is S1-001: production OIDC integration and verified identity lifecycle.

## 6. Completed feature reports
No per-feature completion reports have been added to this ledger yet. PR #1 is a foundation PR, not evidence that all S0 acceptance tasks have passed.

## 7. Progress update protocol
When a feature is completed:
1. Add a new immutable report under `docs/reports/`.
2. Update the task status and evidence in this ledger.
3. Update current phase, blockers and next eligible task.
4. Do not mark a phase complete until every mandatory gate has PASS evidence and reviewer approval.
5. Include the report path and commit/PR in the final response.
