# Deployment guide

Run all commands from the repository root. Each environment uses exactly ONE environment file:

- `config/env/.env.dev`
- `config/env/.env.staging`
- `config/env/.env.production`

The matching `.example` file is a template, not a second runtime file. The same file is read by Docker Compose for interpolation. Compose then passes only the required variables to each container using explicit `environment:` mappings. We deliberately do not mount the entire env file into every container: database admin credentials must never be exposed to the frontend.

## Compose files

| File | Purpose |
|---|---|
| `docker-compose.yml` | Shared PostgreSQL, API, migration job, frontend, networks, volumes and health checks |
| `docker-compose.dev.yml` | Hot reload, source mounts and localhost-only development ports |
| `docker-compose.staging.yml` | Staging ingress and production-like app settings |
| `docker-compose.production.yml` | Resource limits, replica settings and production ingress |

Only non-Compose settings belong in `config/`: environment files under `config/env/` and Nginx configuration under `config/nginx/`.

## 1. Create the one environment file

Development:
```sh
cp config/env/.env.dev.example config/env/.env.dev
```

Staging:
```sh
cp config/env/.env.staging.example config/env/.env.staging
```

Production:
```sh
cp config/env/.env.production.example config/env/.env.production
```

Edit only that one copied file for the selected environment. Replace every placeholder and generate unique secrets. Never commit the real `.env.dev`, `.env.staging` or `.env.production` files.

Generate a 32-byte random hex secret:
```sh
openssl rand -hex 32
```

Generate separate values for `POSTGRES_PASSWORD`, `APP_DB_PASSWORD` and `JWT_SECRET`; never reuse secrets between environments. Hex values are URL-safe for the current PostgreSQL URL construction.

## 2. Environment variable reference

All values are stored together in the single environment file.

### Compose, database and deployment

| Variable | Required | Purpose |
|---|---:|---|
| `COMPOSE_PROJECT_NAME` | Recommended | Unique namespace for containers, networks and volumes |
| `DEPLOY_ENV` | Yes | Environment selector: `dev`, `staging`, `production` |
| `POSTGRES_DB` | Yes | Database name |
| `POSTGRES_USER` | Yes | PostgreSQL bootstrap/admin account; not used by API runtime |
| `POSTGRES_PASSWORD` | Yes | Admin password, used by DB bootstrap and migration job |
| `APP_DB_PASSWORD` | Yes | Password for the least-privilege `ops_runtime` DB role |
| `BACKEND_IMAGE` | Staging/production | Backend image published by CI; use immutable version/digest |
| `FRONTEND_IMAGE` | Staging/production | Frontend image published by CI; use immutable version/digest |
| `API_PORT` | Dev | Host loopback API port, default 8000 |
| `WEB_PORT` | Dev | Host loopback frontend port, default 3000 |
| `DB_PORT` | Dev | Host loopback PostgreSQL port, default 5432 |
| `STAGING_HTTP_PORT` | Staging | Nginx host port, default 8081 |
| `API_REPLICAS` | Production | API replica target, default 2 |
| `WEB_REPLICAS` | Production | Frontend replica target, default 2 |
| `PRODUCTION_HTTP_PORT` | Production | Nginx host port, default 80 |

### Backend application settings

These are declared in `backend/app/core/config.py` and mapped explicitly to API and migration containers.

| Variable | Required | Default / purpose |
|---|---:|---|
| `APP_ENV` | No | Environment label; development/staging/production |
| `JWT_SECRET` | Yes | At least 32 characters; unique per environment |
| `JWT_ISSUER` | No | `ai-ops-desk` |
| `JWT_AUDIENCE` | No | `ai-ops-desk-api` |
| `JWT_ALGORITHM` | No | `HS256`; must match token issuer |
| `ENABLE_AI_FEATURES` | No | `false` until AI security controls are accepted |
| `ENABLE_AGENT_WRITE_ACTIONS` | No | Keep `false`; autonomous writes remain disabled |
| `LOG_LEVEL` | No | `DEBUG` for dev, `INFO` for staging/production |

### Frontend settings

| Variable | Purpose |
|---|---|
| `NEXT_PUBLIC_API_BASE_URL` | Browser-visible API base URL; normally `/api` |

Anything prefixed with `NEXT_PUBLIC_` is public and may be embedded into the browser bundle. Never put credentials, tokens or private endpoints containing secrets in such variables. This variable is supplied as a Docker build argument because Next.js public variables are compiled into the frontend build.

The Compose file intentionally maps variables per service:
- PostgreSQL receives its bootstrap credentials.
- FastAPI receives application settings and only the `ops_runtime` database URL.
- The one-off migration job receives application settings and the admin migration URL.
- Frontend receives only `NODE_ENV`, `NEXT_PUBLIC_API_BASE_URL` and web runtime settings; it never receives database credentials or JWT secret.

## 3. Development

```sh
docker compose --env-file config/env/.env.dev \
  -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml \
  config

docker compose --env-file config/env/.env.dev \
  -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml \
  up --build -d

docker compose --env-file config/env/.env.dev \
  -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml \
  --profile migration run --rm migrate
```

Open frontend at http://localhost:3000, API at http://localhost:8000 and readiness at http://localhost:8000/health/ready.

## 4. Staging

Set unique staging secrets and immutable image references in `config/env/.env.staging`.

```sh
docker compose --env-file config/env/.env.staging \
  -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml config

docker compose --env-file config/env/.env.staging \
  -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml pull

docker compose --env-file config/env/.env.staging \
  -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml up -d

docker compose --env-file config/env/.env.staging \
  -f deploy/docker-compose.yml -f deploy/docker-compose.staging.yml \
  --profile migration run --rm migrate
```

Use sanitized/non-production data. Staging ingress listens on `STAGING_HTTP_PORT` (default 8081).

## 5. Production

Inject `config/env/.env.production` securely from a secret manager or protected deployment variables. Publish immutable images in CI; do not use `:latest`. Prefer managed PostgreSQL with private networking, TLS, automated backups, point-in-time recovery and tested restores.

```sh
docker compose --env-file config/env/.env.production \
  -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml config

docker compose --env-file config/env/.env.production \
  -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml pull

docker compose --env-file config/env/.env.production \
  -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml up -d --no-build

docker compose --env-file config/env/.env.production \
  -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml \
  --profile migration run --rm migrate
```

Scale stateless tiers when required:
```sh
docker compose --env-file config/env/.env.production \
  -f deploy/docker-compose.yml -f deploy/docker-compose.production.yml \
  up -d --scale api=3 --scale web=2
```

A single Compose host and Nginx instance are not highly available. Multi-host production needs an external load balancer and an orchestrator. Do not scale PostgreSQL using Compose replicas.

## 6. Operations

Use the same `--env-file` and manifest pair for every operation:

```sh
docker compose --env-file config/env/.env.dev -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml ps
docker compose --env-file config/env/.env.dev -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml logs -f api web db
docker compose --env-file config/env/.env.dev -f deploy/docker-compose.yml -f deploy/docker-compose.dev.yml down
```

`down` preserves named volumes. Never use `down -v` on staging/production unless approved data destruction is intended.

## 7. Release and security checklist

- Exactly one real env file per environment; never commit it.
- Use unique project names, DB names, volumes and credentials.
- Keep production API and DB ports private; expose only approved ingress.
- Confirm frontend receives no database/JWT secrets.
- Verify runtime DB role is non-owner, non-superuser and NOBYPASSRLS; run RLS negative tests and pooled tenant-context isolation tests.
- Validate Compose rendering, clean builds/startup, Alembic migrations, routing, backup restore and rollback.
- Keep `ENABLE_AGENT_WRITE_ACTIONS=false` until the security, execution and quality gates are accepted.
- This guide describes configuration; it does not certify production readiness.
