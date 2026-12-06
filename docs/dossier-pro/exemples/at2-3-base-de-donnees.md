---
activite: 2
exemple: 3
service: Formation CDA — projet Guitar App, base de données PostgreSQL
du: 2026-06-16
au: 2026-12-06
---
## Tâches
Guitar App a besoin d'une base relationnelle liant les presets de chaque guitariste à un utilisateur authentifié.

- Sur la base Neon mise en place en juin, je pars des tables imposées par Auth.js : utilisateurs, comptes OAuth, sessions et jetons de vérification, décrites dans `prisma/schema.prisma`.
- Je modélise les données selon Merise. Le MCD comporte quatre entités, UTILISATEUR, PRESET, COMPTE et SESSION, reliées par trois associations de cardinalités (0,n)–(1,1) : un utilisateur enregistre zéro ou plusieurs presets, et un preset appartient à un seul utilisateur.
- Au passage au MLD, chaque association (0,n)–(1,1) devient une clé étrangère `user_id` dans la relation du côté (1,1), qui référence `users.id`. Aucune association n'étant de type (n,n), aucune relation supplémentaire n'est nécessaire. Dans la migration SQL, ces clés étrangères portent la règle `ON DELETE CASCADE`.
- Je justifie mes choix dans `docs/dossier-pro/conception/bdd.md` : une seule table `presets` discriminée par la colonne `type` (gamme, accord ou progression), car leurs attributs sont très proches et les attributs spécifiques sont facultatifs ; une colonne JSON `chords`, écart assumé à la première forme normale : une progression est toujours lue et écrite en bloc et validée par Zod ; des identifiants cuid non séquentiels ; un email unique ; la suppression en cascade pour ne laisser aucune donnée orpheline.
- En juillet, le modèle Preset évolue deux fois, par des colonnes facultatives qui ne touchent pas aux lignes existantes.

**Difficulté.** Jusqu'en décembre, j'applique le schéma à Neon avec `prisma db push`, sans historique des changements. Pour passer à des migrations versionnées sans perdre les données de production, je génère la migration de référence `prisma/migrations/0_init/migration.sql` avec `prisma migrate diff`, à partir d'une base vide. Je vérifie ensuite que la base Neon et le schéma sont identiques : le contrôle d'écart ne détecte aucune différence. Je documente la procédure de mise en place : marquer `0_init` comme appliquée d'abord sur une branche Neon de test, contrôler l'état avec `prisma migrate status`, puis faire de même sur la production. L'exécution sur la production reste la prochaine étape.

Résultat : la structure de la base est versionnée dans Git. La cible, une fois la référence en place, est de faire passer chaque évolution par `prisma migrate dev`, puis par `pnpm db:migrate` en production.

## Moyens
PostgreSQL hébergé sur Neon (offre gratuite) ; Prisma 7.8 avec `@prisma/adapter-pg` et le pilote `pg` ; adaptateur Prisma d'Auth.js. Méthode Merise pour le MCD et le MLD, diagrammes réalisés avec Mermaid. Outils : console Neon, CLI Prisma, Cursor, GitHub. Documentation : documentation de Prisma sur les migrations de référence et documentation d'Auth.js.

## Avec qui
Je conçois et mets en place cette base individuellement, dans le cadre de ma formation au C2RT, suivi par les formateurs. Je code en partie seul en TypeScript au début du projet, puis l'assistant IA de Cursor m'aide à relire le schéma, générer les diagrammes et diagnostiquer les commandes Prisma. Je vérifie chaque contrainte dans la migration générée et je sais expliquer chaque choix de modélisation.

## Informations complémentaires
Voir le document illustratif n° 3 : modèle conceptuel des données (Merise).
