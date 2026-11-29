# Environment deployment guide

The shared Compose base is `docker-compose.yml`; environment overlays and infrastructure settings live under `config/`. See `config/README.md` for exact commands and file templates.

| Environment | Overlay | Database isolation | Exposure |
|---|---|---|---|
| Development | `config/compose/dev.yml` | Dedicated project, volume, DB and credentials | Loopback ports for local development |
| Staging | `config/compose/staging.yml` | Dedicated project, volume, DB and credentials | Nginx staging port |
| Production | `config/compose/production.yml` | Dedicated project, volume, DB and credentials | Edge proxy only; API/database private |

## Architecture

- Backend and frontend use multi-stage images: hot-reload development targets and minimal non-root production targets.
- The API and web tiers are stateless candidates for horizontal scaling using `--scale api=N` and `--scale web=N`.
- Nginx routes `/api/*` to FastAPI and other paths to Next.js. Docker embedded DNS refreshes service addresses.
- Migration/admin DB credentials are isolated to a one-off Compose profile service; the API gets only the runtime DB URL.
- PostgreSQL is not horizontally scalable by increasing Compose replicas. Prefer managed PostgreSQL for production.

A single Compose host and proxy are not highly available. For multi-host HA, place multiple app/edge instances behind an external load balancer or use an orchestrator with health-aware rolling updates. Production requires TLS termination, monitoring, backup/PITR, tested restore and rollback.

## Release gates

1. Render each environment with `docker compose ... config`.
2. Build and start each stack from a clean environment.
3. Apply Alembic migrations as a one-off release job.
4. Verify API readiness, frontend and reverse-proxy routing.
5. Confirm database identities/volumes are isolated and no production DB port is public.
6. Verify runtime DB role, PostgreSQL RLS negative tests and pool tenant-context isolation.
7. Run load tests, resource/capacity checks, backup restore and rollback rehearsal.

This is deployment scaffolding, not a production-readiness certification. Current S0 database isolation and RLS verification remain mandatory.
