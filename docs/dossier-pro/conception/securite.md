# Sécurité — Guitar App

## Mesures en regard de l'OWASP Top 10 (2021)

| Risque OWASP | Mesure dans le projet | Preuve |
|---|---|---|
| A01 Contrôle d'accès défaillant | Chaque server action commence par `requireUserId()` (session obligatoire, sinon erreur `Unauthorized`) ; le `userId` vient de la session, jamais du formulaire ; la suppression filtre sur `{ id, userId }`, donc un utilisateur ne peut supprimer que ses propres presets ; les listes de presets sont filtrées par `userId` ; protection CSRF de Next.js : server actions appelables uniquement en POST, origine de la requête comparée à l'hôte | `app/actions/presets.ts`, `app/page.tsx`, `app/chords/page.tsx` |
| A02 Défaillances cryptographiques | HTTPS partout (Vercel, Render, Neon, Upstash) ; aucun mot de passe stocké (connexion Google) ; jeton de session aléatoire géré par Auth.js | `auth.ts` |
| A03 Injection | Requêtes paramétrées par Prisma (aucune requête SQL écrite à la main) ; validation Zod des server actions (messages en français) et Pydantic de l'API ; React échappe les textes affichés, y compris ceux produits par l'IA (`dangerouslySetInnerHTML` absent du code) | `lib/preset-schema.ts`, `main.py`, `recommend_ai.py` |
| A04 Conception non sécurisée | Logique métier isolée dans l'API ; réponse de l'IA validée puis filtrée (types d'accords autorisés, nombre d'accords, tonalité) ; repli sans IA ; limitation d'appels | `recommend_ai.py`, `recommend_fallback.py`, `rate_limit.py` |
| A05 Mauvaise configuration | CORS restreint à `localhost:3000`, au domaine de production et aux prévisualisations Vercel du projet (expression régulière) ; méthodes GET et POST uniquement | `main.py` (`CORSMiddleware`) |
| A07 Identification et authentification | Connexion déléguée à Google (OAuth 2.0) via Auth.js ; sessions stockées en base (`strategy: "database"`), révocables en supprimant la ligne | `auth.ts`, table `sessions` |
| A08 Intégrité des logiciels et des données | Dépendances du front figées par `pnpm-lock.yaml` et installées en `--frozen-lockfile` en CI (côté API, `requirements.txt` ne fixe que des versions minimales) | `.github/workflows/ci.yml` |
| A09 Journalisation | Avertissements journalisés en cas de panne Redis ou d'absence de configuration Upstash ; erreurs IA remontées avec un code HTTP explicite (429, 502, 503) | `cache.py`, `main.py` |

## Validation des entrées

- **Front (server actions)** : `lib/preset-schema.ts` (Zod 4). Nom de 1 à 80 caractères ; fondamentale entière de 0 à 11 (chaîne de 1 ou 2 chiffres, une valeur absente est refusée) ; gamme ou accord de 1 à 64 caractères ; type parmi `scale`, `chord`, `progression` ; position CAGED de 8 caractères au plus ; description de 500 caractères au plus ; progression de 1 à 16 accords, chacun avec une fondamentale de 0 à 11, un type d'accord de 1 à 32 caractères et un chiffre romain facultatif de 32 caractères au plus ; identifiant de preset de 1 à 64 caractères. Les messages de validation Zod sont rédigés en français ; en production, Next.js masque le message des erreurs levées par une server action et l'interface affiche une erreur générique. (Les messages de l'API, comme le détail de l'erreur 429, sont en anglais mais ne sont pas affichés à l'utilisateur.) Testé par `tests/unit/preset-schema.test.ts`.
- **API** : paramètres typés et bornés par FastAPI et Pydantic (`root_pc` de 0 à 11, `chord_count` de 3 à 8) ; gamme inconnue → HTTP 404.
- **Réponse de l'IA** (donnée externe, non fiable) : JSON validé par Pydantic (`ProgressionsPayload`), accords de type inconnu écartés, progressions de mauvaise longueur rejetées, tonalité corrigée (`_align_progressions_to_root`).

## Secrets

- Aucun secret dans le dépôt : les fichiers `.env*` sont ignorés par Git ; seuls les `.env.example` sont versionnés, avec des valeurs factices.
- Secrets de production saisis dans les interfaces Vercel et Render (variables d'environnement) : `DATABASE_URL`, `AUTH_SECRET`, `AUTH_GOOGLE_ID`, `AUTH_GOOGLE_SECRET` côté Vercel ; `GROQ_API_KEY`, `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` côté Render.
- La CI n'utilise aucun secret : `DATABASE_URL` y pointe vers une adresse factice, seulement nécessaire à `prisma generate`.
- La clé Groq n'existe que sur l'API : le navigateur appelle l'API, jamais Groq directement.

## Protection du quota IA

- `POST /recommend/chords` est limité à `RECOMMEND_RATE_LIMIT` appels réels à l'IA par minute et par client (10 par défaut) ; au-delà, HTTP 429. Seules les demandes absentes du cache (ou un rafraîchissement explicite) consomment le quota : `recommend_progressions_ai` appelle le limiteur via le paramètre `before_llm_call`, juste avant l'appel au LLM ; une réponse servie depuis le cache et une gamme inconnue (HTTP 404) ne le consomment pas. Fenêtre glissante de 60 s, protégée par un verrou (`threading.Lock`) car FastAPI exécute les routes synchrones dans un pool de threads ; les clients inactifs sont purgés à chaque appel au limiteur. Testé par `test_cache_hits_do_not_consume_quota` et `test_unknown_scale_returns_404_without_consuming_quota`.
- Identification du client : **dernière** entrée de l'en-tête `X-Forwarded-For`, celle ajoutée par le proxy de Render ; les entrées précédentes viennent du client et peuvent être falsifiées, elles sont donc ignorées. Sans en-tête, l'adresse de la connexion (`request.client.host`). Testé par `test_forged_forwarded_prefix_does_not_bypass_limit`.
- Cache de 24 h (Redis) : une même demande (gamme, fondamentale, nombre d'accords, langue) ne consomme le quota qu'une fois, sauf rafraîchissement explicite.

### Limites connues

- Le choix de la dernière entrée de `X-Forwarded-For` suppose **exactement un proxy de confiance** (Render) devant l'API. Si un autre proxy était ajouté (CDN, répartiteur), la dernière entrée deviendrait l'adresse de ce proxy et tous les clients partageraient le même compteur. Si l'API était exposée sans proxy, un client pourrait choisir librement son identifiant.
- Le limiteur est en mémoire, propre au processus : il est remis à zéro à chaque redémarrage ou mise en veille de Render et n'est pas partagé entre plusieurs instances. Pour plusieurs instances, le compteur passerait dans Redis.
- CORS ne protège que contre les autres sites ouverts dans un navigateur : un script (curl) peut appeler l'API directement. La limitation d'appels reste la vraie protection du quota.
- Sans les variables Upstash, l'API bascule sur le cache en mémoire (avertissement `logger.warning` dans les journaux) : le cache est perdu à chaque redémarrage et le quota est alors moins bien protégé.
- Aucun délai maximal (timeout) n'est configuré sur le client Redis : un Redis lent ralentit la requête au lieu de basculer sans cache.

### À vérifier en production

- Confirmer que Render ajoute exactement une adresse IP client, en dernière position de `X-Forwarded-For` : appeler `POST /recommend/chords` au-delà de la limite depuis deux réseaux en même temps (par exemple Wi-Fi et partage 4G) avec des demandes non mises en cache ; l'un doit recevoir HTTP 429 pendant que l'autre reçoit encore HTTP 200.

## RGPD

- Données personnelles minimales : nom, email et avatar fournis par Google ; aucune donnée personnelle n'est envoyée à Groq. L'API FastAPI ne reçoit aucune donnée de compte, mais reçoit l'adresse IP du client (donnée personnelle selon la CNIL) : le code la garde en mémoire comme clé de limitation d'appels lorsqu'une requête déclenche un appel à l'IA, et ne la journalise pas. L'entrée est purgée lors du premier appel suivant au limiteur (requête de n'importe quel client déclenchant un appel à l'IA) survenant après 60 s ; sans nouvelle requête, elle reste au pire en mémoire jusqu'à la mise en veille de l'instance Render. En revanche, le journal d'accès d'uvicorn (actif par défaut, `Procfile`) et les journaux de la plateforme Render enregistrent l'adresse IP de chaque requête.
- Auth.js enregistre aussi dans la table `accounts` les jetons OAuth renvoyés par Google (colonnes `access_token`, `id_token`, `refresh_token`), en clair : la base Neon est donc une donnée sensible (accès restreint, connexion chiffrée).
- Suppression en cascade (`onDelete: Cascade`) : supprimer un utilisateur supprime ses comptes, sessions et presets (voir [bdd.md](bdd.md)).
- Limite : l'application ne propose pas encore de suppression de compte en libre-service ; une demande d'effacement est traitée à la main dans la base.
- Préférences (thème, langue, réglages du lecteur) stockées dans le navigateur (cookies et `localStorage`), sans compte et sans traçage.

## Autres limites

- Pas d'en-têtes de sécurité personnalisés (Content-Security-Policy, etc.) : `next.config.ts` est vide.
- Le détail des erreurs IA (HTTP 502 et champ `ai_error` du repli) contient le message technique de l'erreur (fournisseur, cause) ; il ne contient pas la clé, mais pourrait être remplacé par un message générique.
