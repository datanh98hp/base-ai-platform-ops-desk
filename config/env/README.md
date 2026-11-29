# One environment file per environment

Use exactly one real env file for each deployment environment:

- `.env.dev`
- `.env.staging`
- `.env.production`

Create the selected file from its matching example in this directory. The same file is passed to Docker Compose with `--env-file`; Compose interpolates the manifests and explicitly maps only the necessary values into each service.

Do not create separate `app.*.env` files. Do not use the full file as an `env_file:` for every container: that would expose database administrator credentials and JWT secrets to services that do not need them.

## Variable groups

- Compose identity: `COMPOSE_PROJECT_NAME`, `DEPLOY_ENV`.
- PostgreSQL: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `APP_DB_PASSWORD`.
- Backend: `APP_ENV`, `JWT_SECRET`, `JWT_ISSUER`, `JWT_AUDIENCE`, `JWT_ALGORITHM`, `ENABLE_AI_FEATURES`, `ENABLE_AGENT_WRITE_ACTIONS`, `LOG_LEVEL`.
- Frontend public configuration: `NEXT_PUBLIC_API_BASE_URL`. Values with `NEXT_PUBLIC_` are visible to browser users; never put secrets here.
- Deployment: image references, ports and replica counts as appropriate for the environment.

Generate secrets using `openssl rand -hex 32`. Use independent values for every secret and environment. Keep real env files out of source control.

See [deploy/README.md](../../deploy/README.md) for the complete variable table and deployment commands.
