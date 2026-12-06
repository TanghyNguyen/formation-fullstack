---
activite: 2
exemple: 4
service: Formation CDA — projet Guitar App, accès aux données SQL et NoSQL
du: 2026-07-10
au: 2026-12-06
---
## Tâches
Guitar App lit et écrit deux sortes de données : les presets de chaque utilisateur, dans PostgreSQL, et les progressions générées par l'IA, mises en cache dans Redis. Je développe les composants d'accès à ces deux stockages.

- **Accès SQL avec Prisma.** Les server actions de `app/actions/presets.ts` créent et suppriment les presets. Chacune commence par `requireUserId()`, qui exige une session ; l'identifiant de l'utilisateur vient toujours de la session, jamais du formulaire. La suppression filtre sur le couple `{ id, userId }` : un utilisateur ne peut supprimer que ses propres presets. Les composants serveur `app/page.tsx` et `app/chords/page.tsx` lisent les presets de l'utilisateur connecté, filtrés par type et triés du plus récent au plus ancien.
- **Validation.** Avant toute écriture, `lib/preset-schema.ts` valide les données avec Zod : nom de 1 à 80 caractères, fondamentale de 0 à 11, type parmi trois valeurs, progression de 1 à 16 accords. Prisma exécute des requêtes paramétrées : aucune requête SQL n'est écrite à la main.
- **Accès NoSQL avec Redis.** Dans l'API, `cache.py` choisit le stockage au démarrage : lorsque les variables Upstash sont définies, il enregistre chaque résultat au format JSON dans Upstash Redis, par son API REST, sous une clé `progressions:v1:…` qui combine fournisseur, modèle, gamme, fondamentale, nombre d'accords et langue, avec une durée de vie de 24 heures. Une panne Redis est journalisée sans bloquer la requête. Sans configuration Upstash, un cache en mémoire prend le relais et un avertissement est écrit dans les journaux.

**Difficulté.** Au départ, chaque demande de progressions consomme le quota de 10 appels par minute, même quand la réponse vient du cache. Je transmets donc la vérification du quota à la fonction de génération, qui ne l'appelle qu'en cas d'absence en cache, juste avant l'appel au modèle. De même, je versionne les clés (`v1`) pour ne pas servir d'anciens résultats quand le prompt change.

Résultat : les 19 tests de `tests/unit/preset-schema.test.ts` et les 14 tests de `tests/test_cache.py` passent, dont un test qui vérifie qu'un résultat servi depuis le cache ne déclenche pas la vérification du quota.

## Moyens
Prisma 7.8 avec `@prisma/adapter-pg`, PostgreSQL (Neon) ; Next.js 16 (server actions, composants serveur) ; Zod 4 ; Auth.js pour la session. Côté API : Python, FastAPI, `upstash-redis` (Redis par API REST). Tests : Vitest 5 et pytest 8. Outils : Cursor, GitHub et GitHub Actions. Documentation : Prisma, Zod, Upstash.

## Avec qui
Je développe ces composants individuellement, dans le cadre de ma formation au C2RT, suivi par les formateurs. Au début du projet, j'écris en partie seul le code TypeScript ; je m'aide ensuite de l'assistant IA de Cursor pour générer des requêtes et des tests, relire les contrôles d'accès et diagnostiquer les erreurs de cache. Je teste chaque cas et je sais expliquer chaque requête.

## Informations complémentaires
Limite assumée : le contrôle de propriété des presets est vérifié à la main avec deux comptes Google (scénario R14 du cahier de recettes), pas encore par un test automatisé.
