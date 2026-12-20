from collections import defaultdict, deque
import time

import redis

from app.core.config import get_settings


class RateLimiter:
    """Redis-backed fixed-window rate limiter with safe in-memory fallback."""

    def __init__(self) -> None:
        self._memory_buckets: dict[str, deque[float]] = defaultdict(deque)
        self._redis_client: redis.Redis | None = None
        self._redis_checked = False

    def _get_redis(self) -> redis.Redis | None:
        if self._redis_checked:
            return self._redis_client
        self._redis_checked = True
        try:
            client = redis.from_url(get_settings().redis_url, decode_responses=True, socket_timeout=0.5)
            client.ping()
            self._redis_client = client
        except Exception:
            self._redis_client = None
        return self._redis_client

    def reset_memory(self) -> None:
        self._memory_buckets.clear()

    def is_allowed(self, key: str, limit: int, window_seconds: int = 60) -> tuple[bool, int]:
        client = self._get_redis()
        if client is not None:
            try:
                bucket_key = f"rl:{key}:{int(time.time() // window_seconds)}"
                count = client.incr(bucket_key)
                if count == 1:
                    client.expire(bucket_key, window_seconds)
                remaining = max(0, limit - count)
                return count <= limit, remaining
            except Exception:
                pass

        now = time.monotonic()
        bucket = self._memory_buckets[key]
        while bucket and (now - bucket[0]) > window_seconds:
            bucket.popleft()
        if len(bucket) >= limit:
            return False, 0
        bucket.append(now)
        return True, max(0, limit - len(bucket))


rate_limiter = RateLimiter()
