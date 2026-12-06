# Architecture — Guitar App

![Architecture](architecture.png)

Source du diagramme : `architecture.mmd`.

## Couches

| Couche | Technologie | Responsabilité |
|---|---|---|
| Présentation | React 19 (composants client, `components/*PageClient.tsx`) | Manche interactif, lecteur de progression, formulaires, i18n FR/EN, thème clair/sombre |
| Application (BFF) | Next.js 16 App Router (Server Components, server actions) | Authentification, rendu initial (listes de gammes et d'accords lues sur l'API), accès base de données (presets) |
| Métier | FastAPI (Python) | Gammes, formes CAGED, harmonisation, degrés, recommandations IA |
| Données | PostgreSQL (Neon) via Prisma ; Redis (Upstash) | Utilisateurs, sessions et presets ; cache des progressions IA |
| Services externes | Google OAuth, Groq | Identité ; génération de progressions |

## Deux chemins vers l'API

- **Côté serveur (Vercel → Render)** : les Server Components `app/page.tsx` et `app/chords/page.tsx` appellent `fetchScales`, `fetchChordTypes`, `fetchChordLibrary` et `fetchDegreeStyles` (`lib/guitar-api.ts`) pour le premier affichage.
- **Côté navigateur (navigateur → Render)** : les composants client `HomePageClient` et `ChordsPageClient` appellent directement l'API pour les données qui dépendent des choix de l'utilisateur (`fetchScaleNotes`, `fetchScaleHarmonization`, `fetchChordProgressions`, `fetchChordFrets`). L'URL de l'API est donc publique (`NEXT_PUBLIC_GUITAR_API_URL`) et l'API autorise par CORS les seuls domaines Vercel du projet.

L'API ne reçoit ni session ni identifiant d'utilisateur. Seule donnée personnelle : l'adresse IP du client, gardée en mémoire comme clé de limitation d'appels lorsqu'une requête déclenche un appel à l'IA (purgée lors du premier appel suivant au limiteur survenant après 60 s, au pire conservée jusqu'à la mise en veille de l'instance Render) et non journalisée par le code (le journal d'accès d'uvicorn et Render l'enregistrent toutefois, voir `securite.md`). Les presets ne transitent que par les server actions de Next.js.

## Justification des choix

- **Séparer la logique musicale dans une API Python** : calculs testables indépendamment de l'interface (pytest), réutilisables par un autre client (application mobile), et Python adapté au traitement des données musicales.
- **Next.js côté serveur comme intermédiaire pour les données personnelles** : la chaîne de connexion à la base, les secrets OAuth et `AUTH_SECRET` restent côté serveur ; les server actions évitent d'exposer une API publique pour les presets.
- **Appels directs du navigateur à l'API pour la musique** : ces données sont publiques et sans secret ; un aller-retour par Vercel ajouterait de la latence sans gain de sécurité.
- **PostgreSQL** pour les données relationnelles avec propriétaire (utilisateur → presets) ; **Redis** pour un cache clé/valeur avec expiration, partagé et conservé entre les redémarrages et mises en veille de l'instance Render.
- **Hébergeurs gratuits** (Vercel, Render, Neon, Upstash, Groq) : contrainte budgétaire d'un projet de formation. Limite assumée : la mise en veille de Render provoque un démarrage à froid de 30 à 60 s après inactivité.

## Flux principal : générer une progression IA

1. L'utilisateur choisit une gamme et une fondamentale ; le composant client `HomePageClient` appelle `fetchChordProgressions` (`lib/guitar-api.ts`), qui envoie `POST /recommend/chords` à l'API depuis le navigateur.
2. L'API valide le corps de la requête (Pydantic : `root_pc` 0 à 11, `chord_count` 3 à 8) et renvoie HTTP 404 si la gamme est inconnue.
3. Sauf demande de rafraîchissement (`force_refresh`), elle cherche le résultat dans le cache (`cache.py`) sous la clé `progressions:v1:<fournisseur>:<modèle>:<gamme>:<fondamentale>:<nombre d'accords>:<langue>` (le préfixe de version est incrémenté quand le prompt ou le format de réponse change). Un résultat trouvé en cache est renvoyé sans consommer le quota.
4. Si absent (ou en cas de rafraîchissement), elle vérifie d'abord la limitation d'appels (`rate_limit.py`, HTTP 429 au-delà) : seuls les vrais appels à l'IA consomment le quota. Elle construit ensuite le prompt, appelle Groq (`llm_provider.py`, `recommend_ai.py`), valide la réponse JSON (Pydantic), écarte les accords inconnus et les progressions de mauvaise longueur, corrige la tonalité si l'IA a répondu dans une autre, puis met le résultat en cache pour `PROGRESSIONS_CACHE_TTL` secondes (86 400 s, soit 24 h, par défaut).
5. En cas d'échec de l'IA (clé absente ou invalide, quota, réponse invalide), un générateur à base de règles (`recommend_fallback.py`) renvoie des progressions classiques marquées `"source": "rules"` ; l'interface affiche alors un avertissement.

## Cache : Redis ou mémoire

`cache.py` choisit le stockage au démarrage :

- `UPSTASH_REDIS_REST_URL` et `UPSTASH_REDIS_REST_TOKEN` définis : `RedisCache` (client `upstash-redis`, requêtes REST). Une panne Redis est journalisée (`logger.warning`) et la requête continue sans cache.
- Sinon : `MemoryCache`, propre au processus et perdu à chaque redémarrage. Ce repli est signalé par un avertissement dans les journaux (`logger.warning`) lors de la création du cache.
- Limite : aucun délai maximal (timeout) n'est configuré sur le client Redis ; un Redis lent ralentit la requête au lieu de basculer sans cache.

## Intégration et déploiement continus

- GitHub Actions (`.github/workflows/ci.yml`), à chaque push sur `main` et à chaque pull request : `pytest` pour l'API ; `pnpm typecheck` et `pnpm test` (Vitest) pour le front.
- Vercel (dossier racine `semaine-02-guitar-app`) et Render (dossier racine `semaine-03-guitar-api`) sont reliés au dépôt GitHub. Configuration attendue, à vérifier dans les tableaux de bord Vercel et Render : redéploiement automatique à chaque push sur `main`. La CI ne déclenche aucun déploiement et le dépôt ne conditionne pas le déploiement à son succès : sauf réglage contraire dans ces tableaux de bord, un push qui casse les tests est quand même déployé.
- Les tests Playwright (`tests/e2e/`) s'exécutent en local, avant mise en production.
