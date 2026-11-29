# Feature Completion Report

> Copy this file to `docs/reports/YYYY-MM-DD_<TASK-ID>_<slug>.md`. Keep prior reports immutable; create a new report for each feature.

## 1. Metadata
- Task ID:
- Phase:
- Feature:
- Agent / implementer:
- Date:
- Branch:
- Commit:
- Pull Request:
- Status: DONE / PARTIAL / BLOCKED / REJECTED

## 2. Outcome and scope
- Business/user problem:
- Expected outcome:
- Delivered:
- Explicitly not delivered:
- Out of scope:

## 3. Implementation
- Files/modules changed:
- API changes:
- Database/migration changes:
- Configuration/environment changes:
- Dependencies added/removed:
- Documentation updated:

## 4. Acceptance evidence
| Acceptance criterion | Status (PASS/FAIL/NOT RUN) | Evidence (test, log, URL, screenshot, query, reviewer) |
|---|---|---|
| AC-01 | NOT RUN | |

A criterion is PASS only with reproducible evidence. A code inspection alone is not runtime proof for database isolation, migrations or deployment behavior.

## 5. Tests and quality checks
| Command | Environment | Result | Evidence / notes |
|---|---|---|---|
| | | NOT RUN | |

Include unit, API, integration, PostgreSQL/RLS, frontend, lint, build, security and regression checks as relevant. Explain every NOT RUN.

## 6. Security, privacy and safety review
- Authentication / authorization:
- Tenant boundary / RLS:
- Input validation / injection / prompt injection:
- Secrets / PII / customer data:
- Tool permissions / side effects / approvals:
- Audit / logging / redaction:
- Threats introduced and mitigations:

## 7. Operations and release
- Deployment/configuration steps:
- Data migration and compatibility:
- Monitoring/alerts:
- Rollback/disable strategy:
- Backup/recovery impact:

## 8. Defects and residual risk
- Known defects:
- Technical debt:
- Unresolved security/privacy risks:
- Dependencies/blockers:

## 9. Decision and next step
- Why status is DONE / PARTIAL / BLOCKED / REJECTED:
- Phase gate impact:
- Next eligible task ID:
- Required reviewer/approval:
