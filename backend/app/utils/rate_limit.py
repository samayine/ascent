from collections import deque
from collections.abc import Callable
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request, status

from app.config import settings


class SlidingWindowLimiter:
    """In-memory per-process sliding-window rate limiter.

    Use a shared store (such as Redis) when running multiple API workers.
    """

    def __init__(self) -> None:
        self._hits: dict[str, tuple[deque[float], float]] = {}
        self._next_sweep = 0.0
        self._lock = Lock()

    def check(self, key: str, limit: int, window_seconds: int) -> int | None:
        """Record a request and return Retry-After seconds when over limit."""
        with self._lock:
            now = monotonic()
            cutoff = now - window_seconds
            if now >= self._next_sweep:
                self._hits = {k: entry for k, entry in self._hits.items() if entry[1] > now}
                self._next_sweep = now + 60
            bucket, _ = self._hits.get(key, (deque(), 0.0))
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= limit:
                return max(1, ceil(bucket[0] + window_seconds - now))
            bucket.append(now)
            self._hits[key] = (bucket, now + window_seconds)
            return None

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()
            self._next_sweep = 0.0


limiter = SlidingWindowLimiter()


def rate_limit(bucket: str, max_requests: int, window_seconds: int = 60) -> Callable[[Request], None]:
    def dependency(request: Request) -> None:
        if not settings.RATE_LIMIT_ENABLED:
            return
        client = request.client.host if request.client else "unknown"
        retry_after = limiter.check(f"{bucket}:{client}", max_requests, window_seconds)
        if retry_after is not None:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Try again shortly.",
                headers={"Retry-After": str(retry_after)},
            )

    return dependency
