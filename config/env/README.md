# Environment variable reference

Two files are used per environment. Copy the matching examples and edit the local copies:

- `.env.<environment>`: variables consumed by Docker Compose CLI for interpolation.
- `app.<environment>.env`: variables injected into the FastAPI container.

Example:
```sh
cp .env.dev.example .env.dev
cp app.dev.example app.dev.env
```

## Compose variables

| Name | Required | Description |
|---|---:|---|
| COMPOSE_PROJECT_NAME | Recommended | Compose resource namespace; must differ per environment |
| DEPLOY_ENV | Yes | Selects app.dev.env, app.staging.env or app.production.env |
| POSTGRES_DB | Yes | Database name created by PostgreSQL bootstrap |
| POSTGRES_USER | Yes | Database bootstrap/admin account, not the API runtime account |
| POSTGRES_PASSWORD | Yes | Admin password used by PostgreSQL bootstrap and migration job |
| APP_DB_PASSWORD | Yes | Password for ops_runtime role provisioned by database init |
| API_PORT | Dev | Host loopback port for FastAPI (default 8000) |
| WEB_PORT | Dev | Host loopback port for Next.js (default 3000) |
| DB_PORT | Dev | Host loopback PostgreSQL port (default 5432) |
| BACKEND_IMAGE | Staging/production | Backend image reference published by CI |
| FRONTEND_IMAGE | Staging/production | Frontend image reference published by CI |
| STAGING_HTTP_PORT | Staging | Nginx host port (default 8081) |
| API_REPLICAS | Production | Desired API replicas (default 2) |
| WEB_REPLICAS | Production | Desired frontend replicas (default 2) |
| PRODUCTION_HTTP_PORT | Production | Nginx host port (default 80) |

## Application variables

These names are defined in `backend/app/core/config.py`:

| Name | Required | Default | Description |
|---|---:|---|---|
| APP_ENV | No | local | Application environment label |
| JWT_SECRET | Yes | None; minimum 32 chars | JWT HMAC secret |
| JWT_ISSUER | No | ai-ops-desk | Expected issuer |
| JWT_AUDIENCE | No | ai-ops-desk-api | Expected audience |
| JWT_ALGORITHM | No | HS256 | Expected JWT algorithm |
| ENABLE_AI_FEATURES | No | false | AI feature flag |
| ENABLE_AGENT_WRITE_ACTIONS | No | false | Agent write-action flag |
| LOG_LEVEL | No | INFO | Logging verbosity |

Generate random secrets using `openssl rand -hex 32`. Use a separate value for every secret in every environment. Hex values are URL-safe for the current DB URL construction. Do not commit actual environment files or share secrets between environments.

The example files contain only settings currently referenced by the backend Settings model and Compose manifests. Add a variable to these templates only when the application or deployment manifests consume it.
