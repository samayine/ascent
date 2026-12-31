# Ascent web app

The React 19 client uses TypeScript, Vite, React Router and Tailwind CSS 3. Start with the [local setup](../README.md#local-setup).

## Site configuration

Set `VITE_API_URL` and `VITE_SUPPORT_EMAIL` in `.env.local` for development or in the build environment for deployment. The API URL defaults to `http://localhost:8000/api`. The support address appears on the privacy and terms pages. If no address is set, those pages direct questions to the site operator.

Use a monitored public inbox and review the data handling and retention text against the deployment before accepting applications. Rebuild the web app after changing these settings.

On Vercel, set the project root to `frontend/`. The [routing configuration](vercel.json) serves the app entry point on direct visits to React Router paths. After deployment, open `/jobs` in a new tab and refresh a listing to verify [deep linking](https://vercel.com/docs/frameworks/frontend/vite#using-vite-to-make-spas).

## Checks

Run these commands from `frontend/`.

```bash
npm ci
npm run lint -- --deny-warnings
npm run build
npx playwright install chromium
npm run test:e2e
```

`npm run test:e2e` starts Vite on port 5194 and supplies API responses from test fixtures. It needs no running database or OAuth credentials. To use installed Google Chrome for either suite, prefix the command with `PLAYWRIGHT_CHANNEL=chrome`.

### Live hiring workflow

Run the [hiring test](live/hiring.spec.ts) from `frontend/` after installing the web dependencies and browser above. Use a non-root account with Bash, uv, and PostgreSQL 16 server tools. Set `PG_BIN` to the directory containing `initdb` and `pg_ctl` if `pg_config --bindir` does not locate them.

```bash
uv sync --locked --project ../backend
npm run test:live
```

The runner creates a private PostgreSQL cluster under `/tmp`, applies migrations and loads fictional accounts. FastAPI starts on `127.0.0.1:8095` and Vite on `127.0.0.1:5195`. Keep both ports free. The API uses a temporary signing key and upload directory. It ignores `backend/.env` and inherited credentials.

Two browser sessions save a job, submit and download a PDF, shortlist the candidate and check the timeline after a reload. Each session also checks that signing out survives a reload. CI reports the failing step with traces, screenshots and video disabled. The runner stops the servers and removes the temporary database, uploads and test results on exit.

## Search behavior

A URL such as `/jobs?job_type=internship&is_remote=true&sort=salary&page=2` restores the search. Each page requests 12 results. Changing a filter starts on page one. Search requests are cancelled when the query changes. The total comes from the API's `X-Total-Count` response header.
