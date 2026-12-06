from types import SimpleNamespace

from fastapi.testclient import TestClient

import main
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


def test_recommend_route_returns_429_when_limited(monkeypatch):
    monkeypatch.setattr(
        main, "recommend_limiter", RateLimiter(max_requests=1, window_seconds=60)
    )
    monkeypatch.setattr(
        main,
        "recommend_progressions_ai",
        lambda *args, **kwargs: {"progressions": [], "cached": False},
    )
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
    monkeypatch.setattr(
        main,
        "recommend_progressions_ai",
        lambda *args, **kwargs: {"progressions": [], "cached": False},
    )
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
