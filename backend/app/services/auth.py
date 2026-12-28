from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from fastapi import Response
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.user import RefreshSession, User
from app.utils.exceptions import UnauthorizedException
from app.utils.security import create_access_token, create_refresh_token, decode_token, hash_token

REFRESH_COOKIE = "refresh_token"
REFRESH_COOKIE_PATH = "/api/auth"


def set_refresh_cookie(response: Response, refresh_token: str) -> None:
    response.set_cookie(
        REFRESH_COOKIE,
        refresh_token,
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
        path=REFRESH_COOKIE_PATH,
        httponly=True,
        secure=settings.BACKEND_URL.startswith("https:"),
        samesite="lax",
    )


def clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(
        REFRESH_COOKIE, path=REFRESH_COOKIE_PATH, httponly=True,
        secure=settings.BACKEND_URL.startswith("https:"), samesite="lax",
    )


def _new_session_record(user: User, refresh_token: str, family_id: UUID) -> RefreshSession:
    return RefreshSession(
        user_id=user.id,
        family_id=family_id,
        token_hash=hash_token(refresh_token),
        expires_at=datetime.now(UTC) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )


async def issue_session(
    db: AsyncSession, user: User, *, family_id: UUID | None = None
) -> tuple[str, str]:
    claims = {"sub": str(user.id), "role": user.role}
    access_token = create_access_token(claims)
    refresh_token = create_refresh_token(claims)
    db.add(_new_session_record(user, refresh_token, family_id or uuid4()))
    await db.commit()
    return access_token, refresh_token


async def _lock_session(db: AsyncSession, raw_token: str) -> tuple[User, RefreshSession] | None:
    # All generations share the user row. Read the token in a second statement
    # so a concurrent rotation has committed before we check revocation.
    digest = hash_token(raw_token)
    user = await db.scalar(
        select(User).join(RefreshSession)
        .where(RefreshSession.token_hash == digest).with_for_update(of=User)
    )
    if user is None:
        return None
    session = await db.scalar(select(RefreshSession).where(RefreshSession.token_hash == digest))
    return (user, session) if session else None


async def _revoke_family(db: AsyncSession, family_id: UUID) -> None:
    await db.execute(
        update(RefreshSession)
        .where(RefreshSession.family_id == family_id, RefreshSession.revoked_at.is_(None))
        .values(revoked_at=datetime.now(UTC))
    )
    await db.commit()


async def rotate_session(db: AsyncSession, raw_token: str) -> tuple[str, str]:
    payload = decode_token(raw_token)
    if not payload or payload.get("type") != "refresh":
        raise UnauthorizedException("Session expired or invalid")

    locked = await _lock_session(db, raw_token)
    if locked is None:
        raise UnauthorizedException("Session expired or revoked")
    user, session = locked
    now = datetime.now(UTC)
    if session.revoked_at is not None or session.expires_at <= now or not user.is_active:
        await _revoke_family(db, session.family_id)
        raise UnauthorizedException("Session expired or revoked")

    session.revoked_at = now
    return await issue_session(db, user, family_id=session.family_id)


async def revoke_session(db: AsyncSession, raw_token: str | None) -> None:
    if raw_token:
        locked = await _lock_session(db, raw_token)
        if locked:
            _, session = locked
            await _revoke_family(db, session.family_id)
