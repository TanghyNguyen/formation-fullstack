"""Cache des progressions IA : Upstash Redis si configuré, mémoire sinon."""

import json
import logging
import os
import time
from typing import Any

logger = logging.getLogger(__name__)


class MemoryCache:
    name = "memory"

    def __init__(self) -> None:
        self._store: dict[str, tuple[float, dict]] = {}

    def get(self, key: str) -> dict | None:
        entry = self._store.get(key)
        if entry is None:
            return None
        expires_at, value = entry
        if time.time() >= expires_at:
            self._store.pop(key, None)
            return None
        return value

    def set(self, key: str, value: dict, ttl_seconds: int) -> None:
        self._store[key] = (time.time() + ttl_seconds, value)


class RedisCache:
    """Une panne Redis ne doit jamais casser la génération : on journalise et on continue."""

    name = "redis"

    def __init__(self, client: Any) -> None:
        self._client = client

    def get(self, key: str) -> dict | None:
        try:
            raw = self._client.get(key)
        except Exception as exc:
            logger.warning("Redis GET failed for %s: %s", key, exc)
            return None
        if raw is None:
            return None
        try:
            return json.loads(raw)
        except (TypeError, json.JSONDecodeError) as exc:
            logger.warning("Invalid cached JSON for %s: %s", key, exc)
            return None

    def set(self, key: str, value: dict, ttl_seconds: int) -> None:
        try:
            self._client.set(key, json.dumps(value), ex=ttl_seconds)
        except Exception as exc:
            logger.warning("Redis SET failed for %s: %s", key, exc)


def build_cache_backend() -> MemoryCache | RedisCache:
    url = os.getenv("UPSTASH_REDIS_REST_URL")
    token = os.getenv("UPSTASH_REDIS_REST_TOKEN")
    if url and token:
        from upstash_redis import Redis

        return RedisCache(Redis(url=url, token=token))
    logger.warning(
        "UPSTASH_REDIS_REST_URL/UPSTASH_REDIS_REST_TOKEN not configured: "
        "using in-memory progressions cache (lost on restart, not shared)"
    )
    return MemoryCache()


_backend: MemoryCache | RedisCache | None = None


def get_cache() -> MemoryCache | RedisCache:
    global _backend
    if _backend is None:
        _backend = build_cache_backend()
    return _backend


def set_cache(backend: MemoryCache | RedisCache | None) -> None:
    global _backend
    _backend = backend
