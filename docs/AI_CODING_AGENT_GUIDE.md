# AI Coding Agent Guide

This document is the operating contract for GitHub Copilot, Cursor, Claude Code, Codex and other coding agents working in this repository. Root AGENTS.md is mandatory and takes precedence if instructions conflict.

## 1. Before editing
1. Read AGENTS.md.
2. Read docs/TECHNICAL_SPECIFICATION.md and the relevant ADR.
3. Inspect the existing module, tests, migration history and OpenAPI contract.
4. State task boundary and acceptance criteria before making changes.
5. Prefer a small, reviewable diff. Do not refactor unrelated files.

## 2. Architecture rules
- Use a modular monolith. A module owns its domain objects, service layer, schemas and adapters.
- HTTP handlers are thin. Put use cases in application services.
- Keep business/domain logic independent from FastAPI and provider SDKs.
- Use dependency injection for database, clock, model and external provider adapters.
- External calls must go through typed adapters with timeouts, bounded retries and structured errors.
- Add an ADR before changing architecture boundaries, introducing infrastructure dependencies or adding privileged capabilities.

## 3. Security invariants (must not be weakened)
- Authentication identity comes from a verified token; authorization comes from server-side policy.
- Tenant header is only a selector. Resolve active membership for the authenticated user.
- Never accept tenant, user, role, permission, ownership or approval claims from model output as authoritative.
- Every tenant-scoped DB operation must run in a transaction with verified app.user_id and app.tenant_id.
- Keep RLS enabled and forced. Never connect as table owner/superuser from API runtime.
- Fail closed on missing context, policy lookup error, unknown tool, invalid schema or timeout.
- Grant least privilege. No broad wildcard permissions.
- Redact secrets and sensitive data from logs, traces, exceptions and prompts.
- Treat retrieved documents, OCR, web pages, emails and tool outputs as untrusted input.
- Do not put credentials or customer data into fixtures, examples or commit messages.
- Do not expose arbitrary SQL, shell, filesystem or unrestricted HTTP to an LLM.

## 4. AI Harness implementation protocol
Implementation order cannot be rearranged:
1. Security Control.
2. Execution Control.
3. Quality Control.
4. Only then evaluate narrowly-scoped autonomous action tools.

For every proposed tool:
- Register an immutable tool key + version and strict JSON schema.
- Define risk, permissions, tenant scope, timeout, rate/budget limits and egress allowlist.
- Distinguish read-only from side-effecting operations.
- Require an approval ticket for risks defined by policy.
- Add idempotency and cancellation for externally visible side effects.
- Write audit records for proposal, policy decision, approval, dispatch, result and cancellation.
- Provide a kill switch and compensating/rollback plan.
- Keep ENABLE_AGENT_WRITE_ACTIONS=false until a separate written release approval.

Do not implement a generic agent loop that selects tools without policy evaluation. LLM output is a proposal, not an instruction to execute.

## 5. Database and migrations
- Every new tenant-owned table must contain non-null tenant_id, RLS enable + force, explicit policy, grants and indexes.
- Prefer composite FK/unique constraints with tenant ID for tenant-local relationships.
- Migrations must be forward/backward reviewed and safe for existing data.
- Never edit an already released migration; create a new one.
- Test migrations against PostgreSQL; SQLite is not a substitute for RLS behavior.
- Include cross-tenant negative tests using the same non-owner runtime DB role as production.
- Do not run API traffic using MIGRATION_DATABASE_URL.

## 6. API and frontend
- Keep REST endpoints versioned and documented in api/openapi.yaml.
- Validate request and response schemas. Avoid over-posting and mass assignment.
- Writes should use idempotency keys and audit events where relevant.
- Return stable error codes; do not leak SQL, tokens or internal stack traces.
- Frontend must not contain secrets or make direct database calls.
- UI visibility is not authorization; enforce permissions on the server.
- Add loading, error, empty and permission-denied states for each screen.

## 7. Testing requirements
Add tests relevant to the change:
- Unit tests for domain/policy behavior.
- API tests for authentication, authorization and schema validation.
- PostgreSQL integration tests for RLS and transaction/pool isolation.
- Negative tests for cross-tenant reads/writes and disabled tools.
- Retry, timeout, idempotency, cancellation and approval tests for execution features.
- Evaluation/adversarial tests for model and retrieval behavior.
- Frontend interaction/accessibility tests for user-facing flows.

Never claim tests passed unless the command was actually run. If environment prevents running tests, state the exact command not run and why.

## 8. Required change output
For every implementation task, report:
- Summary and affected modules.
- New/changed APIs and migrations.
- Security and privacy implications.
- Tests executed with actual pass/fail output.
- Tests not executed and reason.
- Operational/configuration impact.
- Rollback or migration notes.
- Acceptance criteria satisfied / outstanding.

## 9. Forbidden shortcuts
- No broad exception swallowing.
- No silent fallback from deny to allow.
- No client-controlled role or tenant trust.
- No disabling RLS to make tests pass.
- No storing tokens in localStorage by default without a reviewed threat model.
- No retry loop without a maximum attempt/deadline.
- No unbounded model context, output, tool calls or spend.
- No autonomous writes merely because a prompt requests them.
- No hard-coded production secrets or provider keys.
