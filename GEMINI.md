# Antigravity / Gemini Coding Instructions

Before any task, read `AGENTS.md` first. It is the canonical contract for this repository and applies to Antigravity/Gemini as well as every other coding agent.

Then read `docs/PROJECT_PROGRESS.md`, `docs/TECHNICAL_SPECIFICATION.md`, `docs/AI_CODING_AGENT_GUIDE.md` and `docs/BACKLOG_AND_ACCEPTANCE.md`.

Follow the phase order S0 → S1 → S2 → S3 → S4 → S5 → S6. Do not implement a later phase while an earlier phase has blocking acceptance criteria. Select the next eligible backlog item from the progress ledger, not from assumptions.

For every feature:
1. Declare task ID, scope, non-goals and acceptance criteria.
2. Inspect existing code and tests before editing.
3. Implement the smallest secure vertical slice.
4. Update tests, OpenAPI, migrations, config and docs as applicable.
5. Run checks and report exact commands and outcomes.
6. Create `docs/reports/YYYY-MM-DD_<TASK-ID>_<slug>.md` from the completion report template.
7. Update `docs/PROJECT_PROGRESS.md` in the same change.
8. Mark each criterion PASS / FAIL / NOT RUN with evidence.

Never claim completion without evidence. Preserve deny-by-default, verified tenant context, PostgreSQL RLS, least privilege and auditability. Never enable autonomous write actions or expose direct SQL, shell, filesystem or unrestricted HTTP to an LLM. If the request conflicts with the project contract, stop and explain the conflict instead of silently changing direction.
