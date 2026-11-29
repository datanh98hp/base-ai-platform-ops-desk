# Feature Completion Report — ENV-002

- Date: 2026-11-29
- Scope: Consolidate deployment configuration into one env file per environment
- Status: **IMPLEMENTED — STATIC REVIEW; RUNTIME NOT VERIFIED**

## Changes

- Each environment now has one template: `config/env/.env.dev.example`, `.env.staging.example`, `.env.production.example`.
- Removed split `app.*.example` templates and references to separate app env files.
- Compose uses the selected file via `docker compose --env-file ...`.
- The shared Compose manifest explicitly maps settings into API and migration services and only safe public settings into frontend.
- PostgreSQL bootstrap/admin credentials are not passed to API or frontend.
- Frontend `NEXT_PUBLIC_API_BASE_URL` is supplied as a build argument and runtime setting; it must never contain secrets.
- Updated `deploy/README.md`, `config/env/README.md` and `.gitignore`.

## Variable flow

| Service | Receives |
|---|---|
| PostgreSQL | DB name, admin username/password and runtime-role password for bootstrap |
| API | APP/JWT/log/feature settings and ops_runtime DATABASE_URL |
| Migration | APP/JWT/log settings and admin MIGRATION_DATABASE_URL |
| Frontend | NODE_ENV, NEXT_PUBLIC_API_BASE_URL, PORT, HOSTNAME only |

The complete env file is not mounted into each service, to prevent credential overexposure.

## Validation

- Repository tree statically checked for one example env file per environment and removal of split app templates.
- Compose/YAML rendering: NOT RUN.
- Container startup and service env inspection: NOT RUN.
- Build-time Next.js public env behavior: NOT RUN.
- Alembic migration: NOT RUN.
- Existing S0 database runtime-role, RLS and connection-pool tests remain open.

## Security notes

- Generate separate random values for POSTGRES_PASSWORD, APP_DB_PASSWORD and JWT_SECRET in each environment.
- Real env files must remain untracked and injected through protected deployment secrets.
- Never place secrets in NEXT_PUBLIC_* variables.
- API runtime must not receive the PostgreSQL administrator password.
- Keep ENABLE_AGENT_WRITE_ACTIONS=false.

## Rollback

Revert this PR to restore the previous split env templates and service configuration. Do not delete named volumes or database data during rollback.

## Next

Run `docker compose --env-file config/env/.env.<env> -f deploy/docker-compose.yml -f deploy/docker-compose.<env>.yml config` for all three environments, then clean builds, startup, migration and service environment inspection on a Docker host.
