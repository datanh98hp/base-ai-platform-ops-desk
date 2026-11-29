# Backend domain modules

Create cohesive bounded modules here. Keep module dependencies one-way and expose use cases through application-service interfaces.

Target modules:
- identity: principal lifecycle, external OIDC adapter and session mapping.
- tenancy: organizations, memberships and tenant context.
- policy: policy model, PDP and authorization obligations.
- audit: append-only audit events and query service.
- documents: upload, validation, malware scanning and document versions.
- knowledge: ingestion, chunking, vector search, ACL filtering and citations.
- workflows: definitions, runs, tasks, approval orchestration.
- ai_harness: model gateway, tool registry, execution guard and quality telemetry.

A directory is not considered implemented merely because it exists. Add tests, API contracts, migrations, security review and documentation with each feature.
