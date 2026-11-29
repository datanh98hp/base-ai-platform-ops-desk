# Production Acceptance Checklist

This checklist is a release blocker. A green CI badge alone is not evidence of production readiness.

## Repository and build
- [ ] Lockfiles and dependency versions reviewed.
- [ ] Reproducible container build; non-root runtime user.
- [ ] Production image excludes dev tools and test fixtures.
- [ ] Static analysis, unit tests, integration tests and dependency scanning pass.
- [ ] SBOM and image vulnerability scan are retained.
- [ ] Branch protection, code review and signed release process configured.

## Identity and authorization
- [ ] Production OIDC integration; no development JWT issuer/secrets.
- [ ] MFA/conditional access considered for privileged users.
- [ ] Membership revocation is effective immediately or within a documented bound.
- [ ] Deny-by-default policy engine and explicit deny precedence tested.
- [ ] Privileged actions separated from ordinary user actions.
- [ ] Service identities have narrow scope and rotation process.

## Tenant isolation and database
- [ ] API uses non-owner, non-superuser, non-BYPASSRLS role.
- [ ] RLS enabled and forced on every tenant-owned table.
- [ ] Cross-tenant negative tests pass on PostgreSQL with production role.
- [ ] Connection-pool reuse and transaction rollback tests pass.
- [ ] Composite tenant foreign keys prevent cross-tenant references.
- [ ] Database backups encrypted; restore drills completed.
- [ ] Migration and runtime credentials are separate.

## AI Harness
- [ ] Layer 1 Security Control accepted.
- [ ] Layer 2 Execution Control accepted.
- [ ] Layer 3 Quality Control accepted.
- [ ] Tool registry is allowlisted, versioned and schema validated.
- [ ] No generic SQL, shell, filesystem or unrestricted HTTP tool.
- [ ] Prompt injection and indirect prompt injection tests pass.
- [ ] Approval, budgets, idempotency, timeout, cancellation and kill switch tested.
- [ ] LLM inputs/outputs do not leak secrets or unauthorized tenant data.
- [ ] Autonomous write actions remain disabled unless each tool has separate approval.

## Privacy and data operations
- [ ] Data inventory, purpose and lawful basis documented by customer/use case.
- [ ] Customer notices, contracts and processor/subprocessor terms reviewed.
- [ ] Retention, deletion, access request and incident response processes tested.
- [ ] Data residency, cross-border transfer and vendor processing reviewed.
- [ ] PII minimization, masking and redaction implemented.
- [ ] Document malware scanning, private access, encryption and deletion propagation verified.

## Reliability and operations
- [ ] SLO, RPO and RTO agreed and monitored.
- [ ] Alerts for errors, saturation, provider failure, unusual spend and security events.
- [ ] On-call ownership, incident runbooks and escalation path established.
- [ ] Rate limits and tenant quotas tested.
- [ ] Logs/traces contain correlation IDs and no credentials or unnecessary raw content.
- [ ] Rollback, feature disablement and data migration reversal documented.

## Go/no-go record
Release: __________  Version: __________  Date: __________
Technical owner: __________  Security reviewer: __________  Product owner: __________
Outstanding risks and compensating controls: ______________________________________
Decision: [ ] GO  [ ] NO-GO
