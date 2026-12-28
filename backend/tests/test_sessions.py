import asyncio
import os
import unittest
from uuid import uuid4

from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.database import get_db
from app.main import app
from app.models.user import User
from app.utils.rate_limit import limiter
from app.utils.security import hash_password

DATABASE = os.getenv("TEST_DATABASE_URL")


@unittest.skipUnless(DATABASE, "Set TEST_DATABASE_URL to a migrated PostgreSQL test database")
class SessionTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        assert DATABASE is not None
        engine = create_async_engine(DATABASE)
        self.addAsyncCleanup(engine.dispose)
        sessions = async_sessionmaker(engine, expire_on_commit=False)

        async def test_db():
            async with sessions() as db:
                yield db

        limiter.reset()
        self.addCleanup(limiter.reset)
        app.dependency_overrides[get_db] = test_db
        self.addCleanup(app.dependency_overrides.clear)
        self.email = f"{uuid4()}@example.org"
        password = await asyncio.to_thread(hash_password, "test password")
        async with sessions.begin() as db:
            db.add(User(email=self.email, first_name="Maya", last_name="Chen", hashed_password=password))

        async def cleanup():
            async with sessions.begin() as db:
                await db.execute(delete(User).where(User.email == self.email))

        self.addAsyncCleanup(cleanup)

    def browser(self):
        client = AsyncClient(transport=ASGITransport(app=app), base_url="https://test/api/auth/")
        self.addAsyncCleanup(client.aclose)
        return client

    async def login(self):
        client = self.browser()
        result = await client.post("login", data={"username": self.email, "password": "test password"})
        self.assertEqual(result.status_code, 200)
        self.assertIn("HttpOnly", result.headers["set-cookie"])
        self.assertNotIn("refresh_token", result.json())
        return client

    async def test_old_cookie_logout_revokes_successor_but_not_another_login(self):
        client = await self.login()
        other = await self.login()
        old = client.cookies["refresh_token"]
        self.assertEqual((await client.post("refresh")).status_code, 200)
        self.assertNotEqual(old, client.cookies["refresh_token"])
        logout = await self.browser().post("logout", headers={"Cookie": f"refresh_token={old}"})
        self.assertEqual(logout.status_code, 204)
        self.assertEqual((await client.post("refresh")).status_code, 401)
        self.assertNotIn("refresh_token", client.cookies)
        self.assertEqual((await other.post("refresh")).status_code, 200)

    async def test_concurrent_rotation_detects_reuse_and_revokes_successor(self):
        client = await self.login()
        cookie = {"Cookie": "refresh_token=" + client.cookies["refresh_token"]}
        results = await asyncio.gather(*(self.browser().post("refresh", headers=cookie) for _ in range(2)))
        self.assertEqual(sorted(r.status_code for r in results), [200, 401])
        rotated = next(r.cookies["refresh_token"] for r in results if r.status_code == 200)
        retry = await self.browser().post("refresh", headers={"Cookie": f"refresh_token={rotated}"})
        self.assertEqual(retry.status_code, 401)
