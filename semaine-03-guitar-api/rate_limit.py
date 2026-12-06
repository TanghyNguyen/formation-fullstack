"""Limitation simple du nombre d'appels coûteux (quota LLM) par client."""

import time
from collections import deque
from typing import Callable

from fastapi import Request


class RateLimiter:
    """Fenêtre glissante en mémoire : suffisant pour une instance unique."""

    def __init__(
        self,
        max_requests: int,
        window_seconds: int,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._clock = clock
        self._hits: dict[str, deque[float]] = {}

    def allow(self, client_id: str) -> bool:
        now = self._clock()
        hits = self._hits.setdefault(client_id, deque())
        while hits and now - hits[0] >= self.window_seconds:
            hits.popleft()
        if len(hits) >= self.max_requests:
            return False
        hits.append(now)
        return True


def client_id_from(request: Request) -> str:
    # Render place l'IP réelle du client dans X-Forwarded-For.
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
