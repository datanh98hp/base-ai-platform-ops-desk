# Deployment configuration

The root `docker-compose.yml` is the shared base. Select exactly one environment overlay.

## Layout

- `compose/dev.yml`: bind-mounted development and hot reload.
- `compose/staging.yml`: production-like images behind Nginx.
- `compose/production.yml`: resource limits and horizontally scalable API/web.
- `env/.env.*.example`: Compose interpolation values, including database credentials.
- `env/app.*.example`: application-only environment variables. They do not contain database administrator credentials.
- `nginx/default.conf`: routes `/api/*` to FastAPI and other paths to Next.js.

## Development

```sh
cp config/env/.env.dev.example config/env/.env.dev
cp config/env/app.dev.example config/env/app.dev.env
# Replace all local placeholders; app JWT_SECRET must be at least 32 characters.
docker compose --env-file config/env/.env.dev -f docker-compose.yml -f config/compose/dev.yml -p opsdesk-dev config
docker compose --env-file config/env/.env.dev -f docker-compose.yml -f config/compose/dev.yml -p opsdesk-dev up --build -d
docker compose --env-file config/env/.env.dev -f docker-compose.yml -f config/compose/dev.yml -p opsdesk-dev --profile migration run --rm migrate
```

Open http://localhost:3000 and http://localhost:8000/health/ready.

## Staging

```sh
cp config/env/.env.staging.example config/env/.env.staging
cp config/env/app.staging.example config/env/app.staging.env
# Inject unique staging credentials and immutable image tags.
docker compose --env-file config/env/.env.staging -f docker-compose.yml -f config/compose/staging.yml -p opsdesk-staging config
docker compose --env-file config/env/.env.staging -f docker-compose.yml -f config/compose/staging.yml -p opsdesk-staging pull
docker compose --env-file config/env/.env.staging -f docker-compose.yml -f config/compose/staging.yml -p opsdesk-staging up -d
docker compose --env-file config/env/.env.staging -f docker-compose.yml -f config/compose/staging.yml -p opsdesk-staging --profile migration run --rm migrate
```

Staging uses its own project, database name, volume and credentials. Use sanitized/non-production data only.

## Production

Build and publish immutable images in CI. Do not use `:latest`. Inject `config/env/.env.production` and `config/env/app.production.env` from a secret manager or deployment system; never commit either file.

```sh
docker compose --env-file config/env/.env.production -f docker-compose.yml -f config/compose/production.yml -p opsdesk-production config
docker compose --env-file config/env/.env.production -f docker-compose.yml -f config/compose/production.yml -p opsdesk-production pull
docker compose --env-file config/env/.env.production -f docker-compose.yml -f config/compose/production.yml -p opsdesk-production up -d --no-build
docker compose --env-file config/env/.env.production -f docker-compose.yml -f config/compose/production.yml -p opsdesk-production --profile migration run --rm migrate
```

Scale stateless tiers independently:

```sh
docker compose --env-file config/env/.env.production -f docker-compose.yml -f config/compose/production.yml -p opsdesk-production up -d --scale api=3 --scale web=2
```

Compose service discovery plus Nginx Docker DNS resolution provides basic request distribution. A single Compose host and Nginx instance are not highly available. For multi-host production, use multiple hosts/edge proxies behind a cloud load balancer or move to Docker Swarm/Kubernetes. Do not publish API or database ports publicly.

## Database isolation and production operations

Project names, database names and named volumes are intentionally distinct: `opsdesk-dev`, `opsdesk-staging`, `opsdesk-production`. Never reuse project names or credentials across environments. Only dev publishes PostgreSQL to loopback. The API receives only the `ops_runtime` URL; administrator credentials are isolated to the one-off `migrate` service.

Prefer managed PostgreSQL in production with private networking, TLS, automated backups, point-in-time recovery and tested restores. If self-hosting, keep one primary; never `--scale db`. PostgreSQL HA/read replicas require database-aware replication/failover, not Compose replica count.

Run migrations as a one-off release job. Back up before schema changes and use expand/contract migrations for zero-downtime releases. The included Nginx listener is HTTP; terminate TLS at a managed edge/load balancer and forward trusted proxy headers.

## Security and go-live checklist

- Real `.env.*` and `app.*.env` files are ignored by Git; use unique strong values and rotate them.
- Never put secrets in image build args, source control, logs or CI output.
- Restrict host firewall to the edge proxy/load balancer.
- Verify database bootstrap creates a non-owner, non-superuser, NOBYPASSRLS runtime role with least privilege.
- Run PostgreSQL RLS negative tests and pooled tenant-context isolation tests. Deployment files do not prove tenant isolation.
- Add external monitoring, alerting, log aggregation, database backup and restore drills.
- The current app has no background worker or distributed queue entrypoint; add them only with explicit idempotent job contracts.
- Load test, verify resource sizing, timeouts, request body limits, backup restore and rollback before production.
