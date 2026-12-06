from fastapi.testclient import TestClient

import main
from rate_limit import RateLimiter


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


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
