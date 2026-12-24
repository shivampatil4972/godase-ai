from collections import defaultdict, deque
import time

import redis

from app.core.config import get_settings


class RateLimiter:
    """Redis-backed fixed-window rate limiter with bounded in-memory fallback."""

    def __init__(self) -> None:
        self._memory_buckets: dict[str, deque[float]] = defaultdict(deque)
        self._redis_client: redis.Redis | None = None
        self._next_redis_probe_at = 0.0

    def _get_redis(self) -> redis.Redis | None:
        now = time.monotonic()
        if self._redis_client is not None:
            return self._redis_client
        if now < self._next_redis_probe_at:
            return None
        try:
            client = redis.from_url(get_settings().redis_url, decode_responses=True, socket_timeout=0.35)
            client.ping()
            self._redis_client = client
        except Exception:
            self._redis_client = None
            self._next_redis_probe_at = now + 30.0
        return self._redis_client

    def reset_memory(self) -> None:
        self._memory_buckets.clear()

    def is_allowed(self, key: str, limit: int, window_seconds: int = 60) -> tuple[bool, int]:
        client = self._get_redis()
        if client is not None:
            try:
                bucket_key = f"rl:{key}:{int(time.time() // window_seconds)}"
                pipe = client.pipeline()
                pipe.incr(bucket_key)
                pipe.expire(bucket_key, window_seconds, nx=True)
                count = int(pipe.execute()[0])
                remaining = max(0, limit - count)
                return count <= limit, remaining
            except Exception:
                self._redis_client = None
                self._next_redis_probe_at = time.monotonic() + 30.0

        now = time.monotonic()
        if len(self._memory_buckets) > 4096:
            stale_keys = [
                k for k, dq in self._memory_buckets.items() if not dq or (now - dq[-1]) > window_seconds
            ]
            for sk in stale_keys:
                self._memory_buckets.pop(sk, None)

        bucket = self._memory_buckets[key]
        while bucket and (now - bucket[0]) > window_seconds:
            bucket.popleft()
        if len(bucket) >= limit:
            return False, 0
        bucket.append(now)
        return True, max(0, limit - len(bucket))


rate_limiter = RateLimiter()
