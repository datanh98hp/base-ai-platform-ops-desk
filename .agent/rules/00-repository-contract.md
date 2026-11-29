---
trigger: always_on
---

# Antigravity Repository Contract

Read root `AGENTS.md` before any action. Then read `docs/PROJECT_PROGRESS.md` and the task-relevant technical documents. AGENTS.md is authoritative if rules conflict.

Only work on the next eligible task in the current phase. Follow S0 → S1 → S2 → S3 → S4 → S5 → S6. Never bypass phase acceptance gates. Preserve modular monolith, deny-by-default authorization, verified tenant context, PostgreSQL RLS, least privilege and audit trail. Do not enable autonomous write actions.

For each feature, define scope and acceptance criteria, inspect before editing, implement a bounded vertical slice, update tests/contracts/config/docs, run checks, create a report under docs/reports/ using the template and update docs/PROJECT_PROGRESS.md. Report exact test commands and PASS/FAIL/NOT RUN. No evidence means no completion claim.
