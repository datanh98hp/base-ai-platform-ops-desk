# Environment deployment guide

The shared Compose base is `docker-compose.yml`; environment-specific overlays and proxy settings live under `config/`. Follow `config/README.md` for exact commands.

| Environment | Compose overlay | Database isolation | Exposure |
|---|---|---|---|
| Development | `config/compose/dev.yml` | Dedicated project, volume and DB name | Loopback ports for local development |
| Staging | `config/compose/staging.yml` | Dedicated project, volume, DB and credentials | Nginx staging port |
| Production | `config/compose/production.yml` | Dedicated production DB/volume/credentials | Edge proxy only; DB/API private |

## Deployment model

- Backend and frontend are built as separate multi-stage images. Development targets include hot reload; production targets run minimal non-root images.
- The API and web tiers are stateless candidates for horizontal scaling. Use `--scale api=N` and `--scale web=N`; do not scale PostgreSQL with Compose.
- Nginx routes `/api/*` to FastAPI and other paths to Next.js. Docker embedded DNS refreshes service addresses.
- A single Compose host and single Nginx container are not highly available. For production HA, put multiple app hosts/edge proxies behind an external load balancer, or adopt an orchestrator with health-aware rolling updates.
- Prefer managed PostgreSQL for production. If self-hosting, establish backup, PITR, restore tests, monitoring, TLS and a database-native HA strategy.

## Release gates

1. Validate the rendered config with `docker compose ... config`.
2. Build and run the images in a clean environment.
3. Apply Alembic migrations as a one-off job.
4. Verify `/health/live` and `/health/ready`, API and frontend routing.
5. Confirm separate database identities/volumes and no public database port.
6. Verify runtime DB role, PostgreSQL RLS negative tests and pool tenant-context isolation.
7. Run load tests, resource/capacity checks, backup restore and rollback rehearsal before production.

This guide is deployment scaffolding, not a production-readiness certification. Current S0 database isolation and RLS verification remain mandatory.
