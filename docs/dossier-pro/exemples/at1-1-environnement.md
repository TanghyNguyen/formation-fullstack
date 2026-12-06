---
activite: 1
exemple: 1
service: Formation CDA — projet Guitar App, environnement de développement
du: 2026-05-15
au: 2026-07-18
---
## Tâches
Pour développer Guitar App, une application d'apprentissage de la guitare, j'ai besoin d'un environnement reproductible pour un front en TypeScript puis, à partir de la phase 3, pour une API en Python.

- J'initialise le projet `semaine-02-guitar-app` le 15 mai 2026 dans mon dépôt GitHub `formation-fullstack` : Next.js 16 installé avec pnpm, TypeScript en mode strict, ESLint configuré dans `eslint.config.mjs`.
- En juin, je crée une base PostgreSQL sur Neon et j'installe Prisma 7 : le schéma `prisma/schema.prisma`, la configuration `prisma.config.ts` qui lit `DATABASE_URL`, et un client unique dans `lib/prisma.ts` avec l'adaptateur `pg`. Le client Prisma est généré à l'installation par le script `postinstall` et n'est pas versionné.
- Je protège les secrets : le fichier `.env` est exclu par le `.gitignore` et seul `.env.example`, avec des valeurs factices, est versionné.
- En juillet, je crée l'API FastAPI `semaine-03-guitar-api` avec son environnement virtuel `.venv`, ses dépendances dans `requirements.txt` et la configuration de pytest dans `pytest.ini`. Je lance l'API avec `uvicorn main:app --reload --port 8000` et je la relie au front par les variables `GUITAR_API_URL` et `NEXT_PUBLIC_GUITAR_API_URL`. Le README du front décrit ce démarrage en deux terminaux.

La principale difficulté vient de Next.js 16, dont plusieurs API diffèrent de la plupart des tutoriels disponibles en ligne : par exemple, `cookies()` est asynchrone et doit être attendu avec `await`. Je prends donc l'habitude de lire la documentation fournie avec le paquet, dans `node_modules/next/dist/docs/`, avant d'écrire du code ; cette règle figure dans `AGENTS.md` depuis la création du projet.

Le 18 juillet, j'ajoute une intégration continue GitHub Actions (`.github/workflows/ci.yml`) qui reconstruit l'environnement à chaque push : Python 3.12 et pytest pour l'API ; Node 22, pnpm 10, `pnpm install --frozen-lockfile` et la vérification des types pour le front. La génération du client Prisma exige une URL de base de données : je fournis une URL fictive, si bien que la CI ne se connecte jamais à la vraie base.

## Moyens
Next.js 16.2.6, React 19.2.4, TypeScript 5, ESLint 9 et pnpm ; Prisma 7.8 avec `@prisma/adapter-pg` et une base PostgreSQL hébergée sur Neon ; Python avec FastAPI, Uvicorn, pytest et python-dotenv. Git et GitHub pour le versionnement, GitHub Actions pour l'intégration continue, Cursor comme éditeur. Documentation : documentation embarquée de Next.js et documentation officielle des autres outils.

## Avec qui
Je réalise ce travail individuellement, dans le cadre de ma formation au C2RT et sous le suivi des formateurs. Au début du projet, je code en partie seul en TypeScript ; j'utilise ensuite l'assistant IA de Cursor comme outil de génération, de revue de code et de diagnostic. Je vérifie chaque proposition avant de l'appliquer et je sais expliquer chaque réglage de l'environnement.

## Informations complémentaires
Le front est déployé sur Vercel depuis le même dépôt, avec `semaine-02-guitar-app` comme dossier racine (session A1 de `PLAN.md`). Depuis le 6 décembre 2026, la CI exécute aussi les tests unitaires Vitest du front.
