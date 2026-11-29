# Continue Coding Rules

Root AGENTS.md is mandatory and authoritative. Read docs/PROJECT_PROGRESS.md before selecting work. Implement only the next eligible backlog task in the current phase. Read technical specification, AI coding guide, backlog and relevant ADRs.

Preserve security invariants: verified identity and tenant membership, deny-by-default policy, PostgreSQL RLS, least privilege, auditability, no direct DB/shell/filesystem/unrestricted HTTP for LLMs, no autonomous write actions. Each feature must include relevant tests, API/config/docs updates, exact test evidence, a dated completion report in docs/reports/ and an update to docs/PROJECT_PROGRESS.md. Mark unknown/unrun checks NOT RUN.
