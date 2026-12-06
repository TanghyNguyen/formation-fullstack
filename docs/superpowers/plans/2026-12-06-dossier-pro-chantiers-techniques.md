# Dossier pro CDA — Chantiers techniques Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Combler les manques de Guitar App vis-à-vis du référentiel CDA : cache Redis (NoSQL), limitation d'appels, validation Zod, tests front (Vitest + Playwright), migrations Prisma versionnées, et documents de conception (besoins, BDD, architecture, sécurité, recettes).

**Architecture:** On modifie le projet existant sans le restructurer. Côté API (`semaine-03-guitar-api`), un module `cache.py` remplace le dictionnaire en mémoire de `recommend_ai.py` par un backend interchangeable (Upstash Redis si configuré, mémoire sinon) et un module `rate_limit.py` protège `/recommend/chords`. Côté front (`semaine-02-guitar-app`), la validation des presets est extraite dans `lib/preset-schema.ts` (Zod) pour être testable, et Vitest/Playwright sont ajoutés. Les documents vont dans `docs/dossier-pro/`.

**Tech Stack:** FastAPI, pytest, httpx (TestClient), upstash-redis 1.10 ; Next.js 16, React 19, TypeScript, Prisma 7.8, pnpm 10, Vitest 5, jsdom, Zod 4, Playwright 1.65 ; Mermaid CLI pour les diagrammes.

## Global Constraints

- Spec : `docs/superpowers/specs/2026-12-06-dossier-pro-cda-design.md`
- L'API existe déjà : on modifie `semaine-03-guitar-api`, on ne la recrée pas.
- Cache : clé = fournisseur + modèle + gamme + fondamentale + nombre d'accords + langue ; durée de vie par défaut **24 h** (`PROGRESSIONS_CACHE_TTL=86400`).
- Si Redis est absent ou indisponible, l'API fonctionne sans cache et journalise un avertissement.
- Variables Upstash : `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN`.
- Limitation : `RECOMMEND_RATE_LIMIT` requêtes par minute et par client sur `/recommend/chords` (défaut 10), réponse HTTP 429.
- Messages d'erreur utilisateur côté front en français, comme l'existant.
- Migration Prisma : migration de référence `0_init` sans modification de schéma, testée sur une branche Neon avant la production.
- Tests Playwright exécutés en local uniquement (ils exigent l'API et le front démarrés) ; la CI exécute Vitest.
- Gestionnaire de paquets front : `pnpm`. Environnement Python : `semaine-03-guitar-api/.venv`.
- Commits conventionnels (`feat:`, `fix:`, `test:`, `docs:`, `chore:`), commit puis push sur `main` (pas de PR).

## File map

| Fichier | Responsabilité |
|---|---|
| `semaine-03-guitar-api/cache.py` | Backends de cache (mémoire, Redis) et sélection selon l'environnement |
| `semaine-03-guitar-api/recommend_ai.py` | Utilise `get_cache()` à la place de `_CACHE` |
| `semaine-03-guitar-api/rate_limit.py` | Fenêtre glissante par client + extraction de l'identifiant client |
| `semaine-03-guitar-api/main.py` | Dépendance de limitation sur `/recommend/chords` |
| `semaine-03-guitar-api/tests/test_cache.py` | Tests des backends et de l'intégration au cache |
| `semaine-03-guitar-api/tests/test_rate_limit.py` | Tests du limiteur et de la route (429) |
| `semaine-02-guitar-app/lib/preset-schema.ts` | Schémas Zod + fonctions de parsing des presets |
| `semaine-02-guitar-app/app/actions/presets.ts` | Server actions qui consomment `preset-schema` |
| `semaine-02-guitar-app/vitest.config.mts` | Configuration Vitest (alias `@`, jsdom) |
| `semaine-02-guitar-app/tests/unit/*.test.ts` | Tests unitaires |
| `semaine-02-guitar-app/playwright.config.ts` | Configuration Playwright |
| `semaine-02-guitar-app/tests/e2e/playback.spec.ts` | Test bout en bout Accueil → Lire → lecteur |
| `semaine-02-guitar-app/prisma/migrations/0_init/migration.sql` | Migration de référence |
| `docs/dossier-pro/conception/*.md` + `*.mmd` + `*.png` | Besoins, BDD, architecture, sécurité |
| `docs/dossier-pro/tests/cahier-recettes.md` | Cahier de recettes |

---

### Task 1: Cache Redis des progressions IA (API)

**Files:**
- Create: `semaine-03-guitar-api/cache.py`
- Create: `semaine-03-guitar-api/tests/test_cache.py`
- Modify: `semaine-03-guitar-api/recommend_ai.py` (bloc `_CACHE` … fin de `recommend_progressions_ai`)
- Modify: `semaine-03-guitar-api/requirements.txt`
- Modify: `semaine-03-guitar-api/.env.example`, `semaine-03-guitar-api/DEPLOY-GROQ.md`

**Interfaces:**
- Produces:
  - `class MemoryCache` et `class RedisCache(client)` avec `name: str`, `get(key: str) -> dict | None`, `set(key: str, value: dict, ttl_seconds: int) -> None`
  - `build_cache_backend() -> MemoryCache | RedisCache`
  - `get_cache()` (singleton paresseux) et `set_cache(backend | None) -> None` (pour les tests)

- [ ] **Step 1: Ajouter la dépendance**

Dans `semaine-03-guitar-api/requirements.txt`, ajouter à la fin :

```
upstash-redis>=1.10.0
httpx>=0.27.0
```

Run: `cd semaine-03-guitar-api && source .venv/bin/activate && pip install -r requirements.txt`
Expected: `Successfully installed upstash-redis-… httpx-…` (ou « Requirement already satisfied »).

- [ ] **Step 2: Écrire les tests (échec attendu)**

Créer `semaine-03-guitar-api/tests/test_cache.py` :

```python
import json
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


def test_redis_cache_unavailable_degrades_silently():
    backend = RedisCache(BrokenRedisClient())
    backend.set("k", {"a": 1}, ttl_seconds=60)
    assert backend.get("k") is None


def test_build_backend_without_upstash_env_is_memory(monkeypatch):
    monkeypatch.delenv("UPSTASH_REDIS_REST_URL", raising=False)
    monkeypatch.delenv("UPSTASH_REDIS_REST_TOKEN", raising=False)
    assert build_cache_backend().name == "memory"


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


def test_force_refresh_bypasses_cache(fake_provider):
    recommend_ai.recommend_progressions_ai("major", 0, chord_count=4)
    recommend_ai.recommend_progressions_ai(
        "major", 0, chord_count=4, force_refresh=True
    )
    assert fake_provider["count"] == 2
```

Run: `pytest tests/test_cache.py -v`
Expected: FAIL avec `ModuleNotFoundError: No module named 'cache'`.

- [ ] **Step 3: Implémenter `cache.py`**

Créer `semaine-03-guitar-api/cache.py` :

```python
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
```

- [ ] **Step 4: Brancher le cache dans `recommend_ai.py`**

Ajouter l'import en tête (avec les autres imports locaux) :

```python
from cache import get_cache
```

Supprimer `import time` s'il n'est plus utilisé ailleurs dans le fichier (vérifier avec `rg -n "time\." recommend_ai.py`).

Remplacer le bloc :

```python
_CACHE: dict[str, tuple[float, dict]] = {}
_CACHE_TTL_SECONDS = int(os.getenv("PROGRESSIONS_CACHE_TTL", "3600"))
```

par :

```python
_CACHE_TTL_SECONDS = int(os.getenv("PROGRESSIONS_CACHE_TTL", "86400"))
```

Dans `_cache_key`, préfixer la clé :

```python
    return f"progressions:{provider_name}:{model}:{scale_key}:{root_pc}:{chord_count}:{locale}"
```

Remplacer la lecture du cache :

```python
    if (
        not force_refresh
        and _cache_enabled()
        and key in _CACHE
    ):
        cached_at, cached_result = _CACHE[key]
        if time.time() - cached_at < _CACHE_TTL_SECONDS:
            result = dict(cached_result)
            result["cached"] = True
            return result
```

par :

```python
    if not force_refresh and _cache_enabled():
        cached_result = get_cache().get(key)
        if cached_result is not None:
            return {**cached_result, "cached": True}
```

Remplacer l'écriture finale :

```python
    if _cache_enabled():
        _CACHE[key] = (time.time(), result)
    return result
```

par :

```python
    if _cache_enabled():
        get_cache().set(key, result, _CACHE_TTL_SECONDS)
    return result
```

- [ ] **Step 5: Lancer les tests**

Run: `pytest -q`
Expected: tous les tests passent (les 7 nouveaux inclus).

- [ ] **Step 6: Documenter les variables**

Dans `.env.example`, remplacer le bloc cache par :

```
# Cache des progressions IA (24 h par défaut)
PROGRESSIONS_CACHE="true"
PROGRESSIONS_CACHE_TTL="86400"

# Redis Upstash (optionnel) : sans ces variables, cache en mémoire (perdu au redémarrage)
# UPSTASH_REDIS_REST_URL="https://xxxx.upstash.io"
# UPSTASH_REDIS_REST_TOKEN="..."
```

Dans `DEPLOY-GROQ.md`, à la suite du bloc de variables Render, ajouter une section :

```markdown
### Cache Redis (Upstash)

1. Crée une base Redis gratuite sur [console.upstash.com](https://console.upstash.com) (région Europe).
2. Onglet **REST API** : copie `UPSTASH_REDIS_REST_URL` et `UPSTASH_REDIS_REST_TOKEN`.
3. Ajoute-les dans les variables d'environnement du service Render, puis redéploie.

Sans ces variables, l'API utilise un cache en mémoire, vidé à chaque mise en veille de l'instance gratuite.
```

- [ ] **Step 7: Vérification manuelle avec Upstash (candidat)**

Créer la base Upstash, renseigner les deux variables dans `semaine-03-guitar-api/.env`, lancer `uvicorn main:app --port 8000`, puis appeler deux fois :

```bash
curl -s -X POST localhost:8000/recommend/chords -H 'Content-Type: application/json' \
  -d '{"scale_key":"major","root_pc":0,"chord_count":4}' | python3 -c 'import json,sys;print(json.load(sys.stdin)["cached"])'
```

Expected: `False` puis `True` ; redémarrer uvicorn et rappeler → `True` (preuve de persistance Redis). Ajouter les variables sur Render.

- [ ] **Step 8: Commit**

```bash
git add semaine-03-guitar-api/cache.py semaine-03-guitar-api/tests/test_cache.py semaine-03-guitar-api/recommend_ai.py semaine-03-guitar-api/requirements.txt semaine-03-guitar-api/.env.example semaine-03-guitar-api/DEPLOY-GROQ.md
git commit -m "feat(api): cache AI progressions in Upstash Redis with memory fallback"
git push
```

---

### Task 2: Limitation des appels sur `/recommend/chords` (API)

**Files:**
- Create: `semaine-03-guitar-api/rate_limit.py`
- Create: `semaine-03-guitar-api/tests/test_rate_limit.py`
- Modify: `semaine-03-guitar-api/main.py` (imports, route `/recommend/chords`)
- Modify: `semaine-03-guitar-api/.env.example`

**Interfaces:**
- Consumes: `httpx` installé en Task 1 (requis par `fastapi.testclient`).
- Produces:
  - `class RateLimiter(max_requests: int, window_seconds: int, clock: Callable[[], float] = time.monotonic)` avec `allow(client_id: str) -> bool`
  - `client_id_from(request: Request) -> str`
  - `main.recommend_limiter: RateLimiter`

- [ ] **Step 1: Écrire les tests (échec attendu)**

Créer `semaine-03-guitar-api/tests/test_rate_limit.py` :

```python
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
```

Run: `pytest tests/test_rate_limit.py -v`
Expected: FAIL avec `ModuleNotFoundError: No module named 'rate_limit'`.

- [ ] **Step 2: Implémenter `rate_limit.py`**

```python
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
```

- [ ] **Step 3: Brancher sur la route dans `main.py`**

Remplacer la première ligne d'import :

```python
from fastapi import Depends, FastAPI, HTTPException, Query, Request
```

Ajouter après `from recommend_fallback import recommend_progressions_fallback` :

```python
from rate_limit import RateLimiter, client_id_from
```

Ajouter juste avant `class RecommendRequest(BaseModel):` :

```python
recommend_limiter = RateLimiter(
    max_requests=int(os.getenv("RECOMMEND_RATE_LIMIT", "10")),
    window_seconds=60,
)


def enforce_recommend_rate_limit(request: Request) -> None:
    # Lecture via le module pour que les tests puissent remplacer le limiteur.
    if not recommend_limiter.allow(client_id_from(request)):
        raise HTTPException(
            status_code=429,
            detail="Too many AI requests, please retry in a minute",
        )
```

Remplacer le décorateur de la route :

```python
@app.post(
    "/recommend/chords",
    dependencies=[Depends(enforce_recommend_rate_limit)],
)
```

Note : `enforce_recommend_rate_limit` lit la variable globale `recommend_limiter` au moment de l'appel, donc `monkeypatch.setattr(main, "recommend_limiter", …)` fonctionne.

- [ ] **Step 4: Lancer les tests**

Run: `pytest -q`
Expected: tous les tests passent.

- [ ] **Step 5: Documenter**

Dans `.env.example`, ajouter :

```
# Limitation des appels IA par client et par minute
RECOMMEND_RATE_LIMIT="10"
```

- [ ] **Step 6: Commit**

```bash
git add semaine-03-guitar-api/rate_limit.py semaine-03-guitar-api/tests/test_rate_limit.py semaine-03-guitar-api/main.py semaine-03-guitar-api/.env.example
git commit -m "feat(api): rate limit AI recommendations per client"
git push
```

---

### Task 3: Vitest + tests des préférences de lecture (front)

**Files:**
- Create: `semaine-02-guitar-app/vitest.config.mts`
- Create: `semaine-02-guitar-app/tests/unit/playback-prefs.test.ts`
- Create: `semaine-02-guitar-app/tests/unit/progression-playback.test.ts`
- Modify: `semaine-02-guitar-app/package.json` (scripts)
- Modify: `.github/workflows/ci.yml` (job `front`)

**Interfaces:**
- Consumes (existant, `lib/playback-prefs.ts`) : `DEFAULT_PLAYBACK_PREFS`, `normalizePlaybackPrefs`, `normalizeMetronomeBeats`, `resolveMetronomeBeats`, `writePlaybackPrefs`, `updatePlaybackPrefs`, `getPlaybackPrefsSnapshot`.
- Consumes (existant, `lib/progression-playback.ts`) : `savePlaybackProgression`, `loadPlaybackProgression`, `clearPlaybackProgression`.
- Produces: script `pnpm test` (Vitest, `tests/unit/**/*.test.ts`) utilisé par les Tasks 4 et la CI.

- [ ] **Step 1: Installer et configurer**

Run: `cd semaine-02-guitar-app && pnpm add -D vitest jsdom`

Créer `semaine-02-guitar-app/vitest.config.mts` :

```ts
import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

export default defineConfig({
  resolve: {
    alias: { "@": fileURLToPath(new URL(".", import.meta.url)) },
  },
  test: {
    environment: "jsdom",
    include: ["tests/unit/**/*.test.ts"],
  },
});
```

Dans `package.json`, section `scripts`, ajouter :

```json
"test": "vitest run",
"test:watch": "vitest",
```

- [ ] **Step 2: Écrire les tests des préférences**

Créer `semaine-02-guitar-app/tests/unit/playback-prefs.test.ts` :

```ts
import { beforeEach, describe, expect, it } from "vitest";
import {
  DEFAULT_PLAYBACK_PREFS,
  getPlaybackPrefsSnapshot,
  normalizeMetronomeBeats,
  normalizePlaybackPrefs,
  resolveMetronomeBeats,
  updatePlaybackPrefs,
  writePlaybackPrefs,
} from "@/lib/playback-prefs";

describe("normalizePlaybackPrefs", () => {
  it("borne les valeurs hors limites", () => {
    const prefs = normalizePlaybackPrefs({ bpm: 500, beatsPerChord: 0 });
    expect(prefs.bpm).toBe(200);
    expect(prefs.beatsPerChord).toBe(1);
  });

  it("remplace les valeurs invalides par les défauts", () => {
    const prefs = normalizePlaybackPrefs({
      bpm: Number.NaN,
      loop: "oui" as unknown as boolean,
    });
    expect(prefs.bpm).toBe(DEFAULT_PLAYBACK_PREFS.bpm);
    expect(prefs.loop).toBe(DEFAULT_PLAYBACK_PREFS.loop);
  });
});

describe("normalizeMetronomeBeats", () => {
  it("trie, dédoublonne et filtre 1..16", () => {
    expect(normalizeMetronomeBeats([3, 1, 3, 20, "x"])).toEqual([1, 3]);
  });

  it("retombe sur [1] si la liste est vide", () => {
    expect(normalizeMetronomeBeats([])).toEqual([1]);
  });

  it("renvoie une copie des défauts (pas la même référence)", () => {
    const beats = normalizeMetronomeBeats(null);
    expect(beats).toEqual(DEFAULT_PLAYBACK_PREFS.metronomeBeats);
    expect(beats).not.toBe(DEFAULT_PLAYBACK_PREFS.metronomeBeats);
  });
});

describe("resolveMetronomeBeats", () => {
  it("active les nouveaux temps quand la mesure s'allonge", () => {
    expect(resolveMetronomeBeats([1, 2, 3, 4], 6, 4)).toEqual([1, 2, 3, 4, 5, 6]);
  });

  it("retire les temps hors mesure quand elle raccourcit", () => {
    expect(resolveMetronomeBeats([1, 4], 2, 4)).toEqual([1]);
  });

  it("garde au moins le temps 1", () => {
    expect(resolveMetronomeBeats([4], 2, 4)).toEqual([1]);
  });
});

describe("updatePlaybackPrefs", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("fusionne sur l'état courant sans écraser les autres réglages", () => {
    writePlaybackPrefs({ ...DEFAULT_PLAYBACK_PREFS, beatsPerChord: 8 });
    updatePlaybackPrefs({ loop: false });
    const prefs = getPlaybackPrefsSnapshot();
    expect(prefs.beatsPerChord).toBe(8);
    expect(prefs.loop).toBe(false);
  });

  it("persiste dans localStorage", () => {
    updatePlaybackPrefs({ bpm: 120 });
    const raw = localStorage.getItem("guitar-app:playback-prefs");
    expect(raw && JSON.parse(raw).bpm).toBe(120);
  });
});
```

- [ ] **Step 3: Écrire les tests de la progression en lecture**

Créer `semaine-02-guitar-app/tests/unit/progression-playback.test.ts` :

```ts
import { beforeEach, describe, expect, it } from "vitest";
import {
  clearPlaybackProgression,
  loadPlaybackProgression,
  savePlaybackProgression,
} from "@/lib/progression-playback";

const chords = [
  { root_pc: 0, chord_type: "M", roman: "I" },
  { root_pc: 7, chord_type: "M", roman: "V" },
];

describe("progression-playback", () => {
  beforeEach(() => {
    sessionStorage.clear();
  });

  it("sauvegarde puis recharge une progression", () => {
    savePlaybackProgression({ name: "  Pop  ", chords });
    expect(loadPlaybackProgression()).toEqual({ name: "Pop", chords });
  });

  it("ignore une progression sans nom", () => {
    savePlaybackProgression({ name: "   ", chords });
    expect(loadPlaybackProgression()).toBeNull();
  });

  it("filtre les accords invalides au chargement", () => {
    sessionStorage.setItem(
      "guitar-app:progression-playback",
      JSON.stringify({ name: "Test", chords: [chords[0], { foo: 1 }] }),
    );
    expect(loadPlaybackProgression()?.chords).toEqual([chords[0]]);
  });

  it("renvoie null si le JSON est corrompu", () => {
    sessionStorage.setItem("guitar-app:progression-playback", "{oops");
    expect(loadPlaybackProgression()).toBeNull();
  });

  it("efface la progression", () => {
    savePlaybackProgression({ name: "Pop", chords });
    clearPlaybackProgression();
    expect(loadPlaybackProgression()).toBeNull();
  });
});
```

- [ ] **Step 4: Lancer les tests**

Run: `pnpm test`
Expected: `Test Files  2 passed`, 15 tests passés. Si un test échoue, corriger le code s'il révèle un vrai bug, pas le test.

Run: `pnpm typecheck`
Expected: aucune erreur.

- [ ] **Step 5: Ajouter Vitest à la CI**

Dans `.github/workflows/ci.yml`, job `front`, après l'étape `Typecheck` :

```yaml
      - name: Unit tests
        run: pnpm test
```

- [ ] **Step 6: Commit**

```bash
git add semaine-02-guitar-app/vitest.config.mts semaine-02-guitar-app/tests/unit semaine-02-guitar-app/package.json semaine-02-guitar-app/pnpm-lock.yaml .github/workflows/ci.yml
git commit -m "test(front): add Vitest unit tests for playback prefs and progression storage"
git push
```

Vérifier sur GitHub que le workflow CI passe (`gh run watch` ou onglet Actions).

---

### Task 4: Validation Zod des presets (front)

**Files:**
- Create: `semaine-02-guitar-app/lib/preset-schema.ts`
- Create: `semaine-02-guitar-app/tests/unit/preset-schema.test.ts`
- Modify: `semaine-02-guitar-app/app/actions/presets.ts` (remplacer `parseProgressionChords` local et la validation manuelle)

**Interfaces:**
- Consumes: `pnpm test` (Task 3).
- Produces:
  - `type ProgressionChord = { root_pc: number; chord_type: string; roman?: string }`
  - `type PresetInput = { name: string; rootPc: number; scaleOrChord: string; type: "scale" | "chord" | "progression"; cagedPos: string | null; description: string | null }`
  - `parsePresetForm(formData: FormData): PresetInput` (lève `Error` avec le premier message de validation)
  - `parseProgressionChords(raw: FormDataEntryValue | null): ProgressionChord[]`
  - `parsePresetId(raw: unknown): string`

- [ ] **Step 1: Installer Zod**

Run: `pnpm add zod`

- [ ] **Step 2: Écrire les tests (échec attendu)**

Créer `semaine-02-guitar-app/tests/unit/preset-schema.test.ts` :

```ts
import { describe, expect, it } from "vitest";
import {
  parsePresetForm,
  parsePresetId,
  parseProgressionChords,
} from "@/lib/preset-schema";

function form(entries: Record<string, string>): FormData {
  const data = new FormData();
  for (const [key, value] of Object.entries(entries)) data.set(key, value);
  return data;
}

describe("parsePresetForm", () => {
  it("accepte un preset de gamme valide", () => {
    const input = parsePresetForm(
      form({ name: " Ma gamme ", rootPc: "4", scaleOrChord: "major", type: "scale" }),
    );
    expect(input).toEqual({
      name: "Ma gamme",
      rootPc: 4,
      scaleOrChord: "major",
      type: "scale",
      cagedPos: null,
      description: null,
    });
  });

  it("refuse un nom vide", () => {
    expect(() =>
      parsePresetForm(form({ name: " ", rootPc: "0", scaleOrChord: "major", type: "scale" })),
    ).toThrow("Le nom du preset est requis.");
  });

  it("refuse une fondamentale hors 0..11", () => {
    expect(() =>
      parsePresetForm(form({ name: "X", rootPc: "12", scaleOrChord: "major", type: "scale" })),
    ).toThrow("Fondamentale invalide.");
  });

  it("refuse une fondamentale absente", () => {
    expect(() =>
      parsePresetForm(form({ name: "X", rootPc: "", scaleOrChord: "major", type: "scale" })),
    ).toThrow("Fondamentale invalide.");
  });

  it("refuse un type inconnu", () => {
    expect(() =>
      parsePresetForm(form({ name: "X", rootPc: "0", scaleOrChord: "major", type: "admin" })),
    ).toThrow("Type de preset invalide.");
  });
});

describe("parseProgressionChords", () => {
  it("parse et nettoie les accords", () => {
    const chords = parseProgressionChords(
      JSON.stringify([{ root_pc: 0, chord_type: " M ", roman: " I " }, { root_pc: 7, chord_type: "M", roman: "" }]),
    );
    expect(chords).toEqual([
      { root_pc: 0, chord_type: "M", roman: "I" },
      { root_pc: 7, chord_type: "M" },
    ]);
  });

  it("refuse un JSON invalide", () => {
    expect(() => parseProgressionChords("{oops")).toThrow("Format des accords invalide.");
  });

  it("refuse une liste vide", () => {
    expect(() => parseProgressionChords("[]")).toThrow(
      "La progression doit contenir au moins un accord.",
    );
  });

  it("refuse une fondamentale d'accord invalide", () => {
    expect(() =>
      parseProgressionChords(JSON.stringify([{ root_pc: 13, chord_type: "M" }])),
    ).toThrow("Accord invalide.");
  });

  it("refuse une valeur absente", () => {
    expect(() => parseProgressionChords(null)).toThrow("Accords de la progression requis.");
  });
});

describe("parsePresetId", () => {
  it("accepte un identifiant cuid", () => {
    expect(parsePresetId("clx123abc")).toBe("clx123abc");
  });

  it("refuse une valeur vide", () => {
    expect(() => parsePresetId("")).toThrow("Identifiant de preset invalide.");
  });
});
```

Run: `pnpm test`
Expected: FAIL, `Failed to resolve import "@/lib/preset-schema"`.

- [ ] **Step 3: Implémenter `lib/preset-schema.ts`**

```ts
import { z } from "zod";

const progressionChordSchema = z.object({
  root_pc: z.number().int().min(0).max(11),
  chord_type: z.string().trim().min(1),
  roman: z.string().trim().optional(),
});

const progressionChordsSchema = z
  .array(progressionChordSchema, { error: "Format des accords invalide." })
  .min(1, "La progression doit contenir au moins un accord.")
  .max(16, "Une progression contient au plus 16 accords.");

const optionalText = (max: number) =>
  z
    .string()
    .trim()
    .max(max)
    .nullish()
    .transform((value) => (value ? value : null));

const presetInputSchema = z.object({
  name: z.string().trim().min(1, "Le nom du preset est requis.").max(80, "Nom trop long."),
  // Pas de z.coerce : Number("") vaut 0 et accepterait une fondamentale absente.
  rootPc: z
    .string()
    .trim()
    .regex(/^\d{1,2}$/, "Fondamentale invalide.")
    .transform(Number)
    .pipe(z.number().max(11, "Fondamentale invalide.")),
  scaleOrChord: z.string().trim().min(1, "Gamme ou accord requis."),
  type: z.enum(["scale", "chord", "progression"], { error: "Type de preset invalide." }),
  cagedPos: optionalText(8),
  description: optionalText(500),
});

export type ProgressionChord = {
  root_pc: number;
  chord_type: string;
  roman?: string;
};

export type PresetInput = z.infer<typeof presetInputSchema>;

function firstMessage(error: z.ZodError): string {
  return error.issues[0]?.message ?? "Données invalides.";
}

export function parsePresetForm(formData: FormData): PresetInput {
  const result = presetInputSchema.safeParse({
    name: formData.get("name") ?? "",
    rootPc: formData.get("rootPc") ?? "",
    scaleOrChord: formData.get("scaleOrChord") ?? "",
    type: formData.get("type") ?? "",
    cagedPos: formData.get("cagedPos"),
    description: formData.get("description"),
  });
  if (!result.success) throw new Error(firstMessage(result.error));
  return result.data;
}

export function parseProgressionChords(
  raw: FormDataEntryValue | null,
): ProgressionChord[] {
  if (typeof raw !== "string" || !raw.trim()) {
    throw new Error("Accords de la progression requis.");
  }
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw);
  } catch {
    throw new Error("Format des accords invalide.");
  }
  const result = progressionChordsSchema.safeParse(parsed);
  if (!result.success) {
    const issue = result.error.issues[0];
    // Erreur sur un accord précis (chemin [index, champ]) → message générique.
    throw new Error(issue && issue.path.length > 0 ? "Accord invalide." : firstMessage(result.error));
  }
  return result.data.map(({ root_pc, chord_type, roman }) =>
    roman ? { root_pc, chord_type, roman } : { root_pc, chord_type },
  );
}

export function parsePresetId(raw: unknown): string {
  const result = z.string().trim().min(1).max(64).safeParse(raw);
  if (!result.success) throw new Error("Identifiant de preset invalide.");
  return result.data;
}
```

- [ ] **Step 4: Lancer les tests**

Run: `pnpm test`
Expected: 3 fichiers, tous les tests passent. Si un message Zod diffère (par exemple pour `rootPc: "12"` ou `type: "admin"`), ajuster le schéma pour produire le message attendu, pas le test.

- [ ] **Step 5: Utiliser le schéma dans les server actions**

Remplacer intégralement `semaine-02-guitar-app/app/actions/presets.ts` par :

```ts
"use server";

import { auth } from "@/auth";
import prisma from "@/lib/prisma";
import { revalidatePath } from "next/cache";
import type { Prisma } from "@/app/generated/prisma/client";
import {
  parsePresetForm,
  parsePresetId,
  parseProgressionChords,
} from "@/lib/preset-schema";

async function requireUserId(): Promise<string> {
  const session = await auth();
  if (!session?.user?.id) {
    throw new Error("Unauthorized");
  }
  return session.user.id;
}

export async function createPreset(formData: FormData) {
  const userId = await requireUserId();
  const input = parsePresetForm(formData);
  const isProgression = input.type === "progression";

  await prisma.preset.create({
    data: {
      userId,
      name: input.name,
      rootPc: input.rootPc,
      scaleOrChord: input.scaleOrChord,
      type: input.type,
      cagedPos: isProgression ? null : input.cagedPos,
      description: isProgression ? input.description : null,
      chords: isProgression
        ? (parseProgressionChords(formData.get("chords")) as Prisma.InputJsonValue)
        : undefined,
    },
  });
  revalidatePath("/");
  revalidatePath("/chords");
}

export async function deletePreset(presetId: string) {
  const userId = await requireUserId();
  const id = parsePresetId(presetId);

  // Filtre sur userId : un utilisateur ne peut supprimer que ses propres presets.
  await prisma.preset.deleteMany({
    where: { id, userId },
  });
  revalidatePath("/");
  revalidatePath("/chords");
}
```

- [ ] **Step 6: Vérifier**

Run: `pnpm typecheck && pnpm test`
Expected: aucune erreur, tous les tests passent.

Vérification manuelle (connecté avec Google, API et front démarrés) : enregistrer un preset de gamme, une progression, puis les supprimer ; les listes se mettent à jour.

- [ ] **Step 7: Commit**

```bash
git add semaine-02-guitar-app/lib/preset-schema.ts semaine-02-guitar-app/tests/unit/preset-schema.test.ts semaine-02-guitar-app/app/actions/presets.ts semaine-02-guitar-app/package.json semaine-02-guitar-app/pnpm-lock.yaml
git commit -m "feat(front): validate preset server actions with Zod schemas"
git push
```

---

### Task 5: Test de bout en bout Playwright (front, local)

**Files:**
- Create: `semaine-02-guitar-app/playwright.config.ts`
- Create: `semaine-02-guitar-app/tests/e2e/playback.spec.ts`
- Modify: `semaine-02-guitar-app/package.json` (script `test:e2e`)
- Modify: `.gitignore` (racine)

**Interfaces:**
- Consumes: page d'accueil (boutons « Lire » de l'harmonisation, rendus sans IA), lecteur sur `/chords` (titre `h2` « Lecture — … », bouton « Lecture »).
- Produces: script `pnpm test:e2e`.

- [ ] **Step 1: Installer**

Run: `pnpm add -D @playwright/test && pnpm exec playwright install chromium`

Dans `package.json`, scripts :

```json
"test:e2e": "playwright test",
```

Dans `.gitignore` (racine), ajouter :

```
# playwright
semaine-02-guitar-app/test-results/
semaine-02-guitar-app/playwright-report/
```

- [ ] **Step 2: Configurer**

Créer `semaine-02-guitar-app/playwright.config.ts` :

```ts
import { defineConfig, devices } from "@playwright/test";

// Prérequis : l'API FastAPI doit tourner sur http://127.0.0.1:8000.
export default defineConfig({
  testDir: "tests/e2e",
  timeout: 60_000,
  use: {
    baseURL: "http://localhost:3000",
    locale: "fr-FR",
    trace: "retain-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: {
    command: "pnpm dev --port 3000",
    url: "http://localhost:3000",
    reuseExistingServer: true,
    timeout: 120_000,
  },
});
```

- [ ] **Step 3: Écrire le test**

Créer `semaine-02-guitar-app/tests/e2e/playback.spec.ts` :

```ts
import { expect, test } from "@playwright/test";

test("Lire ouvre le lecteur visible sur la page Accords", async ({ page }) => {
  await page.goto("/");

  const playButton = page.getByRole("button", { name: "Lire" }).first();
  await playButton.scrollIntoViewIfNeeded();
  await playButton.click();

  await expect(page).toHaveURL(/\/chords$/);
  const playerTitle = page.getByRole("heading", { level: 2, name: /^Lecture —/ });
  await expect(playerTitle).toBeInViewport();
  await expect(page.getByRole("button", { name: "Lecture", exact: true })).toBeVisible();
});

test("Le réglage Temps / accord est conservé après rechargement", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Lire" }).first().click();
  await expect(page).toHaveURL(/\/chords$/);

  const beats = page.getByRole("spinbutton", { name: "Temps / accord" });
  await beats.fill("6");
  await beats.press("Enter");

  await page.reload();
  await expect(page.getByRole("spinbutton", { name: "Temps / accord" })).toHaveValue("6");
});
```

- [ ] **Step 4: Lancer**

Dans un terminal : `cd semaine-03-guitar-api && source .venv/bin/activate && uvicorn main:app --port 8000`
Puis : `cd semaine-02-guitar-app && pnpm test:e2e`
Expected: `2 passed`.

Si le second test échoue parce que le lecteur disparaît au rechargement, vérifier que la progression est bien relue depuis `sessionStorage` (comportement existant) avant de modifier le test.

- [ ] **Step 5: Vérifier que Vitest n'exécute pas les tests e2e**

Run: `pnpm test && pnpm typecheck`
Expected: seuls les fichiers `tests/unit` sont exécutés ; aucune erreur de type.

- [ ] **Step 6: Commit**

```bash
git add semaine-02-guitar-app/playwright.config.ts semaine-02-guitar-app/tests/e2e semaine-02-guitar-app/package.json semaine-02-guitar-app/pnpm-lock.yaml .gitignore
git commit -m "test(front): add Playwright end-to-end test for progression playback"
git push
```

---

### Task 6: Migration Prisma de référence + documentation BDD

**Files:**
- Create: `semaine-02-guitar-app/prisma/migrations/0_init/migration.sql`
- Create: `semaine-02-guitar-app/prisma/migrations/migration_lock.toml`
- Modify: `semaine-02-guitar-app/package.json` (scripts `db:migrate`, `db:status`)
- Create: `docs/dossier-pro/conception/bdd.md`
- Create: `docs/dossier-pro/conception/mcd.mmd`, `docs/dossier-pro/conception/mcd.png`

**Interfaces:**
- Consumes: `prisma/schema.prisma` (inchangé), `prisma.config.ts` (`migrations.path = "prisma/migrations"`).
- Produces: dossier `prisma/migrations` versionné ; `bdd.md` et `mcd.png` utilisés par le DP (AT2-3) et le diaporama.

- [ ] **Step 1: Générer le SQL de la migration initiale**

```bash
cd semaine-02-guitar-app
mkdir -p prisma/migrations/0_init
pnpm prisma migrate diff --from-empty --to-schema prisma/schema.prisma --script -o prisma/migrations/0_init/migration.sql
head -3 prisma/migrations/0_init/migration.sql
```

Expected: le fichier commence par `-- CreateTable` et contient les 5 tables `accounts`, `sessions`, `users`, `verification_tokens`, `presets`.

Créer `prisma/migrations/migration_lock.toml` :

```toml
# Please do not edit this file manually
# It should be added in your version-control system (e.g., Git)
provider = "postgresql"
```

- [ ] **Step 2: Vérifier l'absence d'écart avec la base de production**

Run: `pnpm prisma migrate diff --from-config-datasource --to-schema prisma/schema.prisma --exit-code`
Expected: code de sortie `0` (« No difference detected »). Si le code est `2`, **s'arrêter** : la base de production diffère du schéma, il faut analyser l'écart avant toute migration.

- [ ] **Step 3: Tester sur une branche Neon (candidat)**

1. Dans la console Neon, créer une branche `baseline-test` depuis la branche principale.
2. Copier sa chaîne de connexion.
3. Exécuter :

```bash
DATABASE_URL="<url-de-la-branche>" pnpm prisma migrate resolve --applied 0_init
DATABASE_URL="<url-de-la-branche>" pnpm prisma migrate status
```

Expected: `Migration 0_init marked as applied.` puis `Database schema is up to date!`

- [ ] **Step 4: Appliquer sur la production**

Run: `pnpm prisma migrate resolve --applied 0_init && pnpm prisma migrate status`
Expected: `Database schema is up to date!`. Supprimer ensuite la branche Neon `baseline-test`.

- [ ] **Step 5: Ajouter les scripts**

Dans `package.json`, scripts :

```json
"db:migrate": "prisma migrate deploy",
"db:status": "prisma migrate status",
```

- [ ] **Step 6: Écrire le MCD (Mermaid)**

Créer `docs/dossier-pro/conception/mcd.mmd` :

```mermaid
erDiagram
    USER ||--o{ ACCOUNT : "se connecte via"
    USER ||--o{ SESSION : "ouvre"
    USER ||--o{ PRESET : "enregistre"
    USER {
        string id PK "cuid"
        string name
        string email UK
        datetime email_verified
        string image
    }
    ACCOUNT {
        string id PK
        string user_id FK
        string provider
        string provider_account_id
        string type
    }
    SESSION {
        string id PK
        string session_token UK
        string user_id FK
        datetime expires
    }
    PRESET {
        string id PK
        string user_id FK
        string name
        int root_pc "0..11"
        string scale_or_chord
        string type "scale | chord | progression"
        string caged_pos "nullable"
        string description "nullable"
        json chords "progression uniquement"
        datetime created_at
    }
    VERIFICATION_TOKEN {
        string identifier
        string token
        datetime expires
    }
```

Run: `npx -y @mermaid-js/mermaid-cli@11 -i docs/dossier-pro/conception/mcd.mmd -o docs/dossier-pro/conception/mcd.png -b white -w 1600`
Expected: `mcd.png` créé ; l'ouvrir et vérifier la lisibilité.

- [ ] **Step 7: Écrire `bdd.md`**

Créer `docs/dossier-pro/conception/bdd.md` :

```markdown
# Base de données — Guitar App

SGBD : PostgreSQL hébergé sur Neon (offre gratuite). ORM : Prisma 7. Schéma : `semaine-02-guitar-app/prisma/schema.prisma`.

## Dictionnaire des données (entité Preset)

| Attribut | Type | Contraintes | Rôle |
|---|---|---|---|
| id | texte (cuid) | clé primaire | Identifiant non devinable |
| user_id | texte | clé étrangère → users.id, NOT NULL | Propriétaire |
| name | texte | NOT NULL, 1 à 80 caractères (Zod) | Nom choisi par l'utilisateur |
| root_pc | entier | NOT NULL, 0 à 11 | Fondamentale (Do = 0) |
| scale_or_chord | texte | NOT NULL | Clé de gamme ou type d'accord |
| type | texte | NOT NULL, scale / chord / progression | Nature du preset |
| caged_pos | texte | nullable | Forme CAGED (accords) |
| description | texte | nullable | Description (progressions) |
| chords | JSON | nullable | Liste d'accords d'une progression |
| created_at | horodatage | défaut now() | Tri des listes |

## MCD (Merise)

- UTILISATEUR (1,1) — ENREGISTRE — (0,n) PRESET : un preset appartient à un seul utilisateur ; un utilisateur a zéro ou plusieurs presets.
- UTILISATEUR (1,1) — SE CONNECTE VIA — (0,n) COMPTE : un compte OAuth (Google) par fournisseur.
- UTILISATEUR (1,1) — OUVRE — (0,n) SESSION.
- JETON DE VÉRIFICATION : entité indépendante imposée par Auth.js.

Diagramme : `mcd.png`.

## MLD

- users (**id**, name, email, email_verified, image)
- accounts (**id**, #user_id, type, provider, provider_account_id, refresh_token, access_token, expires_at, token_type, scope, id_token, session_state) — unique (provider, provider_account_id)
- sessions (**id**, session_token, #user_id, expires) — session_token unique
- presets (**id**, #user_id, name, root_pc, scale_or_chord, type, caged_pos, description, chords, created_at)
- verification_tokens (identifier, token, expires) — unique (identifier, token)

## Choix de conception

- **Suppression en cascade** (`onDelete: Cascade`) : supprimer un utilisateur supprime ses comptes, sessions et presets (pas de données orphelines, conformité RGPD).
- **Email unique** : un même email ne crée pas deux utilisateurs.
- **Identifiants cuid** : non séquentiels, ils ne révèlent pas le nombre d'enregistrements et ne sont pas devinables.
- **Colonne JSON `chords`** : une progression est toujours lue et écrite en bloc ; une table d'association ne serait jamais interrogée accord par accord. Le format est validé côté serveur (Zod) avant écriture.
- **Une seule table Preset** pour gammes, accords et progressions, discriminée par `type` : les attributs sont très proches ; les attributs spécifiques sont nullables.
- **Nommage** : modèles Prisma en camelCase, tables et colonnes en snake_case via `@@map` / `@map`.

## Migrations

- Migration de référence `0_init` générée par `prisma migrate diff` à partir du schéma existant, marquée comme appliquée sur Neon (`prisma migrate resolve --applied 0_init`) après un test sur une branche Neon.
- Les évolutions futures passent par `prisma migrate dev` (local) puis `pnpm db:migrate` (`prisma migrate deploy`) en production.

## Données NoSQL

Les progressions générées par l'IA sont mises en cache dans Redis (Upstash), au format clé/valeur avec expiration : voir `architecture.md`.
```

- [ ] **Step 8: Commit**

```bash
git add semaine-02-guitar-app/prisma/migrations semaine-02-guitar-app/package.json docs/dossier-pro/conception/bdd.md docs/dossier-pro/conception/mcd.mmd docs/dossier-pro/conception/mcd.png
git commit -m "docs(db): add Prisma baseline migration and database design documentation"
git push
```

---

### Task 7: Architecture, sécurité, besoins et cahier de recettes

**Files:**
- Create: `docs/dossier-pro/conception/architecture.mmd`, `architecture.png`, `architecture.md`
- Create: `docs/dossier-pro/conception/securite.md`
- Create: `docs/dossier-pro/conception/besoins.md`
- Create: `docs/dossier-pro/tests/cahier-recettes.md`

**Interfaces:**
- Consumes: Tasks 1 à 6 (cache Redis, limitation, Zod, tests, migrations) pour que les documents décrivent l'état réel.
- Produces: documents sources des exemples AT2-1, AT2-2, AT3-1 et des passages sécurité du DP.

- [ ] **Step 1: Schéma d'architecture**

Créer `docs/dossier-pro/conception/architecture.mmd` :

```mermaid
flowchart LR
    U["Navigateur<br/>(guitariste)"] -->|HTTPS| V["Vercel<br/>Next.js 16 (front + server actions)"]
    V -->|"Auth.js OAuth"| G["Google OAuth"]
    V -->|"Prisma (SQL)"| N[("Neon<br/>PostgreSQL")]
    V -->|"HTTPS REST (fetch serveur)"| R["Render<br/>FastAPI (logique musicale)"]
    R -->|"REST (clé/valeur)"| C[("Upstash<br/>Redis")]
    R -->|"API compatible OpenAI"| L["Groq<br/>LLM"]
    GH["GitHub<br/>(CI Actions)"] -.->|"déploiement continu"| V
    GH -.->|"déploiement continu"| R
```

Run: `npx -y @mermaid-js/mermaid-cli@11 -i docs/dossier-pro/conception/architecture.mmd -o docs/dossier-pro/conception/architecture.png -b white -w 1800`
Expected: `architecture.png` lisible.

Créer `docs/dossier-pro/conception/architecture.md` :

```markdown
# Architecture — Guitar App

![Architecture](architecture.png)

## Couches

| Couche | Technologie | Responsabilité |
|---|---|---|
| Présentation | React 19 (composants client) | Manche interactif, lecteur, formulaires, i18n FR/EN, thème |
| Application (BFF) | Next.js 16 App Router (Server Components, server actions) | Authentification, appels à l'API, accès base de données |
| Métier | FastAPI (Python) | Gammes, formes CAGED, harmonisation, recommandations IA |
| Données | PostgreSQL (Neon) via Prisma ; Redis (Upstash) | Utilisateurs et presets ; cache des progressions IA |
| Services externes | Google OAuth, Groq | Identité ; génération de progressions |

## Justification des choix

- **Séparer la logique musicale dans une API Python** : calculs testables indépendamment de l'interface (pytest), réutilisables par un autre client (application mobile), et Python adapté au traitement des données musicales.
- **Next.js côté serveur comme intermédiaire** : l'URL de l'API et les secrets restent côté serveur ; les server actions évitent d'exposer une API publique pour les presets.
- **PostgreSQL** pour les données relationnelles avec propriétaire (utilisateur → presets) ; **Redis** pour un cache clé/valeur avec expiration, partagé et persistant entre les redémarrages de l'instance Render.
- **Hébergeurs gratuits** (Vercel, Render, Neon, Upstash, Groq) : contrainte budgétaire d'un projet de formation. Limite assumée : la mise en veille de Render provoque un démarrage à froid d'environ 30 s.

## Flux principal : générer une progression IA

1. L'utilisateur choisit une gamme ; le composant client appelle `fetchProgressions` (`lib/guitar-api.ts`).
2. L'API vérifie la limitation d'appels, puis cherche la clé dans Redis.
3. Si absente, elle construit le prompt, appelle Groq, valide la réponse (Pydantic), corrige la tonalité et met le résultat en cache 24 h.
4. En cas d'échec de l'IA, un générateur à base de règles (`recommend_fallback.py`) renvoie des progressions classiques.
```

- [ ] **Step 2: Document sécurité**

Créer `docs/dossier-pro/conception/securite.md` :

```markdown
# Sécurité — Guitar App

## Mesures en regard de l'OWASP Top 10 (2021)

| Risque OWASP | Mesure dans le projet | Preuve |
|---|---|---|
| A01 Contrôle d'accès défaillant | Server actions protégées par session ; suppression filtrée par `userId` | `app/actions/presets.ts` |
| A02 Défaillances cryptographiques | HTTPS partout (Vercel, Render) ; jetons OAuth gérés par Auth.js ; aucun mot de passe stocké | `auth.ts` |
| A03 Injection | Requêtes paramétrées par Prisma ; validation Zod (front) et Pydantic (API) ; aucun HTML injecté (`dangerouslySetInnerHTML` absent) | `lib/preset-schema.ts`, `main.py` |
| A04 Conception non sécurisée | Logique métier isolée dans l'API ; repli sans IA ; limitation d'appels | `rate_limit.py`, `recommend_fallback.py` |
| A05 Mauvaise configuration | CORS restreint aux domaines Vercel du projet ; méthodes GET/POST uniquement | `main.py` (`CORSMiddleware`) |
| A07 Identification et authentification | Connexion déléguée à Google (OAuth 2.0) via Auth.js ; sessions en base | `auth.ts`, table `sessions` |
| A09 Journalisation | Avertissements journalisés en cas de panne Redis ; erreurs IA remontées avec code HTTP explicite (429, 502, 503) | `cache.py`, `main.py` |

## Secrets

- Aucun secret dans le dépôt : `.env*` ignorés par Git, seuls les `.env.example` sont versionnés avec des valeurs factices.
- Secrets de production saisis dans les interfaces Vercel et Render (variables d'environnement).

## Protection du quota IA

- `/recommend/chords` limité à `RECOMMEND_RATE_LIMIT` appels par minute et par client (HTTP 429 au-delà).
- Cache Redis de 24 h : une même demande ne consomme le quota qu'une fois.
- Limite connue : l'identifiant client vient de `X-Forwarded-For`, qui peut être falsifié ; le limiteur est en mémoire (une seule instance). Pour plusieurs instances, la limitation passerait dans Redis.

## RGPD

- Données personnelles minimales : nom, email et avatar fournis par Google.
- Suppression en cascade des données d'un utilisateur supprimé.
```

- [ ] **Step 3: Besoins, persona et trame des maquettes**

Créer `docs/dossier-pro/conception/besoins.md` :

```markdown
# Analyse des besoins — Guitar App

## Persona

**Léa, 24 ans, guitariste intermédiaire.** Elle joue depuis deux ans, connaît ses accords ouverts, mais ne sait pas quelles gammes utiliser pour improviser ni comment déplacer un accord sur le manche. Elle s'entraîne sur son ordinateur ou sa tablette, souvent avec un métronome.

## User stories

| N° | En tant que… | je veux… | afin de… | Critères d'acceptation |
|---|---|---|---|---|
| US1 | guitariste | afficher une gamme sur le manche à partir d'une fondamentale | savoir où placer mes doigts | 22 gammes ; notes colorées par degré ; option bémols |
| US2 | guitariste | voir un accord dans ses 5 formes CAGED | jouer le même accord à plusieurs endroits du manche | sélection fondamentale + type ; diagramme et manche synchronisés |
| US3 | guitariste | voir les accords diatoniques d'une gamme | comprendre quels accords vont ensemble | 7 accords avec chiffres romains et explication |
| US4 | guitariste | obtenir des progressions proposées par une IA | trouver des idées de morceaux | 3 à 8 accords ; bouton rafraîchir ; repli sans IA en cas d'erreur |
| US5 | guitariste | écouter une progression en boucle avec métronome | m'entraîner en rythme | BPM 40–200 ; temps par accord 1–16 ; volumes séparés |
| US6 | utilisateur connecté | enregistrer mes gammes, accords et progressions | les retrouver plus tard | connexion Google ; liste personnelle ; suppression |
| US7 | utilisateur anglophone | utiliser l'application en anglais | comprendre l'interface | bascule FR/EN mémorisée |
| US8 | utilisateur | choisir un thème clair ou sombre | jouer dans de bonnes conditions de lumière | bascule mémorisée |

## Maquettes à réaliser (candidat, Figma ou Excalidraw)

1. **Page Gammes (desktop)** : barre de navigation ; sélecteurs fondamentale / gamme / bémols / degrés ; manche ; boutons de navigation de section ; blocs Harmonisation et Progressions IA.
2. **Page Accords (desktop)** : lecteur de progression en haut ; sélecteurs ; formes CAGED ; diagramme ; bibliothèque d'accords.
3. **Page Gammes (mobile)** : sélecteurs empilés, manche défilant horizontalement.

Exporter les maquettes en PNG dans `docs/dossier-pro/conception/maquettes/`.

## Contraintes

- Accessible au clavier, contrastes suffisants dans les deux thèmes.
- Fonctionne sans compte (consultation) ; compte requis uniquement pour enregistrer.
- Budget nul : hébergement sur offres gratuites.
```

- [ ] **Step 4: Cahier de recettes**

Créer `docs/dossier-pro/tests/cahier-recettes.md` :

```markdown
# Cahier de recettes — Guitar App

Environnement : production (https://formation-fullstack.vercel.app), navigateur Chrome desktop. Date d'exécution : [à remplir].

## Stratégie de tests

| Niveau | Outil | Périmètre | Exécution |
|---|---|---|---|
| Unitaire API | pytest | gammes, CAGED, harmonisation, i18n, IA (validation, alignement), cache, limitation | CI à chaque push |
| Unitaire front | Vitest | préférences de lecture, stockage de la progression, validation des presets | CI à chaque push |
| Bout en bout | Playwright | parcours Accueil → Lire → lecteur ; persistance du réglage | local, avant mise en production |
| Recette manuelle | ce document | fonctionnalités utilisateur | avant chaque mise en production |

## Scénarios

| N° | US | Scénario | Résultat attendu | Résultat obtenu |
|---|---|---|---|---|
| R1 | US1 | Choisir Mi, gamme Pentatonique mineure | 5 notes par octave, fondamentale mise en évidence | |
| R2 | US1 | Cocher « Bémols » | les dièses deviennent des bémols | |
| R3 | US2 | Page Accords, La mineur, forme E | diagramme et manche affichent la forme | |
| R4 | US3 | Do majeur, section Harmonisation | 7 accords I à vii° | |
| R5 | US4 | Section Progressions IA, 5 accords | progressions de 5 accords exactement | |
| R6 | US4 | Rafraîchir deux fois de suite | nouvelles propositions ; au-delà de 10 par minute, message d'erreur explicite | |
| R7 | US5 | Lire une progression, régler 2 temps par accord | l'accord change tous les 2 temps | |
| R8 | US5 | Activer le métronome, décocher le temps 3 | pas de clic sur le temps 3 | |
| R9 | US6 | Non connecté : tenter d'enregistrer | invitation à se connecter, aucun enregistrement | |
| R10 | US6 | Connecté : enregistrer puis supprimer un preset | apparaît puis disparaît de la liste | |
| R11 | US7 | Basculer en EN | libellés et noms de gammes en anglais | |
| R12 | US8 | Basculer en thème clair puis recharger | thème conservé | |
| R13 | — | API indisponible pour l'IA (clé invalide) | progressions de repli affichées | |
```

- [ ] **Step 5: Commit**

```bash
git add docs/dossier-pro/conception docs/dossier-pro/tests
git commit -m "docs: add architecture, security, requirements and acceptance test book"
git push
```

---

## Plans suivants (hors de ce document)

1. **Rédaction et génération du dossier professionnel** : 11 exemples Markdown dans `docs/dossier-pro/exemples/` et script `build_dp.py` (python-docx + LibreOffice). Les exemples AT1-1, AT1-2, AT1-3, AT1-4, AT2-2, AT3-2, AT3-3 peuvent être rédigés dès maintenant, en parallèle de ce plan.
2. **Diaporama de soutenance** (`.pptx` → `.odp`, environ 25 diapositives, notes du présentateur) et fiches de préparation de l'oral.
