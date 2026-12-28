import os
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

from sqlalchemy import func, select
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import selectinload

from app.config import settings
from app.models.job import ApplicationStatus, JobApplication, saved_jobs
from app.services.resumes import owned_resume
from seed import ALEX_ID, local_database, populate

DATABASE = os.getenv("TEST_DATABASE_URL")


class SeedTests(unittest.IsolatedAsyncioTestCase):
    def test_local_hosts_only(self):
        for address in ("localhost", "127.0.0.1", "[::1]"):
            self.assertTrue(local_database(make_url(f"postgresql+asyncpg://{address}/demo")))
        for address in (
            "db.example.com/demo",
            "localhost/demo?host=db.example.com",
            "localhost.example.com/demo",
        ):
            self.assertFalse(local_database(make_url(f"postgresql+asyncpg://{address}")))

    @unittest.skipUnless(DATABASE, "Set TEST_DATABASE_URL to a migrated PostgreSQL test database")
    async def test_seed_and_repeat(self):
        assert DATABASE is not None
        engine = create_async_engine(DATABASE)
        self.addAsyncCleanup(engine.dispose)
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(settings, "UPLOAD_DIR", directory))
        files: list[Path] = []
        # Roll back all fixtures on exit, even when an assertion fails.
        async with AsyncSession(engine) as db:
            self.assertTrue(await populate(db, files))
            self.assertFalse(await populate(db, files))
            self.assertTrue(all(path.is_file() for path in files))
            self.assertEqual(len(files), 7)
            saved = select(func.count()).select_from(saved_jobs).where(saved_jobs.c.user_id == ALEX_ID)
            self.assertEqual(await db.scalar(saved), 5)

            applications = (
                await db.scalars(
                    select(JobApplication).options(
                        selectinload(JobApplication.changes), selectinload(JobApplication.job)
                    )
                )
            ).all()
            alex = [row for row in applications if row.candidate_id == ALEX_ID]
            self.assertEqual({row.status for row in alex}, set(ApplicationStatus))
            for row in alex:
                assert row.resume_url
                path = await owned_resume(db, ALEX_ID, row.resume_url)
                self.assertTrue(path and path.read_bytes().startswith(b"%PDF-"))
            for row in applications:
                self.assertLess(row.job.created_at, row.applied_at)
                if row.job.deadline:
                    self.assertLess(row.applied_at, row.job.deadline)
                when = row.applied_at
                stage = ApplicationStatus.APPLIED
                for event in row.changes:
                    assert event.changed_at
                    self.assertLess(when, event.changed_at)
                    when, stage = event.changed_at, event.status
                self.assertEqual((when, stage), (row.updated_at, row.status))
                self.assertLessEqual(when, datetime.now(UTC))
