# Environment deployment guide

All Compose manifests are stored in `deploy/`:
- `deploy/docker-compose.yml`: shared base services.
- `deploy/docker-compose.dev.yml`: development override.
- `deploy/docker-compose.staging.yml`: staging override.
- `deploy/docker-compose.production.yml`: production override.

The `config/` directory contains non-Compose configuration only: environment templates under `config/env/` and Nginx configuration under `config/nginx/`. See [deploy/README.md](../deploy/README.md) for exact commands.

| Environment | Compose manifest | Database isolation | Exposure |
|---|---|---|---|
| Development | `deploy/docker-compose.yml` + `deploy/docker-compose.dev.yml` | Dedicated project, volume, DB and credentials | Loopback ports for local development |
| Staging | `deploy/docker-compose.yml` + `deploy/docker-compose.staging.yml` | Dedicated project, volume, DB and credentials | Nginx staging port |
| Production | `deploy/docker-compose.yml` + `deploy/docker-compose.production.yml` | Dedicated project, volume, DB and credentials | Edge proxy only; API/database private |

## Architecture

- Backend and frontend use multi-stage images: hot-reload development targets and minimal non-root production targets.
- API and web tiers are stateless candidates for horizontal scaling using `--scale api=N` and `--scale web=N`.
- Nginx routes `/api/*` to FastAPI and other paths to Next.js.
- Migration/admin DB credentials are isolated to a one-off Compose profile service; API receives only the runtime DB URL.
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
