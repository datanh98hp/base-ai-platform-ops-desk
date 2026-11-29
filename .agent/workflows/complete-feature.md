---
description: Implement one planned feature and close it with evidence, a completion report and progress update.
---

# Complete one feature

1. Read AGENTS.md and docs/PROJECT_PROGRESS.md.
2. Identify the next eligible backlog item and blockers. Do not jump phases.
3. Declare task ID, objective, in-scope, out-of-scope and acceptance criteria.
4. Inspect code, tests, migrations, API contract and ADRs.
5. Implement a bounded vertical slice.
6. Add/update tests and security-negative cases.
7. Update OpenAPI, migration, .env.example, README and technical docs as applicable.
8. Run checks; capture exact command and result. Mark unrun checks NOT RUN.
9. Review tenant isolation, authorization, data privacy, prompt injection, side effects and rollback.
10. Write docs/reports/YYYY-MM-DD_<TASK-ID>_<slug>.md using docs/FEATURE_COMPLETION_REPORT_TEMPLATE.md.
11. Update docs/PROJECT_PROGRESS.md with evidence, status, blockers and next eligible task.
12. Summarize the work and link the report. Do not mark DONE if any required criterion is unproven.
