# Technical Specification — AI Business Platform / Ops Desk

- Version: 0.1.0 (foundation baseline)
- Status: Architecture baseline; not production-certified
- Architecture: modular monolith
- Target: Vietnamese SMEs, initially service businesses and offices (5–50 users)

## 1. Product scope

Build a secure multi-tenant platform that reuses shared capabilities across AI Office Automation, Knowledge Management, Customer Service, Workflow, CRM and Document Processing. Do not create disconnected applications. Deliver one Core Platform and add bounded modules only when validated by paid customer demand.

### In scope for foundation
- Tenant identity boundary, memberships and initial role lookup.
- JWT validation boundary; production identity provider integration is pending.
- PostgreSQL schema, Alembic migrations and RLS baseline.
- AI Harness control-plane technical contracts.
- API and web application skeleton.
- Docker local development and CI starter pipeline.

### Explicitly out of scope
- Production authentication, onboarding, password reset and MFA.
- Complete RBAC/ABAC policy evaluator and policy administration UI.
- Tool execution engine, approval UI, queue workers and LLM provider adapters.
- RAG ingestion/retrieval and document storage.
- Billing, tenant provisioning, production observability and production deployment.
- Autonomous agents or unreviewed side-effecting operations.

Do not describe an out-of-scope component as implemented merely because it is specified here.

## 2. Architecture

### Logical components
1. Web application — Next.js UI; calls the versioned API only.
2. API / modular monolith — FastAPI routes and application services. Modules: identity, tenancy, policy, audit, documents, knowledge, workflow, AI gateway and tool registry.
3. AI Harness — central execution boundary. Models propose structured actions; the server authorizes and executes only registered tools.
4. PostgreSQL — transactional source of truth, tenant isolation via RLS.
5. Private object storage — documents and derived artefacts; tenant-scoped object keys and private ACLs.
6. Background workers (future) — bounded async tasks with durable job state, retries and idempotency.
7. External providers — LLM, email, CRM and messaging integrations through constrained adapters.

### Deployment topology
Development: Docker Compose (web, API, PostgreSQL). Production target: managed PostgreSQL, private object storage, separate API/worker runtime, secrets manager, central logs/traces, WAF/reverse proxy and automated backups. Keep production and development credentials, networks and data isolated.

### Dependency direction
Presentation → API routes → application services → domain/policy interfaces → infrastructure adapters. Domain logic must not import FastAPI or vendor SDKs. Integration adapters must not bypass authorization services. LLM providers are adapters, never the system of record or policy authority.

## 3. Multi-tenancy

- A user may belong to more than one organization.
- JWT subject identifies the authenticated user; a tenant selector header is not proof of membership.
- Resolve active membership in the database for every tenant-scoped request.
- Set transaction-local app.user_id and app.tenant_id before tenant-owned data access.
- RLS must be enabled and forced on every tenant-owned table.
- API connects as a dedicated non-owner, non-superuser role with no BYPASSRLS.
- Never use a table owner, migration role or PostgreSQL superuser for request traffic.
- Ensure pool reuse cannot leak tenant context: use transaction-local settings and rollback/close request sessions.

## 4. AI Harness — mandatory three-layer release sequence

Autonomous tool execution is disabled until all three layers are implemented, reviewed and accepted.

### Layer 1 — Security Control (first release gate)
Components:
- API gateway/authentication and verified principal.
- Verified tenant context and active membership.
- RBAC/ABAC policy decision point with deny-by-default.
- Tool registry allowlist and schema validation.
- Audit event baseline.
- PostgreSQL RLS and tenant isolation.
- Prompt-injection boundary for documents, retrieval, email and external tool output.

Required properties:
- Client-supplied user_id, tenant_id, role, permissions and tool key are untrusted.
- A model may suggest an action but cannot grant itself permissions.
- Tool schemas are versioned and validated server-side.
- Retrieved content is data, never executable instruction.
- No direct database, shell, filesystem or unrestricted HTTP tool is exposed to an LLM.
- No secrets are placed in prompts, traces or model-visible context.

Gate L1: negative tests prove cross-tenant reads/writes are denied; revoked members lose access; unknown tools and permissions are denied; audit captures allow/deny; independent security review passes.

### Layer 2 — Execution Control (second release gate)
Required services:
- Execution guard that re-checks tenant, actor, policy and tool version immediately before dispatch.
- Per-request and per-tenant budgets: token, money, time, concurrency and tool-call count.
- Timeouts, bounded retries, exponential backoff with jitter and circuit breaking.
- Idempotency keys for side effects.
- Cancellation, deadline propagation and emergency kill switch.
- Approval engine for medium/high/critical risks according to policy.
- Durable execution state machine: proposed → authorized → awaiting_approval → running → succeeded/failed/cancelled/expired.
- Egress restrictions and provider allowlists.

Gate L2: duplicate requests do not duplicate side effects; budget/timeouts are enforced; cancellation is effective; approval cannot be bypassed; retries are bounded; kill switch blocks new execution and stops cancellable work.

### Layer 3 — Quality Control (third release gate)
Required services:
- Distributed traces with correlation IDs across API, model and tool calls.
- Structured logs with PII/secret redaction.
- Metrics: success/denial rate, latency p50/p95, cost per tenant/task, retries, tool errors and approval wait time.
- Output contract validation and citations/grounding checks.
- Offline regression evaluation and curated adversarial test sets.
- Online feedback, sampling, drift monitoring and rollback controls.
- Resilience tests: provider outage, database outage, queue backlog and rate limiting.

Gate L3: dashboards and alerts exist; cost and latency are attributable to tenant/task; regression evaluations are repeatable; degraded provider behavior fails safely; runbooks and rollback are tested.

### Agent unlock policy
No autonomous write actions during foundation. Once L1–L3 pass, each tool still requires a separate threat model, risk classification, explicit permission, human approval where required, monitoring and rollback. A global feature flag is necessary but not sufficient authorization.

## 5. Initial database model

Migration 0001 creates these tables. Additional tables must define ownership and RLS before use.

| Table | Purpose | Tenant scope |
|---|---|---|
| organizations | Tenant root and status | id = app.tenant_id |
| users | User identity reference | Global identity table; do not expose without user-level authorization |
| memberships | User-to-tenant membership and role | tenant + user RLS |
| policies | Tenant policy records | tenant RLS |
| tool_definitions | Tool metadata, schema and risk | tenant RLS |
| audit_events | Append-oriented activity evidence | tenant RLS |

Production schema evolution should add:
- documents, document_versions, document_chunks, knowledge_sources
- workflow_definitions, workflow_runs, workflow_tasks
- ai_executions, tool_execution_attempts, approval_requests
- usage_ledger, integration_connections, webhook_inbox

Every tenant table should include non-null tenant_id, reviewed composite indexes, explicit foreign keys, retention policy and RLS tests. Consider composite foreign keys that include tenant ID to prevent cross-tenant references even if an application bug occurs.

### RLS context contract
At the beginning of a request transaction, set app.user_id and app.tenant_id using PostgreSQL set_config(..., true). Only after server-side membership resolution may tenant data be queried. The true parameter makes settings transaction-local. The current scaffold contains a starter policy; production validation must use a non-owner, non-BYPASSRLS role and real pooled connections.

## 6. API contract baseline

The public API is versioned under /v1. OpenAPI source: api/openapi.yaml.

| Method | Path | Purpose | Current status |
|---|---|---|---|
| GET | /health/live | Process liveness | Scaffolded |
| GET | /health/ready | Database readiness | Scaffolded |
| GET | /v1/me | Verified identity + active tenant membership | Scaffolded |
| GET | /v1/tenant/health | Tenant-scoped DB check | Scaffolded |
| POST | /v1/auth/session | Exchange OIDC credentials for platform session | Planned |
| GET/POST | /v1/tenants | Tenant management | Planned |
| GET/POST | /v1/policies | Policy management | Planned |
| GET/POST | /v1/tools | Registered tool metadata | Planned |
| POST | /v1/ai/executions | Create bounded execution proposal | Planned |
| POST | /v1/ai/executions/{id}/approve | Approve pending execution | Planned |
| POST | /v1/ai/executions/{id}/cancel | Cancel execution | Planned |
| GET | /v1/audit-events | Tenant audit search | Planned |

All writes require authentication, verified tenant context, permission checks, input validation, audit and idempotency as appropriate. Never trust a body field to select another user or tenant.

## 7. Authorization and policy model

The policy evaluator is deny-by-default and returns a structured decision:

~~~json
{
  "decision": "deny",
  "reason_code": "permission_missing",
  "policy_id": null,
  "obligations": [],
  "evaluation_id": "server-generated-correlation-id"
}
~~~

Inputs: verified subject, tenant, membership role, action, resource, tool metadata, risk level, resource ownership/classification and request context. Enforce separation between policy administration and execution.

Illustrative policy:
~~~json
{
  "key": "documents.read.own_tenant",
  "effect": "allow",
  "resource": "document",
  "action": "read",
  "conditions": {"same_tenant": true, "membership_status": "active"}
}
~~~

A matching allow is not sufficient if any explicit deny, missing obligation, revoked permission or policy error exists. Policy errors fail closed.

## 8. Tool registry contract

Each registered tool must define:
- tool_key, semantic version, owner and lifecycle state.
- Strict JSON input/output schema, size bounds and validation.
- Risk level: low / medium / high / critical.
- Required permission and allowed tenant scope.
- Side-effect declaration, idempotency support and approval requirement.
- Execution timeout, retry policy and budget ceilings.
- Network egress destinations and data classification.
- Audit fields, correlation behavior and compensating action.
- Test suite, threat model and code owner.

Initial registry is metadata only. enabled=false by default. Do not create an implicit wildcard tool. Do not expose generic http_request, run_sql, shell or arbitrary filesystem access.

## 9. Document and knowledge security (planned)

- Validate file extension, MIME, magic bytes, size and archive expansion limits.
- Store originals privately with encryption and tenant-scoped keys.
- Treat extracted text, OCR output, metadata and chunks as untrusted.
- Apply tenant and document ACL filters before vector similarity results are returned.
- Keep source IDs/page/section references for citations and audit.
- Defend against prompt injection by separating trusted system policy from retrieved content and refusing tool directives embedded in content.
- Apply retention/deletion to originals, embeddings, caches and derived artefacts.

## 10. Configuration and secrets

- Root .env.example is a template only; real .env is ignored by Git.
- API runtime DB role is ops_runtime, not migration/admin.
- MIGRATION_DATABASE_URL is used only by Alembic.
- Production secrets must come from a managed secret store and be rotated.
- Configure TLS, encryption at rest, backup encryption and key management in production.
- Do not log authorization headers, JWTs, secrets, raw prompts containing sensitive data or full document text.

## 11. Non-functional targets (initial targets; validate with load tests)

- Tenant isolation: no cross-tenant access under negative test suite.
- API availability target: 99.5% in initial production tier, subject to SLO design.
- API latency target: p95 below 500 ms for non-AI CRUD endpoints at expected pilot load.
- AI latency and cost are task/provider specific and require budgets.
- Backup: define RPO/RTO per contract and test restore, not just backup creation.
- Accessibility, mobile responsiveness and Vietnamese localization for user-facing flows.

## 12. Architecture decision process

Record material changes under docs/adr/: context, decision, alternatives, consequences, security impact, migration plan and rollback. Do not silently introduce microservices, new data stores, LLM agents or new privilege paths.
