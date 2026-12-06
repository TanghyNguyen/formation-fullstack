import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import main
import recommend_ai
from rate_limit import RateLimiter, client_id_from


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def fake_request(headers, host="9.9.9.9"):
    return SimpleNamespace(headers=headers, client=SimpleNamespace(host=host))


def test_client_id_uses_last_forwarded_entry():
    request = fake_request({"x-forwarded-for": "1.1.1.1, 2.2.2.2"})
    assert client_id_from(request) == "2.2.2.2"


def test_client_id_falls_back_to_host():
    assert client_id_from(fake_request({})) == "9.9.9.9"


def test_client_id_unknown_without_client():
    request = SimpleNamespace(headers={}, client=None)
    assert client_id_from(request) == "unknown"


def test_expired_clients_are_removed():
    clock = FakeClock()
    limiter = RateLimiter(max_requests=1, window_seconds=60, clock=clock)
    limiter.allow("ip-1")
    clock.now = 61.0
    limiter.allow("ip-2")
    assert "ip-1" not in limiter._hits


def test_allows_up_to_max_then_blocks():
    limiter = RateLimiter(max_requests=2, window_seconds=60, clock=FakeClock())
    assert limiter.allow("ip-1") is True
    assert limiter.allow("ip-1") is True
    assert limiter.allow("ip-1") is False


def test_clients_are_isolated():
    limiter = RateLimiter(max_requests=1, window_seconds=60, clock=FakeClock())
    assert limiter.allow("ip-1") is True
    assert limiter.allow("ip-2") is True


def test_window_slides():
    clock = FakeClock()
    limiter = RateLimiter(max_requests=1, window_seconds=60, clock=clock)
    assert limiter.allow("ip-1") is True
    clock.now = 61.0
    assert limiter.allow("ip-1") is True


def fake_uncached_recommend(*args, before_llm_call=None, **kwargs):
    if before_llm_call is not None:
        before_llm_call()
    return {"progressions": [], "cached": False}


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
def fake_llm(monkeypatch):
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
    return calls


def test_cache_hits_do_not_consume_quota(monkeypatch, fake_llm):
    monkeypatch.setattr(
        main, "recommend_limiter", RateLimiter(max_requests=1, window_seconds=60)
    )
    client = TestClient(main.app)
    body = {"scale_key": "major", "root_pc": 0, "chord_count": 4}

    first = client.post("/recommend/chords", json=body)
    assert first.status_code == 200
    assert first.json()["cached"] is False

    cached = client.post("/recommend/chords", json=body)
    assert cached.status_code == 200
    assert cached.json()["cached"] is True

    other = client.post("/recommend/chords", json={**body, "root_pc": 2})
    assert other.status_code == 429
    assert fake_llm["count"] == 1


def test_unknown_scale_returns_404_without_consuming_quota(monkeypatch, fake_llm):
    monkeypatch.setattr(
        main, "recommend_limiter", RateLimiter(max_requests=1, window_seconds=60)
    )
    client = TestClient(main.app)
    missing = client.post(
        "/recommend/chords", json={"scale_key": "nope", "root_pc": 0}
    )
    assert missing.status_code == 404
    ok = client.post("/recommend/chords", json={"scale_key": "major", "root_pc": 0})
    assert ok.status_code == 200


def test_recommend_route_returns_429_when_limited(monkeypatch):
    monkeypatch.setattr(
        main, "recommend_limiter", RateLimiter(max_requests=1, window_seconds=60)
    )
    monkeypatch.setattr(main, "recommend_progressions_ai", fake_uncached_recommend)
    client = TestClient(main.app)
    body = {"scale_key": "major", "root_pc": 0, "chord_count": 4}
    assert client.post("/recommend/chords", json=body).status_code == 200
    second = client.post("/recommend/chords", json=body)
    assert second.status_code == 429
    assert "Too many" in second.json()["detail"]


def test_forged_forwarded_prefix_does_not_bypass_limit(monkeypatch):
    monkeypatch.setattr(
        main, "recommend_limiter", RateLimiter(max_requests=1, window_seconds=60)
    )
    monkeypatch.setattr(main, "recommend_progressions_ai", fake_uncached_recommend)
    client = TestClient(main.app)
    body = {"scale_key": "major", "root_pc": 0, "chord_count": 4}
    first = client.post(
        "/recommend/chords",
        json=body,
        headers={"X-Forwarded-For": "6.6.6.1, 203.0.113.7"},
    )
    assert first.status_code == 200
    forged = client.post(
        "/recommend/chords",
        json=body,
        headers={"X-Forwarded-For": "6.6.6.2, 203.0.113.7"},
    )
    assert forged.status_code == 429
