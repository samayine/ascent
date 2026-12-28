# Ascent

Ascent helps candidates find jobs and track applications. Employers publish openings, review submitted résumés and manage hiring decisions. Both sides see the same application status.

[Local setup](#local-setup) · [Screenshots](docs/screenshots/) · [Application architecture](docs/architecture.md) · [API guide](backend/README.md) · [Web app guide](frontend/README.md)

![Ascent home page with job search and the latest openings](docs/screenshots/desktop/home.png)

## For candidates

Search by title, company or location. Filter by job type and remote availability, then save a search by bookmarking its URL. Saved jobs appear in **My job search** with upcoming deadlines for roles you haven’t applied to.

Expand an application to see its status history, cover letter and submitted résumé. Replacing your default résumé affects future applications only. You can withdraw an application while its status is **Applied**, **Reviewed** or **Shortlisted**. Withdrawal is permanent for that posting.

[Application tracker](docs/screenshots/desktop/applications.png) · [Mobile timeline](docs/screenshots/mobile/timeline.png)

## For employers

Create a company profile and publish a job. The hiring overview shows open roles, recent applications and submissions awaiting review. Open a posting to search candidates by name or email, review their documents and update their stage.

Closing a posting stops new applications. You can continue reviewing existing candidates and reopen the role later.

[Hiring overview](docs/screenshots/desktop/hiring-overview.png) · [Candidate pipeline](docs/screenshots/desktop/pipeline.png) · [Mobile review](docs/screenshots/mobile/review.png)

## Local setup

Use Python 3.12, [uv](https://docs.astral.sh/uv/), PostgreSQL 16, Node.js 22.12+ and npm. Run the API and web app in separate terminals from the repository root.

### API

Create a PostgreSQL database named `ascent`. Install dependencies and generate a signing key.

```bash
cd backend
uv sync --locked
cp -n .env.example .env
uv run python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Set `DATABASE_URL` in `backend/.env` to the asyncpg connection URL for your database. Set `SECRET_KEY` to the generated value on first setup. Keep the same key across restarts.

```bash
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8000
```

[API documentation](http://localhost:8000/docs) · [Health check](http://localhost:8000/api/health) · [Configuration and migrations](backend/README.md)

### Web app

```bash
cd frontend
npm ci
npm run dev
```

Open [Ascent](http://localhost:5173). The default API base is `http://localhost:8000/api`. Override it with `VITE_API_URL` in `frontend/.env.local`. Use the same hostname for both servers during development.

### Optional sample data

Use a fresh local database for the fictional accounts. From `backend/`, set the connection URL for your local PostgreSQL role, then migrate, seed and start the API in the same shell.

```bash
createdb ascent_demo
export DATABASE_URL=postgresql+asyncpg://localhost/ascent_demo
export UPLOAD_DIR=uploads/demo
uv run alembic upgrade head
uv run python seed.py
uv run uvicorn app.main:app --port 8000
```

The seed creates six companies, 19 postings, 57 applications and a candidate profile with a sample PDF. It accepts loopback hosts and local PostgreSQL sockets only. A repeat run keeps the original dates and any changes you made. If you used the earlier sample data or want fresh deadlines, choose a new database name for both commands.

All sample accounts use `password123`. Keep these accounts on an isolated local instance.

1. Sign in as `candidate@example.com` and expand **Software Engineer** to see Alex Morgan’s application history. The **Data Science Intern** opening is available to try applying with the default résumé.
2. In a private window, sign in as `employer1@example.com`. Open **Software Engineer** at Relaybase and expand Alex Morgan to review the same submission. You can also shortlist the new internship application.
3. Refresh the candidate dashboard to see the decision. Sign in as `employer2@example.com` to see Emberline’s separate postings.

## Development

The React client calls a FastAPI service backed by PostgreSQL. The [architecture guide](docs/architecture.md) covers authorization, concurrent updates, file access and deployment considerations.

Run the [API checks](backend/README.md#tests) against a dedicated test database and the [web checks](frontend/README.md#checks) with Playwright. See [GitHub milestones](https://github.com/samayine/ascent/milestones) for planned work.
