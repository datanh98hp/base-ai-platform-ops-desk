# Deployment

All Docker Compose definitions live in this directory. Run commands from the repository root.

## Compose files

- `docker-compose.yml`: shared services and networks.
- `docker-compose.dev.yml`: local development overrides (hot reload and loopback ports).
- `docker-compose.staging.yml`: staging overrides and Nginx reverse proxy.
- `docker-compose.production.yml`: production resource limits, replica settings and reverse proxy.

The `config/` directory is reserved for non-Compose configuration only:
- `config/env/`: environment templates and local runtime env files (never commit real secrets).
- `config/nginx/`: Nginx configuration.

## Development

```sh
cp config/env/.env.dev.example config/env/.env.dev
cp config/env/app.dev.example config/env/app.dev.env
# Replace all placeholders. JWT_SECRET must contain at least 32 characters.
docker compose --env-file config/env/.env.dev -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml -p opsdesk-dev config
docker compose --env-file config/env/.env.dev -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml -p opsdesk-dev up --build -d
docker compose --env-file config/env/.env.dev -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml -p opsdesk-dev --profile migration run --rm migrate
```

Open http://localhost:3000 and http://localhost:8000/health/ready.

## Staging

```sh
cp config/env/.env.staging.example config/env/.env.staging
cp config/env/app.staging.example config/env/app.staging.env
# Inject unique staging credentials and immutable image tags.
docker compose --env-file config/env/.env.staging -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml -p opsdesk-staging config
docker compose --env-file config/env/.env.staging -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml -p opsdesk-staging pull
docker compose --env-file config/env/.env.staging -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml -p opsdesk-staging up -d
docker compose --env-file config/env/.env.staging -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml -p opsdesk-staging --profile migration run --rm migrate
```

Use sanitized/non-production data only.

## Production

Inject `config/env/.env.production` and `config/env/app.production.env` from a secret manager or deployment system; never commit them. Build and publish immutable images in CI; do not use `:latest`.

```sh
docker compose --env-file config/env/.env.production -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml -p opsdesk-production config
docker compose --env-file config/env/.env.production -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml -p opsdesk-production pull
docker compose --env-file config/env/.env.production -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml -p opsdesk-production up -d --no-build
docker compose --env-file config/env/.env.production -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml -p opsdesk-production --profile migration run --rm migrate
```

Scale stateless tiers independently:

```sh
docker compose --env-file config/env/.env.production -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml -p opsdesk-production up -d --scale api=3 --scale web=2
```

A single Compose host and Nginx instance are not highly available. Use a managed load balancer or orchestrator for multi-host production. Do not publish API or database ports publicly.

## Isolation and release checklist

- Keep project names, databases, volumes and credentials distinct across environments.
- Only development publishes PostgreSQL to loopback; staging/production expose the edge proxy only.
- API receives the `ops_runtime` database URL; administrator credentials are isolated to the one-off migration service.
- Prefer managed PostgreSQL with private networking, TLS, automated backups, point-in-time recovery and tested restores.
- Verify runtime role privileges, PostgreSQL RLS negative tests and pooled tenant-context isolation.
- Validate each Compose configuration, clean build/startup, migrations, routing, backup restore and rollback before production.
- Never run `docker compose down -v` against staging or production without an approved data-disposal procedure.
