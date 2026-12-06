"""Limitation simple du nombre d'appels coûteux (quota LLM) par client."""

import threading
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
        # FastAPI exécute les dépendances synchrones dans un pool de threads.
        self._lock = threading.Lock()

    def _prune(self, now: float) -> None:
        for client_id in list(self._hits):
            hits = self._hits[client_id]
            while hits and now - hits[0] >= self.window_seconds:
                hits.popleft()
            if not hits:
                del self._hits[client_id]

    def allow(self, client_id: str) -> bool:
        with self._lock:
            now = self._clock()
            self._prune(now)
            hits = self._hits.setdefault(client_id, deque())
            if len(hits) >= self.max_requests:
                return False
            hits.append(now)
            return True


def client_id_from(request: Request) -> str:
    # Le proxy Render ajoute l'IP réelle en dernier ; les entrées précédentes
    # viennent du client et peuvent être falsifiées.
    forwarded = request.headers.get("x-forwarded-for", "")
    entries = [entry.strip() for entry in forwarded.split(",") if entry.strip()]
    if entries:
        return entries[-1]
    return request.client.host if request.client else "unknown"
