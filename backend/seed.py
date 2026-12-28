"""Populate an isolated local Ascent database with a complete hiring workflow."""

import asyncio
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import async_session_maker, engine
from app.models.job import ApplicationChange, ApplicationStatus, Company, Job, JobApplication
from app.models.user import CandidateProfile, User, UserRole
from app.services.resumes import resume_path
from app.utils.security import hash_password
from sample_data.catalog import APPLICANTS, EMPLOYERS, POSTINGS

ASSETS = Path(__file__).parent / "sample_data"
# A stable ID distinguishes a completed seed from an unrelated account with the same email.
ALEX_ID = UUID("975137f6-94bc-46bc-8b62-ded9e952684a")

ALEX_APPLICATIONS = [
    (
        "Software Engineer",
        "shortlisted",
        3,
        (
            "At Quarry Street Labs I built a release dashboard that linked failed deployments to service logs. "
            "I’d love to bring that experience to Relaybase and help engineers find the cause of an alert faster."
        ),
    ),
    (
        "Web Developer",
        "reviewed",
        4,
        "I built an accessible campus shuttle planner and would love to work on live ferry schedules.",
    ),
    (
        "Platform Intern",
        "applied",
        5,
        "I enjoy turning confusing import errors into clear instructions that people can act on.",
    ),
    (
        "Creative Developer",
        "accepted",
        9,
        "I’d like to make the archive easy to explore with a keyboard or a screen reader.",
    ),
    (
        "Python Developer",
        "withdrawn",
        12,
        "I’ve built validation tools that catch inconsistent records before they reach a reporting dashboard.",
    ),
    (
        "API Developer",
        "rejected",
        20,
        "I worked on an event ingestion API and added regression tests for duplicate deliveries.",
    ),
]

# The first applicant is the newest. Older postings include completed decisions.
PIPELINES = {
    "Software Engineer": [
        "applied",
        "reviewed",
        "shortlisted",
        "applied",
        "reviewed",
        "applied",
        "shortlisted",
        "reviewed",
        "applied",
        "rejected",
        "shortlisted",
        "reviewed",
        "applied",
        "rejected",
        "accepted",
        "reviewed",
    ],
    "Frontend Engineer": ["applied"] * 4 + ["reviewed"] * 2,
    "Data Science Intern": ["applied"] * 3 + ["reviewed"] * 3 + ["shortlisted"] * 2,
    "Technical Writer": ["applied", "reviewed", "shortlisted", "rejected"],
    "QA Engineer": ["applied"] * 3 + ["reviewed"] * 2 + ["shortlisted", "accepted", "rejected"],
    "DevOps Intern": ["reviewed", "shortlisted", "accepted", "rejected", "rejected"],
    "API Developer": ["accepted", "rejected", "rejected", "rejected"],
}

HISTORY = {
    "applied": [],
    "reviewed": ["reviewed"],
    "shortlisted": ["reviewed", "shortlisted"],
    "accepted": ["reviewed", "shortlisted", "accepted"],
    "rejected": ["reviewed", "rejected"],
    "withdrawn": ["withdrawn"],
}


def local_database(url: URL) -> bool:
    if "host" in url.query:
        socket = url.query["host"]
        return url.host is None and isinstance(socket, str) and socket.startswith("/")
    return url.host in ("localhost", "127.0.0.1", "::1")


def application(
    job: Job,
    candidate: User,
    stage: str,
    submitted: datetime,
    until: datetime,
    letter: str,
    resume: str | None = None,
) -> JobApplication:
    steps = HISTORY[stage]
    interval = (until - submitted) / (len(steps) + 1)
    changes = [
        ApplicationChange(status=ApplicationStatus(step), changed_at=submitted + interval * i)
        for i, step in enumerate(steps, 1)
    ]
    return JobApplication(
        job=job,
        candidate=candidate,
        status=ApplicationStatus(stage),
        applied_at=submitted,
        updated_at=changes[-1].changed_at if changes else submitted,
        changes=changes,
        cover_letter=letter,
        resume_url=resume,
    )


async def populate(db: AsyncSession, files: list[Path]) -> bool:
    if await db.get(User, ALEX_ID):
        return False
    if await db.scalar(select(User.id).limit(1)):
        raise ValueError("Use an empty local database for sample data. Existing users were left unchanged.")

    now = datetime.now(UTC)
    joined = now - timedelta(days=60)
    password = hash_password("password123")

    def account(name: str, email: str, role: UserRole) -> User:
        first, last = name.split()
        return User(
            first_name=first,
            last_name=last,
            email=f"{email}@example.com",
            role=role,
            hashed_password=password,
            created_at=joined,
            updated_at=joined,
        )

    def copy_asset(source: str, path: Path) -> str:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as target:
            files.append(path)
            target.write((ASSETS / source).read_bytes())
        return f"/uploads/{path.name}"

    companies = {}
    for i, (key, employer) in enumerate(EMPLOYERS.items(), 1):
        owner = account(employer.owner, f"employer{i}", UserRole.EMPLOYER)
        companies[key] = Company(
            name=employer.name,
            owner=owner,
            location=employer.location,
            industry=employer.industry,
            description=employer.description,
            created_at=joined,
            logo_url=copy_asset(f"{key}.png", Path(settings.UPLOAD_DIR) / f"{uuid4()}.png"),
        )

    jobs = {}
    for posting in POSTINGS:
        company = companies[posting.employer]
        posted = now - timedelta(days=posting.days_open)
        jobs[posting.title] = Job(
            title=posting.title,
            company=company,
            poster=company.owner,
            status=posting.status,
            job_type=posting.kind,
            location=posting.location,
            is_remote=posting.location == "Remote",
            description=posting.description,
            requirements=posting.requirements,
            salary_min=posting.salary[0],
            salary_max=posting.salary[1],
            created_at=posted,
            updated_at=posted,
            deadline=now + timedelta(days=posting.days_left),
        )
    db.add_all(jobs.values())

    alex = account("Alex Morgan", "candidate", UserRole.CANDIDATE)
    alex.id = ALEX_ID
    resume = copy_asset("alex-morgan.pdf", resume_path(alex.id, f"{uuid4()}.pdf"))
    alex.profile = CandidateProfile(
        bio="I build accessible web applications that help people make sense of live data.",
        education="BS in Computer Science, Cascadia Valley University, 2026",
        skills="TypeScript, React, Python, FastAPI, PostgreSQL, Playwright",
        default_resume_url=resume,
        created_at=joined,
        updated_at=joined,
    )
    alex.saved_jobs = [
        jobs[title]
        for title in (
            "Frontend Engineer",
            "Backend Developer",
            "Mobile Engineer",
            "Data Science Intern",
            "QA Engineer",
        )
    ]
    for title, stage, days, letter in ALEX_APPLICATIONS:
        submitted = now - timedelta(days=days, minutes=47)
        db.add(application(jobs[title], alex, stage, submitted, now, letter, resume))

    candidates = [
        (account(name, name.lower().replace(" ", "."), UserRole.CANDIDATE), introduction)
        for name, introduction in APPLICANTS.items()
    ]
    for title, stages in PIPELINES.items():
        job = jobs[title]
        end = min(now, job.deadline or now)
        # Leave Alex at the top of the engineering pipeline for side-by-side review.
        if title == "Software Engineer":
            end -= timedelta(days=3)
        spacing = (end - job.created_at) / (len(stages) + 1)
        for i, stage in enumerate(stages):
            submitted = end - spacing * (i + 1)
            candidate, letter = candidates[i]
            db.add(application(job, candidate, stage, submitted, end, letter))
        # Vary the applicant pool across postings.
        candidates = candidates[len(stages) :] + candidates[: len(stages)]
    await db.flush()
    return True


async def seed_database() -> None:
    if not local_database(engine.url):
        raise SystemExit(
            "Refusing to seed a remote database. Set DATABASE_URL to a local PostgreSQL instance."
        )
    files: list[Path] = []
    try:
        async with async_session_maker.begin() as db:
            created = await populate(db, files)
    except Exception:
        for path in files:
            path.unlink(missing_ok=True)
        raise
    finally:
        await engine.dispose()
    print("Sample data ready." if created else "Sample data already present. No changes made.")


if __name__ == "__main__":
    asyncio.run(seed_database())
