# Backlog and Acceptance Plan

## Delivery sequence

| Sprint | Scope | Main deliverables | Gate / exit criteria |
|---|---|---|---|
| S0 Foundation | Repo, local stack, CI, docs | Next.js, FastAPI, PostgreSQL, Alembic, CI, agent rules | Fresh clone builds; secret template only |
| S1 Security Control | Identity, tenant, RBAC baseline, RLS, audit | OIDC integration, policy evaluator, membership resolver, RLS tests | L1 security gate passes |
| S2 Execution Control | Tool registry, execution guard, approval, budgets | State machine, idempotency, timeout, cancel, kill switch | L2 gate passes |
| S3 Quality Control | Telemetry, evaluation, dashboards, resilience | Traces, redaction, metrics, eval harness, runbooks | L3 gate passes |
| S4 Pilot modules | Documents + Knowledge first | Upload, private storage, ingestion, ACL-aware RAG, citations | Pilot acceptance with safeguards |
| S5 Workflow / Office | Workflow automation, approvals | Human workflows; read-only AI assistance first | Measured time saved and quality |
| S6 Customer-facing AI | Customer service / CRM integrations | Approved response drafts, controlled integrations | Quality and privacy thresholds pass |
| Later | Marketing, HR, finance, ERP | Add only with validated demand and specialist review | Paid demand + risk/business case |

A sprint is a planning unit, not a calendar promise. Do not start autonomous write-agent work before S1–S3 gates pass.

## S0 — Foundation tasks
- [x] Initialize repository and modular monolith skeleton.
- [x] Add FastAPI + Next.js + PostgreSQL + Alembic scaffold.
- [x] Add Docker Compose and CI baseline.
- [x] Add AI coding agent instructions.
- [ ] Run full local stack and fix all errors.
- [ ] Validate migration from clean database.
- [ ] Validate runtime role is not owner, superuser or BYPASSRLS.
- [ ] Add real PostgreSQL RLS/pool-isolation integration tests.
- [ ] Review dependency lockfiles and pin production versions.

## S1 — Security Control tasks
- Integrate managed OIDC; validate issuer, audience, signature, nonce/state and expiry.
- Add invite, activate, suspend and revoke membership lifecycle.
- Implement policy decision point (PDP) with explicit deny precedence and policy version.
- Add role-permission matrix and tenant-scoped administration endpoints.
- Add append-only audit event service with actor, action, target, result, timestamp and correlation ID.
- Define tool schema registry and reviewed registration process.
- Add RLS integration test: tenant A cannot select/update/delete/insert tenant B rows.
- Add pool reuse test proving transaction-local tenant context never leaks.
- Add prompt-injection test corpus for file and retrieval content.

### S1 acceptance
- Missing/invalid token → 401.
- Valid user without active membership → 403.
- Header tenant mismatch or forged role does not grant access.
- Unknown permission/tool → deny.
- Explicit deny overrides allow.
- Cross-tenant SQL negative tests pass using runtime role.
- Every privileged operation is auditable.
- Security reviewer signs off threat model.

## S2 — Execution Control tasks
- Define execution and approval schemas and durable state transitions.
- Validate strict tool input/output schemas.
- Enforce per-user/per-tenant limits for tokens, spend, time, concurrency and tool calls.
- Implement idempotency key storage and replay behavior.
- Implement bounded retries, deadline propagation, cancellation and dead-letter handling.
- Build approval inbox and separation-of-duties rules.
- Add kill switch at tenant and platform scope.
- Constrain egress by destination, protocol and data classification.

### S2 acceptance
- Duplicate idempotency key returns original result and creates no duplicate side effect.
- Expired, denied or cancelled execution cannot dispatch.
- Approval identity, scope and timestamp are verified and audited.
- Budgets stop execution before overrun.
- Tool timeout/retry ceilings are enforced.
- Kill switch blocks new dispatch; cancellable work stops safely.

## S3 — Quality Control tasks
- Add OpenTelemetry traces and correlation IDs.
- Structured logs with secret/PII redaction.
- Per-tenant cost, latency, volume and error dashboards.
- Offline evaluation datasets, golden responses, adversarial and regression suites.
- Output schema, citation/grounding and refusal validation.
- Alerting, incident runbooks, provider fallback and rollback controls.
- Load, chaos and recovery tests.

### S3 acceptance
- AI/tool operations can be traced end-to-end without exposing secrets.
- Cost attribution is reliable per tenant and workflow.
- p50/p95 latency and error rate dashboards are available.
- Release gate includes evaluation thresholds and human review of regressions.
- Provider failure does not bypass authorization or trigger uncontrolled retries.

## Pilot acceptance (Documents + Knowledge)
- Tenant-specific private upload and retention policy.
- File type, MIME, magic-byte and size validation.
- Malware scanning and quarantine before parsing.
- Permission-aware chunks and vector retrieval.
- Every answer can cite source document and page/section.
- Deletion propagates to source, derived text, embeddings and caches.
- Evaluation shows answer quality and refusal/grounding behavior on an SME-curated test set.
- Customer data processing terms and support access are documented.

## Release decision
A release owner records gate evidence, unresolved risks, rollback steps, migration plan and customer impact. A feature flag is not a substitute for policy or approval. No gate may be waived solely to meet a delivery date.


## Mandatory feature closeout protocol
Every feature task must be closed with an immutable report in `docs/reports/` using `docs/FEATURE_COMPLETION_REPORT_TEMPLATE.md` and an update to `docs/PROJECT_PROGRESS.md` in the same PR. The report must include PASS/FAIL/NOT RUN evidence for acceptance criteria, exact test commands/results, security/privacy review, migrations/configuration, rollback, residual risks and the next eligible task. No phase is complete until its acceptance gate is reviewed and approved.
