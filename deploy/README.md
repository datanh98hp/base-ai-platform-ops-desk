# Deployment guide

This directory contains the Docker Compose deployment definitions. Run all commands from the repository root.

## 1. File responsibilities

| File | Purpose |
|---|---|
| `docker-compose.yml` | Shared services: PostgreSQL, FastAPI, Next.js, migration job, networks, volumes and health checks |
| `docker-compose.dev.yml` | Development override: hot reload, source bind mounts and localhost-only ports |
| `docker-compose.staging.yml` | Staging override: production-like app settings and Nginx ingress |
| `docker-compose.production.yml` | Production resource limits, replica defaults and Nginx ingress |

Only non-Compose configuration belongs in `config/`:
- `config/env/`: environment templates and private local environment files.
- `config/nginx/default.conf`: Nginx routing configuration.

Compose files are layered: always pass the shared base first, then exactly one environment override.

## 2. Environment variables

There are two separate env files per environment.

### Compose/deployment variables: `config/env/.env.<environment>`

These values are read by the Compose CLI to interpolate `${...}` expressions in YAML. They configure the project name, database bootstrap, image tags and published ports.

| Variable | Required | Meaning | Example / guidance |
|---|---:|---|---|
| `COMPOSE_PROJECT_NAME` | Recommended | Namespaces containers, networks and named volumes | Unique value: `opsdesk-dev`, `opsdesk-staging`, `opsdesk-production` |
| `DEPLOY_ENV` | Yes | Selects the matching API env file | `dev`, `staging`, `production` |
| `POSTGRES_DB` | Yes | Database created by PostgreSQL image | Use a different DB name per environment |
| `POSTGRES_USER` | Yes | Bootstrap/admin DB user | Not the API runtime user |
| `POSTGRES_PASSWORD` | Yes | Bootstrap/admin DB password; used by the migration job | Unique random secret per environment |
| `APP_DB_PASSWORD` | Yes | Password for the `ops_runtime` DB role provisioned by the DB init script | Unique random secret; use URL-safe hex characters |
| `API_PORT` | Dev only | Host loopback port mapped to API port 8000 | Default `8000` |
| `WEB_PORT` | Dev only | Host loopback port mapped to web port 3000 | Default `3000` |
| `DB_PORT` | Dev only | Host loopback port mapped to PostgreSQL 5432 | Default `5432`; never expose publicly |
| `BACKEND_IMAGE` | Staging/production | Published backend image reference | Use immutable version or digest, not `:latest` |
| `FRONTEND_IMAGE` | Staging/production | Published frontend image reference | Use immutable version or digest, not `:latest` |
| `STAGING_HTTP_PORT` | Staging | Host port for staging Nginx | Default `8081` |
| `API_REPLICAS` | Production | Desired API replica count in Compose deploy configuration | Default `2` |
| `WEB_REPLICAS` | Production | Desired web replica count in Compose deploy configuration | Default `2` |
| `PRODUCTION_HTTP_PORT` | Production | Host port for production Nginx | Default `80`; prefer TLS termination at trusted edge |

### Application variables: `config/env/app.<environment>.env`

These are passed to the FastAPI application container via Compose `env_file`. They are not used for Compose interpolation.

| Variable | Required | Default / allowed values | Meaning |
|---|---:|---|---|
| `APP_ENV` | Yes | `development`, `staging`, `production` | Application environment label |
| `JWT_SECRET` | Yes | At least 32 characters | HMAC signing/verification secret; unique per environment |
| `JWT_ISSUER` | No | `ai-ops-desk` | Expected JWT issuer |
| `JWT_AUDIENCE` | No | `ai-ops-desk-api` | Expected JWT audience |
| `JWT_ALGORITHM` | No | `HS256` | JWT algorithm; must match the token issuer |
| `ENABLE_AI_FEATURES` | No | `false` | Feature flag; keep disabled until AI controls are accepted |
| `ENABLE_AGENT_WRITE_ACTIONS` | No | `false` | Agent write permission; keep disabled |
| `LOG_LEVEL` | No | `DEBUG` for dev, `INFO` otherwise | Application log verbosity |

The variables above are based on the current backend Settings model and Compose manifests. Do not add arbitrary settings here unless the application actually reads them.

### Generate secrets

On Linux/macOS with OpenSSL:

```sh
openssl rand -hex 32
```

Generate separate values for each of `POSTGRES_PASSWORD`, `APP_DB_PASSWORD` and `JWT_SECRET`, and for each environment. Hex output avoids special characters that would otherwise need URL encoding in the current database URL construction. Never reuse a production secret in staging or development.

## 3. First-time setup — development

```sh
cp config/env/.env.dev.example config/env/.env.dev
cp config/env/app.dev.example config/env/app.dev.env
```

Edit both files and replace every placeholder. Then validate the merged configuration:

```sh
docker compose --env-file config/env/.env.dev \
  -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml \
  -p opsdesk-dev config
```

Build and start:

```sh
docker compose --env-file config/env/.env.dev \
  -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml \
  -p opsdesk-dev up --build -d
```

Apply database migrations as a one-off task:

```sh
docker compose --env-file config/env/.env.dev \
  -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml \
  -p opsdesk-dev --profile migration run --rm migrate
```

Check services and logs:

```sh
docker compose --env-file config/env/.env.dev \
  -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml \
  -p opsdesk-dev ps

docker compose --env-file config/env/.env.dev \
  -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml \
  -p opsdesk-dev logs -f api web db
```

Open the web app at http://localhost:3000, API at http://localhost:8000 and readiness at http://localhost:8000/health/ready.

## 4. Staging deployment

1. Copy `.env.staging.example` to `.env.staging` and `app.staging.example` to `app.staging.env`.
2. Set unique staging DB and JWT secrets.
3. Set `BACKEND_IMAGE` and `FRONTEND_IMAGE` to images published by CI. Use a versioned tag or digest.
4. Ensure staging uses a separate host/database/volume from production and sanitized test data.

```sh
docker compose --env-file config/env/.env.staging \
  -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml \
  -p opsdesk-staging config

docker compose --env-file config/env/.env.staging \
  -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml \
  -p opsdesk-staging pull

docker compose --env-file config/env/.env.staging \
  -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml \
  -p opsdesk-staging up -d

docker compose --env-file config/env/.env.staging \
  -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml \
  -p opsdesk-staging --profile migration run --rm migrate
```

Staging ingress listens on `STAGING_HTTP_PORT` (default 8081). Only expose it through an approved firewall/reverse-proxy path.

## 5. Production deployment

Before first deployment:
- Provision a production secret store and inject `config/env/.env.production` and `config/env/app.production.env` at deploy time.
- Publish and pin immutable backend/frontend images.
- Prefer managed PostgreSQL with private networking, TLS, automated backups, point-in-time recovery and tested restores.
- Configure TLS at a trusted external load balancer/ingress. The bundled Nginx config listens on HTTP.
- Verify monitoring, alerting, backup restoration and rollback procedures.

```sh
docker compose --env-file config/env/.env.production \
  -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml \
  -p opsdesk-production config

docker compose --env-file config/env/.env.production \
  -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml \
  -p opsdesk-production pull

docker compose --env-file config/env/.env.production \
  -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml \
  -p opsdesk-production up -d --no-build

docker compose --env-file config/env/.env.production \
  -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml \
  -p opsdesk-production --profile migration run --rm migrate
```

Scale stateless services when capacity requires it:

```sh
docker compose --env-file config/env/.env.production \
  -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml \
  -p opsdesk-production up -d --scale api=3 --scale web=2
```

Compose `deploy.replicas` is not a multi-host orchestrator guarantee in every Compose implementation; verify the behavior of the installed Docker Compose version. A single Compose host and Nginx instance are not highly available. For multi-host HA, use an external load balancer and an orchestrator such as Docker Swarm or Kubernetes. Do not scale PostgreSQL by setting replicas.

## 6. Operations

```sh
# Stop containers but preserve volumes/data
docker compose --env-file config/env/.env.dev -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml -p opsdesk-dev down

# Follow logs
docker compose --env-file config/env/.env.dev -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml -p opsdesk-dev logs -f

# List services
docker compose --env-file config/env/.env.dev -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml -p opsdesk-dev ps
```

Do not use `down -v` on staging/production: it deletes named volumes and can destroy database data.

## 7. Security and release checklist

- Real `.env.*` and `app.*.env` files must never be committed. Store secrets in a secret manager or protected deployment variables.
- Use distinct project names, database names, credentials and volumes for all environments.
- Only development publishes PostgreSQL/API/web to loopback. Staging/production expose the proxy only.
- The API receives only the `ops_runtime` DB URL; admin credentials are isolated to the migration service.
- Verify the runtime DB role is non-owner, non-superuser and NOBYPASSRLS; run RLS negative tests and pooled tenant-context isolation tests.
- Validate Compose rendering, clean builds/startup, Alembic migration, API readiness, frontend routing, backup restore and rollback.
- Keep `ENABLE_AGENT_WRITE_ACTIONS=false` until security, execution and quality gates have been separately accepted.
- This guide documents configuration; it does not certify production readiness.
