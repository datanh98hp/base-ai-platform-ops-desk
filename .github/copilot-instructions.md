# GitHub Copilot Instructions

Read root `AGENTS.md` before every task. It is the canonical source of truth. Then read `docs/PROJECT_PROGRESS.md` to identify the current phase, blockers and next eligible task.

Follow the phase gates and engineering/security requirements in AGENTS.md. Do not implement work from a later phase while an earlier phase has blocking acceptance criteria. For every completed feature, add a dated report under `docs/reports/` using `docs/FEATURE_COMPLETION_REPORT_TEMPLATE.md`, update `docs/PROJECT_PROGRESS.md` in the same PR, and report exact test commands and results. Never claim unrun checks passed. Keep autonomous write actions disabled.
