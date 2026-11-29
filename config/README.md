# Deployment configuration

This directory contains environment overlays and infrastructure configuration. The root `docker-compose.yml` is the shared base; select exactly one overlay per deployment.

## Layout

- `compose/dev.yml`: bind-mounted development workflow.
- `compose/staging.yml`: production-like images behind an Nginx reverse proxy.
- `compose/production.yml`: production resource limits and horizontally scalable API/web services.
- `env/.env.*.example`: safe templates; copy to the matching `.env.*` file and inject real secrets.
- `nginx/default.conf`: routes `/api/*` to FastAPI and all other paths to Next.js.

## First-time setup

Copy one template, then replace every placeholder with unique values:

```sh
cp config/env/.env.dev.example config/env/.env.dev
docker compose --env-file config/env/.env.dev -f docker-compose.yml -f config/compose/dev.yml -p opsdesk-dev config
docker compose --env-file config/env/.env.dev -f docker-compose.yml -f config/compose/dev.yml -p opsdesk-dev up --build -d
docker compose --env-file config/env/.env.dev -f docker-compose.yml -f config/compose/dev.yml -p opsdesk-dev exec api alembic upgrade head
```

Open the frontend at http://localhost:3000 and API health at http://localhost:8000/health/ready.

## Staging

```sh
cp config/env/.env.staging.example config/env/.env.staging
# Replace image names and inject unique staging credentials.
docker compose --env-file config/env/.env.staging -f docker-compose.yml -f config/compose/staging.yml -p opsdesk-staging config
docker compose --env-file config/env/.env.staging -f docker-compose.yml -f config/compose/staging.yml -p opsdesk-staging pull
docker compose --env-file config/env/.env.staging -f docker-compose.yml -f config/compose/staging.yml -p opsdesk-staging up -d
docker compose --env-file config/env/.env.staging -f docker-compose.yml -f config/compose/staging.yml -p opsdesk-staging run --rm api alembic upgrade head
```

Staging uses its own project name, database name, volume and credentials. Use sanitized/non-production data only.

## Production

Build and publish immutable, versioned images in CI. Never use `:latest` for a release. Inject `config/env/.env.production` from a secret manager or deployment system; do not commit it.

```sh
docker compose --env-file config/env/.env.production -f docker-compose.yml -f config/compose/production.yml -p opsdesk-production config
docker compose --env-file config/env/.env.production -f docker-compose.yml -f config/compose/production.yml -p opsdesk-production pull
docker compose --env-file config/env/.env.production -f docker-compose.yml -f config/compose/production.yml -p opsdesk-production up -d --no-build
docker compose --env-file config/env/.env.production -f docker-compose.yml -f config/compose/production.yml -p opsdesk-production run --rm api alembic upgrade head
```

Scale stateless application services independently:

```sh
docker compose --env-file config/env/.env.production -f docker-compose.yml -f config/compose/production.yml -p opsdesk-production up -d --scale api=3 --scale web=2
```

Compose provides service discovery and DNS round-robin; Nginx uses Docker's embedded DNS resolver so it can refresh service addresses. For multiple hosts, high availability, rolling deployment and true edge load-balancer redundancy, run multiple Compose stacks/hosts behind a cloud load balancer or move to Docker Swarm/Kubernetes. Do not publish API or database ports publicly.

## Database isolation and operations

Compose project names and volume names are intentionally distinct: `opsdesk-dev`, `opsdesk-staging`, and `opsdesk-production`. Never reuse a project name across environments. Do not point two environments at the same database or volume. Keep database on the private `data` network; only dev publishes it to loopback for local tooling.

For production, prefer a managed PostgreSQL service with private networking, TLS, automated backups, point-in-time recovery and tested restore procedures. If running PostgreSQL in Compose, keep one primary instance; do not use `--scale db`. PostgreSQL HA/read replicas require a database-aware replication/failover design, not Compose replica count.

Run migrations as a one-off release job before shifting traffic. Back up before schema changes and use expand/contract migrations for zero-downtime releases. Configure external TLS termination at the edge/load balancer; the included Nginx listener is HTTP inside the deployment network.

## Security and housekeeping

- Copy templates to `.env.dev`, `.env.staging`, `.env.production`; these real files must stay untracked.
- Use unique, strong passwords and rotate them. Never place secrets in image build args, source control, logs or CI output.
- Restrict host firewall rules to the edge proxy/load balancer.
- Add external monitoring, alerting, log aggregation, database backup and restore drills before production go-live.
- Configure database runtime credentials separately from migration/admin credentials. Verify the bootstrap script provisions `ops_runtime` with least privilege and that RLS tests pass; deployment files alone do not prove tenant isolation.
- The current app does not yet define a background worker service or distributed task queue. Add one only with an explicit worker entrypoint, idempotent jobs and queue infrastructure.
- Review actual health checks, upload size, timeouts, resource limits and capacity under load before production.
