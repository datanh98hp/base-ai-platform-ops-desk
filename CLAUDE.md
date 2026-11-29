# Claude Code Instructions

Read `AGENTS.md` before acting. It is the canonical project policy for all coding agents.

Read the current state in `docs/PROJECT_PROGRESS.md`, then the technical specification, coding-agent guide, backlog and relevant ADRs. Work only on the next eligible task in the current phase. Follow the required workflow, security invariants, tests, completion-report process and progress-ledger update in `AGENTS.md`.

Do not skip phase gates, claim unrun tests passed, enable autonomous write actions, weaken tenant isolation or create unreviewed privilege paths. Every completed feature requires a dated report under `docs/reports/` and an updated progress ledger in the same PR.
