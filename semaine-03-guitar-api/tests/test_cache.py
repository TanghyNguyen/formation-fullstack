import json
import logging
from types import SimpleNamespace

import pytest

import cache
import recommend_ai
from cache import MemoryCache, RedisCache, build_cache_backend, set_cache


class FakeRedisClient:
    def __init__(self):
        self.store: dict[str, str] = {}
        self.last_ex: int | None = None

    def get(self, key):
        return self.store.get(key)

    def set(self, key, value, ex=None):
        self.store[key] = value
        self.last_ex = ex


class BrokenRedisClient:
    def get(self, key):
        raise ConnectionError("redis down")

    def set(self, key, value, ex=None):
        raise ConnectionError("redis down")


def test_memory_cache_roundtrip():
    backend = MemoryCache()
    backend.set("k", {"a": 1}, ttl_seconds=60)
    assert backend.get("k") == {"a": 1}


def test_memory_cache_expires(monkeypatch):
    backend = MemoryCache()
    monkeypatch.setattr(cache.time, "time", lambda: 1000.0)
    backend.set("k", {"a": 1}, ttl_seconds=10)
    monkeypatch.setattr(cache.time, "time", lambda: 1011.0)
    assert backend.get("k") is None


def test_redis_cache_roundtrip_serializes_json():
    client = FakeRedisClient()
    backend = RedisCache(client)
    backend.set("k", {"a": 1}, ttl_seconds=86400)
    assert json.loads(client.store["k"]) == {"a": 1}
    assert client.last_ex == 86400
    assert backend.get("k") == {"a": 1}


def test_redis_cache_unavailable_degrades_with_warning(caplog):
    backend = RedisCache(BrokenRedisClient())
    with caplog.at_level(logging.WARNING, logger="cache"):
        backend.set("k", {"a": 1}, ttl_seconds=60)
        assert backend.get("k") is None
    messages = [record.getMessage() for record in caplog.records]
    assert any("Redis SET failed" in m for m in messages)
    assert any("Redis GET failed" in m for m in messages)


def test_build_backend_without_upstash_env_is_memory(monkeypatch):
    monkeypatch.delenv("UPSTASH_REDIS_REST_URL", raising=False)
    monkeypatch.delenv("UPSTASH_REDIS_REST_TOKEN", raising=False)
    assert build_cache_backend().name == "memory"


def test_build_backend_without_upstash_env_logs_warning(monkeypatch, caplog):
    monkeypatch.setenv("UPSTASH_REDIS_REST_URL", "https://example.upstash.io")
    monkeypatch.delenv("UPSTASH_REDIS_REST_TOKEN", raising=False)
    with caplog.at_level(logging.WARNING, logger="cache"):
        backend = build_cache_backend()
    assert backend.name == "memory"
    assert any(
        record.levelno == logging.WARNING and "UPSTASH" in record.getMessage()
        for record in caplog.records
    )


AI_CONTENT = json.dumps(
    {
        "progressions": [
            {
                "name": "Pop",
                "description": "Classique",
                "chords": [
                    {"root_pc": 0, "chord_type": "M", "roman": "I"},
                    {"root_pc": 7, "chord_type": "M", "roman": "V"},
                    {"root_pc": 9, "chord_type": "m", "roman": "vi"},
                    {"root_pc": 5, "chord_type": "M", "roman": "IV"},
                ],
            }
        ]
    }
)


@pytest.fixture
def fake_provider(monkeypatch):
    calls = {"count": 0}

    def create(**kwargs):
        calls["count"] += 1
        message = SimpleNamespace(content=AI_CONTENT)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    provider = SimpleNamespace(
        name="groq",
        model="test-model",
        client=SimpleNamespace(
            chat=SimpleNamespace(completions=SimpleNamespace(create=create))
        ),
    )
    monkeypatch.setattr(recommend_ai, "resolve_llm_provider", lambda: provider)
    monkeypatch.setenv("PROGRESSIONS_CACHE", "true")
    set_cache(MemoryCache())
    yield calls
    set_cache(None)


def test_second_call_is_served_from_cache(fake_provider):
    first = recommend_ai.recommend_progressions_ai("major", 0, chord_count=4)
    second = recommend_ai.recommend_progressions_ai("major", 0, chord_count=4)
    assert first["cached"] is False
    assert second["cached"] is True
    assert second["progressions"] == first["progressions"]
    assert fake_provider["count"] == 1


def test_cache_key_is_versioned():
    key = recommend_ai._cache_key("major", 0, "groq", "m", 4, "fr")
    assert key == "progressions:v1:groq:m:major:0:4:fr"


def test_result_is_stored_under_versioned_key(fake_provider):
    recommend_ai.recommend_progressions_ai("major", 0, chord_count=4)
    stored = cache.get_cache()._store
    assert list(stored) == ["progressions:v1:groq:test-model:major:0:4:fr"]


def test_cache_hit_does_not_call_before_llm_call(fake_provider):
    recommend_ai.recommend_progressions_ai("major", 0, chord_count=4)
    hook_calls = []
    result = recommend_ai.recommend_progressions_ai(
        "major", 0, chord_count=4, before_llm_call=lambda: hook_calls.append(1)
    )
    assert result["cached"] is True
    assert hook_calls == []


def test_cache_miss_calls_before_llm_call_once_before_provider(fake_provider):
    events = []

    def hook():
        events.append(("hook", fake_provider["count"]))

    recommend_ai.recommend_progressions_ai(
        "major", 0, chord_count=4, before_llm_call=hook
    )
    assert events == [("hook", 0)]
    assert fake_provider["count"] == 1


def test_before_llm_call_error_prevents_llm_call(fake_provider):
    def deny():
        raise PermissionError("quota")

    with pytest.raises(PermissionError):
        recommend_ai.recommend_progressions_ai(
            "major", 0, chord_count=4, before_llm_call=deny
        )
    assert fake_provider["count"] == 0


def test_force_refresh_calls_before_llm_call(fake_provider):
    recommend_ai.recommend_progressions_ai("major", 0, chord_count=4)
    hook_calls = []
    recommend_ai.recommend_progressions_ai(
        "major",
        0,
        chord_count=4,
        force_refresh=True,
        before_llm_call=lambda: hook_calls.append(1),
    )
    assert hook_calls == [1]


def test_force_refresh_bypasses_cache(fake_provider):
    recommend_ai.recommend_progressions_ai("major", 0, chord_count=4)
    recommend_ai.recommend_progressions_ai(
        "major", 0, chord_count=4, force_refresh=True
    )
    assert fake_provider["count"] == 2
