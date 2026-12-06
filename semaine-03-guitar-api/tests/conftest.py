import sys

import pytest

import cache
from rate_limit import RateLimiter


@pytest.fixture(autouse=True)
def isolated_cache_and_limiter(monkeypatch):
    """Les tests ne doivent jamais atteindre Upstash ni partager un quota."""
    monkeypatch.delenv("UPSTASH_REDIS_REST_URL", raising=False)
    monkeypatch.delenv("UPSTASH_REDIS_REST_TOKEN", raising=False)
    cache.set_cache(cache.MemoryCache())
    main = sys.modules.get("main")
    if main is not None:
        monkeypatch.setattr(
            main, "recommend_limiter", RateLimiter(max_requests=10, window_seconds=60)
        )
    yield
    cache.set_cache(None)
