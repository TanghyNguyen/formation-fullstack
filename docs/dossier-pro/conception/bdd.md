# Base de données — Guitar App

SGBD : PostgreSQL hébergé sur Neon (offre gratuite). ORM : Prisma 7. Schéma : `semaine-02-guitar-app/prisma/schema.prisma`.

## Dictionnaire des données (entité Preset)

Les tables `users`, `accounts`, `sessions` et `verification_tokens` sont imposées par la bibliothèque Auth.js (adaptateur Prisma) : leur structure n'est pas un choix du projet, c'est pourquoi le dictionnaire ne détaille que l'entité métier Preset.

| Attribut | Type | Contraintes | Rôle |
|---|---|---|---|
| id | texte (cuid) | clé primaire | Identifiant non séquentiel |
| user_id | texte | clé étrangère → users.id, NOT NULL | Propriétaire |
| name | texte | NOT NULL, 1 à 80 caractères (Zod) | Nom choisi par l'utilisateur |
| rootPc | entier | NOT NULL, 0 à 11 (Zod) | Fondamentale (Do = 0) |
| scaleOrChord | texte | NOT NULL | Clé de gamme ou type d'accord |
| type | texte | NOT NULL, scale / chord / progression (Zod) | Nature du preset |
| cagedPos | texte | nullable | Forme CAGED (accords) |
| description | texte | nullable | Description (progressions) |
| chords | JSON (jsonb) | nullable | Liste d'accords d'une progression |
| createdAt | horodatage | NOT NULL, défaut now() | Tri des listes |

## MCD (Merise)

Diagramme : `mcd.png` (source `mcd.mmd`). Entités métier et attributs, sans types ni clés étrangères ; l'identifiant de chaque entité est souligné.

- UTILISATEUR (0,n) — ENREGISTRE — (1,1) PRESET : un preset appartient à un seul utilisateur ; un utilisateur a zéro ou plusieurs presets.
- UTILISATEUR (0,n) — SE CONNECTE VIA — (1,1) COMPTE : un compte OAuth (Google) appartient à un seul utilisateur ; un couple (fournisseur, identifiant chez le fournisseur) est unique.
- UTILISATEUR (0,n) — OUVRE — (1,1) SESSION : une session appartient à un seul utilisateur.
- JETON DE VÉRIFICATION n'apparaît pas dans le MCD : c'est une entité technique imposée par Auth.js (vérification d'email), sans aucune association avec les autres entités et sans signification métier. Elle figure dans le MLD.

## Passage MCD → MLD

Chaque association (0,n)–(1,1) devient une clé étrangère `user_id` dans la table du côté (1,1) (`presets`, `accounts`, `sessions`), qui référence `users.id` avec `ON DELETE CASCADE`. Aucune association (n,n) : aucune table d'association n'est nécessaire.

## MLD

Diagramme : `mld.png` (source `mld.mmd`), avec les noms physiques des colonnes et leurs types.

Notation : **clé primaire** en gras, #clé étrangère.

- users (**id**, name, email, email_verified, image) — email unique
- accounts (**id**, #user_id, type, provider, provider_account_id, refresh_token, access_token, expires_at, token_type, scope, id_token, session_state) — unique (provider, provider_account_id)
- sessions (**id**, session_token, #user_id, expires) — session_token unique
- presets (**id**, #user_id, name, rootPc, scaleOrChord, type, cagedPos, description, chords, createdAt)
- verification_tokens (identifier, token, expires) — unique (identifier, token), pas de clé primaire

Toutes les clés étrangères `user_id` référencent `users.id` avec `ON DELETE CASCADE`.

## Choix de conception

- **Suppression en cascade** (`onDelete: Cascade`) : supprimer un utilisateur supprime ses comptes, sessions et presets (pas de données orphelines, conformité RGPD).
- **Email unique** : un même email ne crée pas deux utilisateurs.
- **Identifiants cuid** : non séquentiels, difficilement prédictibles ; ils ne révèlent pas le nombre d'enregistrements.
- **Colonne JSON `chords`** : une progression est toujours lue et écrite en bloc ; une table d'association ne serait jamais interrogée accord par accord. Le format est validé côté serveur (Zod) avant écriture.
- **Une seule table Preset** pour gammes, accords et progressions, discriminée par `type` : les attributs sont très proches ; les attributs spécifiques sont nullables.
- **Nommage** : modèles Prisma en PascalCase, tables en snake_case via `@@map`. Seules les colonnes `user_id`, `provider_account_id`, `session_token` et `email_verified` sont renommées via `@map` ; les autres noms snake_case des tables Auth.js (`refresh_token`, `access_token`, `expires_at`, `token_type`, `id_token`, `session_state`) sont directement les noms des champs Prisma. Les colonnes propres aux presets (`rootPc`, `scaleOrChord`, `cagedPos`, `createdAt`) ont gardé le nom Prisma, déjà présent en production ; les renommer demanderait une migration dédiée.

## Migrations

- Migration de référence `0_init` générée par `prisma migrate diff --from-empty --to-schema` à partir du schéma existant (aucun écart constaté avec la base Neon : `prisma migrate diff --from-config-datasource --to-schema prisma/schema.prisma --exit-code` renvoie 0).
- Mise en place de la référence (étapes manuelles) :
  1. Dans la console Neon, créer une branche `baseline-test` depuis la branche principale et copier sa chaîne de connexion.
  2. `DATABASE_URL="<url-de-la-branche>" pnpm prisma migrate resolve --applied 0_init` puis `DATABASE_URL="<url-de-la-branche>" pnpm prisma migrate status` : attendu `Database schema is up to date!`.
  3. Sur la production : juste avant, vérifier que `DATABASE_URL` (fichier `.env`) cible bien la branche principale Neon, ou relancer le contrôle d'écart `prisma migrate diff --from-config-datasource --to-schema prisma/schema.prisma --exit-code` (attendu : code 0). Puis `pnpm prisma migrate resolve --applied 0_init && pnpm db:status`, et supprimer la branche `baseline-test`.
- Les évolutions futures passent par `prisma migrate dev` (local) puis `pnpm db:migrate` (`prisma migrate deploy`) en production ; `pnpm db:status` affiche l'état des migrations.

## Données NoSQL

Les progressions générées par l'IA sont mises en cache dans Redis (Upstash), au format clé/valeur avec expiration : voir [architecture.md](architecture.md).
