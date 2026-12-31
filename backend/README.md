# Ascent API

Run commands from `backend/` after [local setup](../README.md#local-setup). The FastAPI entry point is `app.main:app`.

## Configuration

- For Neon, use a direct `postgresql+asyncpg://USER:PASSWORD@HOST/DATABASE?ssl=verify-full` URL. The API and Alembic use Python’s system trust store to verify the certificate and hostname. No shell export is needed with a trusted public certificate. An explicit `PGSSLROOTCERT` environment variable or `~/.postgresql/root.crt` takes precedence. Install the system CA certificates in minimal container images.
- Use a unique, persistent `SECRET_KEY`. A blank or placeholder key produces an ephemeral key per process. Restarting that process ends existing sessions and multiple workers will not share keys.
- `CORS_ORIGINS` takes comma-separated origins. `FRONTEND_URL` and `BACKEND_URL` are origins without trailing slashes.
- Email and password work without OAuth. To enable Google or GitHub, set both provider credentials in [the environment file](.env.example). Register the corresponding callback URL ending in `/api/auth/oauth/google/callback` or `/api/auth/oauth/github/callback`. Use same-site frontend and API hosts for the temporary HTTP-only cookies. Use HTTPS outside local development.
- `UPLOAD_DIR` must be persistent and private. Do not expose it through a static server or proxy. The default upload limit is 10 MiB. Set a request size limit at the proxy as well.

## Browser sessions

Login returns a bearer access token and sets an HTTP-only refresh cookie scoped to `/api/auth`. Defaults are 15 minutes for access and seven days for each new refresh token. Set `BACKEND_URL` to the external HTTPS API origin for secure cookies. The web app and API must be same-site. Configure the exact web origin in `CORS_ORIGINS`.

`POST /api/auth/refresh` rotates the cookie. Reusing a rotated token or calling `POST /api/auth/logout` revokes that sign-in’s refresh family. Other devices keep their own sign-ins. An issued access token can still be used until it expires while the account remains active.

Rate limits apply per client IP and process. Login allows 10 requests per minute, registration 5, refresh 30 and uploads 20. Configure trusted proxy forwarding before deployment. Multiple workers need a shared limiter to enforce one quota.

## Upgrading existing data

Migrations update the schema. They do not copy listings between branches or run the [local seed](../README.md#optional-sample-data). Changing `backend/.env` affects local processes. To check a deployed catalog, inspect `GET /api/jobs?limit=1` on the API used by the web app. Its `X-Total-Count` header reports the number of open positions.

Run `uv run alembic upgrade head` before accepting applications. Revision `a32b5468d9ce` stops if duplicates exist. At that revision the candidate column still has its original name. Identify affected records before retrying with this query.

```sql
SELECT job_id, student_id, count(*)
FROM job_applications
GROUP BY job_id, student_id
HAVING count(*) > 1;
```

Review each group and preserve the intended status, submission and résumé before retrying. The migration never chooses a record to discard.

Revision `b71d6c029ea4` adds the withdrawn status and an application history table. Stop older API workers before upgrading so all status writes use the new history logic. Existing submissions keep their original dates. Earlier decisions appear with an unknown transition date. Back up the database before downgrading. Downgrade drops change history and stops if withdrawals exist.

Revision `c8e4a1f29b03` renames the `STUDENT` enum value to `CANDIDATE`, the `student_profiles` table to `candidate_profiles`, `job_applications.student_id` to `candidate_id`, and its matching index and unique constraint. Run this migration during maintenance so running API workers stay in sync with the renamed role and column.

Revision `d9f2b3c41e05` creates `refresh_sessions`. Upgrade before running the new API, then sign in again. The current token format requires issuer, audience, token ID and time claims.

The old `/uploads/...` values are storage references. Clients use `GET /api/resumes/{filename}` with a bearer token for PDFs and `GET /api/logos/{filename}` for logos. Legacy UUID-named PDFs remain accessible through existing profile or application references. Unlinked legacy files require a fresh upload. Keep the original directory when deploying the upgrade.

## Tests

Use a dedicated PostgreSQL database, separate from development data. Replace the example credentials with your local ones.

```bash
createdb ascent_test
export TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/ascent_test
DATABASE_URL="$TEST_DATABASE_URL" uv run alembic upgrade head
DATABASE_URL="$TEST_DATABASE_URL" uv run alembic check
uv run python -m unittest discover -s tests -v
```

Without `TEST_DATABASE_URL`, the PostgreSQL tests skip. Session integration tests use PostgreSQL. OAuth tests use simulated provider responses.
